# Xfast 2027-01-01 发布报告（最终 · 含 QA R2 对账）

| 项 | 值 |
|---|---|
| 日期 | 2027-01-01（GMT+8） |
| **最终结论** | **`NOT RELEASED`（不发）**；不是 `RETRACTED`（撤稿），不是 `GO` |
| 性质 | 发布日终局报告：汇总执行事实、证据与偏差；**不改设计、不改判据、不改看板** |
| 终局依据 | `evidence/2027-01-01-W6-decision.md` §10（08:16 追加签发） |
| 报告时刻 | 2027-01-01 08:30–08:32（GMT+8；含 QA R2 对账编辑） |
| 版本口径 | `v0.8.0-alpha.0`（contract + skeleton preview）——**已备 HOLD 包、未发布** |
| 发布动作计数 | tag **0**；Release **0**；资产上传 **0**；下载复验 **0**；撤稿动作 **0** |
| HOLD 包 | `dist-hold/` **13 文件**；UPX **161,220 B**（raw 2,083,000 / stripped 393,528）；`SHA256SUMS` **12/12**；SBOM 14,305 B；NOTICE 3,984 B；README 4,151 B；`RELEASE.md` 12,839 B——**已备、未上传** |
| QA 复核 | `evidence/2027-01-01-QA-gate-report.md`（R1 + 附录 A R2）；R2：QG7 **FAIL→PASS**；结论仍 `NOT RELEASED / HOLD` |
| 设计基线 | `design/Xfast-v0.8.0-beta-design.md` = `329b92474c5e38c63fe9f250f10f3d55c31989b4abcaa79b38d9ddb3226cf1da`（实测一致） |
| 看板基线 | `design/day1-task-board.md` = `441823118d7951cbdc2dcb4065bbc3cde2a81a2db435ce812dbe5bdcdccb544a`（实测一致） |
| 输入偏差 | `D-INPUT-1`（看板输入哈希不成立）、`D-INPUT-2`（PM 两文件时间戳前填，已更正） |

---

## 1. 执行摘要

**今日不发布。** 2027-01-01 没有创建任何 git tag、GitHub Release 或上传发布资产，也没有可撤回的发布对象；因此本日结论是 **`NOT RELEASED`**，**不是撤稿**。

W6 §10 的定义性结论是「无仓库、无发布资产、无 `RELEASE.md`、无法复验」。BUILD 在 08:20–08:25 完成 HOLD 包后，**「无发布资产 / 无 `RELEASE.md`」已在本地包层面消解**：`dist-hold/` 现有 13 个文件，含 alpha `SHA256SUMS`、SBOM、`RELEASE.md`、NOTICE、README、LICENSE 与 UPX 二进制。但发布所需的**载体**仍为 0——无仓库、无 tag、无 Release、无上传，因此定义性不能发的结论不变，准确表述是：**有包、无载体、不可下载复验**。

当前仍成立的硬约束：

1. **无写权限仓库**：08:15 实测 `gh repo create Quality-Project-Creator/xfast --private` 返回 GraphQL `Resource not accessible by integration (createRepository)`；`POST /user/repos` 返回 `403`。组织与个人两条建仓路径同时关闭。证据已落盘：`evidence/2027-01-01-repo-create-403.log`。
2. **无 tag / Release / 上传**：没有仓库即没有 tag、Release 与资产上传位置；本地 `dist-hold/` 包不可下载，不构成发布。
3. **无 `RELEASE.md` 落地位置**：HOLD 包内已有 `RELEASE.md`（12,839 B，顶部 `NOT RELEASED / HOLD` 标注），但未进入任何仓库；对外不能引用。
4. **无法复验**：无 Release → 无下载对象 → 30 分钟下载复验不可能。

**今日真实产出**：

| 项 | 状态 |
|---|---|
| 四份契约冻结（G0） | **PASS 4/4**：C-1 1.0.0 / C-2 1.0.1 / C-3 1.1.0 / C-4 1.0.0，指纹逐字节一致 |
| 契约样例 | C-1 **15/15**、C-2 **12/12**、C-4 4 文件、C-3 拒载判据 18 条 |
| M0 开工门 | **不签发**；M0 顺延 2027-01-02 08:00；`src/` 为空，无产品代码 |
| G1 核心实际状态 | HOLD 包 alpha 骨架 **161,220 B（UPX）**；stripped 393,528 B；raw 2,083,000 B；`--version` = `xfast 0.8.0-alpha.0`；`analyze` **stdout 0 B + 退出码 5**；**0 条规则可执行** |
| HOLD 包（新） | `dist-hold/` **13 文件**；`SHA256SUMS` **12/12 OK**；UPX `--test` OK；解压回 393,528 B 且 SHA 命中；SBOM 14,305 B；NOTICE 3,984 B；README 4,151 B；`RELEASE.md` 12,839 B |
| G2 规则/模型实际状态 | 契约层 6/6 PASS；交付层 **0/2**；12 条规则 **0/12 命中**；`.xfd` **0 个** |
| QG1–QG7 | **QG4 / QG6 / QG7 三门 PASS；QG1 契约侧 PASS / 产品门 N/A；QG2 / QG5 不可判定；QG3 未通过**（记法见 §7） |
| QA R2 | QG7 **FAIL→PASS**；F-01 / F-02 / F-03 **CLOSED**；R2-F1 / F2 / F3 与 F-04 / F-05 **OPEN** |
| 仓库兜底 | **失败**：`createRepository` 403；PM 同意书失效，公告稿 HOLD |

---

## 2. 设计/看板哈希与输入偏差

### 2.1 基线哈希（实测）

| 文件 | 期望 | 实测 | 判定 |
|---|---|---|---|
| `design/Xfast-v0.8.0-beta-design.md` | `329b92474c5e38c63fe9f250f10f3d55c31989b4abcaa79b38d9ddb3226cf1da` | 同左 | **一致** |
| `design/day1-task-board.md` | `441823118d7951cbdc2dcb4065bbc3cde2a81a2db435ce812dbe5bdcdccb544a`（D0 §6） | 同左 | **一致** |

### 2.2 输入偏差

| ID | 偏差 | 实测/处置 | 影响 |
|---|---|---|---|
| **D-INPUT-1** | Flow 给定的看板哈希 `a9071c…` 与实测不符 | 实测 `441823118d7951cbdc2dcb4065bbc3cde2a81a2db435ce812dbe5bdcdccb544a`；与 D0 §6 记录一致（两次独立计算相同） | **按实测判定**；未改看板任何字节；输入值记录为偏差 |
| **D-INPUT-2** | PM 两份文件前填时刻：同意书标注 08:35、公告稿标注「08:40 实测」，晚于实际 mtime（08:13:32 / 08:14:15） | **已更正**：同意书改为 08:13；公告稿改为 08:14；均加注 D-INPUT-2 | 内容与条件不变；W6 明确「采信内容、不采信生效/时刻」；本文与两文件以实际时刻为准 |

### 2.3 记录哈希过期（G0 记录层，非契约漂移）

| ID | 文件 | 冻结卡记录 | 实测 | 处置 |
|---|---|---|---|---|
| G0-D-01 | `spec/beta0-rules.md` | `82bd4672…e7e72ff` | `ac8ada5c25d1f85ae57da518fb8a560e142c6e74e3d174b9438d25afcaf03297` | 两独立副本同值；非本地篡改；beta.1 前做编辑级更正，不改判据 |
| G0-D-02 | `spec/quality-gates.md` | `2ece3bac…816aaea` | `e815059f8e96e063ec0c29bd9f90122693ae6aafcf4b19a29895d6896d82ac4b` | 最可能因 CR-007 晚于冻结快照；判据零改动；beta.1 前更正 |
| G0-D-03 | `spec/contract-freeze-record.md` | 内部版本字样：C-2/C-3 仍写 1.0.0，§7 仍写「X-3 待补」 | 机器可读元数据：C-1 1.0.0 / C-2 1.0.1 / C-3 1.1.0 / C-4 1.0.0 | 以机器可读元数据为权威；beta.1 前文案级更正 |

> 以上 3 项均为**记录/文案**偏差，不改变四份契约的逐字节基线与 QG1 判据；今日不修补，避免污染发布日证据。

---

## 3. 08:00 预检（T-24）

证据：`evidence/2027-01-01-preflight-0800.log`（08:04:52 落盘）。

| 项 | 状态 | 说明 |
|---|---|---|
| `org-access` | **FAIL** | 无法访问组织 `xfast-tools`（会员权限被拒）；08:04 日志 404 |
| `runner-quota` | PASS | `runners api ok`；**未给配额数值**，不足以判 C2-4 绿 |
| `upx-pin-download` | PASS | v5.0.2 linux amd64 下载 + sha256 匹配 |
| `upx-installed` | PASS | `upx 5.0.2` |
| `mirror:github.com` | PASS | HTTP 200 |
| `mirror:static.rust-lang.org` | PASS | HTTP 200 |
| `mirror:ghcr.io` | PASS | HTTP 401（可达） |
| `mirror:api.github.com` | PASS | HTTP 200 |
| `tool:git` / `python3` / `sha256sum` / `rustc` | PASS | rustc 1.96.0 |
| `unshare-net` | **UNVERIFIED** | `unshare -n` 被禁止（无 CAP_SYS_ADMIN）；需在 ubuntu-22.04 runner 上判定 P4 正例 |
| `assert-scripts` | PASS | `size_assert` 正例 + 超限必红（非空转） |
| **总体** | **PREFLIGHT: FAIL** | 不是 PASS；08:08 复跑因无 `GH_TOKEN` 变 `UNVERIFIED`，同样不是 PASS |

> 08:08 复跑与 08:04 的差异根因是本沙箱已无 `GH_TOKEN`（脚本跳过组织探测），**不得**当作「后来变绿」。M0 判定以 08:04 的 FAIL 为准。
>
> **QG4 关系**：预检脚本用的 `unshare -n` 仍为 `UNVERIFIED`；QA R2 在 HOLD 包上另用用户命名空间 `unshare -rn` 完成离线复跑并判 QG4 PASS。两者路径不同，不互相替代；CI P4 仍需在具备 CAP_SYS_ADMIN 的 runner 补证（R2-F1）。

---

## 4. G0 契约冻结复核：4/4 PASS

证据：`evidence/2027-01-01-W6-decision.md` §3（08:07–08:09 复跑）。

| # | 契约 | 冻结版本 | 冻结卡 | 实测 SHA-256 | 判定 |
|---|---|---|---|---|---|
| C-1 | YAML v1 输出 | 1.0.0 | `b30dbf0f…16d82661c` | `b30dbf0f825a0c78b5e13f82f68bcb808c5bffc47cf7ef8eb772f4716d82661c` | **PASS** |
| C-2 | Rule IR | 1.0.1 | `47d8c1d8…5a245` | `47d8c1d8773a3561887bf25e99194d916c7c7190e2dbdac3fcb6460eecd5a245` | **PASS** |
| C-3 | `.xfd` 模型头 | 1.1.0 | `e6b808b0…576aeb` | `e6b808b0dc855ea9654af505f6baf0615cc24715578466371c6428ca96576aeb` | **PASS** |
| C-4 | Agent NDJSON | 1.0.0 | `838e2f5c…7bd5e37` | `838e2f5cfdb1c6089ac55a9142db03ede5c28bf67745f61b9c84235877bd5e37` | **PASS** |

复核项：

- V2：`validate_yaml_contract.py --self-check` → **15/15**。
- V3：C-2 样例 12/12 通过。
- V4：C-4 NDJSON 4 文件全部可解析（帧数 4/2/2/1）。
- V5：C-3 头 512 B、拒载判据 R01–R18 共 **18** 条、8 个错误标识闭合。
- 结论：**四份契约零漂移，冻结有效**；记录层偏差见 §2.3。

---

## 5. M0 开工门：不签发

证据：`evidence/2027-01-01-W6-decision.md` §2。

| # | 判据 | 判定 | 依据 |
|---|---|---|---|
| C1 | 设计 v1.0 六方签字；D0–D6 完成 | **绿** | 设计文档哈希实测一致；T-01 冻结声明在位 |
| C2 | 12-31 前非 `src/` 环境准备（6 项细分） | **红** | 仅 C2-5（UPX 5.0.2）成立，**1/6**；组织/仓库/保护/CI/配额读数/离线正例均不成立 |
| C3 | ≥5 人当天并行；ARCH+TPM 专职协调 | **条件绿** | 排班仍为角色代号；姓名/联系方式未补录；不满足 T-26 加严点二 |
| C4 | 20:30 唯一 go/no-go 决策人 | **绿** | Q12 + T-25 全程岗机制已定 |

**裁定**：M0 **不签发**，顺延至 **2027-01-02 08:00（GMT+8）**；顺延不等于预批准。今日连带约束：

- `src/` 保持为空；不落 `xfast-api` 骨架（T-26 §5 的 08:05 动作不执行）。
- CR-002 的条件未执行；DR-2/DR-3 今日不启用。
- 不执行 §7.3 的 G1–G6 时刻表（无 M0 则整条 beta 流程无对象）。
- 产品实现（规则引擎、`xfast-modelgen`、`.xfd`）今日不得出现。

**01-02 恢复前提**：C2 六项全部有证据（组织/仓库/保护/CI 空跑 + 一次故意红/配额数值/离线 A0 正例）+ C3 落到姓名与联系方式 + PM/TPM 补签；由 W6 于 01-02 08:00 **重新判定**。

---

## 6. G1 / G2 实际状态

### 6.1 G1 核心：alpha 骨架 HOLD 包（本地，未发布）

证据：`evidence/2027-01-01-G1-core.md`（v2，08:17）、`evidence/2027-01-01-G5-assets.md`（08:26）、`evidence/2027-01-01-QA-gate-report.md`（R2）。

| 项 | 实测 |
|---|---|
| 产物 | `dist-hold/xfast-slim-v0.8.0-alpha.0-linux-x86_64`（UPX 压缩态） |
| 字节（UPX） | **161,220 B**（≤ 8,388,608 B；占限值 1.92%；压缩比 40.97%） |
| SHA-256（UPX） | `ecb355175f9b64c8fbca0a3ce07b19af111047d50feb18b4aacf1727e888205e` |
| stripped 对照 | **393,528 B**；SHA-256 `1fe3d45ee8f2ac92186ce201be9414848b588549903af2c559d2023a83b3199e` |
| raw 对照 | **2,083,000 B**；SHA-256 `b7b4cd8f467b27d8600c283bcf6577494d706fb4884bfe3e2d076dbacef2b09c`（临时副本已消失，F-05 OPEN） |
| UPX 可逆性 | `upx --test [OK]`；`upx -d` 回 393,528 B，SHA 命中 `1fe3d45e…3199e`；压缩态可直接运行 |
| HOLD 包 | **13 文件**；`SHA256SUMS` **12/12 OK**；清单恰好覆盖除自身外全部文件（无缺、无多） |
| `--version` | `xfast 0.8.0-alpha.0 (capacity: contract-preview)`，exit 0，49 B 逐字匹配 |
| `analyze` | **stdout 0 B**；stderr 920 B 诊断；**exit 5**（不产出任何 YAML / 不产出伪报告） |
| `licenses` | **8,420 B**；6 份声明；**5 份 MIT 全文**与包内 `licenses/*.txt` 逐字一致；PSF 为占位 |
| 自测 | **12 项 PASS / 1 项 ENV-BLOCKED**（`unshare -n` 容器禁止；`unshare -rn` 另行 PASS） |
| 形态 | 静态 ELF x86_64；UPX 压缩；**未签名**；**未发布** |
| 性质 | `tools/drill` 占位骨架，**不是产品实现**；0 条规则、无 `.xfd`、无模型 |

### 6.2 G2 规则与模型：契约冻结真，交付为空

证据：`evidence/2027-01-01-G2-model-status.md`（08:08）。

| 项 | 实测 | 判定 |
|---|---|---|
| 规则条数/分布 | 12 条；async 6 / bundle 4 / rerender 2 | PASS |
| 自动判定 | 10 auto + 2 advisory | PASS |
| 事实键 | 45 个、F01–F45 连续、41 规则事实 + 4 Router | PASS |
| `.xfd` 头契约 | frozen 1.1.0；512 B；R01–R18；8 错误标识 | PASS |
| 12 条命中 fixture | **0/12** | **FAIL** |
| fixture 实件 | 1/6 例、1/50 文件；`expected.yaml` 0/6 | **FAIL** |
| `.xfd` 可加载 | **0 个 `.xfd`**；无 `model` 子命令 | **FAIL/缺失** |
| 模型生成链 | 无 `xfast-modelgen`、无根 `Cargo.toml` | **缺失** |
| 规则接线/推理 | 无产品 `src/`、无 `.xfc`、0 条可执行 | **FAIL** |
| **汇总** | 契约层 6/6 PASS；交付层 **0/2** | **G2 不具备通过条件** |

---

## 7. QG1–QG7 记法（统一三态，禁美化）

| 门 | 今日记法 | 依据 |
|---|---|---|
| QG1 契约 | **契约侧 PASS / 产品门 N/A** | G0 4/4 + 15/15；但 `analyze` 不产出报告，无产品输出可做逐字节 QG1 |
| QG2 规则 | **不可判定** | 0/12 接线；无 `expected.yaml`；recall/precision 不可计算 |
| QG3 产物 | **未通过** | 仅 Linux 本地占位候选；QG3 矩阵发布已被 W6 §4 否决；Windows/macOS 为 BLOCKED（环境未测，非失败平台） |
| QG4 离线 | **PASS（HOLD 包 `unshare -rn`） / 预检口径 UNVERIFIED** | QA R2：netns 内仅 `lo` DOWN、`routes=0`、DNS 失败；`--version` exit 0、`licenses` exit 0/8,420 B、`analyze` exit 5/0 B；A1 的 6 例 `analyze` 成功不适用（本版设计性 exit 5、无分析能力）；预检 `unshare -n` 仍 UNVERIFIED，CI P4 待 runner 补证 |
| QG5 体积 | **不可判定（单平台体积读数 PASS，不等于整门通过）** | 161,220 B ≤ 8,388,608 B；UPX 40.97%；`upx --test` OK；但 QG5-A1 要求三平台，平台 1/3，且产物仍是 drill 占位、非真实 slim → 整门不可判定（单点读数不算通过） |
| QG6 合规 | **PASS（QA R2）** | 5 MIT 全文 + PSF 占位 = 6 声明；二进制内嵌全文；`check_licenses.sh` 两种调用 exit 0，删 PSF 负例 exit 1；A5 `cargo deny` 在无 Rust 依赖图的 HOLD 包上不适用（无根 `Cargo.toml`） |
| QG7 诚实 | **PASS（QA R2，原 FAIL 关闭）** | 4 条禁止性表述 + `NOT RELEASED / HOLD` + 与真实状态一致；F-01 / F-02 / F-03 **CLOSED**；R2-F1 / F2 / F3 为建议级；F-04 / F-05 仍 OPEN，不改变 QG7 |

> **本轮记法**：**QG4 / QG6 / QG7 三门 PASS**；QG1 契约侧 PASS、产品门 N/A；QG2 / QG5 不可判定；QG3 未通过。
>
> 不得写「七门全绿」；不得把 QG4 的 HOLD 包口径写成 CI/三平台已通过；不得引用 12-30 彩排的单点读数当作门禁通过。**三门 PASS 不构成发布放行**，结论仍是 `NOT RELEASED`。

---

## 8. 仓库兜底失败（`createRepository` 403）

证据：`evidence/2027-01-01-repo-create-403.log`（08:22 落盘，含命令、完整返回与时刻）；W6 §10.1（08:15 实测转述）。

| # | 实测 | 返回 | 含义 |
|---|---|---|---|
| E-1 | `gh repo create Quality-Project-Creator/xfast --private` | GraphQL `Resource not accessible by integration (createRepository)` | 当前凭据为 GitHub App user-to-server token（`ghu_`），未授予 `createRepository` |
| E-2 | REST `POST /user/repos` | `403`（`Resource not accessible by integration`） | 无 user scope；组织/个人两条建仓路径同时关闭 |
| E-3 | 2FA 状态查询 | GraphQL 无该字段；REST 返回 `null` | `null` ≠ 已开启；R-3 无法经 API 举证 |
| E-4 | `GET /orgs/xfast-tools` | `404` | 目标组织不存在；`xfast-tools/xfast` 无载体 |

**后果**：

- PM 同意书 **失效**（W6 §10.4）；重启需可写凭据 + 2FA 人工举证 + PM 重新签署 + ARCH 重新回执。
- alpha 公告稿 **HOLD**（不失效，保留重启通道）。
- 不得改用 Gist / 网盘 / 邮件附件 / 本地 zip 对外分发；不得把 12-30 `beta.0` 命名资产改名充当 alpha（自述版本仍是 `0.8.0-beta.0`，属虚标）。
- 今日无 tag、无 Release、无资产上传；因此**无撤稿动作**。

---

## 9. 未发布资产清单

### 9.1 HOLD 包（本地，均未上传、未发布）

> `dist-hold/` 是**已组装、未发布**的本地包；W6 §10.3 的「无发布资产」指**无上传、无 Release 载体**。本包不构成发布。

| 类别 | 路径 | 字节 | SHA-256 | 状态 |
|---|---|---|---:|---|
| HOLD 包 | `dist-hold/` | **13 文件** | — | 已备；未上传 |
| alpha 二进制（UPX） | `dist-hold/xfast-slim-v0.8.0-alpha.0-linux-x86_64` | **161,220** | `ecb355175f9b64c8fbca0a3ce07b19af111047d50feb18b4aacf1727e888205e` | 未上传；未签名 |
| stripped 对照 | `dist-hold/` 解压态（`/tmp`） | **393,528** | `1fe3d45ee8f2ac92186ce201be9414848b588549903af2c559d2023a83b3199e` | 不在包内；`upx -d` 可得 |
| raw 对照 | `/tmp/alpha0-states/xfast.raw` | **2,083,000** | `b7b4cd8f467b27d8600c283bcf6577494d706fb4884bfe3e2d076dbacef2b09c` | 临时副本已消失；F-05 OPEN |
| `SHA256SUMS` | `dist-hold/SHA256SUMS` | **1,080** | `0774b934ef8487c37fb2889e0040682ce14c32898de8f332e9ca961f13989e20` | **12/12 OK** |
| SBOM | `dist-hold/xfast-slim-v0.8.0-alpha.0-sbom.cdx.json` | **14,305** | `c41bb03721a2ad6b4d8443c3691a29f72611c2488d8f65112e1deafb0fcdae8e` | CycloneDX 1.5；8 components |
| NOTICE | `dist-hold/THIRD-PARTY-NOTICES.md` | **3,984** | `6f72153b4b8e25bae44cdf98bf5898afc8a8d96ceae49792abba8ab4671ed4e1` | 5 上游可核对 |
| README | `dist-hold/README.md` | **4,151** | `405e81526a74c9951121f6d0ceb10287dc6d19722819f647b393b0b1bd254b8c` | 未上传 |
| `RELEASE.md` | `dist-hold/RELEASE.md` | **12,839** | `cdd72b9c21a6224f24ae1cbe7998c8e0bb40d6a86ae4188afd8b84cf88379bf7` | 顶部 `NOT RELEASED / HOLD`；未上传 |
| `LICENSE` | `dist-hold/LICENSE` | **11,358** | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` | Apache-2.0 |
| `licenses/` | `dist-hold/licenses/`（6 文件） | **6,204** | 见 `SHA256SUMS` | 5 MIT 全文 + PSF 占位 |

### 9.2 禁止原样上传的 beta.0 旧资产

| 类别 | 路径 | 字节 | SHA-256 | 状态 |
|---|---|---|---:|---|
| beta.0 命名二进制 | `dist/xfast-slim-v0.8.0-beta.0-linux-x86_64` | 172,876 | `fb601a23c81a73f7130e2e43677ca02c842b90a678aa180ac0bd46022cda8c9c` | **禁止原样上传**（自述 beta.0） |
| beta.0 raw | `out/xfast-slim-v0.8.0-beta.0-linux-x86_64.raw` | 410,712 | `9167e5a1ba376e3f30341afe85f26adb92da0ba82aa7c46a995233dfc11598a9` | 禁止原样上传 |
| beta.0 SBOM | `dist/xfast-slim-v0.8.0-beta.0-sbom.cdx.json` | 609 | `e01a0058844a059429bd24962bae187bfed76fe6d656817ce7fb088389d37893` | 含 beta.0 字样；禁止原样上传 |
| beta.0 `SHA256SUMS` | `dist/SHA256SUMS` | 298 | `9e6a9a086cf629b0639ec9fa72a4bceb5a70dc6c176d0a3b50cd34c54d1a1be7` | 仅覆盖 beta.0 三件；不能作 alpha 清单 |

### 9.3 发布动作与物资状态

| 物资/动作 | 状态 |
|---|---|
| alpha `SHA256SUMS` | **已备**（HOLD 包内，12/12） |
| alpha SBOM | **已备**（14,305 B） |
| `RELEASE.md` | **已备**（12,839 B，包内） |
| 仓库根 `LICENSE` | **已放置**（11,358 B） |
| tag `v0.8.0-alpha.0` | **未创建** |
| GitHub Release | **未创建** |
| 上传资产 | **0 件** |
| 30 分钟下载复验 | **未执行（无下载对象）** |
| 签名产物（`.sig` / `.bundle` / `.pem`） | **0 个** |
| Windows x86_64 产物 | **未构建、未上架** |
| macOS arm64 产物 | **未构建、未上架** |
| Linux aarch64 产物 | **未构建** |

---

## 10. 问题清单

### 10.1 QA R1 / R2 发现状态

证据：`evidence/2027-01-01-QA-gate-report.md`（R1 §10；R2 附录 A.3–A.5）。

| ID | 级别 | 描述 | R2 状态 | 证据/处置 |
|---|---|---|---|---|
| **F-01** | 中 | `licenses` 能力被低报（5 处），并因此把 QG6 判「不通过」 | **CLOSED** | `RELEASE.md:46,89,158,181-182`；`README.md:43` 已改为「内嵌 5 份 MIT 全文」；QG6 改 PASS |
| **F-01b** | — | PSF 版本串不再手改 | **CLOSED** | PSF 回退 pin 原文（`a1852981…f567`，864 B）；`RELEASE.md:173` 主动披露版本串仍写 `v0.8.0-beta.0` |
| **F-02** | 中 | QG4 状态过期 | **CLOSED（附 R2-F1）** | `RELEASE.md:87` 已改为「在本 HOLD 包上 PASS」；预检 `unshare -n` 口径未写入包内文档 |
| **F-03** | 低 | G5 证据写「12 个文件」，实际 13 个 | **CLOSED** | G5 证据已改「13 个文件 = 12 条清单 + `SHA256SUMS` 自身」 |
| **R2-F1** | 低-中 | 包内文档未写「预检 `unshare -n` 仍 UNVERIFIED」，读者可能把 QG4 读成全门通过 | **OPEN** | `RELEASE.md:87` 补一句；改动后须重算 `SHA256SUMS` |
| **R2-F2** | 低 | `RELEASE.md:87` 写「DNS 失败（`curl` exit 6）」，默认代理环境下实测 exit 7 | **OPEN** | 改为「`curl` 非零（去代理 6 / 保留代理 7）」 |
| **R2-F3** | 低 | G5 证据 `:65` 仍写「8,420 B（摘要）」，与同文件 §7.1「全文」自相矛盾 | **OPEN** | 下一轮改为「8,420 B（6 份声明，含 5 份 MIT 全文）」 |
| **F-04** | 低 | `check_assets.sh --allow-missing` 不识别平台名 `windows`，只认 `windows_exe`/`windows_zip` | **OPEN** | 增加别名映射，或对未识别键名直接报错 |
| **F-05** | 中 | raw 态（2,083,000 B / `b7b4cd8f…`）临时副本已消失，无法独立复算 | **OPEN** | 三态原始产物落持久目录，或记录可再生成命令 |

### 10.2 仍开放的发布/工程问题

| ID | 问题 | 证据 | owner | 处置 / 去向 |
|---|---|---|---|---|
| **B-0** | GitHub 写权限缺失：`createRepository` 403 / `POST /user/repos` 403 / 组织 404 | `evidence/2027-01-01-repo-create-403.log`；W6 §10.1 | 用户 + BUILD | 01-02 M0 前置；恢复标志：`gh repo create --private` 成功或 `POST /orgs/xfast-tools/repos` 成功 |
| **D-INPUT-1** | 看板输入哈希 `a9071c…` 不成立 | W6 §1.2 | PM/助理 | 已按实测 `4418…` 记录；未改看板 |
| **D-INPUT-2** | PM 两文件时间戳前填（08:35/08:40 > mtime 08:13/08:14） | W6 §10.4；两文件 mtime | PM | **已更正**为 08:13/08:14，并加注；内容不变 |
| **G-2** | 退出码 5 不在 G1 所引既有表（0/2/64/65/66）内 | `evidence/2027-01-01-G1-core.md` §7 | ARCH + PM | **待登记**：在公告/`--help` 口径显式列入 `5 = analyze unavailable in this build`；未擅自改设计文档；beta.1 前统一 |
| **G0-D-01** | `beta0-rules.md` 记录指纹过期 | W6 §3.4 | 模型 + ARCH | beta.1 前编辑级更正；不改判据 |
| **G0-D-02** | `quality-gates.md` 记录指纹过期 | W6 §3.4 | 测试 + ARCH | beta.1 前编辑级更正；判据零改动 |
| **G0-D-03** | `contract-freeze-record.md` 内部版本字样不一致 | W6 §3.4 | ARCH | beta.1 前文案级更正 |
| **G-6** | 产物未签名 | G1 §7；QA R-05 | BUILD | 今日不发布；解除 HOLD 前定签名方案 |
| **G-7** | 仅 `x86_64-unknown-linux-musl` | G1 §7；QA R-01 | 架构 | alpha 明示仅此平台；Win/mac/aarch64 进 beta.1 |
| **2FA** | 2FA 状态无法经 API 举证 | `2027-01-01-repo-create-403.log` §4 | 用户 + PM | 重启时用账号安全页截图（脱敏）+ 签署人书面确认；不得把 `null` 当已开启 |
| **T-22** | 撤稿演练未在真实 Release 上闭环 | W6 §10.5 B-5 | 测试 + BUILD | beta.1 在真实 Release 上补做；今日无 Release，不适用 |
| **R2-F1** | 预检 `unshare -n` UNVERIFIED 未写入包内文档 | QA R2 §A.5 | PM/文档 owner | 解除 HOLD 前补；改 `RELEASE.md` 后重算 `SHA256SUMS` |
| **R2-F2** | `curl` 退出码表述单一环境化 | QA R2 §A.5 | PM/文档 owner | 改为「非零（去代理 6 / 保留代理 7）」 |
| **R2-F3** | G5 证据内部低报残留 | QA R2 §A.5 | BUILD | 下一轮修正证据文本 |
| **F-04** | `--allow-missing` 平台名别名缺陷 | QA R1 §9 / R2 §A.3 | 工具 owner | beta.1 前修脚本 |
| **F-05** | raw 态不可复算 | QA R1 §4 / R2 §A.3 | BUILD | 落持久存储或记录再生成命令 |

### 10.3 已关闭的旧快照问题

| ID | 旧问题 | 关闭依据 |
|---|---|---|
| **A-1** | 无 alpha `SHA256SUMS` / alpha SBOM / `RELEASE.md` | HOLD 包已备：`SHA256SUMS` 1,080 B（12/12）、SBOM 14,305 B、`RELEASE.md` 12,839 B |
| **G-4** | alpha 骨架未 UPX | 已 UPX：161,220 B；`upx --test` OK；`upx -d` 回 393,528 B 且 SHA 命中 |
| **C-1** | 仓库根无 `LICENSE` | 已放置 `LICENSE`（11,358 B，Apache-2.0），包内与根目录一致 |
| **W6-E** | `createRepository` 403 原件未落盘 | 已落盘 `evidence/2027-01-01-repo-create-403.log`（08:22） |

> 以上问题**不改变**今日 `NOT RELEASED` 结论；除已关闭项外，其余均进入 01-02 / beta.1 输入。

---

## 11. beta.1 输入摘要

### 11.1 01-02 08:00 M0 重判输入

| # | 输入 | 要求 |
|---|---|---|
| A-1 | **B-0 GitHub 写权限** | 有可写凭据；`gh repo create --private` 成功或组织建仓成功 |
| A-2 | C2-1…C2-6 | C2-1 仓库 `private:true`；C2-2 保护含 P0/P1/P2 + 一次直推被拒 GH006；C2-3 全绿 run + 一次故意红 run；C2-4 配额数值 ≥2000 且 `macos-14` 可用；C2-5 UPX 5.0.2（沿用）；C2-6 `unshare -n` A0 正例 |
| A-3 | C3 | 姓名 + 联系方式落到排班表；不接受角色占位 |
| A-4 | 签字 | PM 副署 + TPM 副署 |
| A-5 | 判定规则 | 仍未满足 → 再次顺延，不预批准；M0 未签发期间 `src/` 保持空、CR-002 条件不执行、DR-2/DR-3 不启用 |
| A-6 | 今日产出定性 | 零产品代码 + 契约冻结有效 + W6 判定件 + HOLD 包 + 证据集；不得把 `tools/drill` 当产品基线 |

### 11.2 beta.1 范围与门禁输入

| # | 输入 | 说明 |
|---|---|---|
| B-1 | 契约基线 | C-1 `1.0.0` / C-2 `1.0.1` / C-3 `1.1.0` / C-4 `1.0.0`；beta.1 不得改语义 |
| B-2 | 记录类更正 | G0-D-01/02/03，编辑级、无需 CR；判据本身不改 |
| B-3 | 待实现清单 | 12 条规则引擎；`.xfd` + `xfast-modelgen` + `model verify`；`xfast licenses` 内嵌全文（HOLD 包已具备 8,420 B / 5 份全文）；Windows（mingw-w64 或 windows runner）与 macOS（macos-14 runner）工具链 |
| B-4 | 门禁重做 | QG3 矩阵须按 W6 §4.4 六条重新申请；QG5 用真实 slim 重测（HOLD 包 161,220 B 仅为 drill 占位读数，不作 QG5 整门通过）；QG4 A0 正例须在 runner 上判定（预检 `unshare -n` 仍 UNVERIFIED） |
| B-5 | 演练 | T-22 撤稿演练需在真实 Release 上补做 |
| B-6 | 口径一致性 | 01-01 对外结论为「**不发**」，**不是**「已发并撤稿」；beta.1 的 Release/交接单须如此表述 |
| B-7 | QA 遗留 | R2-F1 / R2-F2 / R2-F3、F-04 / F-05 在解除 HOLD 前闭环；改包内文档后重算 `SHA256SUMS` |

---

## 12. 证据索引

| 证据 | 路径 | 用途 |
|---|---|---|
| W6 终局判定 | `evidence/2027-01-01-W6-decision.md` | NOT RELEASED、M0、G0、QG3、仓库兜底、D-INPUT-1/2、beta.1 输入 |
| QA 独立核验（R1 + R2） | `evidence/2027-01-01-QA-gate-report.md` | QA-V1…V7；F-01/F-02/F-03 关闭；R2-F1/F2/F3、F-04/F-05；QG7 PASS |
| G1 核心 v2 | `evidence/2027-01-01-G1-core.md` | alpha 骨架行为、exit 5、12 PASS/1 ENV-BLOCKED、G-1…G-8 |
| G5 资产证据 | `evidence/2027-01-01-G5-assets.md` | HOLD 包组装、13 文件、SHA256SUMS、UPX、SBOM、NOTICE |
| G2 模型状态 | `evidence/2027-01-01-G2-model-status.md` | 12 条冻结、0/12 命中、0 `.xfd`、交付层 0/2 |
| 08:00 预检 | `evidence/2027-01-01-preflight-0800.log` | FAIL、org-access、`unshare -n` UNVERIFIED |
| 建仓 403 原件 | `evidence/2027-01-01-repo-create-403.log` | 组织 404、GraphQL createRepository、REST 403、2FA null |
| HOLD 包 | `dist-hold/`（13 文件） | 二进制、`SHA256SUMS`、SBOM、`RELEASE.md`、README、NOTICE、LICENSE、licenses |
| 契约自检 | `evidence/0740-R13-contract-selfcheck.log` | 15/15 |
| 契约元数据/指纹 | `evidence/0741-R15-contract-metadata.log`、`0741-R16-fingerprints.log` | 版本与 SHA-256 |
| 契约冻结记录 | `spec/contract-freeze-record.md` | 版本/指纹/CR 依据 |
| 彩排七门 | `evidence/gates-20261230.md`、`evidence/0811-R51-gonogo-decision.log` | 12-30 NO-GO 基线 |
| 设计基线 | `design/Xfast-v0.8.0-beta-design.md` | `329b9247…2cf1da` |
| 看板基线 | `design/day1-task-board.md` | `4418231…cb544a` |
| 同意书（失效） | `docs/announcements/2027-01-01-alpha-repo-consent.md` | 失效/重启通道；时间戳已更正 |
| 公告稿（HOLD） | `docs/announcements/2027-01-01-alpha.0-draft.md` | HOLD；时间戳已更正；其 B-3/资产状态为 08:14–08:17 稿，重启前须按本报告与 HOLD 包刷新 |
| 对外不发公告 | `docs/announcements/2027-01-01-not-released.md` | 今日 `NOT RELEASED` 对外稿 |

---

## 13. 自检

| 检查 | 结果 |
|---|---|
| 是否声称「已发布」 | **否**：全文为 `NOT RELEASED`；tag/Release/上传均为 0 |
| 是否声称「已撤稿」 | **否**：明确「无撤稿动作」；不是 `RETRACTED` |
| 是否声称 beta / 12 条已实现 / 三平台 | **否**：仅契约冻结 + 0 条可执行 + Linux 本地 HOLD 包 |
| 是否把 BLOCKED/UNVERIFIED/不可判定写成绿 | **否**：QG4 仅记 HOLD 包 `unshare -rn` PASS，预检 `unshare -n` 仍 UNVERIFIED；QG2 / QG5 不可判定；QG3 未通过 |
| 是否把三门 PASS 写成发布放行 | **否**：QG4/QG6/QG7 PASS 仍 `NOT RELEASED`；能力侧 0 规则、1/3 平台 |
| 是否改设计/判据/看板 | **否**：设计 `329b9247…`、看板 `4418231…`、四契约指纹均未变 |
| 是否记录输入偏差 | **是**：D-INPUT-1、D-INPUT-2、G0-D-01/02/03 |
| 是否修正 D-INPUT-2 时间戳 | **是**：同意书 08:13、公告稿 08:14，均与 mtime 一致 |
| 是否记录 QA findings | **是**：F-01/F-01b/F-02/F-03 CLOSED；R2-F1/F2/F3、F-04/F-05 OPEN |
| 是否有未落盘证据 | **有（已登记）**：403 原件已落盘；F-05 的 raw 原始产物临时副本已消失、当前无法复算，作为证据缺口登记，不掩盖 |
| 是否给出 01-02 计划 | **是**：§11.1；不自动解锁、不预批准 |
