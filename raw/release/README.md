# Xfast

**Xfast 是一个本地优先的前端性能诊断器**（React/Next.js 优先）：读你的仓库，给出可核对的性能建议，不改你的代码。

> ## `NOT RELEASED / HOLD` — 2027-01-01
>
> 本仓库当前**没有任何已发布版本**：`v0.8.0-alpha.0` 处于 **HOLD**，未建仓、未打 tag、未上传资产。
> 下面的“当前产物”是**已组装但未发布**的本地包（`dist-hold/`），仅用于链路演练与契约核对。
> 状态与全部缺口的唯一权威说明见 [RELEASE.md](RELEASE.md)（顶部同样标注 `NOT RELEASED / HOLD`）。

## 现在是什么状态

| 项 | 值 |
|---|---|
| 版本 | `0.8.0-alpha.0`（`capacity: contract-preview`） |
| 发布状态 | **NOT RELEASED / HOLD**（裁定日 2027-01-01） |
| 平台 | 仅 Linux x86_64；Windows / macOS 未构建、未上架 |
| 规则 | 12 条**已冻结**，本版 **0 条接线**（0 条可判定） |
| `analyze` | **不可用**：打印诊断，退出码 **5**（刻意不产出伪报告） |
| 契约 | 4 份已冻结；示例 15/15 通过参考校验器 |
| 体积 | `161,220 B`（0.15 MiB）≤ 8 MiB；UPX 5.0.2 `--best --lzma` |

**这不是 beta，也不是可用的性能分析器。** 空 `findings` 不代表“代码没问题”，而是“本版没有判定”——所以本版直接拒绝分析。

## 30 秒自检（无需网络）

```bash
cd dist-hold
sha256sum -c SHA256SUMS                     # 每个文件 OK
chmod +x xfast-slim-v0.8.0-alpha.0-linux-x86_64
./xfast-slim-v0.8.0-alpha.0-linux-x86_64 --version
# xfast 0.8.0-alpha.0 (capacity: contract-preview)
./xfast-slim-v0.8.0-alpha.0-linux-x86_64 analyze .; echo "exit=$?"
# xfast analyze: unavailable in this build - no report was produced.
# exit=5
```

## 能做什么 / 不能做什么

| 能用 | 不能用 |
|---|---|
| `--version`（版本与能力标识） | `analyze`（本版退出码 5，不产出报告） |
| `licenses`（6 份声明；5 份 MIT 全文内嵌，可离线打印） | `--format yaml\|json`、`apply`、`verify`、ledger |
| 契约文件与参考校验器（`spec/`，15/15 示例） | 规则引擎、`.xfd` 模型、决策路径、自动修复 |

## 发布物资（HOLD 包，`dist-hold/`）

| 文件 | 字节 | SHA-256（前 16 位） |
|---|---|---|
| `xfast-slim-v0.8.0-alpha.0-linux-x86_64` | 161,220 | `ecb355175f9b64c8` |
| `xfast-slim-v0.8.0-alpha.0-sbom.cdx.json`（CycloneDX 1.5） | 14,305 | `c41bb03721a2ad6b` |
| `THIRD-PARTY-NOTICES.md` | 3,984 | `6f72153b4b8e25ba` |
| `SHA256SUMS` | — | 唯一权威清单（不含自身） |
| `licenses/`（5 MIT 全文 + PSF 占位） | 6 份 | 见 `SHA256SUMS` |
| `LICENSE`（Apache-2.0） | 11,358 | `cfc7749b96f63bd3` |

校验与体积三态（raw / stripped / upx）逐项见 [RELEASE.md](RELEASE.md#下载与校验当前无下载源仅本地包)。

## 合规

- 自有代码：**Apache-2.0**（`LICENSE`）。
- 内置语料：**5 份 MIT**（`performance-experts@1.0.3`，commit 锁定见 `THIRD-PARTY-NOTICES.md`），全文见 `licenses/`。
- CPython/PSF：slim 变体不含 Python 运行时，`licenses/PSF-2.0.txt` 为**占位声明**（`standard` 变体起替换为全文）；声明数恒为 6。
- 机械校验：`bash tools/release/check_licenses.sh --dir licenses --notices THIRD-PARTY-NOTICES.md`。

## 仓库地址与 HOLD 说明

- 计划地址：`https://github.com/Quality-Project-Creator/xfast`（**尚未创建**，个人账号临时托管，非官方组织）
- 目标地址：`https://github.com/xfast-tools/xfast`（**当前不存在**）
- HOLD 解除、建仓并上传后，本首屏与 `RELEASE.md` 的 `NOT RELEASED` 标注才会被替换；在那之前**请勿引用任何“已发布”表述**。

## 文档

| 文档 | 用途 |
|---|---|
| [RELEASE.md](RELEASE.md) | 对外 Release 正文（HOLD 版）：范围八项、平台、已知缺口 9 条、校验值 |
| [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) | 第三方声明定稿（5 MIT + PSF 占位） |
| `spec/` | 契约、规则清单、门禁规格、发布物资规格 |
| `design/adr-013-toolchain-pin-and-size-unit.md` | UPX pin 5.0.2 与 8 MiB = 8,388,608 B 口径 |
