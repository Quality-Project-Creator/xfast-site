# 发布预检 checklist（T-24）

| 项 | 值 |
|---|---|
| 任务 | T-24 预检项核验（构建发布） |
| 截止 | 2026-12-31 12:00（GMT+8）；对应发布日 07:30 预检门 |
| 验收要求 | runner 配额 / UPX pin 版本 / 组织权限 / 镜像可达**每项有截图或命令输出；无“待确认”** |
| 本次执行 | 2026-12-27 15:19（提前预检） |
| **结论** | **未全绿（BLOCKED）**：UPX pin、镜像、工具链、断言脚本 4 类 PASS；**组织权限与 runner 配额 2 项 UNVERIFIED（无 GitHub 凭据）**，另 P4 命名空间能力与矩阵 runner 相关项亦待 runner |
| 升级 | 立即上报架构师 / W6：缺 `GH_TOKEN` 即无法在 12-31 前关闭 T-24，按看板“12-31 12:00 未全绿须在 T-26 前升级”执行 |
| 复跑 | `bash tools/preflight/preflight.sh`（退出码 0 全 PASS / 1 有 FAIL / 3 有 UNVERIFIED） |
| 证据 | `evidence/T24-preflight.log`、`evidence/ci-negatives.log`、`evidence/T21-windows-crossbuild.log` |

---

## 1. 核验表（实测，2026-12-27 15:19）

| # | 预检项 | 命令 | 期望 | 实测 | 状态 |
|---|---|---|---|---|---|
| P-01 | GitHub 登录 | `gh auth status` | 已登录，scopes 含 `repo/workflow` | `You are not logged into any GitHub hosts` | **UNVERIFIED** |
| P-02 | 组织访问 | `gh api /orgs/xfast-tools --jq .login` | `xfast-tools` | 未执行（无凭据） | **UNVERIFIED** |
| P-03 | 建仓权限 | `gh repo create --help` 后实建私有仓库 | 成功 | 未执行（无凭据） | **UNVERIFIED** |
| P-04 | runner 配额（Linux/Windows/macOS） | `gh api /repos/xfast-tools/xfast/actions/runners` | 三平台可用 | 未执行（无凭据） | **UNVERIFIED** |
| P-05 | UPX pin 可下载 | `curl …/v5.0.2/upx-5.0.2-amd64_linux.tar.xz` + `sha256sum -c` | HTTP 200 + 校验和匹配 | 200；sha256 `ddc26540…6e61e` 匹配 | **PASS** |
| P-06 | UPX pin（Windows 资产） | `curl …/upx-5.0.2-win64.zip` | 200 + 可解压 | 200；sha256 `1cff6d6e…fac9` | **PASS** |
| P-07 | 本机 UPX 版本 = pin | `upx --version` | `upx 5.0.2` | `upx 5.0.2`（另有 4.2.4，已按 pin 选优） | **PASS** |
| P-08 | 镜像可达 github.com | `curl -o /dev/null -w %{http_code}` | 2xx/3xx | 200 | **PASS** |
| P-09 | 镜像可达 static.rust-lang.org | 同上 | 2xx | 200 | **PASS** |
| P-10 | 镜像可达 ghcr.io | 同上 | 2xx/401 | 401（可达） | **PASS** |
| P-11 | 镜像可达 api.github.com | 同上 | 2xx | 200 | **PASS** |
| P-12 | 工具链 git/python3/sha256sum | `command -v` | 存在 | 均存在 | **PASS** |
| P-13 | Rust 工具链 | `rustc --version` | 可用 | `rustc 1.96.0`（CI 用 `dtolnay/rust-toolchain@stable`） | **PASS** |
| P-14 | 离线门能力（`unshare -n`） | `unshare -n true` | 退出 0 | `Operation not permitted`（容器无 CAP_SYS_ADMIN） | **UNVERIFIED**（须 ubuntu-22.04 runner） |
| P-15 | 断言脚本非空转 | 正例 1 KB 通过 + 9 MB 必红 | 两条都成立 | 成立 | **PASS** |
| P-16 | 六负例可跑 | `tools/ci/run_negatives.sh` | 6/6 OK | 5 OK + P4 ENV-BLOCKED | **部分**（P4 待 runner） |
| P-17 | 资产门可判红 | `check_assets.sh`（缺三平台） | 非 0 退出 | `G5 asset gate: FAIL` | **PASS** |
| P-18 | 发布/撤稿脚本可执行 | `publish_drill.sh --dry-run` | 打印完整命令 | 通过；真跑返回 `BLOCKED: gh 未登录` | **PASS（脚本）/ BLOCKED（实战）** |

统计：**PASS 11 项 / UNVERIFIED 6 项 / FAIL 0 项**。按 T-24 的“无待确认”要求，**当前不能关闭**。

## 2. 阻塞项与升级（立即）

| 阻塞项 | 需要谁 | 具体需要什么 | 若 12-31 12:00 仍未解决 |
|---|---|---|---|
| P-01/P-02/P-03 组织与建仓权限 | 用户 / 架构师 | 一个具备 `repo` + `workflow` + `admin:org`（或组织 owner 授予 repo admin）的 `GH_TOKEN` | 按 §7.0.4 改用个人仓库起步（**需 PM 书面同意**），发布地址与 §6.4 承诺不一致，RELEASE 需标注 |
| P-04 runner 配额 | 架构师 / 用户（组织账单） | 确认 ubuntu-22.04 / windows-2022 / macos-14 可用额度 | 降级为“双平台 + mac 本地构建”：mac 产物由 mac 本地产出并手工上传（QG3 仍要 `codesign --verify`） |
| P-14 `unshare -n` | CI runner | ubuntu-22.04 runner 默认允许 `sudo unshare -n` | 若 runner 也不允许，QG4 离线门无法判定 ⇒ 按 §7.4 只能发 `alpha.0`（离线是核心承诺，不允许“跳过”） |

**不允许的处理方式**（明确写下以防当天被“通融”）：
- ❌ 用 `--allow-env-blocked` 让负例总闸变绿；
- ❌ 用“本机能 `curl` 外网所以离线没问题”替代 `unshare -n`；
- ❌ 跳过 mac `codesign --verify` 直接上架。

## 3. 12-31 12:00 关闭条件（逐条打勾才可签）

- [ ] `bash tools/preflight/preflight.sh` 输出 `PREFLIGHT: PASS`（退出码 0）
- [ ] 三平台 runner 各跑过一次空 workflow（`drill-pr.yml`），有 run URL 截图
- [ ] `gh api repos/xfast-tools/xfast` 返回 200，仓库为 private
- [ ] 分支保护已应用且 `verify_branch_protection.sh` 全 PASS（依赖 T-20）
- [ ] UPX pin 在三平台 runner 上均安装成功（日志含 `upx 5.0.2`）
- [ ] `run_negatives.sh` 在当前 runner 上 6/6 OK（P4 不再是 ENV-BLOCKED）

## 4. 日常/发布日复跑

```bash
# 日常（1 分钟）
bash tools/preflight/preflight.sh

# 发布日 07:30（同一条命令，输出贴进 T-19 runbook 的 07:30 一节）
bash tools/preflight/preflight.sh | tee "evidence/preflight-$(date +%H%M).log"
```

退出码语义固定，便于脚本化：`0` 全绿可发布 / `1` 有硬失败（立即评估降级）/ `3` 有 UNVERIFIED（先补齐证据，不得当作通过）。
