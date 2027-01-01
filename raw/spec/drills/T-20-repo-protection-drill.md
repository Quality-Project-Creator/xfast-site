# T-20 建仓与分支保护演练记录

| 项 | 值 |
|---|---|
| 任务 | T-20 建仓与分支保护演练（构建发布） |
| 计划时点 | 2026-12-30 10:00（GMT+8） |
| 本次执行 | **2026-12-27 15:19（提前预演，环境与权限探测）** |
| 状态 | **BLOCKED（外部依赖缺失）** — 可离线准备的部分已完成并验证；需 GitHub 凭据的步骤未执行 |
| 阻塞点 | ① 无 GitHub 凭据（`gh auth status` = not logged in）；② 组织 `xfast-tools` 无法访问 ⇒ 建仓权限与 runner 配额均不可验证 |
| 升级对象 | 架构师 / W6（Q12 的 go/no-go 签发人）→ 需提供 `GH_TOKEN`（org admin 或至少 repo admin + workflow 权限） |
| 依据 | 设计 §6.3、§7.2 必交付第 1 项、§7.0.4 外部依赖表、Q10（允许开工前建私有仓库与 CI 空跑） |

---

## 1. 验收标准（任务板原文）

> 主分支受保护；PR 必须过 P0–P2（用一个占位 workflow 制造一次红）。

拆成可判定项：

| # | 判定项 | 判定方式 | 当前状态 |
|---|---|---|---|
| A1 | 仓库存在且为私有（开工前） | `gh api repos/xfast-tools/xfast --jq .private` → `true` | BLOCKED（无凭据） |
| A2 | `main` 受保护：要求 3 个 check | `verify_branch_protection.sh` 全部 PASS | 配置已就绪，**未应用** |
| A3 | 管理员也受限 | `enforce_admins.enabled = true` | 配置已就绪 |
| A4 | 无强推、无删分支、必须线性历史 | 三个字段 = false/true | 配置已就绪 |
| A5 | 失败的 PR 合不进去（制造一次红） | 故意注入 clippy 警告 → PR → merge 按钮禁用 + 提示 required check 失败 | BLOCKED |
| A6 | 修好后能转绿并合入 | 移除注入 → 同 PR 全绿 → 可合并 | BLOCKED |
| A7 | 截图留证 | 分支保护页 + 红 PR 页 + 绿 PR 页三张 | BLOCKED |

结论：**A1/A5/A6/A7 需凭据，当前无法完成；A2–A4 的配置文件与校验脚本已完成并可离线复算。T-20 不能签“完成”。**

## 2. 已完成的离线准备（可复算）

| 产出 | 路径 | 验证证据 |
|---|---|---|
| 分支保护配置（classic protection API 载荷） | [.github/branch-protection.json](../../.github/branch-protection.json) | `jq .` 解析通过；`evidence/T20-config-check.log` |
| 应用脚本 | [tools/release/apply_branch_protection.sh](../../tools/release/apply_branch_protection.sh) | `bash -n` 通过 |
| 校验脚本（7 项断言） | [tools/release/verify_branch_protection.sh](../../tools/release/verify_branch_protection.sh) | `bash -n` 通过 |
| 彩排流水线（P0/P1/P2 三个 check，跑占位 crate） | [.github/workflows/drill-pr.yml](../../.github/workflows/drill-pr.yml) | YAML 解析通过；job 名 = `P0 static` / `P1 unit` / `P2 contract` |
| 红/绿机制已被证明（本地等价） | P0 负例注入未使用变量 → clippy 退出非 0 | `evidence/ci-negatives.log` |
| 凭据探测 | `gh auth status` | `evidence/T24-preflight.log` |

> 关键设计选择：彩排流水线**必须**产出于与分支保护要求完全同名的 check。若改名，保护规则会永久等待一个不会出现的 check（GitHub 不会报错，PR 只是永远合不进去）。这是 A2 的唯一硬耦合点。

## 3. 演练步骤（拿到凭据后照此执行，预计 25 分钟）

| 步 | 执行人 | 命令 | 期望输出 | 失败分支 |
|---|---|---|---|---|
| S1 | 构建发布 | `gh auth status` | `Logged in to github.com as …`；scopes 含 `repo`, `workflow`, `admin:org` | 无凭据 → 立即上报 W6，不得用个人仓库替代（需 PM 同意，§7.0.4） |
| S2 | 构建发布 | `gh api /orgs/xfast-tools --jq .login` | `xfast-tools` | 403 → 组织未授权 → 上报；确认是否需改用个人仓库（PM 书面同意） |
| S3 | 构建发布 | `gh repo create xfast-tools/xfast --private --description "Xfast …" --disable-wiki` | 输出仓库 URL | 已存在 → `gh repo view` 确认即为目标仓库，勿重建 |
| S4 | 构建发布 | 推初始提交（`design/`、`spec/`、`tools/`、`.github/`） | `git push` 成功，`main` 有 1 commit | 保护已存在导致直推失败 → 走 PR（见 S7） |
| S5 | 构建发布 | `bash tools/release/apply_branch_protection.sh xfast-tools/xfast main` | 末尾 `T-20: 分支保护 PASS` | 校验 FAIL → 逐项对照 §1 A2–A4，不得手工点选替代（会漏项） |
| S6 | 构建发布 | 截图：Settings → Branches 页 | 可见 3 个 required checks + 1 reviewer + admin 受限 | — |
| S7 | 构建发布 | 建分支 `drill/red-pr`，在 `tools/drill/src/main.rs` 的 `main` 内加 `let unused_var = 42;`，开 PR | `P0 static` 变红；merge 按钮 disabled 且提示 “Required status check P0 static is failing” | 若可合并 ⇒ 保护未生效，回 S5 排查 contexts 名 |
| S8 | 构建发布 | 截图红 PR 页 + 记录 PR 号 | `evidence/T20-red-pr.png` | — |
| S9 | 构建发布 | 删除注入行，push 同分支 | 三个 check 转绿 | 仍红 → 看 `N negative cases` 是否把彩排自身判红（P4 在 runner 上应为 OK） |
| S10 | 构建发布 | 请 1 名 reviewer approve → merge | 合并成功 | 无法 approve（只有 1 人）→ 先补第 2 个 collaborator（≥5 人待命，Q12） |
| S11 | 构建发布 | 截图绿 PR 页 + 记录总用时 | `evidence/T20-green-pr.png`，用时 ≤ 25 min | 超时 → 记入 T-23 复盘 |

## 4. 记录表（执行时逐行填写）

| 步 | 时间 | 执行人 | 结果 | 备注/输出摘要 | 证据 |
|---|---|---|---|---|---|
| S1 | | | | 未登录 | `evidence/T24-preflight.log` |
| S2 | | | | — | — |
| S3 | | | | — | — |
| S4 | | | | — | — |
| S5 | | | | — | — |
| S6 | | | | — | — |
| S7 | | | | — | — |
| S8 | | | | — | — |
| S9 | | | | — | — |
| S10 | | | | — | — |
| S11 | | | | — | — |

## 5. 若凭据持续缺失（降级预案，需书面批准）

| 方案 | 后果 | 批准人 |
|---|---|---|
| 用个人仓库起步，后续 transfer 到 `xfast-tools` | 发布地址与 §6.4 承诺不符（`github.com/xfast-tools/xfast`），RELEASE 需临时改链接；G5/G6 需额外一步核对 | PM + 架构师 |
| 不开分支保护，仅靠“约定只走 PR” | **直接违反 §7.2 必交付第 1 项** ⇒ 按 §7.4 只能发 `alpha.0` 并在标题写明原因 | 架构师（唯一签发人） |
| 推迟 T-20 至 12-30 10:00 当天 | 压缩 D5 彩排窗口；T-22 撤稿演练依赖 T-20，会连锁延期 | 架构师 |

**建议**：按上表第 1 行处理（个人仓库起步）是唯一不牺牲门禁的路径，但需 PM 书面同意并同步 T-27 公告口径；不建议跳过分支保护。

## 6. 复跑指令（凭据就绪后一条命令）

```bash
GH_TOKEN=<org-admin-token> bash tools/release/apply_branch_protection.sh xfast-tools/xfast main
```
