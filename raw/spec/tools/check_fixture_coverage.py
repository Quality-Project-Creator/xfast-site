#!/usr/bin/env python3
"""T-16 fixture 覆盖自检：12 条规则 × 6 个规则 fixture × facts-v0（+ F7 协议向量）。

用途：W2 落地 fixture 前、QA 每轮回归前的静态一致性检查（不执行 xfast）。
判据来源：spec/beta0-rules.md（beta0-rules/1.0.0）、spec/facts-v0.md（FROZEN）、
          tests/fixtures/spec/00-overview.md。
F7（agent-protocol-negatives）只验 C-4/X-5 协议判定、不覆盖规则，文件计入合计、findings 计 0。
退出码：0 = 全部通过；1 = 存在不一致（逐条打印）。
"""
import re
import sys
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
SPEC_DIR = ROOT / "tests" / "fixtures" / "spec"
RULES_MD = ROOT / "spec" / "beta0-rules.md"
FACTS_MD = ROOT / "spec" / "facts-v0.md"
OVERVIEW = SPEC_DIR / "00-overview.md"

MAX_FILES_PER_FIXTURE = 10
EXPECTED_TOTAL_FILES = 50
EXPECTED_TOTAL_FINDINGS = 14
EXPECTED_TOTAL_SUPPRESSED = 1


def read(p):
    if not p.exists():
        sys.exit(f"FAIL: 缺少输入 {p}")
    return p.read_text(encoding="utf-8")


def main():
    fails = []
    rules_doc, facts_doc, overview = read(RULES_MD), read(FACTS_MD), read(OVERVIEW)

    # 1) T-06 的 12 条规则（R1–R12：id / impact / patch 形态）
    t06 = re.findall(r"^\| R(\d+) \| `([a-z0-9_.]+)` \| [^|]+ \| `[^`]+` \| ([A-Z\-]+) \|", rules_doc, re.M)
    ids = [i for _, i, _ in t06]
    if len(t06) != 12:
        fails.append(f"T-06 规则表解析出 {len(t06)} 条（期望 12）")

    # 2) overview 基线表与 T-06 逐条一致（id 顺序）
    ov = re.findall(r"^\| R(\d+) \| `([a-z0-9_.]+)` \|", overview, re.M)
    if [i for _, i in ov] != ids:
        fails.append(f"overview 规则表与 T-06 不一致: {[i for _, i in ov]}")

    # 3) 事实表
    facts = dict(re.findall(r"^\| (F\d\d) \| `([a-z0-9_.]+)` \|", facts_doc, re.M))
    if len(facts) != 45:
        fails.append(f"facts-v0 解析出 {len(facts)} 条事实（期望 45）")

    # 4) 每个 fixture：覆盖规则、文件数、findings/suppressed 计数
    total_files = total_findings = total_suppressed = 0
    hit = {}
    for f in sorted(SPEC_DIR.glob("F*.md")):
        txt = f.read_text(encoding="utf-8")
        name = f.stem

        found_sec = txt.split("## 3. 期望 findings")[1].split("\n## ")[0] if "## 3. 期望 findings" in txt else ""
        covered = [r for r in ids if f"`{r}`" in found_sec]
        hit[name] = covered

        m = re.search(r"\| 文件数 \| (\d+)", txt)
        if not m:
            fails.append(f"{name}: 缺 '文件数' 声明")
            continue
        declared = int(m.group(1))
        input_sec = txt.split("## 2. 输入形态")[1].split("\n## ")[0]
        rows = [l for l in input_sec.splitlines() if re.match(r"\| \d+ \| `", l)]
        total_files += declared
        if declared != len(rows):
            fails.append(f"{name}: 文件数声明 {declared} != 表格行 {len(rows)}")
        if declared > MAX_FILES_PER_FIXTURE:
            fails.append(f"{name}: 文件数 {declared} 超过 {MAX_FILES_PER_FIXTURE}")

        mf = re.search(r"\| 期望 findings \| \*?\*?(\d+)", txt)
        ms = re.search(r"\| 期望 suppressed \| \*?\*?(\d+)", txt)
        total_findings += int(mf.group(1)) if mf else 0
        total_suppressed += int(ms.group(1)) if ms else 0

        # 事实引用合法性（排除规则 id 本身）
        for ref in set(re.findall(r"\b((?:js|jsx|repo|react)\.[a-z0-9_.]+)\b", txt)):
            if ref not in facts.values() and ref not in ids:
                fails.append(f"{name}: 引用了 facts-v0 之外的事实 `{ref}`")

        # impact_source 必须符合 <skill>#<file>#<IMPACT>
        for src in set(re.findall(r"`([a-z0-9-]+#[a-z0-9-]+#[A-Z\-]+)`", txt)):
            if not src.startswith("vercel-react-best-practices#"):
                fails.append(f"{name}: impact_source 前缀异常 `{src}`")

    all_hit = {r for v in hit.values() for r in v}
    if len(all_hit) != 12:
        fails.append(f"规则覆盖 {len(all_hit)}/12，缺: {sorted(set(ids) - all_hit)}")
    if total_files != EXPECTED_TOTAL_FILES:
        fails.append(f"fixture 文件合计 {total_files}（期望 {EXPECTED_TOTAL_FILES}）")
    if total_findings != EXPECTED_TOTAL_FINDINGS:
        fails.append(f"findings 合计 {total_findings}（期望 {EXPECTED_TOTAL_FINDINGS}）")
    if total_suppressed != EXPECTED_TOTAL_SUPPRESSED:
        fails.append(f"suppressed 合计 {total_suppressed}（期望 {EXPECTED_TOTAL_SUPPRESSED}）")

    # 5) 必含：零 findings 反例
    zero = [n for n, v in hit.items() if not v]
    if not zero:
        fails.append("缺少零 findings 反例 fixture")

    print("规则覆盖矩阵:")
    for n, v in hit.items():
        print(f"  {n:26s} {len(v)} 条  {v if v else '(零 findings)'}")
    print(f"合计: 文件 {total_files} / findings {total_findings} / suppressed {total_suppressed}")

    if fails:
        print("\nFAIL:")
        for x in fails:
            print("  -", x)
        return 1
    print("\nPASS: 12/12 规则覆盖，事实键与 facts-v0 一致，文件数与计数闭合")
    return 0


if __name__ == "__main__":
    sys.exit(main())
