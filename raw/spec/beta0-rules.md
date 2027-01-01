# T-06 beta.0 React 12 条规则选定（含 AST 判定结论）

| 项 | 值 |
|---|---|
| 任务 | T-06（React 12 条规则选定） |
| 负责人 | 模型（决策树模型工程师）+ Rust 核心（联署） |
| 截止 | 2026-12-28 18:00 GMT+8 |
| 版本 | `beta0-rules/1.0.0`（条数冻结；12→8 需架构师 + 模型 CR） |
| 语料 | `performance-experts@1.0.3` / `vercel-react-best-practices`（commit `7c180d9044c9ae2b442b567aad4e42a28dd5ed62`） |
| 事实键 | **已对齐 `spec/facts-v0.md`（T-06b，FROZEN，45 事实 / R1–R12）** |
| 上游 | T-04 的 9 条 Rule IR 样例（`spec/rule-ir.schema.json` 已校验） |

## 1. 选定结果

- 分布：**async 6 / bundle 4 / rerender 2 = 12**。
- 可自动判定（`automation=auto`）：**10 条**（R1–R7、R9、R10、R12）；仅建议（`advisory`）：2 条（R8 动态导入、R11 memo 提取）。满足"可自动判定 ≥ 10"。
- 编号 R1–R12 与 `spec/facts-v0.md` §2/§5 的"消费者"列**逐条一致**，不再另设编号，避免 T-06b/T-16 引用歧义。
- bundle 第 4 条选 `bundle-analyzable-paths`（而非 `bundle-conditional`）：它同时约束 `import()` 与 `fs/path` 的静态可分析性，覆盖 Next.js output tracing；`facts-v0` §5/§6 已按 R10=analyzable 冻结，`bundle-conditional` 顺延 beta.1。
- 事实键：12 条规则（含 guard）全部映射到 `spec/facts-v0.md` §2 的 F01–F45；41 个规则事实 + 4 个 Router 事实 = 45，逐格见 facts-v0 §5。
- 所有 patch 仍受 G1–G4 四道闸门约束（§5.8）；`patch_safe=false` 不等于禁用，而是必须 dry-run 并逐例复核。

## 2. 12 条规则与 AST 判定结论

| # | 规则 ID | 类别 | 语料文件 | impact | 自动判定 | AST 判定结论 | 事实键（facts-v0） | patch（safe） |
|---|---|---|---|---|---|---|---|---|
| R1 | `react.async.parallel` | async | `async-parallel.md` | CRITICAL | ✅ | 同一 Block 内 ≥2 个 await 两两数据独立；`in_loop`/`same_try_block` 时抑制 | F07 `js.async.await_count`、F08 `js.await.sequence_independent`；guard F09 `js.await.has_dependency`、F10 `js.await.in_loop`、F11 `js.await.same_try_block` | `ts.await.join_to_promise_all`（safe） |
| R2 | `react.async.cheap_condition_before_await` | async | `async-cheap-condition-before-await.md` | HIGH | ✅ | `await` 先于 `flag && cheap` 求值；另一操作数为廉价同步条件且不依赖 await 结果/前序副作用 | F12 `js.await.flag_guard_order`（`await_first` 触发）、F13 `js.await.flag_guard_cheap_operand`；guard F14 `js.await.flag_guard_operand_independent` | `ts.condition.reorder_before_await`（safe） |
| R3 | `react.async.defer_await` | async | `async-defer-await.md` | HIGH | ✅ | await 绑定只在某一分支使用，但 await 位于分支前公共路径；存在不使用该绑定的提前 return/throw | F07 `js.async.await_count`、F15 `js.await.binding_branch_use_count`、F16 `js.await.guard_before_use`；guard F10 `js.await.in_loop` | `ts.await.defer_into_branch`（unsafe） |
| R4 | `react.async.dependencies` | async | `async-dependencies.md` | CRITICAL | ✅（保守） | 部分依赖：Promise.all 解构后仍有独立尾部 await，或存在可提前启动的并行前缀 | F17 `js.await.promise_all_arg_count`、F18 `js.await.promise_all_then_independent`、F19 `js.await.independent_tail_count`；guard F20 `js.await.uses_better_all` | 无（引入 `better-all` 属依赖变更，只建议） |
| R5 | `react.async.api_routes` | async | `async-api-routes.md` | CRITICAL | ✅ | Route Handler / Server Action 内 await 依赖链过长且存在可提前启动的调用 | F01 `repo.build.framework`、F07 `js.async.await_count`、F21 `js.await.waterfall_chain_length`、F22 `js.await.parallelizable_prefix`、F23 `react.route.handler`；guard F10 `js.await.in_loop` | `ts.route.start_promises_early`（safe） |
| R6 | `react.async.suspense_boundaries` | async | `async-suspense-boundaries.md` | HIGH | ✅ | async server component 在 return JSX 前 await；同文件无 Suspense 边界 | F24 `react.component.async_server`、F25 `react.component.awaits_before_jsx`；guard F26 `react.jsx.suspense_boundary_in_file` | `tsx.async_component.wrap_suspense`（unsafe，可能引入 CLS） |
| R7 | `react.bundle.barrel_imports` | bundle | `bundle-barrel-imports.md` | CRITICAL | ✅ | 具名导入来自冻结 barrel 包清单/本地 index 再导出；项目未用 `optimizePackageImports` 覆盖该包 | F31 `js.import.barrel_package`、F32 `react.import.named_from_barrel_count`；guard F33 `repo.build.optimize_package_imports`；F01 `repo.build.framework` | `ts.import.direct_path`（unsafe：TS 深路径可能丢类型） |
| R8 | `react.bundle.dynamic_imports` | bundle | `bundle-dynamic-imports.md` | CRITICAL | ⚠️ advisory | 静态导入冻结重型模块清单中的包，且该文件为客户端可达；是否"首屏不需要"需渲染上下文 | F34 `react.import.heavy_static`；guard F35 `react.import.dynamic_wrapped` | 无（建议 `next/dynamic`，需包体积证据） |
| R9 | `react.bundle.defer_third_party` | bundle | `bundle-defer-third-party.md` | MEDIUM | ✅ | 根布局静态导入冻结非关键三方清单中的包，未动态包裹 | F01 `repo.build.framework`、F36 `react.import.third_party_noncritical`、F37 `react.file.is_root_layout`；guard F35 `react.import.dynamic_wrapped` | `tsx.import.to_dynamic_ssr_false`（safe） |
| R10 | `react.bundle.analyzable_paths` | bundle | `bundle-analyzable-paths.md` | HIGH | ✅ | `import(expr)` 实参非字面量；或 `path.join/resolve`、`fs.*` 实参含变量拼接段 | F38 `react.import.dynamic_nonliteral`、F40 `react.fs.path_variable_segment`；guard F39 `react.import.dynamic_literal_map` | `ts.import.dynamic_literal_map`（unsafe，需生成映射表） |
| R11 | `react.rerender.memo` | rerender | `rerender-memo.md` | MEDIUM | ⚠️ advisory | 早退 guard 前存在昂贵计算/JSX 构造，且该工作未包在 `useMemo`；render_cost 由 fixture 校准，非纯 AST | F27 `react.component.expensive_before_early_return`、F28 `react.component.work_in_usememo`、F29 `react.component.render_cost`；guard F30 `react.component.memoized`、F04 `repo.react.compiler_enabled` | 无（建议提取 memo 子组件） |
| R12 | `react.rerender.simple_expression_in_memo` | rerender | `rerender-simple-expression-in-memo.md` | LOW-MEDIUM | ✅ | `useMemo` 回调只返回原始值（bool/number/string）的简单表达式（≤3 运算符），依赖全为原始值，回调不含调用 | F41 `react.hook.usememo`、F42 `react.hook.body_operator_count`、F43 `react.hook.body_primitive_result`、F44 `react.hook.deps_primitive`；guard F45 `react.hook.body_calls_function`、F04 `repo.react.compiler_enabled` | `tsx.usememo.remove_for_primitive`（safe） |

> 自动判定 10 条 = R1–R7、R9、R10、R12；R8/R11 的 advisory 不是"判不了"，而是判定依赖包体积/渲染成本等 B 级输入（§1.2）。R4 为保守 auto：`uses_better_all` 或依赖边不确定时抑制。

## 3. 事实键交接（以 facts-v0 为准）

- 全部事实键、类型、语义、抽取来源、缺省值见 `spec/facts-v0.md` §2（F01–F45，FROZEN）；本节只保留规则 → 事实的映射，避免两处维护。
- 类型约束：`bool` / `int` / `ratio` / `enum` 四种；无 `string`；枚举值闭合；事实缺失按 facts-v0 §2 "缺省"列落值，不默认 false。
- 置信度：AST 确定 = 1.0；规则置信度 = `min(所用事实 confidence)` × 规则估算因子。
- 本文 12 条规则共消费 **41 个事实**（含 guard）；其余 4 个（F02/F03/F05/F06）仅 Router（L1）使用；45 个事实总数闭合（facts-v0 §5 矩阵逐格核对）。
- 与 T-08 样例共享的 5 个键保留样例拼写：`js.await.sequence_independent`、`js.async.await_count`、`js.await.has_dependency`、`js.import.barrel_package`、`repo.build.optimize_package_imports`；样例无需改名。
- T-04 样例中非 React 栈（RN/Web/SwiftUI/Python）的事实键不在 facts-v0 范围（facts-v0 明确 beta.0 仅 React/Next）。这些样例是"通道可行性证明"，其事实键随对应栈在 beta.1 冻结；T-08 记录已标注该边界。

## 4. 冲突与抑制（Policy 层输入）

| 规则 | 冲突组 | 对端 | 策略 | 输出要求 |
|---|---|---|---|---|
| R11 `react.rerender.memo` | `memoization` | R12 `react.rerender.simple_expression_in_memo` | `prefer_removal_over_extraction`（A5/CR-008 修订，原 `prefer_higher_impact`） | 仅当 `render_cost=high` 且早退前确有昂贵工作才建议 memo；原始值 memo 由 R12 反向抑制；双方写入 YAML `suppressed[]` 并带 `reason`。裁决键只用 A 级事实（R11 的 B 级 `render_cost` 不得参与裁决，否则降级运行翻转 golden） |
| R7 `react.bundle.barrel_imports` | `js_budget` | 合成预算规则 `web.budget.initial_js` | `prefer_stricter` | 200 KB gate；`budget.declared_by` 同时列 `performance` 与 `performance-optimization` |
| R6 `react.async.suspense_boundaries` | `lcp_loading` | LCP 优先级规则 | `prefer_fact_branch` | Suspense 包裹可能引入 CLS；LCP 候选场景只 advisory，不自动改写 |

### 4.1 A5 `memoization` 裁决（CR-008，已裁决）

- **结论**：R12 胜出、R11 在同组件进入 `suppressed[]`；F4 期望不变（3 findings + 1 suppressed）。裁决全文见 `spec/a5-memoization-conflict-ruling.md`（架构师 2026-12-27 19:05 签发，模型 §4 已确认）。
- **policy**：R11 行改为 `prefer_removal_over_extraction`（CR-008 S 级）。语义为"同一抽象单元上，删除无效抽象优先于新增提取/memo 化"；不按 impact 排序裁决。
- **裁决键与输出排序键分离**：`findings[]`/`suppressed[]` 排列仍按 `(file, line, rule_id)` 升序；冲突胜负按全序 `特定 policy > auto 胜 advisory > impact > rule_id`。`prefer_higher_impact` 今后仅限同一自动化级别的两条规则。
- **契约**：`rule-ir` 的 policy 枚举新增 `prefer_removal_over_extraction`，`memoization` 组 `const` 同步；只增不改，既有枚举语义不动。schema 与 T-08 校验已同步（见 `spec/rule-ir-validation.md` §4）。

## 5. 对下游的门禁含义

- **T-06b**：`spec/facts-v0.md` 已按本表冻结（45 事实、R1–R12 覆盖矩阵）。若需改名，按 CR 同步本文与 T-16 fixture。
- **T-08**：`conflicts` 必须能表达 `memoization` 与 `js_budget`；已在 `spec/rule-ir-validation.md` §4 用同形状夹具验证。
- **T-16**：6 个 fixture 覆盖 12 条规则；每个 fixture ≤ 10 文件；必须含 1 个"零 findings"反例（干净 React 项目，验证不会把正常 `useMemo`/`memo` 报成违规）。
- **实现期红线**：12 条条数冻结；任何增删走 `spec/beta0-rules.md` 版本号 + 架构师/模型联署（设计 §7.0.5）。

## 6. 风险与已知取舍

| 风险 | 影响 | 处置 |
|---|---|---|
| R1/R4 依赖分析误报 | 高（CRITICAL） | 保守缺省（F08/F09 缺省即不报）；`in_loop`/`same_try_block` 守卫；只在高置信 fixture 开启自动 patch |
| R6 Suspense 改写引入 CLS | 中 | `patch_safe=false`，默认 dry-run；LCP 候选仅 advisory |
| R7 深路径丢 TS 类型 | 中 | `patch_safe=false`；优先建议 `optimizePackageImports` |
| R10 动态映射表改写需生成代码 | 中 | `patch_safe=false`；只对字面量分支可枚举的场景给模板，否则纯 advisory |
| T-11 上游指纹滞后 | 中（跨契约） | T-11 记录中 beta0-rules/coverage 的冻结指纹早于本版；由架构师在 T-11 刷新指纹（C-2/C-3 的契约哈希未变） |
| R11 "昂贵"依赖 fixture 校准 | 中 | 只做 advisory；`render_cost` 由 T-16 标注，不进 AST 硬编码 |
| 事实键命名再次变动 | 低 | CR（架构师 + Rust 核心）同步本文、T-08 样例与 T-16 fixture |

## 7. 联署

| 角色 | 结论 | 签名 / 日期 |
|---|---|---|
| 模型（决策树模型工程师） | 12 条选定、分布 6/4/2、自动判定 10 条；事实键已对齐 facts-v0 | 已签 · 2026-12-27 |
| Rust 核心 | facts-v0 §5/§6 已按此 12 条（含 R10 analyzable）冻结；正式签字待回执 | 待签（事实层已对齐） |
