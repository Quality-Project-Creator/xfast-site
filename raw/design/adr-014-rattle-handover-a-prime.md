# ADR-014：rattle 交接形态裁定（A′：仅产物交接）

- 状态：**已接受**（2026-12-29）
- 决策人：架构师｜调研：模型工程师（Q-01 只读，无开发）
- 关联：CR-010、`spec/rattle-rust-handover.md`、变更提案 §7
- 调研凭据：`/home/user/rattle-调研报告.md`（26,237 B，MD5 `f1a1800a609f9073a937dc1147aa895e`，2026-12-29 已核对；本 ADR 的事实均可在其 §1–§9 复核）
- 影响版本：beta.1 起（**不影响 beta.0 / Day-1**）

---

## 1. 背景

用户要求：决策树模型工程师先用 `anthropics/rattle` 完整开发，再由 Rust 核心重写；并认为 rattle 与 Rust「语言可直接互通」。Q-01 只读调研给出的事实：

| # | 事实 |
|---|---|
| F1 | rattle 是 Anthropic 的 **Rust 风格研究语言**（方言），编译器自举；AnTT 为 Rust；x86 模型为 Lean |
| F2 | 许可 **Apache-2.0** |
| F3 | **无 release、无 CI**，research preview / not maintained |
| F4 | **自举**需联网 **4–6 h / 12 核 / 32 GiB**（有编译器后重建 ~45 min；测试需 ~100 GB 盘）；无 vendor、无预编译件、无 release；**已构建二进制可离线运行** |
| F5 | 产物**仅 x86-64 Linux**（musl 静态，无 glibc；需 AVX2） |
| F6 | **不是 cargo 依赖**（无 `rattle/Cargo.toml`；AnTT 全 workspace `publish = false`）；互通边界是 **ABI + 源码方言 + Bazel 图**，四条路径均绑定 x86-64 Linux 与自举工具链 |

## 2. 决策

**采纳方案 A′（仅产物交接）**：

- 交付物只有三件套：`tree.json`（树 IR）、`vectors.jsonl`（≥200 黄金向量）、`generation.json`（生成记录）；
- Rust 侧重写推理器，`cargo xtask parity` 必须 **100%** 一致；
- rattle **不进 CI、不进产物、不进 `crates/`**；方言源码留研究目录。

**否决**：D（直接依赖 crate）、B（FFI 嵌入运行时）、C（独立进程）。

## 3. 理由

1. **可行性而非偏好**：F5 单平台直接破坏 §2.3 的三平台矩阵；F4 使构建不可复现，与「离线、可复现」冲突。任一成立即足以否决 B/C/D，无需讨论体积。
2. **语义对齐由数据承担**：树与向量是纯数据，与构建环境、平台、上游维护状态解耦，因此能同时守住「三平台、离线、≤8 MB、≤250 ms」。
3. **「像 Rust」不等于「是 Rust」**：F1 决定源码级复用不存在；F6 的互通机制都绑定自举编译器与 x86-64 Linux，只在设计期有意义。
4. **判据未松动**：parity 仍 100%，ε 仍只能是 0 或 1e-12；A′ 只改变交接物形态，不改变验收强度。

## 4. 后果

| 方面 | 后果 | 处置 |
|---|---|---|
| 正向 | 产品零 rattle 依赖；CI 不受影响；许可风险被限制在设计期 | — |
| 负向 | 成本分两层：**重建**工具链极贵（4–6 h/32 GiB/联网）；**重跑**生成很便宜（已建二进制自包含、可离线、分钟级） | 归档 `rattle`/`antt` 二进制 + 生成程序（.rt）+ sha256，使再生成 = 重跑而非重建；首次生成即冻结；再生成走 CR 并追加 `generation.json`（H-9 字段见 handover §3.3）；演进优先在 Rust 侧裁剪/排序 |
| 风险 | AnTT 默认缓存，陈旧缓存可致**错误结论** | 生成必须用空隔离 `ANTT_CACHE_DIR` 或 `--no-cache`；复用缓存的产物不予验收（handover §3.4） |
| 风险 | 若用 `--unproved` 跳过证明，生成器本身未验证 | `generation.json` 记 `proofs: skipped`；任何文档不得称该生成器「已验证」 |
| 风险 | 若一次性环境不可得，T-33 受阻 | 兜底序列：自写遍历器导出 → 自研树（手写 H-1 + 自建向量）；均不阻塞 beta.1 的 T0/T1 |
| 风险 | 把研究预览的裁量当真值 | 向量须覆盖边界与负例；parity 只证「实现=向量」，树的有效性仍受 §2.3 的 recall/precision 约束 |

## 4.1 H-9 环境记录最小集（ADR 层摘要）

完整字段表在 `spec/rattle-rust-handover.md` §3.3，此处只固化「不可省」的判断依据：

| 组 | 不可省的理由 |
|---|---|
| 源码标识（repo/commit/worktree_clean） | 单次提交、无 release、无 tag → 只有 commit 能锚定版本 |
| 构建环境（os_arch/AVX2/cpu/ram/disk/gcc/bash/coreutils/rust nightly-2026-08-15+musl target/Bazelisk+MODULE lock/Lean 4.33.1/`../x86-model` 路径/联网窗口/distdir/镜像 digest） | 报告 §5.4 把这些列为构建前置；缺一项则构建不可复现，事后无法判断差异来自代码还是环境 |
| 生成与校验（bin sha256+size、program sha256、命令与 `--unproved`、缓存模式、耗时、三件套 sha256、向量计数与覆盖、操作人、是否二次重跑一致） | 二进制指纹是「重跑替代重建」的钥匙；缓存模式决定结论可信度；覆盖计数是 H-2 的证据 |

**一条判据**：拿到 `generation.json` 后，一个不了解背景的工程师应能在**不询问任何人**的情况下判断「这份树是否可信、能否重现、需要什么环境」。达不到即视为记录不合格。

## 5. 被否方案（留存理由，便于复评）

| 方案 | 否决理由 | 复评条件 |
|---|---|---|
| D 直接依赖 | 非 crate；方言非 Rust；无 release/CI；单平台 | 上游发布 crate + 三平台产物 + 有 CI |
| B FFI 嵌入 | 单平台、构建不可复现、供应链不可控、体积/冷启动无解 | 上游提供可移植库且体积/启动实测达标 |
| C 子进程 | 同 B，另有 IPC 抖动与双进程 RSS | 同上，且 250 ms 冷启动可达 |

## 5.1 许可与合规

Apache-2.0（根 LICENSE；AnTT、x86-model 各文件 SPDX 头一致）；`third_party/` 180+ 项目与部分 NOTICE 覆盖件保留原许可（MIT / Unlicense / 0BSD / Unicode v3 / Intel XED / Lean 4 等）。**本项目不分发 rattle 或其衍生二进制**（A′ 只取数据），因此不触发再分发的 LICENSE/NOTICE 随附义务；但归档二进制仅供内部复现，**不得对外分发**。

## 6. 验证

- `spec/rattle-rust-handover.md` §4.2 给出兜底路径与判据；
- 变更提案 §7.1/§7.3、§10（R11/R12）、§11（Q-01 闭环、Q-09）已同步；
- CI 侧验证手段：`grep -r rattle crates/ .github/` 为空 + parity 100%；
- 记录侧验证手段：`generation.json` 三组字段齐全（handover §3.3），且 `tree_sha256`/`vectors_sha256` 与产物一致；
- 缓存侧验证手段：`antt_cache.mode ∈ {isolated-empty, disabled}`。
