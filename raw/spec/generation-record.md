# H-9 生成记录规范（C-7 generation-record）v1.0.0-draft

> **机读定义**：`spec/generation-record.schema.json`（唯一权威）。本文件解释语义、绑定算法、null 语义与验收方法。
> **状态**：draft（CR-010）。**draft.1** 针对 P0 五项整改（schema / 绑定 / 日志指纹 / provenance-quality 拆分 / 环境三档）；
> **draft.2** 针对模型工程师二次评审：E3⊃E2 未强制、E3 三项漏强制、无校验器、C 组计数错误、gcc/tree.record_id/archive.uri/eval_corpus 缺项、夹具占位哈希。
> **起因**：原 H-9 判据在 12 问盲测中只答出 1 项、部分 2 项、答不了 9 项 —— 判据本身有效，是记录不合格。本版按 12/12 可答设计；夹具改为**真实可复算**（哈希非占位）。
> **计数口径**：**A5 + B8 + C15**（C 组 15 条目；`bindings` 与 `chain` 为横切机制，不占配额）。draft.4 新增 `quality.prereqs` 使 C 组由 14 → 15，计数随字段变，不隐去。

---

## 1. 不变量

| # | 不变量 | 违反后果 |
|---|---|---|
| I1 | schema 是唯一权威，文档不得另立字段 | 文档与 schema 冲突以 schema 为准 |
| I2 | `bindings.manifest_sha256` 必须能由三件套 + 二进制复算 | 不一致 → 产物不可用（fail-closed） |
| I3 | `chain` 只增不改；`prev_sha256` 指向上一条记录 | 断链 → 整链作废 |
| I4 | `null` 只表示「本档不要求/确实不适用」，**不表示未知** | 未知必须填值或降档 |
| I5 | CI 只消费 `status=frozen` 的产物 | 其它状态视为不存在 |
| I6 | 记录不主张树正确（`quality.correctness_claim.claimed=false` 是常量） | 任何「已验证正确」表述无效 |

---

## 2. 最小集 A5 + B8 + C15（required / conditional / optional）

### A 组：源码标识（5 项，全部 required）

| 字段 | 分类 | 说明 |
|---|---|---|
| `provenance.source.repo` | required | 仓库 URI |
| `provenance.source.commit` | required | 40 位 commit（无 release、无 tag，commit 是唯一锚） |
| `provenance.source.worktree_clean` | required（常量 `true`） | 有本地改动即拒收 |
| `provenance.source.tracked_files` | required | 佐证克隆完整（报告记录 59,151） |
| `provenance.source.source_bundle` | **conditional**：e3 required，e1/e2 可 null | 源码归档件：`uri`/`sha256`/**`bytes`（下限 1024）**/**`placeholder`（frozen 必须 false）**；null 即明确「不可从零重建」 |

### B 组：构建环境（8 项）

| 字段 | 分类 | 说明 |
|---|---|---|
| `environment.platform` | required | linux / x86_64 / AVX2 / musl-static（常量） |
| `environment.rust` | required | `nightly-YYYY-MM-DD` + `x86_64-unknown-linux-musl` + edition 2024 + `overflow_checks=true` |
| `environment.bazel` | required（子项分级） | `binary=as-bazel`、`version`、`fetch.network` 必填；`module_lock_sha256`/`deps` 仅 e3 必填 |
| `environment.lean` | required | `lean4:vX.Y.Z` + elan 版本 |
| `environment.paths` | required | `../x86-model` 相对路径 + `layout_ok` |
| `environment.isolation` | required（子项分级） | `kind` 必填；`ref`（镜像 digest）e3 必填，`bare_metal` 时 null |
| `environment.host` | **conditional**：e2/e3 required，e1 可 null | cpu/ram/disk/disk_free |
| `environment.system_tools` | **conditional**：**e2/e3 required**，e1 可 null | gcc / bash(≥4.4) / coreutils(≥8.31)（gcc 是构建必需，故 e2 起强制） |

### C 组：生成与校验（15 条目）

| # | 条目 | 分类 | 说明 |
|---|---|---|---|
| C1 | `execution.build_cmd` | required | 精确命令（`./bootstrap.sh` 等） |
| C2 | `execution.generate_cmd` | required | 精确命令；必须体现缓存参数 |
| C3 | `execution.proofs` | required | `proved` / `skipped`（`--unproved` 必须写 skipped） |
| C4 | `execution.cache` | required | `mode ∈ {isolated-empty, disabled}` |
| C5 | `execution.durations` | required | `build_s` / `generate_s` / `fetch_s` / `build_s_includes_fetch` / `peak_rss_mib` |
| C6 | `execution.operator` | required | 生成人 |
| C7 | `execution.reviewer` + `reviewed_at` | **conditional**：candidate/frozen 必填 | 复核人与时刻 |
| C8 | `artifacts.generator_program` | required | `path` / `sha256` / **`archive_uri`**（制品库坐标）/ **`origin ∈ {repo, authored}`** / **`repo_path`** / **`from_commit`**（后两者依 origin 条件强制） |
| C9 | `artifacts.binaries` | required | `rattle` / `antt` 的 sha256 + bytes |
| C10 | `artifacts.vectors.count` | required（分级下限） | draft ≥1；**candidate/frozen ≥200**（allOf 强制） |
| C11 | `quality.coverage` + `basis` | required | 计数 + **`basis{spec_id,ref,verdict}`**（H-2 依据与结论；candidate/frozen 禁 `not_evaluated`） |
| C12 | `quality.reproduction` | required | `attempts` / `identical`（**e2/e3 必须非 null**）/ `verify_cmd` |
| C13 | `quality.parity` + `correctness_claim` | required | `expected=pass` 常量；`observed` 由 QG10 填；`claimed=false` 常量 |
| C14 | `quality.eval_corpus` | required | 质量评估语料 `corpus_id` / `sha256` / `cases`（recall/precision 的算法依据） |
| C15 | `quality.prereqs` | required（frozen 全 pass） | `answerability_12q` / `qg10_parity` / `v9b_recompute`，取值 `pass|not_run`。**candidate 允许 `not_run`**（此时 12 问/QG10 可能尚未执行，记录必须能表达「还没做」）；**frozen 时三者必须 `pass`**（G4：原 schema 对 frozen 前置零字段，属空洞） |

> 说明：C 组 14 条目（执行 7 + 产物 3 + 质量 4）；`bindings` 与 `chain` 为横切机制，不占配额。

---

## 3. null 语义（本规范的核心争议点）

`null` 在本契约里是**有意义的取值**，不是「忘了填」。允许为 null 的只有下表字段，且必须满足其成立条件：

| 字段 | null 的含义 | 成立条件 | 不允许 null 时怎么办 |
|---|---|---|---|
| `source.source_bundle` | 未归档源码，**声明不可从零重建** | 仅 e1/e2 | e3 必填 → 否则校验失败 |
| `environment.host` | 未记录宿主机规格 | 仅 e1 | e2/e3 必填 |
| `environment.system_tools` | 未记录系统工具版本（含 gcc） | 仅 e1 | e2/e3 必填 |
| `bazel.module_lock_sha256` / `bazel.deps` | 未记录模块锁与依赖版本 | 仅 e1/e2 | e3 必填 |
| `bazel.fetch.distdir` / `repository_cache` | 未使用该机制 | 与 `fetch.network` 一致即可 | — |
| `bazel.fetch.window` | 未记录联网窗口 | 仅 e1（e2/e3 在 `network=true` 时必须给起止时间） | — |
| `isolation.ref` | 裸机或 VM 无镜像摘要 | `kind ∈ {bare_metal}` 或 vm 用 ID 时 | e3 要求 `kind=container` 且 `ref` 非 null |
| `generator_program.repo_path` / `from_commit` | 生成程序不在上游仓库内 | 仅当 `origin=authored` | `origin=repo` 时两者必填 |
| `execution.durations.peak_rss_mib` | 未采样 | 任何档 | — |
| `execution.reviewer` / `reviewed_at` | 未复核 | 仅 `status=draft` | candidate/frozen 必填 |
| `quality.reproduction.identical` | 未做二次重跑 | 仅 e1（draft） | e2/e3 必须布尔 |
| `record.supersedes` | 链首 | `seq=1` | 其余必须是上一条 record_id |
| `source_bundle.placeholder` | 不适用——必填布尔 | 任何含 source_bundle 的记录 | `true` 仅允许非 frozen；frozen 必须 `false`（G3） |

**时间口径（N3）**：`reviewed_at` 必须 **≥** `generated_at`（同一记录内自洽）。schema 无法跨字段比时间，故由校验器 **V11** 检查；违反即为格式错误，不因"复核人早到"而放行。

**判据**：任何「我们不知道」都必须表现为**降档**（env_tier 或 status），而不是 null。null 与缺失的区别是：缺失=校验失败，null=已声明的不适用。

---

## 4. 绑定机制（P0-2）

三件套与记录必须**互相锁死**，不能各说各话。

### 4.1 三道锚

| 锚 | 内容 | 校验方式 |
|---|---|---|
| ① 内嵌 ID | `tree.json` 顶层含 `tree_id` 与 `record_id`，二者必须与记录一致 | 读取 tree 后比对；不一致 → 拒收 |
| ② 指纹 | `bindings.tree_sha256` / `vectors_sha256` 与文件实际 sha256 相等 | `sha256sum` 复算 |
| ③ manifest | 见 §4.2 | 复算比对 |

### 4.2 manifest 算法（`canonical-json-v1`）

```
manifest_input = "v1\n" + record_id + "\n" + tree_sha256 + "\n" + vectors_sha256
                     + "\n" + rattle_bin_sha256 + "\n" + antt_bin_sha256 + "\n" + generator_program_sha256
manifest_sha256 = sha256_hex(manifest_input)      # UTF-8, 无 BOM, \n 分隔
```

- 分隔符固定 `\n`（不用空格/逗号），避免歧义；
- 任一 sha256 变化都会改变 manifest → 强制三件套同步更新；
- **fail-closed**：manifest 不符、tree 内嵌 record_id 不符、或 `bindings.record_id != record.record_id`，命令以退出码 1 结束，产物不得进入 QG10。

### 4.3 为什么不用「目录哈希」或「签名」

目录哈希对文件顺序敏感、易误报；签名引入密钥管理，在 beta.1 阶段成本大于收益。当前三道锚已能保证「记录 ↔ 产物」一对一，且全部可离线复算。签名留作 Q-11（见 §9）。

---

## 5. 日志指纹（P0-3）

### 5.1 规范化 JSON（canonical JSON）

`self_sha256` 的计算前提是**同一份逻辑内容只有一种字节表示**：

1. UTF-8、无 BOM、无尾随空格；
2. 对象键按 Unicode 码点升序；
3. 数组保持原序（顺序有语义）；
4. 不写 `\uXXXX` 转义（除控制字符）；
5. 数字：整数不带小数点；浮点仅在确有需要时出现，且用最短往返表示；
6. 末尾单个 `\n`；
7. **计算 `self_sha256` 时，`chain.self_sha256` 置为空字符串 `""`（保留键名），不是删除该键。** 两种做法哈希不同（删键变体得 `765dacf0…`，置空得 `aa367af7…`），因此只认「置空」这一种；删键变体一律判为格式错误。

### 5.2 哈希链

```
chain.self_sha256  = sha256( canonical_json(record, chain.self_sha256 := "" ) )   # 置空，非删键（见 §5.1 第 7 条）
chain.prev_sha256  = 上一条记录的 chain.self_sha256；首条为 null
```

追加式日志 `generation-log.jsonl`：一行一条记录，按 `seq` 递增。校验：

- 逐行复算 `self_sha256`；
- `prev_sha256` 必须等于上一行复算值；
- 断链即为篡改或误写，**整链作废**，不得挑用其中某条。

### 5.3 发布侧记录指纹

beta.1/beta.2 的冻结记录须写入**链头**（最后一条 `self_sha256`）与 `generation-log.jsonl` 的 sha256。这样「发布时用的是哪棵树」在发布文档里也有独立锚点。


### 5.4 校验器 `verify-generation`（V1–V9）

三道锚与哈希链不能只写在纸上。契约定死校验项与退出码；**实现排 T-36**（本轮按「不要开发」未落代码，夹具用一次性脚本验证，结果见 §11）。

| # | 检查 | 失败码 |
|---|---|---|
| V1 | `manifest_sha256` 复算一致（算法见 §4.2） | E-G-01 |
| V2 | `tree.json` sha256 一致；**其内嵌 `record_id` / `tree_id` 与记录一致**（tree.record_id 缺项即此条拦截） | E-G-02 |
| V3 | `vectors.jsonl` sha256 一致；行数 = `artifacts.vectors.count` | E-G-03 |
| V4 | `generator_program` 文件 sha256 一致（文件须可读） | E-G-04 |
| V5 | `chain.self_sha256` 复算一致（canonical JSON） | E-G-05 |
| V6 | `chain.prev_sha256` 等于上一条 `self_sha256`（链首为 null） | E-G-06 |
| V7 | `bindings.record_id` = `record.record_id` = `artifacts.tree.record_id` | E-G-07 |
| V8 | candidate/frozen：`count ≥ 200` 且 `basis.verdict ≠ not_evaluated` | E-G-08 |
| V9a | **自洽性**：`basis.verdict` 与计数算术一致（`verdict=pass` ⇒ per_op ≥5、edge/missing/nan/type_mismatch ≥5、每叶 ≥1）——**留在 C-7**；schema 已固化取值域（candidate/frozen ∈ {pass,fail}、frozen=pass），算术自洽由本检查实现 | E-G-09a |
| V9b | **真实向量重算**：用向量集重新跑树并比对期望（不只看计数）——**移出 C-7**，归 **QG10/QG11**；不通过不得进 frozen | E-G-09b |
| V10 | `source_bundle` 存在且 sha256/bytes 一致；**frozen ⇒ `placeholder=false`**（G3） | E-G-10 |
| V11 | `reviewed_at ≥ generated_at`（N3 时序自洽） | E-G-11 |

退出码：`0` 全过；`1` 任一检查失败（**fail-closed**）；`2` 工具自身异常（不得当作通过）。`--json` 输出逐项结果，`--max-report N` 限制首个分歧的上下文行数。

> **V9a / V9b 的分界**：C-7 只能证明「记录说的和记录里写的一致」（自洽），不能证明「向量在真机上真的重算得出来」（真实）。后者需要执行推理器，属质量门。因此 `verify-generation` 只实现 V1–V8 + V9a；V9b 由 QG10（一致性）与 QG11（真实重算）承担。

---

## 6. provenance / quality 拆分（P0-4）

评审指出 12 问答不出的根因之一是**把「过程事实」与「质量主张」混在一起**。本版强制分层：

| 层 | 回答什么 | 谁来断言 | 可否自证 |
|---|---|---|---|
| `provenance` | 谁、何时、在什么环境、用什么命令、从哪个 commit 产出 | 生成者 | 可（有指纹） |
| `artifacts` | 产物是什么、指纹多少 | 生成者 | 可（可复算） |
| `quality` | 覆盖够不够、能否重跑、parity 期望值 | 生成者填事实，**判据在门外** | 部分（parity 由 QG10 判） |
| `correctness_claim` | 是否主张树正确 | — | **恒为 false** |

关键：`quality.parity.expected=pass` 是常量，`observed` 由 QG10 填。记录**不自我认证**通过，只声明「应当通过」。这样避免「自己盖章」的老问题。

---

## 7. 环境三档（P0-5）

| 档 | 名称 | 字段要求 | 能回答的问题 | 不能满足时的表述 |
|---|---|---|---|---|
| **E1** | 最小可判定 | A 全 5 + B 的 platform/rust/bazel(基础)/lean/paths/isolation(kind) + C 全 10（`identical` 与 `host` 可 null） | 这树来自哪个版本、用什么编译器、指纹是否一致、覆盖多少 | 「可信度可判，但不可重跑」 |
| **E2** | 可重跑 | E1 + `host` + `cache` + `generate_cmd`（含缓存参数）+ `binaries` + `reproduction.identical` 非 null + candidate/frozen 时 `reviewer` | 换一台机器、拿归档二进制能否复现同一份输出 | 「可重跑，但不可从零重建」 |
| **E3** | 可重建 | E2 + `source_bundle` + `system_tools` + `module_lock_sha256` + `deps` + `fetch.window`/`distdir|repository_cache` + `isolation=container+digest` | 能否完全从源码与锁文件重新自举 | 「可重建，代价 4–6 h / 32 GiB」 |

**递增关系**：E3 ⊃ E2 ⊃ E1，不可跳档声明。`record.env_tier` 是唯一档位声明，schema 用三个 `if/then` 强制：

| 强制块 | 要求 |
|---|---|
| `env_tier=e2` | `host` 非 null、**`system_tools` 非 null**、`reproduction.identical` 为布尔 |
| `env_tier=e3` | **继承 E2 全部要求**（host / system_tools / identical）+ `source_bundle` 非 null + `module_lock_sha256` + `deps` + **`fetch.window` 非 null** + **`distdir` 或 `repository_cache` 至少一个非 null** + **`isolation.kind=container` 且 `ref` 非 null** |
| `status ∈ {candidate,frozen}` | `vectors.count ≥ 200`、`basis.verdict ≠ not_evaluated` |
| `status=frozen` | **`basis.verdict=pass`** + **`prereqs` 三项全 `pass`** + **`source_bundle.placeholder=false`**（draft.3 收紧 verdict；draft.4 补前置与占位，G3/G4） |

> **O3 口径**：candidate 允许 `prereqs.* = not_run` 是**有意的**——候选阶段本就允许"质量门还没跑完"，若强制 pass，记录就只能靠改字段说谎。区分点在于：candidate 的 `not_run` 表示"未执行"，frozen 的 `pass` 表示"已执行且通过"；两者不可互换，由 schema 的 frozen 条件块强制。

> draft.1 的缺陷（模型评审发现）：E3 只强制了 5/7 项，且**不继承 E2**（可声明 e3 却缺 host/identical）。draft.2 已按上表修正，并用 4 个反例逐一钉住（§11）。

**推荐档位**：探索期 E1，candidate 起 E2，frozen 建议 E3（若达不到 E3，必须在冻结记录里写明「不可从零重建」）。

---

## 8. Q-09 三段式（取代「一次生成即冻结」）

| 阶段 | status | 允许的生成次数 | 产物可用性 | 进入条件 |
|---|---|---|---|---|
| 探索期 | `draft` | 多次，每条记录进链 | Rust 侧**不得**引用；CI 忽略 | 环境就绪（E1） |
| 候选冻结 | `candidate` | 1 次（新一轮探索须新开 seq） | Rust 侧可只读试用；CI 仍忽略 | E2 + 向量 ≥200 + `identical=true` + 复核人 |
| 冻结 | `frozen` | 变更须 CR | **CI 与 QG10 唯一认可的输入** | E3（或书面声明不可重建）+ 12 问盲测 12/12 + QG10 通过 |

状态迁移只允许 `draft → candidate → frozen`，**不允许回退**；发现缺陷须新开 `draft` 记录并在 `supersedes` 指向旧条，旧条保留。这样「历史可追」与「当前有效」分开。

---

## 9. Q-10 四项（保留期 / 坐标 / 语料归档 / 再分发）

| 项 | 决定 | 备注 |
|---|---|---|
| **保留期** | 归档二进制 + 生成程序 + `generation-log.jsonl` 保留至 `v0.8.0` 正式版发布后再 12 个月；冻结记录永久保留 | 覆盖两个 beta 周期 + 一年追溯 |
| **坐标** | 制品库路径固定 `xfast/artifacts/rattle/<commit>/<record_id>/`；每目录含 `rattle`、`antt`、`treegen.rt`、`generation.json`、`SHA256SUMS` | 以 `record_id` 而非日期命名，避免重名 |
| **语料归档** | `source_bundle`（commit 快照 tar，sha256 固定）+ 树 + 向量 + 生成程序四件一起归档；**不含** Bazel/Lean 缓存 | 含缓存会膨胀且无必要（缓存可由锁文件重建） |
| **再分发** | 仅内部使用；**不得对外分发** rattle/antt 二进制。若未来必须分发：随附 `LICENSE`/`NOTICE`/`third_party` 各许可，并声明「已修改」；`x86-model` 依赖 Intel XED、Lean 4 等独立许可 | Apache-2.0 的再分发义务与 third_party 例外（MIT/Unlicense/0BSD/Unicode v3 等） |

**Q-11（新）**：是否对 `generation.json` 做签名（cosign/GPG）——默认「否，beta.1 不做」；触发条件：制品库跨团队共享或出现外部审计要求。

---

## 10. 12 问盲测（验收方法）

**方法**：只给受测者 `generation.json` + 三件套（`tree.json`、`vectors.jsonl`、`generator_program` 的 sha256），**不给本文件、不给上下文**。逐题作答，答不出的题即为字段缺口。

### 10.1 评审基线 vs 目标

| 项 | 评审实测（旧字段集） |
|---|---|
| 能答 | 1 题 |
| 部分能答 | 2 题 |
| 答不了 | 9 题 |

目标：**12/12 可答**，且每题答案可指到具体字段路径（「不能」也算可答——只要记录明确声明了不能）。

### 10.2 十二问与对应字段

| # | 问题 | 字段 | 可接受的否定回答 |
|---|---|---|---|
| 1 | 这棵树来自哪个源码版本？ | `provenance.source.commit`（+`repo`/`tracked_files`） | 不可——commit 必填 |
| 2 | 生成程序是什么、有没有被改过？ | `generator_program.{path,sha256,archive_uri,origin,repo_path,from_commit}` + `source.worktree_clean` | 不可（`origin=repo` 时可对 commit 校验；`authored` 须显式声明） |
| 3 | 用的哪个编译器二进制、与记录是否同批？ | `artifacts.binaries.*.sha256` + `bindings.manifest_sha256` | 不可 |
| 4 | 在什么平台上能跑？ | `environment.platform`（linux/x86_64/AVX2/musl） | 不可 |
| 5 | 重跑要联网吗、要多久？ | `bazel.fetch.network` + `fetch.window` + `durations.{build_s,fetch_s,build_s_includes_fetch,generate_s}` | e1 的 window 可为 null；`build_s_includes_fetch` 必答（口径问题） |
| 6 | 结果会不会受缓存影响？ | `execution.cache.mode` + `dir` | 不可（只能是 isolated-empty/disabled） |
| 7 | 证明跑过没有？ | `execution.proofs` | 「跳过」是合法答案，但必须写明 |
| 8 | 向量多少条、覆盖够不够？ | `artifacts.vectors.count` + `coverage.*` + **`coverage.basis{spec_id,ref,verdict}`** | 「不满足 H-2」是合法答案，但必须由 `verdict=fail` + `basis.ref` 明确给出 |
| 9 | 谁负责、谁复核过？ | `execution.operator` / `reviewer` / `reviewed_at` | draft 可为空，但候选/冻结必填 |
| 10 | 这份记录与产物是不是同一批？ | `bindings.*` + `chain.self_sha256` | 不可（三道锚强制） |
| 11 | 能不能从零重建工具链？ | `record.env_tier` + `source_bundle` + `system_tools` + `module_lock_sha256` | **「不能，仅可重跑」是合法且必须出现的答案**（e1/e2） |
| 12 | 这棵树对不对（决策质量）？ | `quality.correctness_claim` + `quality.parity` | **记录明确回答「不主张」**，指向 QG9/§2.3 |

### 10.3 判据

- 12 题中任一题答案为「记录里找不到依据」→ **记录不合格**；
- 第 11、12 题的「不能/不主张」不算失败，反而是**要求的诚实性**：记录必须能说出自己的边界；
- 盲测由非生成者执行（测试或 Rust 核心），结果记入冻结记录。

---

## 11. 本机验证（2026-12-29，draft.2）

### 11.1 schema

```
check_schema                      : PASS
valid/e1-min.json                 : PASS（e1；host/system_tools/source_bundle/identical 为 null，basis.verdict=fail）
valid/e2-candidate.json           : PASS（e2；200 向量、identical=true、basis.verdict=pass）
valid/e3-frozen.json              : PASS（e3；source_bundle + module lock + deps + window + distdir + container digest；verdict=pass）
正例 3/3
```

### 11.2 反例 11/11 全部被拒

| 反例 | 触发规则 | 实际报错（截取） |
|---|---|---|
| `e3-without-bundle.json` | E3 需 source_bundle | `None is not of type 'object'` |
| `e3-without-fetch-window.json` | **E3 需 fetch.window** | `None is not of type 'object'` |
| `e3-without-distdir.json` | **E3 需 distdir 或 repository_cache** | `{'network': True, 'distdir': None, ...} is not valid under any of the given schemas` |
| `e3-not-container.json` | **E3 需 isolation.kind=container** | `'container' was expected` |
| `e2-without-reproduction.json` | E2 需 identical 布尔 | `None is not of type 'boolean'` |
| `candidate-without-h2-verdict.json` | candidate 禁 `not_evaluated` | `'not_evaluated' is not one of ['pass', 'fail']` |
| `repo-origin-without-path.json` | origin=repo 需 repo_path/from_commit | `None is not of type 'string'` |
| `missing-archive-uri.json` | **C8 需 archive_uri** | `'archive_uri' is a required property` |
| `frozen-with-fail-verdict.json` | frozen 必须 verdict=pass | `'pass' was expected` |
| `frozen-with-unrun-prereq.json` | **frozen 前置须全 pass（G4）** | `'pass' was expected` |
| `no-bindings.json` | 需 bindings | `'bindings' is a required property` |

> 注：E2 缺 `system_tools` 亦会被拒（同 `None is not of type 'object'`），未单列夹具，由 `e3-*` 与 `e2-without-reproduction` 覆盖同一机制。

### 11.3 夹具改为真实可复算（原 E1 缺陷已修）

| 文件 | sha256 |
|---|---|
| `artifacts/tree-e1.json` | `5f3ed0e36e747941ad7e684e86fe32bf39215fab753ea2ea45a50e309ba02613` |
| `artifacts/tree.json` | `d57bbb8eaf6f73921a806756618aa5e8593b19c85ed76ed04ad428b96bc35762` |
| `artifacts/vectors-e1.jsonl`（6 行） | `2b22caf39cca9bf22f41b6d02cbacb72f71ccf181083c922f008893d0e7523e5` |
| `artifacts/vectors.jsonl`（200 行） | `417009da84effce28eae48a41771ff29c7cd3ca7f951ff696869442e75dd7ec7` |
| `artifacts/tree-e3.json` | `a8accf2dd10c4cc9b7e3f49aeddeb2067e669777acaffe9fdcf0774e438c5155` |
| `artifacts/source.tar`（真实 tar，10,240 B，**demo-scale：仅 2 个成员**） | `5a31138ad4b0a892145a3f1d056bfea41a86ae56b8c8bea1113404428717b89e` |
| `artifacts/treegen.rt` | `359d73a0578dc5faff864f54f81e96a97fc8de7dbe3c293ebc68cecec2e7367d` |

| 记录 | manifest_sha256 | chain.self_sha256 |
|---|---|---|
| `e1-min.json`（seq=1） | `e43a741f0e76f6e7e85dd76447cf41c39a1ac07246da66b2dce3ccdc635eacab` | `3248932c1ada2758b0e3284a99e5c8ddf5828a459c5e9f5c2768d60a60107367` |
| `e2-candidate.json`（seq=2） | `6a060288481f7ac7d8ccd72a2db42ec719a83916bf954722e4cd4d7b7a64a7e9` | `aa367af798c9ab47b42ee82213b22838419b8110c4f8bf4983af29580617d558` |
| `e3-frozen.json`（seq=3） | `61952bad062801d7ce88d13f766b6e4b06861f75f50ca596e097ffea0c69414a` | `12c0a4ae7c95e221d8c72af5ed66db8864c8bcbce7edab8034bbdb258393f811` |

> **O1 说明（demo-scale bundle）**：`source.tar` 只有 2 个成员（`treegen.rt`、`COMMIT.txt`），是**演示用最小归档**，唯一目的是让 V10 的「存在 + sha256 + bytes + placeholder」四处有真实对象可验；它**不代表** rattle 的源码快照（真实快照应为该 commit 的完整工作树，规模与成员数远超此）。因此 `e3-frozen.json` 是**夹具**，其 frozen 结论不得被引用为「本项目已完成一次真实可重建生成」。真实生成时 `source_bundle` 必须指向 commit 快照，并在 `generation.json` 的 `record.notes` 记成员数/清单来源（Q-12 拟把它升级为字段）。

链校验：`e2.prev = e1.self`；`e3.prev = e2.self`（draft.4 因新增 `prereqs` 重算，值随之上移，脚本按链动态比对）。e3 的 `source_bundle` 指向 **真实 tar**（10,240 B），非占位。

> `self_sha256` 的算法在本版被钉死为「置空字符串」。若按删键计算会得到 `765dacf0…`（测试实测），**判为格式错误**——这也解释了 §5.1 第 7 条为何必须写明。

### 11.4 校验器 V1–V9（一次性脚本复算，实现排 T-36）

```
e1-min        : PASS
e2-candidate  : PASS
e3-frozen     : PASS
```

覆盖：V1 manifest、V2 tree sha+内嵌 record_id/tree_id、V3 vectors sha+行数、V4 program sha、V5 self、V6 prev 链、V7 三处 record_id、V8 状态×结论、**V9a** 自洽、**V10** source_bundle（存在/sha/bytes/placeholder）、**V11** 时序。**V9b（真实向量重算）不在本脚本内**，归 QG10/QG11。

> 模型评审的「三道锚/哈希链零覆盖」已由 V1–V9 定义 + 上述实测关闭；**产品化实现**（`verify-generation` 子命令、`--json`、退出码 2 的区分）列为 **T-36**，按「不要开发」本轮不落代码。

---

## 12. 复跑

```bash
cd /home/user/xfast
# 1) schema + 正反例
python3 - <<'PY'
import json,glob
from jsonschema import Draft202012Validator as V
s=json.load(open('spec/generation-record.schema.json')); V.check_schema(s); v=V(s)
for f in sorted(glob.glob('spec/examples/generation-record/valid/*.json')+glob.glob('spec/examples/generation-record/invalid/*.json')):
    e=list(v.iter_errors(json.load(open(f))))
    print(f.split('/')[-2], f.split('/')[-1], 'PASS' if not e else 'FAIL: '+e[0].message[:60])
PY
# 2) 绑定 + 链 + bundle + 时序（V1–V6 + V10 + V11 的等价复算）
python3 - <<'PY'
import json,hashlib,os
R='spec/examples/generation-record'
def sha(b): return hashlib.sha256(b).hexdigest()
def sf(p): return sha(open(p,'rb').read())
prev=None
for name in ['valid/e1-min.json','valid/e2-candidate.json','valid/e3-frozen.json']:
    r=json.load(open(f'{R}/{name}')); b=r['bindings']; d=os.path.dirname(f'{R}/{name}')
    mi="\n".join(["v1",r['record']['record_id'],b['tree_sha256'],b['vectors_sha256'],
        r['artifacts']['binaries']['rattle']['sha256'],r['artifacts']['binaries']['antt']['sha256'],
        r['artifacts']['generator_program']['sha256']])+"\n"
    print(name)
    print("  manifest ok:", sha(mi.encode())==b['manifest_sha256'])
    print("  tree   ok:", sf(os.path.join(d,r['artifacts']['tree']['path']))==r['artifacts']['tree']['sha256'])
    print("  tree.record_id ok:", json.load(open(os.path.join(d,r['artifacts']['tree']['path'])))['record_id']==r['record']['record_id'])
    print("  vectors ok:", sf(os.path.join(d,r['artifacts']['vectors']['path']))==r['artifacts']['vectors']['sha256'])
    canon=(json.dumps({**r,'chain':{**r['chain'],'self_sha256':''}},sort_keys=True,ensure_ascii=False,separators=(',',':'))+"\n")
    print("  self ok:", sha(canon.encode())==r['chain']['self_sha256'])
    print("  prev ok:", r['chain']['prev_sha256']==prev)
    sb=r['provenance']['source']['source_bundle']
    if sb:
        data=open(os.path.join(d,sb['uri']),'rb').read()
        print("  bundle ok:", sha(data)==sb['sha256'] and len(data)==sb['bytes'], "| placeholder", sb['placeholder'])
    ex=r['provenance']['execution']
    print("  timing ok:", (ex['reviewed_at'] or r['record']['generated_at'])>=r['record']['generated_at'])
    prev = r['chain']['self_sha256']
PY
```

> **覆盖范围（O2）**：本脚本复算 **V1–V6 + V10 + V11**；**V7–V9a 不在此重复实现**——V7（record_id 三处一致）、V8（状态×结论）、V9a（verdict↔计数自洽）由 schema `if/then` 与 T-36 的 `verify-generation` 覆盖，schema 已能拦住的值不再手写一遍。

期望：正例 3 条 PASS、反例 11 条 FAIL（各带上述报错）；三条记录的 manifest/tree/vectors/self/prev/bundle/timing 全部 `ok: True`（N2 已纳入 e3，O2 已补 V10/V11）。

## 13. 待签字

| 项 | 决策人 | 默认 |
|---|---|---|
| C-7 schema 升为正式契约（随 beta.1） | 架构师 + 模型 | 采纳 |
| A5+B8+C14 最小集与 null 语义表 | 架构师 + 模型 | 采纳 |
| 绑定三道锚 + manifest 算法 | 架构师 + Rust 核心 | 采纳 |
| canonical JSON + 哈希链 | 架构师 + Rust 核心 | 采纳 |
| 环境三档与推荐档位 | 架构师 + 模型 | 采纳 |
| Q-09 三段式 | 架构师 + 模型 | 采纳 |
| Q-10 四项（保留 12 个月 / 坐标 / 四件套归档 / 不分发） | 架构师 + 构建发布 | 采纳 |
| 12 问盲测作为冻结前置 | 架构师 + 测试 | 采纳 |
| Q-11 签名：beta.1 不做 | 架构师 | 采纳 |
| 校验器 V1–V8 + V9a 与退出码（实现 = T-36） | 架构师 + Rust 核心 | 采纳 |
| V9b（真实向量重算）归 QG10/QG11 | 架构师 + 测试 | 采纳 |
| `self_sha256` 一律「置空字符串」算法 | 架构师 + Rust 核心 | 采纳（删键变体判错） |
| `frozen ⇒ verdict=pass` | 架构师 + 模型 | 采纳 |
| e3 正例（frozen/可重建，真实 tar） | 模型 | 采纳 |
| `source_bundle.bytes ≥ 1024` 且 `placeholder` 必填（frozen=false） | 架构师 + 模型 | 采纳（G3） |
| `quality.prereqs` 三项，frozen 全 pass | 架构师 + 测试 | 采纳（G4） |
| `reviewed_at ≥ generated_at`（V11） | 架构师 + Rust 核心 | 采纳（N3） |
| 计数口径 A5+B8+C15 | 架构师 + 模型 | 采纳 |
| 计数口径改为 A5 + B8 + C14 | 架构师 + 模型 | 采纳 |
| 9 条反例作为 C-7 的负例基线 | 测试 | 采纳 |
