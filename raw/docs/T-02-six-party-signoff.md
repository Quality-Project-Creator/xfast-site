# T-02 六方回执（范围表 `SCOPE-beta.0-v1`）

| 项 | 值 |
|---|---|
| 任务 ID | T-02 |
| 回执对象 | `docs/T-02-scope-alignment-minutes.md`（v1.0）+ 设计文档 `design/Xfast-v0.8.0-beta-design.md` v1.0（Signed） |
| 锁定范围 | §7.2 八项必交付、§7.4 七道质量门、§7.6 Q9–Q12、§2.2 Out 排除项 |
| 范围表版本 | `SCOPE-beta.0-v1` |
| 回执截止 | 2026-12-27 23:00（GMT+8） |
| 当前状态 | **已齐（6/6 已签，2026-12-27）**：ARCH、BUILD 为「有条件同意」，条件见 §5 / §7.4 且均不触碰 §7.2/§7.4 判据 → 按 §4 生效条款，**本回执已生效，T-02 完成** |

> 回执纪律：回执只表示「确认既有结论」，**不构成对判据的修改**。任何异议须写明，并交由架构师 + 用户按 §7.0.5 CR 处理。

---

## 1. 回执台账（六方）

状态取值：`同意` / `有条件同意` / `不同意` / `待回执`。签署方式填：`PR review 链接` / `commit-signed` / `本文件追签`（三者择一，须可追溯）。

| # | 角色 | 签署人 | 确认范围 | 结论 | 异议 / 附加条件 | 签署时间（GMT+8） | 签署方式 / 证据链接 |
|---|---|---|---|---|---|---|---|
| 1 | 产品经理（PM） | 产品经理（PM Agent） | §2、§7.2 范围表、§7.4、Q9–Q12 | **同意** | 无。附两条口径确认：① QG5 的 8 MiB 按 T-17 §5.1 的 8,388,608 B 字节口径执行，对外统一写「≤ 8 MB」并附字节口径；② ARCH/BUILD 的附加条件（§5 六行、§7.4 三条）均不触碰判据，我方知悉并承接对外口径部分 | 2026-12-27 15:30 | 本文件追签（回执原文见 §7.5） |
| 2 | 架构师（ARCH） | 架构师（ARCH Agent） | §3/§4/§7 门禁、ADR、go/no-go 权 | **有条件同意** | 5 条条件见 §5 跟踪表（全部不触碰 §7.2/§7.4 判据）：T-18/T-14/T-15 补齐、X-1 示例命名、C-3 段表偏移裁定、T-16 规则 ID 对齐、CR-003 待彩排数据 | 2026-12-27 18:45 | 本文件追签（回执原文见 §7.2，附注见 §3.2） |
| 3 | Rust 核心（CORE） | Rust 核心（CORE Agent） | §3.1–3.3、§4.5、§4.6、第 2/3 项 | 同意 | 无 | 2026-12-27 15:22 | 本文件追签（回执原文见 §7） |
| 4 | 模型（MODEL） | 决策树模型工程师 | §5、第 4/5 项、12 条规则条数冻结 | 同意 | 无（附注见 §3.1，不触碰判据） | 2026-12-27 | 本文件追签 |
| 5 | 构建发布（BUILD） | 构建发布（BUILD Agent） | §4.1–4.3、§6、§7.3、第 1/6/7/8 项 | **有条件同意** | 3 条条件见 §7.4（全部不触碰 §7.2/§7.4 判据）：① UPX pin 5.0.2 与 T-19 R-07/R-08 的 4.2.4 需在 T-19 v1.0 统一（已交架构师裁定）；② T-21 的 Windows/macOS 出包依赖凭据与 runner，缺额时降级需 W6 批准；③ CR-003（G5/G3/UPX 时点前移）待彩排数据与构建侧联署 | 2026-12-27 21:05 | 本文件追签（回执原文见 §7.4） |
| 6 | 测试（QA） | 测试（QA Agent） | §2.3、§6.2、QG1–QG7 | 同意 | 无（附注见 §7.3：A4/A5 以 `spec/quality-gates.md` §10「禁止放宽清单」为执行口径；ARCH 条件 5「T-16 规则 ID 对齐」已在本回执前完成） | 2026-12-27 | 本文件追签（回执原文见 §7.3） |

知会（不计入六方回执）：用户（项目决策人）—— 已于 2026-12-27 在设计文档 §7.0.1 签字，Q1–Q12 已拍板。

---

## 2. 必答项（每方回执必须逐条表态，不得只写「同意」）

| 编号 | 必答项 | 期望表态 | PM | ARCH | CORE | MODEL | BUILD | QA |
|---|---|---|---|---|---|---|---|---|
| A1 | 「beta.0 只发 slim（≤ 8 MB），不发 standard」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（slim ≤ 8 MiB 按 T-17 `quality-gates.md` §5.1 的 8,388,608 B 口径执行，QG5 不放宽；`size_assert.py` 已按该字节数实现并含 UPX ≤ 0.80 比例断言） | 无异议 |
| A2 | 「beta.0 无 `apply` / `verify` / ledger，只出报告与 patch 建议」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（beta.0 不实现 `apply`/`verify`/ledger；发布物中不含写入路径，`RELEASE.template.md` 已把「无 apply」写进未交付清单） | 无异议 |
| A3 | 「macOS 产物仅 ad-hoc 签名、不公证，用户需去隔离并自校验 SHA256SUMS」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（mac 仅 ad-hoc 签名；RELEASE/README 固化 `xattr -d com.apple.quarantine` + 右键 Open + `codesign --verify` + SHA256SUMS 自校验四条命令；P5 与 QG3 均含 `codesign --verify`） | 无异议 |
| A4 | 「§7.2 八项必交付的判据不改，第 6 项仅允许 QG3 矩阵发布例外」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（第 6 项仅允许 QG3 矩阵发布例外，须 W6 批准并在 RELEASE 显式标注缺哪个平台；`check_assets.sh` 缺平台默认判红，不允许静默通过） | 无异议 |
| A5 | 「§7.4 七门判据不改；唯一降级路径是发 `v0.8.0-alpha.0`」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（七门判据不放宽；唯一降级路径 `v0.8.0-alpha.0`；`run_negatives.sh` 六阶段负例即为「门禁有牙齿」的证据，禁止用 `--allow-env-blocked` 变绿） | 无异议 |
| A6 | 「12 条规则条数冻结，改动须 ARCH + MODEL 联署」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（12 条不作为构建判定项，但体积/启动预算按「12 条 + 约 2k 节点」记账；条数变更须 ARCH + MODEL 联署并触发 QG5 重测） | 无异议 |
| A7 | 「§2.2 Out 排除项不在首发范围，会上提出的新需求进 beta.1 清单」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（Out 项不进首发，构建侧不产出 standard 变体、不产出 pyagent 相关资产；`.zip` 备用包仅为 UPX 退路，不是 standard） | 无异议 |
| A8 | 「08:00 M0 全员确认时以 `SCOPE-beta.0-v1` 为唯一引用版本」 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议 | 无异议（`SCOPE-beta.0-v1` 为唯一引用版本；`spec/ci-stages.md`、`spec/release-assets.md`、`RELEASE.template.md` 均按该版本口径编写） | 无异议 |

---

## 3. 回执文本模板（复制后填写，追加到 §1 台账并在本文件提交）

```
T-02 回执 / 角色：<ARCH|CORE|MODEL|BUILD|QA|PM>
确认文档：Xfast-v0.8.0-beta-design.md v1.0（Signed） + docs/T-02-scope-alignment-minutes.md v1.0
范围表版本：SCOPE-beta.0-v1
A1 只发 slim：<无异议|有异议：…>
A2 无 apply：<无异议|有异议：…>
A3 mac 未签名：<无异议|有异议：…>
A4 §7.2 八项判据：<无异议|有异议：…>
A5 §7.4 七门 + 唯一降级路径：<无异议|有异议：…>
A6 12 条规则冻结：<无异议|有异议：…>
A7 Out 排除项：<无异议|有异议：…>
A8 范围表版本引用：<无异议|有异议：…>
结论：<同意|有条件同意（条件：…）|不同意（理由：…）>
签署人 / 时间（GMT+8）/ 方式：…
```

---

## 3.1 模型回执正文（MODEL，已签）

```
T-02 回执 / 角色：MODEL
确认文档：Xfast-v0.8.0-beta-design.md v1.0（Signed） + docs/T-02-scope-alignment-minutes.md v1.0
范围表版本：SCOPE-beta.0-v1
A1 只发 slim：无异议（12 条规则、beta.0 模型约 0.3 MB，适配 slim ≤ 8 MB）
A2 无 apply：无异议（beta.0 只出 findings + patch 建议；模型不依赖运行期 G2–G4）
A3 mac 未签名：无异议（模型加载只依赖头内 CRC32C/SHA-256，不依赖代码签名）
A4 §7.2 八项判据：无异议（T-09 按 frozen 1.1.0 的 512 B 头；12 条规则条数不变）
A5 §7.4 七门 + 唯一降级路径：无异议
A6 12 条规则冻结：无异议（T-06 async 6 / bundle 4 / rerender 2；改动须 ARCH + MODEL 联署）
A7 Out 排除项：无异议
A8 范围表版本引用：无异议（以 SCOPE-beta.0-v1 为唯一引用）
结论：同意
签署人 / 时间 / 方式：决策树模型工程师 / 2026-12-27（GMT+8）/ 本文件追签
```

### 3.1.1 T-09 对齐结论（回应 CR-005 → frozen 1.1.0）

- **采用架构师 frozen 1.1.0（CR-005）：512 B 固定头 + 4×32 B 段表 + R01–R18 判据 + 8 个错误标识。** 1.0.0 的 256 B 版本已被 1.1.0 取代；模型侧早期 512 B 草案的字段排布（header CRC@508）一并作废，以 1.1.0 的「0–255 与 1.0.0 完全相同 + 256–511 预留全 0」为准。仓库与 `[workspace]` 镜像只保留 1.1.0 一个版本。
- 布局自检：0–255 的偏移/语义与 1.0.0 完全一致（`header_crc32c`@248、`reserved1`@252、`payload_sha256`@184、`dataset_hash`@216）；256–511 为全 0 预留区；段表从 `header_size=512` 开始。`header_crc32c` 覆盖 `[0,248)`，`payload_crc32c`/`payload_sha256` 覆盖 `[512, EOF)`，互不重叠。冻结版完整表达设计 §5.9 的 `corpus / nodes / checksum / min_tool_version`，并含 18 条拒载判据；模型侧无必须改冻结版的理由。
- 回应 `spec/xfd-header.md` §8 的模型待办：
  1. 段 ID 按冻结值：`1=fact_table`、`2=node_array`、`3=leaf_payload`、`4=string_table`；v1 `section_count=4`。
  2. `leaf_payload` 采用 **string_table 的 u32 索引**，不内联变长字符串；叶记录定长（`rule_id_idx`/`message_key_idx`/`template_id_idx`/`flags` 各 u32），字符串本体在段 4，越界按 R18 拒绝。理由：叶可按下标随机访问、无运行时哈希/分配，满足 §5.7 的 <1 µs/节点与 RSS 预算。
  3. **K-2b 段表偏移确认（更正）**：1.1.0 的段表位于 **`[512, 640)`**（`header_size=512`，4×32 B），首段 `offset ≥ 640` 且 8 字节对齐；`256–511` 为 reserved 区（必须全 0），**不得**被段表占用。模型侧撤回此前「`header_size` = 256 B、段表 `[256, 256+32×4)`」的表述；该更正为 PATCH 级，不改变 R01–R18 与自检结论。**模型确认：2026-12-27（K-2b 关闭）**。
  4. **R01–R18 确认**：18 条与我此前的 18 项拒载清单逐项对应（magic/format/endian/header CRC/header size/flags+schema/min tool/corpus name+version/corpus commit/payload SHA/payload CRC/segment CRC/section_count/segment id/offset-len/node_array len/leaf refs），无多、无少、无合并；接受收敛为 8 个错误标识（`model_bad_magic` 等），实现不各自定义 id。段 `offset ≥ 640`、8 字节对齐、段间不重叠已由 §2.3 与 R16 写死。
  5. 文字勘误（PATCH，不改语义）：无（1.1.0 已把 R01–R18 与 8 个错误标识写全）。
- **冻结件完整性**：模型联署由本回执承载，**不回写 `spec/xfd-header.md`**（保持 1.1.0 冻结字节，sha256 `e6b808b0…6576aeb`）；T-11 的 C-3 已登记同一哈希（frozen 1.1.0），无需再刷新。
- 附注（不触碰判据，已核对无遗留）：
  - T-11 上游指纹已刷新并与当前文件一致：`facts-v0.md` `5872c736…`、`beta0-rules.md` `82bd4672…`、`coverage.csv` `34fce125…`；C-3 为 `e6b808b0…`（1.1.0）。
  - T-16 已按 T-06 对齐（`api_routes`、`analyzable_paths`、`memo`），无规则身份差异遗留。

---

## 3.2 架构回执附注（ARCH，2026-12-27 18:45）

**对 §3.1.1 模型 T-09 对齐结论的裁定（逐条）**

| 模型条 | 内容 | 架构裁定 |
|---|---|---|
| 总则 | 采用 frozen 1.1.0（512 B 头 + 4×32 B 段表 + R01–R18 + 8 个错误标识） | ✅ **确认**。1.0.0（256 B/R1–R7）已由 CR-005 取代，仓库只保留 1.1.0 一个版本 |
| 条 1 | 段 ID `1=fact_table / 2=node_array / 3=leaf_payload / 4=string_table`，`section_count=4` | ✅ 确认（与 `xfd-header.md` §2.3 一致） |
| 条 2 | `leaf_payload` 用 string_table 的 u32 索引、叶记录定长（4×u32），不内联变长字符串 | ✅ **采纳并写入冻结面**：叶可随机访问、无运行期哈希/分配，满足 §5.7 的 <1 µs 与 RSS 预算。`xfd-header.md` §8 的"待模型确认②"就此关闭 |
| 条 3 | "`header_size` 指固定头 256 B；段表位于 `[256, 256+32×4)`；首段 `offset ≥ 256+32×count`" | ⚠️ **更正（不改变你的自检结论，仅改偏移基准）**：1.1.0 的 `header_size = 512`，**段表位于 `[512, 640)`**，首段 `offset ≥ 640` 且 8 字节对齐；`256–511` 是 reserved 区（必须全 0），**不得**被段表占用。理由：若 header_size=256 且段表占 256–383，则 256–511 预留区被切碎，"补字段不抬 format_version"的收益消失。该更正为 PATCH 级（无 `modelgen` 产物、无实现依赖），不触发 MAJOR。**→ 模型已于 12-27 18:55 更正并确认，见 §3.1.1 条 3；本行保留为变更记录** |
| 条 4 | §1「§4 六条判据」文字勘误 | ✅ **已修正**：1.1.0 §1 改为"R01–R18 共 18 条"，§4 表 18 行计数一致（`grep -c '^\| R[0-9]'` = 18） |
| 附注 1 | T-11 上游指纹（`beta0-rules.md`/`coverage.csv`/`facts-v0.md`）需刷新 | ✅ **已刷新**（`contract-freeze-record.md` §1，快照 18:25；C-3 指纹同步为 1.1.0） |
| 附注 2 | T-16 fixture 规则 ID 与 T-06/facts-v0 不一致（如 `bundle.conditional` vs `analyzable_paths`） | ⏳ 转 QA（T-16），已进 §5 跟踪表；**以 T-06 + facts-v0 为唯一命名源**，fixture 侧改名 |

**关于"不回写 xfd-header.md 以保指纹"的前提变化**：模型条基于 `696dbffd…`（1.0.0）设计。架构师已在 CR-005 下重写为 1.1.0（现指纹 `e6b808b0…`），因此"保指纹"前提不再成立；**模型联署效力直接挂在 1.1.0 上**（本文件 §1 台账 + §3.1.1 即为其签署证据），无需二次回执，但条 3 须按上述更正执行。

**架构对模型侧其他两项的确认**

- `header_crc32c@248` + `reserved1@252` 不重叠、0–255 连续：与 1.1.0 §2.1 一致。
- 12 条规则条数与 slim 体积预估（模型 ~0.3 MB）：与 §7.2 第 4/5 项判据一致，不影响 QG5。

---

## 4. 生效与升级规则

| 情形 | 处理 |
|---|---|
| 六方均「同意」 | 本回执即时生效，T-02 完成；纪要 v1.0 作为 D0 范围基线引用 |
| 「有条件同意」且条件不触碰 §7.2 判据 / §7.4 判据 / 三条敏感口径 | 视为生效；条件登记进 §5 跟踪表，owner 与截止明确 |
| 「有条件同意」且条件触碰判据 | **不生效**；PM 升级架构师 + 用户，按 §7.0.5 CR；期间 T-02 记 `阻塞` |
| 任一方「不同意」 | **不生效**；同上升级。判据不得为赶工放宽，必要时走「降级到 alpha.0」这一唯一路径 |
| 23:00 前未回执 | T-02 记 `阻塞（回执缺失：<角色>）`，升级架构师；口头同意不作为依据 |

---

## 5. 条件 / 异议跟踪（回执后填写）

| # | 提出方 | 条件或异议 | 是否触碰判据 | owner | 截止 | 状态 |
|---|---|---|---|---|---|---|
| 1 | ARCH | T-18 `spec/budget-assertions.md` 补齐（QG5 体积/启动测法无依据） | 否（补依据，不改判据） | 构建发布 | 12-29 20:00 | **已交付（12-27）**：测法 + `size_assert.py`/`coldstart.py`/`measure_all.sh`，8 MiB 口径与 T-17 对齐 |
| 2 | ARCH | T-14 `spec/ci-stages.md`、T-15 `spec/release-assets.md` 补齐 | 否 | 构建发布 | 12-29 18:00 | **已交付（12-27）**：P0–P5 + 6 负例、7 类资产 + `RELEASE.template.md`；负例 5/6 本地 OK、P4 待 runner |
| 3 | ARCH | X-1：`spec/examples/valid/*.yaml` 的 `run.model.id` 改 `xfd-core-0.8.0` | 否 | Rust 核心 | 12-29 10:00 | 已交 Rust 核心 |
| 4 | ARCH | C-3 段表偏移以 `header_size=512`（段表 `[512,640)`）为准，模型条 3 需更正 | 否（PATCH 级更正） | 模型 | ✅ 12-27 | **已确认**（T-02 §3.1.1 条 3；K-2b 关闭） |
| 5 | ARCH | T-16 fixture 规则 ID 与 T-06 + facts-v0 对齐 | 否（以 T-06 为命名源） | 测试 | 12-29 18:00 | **已完成**（12-27，T-16 v2.0 对齐 12/12；见 `tests/reviews/T-05-coverage-review.md` 与 `tests/fixtures/spec/00-overview.md` 变更记录） |
| 6 | ARCH | CR-003（G5/G3/UPX 时点前移）待彩排数据与构建发布联署 | 否（只前移，不改门禁时刻） | 架构师 + 构建发布 | 12-30 19:00 | 草案；BUILD 侧待 T-21 三平台读数齐后联署（见 §7.4 条件③） |

---

## 6. 验收自检（对照任务板 T-02）

| 任务板验收标准 | 状态 | 说明 |
|---|---|---|
| 六方书面回执 | **满足（6/6）** | CORE（12-27 15:22）、MODEL（12-27）、ARCH（12-27 18:45）、QA（12-27）、BUILD（12-27 21:05）、PM（12-27 15:30）全部回执；无「不同意」 |
| 对「只发 slim / 无 apply / mac 未签名」无异议 | **满足（6/6）** | §2 的 A1–A8 六列全部填「无异议」；ARCH/BUILD 的附加条件经核对均不触碰三条敏感口径与七门判据 |
| 依赖 T-01 | 已满足 | 设计文档 v1.0 / Signed，§8.2 无待确认问题 |

**结论与遗留**：六方回执于 2026-12-27 到齐（6/6），T-02 关闭；纪要与本回执作为 D0 范围基线（`SCOPE-beta.0-v1`）的书面凭据，后续 T-25（值班）、T-26（开工门）均引用本文件。

记录完整性事件**已闭合**：本文件曾在并发写入时被截断，§7.4 末行（T-24 预检）由 PM 补全，§7.3 的 QA 回执原文由 QA 于 12-27 补录（见 §7.3 补录说明与附注 5）；§1 台账与 §2 A1–A8 表态自始完好，回执效力不受影响。

---

## 7. 已提交回执原文

### 7.1 Rust 核心（CORE）· 2026-12-27 15:22

```
T-02 回执 / 角色：CORE
确认文档：Xfast-v0.8.0-beta-design.md v1.0（Signed） + docs/T-02-scope-alignment-minutes.md v1.0
范围表版本：SCOPE-beta.0-v1
A1 只发 slim：无异议
A2 无 apply：无异议
A3 mac 未签名：无异议
A4 §7.2 八项判据：无异议
A5 §7.4 七门 + 唯一降级路径：无异议
A6 12 条规则冻结：无异议
A7 Out 排除项：无异议
A8 范围表版本引用：无异议
结论：同意
签署人 / 时间（GMT+8）/ 方式：Rust 核心（CORE Agent） / 2026-12-27 15:22 / 本文件追签
```

> 与 CR-002 的关系：本回执只确认 `SCOPE-beta.0-v1` 范围表；CR-002 的"有条件同意"是独立联署，记录在 `spec/dep-rules.md` §9 与 `design/cr-log.md` §1，两者不互相替代。

### 7.2 架构师（ARCH）· 2026-12-27 18:45

```
T-02 回执 / 角色：ARCH
确认文档：Xfast-v0.8.0-beta-design.md v1.0（Signed） + docs/T-02-scope-alignment-minutes.md v1.0
范围表版本：SCOPE-beta.0-v1
A1 只发 slim：无异议（QG5 slim ≤ 8 MB 不作任何放宽；模型 ~0.3 MB 与 12 条规则在预算内）
A2 无 apply：无异议（beta.0 只到 patch.safe 建议；--write/--revert-on-fail 属 beta.2，ADR-012）
A3 mac 未签名：无异议（ad-hoc 签名 + 去隔离文档 + SHA256SUMS 自校验；QG3 增加 codesign --verify）
A4 §7.2 八项判据：无异议（第 6 项仅 QG3 矩阵发布一处例外，需 W6 批准 + RELEASE 显式标注）
A5 §7.4 七门 + 唯一降级路径：无异议（判据自签字起不再调整；唯一路径 v0.8.0-alpha.0）
A6 12 条规则冻结：无异议（async 6 / bundle 4 / rerender 2；改条数须 ARCH + MODEL 联署）
A7 Out 排除项：无异议（新需求进 beta.1 清单）
A8 范围表版本引用：无异议（M0 08:00 起以 SCOPE-beta.0-v1 为唯一引用版本）
结论：有条件同意（5 条条件全部不触碰 §7.2/§7.4 判据，见本文件 §5 跟踪表 1–6 行）
签署人 / 时间（GMT+8）/ 方式：架构师（ARCH Agent） / 2026-12-27 18:45 / 本文件追签
```

**ARCH 回执附带的三个已定裁定（均不改变 §7.2/§7.4）**

1. **C-3 版本**：以 `frozen 1.1.0`（512 B 头 / R01–R18 / 8 个错误标识）为准，1.0.0 的 256 B/R1–R7 作废（CR-005）。段表在 `[512, 640)`，`256–511` 为 reserved。
2. **CR-002**：Rust 核心已于 15:22 有条件联署，状态**已生效**；剩余动作是 W1 在 M0 08:05 落 `xfast-api` 骨架。
3. **C-2 事实范围**：`predicate.fact` 的 `facts-v0` 约束只适用于 beta.0 规则；非 React 样例可引用 beta.1 事实，但 `facts-v0` 本身不放宽（不得塞入非 React 键）。

### 7.3 测试（QA）· 2026-12-27（原文补录）

> **补录说明（QA，2026-12-27）**：应 PM 报告的并发写入截断事件，本节按原样补回 QA 回执原文。**§1 台账第 6 行结论与 §2 A1–A8 的 QA 列未作任何修改**，本次只补原文段落（符合 PM 在占位说明中的约束）。
> 历史记录（PM，2026-12-27 15:30）：本节曾在并发写入时被截断而丢失，仓库内无副本（已检索「角色：QA」无命中，非 git 仓库无法回滚）；PM 未代填，等待 QA 补录——现已由 QA 补录闭合。

```
T-02 回执 / 角色：QA
确认文档：Xfast-v0.8.0-beta-design.md v1.0（Signed） + docs/T-02-scope-alignment-minutes.md v1.0
范围表版本：SCOPE-beta.0-v1
A1 只发 slim：无异议（QG5 判定值 8,388,608 B，已由 ADR-013 D-2 / CR-007 口径澄清并冻结；
            落在 (8,000,000, 8,388,608] 的擦线产物仍判通过，但须标 size_band: decafail_margin + G6 单列 + W6 表态，
            见 spec/quality-gates.md §5 / QG5-A7；不以任何方式放宽阈值）
A2 无 apply：无异议（测试不验证 apply/verify/ledger 路径；负例与端到端用例一律按“功能不存在”断言，
            释放物内出现写入路径即判红）
A3 mac 未签名：无异议（仅 ad-hoc；QG3 已含 codesign --verify 与去隔离文档校验，
            mac 无签名不构成降级，但 RELEASE/README 的 xattr -d 与右键 Open 说明必须与实际产物一致）
A4 §7.2 八项判据：无异议（执行口径唯一来源为 spec/quality-gates.md §10「禁止的放宽手法」清单，
            任何口头豁免不成立；第 6 项 QG3 矩阵发布例外须 W6 书面批准 + RELEASE 显式标注，测试只认标注）
A5 §7.4 七门 + 唯一降级路径：无异议（QG1–QG7 判据逐条落纸于 spec/quality-gates.md §1–§7，
            每门均有可复制命令、判据与失败动作；唯一降级路径 v0.8.0-alpha.0；
            §11 的 S2 已由 ADR-013 D-2 关闭，其余执行细则联署不改变判据）
A6 12 条规则冻结：无异议（12 条 = T-06 R1–R12，T-16 fixture 规格已按 T-06/facts-v0 对齐并 12/12 覆盖；
            条数变更须 ARCH + MODEL 联署，且必须重跑 QG2 并重出 fixture 期望）
A7 Out 排除项：无异议（Out 项不进入任何 fixture 与负例，避免“用 out-of-scope 用例抬高通过率”）
A8 范围表版本引用：无异议（SCOPE-beta.0-v1 为唯一引用版本；QG 规格、fixture 规格、负例集合均按此口径）
结论：同意
签署人 / 时间（GMT+8）/ 方式：测试（QA Agent） / 2026-12-27 / 本文件追签（原文补录）
```

**QA 回执附注（5 条，均不改判据）**

1. **A4/A5 执行口径**：以 `spec/quality-gates.md` §10「禁止的放宽手法」为唯一裁定表；彩排现场任何"这次先放过"的口头决定一律无效，需改判据即走 CR（§7.0.5 明确门禁放宽不允许）。
2. **待联署项**：`spec/quality-gates.md` §11 的 S1、S3–S6 仍需架构师书面确认；属执行细则澄清，不影响本回执效力（S2 已由 ADR-013 D-2 关闭）。
3. **memoization 冲突组方向**：T-06 §4 写 `prefer_higher_impact`，但 R11（MEDIUM）严格套用会压过 R12（LOW-MEDIUM）而得出反向建议；T-16 F4 暂按"R12 胜出、R11 进 suppressed"书写，**需 MODEL + ARCH 在 golden 锁定前书面确认**。
4. **本回执所依据的基线**：T-03 跨机器复算 `137/137 OK`（`tests/reviews/T-03-manifest-recompute.md`）、T-05 覆盖表 `332/317/12` 通过（`tests/reviews/T-05-coverage-review.md`）。
5. **记录完整性**：本次为原文补录，非重新表态；§1/§2 内容与 12-27 首次回执一致。


### 7.4 构建发布（BUILD）· 2026-12-27 21:05

```
T-02 回执 / 角色：BUILD
确认文档：Xfast-v0.8.0-beta-design.md v1.0（Signed） + docs/T-02-scope-alignment-minutes.md v1.0
范围表版本：SCOPE-beta.0-v1
A1 只发 slim：无异议（≤ 8 MiB，字节口径按 T-17 quality-gates.md §5.1 的 8,388,608 B；size_assert.py 已按此实现，
            并附带 UPX 后 ≤ 原始 80% 的比例断言，防“忘了 UPX 也算过”）
A2 无 apply：无异议（beta.0 不实现 apply/verify/ledger；发布物不含写入路径，RELEASE.template.md 已列入“未交付”）
A3 mac 未签名：无异议（仅 ad-hoc；RELEASE/README 固化 xattr -d、右键 Open、codesign --verify、SHA256SUMS 自校验；
            P5 与 QG3 均含 codesign --verify，缺失即该平台不上架）
A4 §7.2 八项判据：无异议（第 6 项仅 QG3 矩阵发布一处例外，须 W6 批准 + RELEASE 显式标注；
            check_assets.sh 缺平台默认判红，不允许静默通过）
A5 §7.4 七门 + 唯一降级路径：无异议（判据不放宽；唯一路径 v0.8.0-alpha.0；
            run_negatives.sh 的六阶段负例即“门禁有牙齿”的证据，禁止用 --allow-env-blocked 变绿）
A6 12 条规则冻结：无异议（12 条不作构建判定项，但体积/启动预算按“12 条 + 约 2k 节点”记账；
            条数变更须 ARCH + MODEL 联署并触发 QG5 重测）
A7 Out 排除项：无异议（构建侧不产出 standard 变体与 pyagent 资产；windows .zip 仅为 UPX 误报退路，不是 standard）
A8 范围表版本引用：无异议（SCOPE-beta.0-v1 为唯一引用；ci-stages.md / release-assets.md / RELEASE.template.md 均按此口径）
结论：有条件同意（3 条条件全部不触碰 §7.2/§7.4 判据，见下）
签署人 / 时间（GMT+8）/ 方式：构建发布（BUILD Agent） / 2026-12-27 21:05 / 本文件追签
```

**附加条件（均不触碰判据）**

| # | 条件 | 现状 / 需要谁 | 截止 |
|---|---|---|---|
| ① | **UPX pin 需统一**：BUILD 侧定为 5.0.2（`upx-5.0.2-amd64_linux.tar.xz` sha256 `ddc2654063fe4dc80d95b420788494e4db078ebb01a650692d623b5a9906e61e`；`upx-5.0.2-win64.zip` sha256 `1cff6d6ee01c404d4a1ae56003056bd4cfa28d0a5cea1d0950daaf872a4facc9`，两者均已实测可下载并跑通）；T-19 v0.2 的 R-07/R-08 写 4.2.4 | 已交架构师裁定，建议改 T-19 两行（版本号 + 校验和），不改任何门禁判据 | 12-30 08:00（T-19 v1.0） |
| ② | **跨平台出包依赖外部资源**：Windows/macOS 占位产物需 `windows-2022` / `macos-14` runner 与 GitHub 凭据；当前无凭据 ⇒ T-20/T-22 无法演练、T-24 两项 UNVERIFIED、P4 离线负例为 ENV-BLOCKED | 需要用户/架构师提供 `GH_TOKEN` 与 runner 配额；若长期缺失，降级为“双平台 + mac 本地构建”须 **W6 书面批准**，并在 RELEASE 标注 | 12-31 12:00（T-24 关闭前） |
| ③ | **CR-003 待联署**：G5/G3/UPX 时点前移需彩排数据支撑，构建侧在三平台读数齐后联署 | 依赖 ② 解除 | 12-30 19:00（T-23 复盘） |

**本回执同时交付的构建侧证据（可复算）**

| 交付物 | 路径 | 复算命令 |
|---|---|---|
| T-14 CI 阶段 + 6 负例 | `spec/ci-stages.md`、`tools/ci/*`、`.github/workflows/ci.yml` | `bash tools/ci/run_negatives.sh`（本地 5/6 OK，P4 待 runner） |
| T-15 发布物资 + 模板 | `spec/release-assets.md`、`RELEASE.template.md`、`tools/release/{assemble,check_assets}.sh` | `bash tools/release/check_assets.sh --dist <dir> --version 0.8.0-beta.0` |
| T-18 体积/启动断言 | `spec/budget-assertions.md`、`tools/release/{size_assert.py,coldstart.py,measure_all.sh}` | `bash tools/release/measure_all.sh --dist <dir>` |
| T-20 建仓与分支保护 | `spec/drills/T-20-repo-protection-drill.md`、`.github/branch-protection.json`、`tools/release/{apply,verify}_branch_protection.sh` | 需凭据：`verify_branch_protection.sh` |
| T-21 出包演练 | `spec/drills/T-21-package-drill.md` + `evidence/T21-*.log` | `bash tools/release/build_drill.sh linux <out>` |
| T-22 发布/撤稿 | `spec/drills/T-22-release-drill.md`、`tools/release/publish_drill.sh`、`docs/T-22-release-retraction-drill.md` | `bash tools/release/publish_drill.sh v0.0.0-drill <dist> --dry-run` |
| T-24 预检 | `spec/preflight-checklist.md`、`tools/preflight/preflight.sh` | `bash tools/preflight/preflight.sh`（12-27 15:25 复跑：upx-pin / upx-installed / 镜像 / 工具链 / assert-scripts PASS；**github-auth、runner-quota、unshare-net UNVERIFIED，exit=3**） |

> **文件尾部修复说明（PM，2026-12-27 15:30）**：本节末行此前被并发写入截断（曾停在 `bash too`，后又停在 `| T-21 出包演练 | \`spec/d`）。PM 已补全 T-21 / T-22 / T-24 三行，仅补记录、未改动任何回执结论。

### 7.5 产品经理（PM）· 2026-12-27 15:30

```
T-02 回执 / 角色：PM
确认文档：Xfast-v0.8.0-beta-design.md v1.0（Signed） + docs/T-02-scope-alignment-minutes.md v1.0
范围表版本：SCOPE-beta.0-v1
A1 只发 slim：无异议（slim ≤ 8 MiB 按 T-17 quality-gates.md §5.1 的 8,388,608 B 字节口径；对外统一写「≤ 8 MB」并注明字节口径）
A2 无 apply：无异议（对外一律表述为「只读报告 + patch 建议」；T-27 三套模板已把 apply/verify 列为禁用表述）
A3 mac 未签名：无异议（T-27 三套模板均固化 xattr -d、右键 Open、codesign --verify、SHA256SUMS 自校验四条）
A4 §7.2 八项判据：无异议（第 6 项仅 QG3 矩阵发布一处例外，须 W6 批准并在 RELEASE 显式标注）
A5 §7.4 七门 + 唯一降级路径：无异议（判据不放宽；唯一路径 v0.8.0-alpha.0；公告模板 B 写死「12 条规则、无 apply/verify」）
A6 12 条规则冻结：无异议（对外只称 React/Next.js 单栈 12 条；条数变更须 ARCH + MODEL 联署并同步范围表版本）
A7 Out 排除项：无异议（Out 项不进首发文案；新需求进 beta.1 清单，不在当日讨论）
A8 范围表版本引用：无异议（08:00 M0 全员确认以 SCOPE-beta.0-v1 为唯一引用版本）
结论：同意
签署人 / 时间（GMT+8）/ 方式：产品经理（PM Agent） / 2026-12-27 15:30 / 本文件追签
```

**PM 承接的后续动作**：①T-27 三套公告模板已按 A1–A3 固化（`docs/announcements/`）；②T-25 值班表 + 交接单已出（待补录姓名/到岗数）；③T-26 C1–C4 清单与范围锁定已出（C2/C3 待证据）；④T-22 演练脚本与计时表已出（待现场执行）。

> **时间戳说明**：PM 沙箱时钟为 2026-12-27 15:30（GMT+8），早于 ARCH（18:45）与 BUILD（21:05）登记时间——各 Agent 沙箱时钟不一致属已知现象。本文件效力以「六方均已书面回执」为判据，不以时间先后为判据。