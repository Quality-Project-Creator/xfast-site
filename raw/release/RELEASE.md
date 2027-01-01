# Xfast v0.8.0-alpha.0 — contract + skeleton preview（Linux 预览）

> ## `NOT RELEASED / HOLD`
>
> **2027-01-01 发布日最终裁定：`NOT RELEASED`；`v0.8.0-alpha.0` 处于 HOLD。**
> 本文件是**已组装、未发布**的发布物资：**未建仓、未创建 tag、未推送 GitHub、未创建 Release、未上传任何资产**。
> 文中所有“发布地址 / 下载”段落均为**计划**，在 HOLD 解除并经 W6 书面批准前不成立。
> 任何人都**不得**把本文件当作“已发布”的证据引用。

| 项 | 值 |
|---|---|
| 版本 | `0.8.0-alpha.0`（`xfast --version` 逐字：`xfast 0.8.0-alpha.0 (capacity: contract-preview)`） |
| 状态 | **NOT RELEASED / HOLD**（裁定日 2027-01-01） |
| 发布物资目录 | `/home/user/xfast/dist-hold`（本地包，未上传） |
| 平台 | **仅 Linux x86_64**；Windows / macOS 未构建、未上架 |
| 语料 | performance-experts `1.0.3`，commit 锁定见 `THIRD-PARTY-NOTICES.md` |
| 许可证 | 自有代码 Apache-2.0（`LICENSE`）；内置语料 MIT ×5（全文见 `licenses/`）；PSF 占位 |
| 构建可复现 | 工具链 pin：UPX `5.0.2`（`--best --lzma`）；体积口径 8 MiB = 8,388,608 B（ADR-013） |
| 能力标识 | `capacity: contract-preview` |

> **本版不是 beta，也不是可用的性能分析器。**
> 它是一次「契约 + 骨架」预览：四份契约已冻结并可独立验证，Linux CLI 骨架可运行；
> 但规则引擎尚未接线，`analyze` 不产出任何真实结论。

## 一句话

**契约与骨架可验证；规则集 12 条、无 apply/verify**——12 条为已冻结清单，本预览版未接线（0 条可判定）；仅 Linux；Windows/macOS 未上架。

## 本版是什么 / 不是什么

| | 内容 |
|---|---|
| 是 | 4 份冻结契约（YAML v1 / Rule IR / `.xfd` 头 / Agent NDJSON）+ 参考校验器；Linux x86_64 CLI 骨架（验证构建、打包、校验和与许可入口，不验证分析能力）；契约示例 15/15 可按声明验证 |
| 不是 | 不是 beta；不是规则引擎；不是模型（无 `.xfd`）；不是报告生成器；不是自动修复；不是三平台发布；不是生产可用 |

## 范围：设计 §7.2 八项逐条

| # | 交付项 | 本版状态 |
|---|---|---|
| 1 | 公开仓库 + 分支保护 + CI P0–P2 绿 | **否**：仓库未建（HOLD），无分支保护、无 CI 运行证据 |
| 2 | CLI：`analyze` / `licenses` / `--version` / `--format yaml\|json` | **部分**：`--version`、`licenses` 可用；`analyze` 在本版不可用（退出码 5）；`--format` 未实现 |
| 3 | YAML v1 契约 | **是（仅契约文件）**：契约冻结，15/15 示例通过参考校验器；运行时不产出报告 |
| 4 | React 12 条 A 级规则 | **否**：12 条已冻结，0 条接线，0 条可判定 |
| 5 | 模型：Router + React Discriminator（约 1.5–2k nodes） | **否**：无 `.xfd`，0 nodes，无 `decision_path` |
| 6 | 三平台 slim 产物 | **否**：仅 Linux x86_64；Windows x86_64、macOS arm64 未构建、未上架 |
| 7 | 合规物资：内嵌 NOTICE + `xfast licenses` | **是**：`THIRD-PARTY-NOTICES.md` 与 `licenses/`（6 份）随包提供；`xfast licenses` **内嵌并离线打印 5 份 MIT 全文**（正文与 `licenses/*.txt` 逐字一致）+ PSF 占位段 |
| 8 | 发布物资：`SHA256SUMS`、SBOM、未压缩 `.zip`、`RELEASE.md` | **部分**：`SHA256SUMS`、CycloneDX 1.5 SBOM、本文件已就位；未压缩 `.zip` 为 Windows 备用包，本版无 Windows 产物，故不适用 |

## 契约：你可以自己验证

| 契约 | 版本 | SHA-256（前 16 位） |
|---|---|---|
| C-1 YAML v1 输出 | 1.0.0 | `b30dbf0f825a0c78` |
| C-2 Rule IR | 1.0.1 | `47d8c1d8773a3561` |
| C-3 `.xfd` 模型头 | 1.1.0 | `e6b808b0dc855ea9` |
| C-4 Agent NDJSON | 1.0.0 | `838e2f5cfdb1c608` |

```bash
python3 spec/tools/validate_yaml_contract.py --self-check
# 15/15 contract examples behave as declared
```

契约冻结记录与复算命令见 `spec/contract-freeze-record.md`。C-1 以 `schema_version: 1` 为版本入口，键序固定。语料锁定为 `performance-experts@1.0.3`（commit `7c180d9044c9ae2b442b567aad4e42a28dd5ed62`）。**契约文件可验证，不等于 CLI 已产出合规报告**——本版 `analyze` 不产出报告，原因见下。

## 规则集：12 条已冻结，0 条接线

| 类别 | 已冻结 | 本版可判定 |
|---|---|---|
| `async-*` | 6 | 0 |
| `bundle-*` | 4 | 0 |
| `rerender-*` | 2 | 0 |
| 合计 | **12** | **0** |

规则清单、事实键与 AST 判定结论见 `spec/beta0-rules.md`（`beta0-rules/1.0.0`；`beta0-rules` 是清单文件名，不是本版版本号）与 `spec/facts-v0.md`（45 个事实，FROZEN）。本预览**没有**规则执行代码、没有 `.xfd` 模型，因此：

> **空 `findings` 不代表「代码没有问题」，而是「本版根本没有判定」。**
> 为避免误读，本版 `analyze` 不输出报告：它会明确失败并给出退出码 5（关键能力不可用）。

## 为什么是 alpha 而不是 beta

| 项 | 事实 |
|---|---|
| 开工门 | T-26 未签发（C2/C3 证据未齐），M0 顺延；本版不是 M0 产品实现 |
| QG1 契约 | 不通过：契约示例 15/15 通过；运行时 `analyze` 在本版不可用（退出码 5），无合规报告可判 |
| QG2 规则 | 不通过：0/12 接线，recall/precision 不可计算 |
| QG3 产物 | 不通过：仅 1/3 平台（Linux）；Windows/macOS 缺工具链 |
| QG4 离线 | **在本 HOLD 包上 PASS**：`unshare -rn` 下 `--version`(exit 0) / `analyze`(exit 5) / `licenses`(exit 0) 均按声明；netns 内仅 `lo` DOWN、无路由、DNS 失败（`curl` exit 6） |
| QG5 体积 | 单平台读数通过：Linux 骨架 **161,220 B**（0.15 MiB / 0.16 MB）≤ 8 MiB，UPX 压缩比 0.41（相对 strip 后）、0.08（相对 raw）；三平台判据不成立，故整门不通过 |
| QG6 合规 | **通过（文件级 + 内嵌全文）**：`licenses/` 6 份声明齐全；`xfast licenses` 打印 5 份 MIT 全文，正文与 `licenses/*.txt` 逐字一致；`check_licenses.sh` 两种调用 exit 0，删 PSF 的负例 exit 1 |
| QG7 诚实 | 按原判据不通过；本页逐条列出实际状态与缺口，不用「全绿」包装 |

按设计 §7.4，任一门失败且 30 分钟内无法修复时，唯一允许的动作是**同日改发 `v0.8.0-alpha.0`**，不放宽判据。本版在此基础上进一步收窄为「契约 + 骨架」，并在此逐条写明——**包括一个事实：设计文档中的 `alpha.0` 仍假设 12 条规则可判定，而本版是 0 条**。

## 平台：仅 Linux x86_64

| 平台 | 状态 | 说明 |
|---|---|---|
| Linux x86_64 | **已构建、未发布（HOLD）** | 静态 ELF x86_64（strip + UPX 5.0.2）；最终字节数与校验和见下表 |
| Linux aarch64 | **未构建、未上架** | 本版无 aarch64 产物 |
| Windows x86_64 | **未构建、未上架** | 无 runner、无 mingw 链接器；不提供 `.exe` / `.zip` |
| macOS arm64 | **未构建、未上架** | 无 macOS 主机/runner，无 `codesign`/`xattr`；本版不存在 macOS 产物，因此也**未签名、未公证** |

> macOS 说明：本版**没有** macOS 产物，请勿按旧文档寻找。若未来上架，macOS 产物仍将**仅 ad-hoc 签名、未公证（macOS）**；届时会同时提供两条去隔离路径：`xattr -d com.apple.quarantine` 与 Finder 右键 → Open，并要求用 `SHA256SUMS` 自校验。

## 仓库地址（计划，当前不存在）

```text
HOLD 说明：本版未建仓、未推送，以下地址仅为计划口径，现在访问会 404。
临时托管说明：计划位于个人账号 Quality-Project-Creator 下，仅用于 v0.8.0-alpha.0
契约预览的一次性发布，不代表 Xfast 官方组织。目标地址 github.com/xfast-tools/xfast
目前尚未建立（组织不存在）；组织可用后将转移，GitHub 会重定向旧地址。
在转移完成前，请只从确认后的地址下载，并以 SHA256SUMS 校验完整性。
```

- 计划发布地址：`https://github.com/Quality-Project-Creator/xfast`（**尚未创建**）
- 目标地址：`https://github.com/xfast-tools/xfast`（**当前不存在**）
- 该个人账号**不是**官方组织账号；转移完成后以目标地址为准

## 下载与校验（当前无下载源，仅本地包）

> 本版处于 HOLD，**没有任何对外下载地址**。下表数值取自本地组装目录 `dist-hold/`，供 HOLD 解除后建仓/上传时逐字复用；上传后必须**二次复算**一致才可发布。

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `xfast-slim-v0.8.0-alpha.0-linux-x86_64` | `161220` | `ecb355175f9b64c8fbca0a3ce07b19af111047d50feb18b4aacf1727e888205e` |
| `xfast-slim-v0.8.0-alpha.0-sbom.cdx.json` | `14305` | `c41bb03721a2ad6b4d8443c3691a29f72611c2488d8f65112e1deafb0fcdae8e` |
| `THIRD-PARTY-NOTICES.md` | `3984` | `6f72153b4b8e25bae44cdf98bf5898afc8a8d96ceae49792abba8ab4671ed4e1` |
| `SHA256SUMS` | — | —（文件本身为权威清单） |

`SHA256SUMS` 是唯一权威；上表只便于人工核对。`SHA256SUMS` 覆盖包内除自身外的全部文件（含 `licenses/` 6 份声明与 `LICENSE`）。

```bash
cd dist-hold && sha256sum -c SHA256SUMS
# 期望：每个文件 OK
```

### 体积三态（ADR-013 / UPX 5.0.2）

| 态 | 字节 | 说明 |
|---|---|---|
| raw（未 strip） | `2083000` | 构建原始产物（含符号与调试段），不随包分发 |
| stripped | `393528` | `strip -s` 后（输入基线，`sha256 1fe3d45e…3199e`） |
| **upx（随包）** | `161220` | `upx --best --lzma` 5.0.2 后，`upx --test` 通过；压缩比 0.41 / 0.08 |

## 运行

```bash
chmod +x xfast-slim-v0.8.0-alpha.0-linux-x86_64

./xfast-slim-v0.8.0-alpha.0-linux-x86_64 --version
# xfast 0.8.0-alpha.0 (capacity: contract-preview)

./xfast-slim-v0.8.0-alpha.0-linux-x86_64 analyze ./your-react-app
# xfast analyze: unavailable in this build - no report was produced.
# stdout 为空；退出码 5（关键能力不可用）

./xfast-slim-v0.8.0-alpha.0-linux-x86_64 licenses
# 6 份声明（5 份 MIT 全文 + PSF 占位），8420 B；离线打印，正文与 licenses/*.txt 逐字一致
```

`analyze` 的失败是**刻意的**：本版没有规则引擎，产出空报告会被误读为「没有发现问题」。在规则接线之前，它不会假装能分析。

## 已知缺口

| # | 缺口 | 影响 | 应对 |
|---|---|---|---|
| 1 | 规则 0/12 接线 | 无法判定任何问题 | 规则接线进下一版；跟踪见仓库 issue |
| 2 | 无 `.xfd` 模型、0 nodes | 无决策路径、无模型能力 | 同上 |
| 3 | 无 `apply` / `verify` / ledger | 不改代码、不写账本，只可能给建议（本版连建议也没有） | 设计上后置到后续版本 |
| 4 | 仅 Linux x86_64，无 aarch64 | ARM Linux 不可用 | 后续评估 |
| 5 | Windows 未构建、未上架 | Windows 用户不可用 | 需 runner 与 mingw 工具链 |
| 6 | macOS 未构建、未上架 | macOS 用户不可用；无签名/公证状态 | 需 macOS 主机/runner 与签名策略 |
| 7 | PSF 段为**占位声明**，且其正文是语料清单 pin 的原文（版本串仍写 `v0.8.0-beta.0`，二进制 `licenses` 头部注明“reused unchanged for v0.8.0-alpha.0”） | 取不到 PSF 全文（slim 不含 CPython，合规上不需要） | 为保证与二进制内嵌声明逐字一致**不手改**该文本；`standard` 变体起替换为 PSF 全文 |
| 8 | 无 standard 变体、无内置 CPython | 无运行时度量 | 设计上 slim 专属；standard 后续版本 |
| 9 | 本版二进制是发布链路演练骨架（drill placeholder） | 不是 M0 产品实现；后续 CLI 行为不保证兼容 | 仅用于验证契约与发布链路，不作为产品依赖 |

## 合规

- 自有代码：Apache-2.0（`LICENSE`）。
- 内置语料：5 份 MIT，版权与许可全文见 `THIRD-PARTY-NOTICES.md`、`licenses/`（6 份声明 = 5 MIT + PSF 占位）
  与 `xfast licenses` 的内嵌输出（5 份 MIT 全文与 `licenses/*.txt` 逐字一致）；本版不含 CPython，PSF 段为占位说明。
- `xfast licenses` 打印的 6 份声明与随包 `licenses/` 同源（`licenses` 头部逐个给出 `sha256`），两者可互相核对。
- 机械校验：`bash tools/release/check_licenses.sh --dir licenses --notices THIRD-PARTY-NOTICES.md`。

## 我们不会做的事

不宣称「beta」、不宣称「12 条规则可判定」、不宣称「三平台已交付」、不宣称「自动改写」、不宣称「生产可用」、不承诺后续版本日期；**在 HOLD 解除前不宣称「已发布」**。

## 反馈

仓库尚未建立，**本版没有可用的 issue 入口**。HOLD 解除并建仓后再公布。届时请附上 `--version` 输出与 `SHA256SUMS` 校验结果；安全敏感问题请先开一个不含细节的 issue，请求私下渠道。
