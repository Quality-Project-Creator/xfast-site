#!/usr/bin/env python3
"""Reference contract validator for Xfast YAML v1.

Not product code (lives under spec/), used by QG1 and by the T-07 acceptance run.

Contract = JSON Schema (spec/yaml-v1.schema.json)
         + key order (x-xfast-key-order annotations, design §4.5)
         + deterministic sorting/count invariants.

Requires: pyyaml, jsonschema (draft 2020-12).

Usage:
    python3 validate_yaml_contract.py FILE...
    python3 validate_yaml_contract.py --self-check
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Iterable

import yaml
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "yaml-v1.schema.json"
EXAMPLES_DIR = Path(__file__).resolve().parent.parent / "examples"

# Each invalid example must be rejected for this specific reason.
EXPECTED_REJECT = {
    "missing-schema-version.yaml": "SCHEMA",
    "bad-schema-version.yaml": "SCHEMA",
    "unknown-top-level-key.yaml": "SCHEMA",
    "top-level-order.yaml": "ORDER",
    "bad-severity.yaml": "SCHEMA",
    "missing-location.yaml": "SCHEMA",
    "message-too-long.yaml": "SCHEMA",
    "non-ascii-message.yaml": "SCHEMA",
    "bad-budget-status.yaml": "SCHEMA",
    "suppressed-missing-reason.yaml": "SCHEMA",
    "findings-unsorted.yaml": "SORT",
    "summary-mismatch.yaml": "COUNT",
}


def load_yaml(path: Path) -> Any:
    with path.open(encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def resolve(schema: dict, root: dict) -> dict:
    seen = 0
    while "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/"):
            raise ValueError(f"unsupported $ref: {ref}")
        node: Any = root
        for part in ref[2:].split("/"):
            node = node[part.replace("~1", "/").replace("~0", "~")]
        schema = node
        seen += 1
        if seen > 32:
            raise ValueError("$ref loop")
    return schema


def pick_branch(schema: dict, value: Any, root: dict) -> dict:
    """Resolve oneOf/anyOf for order checking; order is type-directed."""
    schema = resolve(schema, root)
    for keyword in ("oneOf", "anyOf"):
        if keyword in schema:
            want = "object" if isinstance(value, dict) else "array" if isinstance(value, list) else None
            if want:
                for branch in schema[keyword]:
                    if resolve(branch, root).get("type") == want:
                        return resolve(branch, root)
    return schema


def check_order(value: Any, schema: dict, root: dict, path: str, errors: list[str]) -> None:
    schema = pick_branch(schema, value, root)

    if isinstance(value, dict):
        order = schema.get("x-xfast-key-order")
        if order:
            present = [order.index(k) for k in value if k in order]
            if present != sorted(present):
                errors.append(f"ORDER {path}: keys must follow {order}")
        props = schema.get("properties", {})
        for key, child in value.items():
            if key in props:
                check_order(child, props[key], root, f"{path}.{key}", errors)
    elif isinstance(value, list) and "items" in schema:
        for i, child in enumerate(value):
            check_order(child, schema["items"], root, f"{path}[{i}]", errors)


def check_sorts(doc: dict, errors: list[str]) -> None:
    for section in ("findings", "suppressed"):
        rows = doc.get(section) or []
        keyed = [
            (row.get("location", {}).get("file", ""), row.get("location", {}).get("line", 0), row.get("rule", ""))
            for row in rows
        ]
        if keyed != sorted(keyed):
            errors.append(f"SORT {section}: must be sorted by (file, line, rule)")


def check_counts(doc: dict, errors: list[str]) -> None:
    findings = doc.get("findings") or []
    summary = doc.get("summary") or {}
    if summary.get("findings") != len(findings):
        errors.append(f"COUNT summary.findings={summary.get('findings')} but findings={len(findings)}")
    ids = [f.get("id") for f in findings]
    if len(ids) != len(set(ids)):
        errors.append("ID findings[].id must be unique")
    counts: dict[str, int] = {}
    for finding in findings:
        severity = finding.get("severity")
        if severity in ("critical", "high", "medium", "low"):
            counts[severity] = counts.get(severity, 0) + 1
    if summary.get("by_severity") != counts:
        errors.append(f"COUNT summary.by_severity={summary.get('by_severity')} but actual={counts} (zero keys must be omitted)")


def validate(path: Path) -> list[str]:
    schema = yaml.safe_load(SCHEMA_PATH.read_text(encoding="utf-8"))
    doc = load_yaml(path)
    errors: list[str] = []

    validator = Draft202012Validator(schema)
    schema_error = best_match(validator.iter_errors(doc))
    if schema_error is not None:
        location = "/".join(str(p) for p in schema_error.absolute_path) or "<root>"
        errors.append(f"SCHEMA {location}: {schema_error.message}")
        return errors  # order/sort checks are meaningless on a schema-invalid document

    check_order(doc, schema, schema, "$", errors)
    check_sorts(doc, errors)
    check_counts(doc, errors)
    return errors


def code_of(errors: Iterable[str]) -> str:
    for err in errors:
        return err.split(" ", 1)[0]
    return "PASS"


def self_check() -> int:
    failures = 0
    valid_dir = EXAMPLES_DIR / "valid"
    invalid_dir = EXAMPLES_DIR / "invalid"

    print("== valid: must pass ==")
    for path in sorted(valid_dir.glob("*.yaml")):
        errors = validate(path)
        status = "PASS" if not errors else "FAIL"
        print(f"{status}  {path.name}")
        for err in errors:
            print(f"      {err}")
        failures += 1 if errors else 0

    print("== invalid: must be rejected for the declared reason ==")
    for path in sorted(invalid_dir.rglob("*.yaml")):
        expected = EXPECTED_REJECT.get(path.name)
        errors = validate(path)
        actual = code_of(errors)
        ok = expected is not None and actual == expected
        print(f"{'PASS' if ok else 'FAIL'}  {path.relative_to(invalid_dir)}  expected={expected} actual={actual}")
        for err in errors[:2]:
            print(f"      {err}")
        failures += 0 if ok else 1

    total = len(list(valid_dir.glob('*.yaml'))) + len(list(invalid_dir.rglob('*.yaml')))
    print(f"\n{total - failures}/{total} contract examples behave as declared")
    return 0 if failures == 0 else 1


def main(argv: list[str]) -> int:
    if not argv or argv[0] in {"-h", "--help"}:
        print(__doc__)
        return 2 if not argv else 0
    if argv[0] == "--self-check":
        return self_check()

    status = 0
    for raw in argv:
        path = Path(raw)
        errors = validate(path)
        print(f"{'PASS' if not errors else 'FAIL'}  {path}")
        for err in errors:
            print(f"      {err}")
        status |= 0 if not errors else 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
