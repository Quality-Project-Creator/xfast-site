# T-08 Rule IR 契约 — 样例校验记录

| 项 | 值 |
|---|---|
| 任务 | T-08（Rule IR 契约） |
| 负责人 | 模型（决策树模型工程师） |
| 截止 | 2026-12-28 20:00 GMT+8 |
| 契约 | `spec/rule-ir.schema.json`（`$id: https://xfast.tools/schemas/rule-ir/1.0.1`，JSON Schema 2020-12；`x-xfast-contract`: `rule-ir 1.0.1 / frozen / 2026-12-27`） |
| 校验对象 | T-04 的 9 条 Rule IR 样例 + 3 条 advisory 样例 |
| 校验器 | Python 3.13.5 + jsonschema 4.26.0（`Draft202012Validator`） |
| 结果 | **12/12 PASS**；schema 元校验 PASS；4 个负例全部被拒；A5 正例（`prefer_removal_over_extraction`）PASS、旧标签 `prefer_higher_impact` 负例 REJECTED |

## 1. 契约要点（与设计对齐）

- 必需字段：`id / version / kind / channel / source / applies_to / impact / impact_weight / automation / predicates / payload / provenance`。
- `kind` 三值：`rule`（可判定违规）、`advisory`（仅建议）、`route`（通道 d 路由节点）；`kind=rule` 强制 `verify` 与 `payload.patch_template/patch_safe`。
- `predicates` 为 AND（全部为真触发），`guards` 为 NOT-OR（任一为真抑制）；谓词统一为 `{fact, op, value}`，`fact` 受命名空间正则约束。
- 文案：`payload.message` ≤ 200 字符，`message_key` 点分小写；与 YAML v1 的英文文案约束一致（§4.5）。
- `conflicts[]`：`group ∈ {js_budget, memoization, lcp_loading, list_virtualization, measurement_priority}`，并通过 `allOf` **强制组—策略对应**（见 §4），不可写错。
- `provenance.manual_confirmed=true` 时强制 `confirmed_by`，用于 c 通道"人工确认"留痕。
- `additionalProperties: false`：未知键直接拒绝，防止契约漂移。

## 2. 校验结果（逐文件）

| # | 文件 | id | 通道 | kind | impact | predicates | sha256（前 16） | 结果 |
|---|---|---|---|---|---:|---|---|---|
| 1 | `rule-src/samples/a-react-async-parallel.rule.yaml` | `react.async.parallel` | a | rule | CRITICAL | 2 | `1f4be27e1e5fe534` | PASS |
| 2 | `rule-src/samples/a-react-barrel-imports.rule.yaml` | `react.bundle.barrel_imports` | a | rule | CRITICAL | 2 | `75a7ece0e69411b7` | PASS |
| 3 | `rule-src/samples/a-rn-list-virtualize.rule.yaml` | `rn.list.performance_virtualize` | a | rule | HIGH | 1 | `651517f3977203e0` | PASS |
| 4 | `rule-src/samples/b-cwv-lcp-image-preload.rule.yaml` | `web.lcp.image_not_prioritized` | b | rule | HIGH | 2 | `1d235bb66e7fdaf4` | PASS |
| 5 | `rule-src/samples/b-perfopt-n-plus-one.rule.yaml` | `perf.backend.n_plus_one` | b | rule | HIGH | 2 | `d7de762515389167` | PASS |
| 6 | `rule-src/samples/c-swiftui-foreground-style.rule.yaml` | `swift.api.foreground_style` | c | rule | MEDIUM | 1 | `2c3502cbeee9bf9d` | PASS |
| 7 | `rule-src/samples/c-python-string-concat.rule.yaml` | `py.loop.str_concat` | c | rule | MEDIUM | 2 | `fb3b2679937bcf8b` | PASS |
| 8 | `rule-src/samples/d-router-first-load.rule.yaml` | `router.first_load` | d | route | HIGH | 1 | `4728d43a02e19f28` | PASS |
| 9 | `rule-src/samples/d-router-backend-api.rule.yaml` | `router.backend_api` | d | route | HIGH | 1 | `a788932317c2f6d6` | PASS |
| 10 | `advisory/samples/web-ttfb-budget.advisory.yaml` | `web.ttfb.budget` | b | advisory | HIGH | 1 | `d6039f3383aad77b` | PASS |
| 11 | `advisory/samples/web-inp-long-tasks.advisory.yaml` | `web.inp.long_tasks` | b | advisory | HIGH | 1 | `79123ba3931ad303` | PASS |
| 12 | `advisory/samples/perf-db-connection-pool.advisory.yaml` | `perf.db.connection_pool_missing` | b | advisory | MEDIUM-HIGH | 1 | `9fcb421bef68dbe9` | PASS |

> 事实键边界：beta.0 的 React 样例（#1–#2）已对齐 `spec/facts-v0.md`（F07–F11 / F31–F33）；`facts-v0` 明确其范围为 beta.0 React/Next，故 RN/Web/SwiftUI/Python 样例（#3–#7）的事实键属对应栈的 beta.1 冻结范围，当前仅用于证明四通道可编译，不作为 beta.0 事实契约。T-11 冻结记录的 C-2 已登记 `frozen 1.0.1`（schema sha256 `47d8c1d8…5a245`，含 X-3 元数据与 CR-008 枚举增量）。

## 3. T-04 验收项逐条核对

| 验收项 | 证据 | 结果 |
|---|---|---|
| 9 条均含 `id/source/impact/predicates` | 上表 1–9；schema `required` 强制 | PASS |
| a/b/c/d 各 2–3 条 | a=3（1–3）、b=2（4–5）、c=2（6–7）、d=2（8–9） | PASS |
| c 通道标注人工确认痕迹 | 第 6、7 条 `provenance.manual_confirmed=true` 且 `confirmed_by` 非空（schema 条件强制） | PASS |
| 通过 Rule IR schema | 12/12 PASS（含 3 条 advisory 附加校验） | PASS |

## 4. `conflicts` 对 §1.3 五组冲突的表达（验收项）

| 冲突组 | 策略（schema 强制） | 承载样例 / 夹具 | 对端规则 | 结果 |
|---|---|---|---|---|
| `js_budget` 初始 JS 预算 300KB vs 200KB | `prefer_stricter` | `a-react-barrel-imports` | `web.budget.initial_js` | PASS |
| `memoization` memo 倾向 vs 过度 memo | `prefer_removal_over_extraction`（A5/CR-008） | `conflict-memoization` 夹具（事实键 F04/F27–F30，形状同 T-06 R11） | `react.rerender.simple_expression_in_memo` | PASS |
| `lcp_loading` lazy vs eager+high | `prefer_fact_branch` | `b-cwv-lcp-image-preload` | `web.img.below_fold_lazy` | PASS |
| `list_virtualization` Web >100 vs RN 任意列表 | `platform_isolation` | `a-rn-list-virtualize` | `web.list.virtualize_threshold` | PASS |
| `measurement_priority` 先测量 vs 离线无 RUM | `degrade_measurement` | `b-perfopt-n-plus-one`、`web-ttfb-budget` | `web.measure.runtime_first` | PASS |

> 第 2 行的夹具只用于证明 schema 能力，不属于 T-04 的 9 条样例；T-06 的第 12 条 `react.rerender.memo` 将按同一形状落 `rule-src/react/`。
>
> **A5/CR-008 说明**：`memoization` 组策略已由 `prefer_higher_impact` 改为 `prefer_removal_over_extraction`（只增枚举值，既有值语义不动）。裁决键与输出排序键分离：排序仍按 `(file, line, rule_id)`；冲突胜负按 `特定 policy > auto 胜 advisory > impact > rule_id` 全序，该全序由运行时实现，schema 不表达。F4 golden 期望不变（R12 胜、R11 suppressed）。

## 5. 负例（证明契约会拒绝，而不是"全绿"）

| # | 负例 | 期望失败信息 | 实际 |
|---|---|---|---|
| N1 | 删除 `impact` | `'impact' is a required property` | REJECTED |
| N2 | `memoization` 组配旧标签 `prefer_higher_impact` | `'prefer_removal_over_extraction' was expected` | REJECTED |
| N3 | `payload.message` 201 字符 | `... is too long`（maxLength 200） | REJECTED |
| N4 | `channel=c`、`manual_confirmed=true` 但无 `confirmed_by` | `'confirmed_by' is a required property` | REJECTED |

## 6. 复现命令

```bash
python3 - <<'PY'
import json, yaml
from pathlib import Path
from jsonschema import Draft202012Validator
S = json.loads(Path('spec/rule-ir.schema.json').read_text())
Draft202012Validator.check_schema(S)
v = Draft202012Validator(S)
files = sorted(Path('rule-src/samples').glob('*.yaml')) + sorted(Path('advisory/samples').glob('*.yaml'))
for p in files:
    errs = list(v.iter_errors(yaml.safe_load(p.read_text())))
    print(('PASS' if not errs else 'FAIL'), p.name, '' if not errs else errs[0].message)
PY
# 期望：12 行 PASS
```

## 7. 冻结与变更

- 本文记录的是 **1.0.1（CR-008）** 校验结果；T-11 冻结后按设计 §7.0.5 走 CR（字段增删需架构师 + Rust 核心联署，写契约文件头 `changelog`）。
- 已知留给 T-06b 的接口：beta.0 React 样例中的 `fact` 名已与 `spec/facts-v0.md`（FROZEN）逐一对应；RN/Web/SwiftUI/Python 样例的 `fact` 属 beta.1 事实冻结范围，T-08 不将其视为 beta.0 契约。若 T-06b 对 beta.0 事实改名，按 CR 同步本文样例并重跑 §6。
- 与 T-11 的关系：C-2 已登记 `frozen 1.0.1`（CR-008），schema 文件 sha256 为 `b0b5b90c2b723e7720afa202ccab8fe2892fe8c1b18c232f38499ca36cc79d0b`；本文变更仅为校验记录，不触发契约 MAJOR/MINOR。

| 角色 | 结论 | 签名 / 日期 |
|---|---|---|
| 模型（决策树模型工程师） | schema 与 9 条样例校验通过，提交冻结评审 | 已签 · 2026-12-27 |
| Rust 核心（契约联署） | 枚举新增 1 值、既有 5 值未删；`memoization` 组 const 更换按 CR-008 语义修正记录，非纯增量；12/12 样例与 5 组探针 PASS | 已签 · 2026-12-27 |

## 8. CR-008 枚举联署（Rust 核心）

- **枚举层面"只增不改"成立**：`policy` 由 5 值扩为 6 值，新增 `prefer_removal_over_extraction`；`prefer_stricter`、`prefer_higher_impact`、`prefer_fact_branch`、`platform_isolation`、`degrade_measurement` 全部保留且语义未改。
- **组级值域发生变化（必须如实记录）**：`memoization` 组 `const` 由 `prefer_higher_impact` 换为 `prefer_removal_over_extraction`，旧标签在该组被拒绝（负例 N2）。这不属于"只增不改"，而是 CR-008 的 **S 级语义修正**；因当前无已生成 IR/样例使用旧组合，判定可接受。
- **联署结论：同意**（CR-008 已完全生效）。附 2 项 PATCH 级收尾（不阻塞实现），以及 3 项持续约束：
  1. 【PATCH 收尾】schema `changelog` 补两条：新增枚举值 + `memoization` const 更换，标注 `CR-008 / 1.0.1`；
  2. 【PATCH 收尾】schema `$id` 与 T-11 冻结版本对齐（当前仍为 `.../1.0.0`，冻结卡为 `frozen 1.0.1`）；
  3. 【持续】T-16 的 `conflict-memoization` 夹具使用新标签，并保留"旧标签被拒"负例；
  4. 【持续】F4 golden 期望不变（R12 胜、R11 suppressed）；
  5. 【持续】不得删除既有枚举值；删值 = MAJOR，需重新联署。
- **本次实跑证据**：`Draft202012Validator.check_schema` 通过；12 条样例 `12/12 PASS`；5 个 `group → policy` 探针全部 PASS；`{group: memoization, policy: prefer_higher_impact}` 被 schema 拒绝。
- 校验快照：`spec/rule-ir.schema.json` sha256 `b0b5b90c2b723e7720afa202ccab8fe2892fe8c1b18c232f38499ca36cc79d0b`（与 T-11 记录的 `b0b5b90c…36cc79d0b` 一致）。
