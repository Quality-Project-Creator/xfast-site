# 验证矩阵 — Xfast v0.8.0-alpha.0 候选包 r4（2027-01-01）

> **结论：Linux PASS · Windows 运行 PASS（Wine 10.0 代理）· Windows/Wine 冷启动 `--version` PASS / `analyze` FAIL · 原生 Windows BLOCKED · macOS BLOCKED。**
> 包仍是 `v0.8.0-alpha.0` 候选包（`NOT RELEASED / HOLD`），**不是 beta.0**；无 GitHub 写操作。
> r4 相对 r3：安全审计 P1/P2 修复、95 项测试、MIT-VERCEL Provenance、ERRATA 随包、全链路路径脱敏。

- 会话：`xfs-alt-20270101-r4-f3587d31` · 服务：`http://localhost:8080/` · 入口：`www/index.html`
- 归档：tar.gz `f3587d3143ea28a7d69369b534dc59f1b22bc837ae9420d7315b2e9f2a7c7649`（686,346 B）
  / zip `cd0dfaa1129188a8628b4976a199b970da8f35bcda6e2c2c665bf1113e61c810`（693,255 B）
- 构建输入：更新后的 `xfast-impl-alpha`（只读，零写入）→ 暂存副本 19 文件 diff（版本重签 17 + Provenance 2，`logs/staging-diff.txt`）
- 本文档已脱敏：不含个人目录、工作区绝对路径、本机用户名、本地邮箱

## A. 版本、契约与来源

| # | 检查 | 结果 | 证据 |
|---|---|---|---|
| A1 | 包/二进制/SBOM 版本一致为 `0.8.0-alpha.0` | **PASS** | `--version` → `xfast 0.8.0-alpha.0 (capacity: contract-preview)`；SBOM `component.version=0.8.0-alpha.0` |
| A2 | 不出现 `v0.8.0-beta.0` 资产 | **PASS** | `dist/`、归档、`www/` 无 beta 命名文件；`licenses` 文本中的 beta 字样为冻结语料原文（`a1852981…`，未改） |
| A3 | **C-1 1.0.1 同步进当前文档与下载页** | **PASS** | `RELEASE.md` §1、本文档 A4/A5、下载页 C-1 表格均记 **1.0.1 / `34ffc747…`**；`ERRATA-C1-1.0.1.md` 在**包内**（`pkg/` 与归档）和 `www/` 均存在 |
| A4 | schema 指纹实测 | **PASS** | `sha256sum spec/yaml-v1.schema.json` = `34ffc74769251e17d9c397bc6cf5e4995a80325cf12b6724cb29e20e35853e1f`（C-1 1.0.1，CR-012） |
| A5 | C-1 1.0.1 本地校验 | **PASS** | `validate_c1.py` → **17/17 PASS**（`logs/c1-validation.log`） |
| A6 | 旧 HOLD 包未改动 + 勘误 | **PASS** | 只读 HOLD 快照 `dist-hold/` 12/12 校验 OK、`xfast-alpha.0-hold/` 12/12 OK；二进制仍 `ecb35517…`；其文档仍记 1.0.0 `b30dbf0f…`，以包内 ERRATA 为准 |
| A7 | 实现目录未被修改 | **PASS** | 构建在独立暂存副本完成；原 `xfast-impl-alpha` 零写入 |
| A8 | 重签/修补范围受控 | **PASS** | 19 文件 diff：版本行 + Windows 链接配置（17）+ MIT-VERCEL Provenance 与声明 sha256（2）；规则/契约/夹具输入/断言语义零改动 |
| A9 | 不新增源码公开区 | **PASS** | 暂存源码与夹具不在 `dist/`、不在 `www/`、不镜像到工作区（`.rs`=0、`facts.tsv`=0） |
| A10 | 不包含 quarantine | **PASS** | `dist/`、归档、`www/` 无 quarantine 文件；隔离件哈希在 r4 归档内 0 命中 |
| A11 | GitHub 写操作 | **0 次** | 未建仓/打 tag/创建 Release/上传资产 |

## B. 构建

| # | 检查 | 结果 | 证据 |
|---|---|---|---|
| B1 | Linux x86_64（静态 musl + rust-lld，零第三方 crate） | **PASS** | raw 605,240 B，`fc32c5f7cb2dd0953bfd77a066b2e1a83ea9eed8da39985fd636fbb3632b37d9` |
| B2 | Linux 二次构建字节一致 | **PASS** | touch 后重编同 `fc32c5f7…` |
| B3 | Linux UPX 5.0.2 `--best --lzma` 输出确定 | **PASS** | 244,128 B，`38d03d9c6296eb02dd567ff9a844bc4eddb15b870c6b03125f5bd0d8dc5a5f92`；重跑 UPX 同哈希 |
| B4 | Windows x86_64 交叉编译（mingw-w64 GCC 14.2.0） | **PASS** | PE32+，Machine `0x8664`，raw 458,240 B，`282c9fbfe8b2…` |
| B5 | Windows 二次构建字节一致 | **PASS** | 两次同 `282c9fbfe8b2b564ae69b0de68041949a93dfd3f06e9388d5fbf19f125982a18`；PE `TimeDateStamp=0x0` |
| B6 | Windows UPX 输出确定 + `--test` | **PASS** | 190,976 B，`9e77a10bf7fcc142bbb88ba2a389760bcd3c75d860dc700d6a6bc0d71abb67e5`；两次 UPX 同哈希；`[OK]` |
| B7 | macOS arm64 构建 | **BLOCKED** | `xcrun --sdk macosx --show-sdk-path` 失败 + `linker cc not found`；无 Apple SDK / macOS 主机 / codesign（`logs/macos-blocked.log`） |
| B8 | Linux aarch64 构建 | **未覆盖** | 本轮未构建 |
| B9 | 归档可复现（tar.gz / zip） | **PASS** | 固定 mtime + 排序 + `gzip -n` / `zip -X`；同一 dist 重跑 `finalize.sh` 归档清单一致 |

## C. 运行、能力与安全修复

| # | 检查 | 平台 | 结果 | 实测 |
|---|---|---|---|---|
| C1 | `--version` | Linux 原生 | **PASS** | `xfast 0.8.0-alpha.0 (capacity: contract-preview)`，exit 0 |
| C2 | `licenses`（5 MIT 全文 + PSF 占位 + Provenance） | Linux 原生 | **PASS** | exit 0，186 行；`MIT License` ×5；`declarations: 6`；`^Provenance$` ×1 |
| C3 | `analyze` facts 模式（6 夹具） | Linux 原生 | **PASS** | F1 3 / F2 3 / F3 5 / F4 3+1 suppressed / F5 0 / F6 0；与黄金逐字节一致；全 exit 0 |
| C4 | `verify.sh` 113 条断言 | Linux 原生 | **PASS** | `TOTAL: PASS=113 FAIL=0`（`logs/verify-linux.log`） |
| C5 | `cargo test` 95 项 | Linux 原生 | **PASS** | 49 unit + 18 cli + 16 facts + 12 security = **95 passed, 0 failed**（`logs/test-cargo.log`） |
| C6 | C-1 1.0.1 schema 校验 | Linux 原生 | **PASS** | 17/17（`logs/c1-validation.log`） |
| C7 | `--format yaml\|json` 确定性 | Linux 原生 | **PASS** | 6 夹具 × 2 格式 × 2 次 `cmp` 逐字节相同 |
| C8 | 无事实输入 → exit 5 + 合法报告 | Linux 原生 | **PASS** | exit 5、stdout 688 B 合法 C-1 JSON、stderr `E-CLI-UNAVAILABLE …` |
| C9 | `--fail-on high` / 未知参数 | Linux 原生 | **PASS** | exit 1 / exit 2 |
| C10 | **P1 路径穿越修复** | Linux 原生 | **PASS** | facts 路径 `../../secret.ts` → exit 5、stdout 0、`E-CLI-FACTS-INVALID fact path escapes source root`（`logs/security-poc.log`） |
| C11 | **P2 契约 JSON 深度/大小/重复键** | Linux 原生 | **PASS** | 200k 层 → exit 5 `E-C5-10`；>1 MiB → exit 5 `E-C5-10`；重复键 → exit 64 `E-C5-07`；均 stdout 0 |
| C12 | **P2 YAML 控制字符 / 契约优先级** | Linux 原生 | **PASS** | 12 项 security 测试通过；优先级 `--contract > XFAST_CONTRACT > target > cwd` |
| C13 | `--version` / `licenses` | Windows / Wine | **PASS** | exit 0；186 行、5 MIT、Provenance ×1 |
| C14 | `analyze react-mini --format json` | Windows / Wine | **PASS** | exit 0，2,426 B，与 Linux **逐字节一致** |
| C15 | 无事实输入 | Windows / Wine | **PASS** | exit 5，stdout 671 B 合法报告，stderr `E-CLI-UNAVAILABLE` |
| C16 | `verify.sh` 113 条断言 | Windows / Wine | **PASS** | `TOTAL: PASS=113 FAIL=0`（`logs/verify-windows-wine.log`） |
| C17 | `--fail-on high` / `--bogus` | Windows / Wine | **PASS** | exit 1 / exit 2 |
| C18 | 原生 Windows 运行 | 真机 | **BLOCKED** | 无 Windows 主机/runner，仅 Wine 代理 |

## D. 门禁

| # | 门禁 | 对象 | 读数 | 判据 | 结果 |
|---|---|---|---|---|---|
| D1 | 体积 | Linux UPX 后 | **244,128 B**（0.23 MiB） | ≤ 8,388,608 B | **PASS** |
| D2 | 压缩比 | Linux | 0.4034（605,240 → 244,128） | ≤ 0.80 | **PASS** |
| D3 | 体积 | Windows UPX 后 | **190,976 B**（0.18 MiB） | ≤ 8,388,608 B | **PASS** |
| D4 | 压缩比 | Windows | 0.4168（458,240 → 190,976） | ≤ 0.80 | **PASS** |
| D5 | 体积 | macOS | 无产物 | ≤ 8,388,608 B | **BLOCKED** |
| D6 | `upx --test` | Linux / Windows | `[OK]` / `[OK]` | 无损坏 | **PASS** |
| D7 | 冷启动 `--version` | Linux（UPX 后） | 中位 **18.2 ms**（7 次，p90 22.1） | ≤ 250 ms | **PASS** |
| D8 | 冷启动 `analyze react-bundle` | Linux（UPX 后） | 中位 **29.1 ms**（7 次，p90 47.8） | ≤ 250 ms | **PASS** |
| D9 | 冷启动 `--version` | Windows（Wine 代理） | 中位 **232.1 ms**（7 次，p90 2,848.8） | ≤ 250 ms | **PASS（代理）** |
| D10 | 冷启动 `analyze react-bundle` | Windows（Wine 代理） | 中位 **452.9 ms**（7 次，min 415.2 / p90 4,829.4） | ≤ 250 ms | **FAIL（代理读数）** |
| D11 | 冷启动 | macOS | 无产物 | ≤ 150 ms | **BLOCKED** |
| D12 | `SHA256SUMS` 包内全部文件 | dist | **15/15 OK**（下载后断网复验同结果） | 全 OK | **PASS** |
| D13 | 归档级 `SHA256SUMS` | archives | 2/2 OK | 全 OK | **PASS** |
| D14 | 许可机械校验 | `licenses/` + NOTICE | `check_licenses.sh` → PASS（6 份声明） | exit 0 | **PASS** |
| D15 | 离线运行（断网命名空间） | Linux | 见 E3 | 全按声明 | **PASS** |
| D16 | 离线 Wine 运行 | Windows | `--version` 0 / `analyze` JSON 与 Linux 逐字节一致 | 按声明 | **PASS** |

## E. 替代发布通道与一致性

| # | 检查 | 结果 | 证据 |
|---|---|---|---|
| E1 | 静态下载页可访问（含 C-1 1.0.1、ERRATA、Provenance 说明） | **PASS** | `http://localhost:8080/` HTTP 200；链接全部 200 |
| E2 | 包内包含 ERRATA（修正 r3 页面宣称但不含的问题） | **PASS** | `dist/ERRATA-C1-1.0.1.md`；归档解包存在；离线校验 `ERRATA_IN_PACKAGE=PASS` |
| E3 | 下载 → 校验 → 脱敏 → 断网 → 运行 全链路 | **PASS** | `logs/offline-verify.log`，`RESULT=PASS`；`PKG_SUMS=PASS(15/15)`；`ERRATA_IN_PACKAGE=PASS`；`PROVENANCE_IN_PACKAGE=PASS`；`SANITIZER=PASS` |
| E4 | SBOM（CycloneDX 1.5，含安全修复/Provenance/脱敏/勘误声明） | **PASS** | 14 文件 + 5 工具链组件 |
| E5 | r3 已移入 `superseded-r3/`、不再分发 | **PASS** | `archives/superseded-r3/`；`www/archives/` 仅 r4 |
| E6 | 归档不含隔离/误标文件、无 beta 命名 | **PASS** | 解包后隔离件三哈希 0 命中；beta 命名 0 |
| E7 | 旧 HOLD 包字节未变 | **PASS** | `dist-hold/SHA256SUMS` 12/12；`xfast-alpha.0-hold/SHA256SUMS` 12/12 |

## F. MIT-VERCEL Provenance

| # | 检查 | 结果 | 证据 |
|---|---|---|---|
| F1 | `licenses/MIT-VERCEL.txt` 含 Provenance 段 | **PASS** | 文件末尾 `Provenance` 段（来源仓库、commit、两 skill、取证说明、不改条款声明） |
| F2 | MIT 条款未改 | **PASS** | 许可证正文与冻结语料逐字一致，仅在文件末尾追加取证段；sha256 从 `779258e3…` 变为 `7c40e41e775e80e3f7375443354d689cf0d8220e02aac3ae3a27db4a994302dc` |
| F3 | 二进制内嵌与声明哈希一致 | **PASS** | `licenses` 输出含 `Provenance` 段；`licenses.rs` 声明 sha256=`7c40e41e…`；`embedded_mit_texts_match_declared_digests` 测试通过 |
| F4 | 合规门仍通过 | **PASS** | `check_licenses.sh` PASS；6 份声明 |

## G. 脱敏（实测 grep）

| # | 检查 | 结果 | 证据 |
|---|---|---|---|
| G1 | `dist/` 中个人目录 / 工作区路径命中 | **PASS（0）** | `grep -R` 实测 0 行 |
| G2 | `www/` 中个人目录 / 工作区路径命中 | **PASS（0）** | `grep -R` 实测 0 行 |
| G3 | r4 归档解包目录命中 | **PASS（0）** | 离线脚本内 `SANITIZER=PASS`（0 行）；解包后全文件覆盖 |
| G4 | 用户名 / 本地邮箱 | **PASS（0）** | 发布文档、`www/`、归档解包、`ERRATA`、`VERIFY-MATRIX` 无本机用户名；邮箱样式 0 命中 |
| G5 | 文档替换策略 | **PASS** | 绝对路径改为相对路径/占位符（如 `dist/`、`archives/`、只读 HOLD 快照名） |

## H. 未测项 / BLOCKED

| 项 | 状态 |
|---|---|
| Windows/Wine 代理冷启动 `analyze` | **FAIL**（452.9 ms > 250 ms；`--version` 232.1 ms PASS） |
| 原生 Windows 运行与冷启动（Win10/11、Defender、Authenticode） | **BLOCKED**（仅 Wine 代理） |
| macOS arm64 构建与运行（含签名/公证） | **BLOCKED**（无 xcrun/SDK/cc/codesign） |
| Linux aarch64 | 未构建、未测 |
| `.xfd` 模型载荷 / Router / 决策树模型推理 | 不存在（`model.id=xfd-rulechain-0.8.0` 为规则链描述符） |
| 运行时度量（budgets/metrics） | 未实现（`measurement: degraded`、`budgets: []`、`metrics: {}`） |
| `--extract` 全量准确抽取（AST/类型/路径别名） | 未实现（26/45 事实启发式；F1/F2 各 1 处偏差） |
| `apply` / `verify` / `--write` / ledger 写入 | 未实现 |
| agent-protocol / 多栈 / `--max-threads` 并行 | 未接入 / 固定 `[react]` / 单线程 |
| `capacity: contract-preview` 标识与规则引擎不匹配 | 未改源码常量，待产品/架构裁定 |
| 契约冲突与新增错误码确认 | 待 CR/架构；CR-012 已生效但用户追签与 Rust 核心联署待签；`E-C5-10` 编号待确认 |
| 安全边界补充（`--facts` TSV 无体积上限、JSON 数字溢出、extract 跳过符号链接） | 记录在实现报告 §10.6，未在本轮修复 |
| CI / 仓库 / 分支保护 / tag / Release / 可信签名 | 无 |
| 长期托管 / TLS / 鉴权 | 无（本地静态服务） |
| 旧 HOLD 包文档的 C-1 1.0.0 记录 | 按封存不改；以 `ERRATA-C1-1.0.1.md` 为准 |

**判定：r4 为 `v0.8.0-alpha.0` 多平台候选包（规则引擎 + 安全修复 + C-1 1.0.1 + Provenance + 脱敏）；`v0.8.0-beta.0` 仍为 `NOT RELEASED`。**
