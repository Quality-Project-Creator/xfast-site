# 2027-01-01 G2 规则与模型冻结 · 模型侧真实状态证据

| 项 | 值 |
|---|---|
| 任务 | 2027-01-01 发布日 · G2 规则与模型冻结（14:00）前置状态核对 |
| 出具人 | 模型（决策树模型工程师） |
| 出具时间 | **2027-01-01 08:08 CST（GMT+8）**，距 14:00 G2 约 5 h 52 min |
| 判据原文 | 设计 §7.3：「**12 条命中 fixture；`.xfd` 可加载**」；失败动作「降到 8 条，仍不达标转 alpha」 |
| 核对范围 | `/home/user/xfast` 只读核对：`spec/beta0-rules.md`、`spec/facts-v0.md`、`spec/xfd-header.md`、`tests/fixtures/**`、`dist/`、`tools/`、`design/`、`evidence/` |
| 结论 | **G2 不具备通过条件：2 项判据 0/2 满足。** 契约层（12 条规则 / 45 事实 / `.xfd` 头 1.1.0）已冻结且可核对；交付层（fixture 实件、可执行规则、`.xfd` 产物）为空 |
| M0 状态 | **未开工**（T-26 未签发；08:00 预检 FAIL；仓库根无 `src/`、无根 `Cargo.toml`） |
| 纪律 | 本文件只做核对与判定，**未生成任何模型、规则实现或代码**；所有 PASS 附哈希或命令输出，所有 FAIL 附缺失计数 |

---

## 1. 一句话结论

**「冻结」是真的，「可用」不是。** 12 条规则与 45 个事实键在 2026-12-27 已冻结并保持未改动（`beta0-rules.md` SHA-256 `ac8ada5c…`、`facts-v0.md` `5872c736…`）；但从冻结到今天，**没有一条规则被接线成可执行 predicate，没有一个 fixture 实件落盘，没有一个 `.xfd` 产物存在**。08:08 的 `dist/` 二进制对唯一占位 fixture 输出 `findings: []`、`stacks: []`、`run.id` 全零，且缺 `run.model` 三字段。**对外不得声称模型可用、不得声称 12 条规则可判定。**

---

## 2. 核对方法与证据完整性

- 全部为只读操作；`/home/user/xfast` **不是 git 仓库**，无提交历史可作证，故以文件哈希 + 命令输出为证据。
- 时间边界：本文件是 **08:08 快照**；08:00 预检结果见 `evidence/2027-01-01-preflight-0800.log`（`PREFLIGHT: FAIL`，`org-access` 失败）。
- 被核对文件指纹（SHA-256）：

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `spec/beta0-rules.md` | 12,226 | `ac8ada5c25d1f85ae57da518fb8a560e142c6e74e3d174b9438d25afcaf03297` |
| `spec/facts-v0.md` | 18,453 | `5872c73633c95608422011d03324591f44ade7d82b892a5b5bee1d8904f80047` |
| `spec/xfd-header.md` | 10,425 | `e6b808b0dc855ea9654af505f6baf0615cc24715578466371c6428ca96576aeb` |
| `tests/fixtures/spec/00-overview.md` | 16,419 | `ca9e0504e18494a6a1b1de79e5afc3894e3689d22b9799eaad8d365237f7e752` |
| `tests/fixtures/react-mini/input/App.tsx` | 81 | `9c2362bffdaf75fe9aee240c83f9f1613c889fbeb258eecd9a85f609827e28c5` |
| `dist/xfast-slim-v0.8.0-beta.0-linux-x86_64` | — | `fb601a23c81a73f7130e2e43677ca02c842b90a678aa180ac0bd46022cda8c9c` |

- 三份冻结件 mtime 均为 **2026-12-27**（15:18–15:31），此后无改动痕迹；`react-mini/input/App.tsx` mtime 为 2026-12-27 15:10。
- **状态漂移说明（08:09 复检）**：核对期间 `tools/drill/Cargo.toml` 被并发更新为 `0.8.0-alpha.0`「contract + skeleton preview」骨架（mtime 08:09），`tools/drill/target/.rustc_info.json` 等构建缓存 mtime 08:06–08:09。该并发动作属 alpha.0 骨架准备，**不改变 G2 任何一项**：08:09 复检仍为 `.xfd` 0 个、`expected.*` 0 份、产品 `src/` 0 个。本文件对「发行目录 `dist/` 中 12-30 构建的二进制」的描述以哈希 `fb601a23…` 为准；若今日重建 alpha.0 二进制，其行为见 §3.7 末尾说明。
- **不计入项**：`python3 spec/tools/check_fixture_coverage.py` 退出 0 并打印 `PASS: 12/12 规则覆盖`。该脚本 docstring 明示「不执行 xfast」、只解析 `tests/fixtures/spec/*.md` 与两份 spec 文本，**证明的是规格自洽，不是交付存在**（详见 §3.9）。

---

## 3. 逐项判定

### 3.1 判定总表

| # | 核对项 | 期望（冻结口径） | 实测 | 判定 |
|---|---|---|---|---|
| E1 | 规则条数 | 12 条（`beta0-rules/1.0.0`） | 解析出 12 行，R1–R12 完整 | **PASS** |
| E2 | 规则分布 | async 6 / bundle 4 / rerender 2 | 6 / 4 / 2 | **PASS** |
| E3 | 自动判定条数 | ≥10 条 auto | 10 条 auto（R1–R7、R9、R10、R12），2 条 advisory（R8、R11） | **PASS** |
| E4 | 事实键 | facts-v0 冻结 45 条 | 45 行、45 个唯一键、F01–F45 连续、类型仅 `bool/int/enum` | **PASS** |
| E5 | 规则 × 事实闭合 | 41 规则事实 + 4 Router 事实 = 45 | 12 条规则引用 41 个唯一事实；F02/F03/F05/F06 仅 Router | **PASS** |
| E6 | `.xfd` 头契约 | frozen 1.1.0：512 B、R01–R18、8 错误标识 | 文件存在，frozen 1.1.0，512 B，拒载判据 18 条，错误标识 8 个，`section_count=4` | **PASS** |
| E7 | 12 条命中 fixture | 12/12 在 6 个 fixture 上命中 | **0/12 命中**；无任何 expected，无任何执行结果 | **FAIL** |
| E8 | fixture 实件 | 6 例 / 50 文件 / 14 findings + 1 suppressed | 规则 fixture 目录 **1/6**；实件 **1/50** 文件；`expected.yaml` **0/6**；`expected.findings.json` **0/6** | **FAIL（缺 5 例）** |
| E9 | `.xfd` 可加载 | 存在可被 `model verify` 加载的产物 | **0 个 `.xfd`**；发行二进制无 `model` 子命令（usage 仅 `--version/analyze/licenses`，exit 2） | **FAIL / 缺失** |
| E10 | 模型生成链 | `xfast-modelgen` 可产出 `.xfd`，`model verify` 输出 `model ok: … nodes=<n>` | 仓库无 `xfast-modelgen`、无根 `Cargo.toml`；彩排日志 `could not find Cargo.toml`（exit 101） | **缺失** |
| E11 | 规则接线 / 推理引擎 | 12 条规则有可执行 predicate+guard，`decision_path` 可输出 | 无产品 `src/`；无 `.xfc`；`analyze` 输出 `findings: []`、`stacks: []` | **FAIL** |
| E12 | 训练 / golden / rule_count | 6/6 golden 逐字节；`12 rules` 分布断言 | `expected.yaml` 全缺，golden 无靶子；`tools/ci/rule_count.py` 未交付 | **缺失** |
| E13 | M0 开工门 | T-26 签发后开工 | T-26 ARCH 栏为「预签（条件…）」、PM「待签」；08:00 预检 FAIL；无产品 `src/` | **未开工（FAIL）** |
| E14 | 静态覆盖自检 | —（不计入门禁） | 脚本退出 0，但只校验规格文本 | **PASS（仅规格自洽，不作 G2 证据）** |

**G2 汇总：契约冻结 6/6 PASS；交付判据 0/2（E7、E9 均 FAIL）。**

### 3.2 E1–E3 规则集（PASS，证据）

- 12 条规则 ID 逐条为：`react.async.parallel`、`react.async.cheap_condition_before_await`、`react.async.defer_await`、`react.async.dependencies`、`react.async.api_routes`、`react.async.suspense_boundaries`、`react.bundle.barrel_imports`、`react.bundle.dynamic_imports`、`react.bundle.defer_third_party`、`react.bundle.analyzable_paths`、`react.rerender.memo`、`react.rerender.simple_expression_in_memo`。
- 分布校验：`^| R[0-9]+ | \`react.async` = 6、`react.bundle` = 4、`react.rerender` = 2。
- 冻结语义：条数冻结（12→8 需架构师 + 模型 CR，`beta0-rules.md` §5「实现期红线」）。

### 3.3 E4–E5 事实键（PASS，证据）

- `facts-v0.md` 解析：45 行、45 个唯一键、F01–F45 序号连续、类型集合 `{bool, int, enum}`（`ratio` 保留未用，无 `string`）。
- 覆盖闭合：12 条规则引用 41 个唯一事实；Router 专用 4 个（F02/F03/F05/F06）；合计 45，无孤儿、无遗漏。
- 冻结约束：缺失 ≠ false，按 §2「缺省」落值；改名/改类型 = CR。

### 3.4 E6 `.xfd` 头契约（PASS，证据）

- `spec/xfd-header.md`：`frozen 1.1.0`（CR-005：头长 256→512、拒载 7→18）；`format_version=1` 不变；0–255 字段偏移语义不变；256–511 为 reserved 全 0。
- 拒载判据 `R01–R18` 计 **18** 条；错误标识闭合集 **8** 个；段 `id` 1–4、`section_count=4`。
- 与冻结记录一致：`spec/contract-freeze-record.md` C-3 记 `frozen 1.1.0`，指纹 `e6b808b0…576aeb` 与本次实测一致。

> **注意**：头契约 PASS **只说明「容器规格已定」，不说明「有容器可装」**。G2 判据是 `.xfd` 可加载，不是头文档冻结。

### 3.5 E7–E8 fixture（FAIL：6 例缺 5 例，实件 1/50）

实际目录树（`find tests/fixtures -maxdepth 2 -type d`）：

```text
tests/fixtures/agent-protocol        # 6 个协议 NDJSON 向量，非规则 fixture，不参与 QG2
tests/fixtures/react-mini/input      # 仅 1 个文件
tests/fixtures/spec                  # 7 份规格文档（F1–F7），非输入
```

| 应有 fixture（`00-overview.md` §1） | 规格文件数 | 实际目录 | 实际 input 文件 | expected.yaml | expected.findings.json |
|---|---:|---|---:|---|---|
| `react-mini` | 6 | 存在 | **1**（`App.tsx`，81 B 占位） | 无 | 无 |
| `react-async-waterfall` | 7 | **缺** | 0 | 无 | 无 |
| `react-bundle` | 8 | **缺** | 0 | 无 | 无 |
| `react-rerender` | 8 | **缺** | 0 | 无 | 无 |
| `react-guards` | 10 | **缺** | 0 | 无 | 无 |
| `react-clean` | 5 | **缺** | 0 | 无 | 无 |
| 合计 | **50** | 1/6 | **1/50** | **0/6** | **0/6** |

- 唯一存在的 `tests/fixtures/react-mini/input/App.tsx` 内容为 `export default function App() { return <div>drill placeholder fixture</div>; }`——**是彩排占位，不是 F1 规格要求的 6 文件项目**（F1 要求含 `package.json`、`app/dashboard/page.tsx`、`lib/flags.ts`、`lib/profile.ts` 等）。
- 因此：R1–R12 无任何期望输出，**recall / precision 不可计算**；QG2 的 `6 个 fixture` 样本量实际为 0。
- 规格文档（F1–F7）本身完整且与 T-06/T-06b 对齐，但**规格 ≠ 实件**；本项判 FAIL，不因规格齐全而降级。

### 3.6 E9–E10 `.xfd` 产物与生成链（FAIL / 缺失）

- 全仓 `find . -iname '*.xfd'` = **0**。
- 发行二进制：

```text
$ ./dist/xfast-slim-v0.8.0-beta.0-linux-x86_64 --version
xfast 0.8.0-beta.0 (capacity: contract-preview)
$ ./dist/xfast-slim-v0.8.0-beta.0-linux-x86_64 model verify
usage: xfast [--version|analyze <dir>|licenses] (got: model)
exit=2
```

- 无 `xfast-modelgen` crate、无根 `Cargo.toml`；彩排证据 `evidence/0748-R25-modelgen.log`：`error: could not find Cargo.toml`（exit 101）；`evidence/0748-R26-model-verify.log`：`model` 子命令不存在（exit 2）；`evidence/0749-R30-model-size.log`：「无 .xfd 产物（modelgen 不可用）」。
- 结论：**`.xfd` 可加载判据无被测对象**，不是「加载失败」，是「没有东西可加载」。

### 3.7 E11 规则接线 / 推理引擎（FAIL，0 条可判定）

`analyze` 对唯一占位 fixture 的真实输出（节选）：

```yaml
run:
  id: sha256:0000000000000000000000000000000000000000000000000000000000000000
  mode: analyze
  target: tests/fixtures/react-mini/input
  stacks: []
  offline: true
findings: []
suppressed: []
```

- `findings: []`：即使输入是占位文件，**也无法区分「正确零命中」与「没有规则在跑」**——因为 `stacks: []` 表示 Router 未分流，且无产品 `src/`（仅 `tools/drill/src/main.rs` 骨架）、无 `.xfc` 编译规则。
- **可判定条数 = 0**：判定标准取「有可执行 predicate + guard，且能在 fixture 上产出带 span 的 finding」。当前 12 条规则全部停留在 `beta0-rules.md` 的表格与 `rule-src/samples/*.rule.yaml` 的 9 条通道样例（旁证，非 12 条接线）。
- 附带契约核对：`spec/yaml-v1.schema.json` 的 `run.required` 含 `model`，且 `run.model` 必填 `id/nodes/checksum`（`nodes ≥ 1`）。**12-30 构建的 `dist/` 二进制输出无 `run.model` 字段**，该 YAML 不满足 C-1 绑定；并发更新的 alpha.0 骨架源码已改为输出哨兵 `model.id: none-contract-preview`、`nodes: 1`、空 payload 的 sha256，并在注释中明写「alpha.0 没有模型、不得写成 `xfd-core-*`」——这是诚实的「无模型自陈」，**仍不构成任何可加载模型**。owner：Rust 核心。

### 3.8 E12 golden / rule_count（缺失）

- `tools/ci/golden_check.sh`、`golden_all.sh` 存在，但 `expected.yaml` 全缺 → 无靶子；彩排证据 `evidence/0749-R28-golden.log`：`no golden fixtures found under --subset`。
- `tools/ci/rule_count.py` **未交付**（彩排 `0748-R27-rule-count.log` 记 BLOCKED）；因此「12 rules: async 6 / bundle 4 / rerender 2」没有可执行的机器断言，只能靠人工数文档。
- 本文件 §3.2 的计数即人工复核结果，**不能替代门禁脚本**。

### 3.9 E14 关于静态自检「PASS」的防误用声明

`check_fixture_coverage.py` 退出 0，输出：

```text
F1-react-mini 3 条 / F2 3 条 / F3 4 条 / F4 2 条 / F5 0 条 / F6 0 条 / F7 0 条
合计: 文件 50 / findings 14 / suppressed 1
PASS: 12/12 规则覆盖，事实键与 facts-v0 一致，文件数与计数闭合
```

该脚本检查的是 `tests/fixtures/spec/*.md` 的**声明**（文件数声明 = 表格行、规则覆盖、事实引用合法性），docstring 明确「不执行 xfast」。**它 PASS 与 fixture 实件缺失并不矛盾，不得作为 G2 证据引用。** 这是本日最容易出现的「假绿」，需在 G6 口径审查时明确排除。

### 3.10 E13 M0 未开工（前置事实）

- `design/T-26-M0-start-confirmation.md` §7：架构师栏「**预签（条件：C2 六项 + C3 实名 + K-1…K-6 全关）**」、产品经理「待签（12-31 18:00）」；文件头注明「无本文件签字 = 不开工」。
- `evidence/2027-01-01-preflight-0800.log`：`PREFLIGHT: FAIL`（`org-access` FAIL；`unshare-net` UNVERIFIED）。
- 仓库根无产品 `src/`、无根 `Cargo.toml`（`ls` 均「没有那个文件或目录」）；只有 `tools/drill` 占位 crate，其 `Cargo.toml` 于 08:09 被并发更新为 `0.8.0-alpha.0` 骨架（明确注明「M0 未开工 → 业务代码不得进入 `src/`」）。
- 因此：**M0 未开工是事实，不是判断**；G2 所依赖的「开工后首 90 分钟落 schema / 规则对照表」未发生。

---

## 4. 为何 30 分钟内不可修复

### 4.1 缺口不是「差一条」，而是四层同时为空

| 层 | 应有 | 现有 | 缺口性质 |
|---|---|---|---|
| 契约层 | 12 规则 / 45 事实 / `.xfd` 头 1.1.0 | 全部存在且冻结 | **已完成**（唯一可 PASS 的层） |
| 靶子层 | 6 例 / 50 文件 / 14 findings + 1 suppressed | 1 例 1 文件、0 期望 | 需从零编写并人工校准 |
| 工具层 | extractor（45 事实）、Router、engine、modelgen、model verify、golden、rule_count | 0 项交付 | 需新建 crate 与 CLI 子命令 |
| 接线层 | 12 条 predicate+guard → finding + decision_path | 0 条 | 依赖工具层，无法并行跳过 |

### 4.2 工作量级（按可数对象，不按乐观估计）

- **50 个 fixture 输入文件** + **12 份期望文件**（6×`expected.yaml` + 6×`expected.findings.json`）+ **14 findings / 1 suppressed 的逐条锚点行**；
- **45 个事实的抽取实现**（其中 F08/F18/F21 等需绑定引用图与支配分支分析，非单点 AST 匹配）；
- **12 条规则的 predicate + guard + 冲突抑制**（含 A5 `memoization` 裁决、R4/R5 互斥判据）；
- **`.xfd` 三段实现**：writer（512 B 头 + 4 段表 + 节点 16 B）、loader（R01–R18 拒载 + 8 错误标识）、`model verify` 输出契约；
- **训练/生成记录**：树结构（Router + Discriminator ≈1.5–2k 节点）、`leaf_payload`/`string_table` 编码、C-1 三字段绑定；
- **门禁脚本**：`rule_count.py`、golden 逐字节比对、6 例 recall/precision 计算。

### 4.3 依赖链是串行跨角色的，不是单人可以压缩的

`测试（fixture 实件）` → `Rust 核心（extractor + engine + CLI）` → `模型（规则接线 + 树/生成记录）` → `构建发布（modelgen + verify 集成）` → `QA（golden + QG2 判定）`。任一环缺失，后一环无法开始；30 分钟内连一轮「实件 → 抽取 → 判定 → 回归」闭环都跑不完，更不可能产出可加载的 `.xfd`（其前置是树已生成、语料哈希已绑定、C-1 三字段一致）。

叠加约束：**M0 未开工**，产品 `src/` 尚不存在；按 Q10 边界，产品 crate 需开工后才能落库。即使 08:08 立即开工，也要先补 T-26 签发与预检失败项（`org-access`），再走上述链条——**14:00 前完成不具备条件，30 分钟窗口内更不可能**。

### 4.4 设计内置的「降到 8 条」也救不了 G2

- 12→8 本身需**架构师 + 模型 CR** 并改 `beta0-rules` 版本号（`beta0-rules.md` §5 实现期红线）；30 分钟内完成 CR 流程已不现实。
- 更关键：降条数只减少 predicate 数量，**不产生 fixture 实件、不产生 extractor、不产生 `.xfd`**。G2 的两项判据（命中 fixture、`.xfd` 可加载）依然 0/2。
- 因此 **8 条路径同样不达标**；按设计 §7.3，唯一出口是 `alpha.0`。

### 4.5 30 分钟内唯一诚实的动作

不是「补一个能跑但假绿的结果」，而是：**在 14:00 G2 当场判 FAIL、登记缺口与 owner、把降级决策交给 20:30 G6 的唯一签发人（ARCH）**，并按 `docs/announcements/release-alpha-degraded.md` 填实四项必填事实。任何「用占位 fixture 跑出 0 findings 就当规则通过」的做法，都违反 QG7 与 F-13 纪律。

---

## 5. 对 `alpha.0` 诚实口径的约束

> 原则：**降口径，不降诚实**。规则集「冻结」可以说；「可判定」「可用」「已加载模型」不可以说。

### 5.1 禁止表述（逐条对应证据）

| # | 禁止表述 | 原因 / 证据 |
|---|---|---|
| N1 | 「React 12 条规则**可判定**」 | 0 条接线；`analyze` `findings: []`、`stacks: []`；无产品 `src/`、无 `.xfc` |
| N2 | 「12 条规则**命中** fixture」/「QG2 通过」/「recall ≥ 0.90、precision ≥ 0.95」 | fixture 实件 1/50、期望 0/12、命中 0/12，指标不可计算 |
| N3 | 「`.xfd` **可加载**」/「模型 Router + Discriminator ≈1.5–2k 节点」/「`decision_path` 可输出」 | 全仓 0 个 `.xfd`；二进制无 `model` 子命令；无 modelgen |
| N4 | 「contract + skeleton preview」中的 skeleton 指**含模型骨架** | skeleton 仅指 CLI/契约壳；模型产物不存在 |
| N5 | 用 `check_fixture_coverage.py` 的 `PASS` 证明规则可判定 | 该脚本只读规格文本、不执行 `xfast`（§3.9） |
| N6 | 把本版称作 `beta` / 「完整 beta」/「判据已调整」 | 公告模板 §7 禁用表述；判据不可调 |
| N7 | 「6 个 fixture 已就绪」/「差 6 例」以外的乐观改写 | 实际缺 5 个目录；`react-mini` 仅有 1 个占位文件，也非规格要求的 6 文件 |

### 5.2 必须表述（可直接粘贴进 Release 正文）

```text
规则集 12 条（beta0-rules/1.0.0）：仅完成条数与事实键冻结，未接线，0 条可判定。
本版不含 .xfd 模型产物；无 xfast-modelgen / model verify；decision_path 不可用。
QG2 未通过：6 个 fixture 缺 5 个目录，0 份 expected.yaml；recall/precision 不可计算。
分析输出为合法 YAML 骨架，但 findings 恒为空（无规则在跑），不得据此认为代码无问题。
无 apply / 无 verify / 无 ledger；仅只读报告。
```

要点：
1. **「12 条」只能与「冻结」连用，不能与「可判定/可用/命中」连用。**
2. **「0 条可判定」必须显式写出**，避免读者把 `findings: []` 理解为「代码干净」。
3. 公告模板 §4 的必须句「规则集 12 条、无 apply/verify」需**加限定**为「规则集 12 条（已冻结、未接线、0 条可判定）、无 apply/verify」；模板 §3 一句话版的「React 12 条规则可判定」**必须删除或改写**。
4. 模板 §1 第 4 项「实际规则条数」填 **12（冻结）/ 0（可判定）**，不得只填 12 造成能力误读。
5. 模板 §2「本版真实能力」不得出现「用决策森林做扫描 → 定位 → 建议」的现在时描述；应改为「本版为契约与管线预览，决策森林与规则判定在 beta.1 交付」。

### 5.3 口径责任

| 角色 | 责任 |
|---|---|
| 模型（本文件出具人） | 规则/事实/`.xfd` 头三类表述的事实准确性；「0 条可判定」不得被改写 |
| PM | 按 §5.2 撰稿；模板 §3 一句话版与 §4 必须句的限定改写 |
| QA + PM | QG7 逐条核对 §5.1 禁用项；确认未把 `check_fixture_coverage.py` PASS 当证据 |
| ARCH | 20:30 G6 唯一签发；确认失败门 = QG2、证据 = 本文件 + `0748-R25/R26` 日志 |

---

## 6. beta.1 输入清单（owner / 优先级 / 完成判据）

> 说明：以下为**输入项**（需要谁产出什么），不是排期承诺；不改动已冻结的契约（`.xfd` 头 1.1.0、facts-v0 语义、12 条条数）。

### 6.1 P0（不完成则 beta.1 仍然不可判定）

| # | 输入项 | 现状 | owner | 优先级 | 完成判据（可机器验证） |
|---|---|---|---|---|---|
| B1 | 6 个 fixture 实件：`react-mini` 补齐至 6 文件，新建 `react-async-waterfall`/`react-bundle`/`react-rerender`/`react-guards`/`react-clean` | 1 例 1 文件；5 目录缺 | 测试 | **P0** | 目录 6/6；input 合计 50 文件；含 1 个零 findings 反例；每例 ≤10 文件 |
| B2 | 12 份期望文件：6×`expected.yaml` + 6×`expected.findings.json`，含 14 findings / 1 suppressed 的锚点行 | 0/12 | 测试 | **P0** | `(file,line,rule)` 升序；`impact_source`/`confidence`/`patch` 形态逐条断言；两次运行逐字节相同 |
| B3 | 事实抽取器 F01–F45（AST + 绑定引用图 + 控制流） | 无实现 | Rust 核心 | **P0** | 45/45 事实有单测；缺失按 facts-v0 §2 缺省落值；`F19≤F07`、`F21≤F07` 自检；span 去重 |
| B4 | 12 条规则接线（predicate + guard + 冲突抑制） | 0/12 | 模型 + Rust 核心 | **P0** | 12/12 在 B1 上命中；10 条 auto `confidence=1.0`；R8/R11 ∈[0.60,0.95]；A5 抑制 1 条 |
| B5 | Router + 推理引擎 + `decision_path` | 无实现；`stacks: []` | Rust 核心 | **P0** | 每条 finding 有非空决策路径；`--max-threads 1/4` 输出一致；≤1 µs/次 |
| B6 | `xfast-modelgen` + `.xfd` writer/loader + `model verify` | 0 项 | 模型 + Rust 核心 | **P0** | 512 B 头；R01–R18 全拒载；8 错误标识闭合；`model ok: xfd-core-0.8.0 … nodes=<n>` |
| B7 | YAML `run.model{id,nodes,checksum}` 与头一致（C-1） | 当前输出缺该字段 | Rust 核心 | **P0** | schema 通过；三字段与头逐字节一致 |
| B8 | golden + `rule_count.py` 门禁脚本 | 脚本缺；无靶子 | 测试 + 构建发布 | **P0** | 6/6 逐字节；`12 rules: async 6 / bundle 4 / rerender 2` 可断言；缺件必红 |
| B9 | 覆盖自检升级：从「只读规格文本」改为校验真实 fixture 目录 | 现有脚本会假绿 | 测试 | **P0** | 5 个目录缺失、0 份 expected 时必须退出非 0 |

### 6.2 P1（决定质量与可解释性，不阻塞「能判定」）

| # | 输入项 | 现状 | owner | 优先级 | 完成判据 |
|---|---|---|---|---|---|
| B10 | 树结构生成：Router + React Discriminator（≈1.5–2k 节点）及 `leaf_payload`/`string_table` 编码 | 无 | 模型 | **P1** | 节点数与头 `nodes` 一致；规则/文案/模板索引落在段内（R18） |
| B11 | C-7 生成记录（树/向量/哈希链/环境三档/12 问） | 草案 draft.5 未登记 | 模型 | **P1** | 过 generation-record schema；绑定三锚；12/12 盲测可复算 |
| B12 | `render_cost` 校准数据（F29）与 R11 advisory 阈值 | 无标注 | 模型 + 测试 | **P1** | F4 的 `high` 可被判出；R11 不参与冲突裁决（只用 A 级事实） |
| B13 | 低端设备性能基线（2C4G、冷启动、模型体积构成） | 仅 Linux 占位读数 | Rust 核心 + 构建发布 | **P1** | 1 µs/次与体积来源可复算；超 8 MiB 时按 ADR-013 处置 |
| B14 | 事实键 beta.1 扩展（web/rn/swiftui/python） | 未冻结 | Rust 核心 + 架构师 | **P1** | 只增不改；新增事实不改既有 pred/guard |
| B15 | C-2 判据收窄：明确「beta.0 规则的 fact 必须在 facts-v0 内」 | X1 未裁决 | 架构师 | **P1** | T-11 C-2 核对不再误判 7 条非 React 样例 |

### 6.3 P2（口径与流程，避免再次「冻结但不可用」）

| # | 输入项 | 现状 | owner | 优先级 | 完成判据 |
|---|---|---|---|---|---|
| B16 | 若仍考虑 8 条降级：独立 CR（版本号 + 架构师/模型联署）并同步 fixture 期望 | 未发起 | 架构师 + 模型 | **P2** | CR 可查；`beta0-rules` 版本号更新；12→8 的期望只删不增 |
| B17 | 门禁「文档冻结 ≠ 交付可用」检查项：G2 判据拆成「契约冻结」与「可执行证据」两栏 | 当前易混淆 | 架构师 + QA | **P2** | G2 记录必须同时有 fixture 命中输出与 `model ok` 行，仅文档不得判绿 |
| B18 | 本文件缺口登记同步至交接单阻塞项与 `dress-rehearsal-findings` | 未登记 | 模型 + PM | **P2** | 每条缺口有 owner/判据/跟踪 issue |

---

## 7. 自检与复核

- [x] 未生成模型、规则实现或代码；仅产出本 Markdown。
- [x] 每个 PASS 有解析计数或 SHA-256；每个 FAIL 有缺失计数（1/6、1/50、0/12、0 个 `.xfd`）。
- [x] 明确排除 `check_fixture_coverage.py` 的假绿，未把它计入 G2。
- [x] 结论与设计 §7.3 判据逐字对齐（「12 条命中 fixture；`.xfd` 可加载」）。
- [x] alpha.0 口径给出「禁止 / 必须」两栏，并指出公告模板 §3、§4 需改写处。
- [x] 90 秒可复核命令：见 §2 哈希表 + §3.5 目录树 + §3.6 二进制两条命令 + §3.7 `analyze` 输出。

**待复核（不阻塞本文件生效）**：ARCH 确认 G2 判 FAIL 的时刻与措辞；QA 确认 §5.1 N5（静态自检不引用）；PM 确认 §5.2 文本进入 alpha.0 稿件。
