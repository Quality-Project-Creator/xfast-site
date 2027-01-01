# T-27 公告模板 · 选用指南与通用规则

| 项 | 值 |
|---|---|
| 任务 ID | T-27（Day-1 任务看板 D6） |
| 依据 | 设计文档 §7.2（八项必交付）、§7.4（七门 + 唯一降级路径）、§7.6（Q9–Q12 传导）、§6.4（发布物资）、§4.3（macOS） |
| 模板集 | `release-normal.md`（正常发布）/ `release-alpha-degraded.md`（降级 alpha）/ `release-retraction.md`（撤稿） |
| owner | 产品经理（撰稿与对外口径）；架构师（终审 + go/no-go）；构建发布（执行发布 / 撤回） |
| 版本 | v1.0（2026-12-27 预案；12-31 18:00 前定稿） |

---

## 1. 选用判据（20:30 G6 后 5 分钟内必须能选出一套）

| 场景 | 触发条件 | 用哪套 | 决策人 |
|---|---|---|---|
| 正常发布 | 21:00 前 §7.4 七门全绿（QG3 允许矩阵发布例外） | `release-normal.md`（`v0.8.0-beta.0`） | ARCH 签 go，PM 出稿 |
| 降级发布 | 21:00 前任一硬门失败且 30 分钟内无法修复 | `release-alpha-degraded.md`（`v0.8.0-alpha.0`，同日同仓库） | ARCH 唯一签发 |
| 撤回 | 21:00 发布后、或 21:30 复验发现坏包 / 崩溃 / 误导性宣称 / 合规缺失 | `release-retraction.md` | ARCH 决定，BUILD 执行，PM 发公告 |

**唯一降级路径**：不允许「降判据」，只允许「降口径到 `alpha.0`」。门禁判据不在本模板集内调整。

---

## 2. 三套模板共用的硬约束（写稿时逐条自查）

| # | 约束 | 依据 |
|---|---|---|
| 1 | 只能称「只读静态判定 + patch 建议」，**不得**出现 `apply` / `verify` / 自动改代码 | §7.1、Q7、§7.2 后置项 |
| 2 | 只能说「React / Next.js 单栈 12 条规则」，**不得**暗示 5 栈或 106 条 | §7.1、§7.2 第 4 项 |
| 3 | 只能说「专家规则编译 + 阈值校准的决策森林」，**不得**称 LLM / 大模型 / AI 优化 | D4、§5.6、RD7 |
| 4 | 只能发 **slim** 变体，**不得**出现 standard / 内嵌 CPython / pyagent 可用表述 | D9、QG5、Q3 |
| 5 | macOS 必须写明「仅 ad-hoc 签名、未公证、需去隔离、请自校验 SHA256SUMS」 | Q4、ADR-011、R2 |
| 6 | 必须列出 Q11 三项不完美（mac 未签名 / 双产物 / 无 Linux aarch64） | Q11、QG7 |
| 7 | 必须声明「离线、无遥测、无联网」 | §2.2、Q5 |
| 8 | 版本号出现两次一致（标题 + 资产名），资产命名以 T-15 `spec/release-assets.md` 为准 | §6.4、T-15 |

---

## 3. beta.0 资产命名基线（模板内引用）

| 资产 | 命名（`X` = 版本号，如 `0.8.0-beta.0`） | 说明 |
|---|---|---|
| Windows | `xfast-slim-vX-windows-x86_64.exe` | UPX 后 PE |
| Windows 备用 | `xfast-slim-vX-windows-x86_64.zip` | **未压缩备用包**（AV 误报退路，Q11） |
| Linux | `xfast-slim-vX-linux-x86_64` | musl 静态 + UPX |
| macOS | `xfast-slim-vX-macos-arm64` | 未 UPX，仅 ad-hoc 签名 |
| SBOM | `xfast-slim-vX-sbom.cdx.json` | CycloneDX |
| 校验 | `SHA256SUMS` | 三平台 + 备用包 |
| 合规 | `THIRD-PARTY-NOTICES.md` + `licenses/` | 5 份 MIT 全文；PSF 段占位说明（slim 无 CPython） |
| 说明 | `RELEASE.md` | 范围表 + 已知缺口 + macOS 去隔离指引 |

> 若实际命名与 T-15 冲突，**以 T-15 为准**并在发布前同步修正本文件；不得两边并存。

---

## 4. 发布前 5 分钟快检（三套模板通用）

1. `RELEASE.md` 范围表与 §7.2 八项逐条一致（QG7 诚实门）。
2. 三平台资产 + 未压缩 zip 已上传，`SHA256SUMS` 覆盖全部附件。
3. `xfast licenses` 输出 5 份 MIT 全文；NOTICE 已内嵌。
4. `--version` 输出含 `capacity: contract-preview`。
5. 公告中的每个数字（12 条 / 8 MB / 三平台）都能被证据支撑。
6. 撤稿路径已就绪（可 5 分钟内把 Release 转 draft 或删除）。
