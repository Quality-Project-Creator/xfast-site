# Xfast 事实键冻结表 v0（facts-v0）

| 项 | 值 |
|---|---|
| 任务 | T-06b（事实键冻结） |
| 版本 | **facts-v0 — FROZEN** |
| 冻结时点 | 2026-12-27（提前冻结；计划冻结门 2026-12-28 20:00 GMT+8） |
| owner | Rust 核心（契约联署：架构师） |
| 上游 | `spec/beta0-rules.md`（模型，`beta0-rules/1.0.0`，R1–R12） |
| 范围 | **beta.0 的 12 条 React 规则所需事实**；web/rn/swiftui/python 事实属 beta.1，不在此表 |
| 变更 | 冻结后改名/改类型/改语义 = CR（架构师 + Rust 核心）；只增字段不改语义；新增事实不得改变既有规则 pred/guard |

## 1. 命名与类型规则

1. 形态：`<domain>.<subject>.<predicate>`，全小写、纯 ASCII、点分；段内允许 `_`，不允许连字符/大写。
2. `domain` 取设计 §5.3 命名空间：`repo | web | react | rn | swift | py | perf | hist`；语言级事实用 `js.*`（await/import/hook 结构），JSX 结构用 `jsx.*`，框架级用 `react.*`。**本表用到** `js | jsx | repo | react` 四个域。
3. `kind` 四种：`bool | int | ratio | enum`。
   - `int`：非负整数（T-06 草案的 `u16/u32` 统一收敛为 `int`，存储 `u32`）。
   - `ratio` ∈ [0.0, 1.0]；本表不使用，保留给 beta.1。
   - 无 `string`：需要字符串比较的一律收敛为 `enum`，枚举必须含 `other`/`unknown` 兜底值。
4. 缺省语义：事实缺失 ≠ false。抽取器必须显式写值；无法判定时按 §2 `缺省` 列落值，并置该事实 `confidence < 1.0`。
5. 置信度：AST 确定 = 1.0；启发式按规则降级。规则置信度 = min(所用事实 confidence)，再由规则自身的估算因子修正。
6. span：每条事实带 `{file,line,column}`（1 基），指向触发该事实的最小 AST 节点；同键多实例由 FactSink 按 span 去重。
7. 存储（实现约束，供 T-13 参考）：bool → `u64` 位图（45 个事实 = 1 个字覆盖）；int/ratio → `f32` 数组（int 上限 2^24 足够）；enum → `u8` 码点。禁止运行时字符串比较。

## 2. 冻结事实表（45 条）

> `#` 为事实序号（F01…F45），评审与 fixture 引用用序号，代码引用用事实名。
> `消费者`：`R#` = `beta0-rules.md` §2 规则；`RT` = Router（L1）。
> `缺省`：抽取失败/信息不足时的落值，**不得**用缺失代替。

### 2.1 `repo.*`（6 条）

| # | 事实键 | 类型 | 语义 | 抽取来源 | 消费者 | 缺省 |
|---|---|---|---|---|---|---|
| F01 | `repo.build.framework` | enum | 构建框架：`next` / `vite` / `cra` / `remix` / `unknown` | `package.json` deps + `next.config.*` / `vite.config.*` / `remix.config.*` 存在性 | R5、R7、R9、RT | `unknown` |
| F02 | `repo.build.next` | bool | 是否 Next.js 项目（Router 分流用） | 同 F01，`framework==next` | RT | `false` |
| F03 | `repo.stack.react` | bool | 依赖含 `react` 且版本 ≥18 | `package.json` dependencies/devDependencies | RT | `false` |
| F04 | `repo.react.compiler_enabled` | bool | React Compiler 已启用 | `babel-plugin-react-compiler` / `react-compiler-runtime`；`next.config.*` 的 `experimental.reactCompiler` | R11、R12 | `false` |
| F05 | `repo.size.bucket` | enum | 仓库规模：`small`(<200 文件) / `medium`(<2000) / `large`(≥2000) | 扫描阶段文件计数（跳过 `.git`/`node_modules`/`build`/`dist`） | RT | `small` |
| F06 | `repo.has_tests` | bool | 存在测试目录/测试依赖 | `**/*.test.*`、`**/*.spec.*`、`__tests__/`、`vitest`/`jest` | RT | `false` |

### 2.2 `js.await.*` / `js.async.*`（16 条）

| # | 事实键 | 类型 | 语义 | 抽取来源 | 消费者 | 缺省 |
|---|---|---|---|---|---|---|
| F07 | `js.async.await_count` | int | 当前函数作用域内 `AwaitExpr` 总数 | 函数体 AST 遍历（含嵌套块，不含嵌套函数） | R1、R3、R5 | `0` |
| F08 | `js.await.sequence_independent` | bool | 同一 Block 内存在 ≥2 个两两数据独立的串行 await | `AwaitExpr` + 变量定义-使用分析（同 Block） | R1 | `false`（无法证明独立即 false） |
| F09 | `js.await.has_dependency` | bool | 后一个 await 的 callee/实参引用了前一个 await 的绑定 | 绑定引用图 | R1（guard） | `true`（保守：视为有依赖） |
| F10 | `js.await.in_loop` | bool | await 位于 `for/while/do/for-in/for-of` 体内 | AST 祖先链 | R1、R3、R5（guard） | `false` |
| F11 | `js.await.same_try_block` | bool | 参与判定的多个 await 位于同一 `try` 块 | AST 最近 `TryStmt` 祖先 | R1（guard） | `false` |
| F12 | `js.await.flag_guard_order` | enum | `await_first`（先 await 后判）/ `guard_first`（先判后 await）/ `none` | `VariableDeclarator(AwaitExpr)` + 后续 `IfStmt.test` 的 `&&` 结构 | R2 | `none` |
| F13 | `js.await.flag_guard_cheap_operand` | bool | 复合条件另一操作数为廉价同步条件（标识符/成员访问，无 `CallExpr`/`AwaitExpr`） | `IfStmt.test` 操作数 AST 形状 | R2 | `false` |
| F14 | `js.await.flag_guard_operand_independent` | bool | 廉价操作数不依赖 await 结果、也不依赖前序副作用 | 操作数内绑定引用 | R2（guard） | `false`（保守：视为依赖 → 不报） |
| F15 | `js.await.binding_branch_use_count` | int | await 绑定的分支内引用次数（同一 If 分支合并计 1） | 绑定引用 + 支配分支分析 | R3 | `0` |
| F16 | `js.await.guard_before_use` | bool | 使用该绑定的 If 之前存在不使用该绑定的提前 `return`/`throw` | 控制流顺序 + 绑定引用集合 | R3 | `false` |
| F17 | `js.await.promise_all_arg_count` | int | `Promise.all([...])` 数组元素个数 | `CallExpr(callee=Promise.all)` 第一实参 | R4 | `0` |
| F18 | `js.await.promise_all_then_independent` | bool | `await Promise.all(...)` 解构后，同 Block 仍有实参不引用其绑定的 await | 绑定引用图（同 Block） | R4 | `false` |
| F19 | `js.await.independent_tail_count` | int | 上述「独立尾部 await」数量 | 同 F18 | R4 | `0` |
| F20 | `js.await.uses_better_all` | bool | 已导入 `better-all`，或已手写 promise 预启动模式 | `ImportDeclaration` source + `const p = fn(); await Promise.all([p,...])` 形状 | R4（guard） | `false` |
| F21 | `js.await.waterfall_chain_length` | int | 函数内串行 await 依赖链长度（后一调用实参引用前一绑定） | 绑定引用图（函数作用域） | R5 | `0` |
| F22 | `js.await.parallelizable_prefix` | bool | 串行链中存在「实参不依赖前序结果」的调用，可提前启动 | 绑定引用图 + 实参集合 | R5 | `false` |

### 2.3 `react.route.*` / `react.component.*` / `react.jsx.*`（8 条）

| # | 事实键 | 类型 | 语义 | 抽取来源 | 消费者 | 缺省 |
|---|---|---|---|---|---|---|
| F23 | `react.route.handler` | bool | 当前函数为 Route Handler（导出 GET/POST/…）或 `'use server'` Server Action | 文件路径 + 导出名 + `'use server'` 指令 | R5 | `false` |
| F24 | `react.component.async_server` | bool | 当前函数为 async 组件（返回 JSX，文件无 `'use client'`） | 函数 `async` 标记 + 返回值含 JSX + 文件指令 | R6 | `false` |
| F25 | `react.component.awaits_before_jsx` | bool | 首个 `return <JSX>` 之前存在 `AwaitExpr` | 函数体语句顺序 | R6 | `false` |
| F26 | `react.jsx.suspense_boundary_in_file` | bool | 同文件内存在包裹该组件的 `<Suspense>`（beta.0 仅同文件） | JSX 祖先链（同文件） | R6（guard） | `false`（file 级近似） |
| F27 | `react.component.expensive_before_early_return` | bool | 早退 guard 之前存在 JSX/对象构造/重计算 | 函数体语句顺序 + guard 检测 | R11 | `false` |
| F28 | `react.component.work_in_usememo` | bool | 该昂贵工作已包在 `useMemo`/`useCallback` 内 | `CallExpr(callee=useMemo\|useCallback)` 包裹 | R11 | `false` |
| F29 | `react.component.render_cost` | enum | 渲染成本：`low` / `medium` / `high`（信号：循环/map、重函数调用、大对象字面量、JSX 深度 ≥3；≥2 信号 = high） | 组件函数体 AST 统计 + fixture 校准 | R11 | `low` |
| F30 | `react.component.memoized` | bool | 组件已被 `memo()` 包裹 | `CallExpr(callee=memo)` 包裹组件声明/导出 | R11（guard） | `false` |

### 2.4 `js.import.*` / `react.import.*` / `react.fs.*` / `react.file.*`（10 条）

| # | 事实键 | 类型 | 语义 | 抽取来源 | 消费者 | 缺省 |
|---|---|---|---|---|---|---|
| F31 | `js.import.barrel_package` | bool | import source 命中冻结 barrel 包清单，或解析到本地 `index` 再导出 | `ImportDeclaration.source` + `RepoIndex` 模块解析 | R7 | `false` |
| F32 | `react.import.named_from_barrel_count` | int | 从该 barrel 命名导入（`ImportSpecifier`）的符号数 | `ImportDeclaration.specifiers` | R7 | `0` |
| F33 | `repo.build.optimize_package_imports` | bool | Next `experimental.optimizePackageImports` 已包含当前 import 的包 | `next.config.{js,mjs,ts}` 静态解析（仅字面量数组） | R7（guard） | `false` |
| F34 | `react.import.heavy_static` | bool | 静态 import 命中重型模块清单（§4.1），或路径含 `monaco/editor/chart/pdf/three` 且文件客户端可达 | `ImportDeclaration` + 文件 `'use client'` | R8 | `false` |
| F35 | `react.import.dynamic_wrapped` | bool | 该模块已被 `next/dynamic` / `React.lazy` / 动态 `import()` 包裹 | `CallExpr(callee=dynamic\|lazy)` / `ImportCall` 指向同模块 | R8、R9（guard） | `false` |
| F36 | `react.import.third_party_noncritical` | bool | import source 命中非关键三方清单（§4.2） | `ImportDeclaration.source` | R9 | `false` |
| F37 | `react.file.is_root_layout` | bool | 文件为 `app/layout.*` / `app/**/layout.*` 根布局或 `pages/_app.*` | 路径匹配 | R9 | `false` |
| F38 | `react.import.dynamic_nonliteral` | bool | `import(expr)` 实参不是字符串字面量 | `ImportCall` 第一实参 AST | R10 | `false` |
| F39 | `react.import.dynamic_literal_map` | bool | 实参为「值为 `() => import('./literal')` 的 const 对象」成员访问 | `MemberExpr` + 对象声明解析 | R10（guard） | `false` |
| F40 | `react.fs.path_variable_segment` | bool | `path.join/resolve`、`fs.*` 实参含非字面量拼接段 | `CallExpr` 实参 AST | R10 | `false` |

### 2.5 `react.hook.*`（5 条）

| # | 事实键 | 类型 | 语义 | 抽取来源 | 消费者 | 缺省 |
|---|---|---|---|---|---|---|
| F41 | `react.hook.usememo` | bool | 当前 hook 调用为 `useMemo` | `CallExpr(callee=useMemo)` | R12 | `false` |
| F42 | `react.hook.body_operator_count` | int | `useMemo` 回调体单返回表达式的运算符个数（`&& \|\| ! ?: 算术 比较`） | 回调体表达式树遍历 | R12 | `0` |
| F43 | `react.hook.body_primitive_result` | bool | 回调返回原始值（bool/number/string）；有 TS 类型按类型，否则按表达式形状推断 | TS 类型 + 表达式形状 | R12 | `false`（保守：不报） |
| F44 | `react.hook.deps_primitive` | bool | 依赖数组元素全为标识符/成员访问（原始值），不含对象/数组字面量/调用 | 第二实参 `ArrayExpr` 元素 AST | R12 | `false` |
| F45 | `react.hook.body_calls_function` | bool | 回调体内含 `CallExpr`/`NewExpr`（可能昂贵，禁止判为简单表达式） | 回调体表达式树遍历 | R12（guard） | `true`（保守：不报） |

## 3. 类型与取值范围约束

| 事实组 | 约束 |
|---|---|
| 计数类（F07/15/17/19/21/32/42） | `int ≥ 0`；`F19 ≤ F07`、`F21 ≤ F07`（抽取器自检，违反视为抽取 bug：丢弃该文件事实并记 `extract_error`） |
| 布尔类 | 只有 `true/false`；**不得用缺失代替 false**（缺失按 §2 缺省列落值） |
| 枚举类（F01/F05/F12/F29） | 只允许 §2 声明值；未知落 `unknown`/`small`/`none`/`low` |
| 比值类 | beta.0 无 `ratio` 事实（`confidence` 是 finding 字段，不是事实）；类型保留给 beta.1 |
| 版本类 | 不引入字符串事实；版本需求由 `repo.build.framework` + Router 内部规则处理 |

## 4. 冻结清单（规则引用，随 manifest 版本）

### 4.1 重型模块清单（F34 用）

`monaco-editor`、`@monaco-editor/*`、`echarts`、`chart.js`、`three`、`@react-three/*`、`pdfjs-dist`、`@tiptap/*`、`mapbox-gl`、`leaflet`。

### 4.2 非关键三方清单（F36 用）

`@vercel/analytics`、`@vercel/speed-insights`、`react-ga*`、`gtag`、`mixpanel*`、`posthog-js`、`amplitude*`、`logrocket`、`@sentry/*`、`datadog-*`。
（`@sentry/*` 用于 ErrorBoundary 必需路径时，需文件级豁免注释 `// xfast: defer-ok`。）

### 4.3 barrel 包清单（F31 用）

`lucide-react`、`@mui/material`、`@mui/icons-material`、`@tabler/icons-react`、`react-icons`、`@headlessui/react`、`@radix-ui/react-*`、`lodash`、`ramda`、`date-fns`、`rxjs`、`react-use`。

> 三份清单随 `spec/corpus-manifest.yaml` 版本一起冻结；新增包属"只增字段不改语义"，但须同 PR 更新本文件 §4 与 T-16 期望，否则 QG2 视为回归。

## 5. 规则 × 事实 覆盖矩阵（验收：无遗漏、无孤儿）

| 事实 | R1 | R2 | R3 | R4 | R5 | R6 | R7 | R8 | R9 | R10 | R11 | R12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F01 `repo.build.framework` | | | | | ● | | ● | | ● | | | |
| F04 `repo.react.compiler_enabled` | | | | | | | | | | | ● | ● |
| F07 `js.async.await_count` | ● | | ● | | ● | | | | | | | |
| F08 `js.await.sequence_independent` | ● | | | | | | | | | | | |
| F09 `js.await.has_dependency` | ● | | | | | | | | | | | |
| F10 `js.await.in_loop` | ● | | ● | | ● | | | | | | | |
| F11 `js.await.same_try_block` | ● | | | | | | | | | | | |
| F12 `js.await.flag_guard_order` | | ● | | | | | | | | | | |
| F13 `js.await.flag_guard_cheap_operand` | | ● | | | | | | | | | | |
| F14 `js.await.flag_guard_operand_independent` | | ● | | | | | | | | | | |
| F15 `js.await.binding_branch_use_count` | | | ● | | | | | | | | | |
| F16 `js.await.guard_before_use` | | | ● | | | | | | | | | |
| F17 `js.await.promise_all_arg_count` | | | | ● | | | | | | | | |
| F18 `js.await.promise_all_then_independent` | | | | ● | | | | | | | | |
| F19 `js.await.independent_tail_count` | | | | ● | | | | | | | | |
| F20 `js.await.uses_better_all` | | | | ● | | | | | | | | |
| F21 `js.await.waterfall_chain_length` | | | | | ● | | | | | | | |
| F22 `js.await.parallelizable_prefix` | | | | | ● | | | | | | | |
| F23 `react.route.handler` | | | | | ● | | | | | | | |
| F24 `react.component.async_server` | | | | | | ● | | | | | | |
| F25 `react.component.awaits_before_jsx` | | | | | | ● | | | | | | |
| F26 `react.jsx.suspense_boundary_in_file` | | | | | | ● | | | | | | |
| F27 `react.component.expensive_before_early_return` | | | | | | | | | | | ● | |
| F28 `react.component.work_in_usememo` | | | | | | | | | | | ● | |
| F29 `react.component.render_cost` | | | | | | | | | | | ● | |
| F30 `react.component.memoized` | | | | | | | | | | | ● | |
| F31 `js.import.barrel_package` | | | | | | | ● | | | | | |
| F32 `react.import.named_from_barrel_count` | | | | | | | ● | | | | | |
| F33 `repo.build.optimize_package_imports` | | | | | | | ● | | | | | |
| F34 `react.import.heavy_static` | | | | | | | | ● | | | | |
| F35 `react.import.dynamic_wrapped` | | | | | | | | ● | ● | | | |
| F36 `react.import.third_party_noncritical` | | | | | | | | | ● | | | |
| F37 `react.file.is_root_layout` | | | | | | | | | ● | | | |
| F38 `react.import.dynamic_nonliteral` | | | | | | | | | | ● | | |
| F39 `react.import.dynamic_literal_map` | | | | | | | | | | ● | | |
| F40 `react.fs.path_variable_segment` | | | | | | | | | | ● | | |
| F41 `react.hook.usememo` | | | | | | | | | | | | ● |
| F42 `react.hook.body_operator_count` | | | | | | | | | | | | ● |
| F43 `react.hook.body_primitive_result` | | | | | | | | | | | | ● |
| F44 `react.hook.deps_primitive` | | | | | | | | | | | | ● |
| F45 `react.hook.body_calls_function` | | | | | | | | | | | | ● |

自检：**12/12 规则 ≥2 个事实**；**45/45 事实至少 1 个消费者**（F02/F03/F05/F06 仅由 Router 消费，其余 41 个均有规则消费者）；去重后 45 个唯一键；无孤儿键。

## 6. 与 T-06 / T-08 的一致性声明

- `beta0-rules.md` §2 的 12 条规则引用的所有事实（含 guard）全部出现在本表，编号与 §5 矩阵逐格一致；**41 个规则事实 + 4 个 Router 专用事实 = 45**。
- 与 T-08 已交付 Rule IR 样例共享的 5 个键保留样例拼写：`js.await.sequence_independent`、`js.async.await_count`、`js.await.has_dependency`、`js.import.barrel_package`、`repo.build.optimize_package_imports`；`rule-src/samples/*` 无需改名。
- 类型全部闭合：无 `TODO`、无 `string`；枚举值在 §2 声明。
- 规则 ID 与条数完全取自 `beta0-rules/1.0.0`（含 R10 `react.bundle.analyzable_paths`、R2 长名 `react.async.cheap_condition_before_await`），本表未新增/删除规则。

## 7. 已知风险 / 跨契约待裁决

| # | 问题 | 影响 | 建议处置 |
|---|---|---|---|
| X1 | T-11 冻结卡 C-2 写"`predicates[].fact` 必须在 `facts-v0.md` 内"，但 T-08 的 9 条样例含 rn/web/db/py/swift 事实，本表只覆盖 beta.0 React | T-11 的 C-2 核对会误判 7 条非 React 样例"越界" | 架构师在 T-11 将 C-2 判据限定为"**beta.0 规则**的 fact 必须在 facts-v0 内"；或另建 `facts-beta1.md`。**不改本表范围**（T-06b 只对 12 条 React 规则负责） |
| X2 | 中文文案与技术术语 | 无 | 事实名/枚举值全英文；本文档为中文说明，不影响契约 |
| X3 | `repo.*` 仅 6 条、无版本事实 | R8（Next 版本差异）需在 Router 内部处理 | beta.1 再增版本事实；beta.0 由 `repo.build.framework` 粗分流 |

## 8. 变更控制

| 变更 | 审批 | 生效条件 |
|---|---|---|
| 新增事实（不影响既有 pred/guard） | Rust 核心 + 架构师 | 更新本表 §2/§5，版本记 `facts-v0.x` |
| 改名/改类型/改缺省语义 | 架构师 + Rust 核心联署（CR） | 同步 `beta0-rules.md`、T-08 样例与 T-16 fixture；旧名保留一版别名 |
| 删除事实 | 不允许（v0 内） | 只能标 `deprecated`，beta.1 再删 |

### changelog

- 2026-12-27：facts-v0 首次冻结；45 条事实，对应 `beta0-rules/1.0.0` 的 R1–R12；5 个与 T-08 样例共享的键保留原拼写（F07/F08/F09/F31/F33）。
