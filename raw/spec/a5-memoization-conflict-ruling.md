# A5 裁决：`memoization` 冲突组（R11 vs R12）

| 项 | 值 |
|---|---|
| 裁决编号 | **A5**（00-overview 待裁决项；测试复核提出） |
| 裁决人 | 架构师；**须模型书面确认**（T-06 owner） |
| 时间 | 2026-12-27 19:05 |
| 对象 | T-06 §4 `memoization` 组；F4 `react-rerender` fixture §3.1 |
| 前置约束 | **golden 锁定前必须有书面结论**；G4（18:00）判据不变 |
| 结论 | **R12 胜出、R11 进 `suppressed[]`** —— F4 现有期望**不需要改**；需改的是 T-06 §4 的 `policy` 标签 |

---

## 1. 问题（三方原文，避免转述失真）

| 来源 | 原文 |
|---|---|
| T-06 §4 | R11 / `memoization` / 对端 R12 / 策略 **`prefer_higher_impact`** / 输出要求："…**原始值 memo 由 R12 反向抑制**；双方写入 YAML `suppressed[]` 并带 `reason`" |
| T-06 §2 | R11 impact = **MEDIUM**（advisory，⚠️）；R12 impact = **LOW-MEDIUM**（auto，✅，confidence 1.0） |
| F4 §3.1 | "按 T-06 §4 末句取 R12 胜出；R11 进 `suppressed[]`。⚠️ **未决**：`prefer_higher_impact` 与 impact 排序相反，golden 锁定前必须由模型 + 架构师确认" |
| 设计 §4.1(3) / 行 412 | `findings[]` 排序键 `(file, line, rule_id)` 升序；`suppressed[]` 同理 |

**冲突实质**：`policy` 名（`prefer_higher_impact`）指向 R11（MEDIUM > LOW-MEDIUM），而同一行的输出要求指向 R12。两条规则同时指向同一行，按前者会输出"请把原始值表达式 memo 化"，按后者会输出"请删掉这个原始值 useMemo"。

---

## 2. 裁决

### A5-1（结论）：R12 胜出，R11 suppressed —— **F4 期望保持不变**

`reason` / `overruled_by` 逐字沿用 F4 §3.1：
`conflict_with_react.rerender.simple_expression_in_memo` / `react.rerender.simple_expression_in_memo`。

五条理由（第 4、5 条为决定性）：

1. **语义互斥**：R12 判定该 `useMemo` 本身应删除（回调返回原始值、依赖全原始值 → 记忆化零收益）。在同一组件里再建议"把工作提取为 memo 化子组件"，等于让用户同时"删 memo"与"加 memo"。
2. **产物自相矛盾**：R11 无 patch（`patch=null`），只给建议；R12 有 `safe=true` 的 patch。若 R11 胜出，用户拿到的是"不可执行的建议"覆盖"可执行修复"，与 12 条冻结语料中 R12 的结论直接冲突。
3. **置信度倒挂**：R12 = 1.0（纯 AST 事实）；R11 ∈ [0.60, 0.95]（advisory，依赖 F29 `render_cost`，fixture 校准、非纯 AST）。让低置信度结论覆盖高置信度结论，会污染 `confidence` 字段的可解释性。
4. **确定性/可复算（决定性）**：R11 依赖 B 级输入（`render_cost`，设计 §1.2 的 measurement 通道）。若冲突裁决依赖它，则**降级运行**（`capabilities.measurement=false`）与不同校准值会翻转 golden —— 违反 §4.4 确定性与 QG1 的可复算要求。**裁决键必须全部来自 A 级 AST 事实**。
5. **R11 不会永久丢失（决定性）**：R11 suppressed 是**单次裁决**，不是屏蔽。用户按 R12 的 patch 删除原始值 useMemo 后重跑，`memoization` 冲突不再成立，R11 若条件仍满足会正常出现在 findings。即"先做确定性修复，再暴露 advisory"是**幂等且收敛**的，不需要"双报"来保证召回。

### A5-2：`policy` 标签改为 `prefer_removal_over_extraction`

`prefer_higher_impact` 与本组的产品意图相反，属**标签错误**，不是 F4 写错。改为：

| 规则 | 冲突组 | 对端 | 策略（新） | 语义 |
|---|---|---|---|---|
| R11 | `memoization` | R12 | **`prefer_removal_over_extraction`** | 同一抽象单元上，"删除无效抽象"优先于"新增提取/memo 化" |

### A5-3：冲突裁决键与输出排序键**分离**（防复发）

QA 的"严格排序相反"来自把输出排序键当裁决键。二者分工冻结如下：

| 用途 | 键 | 出处 |
|---|---|---|
| `findings[]` / `suppressed[]` 的**排列顺序** | `(file, line, rule_id)` 升序 | 设计 §4.1(3)/§4.5 |
| **冲突谁胜谁负** | 按下述全序（`prefer_higher_impact` 只是其中一个策略名） | 本裁决 A5-3 |

**裁决全序（新规则，向后适用，防同类矛盾）**：
`特定 policy（prefer_stricter / prefer_fact_branch / prefer_removal_over_extraction）>` 自动化级别（**auto 胜 advisory**）`>` impact 高低 `>` rule_id 字典序

- `prefer_higher_impact` 今后只允许用于**同一自动化级别**的两条规则之间；跨级别冲突一律 auto 胜，不需要再逐对命名 policy。
- 若某组确实要 advisory 压 auto，必须单独提 CR 并说明"为什么确定性能保住"，不得在实现里默认。

---

## 3. 影响面（均不触碰门禁判据）

| 对象 | 动作 | 谁 |
|---|---|---|
| F4 `tests/fixtures/spec/F4-react-rerender.md` §3.1 的 ⚠️ 未决段 | 改为"已裁决 A5（R12 胜，R11 suppressed）"，保留依据引用；**§3/§3.1 的期望表与 §4 的 jq 断言一字不改** | 测试（本文件为准） |
| T-06 `spec/beta0-rules.md` §4 第 1 行 `policy` 列 | `prefer_higher_impact` → `prefer_removal_over_extraction`，加注 CR-008 | 模型（确认后改；架构师已在本裁决签署） |
| T-06 §1.3 / `spec/rule-ir.schema.json` 的 policy 枚举 | 若枚举含 `prefer_higher_impact` 且仅此组使用，则新增 `prefer_removal_over_extraction`（**只增不改**，不改既有值语义） | 模型 + Rust 核心 |
| golden（F4 `expected.yaml` / `expected.findings.json`） | **无需修改** | — |
| QG2/G4 判据 | 不变 | — |

**关键结论：golden 锁不受本裁决影响**。F4 的期望行、suppressed 行、jq 断言全部保持，18:00 G4 不会因此返工。

---

## 4. 模型书面确认（T-06 owner，逐条勾选后回填）

```
A5 确认 / 角色：MODEL / 时间（GMT+8）：2026-12-27
[A5-1] 同意 R12 胜出、R11 suppressed（F4 期望不变）：同意
[A5-2] 同意将 T-06 §4 的 policy 标签改为 prefer_removal_over_extraction：同意
[A5-3] 同意裁决全序（特定 policy > auto 胜 advisory > impact > rule_id），且 prefer_higher_impact 仅限同级：同意
[补充] 是否需要同步修改 rule-ir 的 policy 枚举：是（新增值 prefer_removal_over_extraction；memoization 组 const 同步改为该值；只增不改，既有枚举语义不动）
签署：决策树模型工程师
```

**截止**：2026-12-28 20:00（T-06b 联署同批）。**逾期处理**：F4 仍按本裁决锁定 golden（测试不得自创另一套期望）；模型在 12-29 10:00 契约冻结前必须书面表态，否则按"未联署"记入 T-11/T-26 的联署缺口，**不得**以"等模型回复"为由改 golden。

---

## 5. 可复核（无需重跑 xfast）

```bash
# 1) R11/R12 的 impact 与自动化级别（T-06 §2）
grep -E '^\| R1[12] ' spec/beta0-rules.md | cut -c1-120
# 期望：R11 … MEDIUM … ⚠️ advisory；R12 … LOW-MEDIUM … ✅

# 2) F4 期望：findings 3 条、suppressed 1 条且 overruled_by = R12
grep -n 'overruled_by\|期望 suppressed' tests/fixtures/spec/F4-react-rerender.md | head
# 3) 本裁决后 T-06 §4 应为新 policy 名（模型改完后）
grep -n 'prefer_removal_over_extraction' spec/beta0-rules.md
```

---

## 6. 联署

| 角色 | 内容 | 状态 |
|---|---|---|
| 架构师 | A5-1 / A5-2 / A5-3 全文；"裁决键只用 A 级事实"的约束 | **已签（12-27 19:05）** |
| 模型 | §4 的书面确认（T-06 owner） | **已签（12-27）** |
| 测试 | F4 §3.1 的未决段改为已裁决；golden 按现状锁定 | 知会（立即） |
