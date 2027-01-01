# rattle → Rust 交接契约 v1.0.0-draft

> 依据：变更提案 §7。状态 draft（CR-010）。
> 背景：模型工程师先用 `anthropics/rattle` 打通决策树开发，再由 Rust 核心重写。
> **用户已澄清**：所谓「语言可直接互通」指 **rattle 与 Rust**，不是 Python 与 Rust。
> **Q-01 已完成**（只读调研，无开发）→ 判定 **形态-2 变体**，采纳 **方案 A′（仅产物交接）**；D/B/C 否决。判定与依据见 §1–§2。
> 原始报告：`/home/user/rattle-调研报告.md`（26,237 B，MD5 `f1a1800a609f9073a937dc1147aa895e`，已核对）。§1 六条事实与报告一致；H-9 字段清单已按报告 §5–§6 的构建/运行事实细化（见 §3.3）。

---

## 1. Q-01 调研结论（事实）

| # | 事实 | 对本项目的含义 |
|---|---|---|
| F1 | rattle 是 Anthropic 的 **Rust 风格、依赖类型研究语言**（方言）；编译器**自举**（首阶段由 AnTT 编译，AnTT 为 Rust，1.24 M 行）；x86/Linux 模型用 **Lean 4 + AnTT** | 「像 Rust」≠「是 Rust」：`.rs` 方言不能进 cargo 构建；它是**语言 + 验证工具链**，不是决策树库——树需我们自写生成程序 |
| F2 | 许可 **Apache-2.0**（`third_party/` 与部分 NOTICE 覆盖件保留原许可：MIT/Unlicense/0BSD/Unicode v3/Intel XED/Lean 4 等） | 法律上允许改编与再分发；本项目只取数据、不分发其二进制，故不触发 NOTICE 随附义务；**但许可不是可用性** |
| F3 | **无 release、无 CI**（无 `.github/`），单次提交 `3237c149…`（Initial release, 2026-12-17），标注 research preview / **not maintained**、未做安全审计 | 不可作为依赖源：无版本、无回归保障、无安全响应；版本只能靠 commit 锚定 |
| F4 | **自举**需联网 **4–6 h / 12 核 / 32 GiB**（有编译器后重建 ~45 min；测试需 ~100 GB 磁盘）；仓库无 `vendor/`、无预编译件、无 release | 不可能进 CI（三平台、离线约束）；普通开发机难以复现；**但已构建的二进制可离线运行**（见 §2.3） |
| F5 | 产物**仅 x86-64 Linux** | 与 §2.3 的 win-x64 / linux-x64 / mac-arm64 **三平台**要求直接冲突 |
| F6 | **不是 cargo 依赖**；互通只能靠 `extern C/Rust` + rattle shims、Rust 导出注入、`.rs` 方言源码、AnTT crates 嵌入 | 所有互通机制都绑定自举编译器与 x86-64 Linux，**在产物侧不可用** |

### 1.1 由此确定的三条边界

1. **rattle 只能作「设计期工具」**，不能是构建期依赖，更不能是运行时依赖。否则 F3+F4+F5 同时击穿「离线、三平台、≤8 MB、≤250 ms」四条硬约束。
2. **源码不构成交接物。** 方言源码无法编译；AnTT crates 虽同许可，但同属无版本、无维护，vendoring 进 ≤8 MB 产物属不可接受风险（体积 + 供应链）。
3. **唯一可安全渡过的跨语言界面是「静态数据」**：树结构 + 黄金向量 + 生成记录。它们是数据而非代码，因此与 F4/F5 无关。

---

## 2. 方案裁定

| 方案 | 原设想 | 依 Q-01 的裁定 | 理由 |
|---|---|---|---|
| **A′（采纳，A 的受限变体）** | 原型导出树 + 向量，Rust 重写并过 parity | ✅ **采纳** | 只取**数据产物**：不依赖 rattle 运行时、不进 CI、不进产物。与 F1–F6 全部相容 |
| D | 直接依赖 rattle 的 Rust crate | ❌ **否决** | F6：它不是 crate；F1：方言非 Rust；F3/F4/F5：不可依赖、不可复现、单平台 |
| B | FFI 嵌入 rattle 运行时 | ❌ **否决** | F5 破坏三平台；F4 使构建不可复现；F3 供应链不可控；体积/冷启动亦无解 |
| C | 独立进程 + NDJSON | ❌ **否决** | 同 B 的平台与可复现问题；IPC 与双进程 RSS 违背 250 ms / 180 MB |
| 自研树（形态-3） | 不采用 rattle | 备选，**不启用** | 仅在 A′ 产物生成失败时启用（§4.2） |

### 2.1 A′ 的四条硬约束

| # | 约束 | 可验证性 |
|---|---|---|
| A′-1 | **产物三件套**：`tree.json`（H-1）、`vectors.jsonl`（H-2，≥200）、`generation.json`（H-9，字段见 §3.3） | 三件套齐全 + 指纹可复算 |
| A′-2 | **CI 与产物零 rattle 依赖**：CI 只跑纯 Rust 的 `cargo xtask parity`；构建链出现 rattle 即失败 | CI 配置审查 + `crates/`、`.github/` 中 `grep -r rattle` 为空 |
| A′-3 | **再生成是受控事件**：树/向量的再生成须走 CR，并在 `generation.json` **追加**记录 | 记录只增不减；无记录即视为篡改 |
| A′-4 | **原型源码不入产品树**：方言源码留研究目录（仓库外或 `research/`，CI 排除），仓库只收产物。**例外**：生成树的 `.rt` 程序与其编译出的二进制须归档到研究归档区（非产品树、非 CI），否则无法再生成 | 目录审查；归档区有 program sha256 与 binary sha256，且与 `generation.json` 一致 |

### 2.2 为什么 A′ 比 A 更稳

- 判据没变：parity 仍要求 **100% 一致**，ε 仍只能是 0 或 1e-12；
- 依赖面更小：A 若允许「原型在环」，就要长期面对 4–6 小时构建；A′ 只在**一次**生成时付这个成本，之后永久脱离；
- 与三平台、体积、离线三条门禁**零交互**——B/C/D 都做不到。

### 2.3 代价与对冲

| 代价 | 对冲 |
|---|---|
| 成本分两层：**重建工具链**极贵（4–6 h/32 GiB/联网），**重跑生成**很便宜（已构建的 `rattle`/`antt` 是自包含静态可执行文件，可离线跑，分钟级） | ①**归档二进制 + 生成程序**，把「再生成」从「重建」降级为「重跑」（关键对冲）；②首次生成即冻结（H-7）；③规则演进优先在纯 Rust 侧做裁剪/排序；④必须改树时先评估「手工改 H-1 + 增量补向量」是否足够 |
| 单点环境（x86-64 Linux + 联网窗口） | H-9 固化环境与命令；保留镜像快照/容器 digest，保证可重放 |
| 上游不维护 | 不依赖其运行时，风险限于设计期；Apache-2.0 保证未来必要时可合法移植 |

### 附录 A（已作废，仅存档）

本文件初稿曾以「Python 与 Rust 不互通」立论。用户澄清互通指 rattle↔Rust，Q-01 亦证实 rattle 为 Rust 方言而非 Python 实现。**原断点清单不再适用，不得引用。**

---

## 3. 交接物 H-1–H-9

| ID | 交接物 | 格式/要求 | 验收 |
|---|---|---|---|
| H-1 | 树 IR | JSON：`{tree_id, version, nodes:[{id, kind: split|leaf, feature, op: lt|le|gt|ge|eq|in, threshold: f64, children:[id], leaf:{rule_id, score}}], features:[{name, dtype, missing_policy}]}` | schema 通过；无宿主语言专有类型直出（`tuple`/`None`/`Option` 等需先归一） |
| H-2 | 黄金向量 | ≥200 条：`{case_id, features:{...}, expect:{leaf_id, rule_id, score}}`，含边界 | 每叶子 ≥1 条；每 op ≥5 条；边界（阈值 ±1e-12）、缺失、NaN、类型不符各 ≥5 条 |
| H-3 | 一致性门 | `cargo xtask parity --tree <ir> --vectors <file> --max-report 5` | **100% 一致**；不一致时打印首个分歧样本（含路径与两侧值） |
| H-4 | 数值约定 | f64；比较符语义固定（`lt/le/gt/ge` 含边界定义）；缺失走 `missing_policy`（`left`/`right`/`reject`）；NaN 一律按 missing | 边界向量 0 分歧 |
| H-5 | 并列裁决 | 同 `score`/同 `rule_id` 冲突 → `rule_id` 字典序 | 与 A5-3 一致 |
| H-6 | 性能 | 推理部分 ≤ 原型 × 1.0；单节点 < 1 µs | 基准报告（同机同语料） |
| H-7 | 冻结纪律 | 树交付后进入冻结；再改必须重出向量并升 `tree_id` | 冻结记录 + sha256 |
| H-8 | 责任边界 | 原型期 owner = 模型工程师；Rust 期 owner = Rust 核心；分歧由架构师裁定并记 ADR | 双方联署 |
| **H-9** | **生成记录**（Q-01 后新增，硬要求） | `generation.json`，三组字段见 **§3.3**（源码标识 / 构建环境 / 生成与校验）；**只增不改** | 字段齐备、指纹与产物一致；缺失即拒收 |

### 3.1 为什么 H-2 要「边界向量先行」

先写向量、后写实现，能把数值分歧压在小样本阶段；反过来会把分歧积压到验收期，届时只能靠调 ε 掩盖——那等于放宽判据。**禁止用 ε 调参让 parity 变绿**：ε 只能是 `1e-12` 或 0。

### 3.2 H-9 为什么是硬要求

rattle 无 release、无 CI，自举需 4–6 h / 32 GiB（F3/F4）——产物**事实上不可随时重算**。不留生成记录，日后无人能回答「这份树怎么来的、能否重现」。H-9 是把不可复现性**显式记账**，而不是假装不存在。

### 3.3 H-9 字段清单 → 已升为 C-7 契约（schema 为唯一权威）

评审结论：原 H-9 的 12 问盲测只答出 1 项、部分 2 项、答不了 9 项。故字段清单不再写在本文，改为机读契约：

| 交付 | 内容 |
|---|---|
| `spec/generation-record.schema.json` | **C-7** 机读 schema：A5 + B8 + C15 + `bindings` + `chain`；required/conditional/optional 三分；`null` 语义显式；`env_tier` 三档条件强制 |
| `spec/generation-record.md` | 语义、null 语义表、绑定三道锚与 manifest 算法、canonical JSON + 哈希链、provenance/quality 拆分、E1/E2/E3、12 问盲测 |

P0 五项整改对应关系：

| P0 | 整改 |
|---|---|
| ① generation.json schema | C-7 schema，正例 **3/3**、反例 **11/11** 实测通过（E3⊃E2、frozen⇒verdict=pass、真实 tar bundle + placeholder、frozen 前置 prereqs 已补） |
| ② 绑定机制 | 三道锚：tree 内嵌 `record_id`、产物 sha256、`manifest_sha256`（`generation-record.md` §4.2）；**校验器 V1–V8 + V9a**（md §5.4；V9b 真实重算归 QG10/QG11），实现 = T-36 |
| ③ 日志指纹 | canonical JSON + `chain.prev/self` 哈希链（V5/V6 校验），只增不改；断链整链作废 |
| ④ provenance/quality 拆分 | 过程事实（可自证）与质量主张（由 QG9/QG10 判）分层；`correctness_claim.claimed=false` 为常量 |
| ⑤ 环境三档 | E1 最小可判定 / E2 可重跑 / E3 可重建；`env_tier` 由 `if/then` 强制非 null |

**H-9 的验收方式随之改变**：不再由本文的字段表判定，而是「12 问盲测 12/12 可答」（`generation-record.md` §10），由非生成者执行并记入冻结记录。

### 3.4 关于缓存的硬规则

报告 §6 指出：AnTT 默认开缓存，文档要求「verdict of record」使用**独立空缓存目录**或 `--no-cache`。因此：

1. 生成记录中的 `antt_cache.mode` 只能是 `isolated-empty` 或 `disabled`；
2. 复用旧缓存生成的树/向量**不予验收**（无法排除陈旧派生）；
3. 若使用 `--unproved` 跳过证明，`generation.json` 必须写 `proofs: skipped`，且**不得**在任何文档中把该生成器描述为「已验证」。


---

## 4. Q-01 核实结果（2026-12-29 完成，报告已核对）

| # | 核实项 | 结论 | 影响 |
|---|---|---|---|
| 1 | 实现语言与形式 | Rattle 编译器用 Rattle 自举；首阶段由 AnTT（Rust，1.24 M 行）编译；x86 模型用 Lean 4 + AnTT | 非 cargo 依赖 → D 否决 |
| 2 | 许可证 | Apache-2.0；`third_party/` 与部分 NOTICE 覆盖件保留原许可 | 法律可行；本项目不再分发 rattle，无额外 NOTICE 义务 |
| 3 | 是否决策树/规则引擎 | 它是**语言 + 验证工具链**（含证明助手与 x86 模型），不是决策树库；树需我们自己用 Rattle 程序生成 | 方案仍成立，但「导出树」要写生成程序 |
| 4 | 导出面 | Rattle↔Rust 边界是 **ABI + 方言 + Bazel 图**，不是 Cargo；四条路径（`extern C/Rust` + shims、导出注入 + `rattle_join`、`.rs` 方言、AnTT crates 嵌入）全部绑定 x86-64 Linux 与自举工具链 | 只能导出**数据**，不能导出**可运行组件** |
| 5 | 可作依赖 | ✗ 无 `rattle/Cargo.toml`；AnTT 工作区 `publish = false`；无 C ABI 对外；无 crates.io | D/B/C 否决 |
| 6 | 离线与确定性 | 构建需网（无 vendor、无预编译、无 release）；**已构建二进制可离线运行**；AnTT 缓存默认开启且陈旧缓存可致错误结论 | 向量须在**空隔离缓存**下生成并记账 |
| 7 | 数值类型 | Rattle 语义与 Rust 有差异（溢出/除零/越界一律 panic、cast 截断、float→int 饱和、允许 NaN） | 直接进 H-4；边界向量必须覆盖这些语义 |

### 4.1 A′ 的执行口径（给模型工程师）

1. 在**一次性环境**（x86-64 Linux + AVX2，12 核 / 32 GiB / ≥10 GB 盘，联网窗口）按 `./bootstrap.sh` 自举（4–6 h）；记录 §3.3 B 组全部字段；
2. 用 Rattle 写**生成程序**（`.rt`），产出 `tree.json` + `vectors.jsonl`；运行时 `ANTT_CACHE_DIR` 指向空目录或加 `--no-cache`；是否 `--unproved` 必须记录；
3. 三件套提交仓库，`generation.json` **必须过 C-7 schema**（`spec/generation-record.schema.json`），并声明 `status`（draft/candidate/frozen）与 `env_tier`（e1/e2/e3）；**生成程序与 `rattle`/`antt` 二进制归档**（不入产品树、不入 CI），按其 sha256 绑定；
4. Rust 侧只读三件套，`cargo xtask parity` 必须 100%；
5. 状态按 **Q-09 三段式**推进：`draft`（可多次，Rust 侧不引用）→ `candidate`（E2 + ≥200 向量 + 二次重跑一致 + 复核人）→ `frozen`（CI 与 QG10 唯一认可）。变更走 CR，记录**追加**不改，`supersedes` 指向旧条；凭归档二进制可「重跑」而非「重建」。

### 4.2 兜底（A′ 失败时）

| 失败点 | 兜底 |
|---|---|
| 自举失败 / 环境不可得 | 自研树（手写 H-1 + 自建向量），记 ADR；**不阻塞 beta.1 T0/T1** |
| 无法写出生成程序 / 导出格式无法映射 H-1 | 手写 H-1 + 由生成程序仅产出向量；仍不行则同上 |
| 数值边界无法收敛 | **以向量为准**（向量是唯一真相），Rust 侧对齐向量，不反向改向量 |

---

## 5. 交接时序（A′ 版）

| 时点 | 动作 | 产出 | 门 |
|---|---|---|---|
| beta.1 W1 | 一次性环境就绪 + 自举（一次性 4–6 h） | §3.3 B 组环境记录 + 二进制归档 | 自检 |
| beta.1 W2 | 写生成程序 + 树导出 + 首批 50 向量 | `tree.json`、`vectors-050.jsonl`、`generation.json` | 三件套齐全 |
| beta.1 W3 | 树 IR 定稿（升 C-6） | `spec/model-tree.schema.json` | 架构师签 |
| beta.1 W4 | Rust 推理器骨架 + parity 跑通 50 条 | `cargo xtask parity` | 50/50 |
| beta.2 W1 | 向量扩到 ≥200，全绿 | 向量集 v1 + 追加生成记录 | 200/200 |
| beta.2 W2 | 性能对齐 + 冻结 | 基准报告 + 冻结记录 | QG10 |
| beta.2 W3 | 环境退役（只留三件套 + 归档二进制） | ADR | 架构师 |

**红线**：
1. CI 与 `crates/` 中**不得**出现 rattle 依赖或方言源码（A′-2）；
2. 交付物不得引入外部运行时依赖；
3. 向量只能由 H-9 记录过的过程产生；手工拼凑向量一律无效；
4. **不得**用复用缓存的产物冒充「verdict of record」（§3.4）。

---

## 6. 核实结论

| 项 | 结论 | 日期 | 记录人 |
|---|---|---|---|
| 实现语言与形式 | Rattle 自举；AnTT 为 Rust；x86 模型 Lean 4 + AnTT；非 crate | 2026-12-29 | 模型工程师（调研）/ 架构师（裁定） |
| 许可证 | Apache-2.0（third_party 保留原许可） | 2026-12-29 | 同上 |
| 可导出树 / 可依赖性 | 数据可导出（需自写生成程序）；组件不可依赖 | 2026-12-29 | 同上 |
| 离线/确定性 | 构建需网；已建二进制可离线；缓存须隔离 | 2026-12-29 | 同上 |
| 采纳方案 | **A′（仅产物交接）**；D/B/C 否决 | 2026-12-29 | 架构师 |

---

## 7. 待签字

| 项 | 决策人 | 默认 |
|---|---|---|
| 交接骨架（H-1–H-9） | 架构师 + 模型 + Rust 核心 | 采纳 |
| 方案 A′（树 + 向量 + 生成记录，仅产物） | 架构师 + 模型 + Rust 核心 | 采纳（已裁定，ADR-014） |
| D/B/C 否决（理由见 §2、报告 §7.5） | 架构师 | 已裁定 |
| C-7 生成记录契约（A5+B8+C15 + bindings + chain） | 架构师 + 模型 | 采纳；缺项即拒收 |
| 绑定三道锚与 manifest 算法 / canonical JSON 哈希链 | 架构师 + Rust 核心 | 采纳 |
| 环境三档 E1/E2/E3 与推荐档位 | 架构师 + 模型 | 采纳 |
| 12 问盲测作为冻结前置（12/12） | 架构师 + 测试 | 采纳 |
| 校验器 V1–V11（实现 T-36；V9b 归 QG11） | 架构师 + Rust 核心 | 采纳 |
| 缓存隔离硬规则（§3.4） | 架构师 + 模型 | 采纳 |
| 二进制与生成程序归档（A′-4 例外） | Rust 核心 + 模型 | 采纳 |
| 树 IR 升为正式契约 C-6 | 架构师 + 模型 | 采纳（Q-07） |
| ε 只能是 0 或 1e-12 | 架构师 | 采纳（禁止调参变绿） |
| 再生成须走 CR（A′-3） | 架构师 | 采纳 |
