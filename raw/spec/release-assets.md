# 发布物资与模板（T-15）

| 项 | 值 |
|---|---|
| 任务 | T-15 发布物资与模板（构建发布） |
| 截止 | 2026-12-29 18:00（GMT+8） |
| 上游依据 | 设计 §6.4（发布物与合规）、§7.2 必交付第 6/7/8 项、§4.3（macOS 去隔离）、Q4/Q6/Q11 |
| 落地物 | 本文 + `RELEASE.template.md` + `tools/release/assemble.sh` + `tools/release/check_assets.sh` |
| 目标 | 21:00 发布时**只需填内容，不需再设计**；G5（19:30）可用一条命令判定“齐不齐” |

---

## 1. 命名规范（唯一定义，脚本与文档禁止各写一套）

```
xfast-slim-v0.8.0-beta.0-windows-x86_64.exe     # UPX 后的 PE（beta.0 唯一形态）
xfast-slim-v0.8.0-beta.0-windows-x86_64.zip     # 未压缩备用包（AV 误报退路，Q11）
xfast-slim-v0.8.0-beta.0-linux-x86_64           # UPX 后的 ELF（musl 静态）
xfast-slim-v0.8.0-beta.0-macos-arm64            # 未 UPX，仅 ad-hoc 签名（Q4）
xfast-slim-v0.8.0-beta.0-sbom.cdx.json          # CycloneDX 1.5
SHA256SUMS                                      # 覆盖上面全部文件
THIRD-PARTY-NOTICES.md                          # MIT ×5（+ PSF 段占位）
```

规则：

| # | 规则 | 理由 |
|---|---|---|
| N1 | 版本号取 tag 去掉前导 `v`，与 `xfast --version` 一致 | 避免“发布物与二进制自称版本不同” |
| N2 | `slim` 出现在文件名中，`standard` 同理（beta.2 起才有） | 用户一眼分辨变体（§7.5 RD6） |
| N3 | 平台串固定为 `windows-x86_64` / `linux-x86_64` / `macos-arm64` | 矩阵缩减已由 Q11 拍板，不出现 aarch64/x64 混写 |
| N4 | 可执行产物**不再加 `.bin`、`.exe` 后缀以外的扩展名**（Linux/mac 无后缀） | `chmod +x` 由下载者决定，保留原始名便于 `SHA256SUMS` 对齐 |
| N5 | `SHA256SUMS` 里只列**将要上传的 7 个文件**，不含自身 | `sha256sum -c` 可直接跑通 |
| N6 | `.zip` 内放的是**未 UPX 的 exe**，且 zip 用 store（`-0`）打包 | Q11 的退路是“过一个 AV”，不叠第二层压缩 |

## 2. 七类资产与 §6.4 的映射（防止漏项）

T-15 验收要求“覆盖 §6.4 的 7 类资产”。§6.4 表实际有 8 行，按**可交付物类别**合并为 7 类，映射如下：

| # | 类别 | §6.4 行 | beta.0 是否发 | 负责 | 产出时点 |
|---|---|---|---|---|---|
| A1 | 平台可执行产物 | `.exe` / linux ELF / mac arm64 | 是（全部为 slim） | BUILD（P5/P6a） | 16:30 前 |
| A2 | 未压缩备用包 | `windows-x86_64.zip` | 是 | BUILD | 18:00 前 |
| A3 | slim 变体命名 | `xfast-slim-vX-*` 三件 | 是（唯一形态） | BUILD | 18:00 前 |
| A4 | SBOM | `xfast-vX-sbom.cdx.json` | 是 | BUILD | 18:00 前 |
| A5 | SHA256SUMS | 同名 | 是 | BUILD | 18:00 前 |
| A6 | 合规物资 | `THIRD-PARTY-NOTICES.md` + `licenses/`（6 份：5 MIT + PSF 占位） | 是 | BUILD + MODEL（语料出处与清单核对） | 19:30 前 |
| A7 | Release Notes | `RELEASE.md`（由模板生成） | 是 | PM + 架构师 | 19:30 前 |

> `standard` 变体（含 pyagent）在 beta.0 **不发布**（D9/Q3），命名位预留但不产出文件；`licenses/PSF-2.0.txt` 仅占位说明（文本随 standard 变体才需要）。QG6 断言按此执行。

## 3. 生成步骤（P6a 打包冻结 16:30–18:00）

```bash
# 1) 三平台产物由 ci.yml / release.yml 的 P5 矩阵产出，落到 dist/
#    （win: UPX+exe；linux: musl+UPX；mac: strip -x + ad-hoc 签名，不 UPX）

# 2) 组装 dist/（命名、zip 备用包、SBOM、SHA256SUMS、NOTICE）
XFAST_VERSION=0.8.0-beta.0 bash tools/release/assemble.sh --dist dist \
  --linux dist/xfast --windows dist/xfast.exe --macos dist/xfast-arm64 \
  --notices THIRD-PARTY-NOTICES.md --licenses licenses

# 3) G5 资产门（19:30）：缺一项即红
bash tools/release/check_assets.sh --dist dist
```

`assemble.sh` 的职责边界：只做**改名、打包、算校验和、校验 NOTICE 存在**；不构建、不签名、不 UPX（这些在前序阶段已完成，避免“发布前一刻还在改二进制”）。

## 4. 校验和（SHA256）说明

生成：

```bash
cd dist && sha256sum xfast-slim-v0.8.0-beta.0-* > SHA256SUMS
```

校验（写进 RELEASE.md，三平台都给）：

```bash
# Linux
sha256sum -c SHA256SUMS
# macOS
shasum -a 256 -c SHA256SUMS
# Windows (PowerShell)
Get-FileHash .\xfast-slim-v0.8.0-beta.0-windows-x86_64.exe -Algorithm SHA256
```

要求：RELEASE 页面必须给出**每个文件的 sha256 前 16 位**，并声明“以 `SHA256SUMS` 为唯一权威”。这是 macOS 未签名/未公证（Q4）下用户唯一的完整性依据。

## 5. macOS 去隔离段（Q4，必须逐字进 RELEASE 与 README）

```bash
# 首次运行被 Gatekeeper 拦截属预期行为（未签名、未公证）
xattr -d com.apple.quarantine ./xfast-slim-v0.8.0-beta.0-macos-arm64

# 校验 ad-hoc 签名存在（不代表开发者身份）
codesign -dv ./xfast-slim-v0.8.0-beta.0-macos-arm64 2>&1 | head -3
codesign --verify --strict --verbose=2 ./xfast-slim-v0.8.0-beta.0-macos-arm64

# 需要时按 SHA256SUMS 自行核对
shasum -a 256 -c SHA256SUMS
```

三条约束：① 不许写“双击即可运行”；② 不许承诺公证；③ 必须声明未签名属既定策略（§4.3 表），不是当日权宜。

## 6. 合规物资（QG6）

| 文件 | 内容 | 来源 |
|---|---|---|
| `THIRD-PARTY-NOTICES.md` | 7 个 Skill / 5 个上游仓库的地址 + 锁定 commit（§1.1）+ 每份许可对应的全文文件名 + PSF 占位说明 | MODEL 提供清单，BUILD 组装 |
| `licenses/MIT-ADDY-2025.txt` | addyosmani/agent-skills（`7676817c`） | 语料 ZIP 原文件 |
| `licenses/MIT-ADDY-2026.txt` | addyosmani/web-quality-skills（`95d6e255`） | 语料 ZIP 原文件 |
| `licenses/MIT-PAUL-HUDSON.txt` | twostraws/SwiftUI-Agent-Skill（`be297ff8`） | 语料 ZIP 原文件 |
| `licenses/MIT-SETH-HOBSON.txt` | wshobson/agents（`c4b82b0a`） | 语料 ZIP 原文件 |
| `licenses/MIT-VERCEL.txt` | vercel-labs/agent-skills（`7c180d90`） | **上游无 LICENSE 文件**（该 commit 475 路径扫得 0 个 licen*），故为标准 MIT 正文 + `Provenance` 取证说明（QG6-R1，BUILD 补齐） |
| `licenses/PSF-2.0.txt` | PSF 占位声明（注明自 standard 变体起替换为全文） | BUILD |
| 内嵌 | 同一份 NOTICE 与 6 份声明编进二进制，`xfast licenses` 可打印 | W1/W2 |

**声明总数恒为 6（5 MIT + PSF）**：slim 与 standard 的差异只在 PSF 正文，条数不变；因此删除
`PSF-2.0.txt` 会让 `xfast licenses` 只剩 5 段、QG6-A1 直接判红（不是“省一个文件”的无害优化）。

QG6 判据（T-17 引用）：`xfast licenses` 输出 5 份 MIT 全文 + 上游 commit + PSF 段；
`THIRD-PARTY-NOTICES.md` 与 `licenses/`（6 份）同时存在。

机械校验（G5 必跑，文件级）：

```bash
bash tools/release/check_licenses.sh --dir corpus/licenses --notices THIRD-PARTY-NOTICES.md
# 期望: QG6 license gate: PASS（5 MIT 全文 + PSF 占位 = 6 份声明；NOTICE 5 上游可核对）
```

## 7. 发布步骤（P6b 21:00）与撤稿

| 步 | 动作 | 命令 | 期望 |
|---|---|---|---|
| 1 | 建草稿 Release（**不上传公开**） | `gh release create v0.8.0-beta.0 --draft --title ... --notes-file RELEASE.md dist/*` | 草稿含 7 个资产 |
| 2 | 七门核对（QG1–QG7） | 见 `spec/quality-gates.md`（T-17） | 全绿 |
| 3 | 转公开 | 草稿页 Publish，或 `gh release edit v0.8.0-beta.0 --draft=false` | 页面可见，资产可下载 |
| 4 | 30 分钟下载复验 | 干净机 `sha256sum -c` + 冒烟 | 三产物可运行 |
| 5 | 撤稿（若失败） | `gh release delete v0.8.0-beta.0 --yes --cleanup-tag` | 5 分钟内完成，仓库状态干净 |

撤稿细则见 `spec/drills/T-22-release-drill.md`；`--cleanup-tag` 会同时删 tag，需 W6 确认后再执行（保留 tag 便于复现构建）。

## 8. 检查项（G5，19:30）——本文件的可执行化

`tools/release/check_assets.sh` 逐项断言，任一缺失打印一行 `G5 asset gate: missing <asset>` 并非 0 退出：

1. 三平台可执行产物存在且**非空**、命名符合 §1；
2. 产物大小在 8 MiB 门内（`size_assert.py --limit-mib 8`，字节口径 8,388,608，见 `spec/budget-assertions.md` §1 与 T-17 §5）；
3. `.zip` 备用包存在，其中含**未 UPX** 的 exe（脚本检查 zip 内文件名 + 大小与已 UPX 产物不同）；
4. SBOM 为合法 JSON 且 `bomFormat == CycloneDX`；
5. `SHA256SUMS` 覆盖 1–4 全部文件，`sha256sum -c` 通过；
6. `THIRD-PARTY-NOTICES.md` 存在、含 5 个上游 commit 串与 `MIT-VERCEL.txt` 指向；`licenses/` 经 `check_licenses.sh` 断言 **6 份声明**（5 MIT 全文 + PSF 占位）；
7. `RELEASE.md` 存在，含 scope 表、Q11 三项、macOS 去隔离段三个关键词。

## 9. 未尽事项 / 依赖

| 项 | 现状 | 去向 |
|---|---|---|
| Windows/macOS 真实产物 | 需 runner（当前无 GitHub 凭据），本地只能出 Linux 占位 | T-20/T-21/T-24 阻塞项，已上报 |
| NOTICE 正文 | 需 T-03 manifest 的上游 commit 清单 | MODEL 12-28 交付后由 assemble 组装 |
| SBOM 生成器 | 选型待 M0（`cargo cyclonedx` 或 `cargo sbom`） | W4 10:00 前定，写进 release.yml |
| Authenticode（Windows 签名） | beta.0 不做（无证书，§4.3） | beta.1 |
