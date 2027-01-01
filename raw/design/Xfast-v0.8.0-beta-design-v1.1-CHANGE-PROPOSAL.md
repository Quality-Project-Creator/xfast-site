# Xfast 设计变更提案 v1.1-draft（CR-010）

> **性质**：变更提案，**未生效**。依据《Xfast v1.0 签字设计》（`design/Xfast-v0.8.0-beta-design.md`，sha256 前 16 位 `329b92474c5e38c6`）起草。
> **不修改签字版**：v1.0 原文一字未动；本文件是新增的平行文档。若 v1.0 文件的 sha256 发生变化，即为违规，按 §7.0.5 作废本次提案。
> **适用期**：`beta.1` 起。**Day-1（12-27 → 12-31）与 `beta.0` 范围完全不变**（见 §8）。
> **门禁**：QG1–QG7 判据与阈值零改动；新增门禁一律**叠加**，冲突时旧门禁优先（见 §9）。
> 提案人：架构师｜日期：2026-12-29｜评审：产品、模型、Rust 核心、测试、构建发布

---

## 1. 需求 → 变更项映射

| 用户新增要求 | 变更项 | 落在 |
|---|---|---|
| ① 任意规模项目，产出**生产可用**优化，不必然重写，**有档位调节** | M-01 档位模型 T0–T3；M-02 规模分档 S/M/L/XL 与预算封顶；M-03「可用」的可验证定义（可执行/可复测/可回滚） | §5、§4 |
| ② 用户提供**项目使用 JSON**（构建/测试/运行/基准/入口/允许改动范围/禁止路径），**决策树先读契约再优化** | M-04 新契约 **C-5 project-contract 1.0.0**（`spec/project-contract.schema.json`）+ 读取顺序前置为流水线第 0 阶段 + fail-closed 语义 | §3、§4 |
| ③ **设备侧并行推理**提速度，中低端机也能跑，**确定性合并 + 预算** | M-05 并行推理架构（分片 worker + 确定性归并 + 预算守卫 + 内存上限） | §6 |
| ④ 决策树模型工程师先用 `anthropics/rattle` 完整开发，再由 Rust 核心重写；用户认为 **rattle 与 Rust 语言可直接互通** | M-06 交接三件套（树 IR + 黄金向量 + 生成记录）+ parity 门 + 冻结纪律；M-07 Q-01 核实与裁定（**A′ 仅产物交接；D/B/C 否决**，见 ADR-014） | §7 |

新增文档（均为 draft，随本提案一起签）：

| 文件 | 内容 | 状态 |
|---|---|---|
| `spec/project-contract.schema.json` | C-5 机读 schema（含 `x-xfast-contract` 元数据，`status=draft`） | draft 1.0.0 |
| `spec/project-contract.md` | C-5 语义、读取顺序、VR1–VR7 语义校验、错误码 | draft |
| `spec/model-tiers.md` | 档位 T0–T3、规模分档、每档义务与验收 | draft |
| `spec/parallel-inference.md` | 并行架构、确定性归并、预算与内存、降级 | draft |
| `spec/rattle-rust-handover.md` | rattle → Rust 交接契约（A′：树 + 向量 + 生成记录）、parity 门、Q-01 结论 | draft |
| `design/flow-change-proposal-v1.1.md` | Flow 的节点/边/门禁变更建议（不改 Flow 定义） | draft |
| `design/adr-014-rattle-handover-a-prime.md` | Q-01 裁定记录（A′ 采纳、D/B/C 否决、复评条件） | 已接受 |
| `spec/generation-record.schema.json` | **C-7** 生成记录 schema（A5+B8+C15+bindings+chain，三档条件强制；E3⊃E2） | draft 1.0.0 |
| `spec/generation-record.md` | C-7 语义：null 语义、三道锚、哈希链、E1–E3、三段式、12 问盲测 | draft |

---

## 2. 影响面总表（v1.0 章节 → 变更类型 → 是否需重签）

| v1.0 章节 | 变更类型 | 内容 | 需重签 | 签署方 |
|---|---|---|---|---|
| §2.3 验收标准 | **追加行**（不改既有行） | 新增 T0/T2/T3 的耗时与产出义务、并行确定性 | ✅ | 产品、测试 |
| §3 总体架构 | **追加模块** | `contract`（C-5 解析）、`planner`（规模/档位）、`scheduler`（分片）、`merge`（确定性归并）、`budget`（守卫） | ✅ | 架构师、Rust 核心 |
| §4 规则与决策树 | **追加** | 决策树 = 规则集合上的**策略层**；T2/T3 允许「树建议」但不越过规则 ID 体系 | ✅ | 模型、架构师 |
| §5 输出与协议 | **追加字段** | `run.tier`、`run.scale`、`run.partial`、`run.budget{used,cap}`、`findings[].evidence`（可选） | ✅ | 模型、Rust 核心 |
| §7.2 发布口径 | **仅追加 beta.1/beta.2 段** | beta.0 段落不动 | ✅（仅新增段） | 产品 |
| §7.3 节奏 | **不改** | Day-1 六条工作流不动 | ❌ | — |
| §7.4 QG1–QG7 | **不改** | 判据、阈值、判定人零改动 | ❌ | — |
| 新增 §9–§12 | **新增** | 契约、档位、并行、交接 | ✅ | 全体 |
| C-1/C-2/C-3/C-4 | **不改** | 四份契约指纹不变（`sha256sum -c` 5/5 OK） | ❌ | — |
| 新契约 C-5 | **新增** | `project-contract` 1.0.0 | ✅ | 产品、架构师 |

> **重签范围一句话**：§2.3 追加行、§3 追加模块、§4/§5 追加字段、§7.2 新增 beta.1/beta.2 段、新增 §9–§12、新契约 C-5。**不重签**：QG1–QG7、Day-1 节奏、C-1–C-4、beta.0 范围。

---

## 3. 输入契约 C-5（先读契约，再决策）

### 3.1 为什么必须是契约而不是参数

v1.0 的 `analyze` 只需指向目录；「跑完给生产可用优化」需要**可验证的外部事实**：怎么构建、怎么测、怎么跑、跑多快、允许动哪里。这些不能靠工具猜——猜错一次（例如把 `pytest` 猜成 `unittest`）会让整条优化链的验证全部失效。因此 C-5 是**硬输入**，缺失即拒绝执行。

### 3.2 读取顺序（fail-closed）

```
0. 读 C-5 → 校验 schema → 校验 VR1–VR7 → 失败则 exit 64，不扫描、不推断
1. 校验 C-1/C-2 契约版本（与 C-5 的 schema_version 无耦合）
2. 只读扫描 project.root，产出 inventory
3. 之后才允许进入档位规划与决策树推理
```

**禁止「契约缺失时按默认值继续」**。这是本提案唯一的硬性新增约束：宁可拒绝，不可猜测。

### 3.3 七段与关键取舍

| 段 | 必填 | 关键取舍 |
|---|---|---|
| `project` | id/root/language | `scale_hint` 只作调度初值，**不得替代扫描**（否则 XL 项目会漏文件） |
| `commands` | build + test | 没有可复现构建/测试 → 任何「优化」不可验证；`expect_exit` 支持数组以兼容 `pytest` 的 5（无测试收集） |
| `entrypoints` | ≥1 | `kind` 决定探针方式；`hot` 只提优先级，不改判定 |
| `bench` | 可选 | 存在时性能声明必须走该口径；**缺失时禁止声称性能改进**，只能报结构性发现 |
| `scope` | `forbidden_paths` 必填非空 | 不许出现「未声明禁区」的契约；`allow_test_edit` 默认 `false`——改测试后「测试通过」不再构成证据 |
| `constraints` | 可选 | `max_tier` 给用户降档权；`budget_wall_s` 是硬墙，超时即 `partial` |
| `baseline` | 可选 | 存在时改进声明必须相对它；缺失时只能报「相对本次测量」并标不可比 |

### 3.4 语义校验 VR1–VR7（schema 表达不了的）

| ID | 规则 | 失败码 |
|---|---|---|
| VR1 | `allowed_paths` 与 `forbidden_paths` 不得有字面或前缀重叠 | E-C5-01 |
| VR2 | `root` 解析后必须是存在目录，且不含 `..` 逃逸 | E-C5-02 |
| VR3 | `commands.*.cwd` 必须落在 `root` 之内 | E-C5-03 |
| VR4 | `entrypoints[].path` 必须存在（或声明 `kind=lib` 时允许不存在，由 probe 决定） | E-C5-04 |
| VR5 | `bench.metric` 存在时 `commands.bench` 必须存在（或 `bench.dataset` 指向可复现语料） | E-C5-05 |
| VR6 | `constraints.workers > cpu_cores` 时取 `cpu_cores`，并在输出里记 `clamped=true` | 警告 W-C5-01 |
| VR7 | `forbidden_paths` 命中 `spec/**`、`licenses/**` 等合规目录时必须保留（不因用户省略而放宽） | E-C5-06 |

`spec/project-contract.md` 给完整错误码表与三段示例（min / full / 反例）。

---

### 3.5 模块与代码量预算（并入 CR-011 / ADR-015）

> 本节是 v1.0 §3.2「Crate 划分」的**平行表述**（不动签字页）。只改实现方式，能力/指标/退出码/契约不变。

| 模块 | 代码量（现→目标） | 关键依赖 | 进包 |
|---|---|---|---|
| `adapter-*`（5 语言） | 9,000→3,000 +400 行表 | 无（表驱动解释器） | ✅ |
| `xfast-patch` | 2,600→1,200 | 无（复用 fact 向量） | ✅ |
| `xfast-modelgen` | 2,000→700 +250 行脚本 | 离线 Python（待核） | ❌ |
| `xfast-verify` | 1,800→900 | 无（消费 C-5 字段） | ✅ |
| `xfast-model` | 1,500→700 | 无 | ✅ |
| `xfast-core` | 1,400→800 | std 线程 + mpsc | ✅ |
| `xfast-facts` | 1,200→500 | 无（原生数组） | ✅ |
| `xfast-corpus` | 1,000→450 | `serde_json`（待核） | ✅ |
| `contract`+`planner`+`budget` | 900→400 | 无（手写校验） | ✅ |
| `xfast-output` | 900→250 | **无（手写 emitter）** | ✅ |
| `xfast-cli` | 800→300 | `lexopt` 或 std（待核） | ✅ |
| `xfast-xtask` | 700→350 | CI-only | ❌ |

**合计** 23,800 → **10,200**（−57%）。任一项在现有 fixture 上出现 1 字节差异或断言越界，**该项整体撤回**。依赖引入须过「许可 / 8,388,608 B / 离线」三关；`api.github.com` 403，全部待核。

**否决**（不采纳）：JS/TS 降级为统计事实（改能力）、换 `.xfd` 格式（改契约）、`rayon`（顺序不定）、通用 schema 引擎（体积负资产）、`tree-sitter` 统一五语言（体积风险）、重训模型（改能力）、砍 fixture/降阈值（放宽门禁）、mmap 加载（无收益）。

## 4. 执行流程 v1.1（八阶段）

| # | 阶段 | 输入 | 输出 | 失败行为 |
|---|---|---|---|---|
| 0 | Contract | C-5 | 校验通过的 `ProjectSpec` | exit 64，无副作用 |
| 1 | Inventory | root | 文件/模块/依赖图（只读） | 局部不可读 → `partial` 并标 `inaccessible[]` |
| 2 | Plan | inventory + constraints | `(scale_class, tier, workers, shard_plan)` | 规模与档位冲突时取**更保守**一档 |
| 3 | Analyze | shards | `findings[]`（每分片独立、可重放） | 单分片 panic → 该分片降级为 T0 结论并标 `degraded` |
| 4 | Merge | 分片 findings | 确定性有序 `findings[]` | 归并冲突按 §6.3 阶梯裁决，不随机 |
| 5 | Optimize | findings + scope | `patches[]`（每 patch 带 impact/effort/risk/复测命令） | 越界即丢弃该 patch，记 `blocked_by_scope` |
| 6 | Verify | patches + commands | build/test/bench 结果 | 任一红 → 该 patch `unsafe`，不进入可应用集 |
| 7 | Report | 全部 | YAML/JSON + 摘要 | — |

与 v1.0 的关系：v1.0 的 `analyze` 相当于 1→4（无 0/2/5/6）；新阶段是**包在外层**，不改变内部规则语义，因此 12 条规则的 golden 不受影响。

> **实现约束（CR-011 / ADR-015，只改实现）**：
> ① 阶段 5 的补丁等价校验**复用 `xfast-facts` 事实向量**，不自建 AST（A2）；
> ② 阶段 3→4 的调度用 **std 线程 + mpsc**，归并顺序 = 分片索引序，不用 `rayon`（A6）；
> ③ 阶段 6 直接消费 C-5 的 `build/test/run/bench`，不自建命令发现，噪声判定用中位数+阈值（A12）；
> ④ 阶段 0 的 C-5 校验为**手写校验器**，退出码 64/65/66 精确不变（A5）。
> 阶段划分、失败行为、退出码、档位与预算**均不变**。

---

## 5. 档位与验收（详见 `spec/model-tiers.md`）

| 档 | 名称 | 10k 文件耗时上限 | 决策树节点上限 | 产出义务 | 适用 |
|---|---|---|---|---|---|
| T0 | 快扫 | ≤ 15 s | 25 k | 结构性发现 + 热点排序，**不得给 patch** | 巨型仓库首轮、CI 预检 |
| T1 | 标准 | ≤ 60 s（= §2.3 现值） | 200 k | 可执行 patch（`safe=true` 才可应用） | 默认档，beta.1 |
| T2 | 深调 | ≤ 180 s | 2 M | patch + bench 前后对比 + 复测命令 | 需要性能收益时 |
| T3 | 重写提案 | ≤ 600 s | 10 M | **提案**（模块级重写/替换建议）+ 迁移风险 + 分步计划，**永不自动应用** | 用户显式要求 |

规模分档：S <1k 文件、M 1k–20k、L 20k–200k、XL >200k。XL 采用「先 T0 全量 + 再按 hot 子集 T1/T2」两段式；任何档位触到 `budget_wall_s` 即停并输出 `partial=true` + `coverage{pct, skipped[]}`，**不允许静默截断**。

「生产可用」的三条可验证定义（新增，写进 §2.3 追加行）：
1. **可执行**：patch 是 unified diff 且能 `git apply --check` 通过；
2. **可复测**：每条 patch 附 `verify_cmd`（来自 C-5 的 test/bench）；
3. **可回滚**：不满足 `scope` 的 patch 一律不出现在可应用集。

`apply` 的既有判据（≥60% 通过 gate、误改率 ≤2%）**不放宽**；T2/T3 额外要求 bench 证据，没有 bench 的项目 T2 降级为 T1。

---

## 6. 并行推理架构与性能预算（详见 `spec/parallel-inference.md`）

### 6.1 结构

```
Contract → Planner(scale,tier,workers) → ShardScheduler ──┬─ worker×N（纯函数：shard → findings）
                                                          └─ BudgetGuard（墙钟/内存/节点数，任一触顶即收敛）
        → DeterministicMerge（K 路有序归并）→ Rank/Conflict(阶梯) → Report
```

- **worker 纯函数化**：`eval(shard, ruleset) → findings`，不读全局可变状态、不写盘、不依赖时序 → 可重放、可跨线程；
- **调度**：按「文件数 × 规则复杂度」估权分片，LPT 贪心装箱；分片大小下限 32 文件（过小则归并开销吃掉收益）；
- **预算守卫**：墙钟、RSS、节点展开数三路，任一 80% 预警、100% 收敛并置 `partial`。

### 6.2 性能预算（10k 文件 / 2C4G / SATA）

| 项 | 预算 | 说明 |
|---|---|---|
| T1 总耗时 | ≤ 60 s | 与 §2.3 完全一致，**并行不是放宽而是保险** |
| 归并开销 | ≤ 3% 总耗时 | 超出即减少 worker 数 |
| 峰值 RSS | ≤ 180 MB | 分片 arena + 流式归并，禁止全量驻留 |
| 单节点判定 | < 1 µs | 与 v1.0 相同 |
| 并行加速比（2C） | ≥ 1.6× | 4C ≥ 2.8×；未达标先查归并与 I/O，不得靠加 worker 掩盖 |
| 冷启动 | ≤ 250 ms | 不变：worker 池**惰性**创建，T0 不建池 |

### 6.3 确定性合并（关键约束）

同一输入在 `workers = 1..8` 下输出**逐字节相同**。做法：
1. 分片结果按 `(file, line, rule_id)` 预排序后 K 路归并，归并键全序、无并列；
2. 冲突裁决用与 A5-3 相同的阶梯（显式 policy > auto 胜 advisory > impact > rule_id），**禁止用完成先后**做 tie-break；
3. 浮点一律 f64，禁止 FMA 归约；任何汇总统计走整数或定点；
4. 关闭 `HashMap` 迭代序依赖（输出前按 key 排序）。

`spec/parallel-inference.md` 给出 8 项自检（含 `workers=1 vs 8` 的 `cmp` 用例、RSS 峰值采样、加速比与归并占比的测量脚本口径）。

### 6.4 中低端机

默认 `workers = min(cores, 4)`；RSS > 150 MB 时降为 2，> 170 MB 时降为 1 并把档位从 T2 降到 T1。**2C4G 必须通过 T1 的 60 s 门**，这是本提案对「中低端机也能跑」的可验证表述。

---

> **实现约束（CR-011 / ADR-015）**：调度用 `std::thread::scope` + `mpsc`，归并顺序固定为**分片索引序**；不引 `rayon`（work-stealing 顺序不定，为满足逐字节一致需二次排序，净收益≈0）。因此 **`workers=1` 与 `workers=8` 输出逐字节相同**是构造保证，不是事后校验。性能预算（2C ≥1.6×、4C ≥2.8×、T1 ≤60 s）**不变**。

## 7. rattle → Rust 交接（详见 `spec/rattle-rust-handover.md`）

### 7.1 Q-01 结论与裁定：采纳 **A′（仅产物交接）**，D/B/C 否决

用户澄清互通指 **rattle 与 Rust**。Q-01 只读调研（模型工程师）结论：

| # | 事实 | 对本项目的含义 |
|---|---|---|
| F1 | rattle 是 Anthropic 的 **Rust 风格研究语言**（方言），编译器自举；AnTT 为 Rust；x86 模型为 Lean | 「像 Rust」≠「是 Rust」：`.rs` 方言不能被 cargo 编译，源码级复用不存在 |
| F2 | **Apache-2.0** | 法律允许改编/再分发；**许可不等于可用** |
| F3 | 无 release、无 CI，research preview / **not maintained** | 不可作依赖源 |
| F4 | **自举**需联网 **4–6 h / 12 核 / 32 GiB**（有编译器后重建 ~45 min；测试 ~100 GB 盘）；无 vendor/预编译件/release；**已建二进制可离线运行** | 不能进 CI（三平台、离线）；但「重跑生成」可行，成本可控 |
| F5 | 产物**仅 x86-64 Linux**（musl 静态、需 AVX2） | 与 §2.3 三平台要求直接冲突 |
| F6 | **不是 cargo 依赖**（AnTT workspace `publish = false`）；互通边界是 **ABI + 方言 + Bazel 图**；四条路径（`extern C/Rust`+shims、导出注入+`rattle_join`、`.rs` 方言、AnTT crates 嵌入）均绑定自举工具链 | 所有机制都绑定自举编译器与单平台，产物侧不可用 |

裁定：

| 方案 | 裁定 | 理由 |
|---|---|---|
| **A′（采纳）** | 只取**静态数据产物**：`tree.json` + `vectors.jsonl` + `generation.json`；Rust 重写推理器并过 parity | 与 F1–F6 全相容；不依赖运行时、不进 CI、不进产物 |
| D | 否决 | 非 crate（F6）、方言非 Rust（F1）、不可复现（F3/F4）、单平台（F5） |
| B | 否决 | 单平台 + 构建不可复现 + 供应链不可控；体积/冷启动亦无解 |
| C | 否决 | 同 B；IPC 与双进程 RSS 违背 250 ms / 180 MB |

**A′ 的四条硬约束**：①三件套齐全且指纹可复算；②CI 与产物零 rattle 依赖（`crates/`、`.github/` 内 `grep -r rattle` 为空）；③再生成须走 CR 并追加生成记录；④方言源码不入产品树（留研究目录，CI 排除）。

> 关键判断：**源码不是交接物，数据才是。** 树/向量/生成记录都是纯数据，因此与构建环境、平台、上游维护状态全部解耦——这是唯一能同时守住「三平台、离线、≤8 MB、≤250 ms」的形态。

> 修订记录：§7.1 初稿曾以「Python 与 Rust 不互通」立论（误读用户意图），已作废；现结论以 Q-01 事实为依据。

### 7.2 为什么不选「直接复用」

F6 已经给出硬答案：不是 crate，无法 `cargo add`；F1 说明其源码是方言，不能参与 Rust 构建；F5 说明其产物只有 x86-64 Linux，进不了 win/mac 矩阵。**即便体积与冷启动都能过，平台与可复现性两条也过不了**——这不是取舍问题，是可行性问题。

### 7.3 交接契约（H-1–H-9）

| ID | 交接物 | 验收 |
|---|---|---|
| H-1 | 树 IR（节点数组：`id/kind/feature/op/threshold/children/leaf→rule_id`），JSON，f64 | schema 校验通过；无宿主语言专有类型直出 |
| H-2 | 黄金向量 ≥200 条（输入特征 → 期望叶子/rule_id/score），含边界（阈值±ε、缺失、NaN、类型不符） | 覆盖率：每个叶子 ≥1 条，每个 op ≥5 条 |
| H-3 | 一致性门 `cargo xtask parity --vectors …` | **100% 一致**，输出首个分歧样本 |
| H-4 | 数值约定：f64、阈值比较 `>=`、缺失/NaN 的固定走向 | 边界样本 0 分歧 |
| H-5 | 并列裁决：同分取 `rule_id` 字典序 | 与 A5-3 一致 |
| H-6 | 性能基线：Rust 版 ≤ 原型 × 1.0（推理部分），节点 <1 µs | 基准报告 |
| H-7 | 交接时点：原型冻结后**不得再改树**；改动须重新出向量 | 冻结记录 + 指纹 |
| H-8 | 责任边界：原型期 owner = 模型工程师；Rust 期 owner = Rust 核心；不一致由架构师裁定 | 双方联署 |
| **H-9** | **生成记录**：rattle commit、构建环境（镜像 digest）、联网窗口、耗时、命令、三件套 sha256；**只增不改** | 三件套指纹可复算；缺失即拒收 |

### 7.4 待核实（Q-01）

当前环境无外网，无法核实 `anthropics/rattle` 的实际形态。**在核实完成前不得把它写进任何门禁**。核实清单：许可证（能否商用/内嵌）、是否确为决策树/规则引擎、树的序列化能力、依赖树、确定性（随机种子/并行）、是否有导出接口。核实后若发现它就是「Python 训练框架」，方案 A 不变（导出树即可）；若是「运行时引擎」，仍走 A（Rust 重写 + 向量对齐）。

---

## 8. Day-1 与 beta 系列范围影响

| 版本 | 范围 | 是否受本提案影响 |
|---|---|---|
| **beta.0**（Day-1，2027-01-01） | 12 条规则、slim ≤8 MB、单进程、无 C-5、无并行 | **完全不受影响**。C-5/档位/rattle 均不进 Day-1；day1 任务板 T-01…T-26 不变 |
| beta.1 | C-5 读取 + T0/T1 + 并行推理（CPU）+ 树 IR 首版 | 新增 5 项任务（见 §12） |
| beta.2 | T2/T3 + XL 两段式 + Rust 重写并过一致性门 | 新增 4 项任务；§2.3 的 18k 节点目标不变 |

明确的**不做**（防止范围蔓延）：beta.1 不做 GPU、不做跨机并行、不做自动应用 T3、不做在线学习；`rattle` 不进产物（方案 A 只取树与向量）。

---

## 9. 门禁影响：不放宽，只叠加

- **QG1–QG7**：判据、阈值、判定人、时刻**零改动**（与 T-19 runbook 一致）。
- 新增门禁（仅 beta.1 起生效，且**不替代**任何旧门）：

| 新门 | 判据 | 判定人 | 前置 |
|---|---|---|---|
| QG8 契约门 | C-5 schema + VR1–VR7 全过；反例全部被拒（≥6 条） | 测试 | beta.1 RC |
| QG9 档位门 | 每档的耗时/节点/产出义务达标；T0 无 patch、T3 无自动应用 | 测试 + 产品 | beta.1 RC |
| QG10 一致性门 | `parity` 100%；`workers=1 vs 8` 逐字节相同；RSS ≤180 MB | Rust 核心 + 测试 | beta.2 RC |
| QG11 真实重算门（V9b） | 用真实向量集重跑树并逐条比对期望（不只看计数）；与 C-7 的自洽检查 V9a 分离 | 测试 | beta.2 RC |

- **唯一降级路径不变**：改发 `v0.8.0-alpha.0`，且必须书面记录哪道门未过。
- 若新门与旧门冲突，**旧门优先**，新门记为 `BLOCKED` 而非 `PASS`（沿用 T-19 §5 铁律）。

---

> **CR-011 对门禁的影响：零**。QG1–QG11 阈值不改，QG5 体积断言仍为 **8,388,608 B**；「省代码」不得作为降低向量数（≥200）、coverage 阈值或 parity 100% 的理由。依赖引入三关（许可 / 体积 / 离线）任一不过即回退该依赖。代码量替换表并入 **T-11** 既有断言表、体积与依赖体检并入 **T-17** 既有断言表，**不新增流程编号**。

## 10. 风险

| ID | 风险 | 影响 | 缓解 |
|---|---|---|---|
| R1 | 「生产可用」被解释成「自动改代码」 | 误改、信任崩塌 | 三档产出义务 + T3 永不自动应用 + `allow_test_edit=false` |
| R2 | C-5 成为新的猜测点（用户填错/填假命令） | 验证链全废 | fail-closed + VR 校验 + 契约反例门 QG8；build/test 缺失直接拒 |
| R3 | 并行带来不确定性 | 违反 §2.3「逐字节相同」 | §6.3 五条 + QG10；`workers=1..8` 差分测试进 CI |
| R4 | 归并/调度开销吃掉并行收益 | 大仓反而更慢 | 分片下限 32 文件、归并 ≤3% 预算、加速比不达标先减 worker |
| R5 | 中低端机内存爆 | 180 MB 门失守 | RSS 阈值降级阶梯（150/170 MB）+ 流式归并 |
| R6 | A′ 产物生成失败（一次性环境不可得 / 构建失败 / 导出不可映射） | 树与向量缺位，T-33 受阻（不阻塞 T0/T1） | §4.2 兜底：自写遍历器 → 仍不行则自研树；三者都不影响 beta.1 的 T0/T1 |
| R7 | 原型与 Rust 数值分歧 | 一致性门永远过不了 | H-4 边界向量先行（先写向量再写实现） |
| R8 | 档位膨胀导致 beta.1 延期 | 挤压 beta.2 | T3 可延到 beta.3；beta.1 只需 T0/T1 |
| R9 | XL 项目扫描本身超时 | `partial` 被当成「跑完了」 | `partial=true` + `coverage` 强制出现在输出头部与摘要首行 |
| R10 | 新契约与 C-1/C-2 版本耦合 | 连锁改指纹 | C-5 独立版本号；`schema_version` 只约束 C-5 自身 |
| R11 | 成本错配导致「想改不敢改」：**重建**工具链 4–6 h/32 GiB，**重跑**生成仅分钟级 | 树的演进停滞，或用未记录的产物冒充 | ①归档 `rattle`/`antt` 二进制 + 生成程序，把再生成降级为「重跑」；②首次生成即冻结（H-7）；③演进优先在 Rust 侧裁剪/排序；④再生成走 CR 并追加 H-9；⑤手工拼凑向量无效 |
| R14 | 记录与产物**脱钩**（各说各话），导致「有记录但不可判」 | 盲测 12 问大面积答不出 | C-7 三道锚（tree 内嵌 record_id / 产物 sha256 / manifest）+ 哈希链；不符即退出码 1，产物不得进 QG10 |
| R13 | AnTT 默认缓存；陈旧缓存可产生**错误结论**；`--unproved` 会跳过全部证明 | 向量/树不可信，且无人能从记录看出 | 生成必须空隔离 `ANTT_CACHE_DIR` 或 `--no-cache`；`generation.json` 记 `antt_cache.mode ∈ {isolated-empty, disabled}` 与 `proofs: skipped`；复用缓存的产物不予验收 |
| R12 | 把 rattle 的**裁量当真值**（研究预览、无回归保障） | 决策树的错误被固化为 golden | 向量必须覆盖边界与负例；parity 只证明「实现=向量」，不证明「树正确」——树的有效性仍由 §2.3 的 recall/precision 门约束 |

---

## 11. 待确认（需签字方回答）

| ID | 问题 | 默认（无人反对即采纳） | 决策人 |
|---|---|---|---|
| Q-01 | `anthropics/rattle` 的实现语言/形态、许可证、导出面、可依赖性 | **已闭环（12-29）**：Rust 方言、Apache-2.0、非 cargo 依赖、无 CI、构建 4–6 h/32 GiB、仅 x86-64 Linux → 采纳 **A′**，D/B/C 否决 | 模型（调研）+ 架构师（裁定） |
| Q-09 | beta.1 期间是否允许多次再生成树/向量 | **三段式**（取代「一次即冻结」）：`draft` 可多次但 Rust 侧不得引用 → `candidate`（E2 + ≥200 向量 + 二次重跑一致 + 复核人）→ `frozen`（CI 与 QG10 唯一认可）；只允许前进，不回退，变更走 CR 并 `supersedes` 旧条 | 架构师 + 模型 |
| Q-10 | 归档二进制的保留期 / 坐标 / 语料归档 / 再分发 | ①保留至 v0.8.0 正式版后 12 个月，冻结记录永久；②坐标 `xfast/artifacts/rattle/<commit>/<record_id>/`（含 rattle、antt、treegen.rt、generation.json、SHA256SUMS）；③归档 source_bundle + tree + vectors + program 四件，不含构建缓存；④仅内部使用、不分发；若必须分发则随附 LICENSE/NOTICE 与 third_party 各许可并声明已修改 | 架构师 + 构建发布 |
| Q-11 | 是否对 `generation.json` 签名（cosign/GPG） | beta.1 **不做**；触发条件：制品库跨团队共享或外部审计要求 | 架构师 |
| Q-02 | T3 是否允许「生成新模块骨架」 | 允许生成，但仅提案、不落盘 | 产品 |
| Q-03 | T2 无 bench 项目是否降级 T1 | 是（降级并标注） | 测试 |
| Q-04 | 并行 worker 上限是否允许 >4 | 默认 4，用户可显式调到 8 但需自担 RSS | 产品 |
| Q-05 | `partial` 结果是否允许作为交付 | 允许，但必须标覆盖率且不得声称「已优化完成」 | 产品 + 测试 |
| Q-06 | C-5 是否支持多契约（monorepo 分仓） | beta.1 不支持，beta.2 评估 | 架构师 |
| Q-07 | 树 IR 是否升为正式契约 C-6 | 是，beta.1 冻结 | 架构师 + 模型 |
| Q-08 | 12 条规则是否允许树覆盖规则判定 | 否：树只在规则之上排序/裁剪，不改判定 | 架构师 |

---

## 12. 新增任务（提案，不写入 Day-1 任务板）

| ID | 任务 | owner | 产出 | 依赖 |
|---|---|---|---|---|
| T-30 | C-5 契约签字 + 反例集（≥6） | 产品 + 架构师 | `spec/project-contract.md` 定稿 | 本文档 |
| T-31 | planner：规模分档 + 档位路由 | Rust 核心 | `crates/xfast-plan` | T-30 |
| T-32 | 并行推理 + 确定性归并 | Rust 核心 | `crates/xfast-exec` | T-31 |
| T-33 | 树 IR + 黄金向量 ≥200 + 生成记录 | 模型 | `spec/model-tree.schema.json` + `tree.json` + `vectors.jsonl` + `generation.json` | Q-07、Q-09（三段式）+ C-7（记录契约） |
| T-34 | parity 一致性门 | 测试 + Rust 核心 | `cargo xtask parity` | T-33 |
| T-35 | T2/T3 产出义务与 bench 证据链 | 测试 | QG9 判据 | T-32 |
| T-36 | `verify-generation` 校验器（V1–V11 含 V9a 自洽/V10 bundle/V11 时序；V9b 归 QG11） | Rust 核心 + 测试 | `crates/xfast-xtask` 子命令 + 9 反例回归 | C-7 定稿 |

---

## 13. 自检

| 检查 | 结果 |
|---|---|
| 是否修改 v1.0 签字原文 | 否（v1.0 sha256 前 16 位 `329b92474c5e38c6`，本文档为新增文件） |
| QG1–QG7 是否被放宽 | 否（§9 明示零改动，新门仅叠加） |
| C-1–C-4 是否被动 | 否（`sha256sum -c` 5/5 OK） |
| C-5 schema 是否可用 | 是：`Draft202012Validator.check_schema` 通过；2 正例 PASS、1 反例按预期被拒（缺 `forbidden_paths`） |
| 档位数字是否与 §2.3 冲突 | 否：T1 = 60 s / 180 MB / 250 ms 与 §2.3 完全一致；T0/T2/T3 为新增行 |
| 是否引入「自动应用」越权 | 否：T3 永不自动应用；`allow_test_edit` 默认 false |
| Day-1 是否被牵连 | 否（§8：beta.0 范围与任务板不变） |
| 引用中的 `spec/model-tree.schema.json` 属 beta.1 待建产物（T-33/C-6），非本次交付 | 已注明，不构成断链 |
| 是否把「Python/Rust 断点」当作互通结论 | **否**：初稿误解已作废；§7.1 现以 Q-01 的六条事实为依据，裁定 A′ |
| Q-01 是否已闭环且门禁未被放宽 | 是：A′ 只取数据产物；CI/产物零 rattle 依赖；parity 仍 100%、ε 仍 0 或 1e-12 |
| H-9 是否与调研报告事实一致 | 是：字段按报告 §5.4（系统依赖/平台）、§5.1–5.3（工具链固定）、§6（缓存与离线）逐项对齐；MD5 `f1a1800a…895e` 已核 |
| C-7 schema 是否可用 | 是：`check_schema` 通过；正例 **3/3**、反例 **11/11** 被拒（E3 缺 bundle/window/distdir/container、E2 缺 identical、candidate 缺 H-2 结论、origin=repo 缺路径、缺 archive_uri、缺 bindings） |
| 夹具是否可复算 | 是：哈希非占位；两条记录 manifest/self/prev 实测一致（T-10 评审的 E1 缺陷已关闭） |
| 12 问是否可答 | 旧字段集 1/2/9（能答/部分/答不了）→ 新 schema 每题均有字段路径，目标 12/12 盲测 |
| 是否对 rattle 做了开发/集成 | 否：本提案只定义调研纪律与交接骨架，无任何代码产出（用户明确「不要开发」） |
| 待确认项是否阻塞签字 | 不阻塞 T0/T1 部分；Q-01 决定交接路径（D/A/否决），Q-07 决定 C-6 冻结时点 |
