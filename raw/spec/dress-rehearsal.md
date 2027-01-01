# T-19 彩排 runbook —— 12-30 全链路（v1.0 定稿）

| 项 | 值 |
|---|---|
| 任务 | T-19 彩排 runbook（任务板 D4；★ 阻断 T-26） |
| 负责人 | 架构师 + 构建发布（联署） |
| 版本 | **v1.0 定稿（2026-12-27 18:35）** —— 取代 v0.2 预制稿 |
| 定稿依据 | T-14 `spec/ci-stages.md`、T-15 `spec/release-assets.md`、T-18 `spec/budget-assertions.md`、T-17 `spec/quality-gates.md`、W4 分册 `spec/dress-rehearsal-w4.md`、ADR-013（UPX 5.0.2 / 8 MiB = 8,388,608 B） |
| 彩排日 | 2026-12-30（D5），全部时刻 GMT+8 |
| 彩排对象 | 仓库 `xfast-rehearsal`（私有、一次性）；**只搭管线，不写业务代码**（§7.0.5 纪律） |
| 适用判据 | 与 12-31 正式发布**完全相同**；彩排不得发明更松的标准，也不得因"反正是彩排"跳过任何门 |

### v1.0 相对 v0.2 的变更（逐条可核对）

| # | 变更 | 理由 |
|---|---|---|
| 1 | UPX pin `4.2.4` → **`5.0.2`**；校验改为 `preflight.sh` 内的 pin 表 + sha256 | ADR-013 D-1：构建侧实测 5.0.2 可下载、负例全通；4.2.4 无证据 |
| 2 | 体积门字节口径明确为 **8,388,608 B**，并新增"擦线区间"标注 | ADR-013 D-2 |
| 3 | 07:30 预检合并为**一次** `preflight.sh`（含 org-access / runner-quota / upx-pin-download） | T-14 已交付该脚本；减少 8 条手抄命令的漂移 |
| 4 | 16:30/18:00 改用 `measure_all.sh` / `golden_all.sh` / `size_assert.py` / `coldstart.py` / `assemble.sh` / `check_assets.sh` | T-14/T-15/T-18 的权威入口，runbook 不再自带一套等价命令 |
| 5 | 18:00 离线门改用 `unshare -n` 单条 + `stdout_purity.py` | T-14 §3.5；原 4c 冷启动改由 `coldstart.py --runs 7` 承担（W4 缺口 3 已消） |
| 6 | 新增 §5「凭据阻塞的彩排处置」 | T-20/T-22/T-24 被 GitHub 凭据阻塞，08:00/21:00 两步需降级彩排 |
| 7 | 新增 §6「判定汇总」与 §4「口径」 | 把"谁在几点判定、判据在哪份文件"集中一页，避免现场翻 6 份文档 |

---

## 1. 角色与不变式

| 角色 | 职责 | 08:00 前必须就绪 |
|---|---|---|
| W1 契约与输出 | G0/G1 主判；P2 契约阶段；YAML/JSON 一致性 | `validate_yaml_contract.py`、4 份 schema |
| W2 语料与模型 | 模型构建与 `model verify`；G2 模型侧 | `xfast-modelgen` 可跑、corpus manifest |
| W3 适配与 CLI | 适配层与 CLI 命令面；G3 平台冒烟 | `xfast-cli` 三平台可编译 |
| W4 打包与 CI | 16:30–21:30 全部出包/资产/发布步骤 | `tools/ci/*`、`tools/release/*`、preflight 通过 |
| W5 测试与门禁 | 七门判定、负例抽查、记录表 | `tests/model-baseline.json`、fixture |
| W6 决策与文档 | go/no-go 唯一签发；降级与撤稿决策 | RELEASE.md 草稿、§7 记录表 |

**四条不变式（任一被破坏，彩排结论作废）**

1. **判据不变**：G0–G6 与 QG1–QG7 的判据、阈值、时刻均以 T-01 冻结件为准；彩排不改判据，只暴露不通过点。
2. **产物不手改**：`dist/` 内的二进制只来自 CI 矩阵；本地临时构造的产物只能用于负例（命名带 `injected-`）。
3. **证据先行**：每个门必须留下 `evidence/<时刻>-<门>.log`；口头结论不算。
4. **失败即停**：门的判定为"红"时，后续阶段默认停止，除非 W6 明确写下"继续并记录"及其理由。

---

## 2. 阶段总表

| 阶段 | 时刻 | 门 | 主判 | 详细步骤 | 失败后的第一动作 |
|---|---|---|---|---|---|
| 预检 | 07:30 | 无（准备） | W4 | §3.1 | 缺项 30 分钟内补齐，否则评估降级 |
| 开工门 | 08:00 | M0 就绪 | W6 | §3.2 | 缺角色/缺权限 → 记录后继续但标"非全链路" |
| 契约冻结 | 10:00 | **G0** | W1 | §3.3 | 停下修契约（唯一允许占用 D5 缓冲的门） |
| 冒烟 | 12:00 | **G1** | W3 | §3.4 | 修 CLI；不降级 |
| 规则与模型 | 14:00 | **G2** | W2 | §3.5 | 修模型/规则；不降级 |
| 三平台出包 | 16:30 | **G3** | W4 | §3.6 | 单平台失败 → QG3 矩阵例外（W6 批准） |
| 打包冻结 | 18:00 | **G4** | W4+W5 | §3.7 | D1→D2→alpha（§7.4 唯一路径） |
| 合规物资 | 19:30 | **G5** | W4 | §3.8 | 补齐物资；不降级 |
| go/no-go | 20:30 | **G6** | W6 | §3.9 | 不通过 → 21:00 前改发 alpha.0 |
| 发布 | 21:00 | 发布动作 | W4 | §3.10 | 撤稿 ≤ 5 min |
| 复验 | 21:30 | 发布后验证 | W4+W5 | §3.11 | 撤稿（ADR-011 §4） |

---

## 3. 逐步 runbook

### 3.1 07:30 预检（R-01…R-06）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-01 | `bash tools/ci/preflight.sh 2>&1 \| tee evidence/preflight.log` | 末行 `PREFLIGHT: PASS`，退出 0；日志含 `upx-pin-download PASS`、`upx-pin-sha256 PASS`、`org-access PASS`、`runner-quota PASS` | 按日志末行的 `FAIL:` 定位；`org-access` 失败见 §5；30 分钟内无法修复 → W6 决定"降级为非全链路彩排"并在 §7 记录 |
| R-02 | `grep -E 'upx-pin|org-access|runner-quota' evidence/preflight.log` | 四行全 PASS，且含 `upx 5.0.2` | 版本号不是 5.0.2 → 停止（ADR-013 D-1：pin 不一致则体积读数不可比） |
| R-03 | `date -u '+%F %T UTC'` + `timedatectl \| grep synchronized` | 时钟同步 `yes`；UTC 与本地差 8 h | 时钟漂移 > 2 min → 修 NTP（影响 tag 时间与审计） |
| R-04 | `rustc -Vv \| head -1` + `cargo -V` | 与 `rust-toolchain.toml` 一致 | 记录偏差；不阻断（CI 用 pin 版本） |
| R-05 | `docker run --rm --network none alpine:3.19 echo ok` | `ok` | 容器不可用 → §3.7 离线门改用 `unshare -n` 本机路径（T-14 §3.5 主路径），并在 §7 记录 |
| R-06 | `gh api rate_limit --jq '.resources.core.remaining'` | ≥ 4000 | < 1000 → 延后非必要 API 调用，优先保留 release 相关 |

### 3.2 08:00 开工门（M0 就绪；R-07…R-12）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-07 | `gh repo view xfast-rehearsal --json visibility,defaultBranchRef` | `{"visibility":"PRIVATE","defaultBranchRef":{"name":"main"}}` | 仓库不存在 → `gh repo create xfast-rehearsal --private`（§5 若凭据阻塞则走 §5 流程） |
| R-08 | `gh api repos/{owner}/xfast-rehearsal/branches/main/protection --jq '.required_status_checks.contexts'` | `["P0 static","P1 unit","P2 contract"]` 等 5 项 | 未配置 → `bash tools/ci/setup_protection.sh`；仍失败则记录并继续（分支保护是过程门，不影响产物） |
| R-09 | `gh api repos/{owner}/xfast-rehearsal/actions/permissions` | `{"enabled":true,...}` | 关闭 → 开启；无法开启 → 降级为本地脚本串联（标"非 CI 链路"） |
| R-10 | 六方在 `SCOPE-beta.0-v1` 签名表勾选（记录到 issue #1） | 六行都有名字与时刻 | 缺方 → 记录缺谁；**不阻断彩排**，但 12-31 正式发布前必须齐 |
| R-11 | `git -C . log --oneline -1` + `git status --porcelain` | 工作区干净或仅有 `evidence/` | 有未提交源码改动 → 提交或 stash（彩排仓库必须可复现） |
| R-12 | W6 宣布"彩排开始"并记录基线 commit | §7 表首行 | — |

### 3.3 10:00 G0 契约冻结（R-13…R-18）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-13 | `python3 spec/tools/validate_yaml_contract.py --self-check` | `15/15 contract examples behave as declared` | 任一不符 → **G0 红**，修契约或示例（唯一允许占用缓冲的门） |
| R-14 | `cargo xtask yaml-keyorder --dir spec/examples/valid` | `keyorder: 3 files ok` | 键序错 → 修示例；不允许改 schema 迁就 |
| R-15 | `python3 -c "import json;...[x-xfast-contract]"`（四份契约元数据） | C-1/C-2/C-3/C-4 均有 `name/version/status/frozen_at` | X-3 未修 → 记为 G0 附属缺陷（不阻断），12-31 前修 |
| R-16 | `sha256sum spec/yaml-v1.schema.json spec/xfd-header.md spec/agent-protocol.md` 对照 T-11 §1 | 与冻结指纹一致 | 不一致 → 立即查是谁改的（CR 记录）；无 CR 的改动**回滚** |
| R-17 | `bash tools/ci/dep_check.sh`（或 `cargo xtask dep-check`） | `dep-check: 0 violations` | 违规 → G0 红（依赖方向是硬规则） |
| R-18 | W1 在 issue #1 贴 G0 结论 + 指纹 | 一行"G0 PASS @ <commit> <sha256 前 8 位>" | — |

### 3.4 12:00 G1 冒烟（R-19…R-24）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-19 | `./target/release/xfast analyze tests/fixtures/react-mini --format yaml > /tmp/g1.yaml` | 退出 0 | 非 0 → 看 `error{...}`；修 CLI |
| R-20 | `python3 tools/ci/stdout_purity.py /tmp/g1.yaml` | `stdout purity: ok` | 有 ANSI/warning → 修输出层（违反 QG2） |
| R-21 | `python3 spec/tools/validate_yaml_contract.py /tmp/g1.yaml` | `valid`（允许 0 findings） | 非法 → **G1 红** |
| R-22 | 二次运行 `xfast analyze ... --format yaml \| sha256sum` 与首次比对 | 两次哈希相同 | 不同 → 确定性问题，G1 红（QG1 确定性） |
| R-23 | `./xfast analyze tests/fixtures/react-mini --format json \| head -40` | 合法 JSON，字段与 YAML 等价 | 不一致 → 修序列化 |
| R-24 | W3 记录 G1 结论 | `G1 PASS @ <ts>` | — |

### 3.5 14:00 G2 规则与模型冻结（R-25…R-30）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-25 | `cargo run -p xfast-modelgen -- build --corpus performance-experts@1.0.3 --out model.xfd` | 产物生成，无 warning | 失败 → 查 manifest / 节点表 |
| R-26 | `./target/release/xfast model verify` | `model ok: xfd-core-0.8.0 corpus performance-experts@1.0.3#<commit> nodes=<n>` | 任一条 R01–R18 → 按 `spec/xfd-header.md` §4 定位；**G2 红** |
| R-27 | `python3 tools/ci/rule_count.py --rules rule-src --expect 12` | `12 rules: async 6 / bundle 4 / rerender 2` | 条数不符 → G2 红（A6 冻结条数） |
| R-28 | `XFAST_BIN=./target/release/xfast bash tools/ci/golden_all.sh --subset 6` | `6/6 pass`（12 条命中 6 个 fixture） | 少于 6 → G2 红；记录哪条规则未命中 |
| R-29 | `./xfast analyze tests/fixtures/react-mini \| grep -c '^- id:'` | ≥ 6 且规则 ID ⊆ 冻结集 | 出现未登记 ID → G2 红 |
| R-30 | W2 记录 G2 结论 + 模型体积构成 | `G2 PASS @ <ts>, model=<bytes>` | — |

### 3.6 16:30 G3 三平台出包（R-31…R-35）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-31 | `gh workflow run CI --ref main && sleep 20 && gh run watch` | 5 阶段（P0–P5）绿 | 单平台红 → 先看是否环境问题；确为平台缺陷 → QG3 矩阵例外（W6 批准 + RELEASE 标注） |
| R-32 | `ls -l dist/` 或 `gh run download -D out/` | 三平台各有 1 个非空可执行文件 | 缺平台 → 同 R-31 |
| R-33 | `file out/xfast-slim-*` | linux=`ELF 64-bit LSB pie`；win=`PE32+ (console)`；mac=`Mach-O 64-bit arm64` | 架构错（x86_64 mac）→ 修矩阵 |
| R-34 | `codesign --verify --strict --verbose=2 out/xfast-slim-*-macos*` | 无输出、退出 0；`codesign -dv` 显示 `Signature=adhoc` | 失败 → strip 参数错（须 `strip -x`）；ADR-011 明确不做公证 |
| R-35 | `xattr -d com.apple.quarantine out/xfast-slim-*-macos* ; ./out/xfast-slim-*-macos* analyze tests/fixtures/react-mini` | 退出 0（strip 后仍可运行） | 崩溃 → 检查 strip 是否破坏签名，修后重出 |

### 3.7 18:00 G4 打包冻结（R-36…R-42）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-36 | `bash tools/release/measure_all.sh --dist out --runs 7 \| tee evidence/g4-budget.log` | 每条 `QG5 size gate: PASS` / `QG5 coldstart gate: PASS` | 体积超限 → D1（砍模型/规则子集）→ D2（关 UPX 换 strip + 未压缩 zip，W6 批准）→ alpha.0；冷启动超限 → 先比对未 UPX 产物，再 D2 |
| R-37 | 逐平台复核：`python3 tools/release/size_assert.py --file <bin> --limit-mib 8` | `PASS`；判定值 **8,388,608 B**（ADR-013 D-2） | 落在 (8,000,000, 8,388,608] → 通过但必须标 `size_band: decafail_margin` 并在 G6 单列 |
| R-38 | `upx --test out/xfast-slim-*-windows*.exe out/xfast-slim-*-linux*` | `Tested 1 file.` / 0 error；`upx -V` 显示 5.0.2 | 报 `compressed data violation` → 重出该平台（UPX 损坏不可修） |
| R-39 | `sudo unshare -n -- ./out/xfast-slim-v0.8.0-beta.0-linux-x86_64 analyze tests/fixtures/react-mini >/dev/null` | 退出 0（无网络可跑） | 失败 → **不发**（离线是核心承诺，无降级路径） |
| R-40 | `XFAST_BIN=./out/xfast-slim-v0.8.0-beta.0-linux-x86_64 bash tools/ci/golden_all.sh` | `P2 contract gate: PASS (6 cases)` | 与 R-28 不一致 → 打包改变了行为（极危险），G4 红 |
| R-41 | `python3 tools/release/coldstart.py --bin <bin> --runs 7 --limit-ms 250`（mac 用 150） | `median <limit> ms` | 超限 → 按 R-36 分支 |
| R-42 | W4 记录 `evidence/budget-<ver>-<platform>.yaml` 三份 | 三份齐、字段全 | 缺一份 → G4 红（QG5 证据不完整） |

### 3.8 19:30 G5 合规物资（R-43…R-47）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-43 | `XFAST_VERSION=0.8.0-beta.0 bash tools/release/assemble.sh --dist dist --linux ... --windows ... --macos ... --notices THIRD-PARTY-NOTICES.md --licenses licenses` | `dist/` 含 7 类资产（见 T-15 §2） | 缺输入 → 回到 R-32 产物；`assemble.sh` 不构建不签名，不可用它"补" |
| R-44 | `bash tools/release/check_assets.sh --dist dist` | 逐项 PASS（7 项，T-15 §8） | `G5 asset gate: missing <asset>` → 补齐；这是"缺一项即红" |
| R-45 | `sha256sum -c SHA256SUMS`（在 `dist/` 内） | 全部 OK | 有不符 → 资产在改名/打包时被动过，重跑 R-43 |
| R-46 | `python3 -c "import json;d=json.load(open('dist/sbom.cdx.json'));assert d['bomFormat']=='CycloneDX'"` | 无输出（通过） | 失败 → 重生成 SBOM |
| R-47 | `./xfast licenses \| grep -c '^## '` + `grep -c 'PSF' THIRD-PARTY-NOTICES.md` | 5 个许可段；PSF 段落存在（Python 运行时） | 缺 PSF → QG6 红（bundled 运行时的许可义务） |

### 3.9 20:30 G6 go/no-go（R-48…R-51）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-48 | `cat evidence/gates-<date>.md`（七门证据表） | QG1–QG7 各有 PASS + 证据路径 | 任一缺失 → 不得签发 |
| R-49 | `grep -c 'PASS' evidence/gates-*.md` + 人工核对 7 行 | 7 行全 PASS，无 `N/A` | 出现 `N/A` → 视为未通过（QG 不允许 N/A） |
| R-50 | 复核 R-37 的 `size_band` 标注 | 若有擦线产物，已单列一行 | 漏标 → 回到 R-37 |
| R-51 | W6 签发"GO"或"NO-GO（改发 alpha.0）" | §7 记录表签字行 | 20:30 未签发 → 默认 NO-GO |

### 3.10 21:00 发布（R-52…R-55）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-52 | `gh release create v0.8.0-beta.0 --draft --title "..." --notes-file RELEASE.md dist/*` | 草稿含 7 个资产 | 凭据阻塞 → 见 §5；不得改用个人账号发布 |
| R-53 | `gh release view v0.8.0-beta.0 --json assets --jq '.assets \| length'` | `7` | 少于 7 → 补传后再转公开 |
| R-54 | `gh release edit v0.8.0-beta.0 --draft=false` + `gh repo edit --visibility public` | 页面公开、资产可下载 | 顺序错（先公开后发布）→ 记录为流程偏差 |
| R-55 | `curl -sSI https://github.com/<owner>/xfast-rehearsal/releases/download/v0.8.0-beta.0/SHA256SUMS \| head -1` | `HTTP/2 200`（A1 ≤ 600 s 内可下载） | 超 600 s 未就绪 → A1 记红，评估撤稿 |

### 3.11 21:30 复验（R-56…R-58）

| ID | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| R-56 | 干净目录 `gh release download v0.8.0-beta.0 -D dl/ && cd dl && sha256sum -c SHA256SUMS` | 全部 OK | 不符 → **立即撤稿**（R-58） |
| R-57 | `docker run --rm --network none -v "$PWD/dl:/w" -w /w alpine:3.19 ./xfast-slim-v0.8.0-beta.0-linux-x86_64 analyze tests/fixtures/react-mini` | 退出 0（下载件可离线运行） | 失败 → 撤稿；这是"发布件 = 测过的件"的最终校验 |
| R-58 | （仅失败时）`gh release delete v0.8.0-beta.0 --yes --cleanup-tag` + `gh repo edit --visibility private` | ≤ 5 min 完成；RELEASE 留撤稿说明 | 撤稿失败 → 升级 W6 + 用户，人工处置 |

---

## 4. 口径（与 ADR-013 一致，现场不再讨论）

| 项 | 定值 | 出处 |
|---|---|---|
| UPX | **5.0.2**，`--best --lzma`，仅 Win/Linux；mac 不 UPX | ADR-013 D-1；T-14 §3.6 |
| slim 体积门 | **≤ 8,388,608 B（8 MiB）**；擦线区间 (8,000,000, 8,388,608] 须标注 | ADR-013 D-2；T-18 §1 |
| 冷启动门 | 中位 ≤ 250 ms（Win/Linux）/ ≤ 150 ms（macOS），7 次取中位 | T-18 §3 |
| standard | beta.0 **不发**（≤ 28 MiB 仅 beta.2 起） | 设计 §2.3 |
| 撤稿 | ≤ 5 min；`--cleanup-tag` 需 W6 确认 | ADR-011 §4；T-15 §7 |
| 唯一降级路径 | 20:30 前改发 `v0.8.0-alpha.0`；**任何阈值不放宽** | §7.4；T-18 §5 |

---

## 5. 凭据阻塞的彩排处置（T-20/T-22/T-24）

**现状（18:40）**：GitHub 发布凭据缺失，阻塞 T-20（发布脚本）、T-22（撤稿演练）、T-24（三平台 CI 实跑）。

| 受阻步骤 | 彩排时怎么办 | 判定记录 | 12-31 前置条件 |
|---|---|---|---|
| R-07/R-08/R-09（建仓与保护） | 用 `--dry-run` 或本地 `git init` + 脚本语法检查；`gh api` 用 `--method PUT --input <file>` 静态校验 JSON | `BLOCKED（凭据）`，不计入 PASS/FAIL | 12-29 18:00 前拿到 token，否则 12-30 无法验证 08:00 段 |
| R-52–R-55（发布与公开） | `gh release create --draft` 在本地仓库离线演练（`--dry-run` 若支持）；用 `gh api` 的 `-X POST` + `--input` 预演 payload | 同上 | 12-30 18:00 前可用，否则 G6 只能判"发布不可执行" |
| R-58（撤稿） | 在 `xfast-rehearsal` 用一个假 tag + 空 release 演练删除（**不需要公开仓库**） | 若连假 release 都建不了 → `BLOCKED` | 同上 |
| P4 离线 / 三平台 CI 实跑（T-24） | `unshare -n` 本机路径 + 单平台本地构建；三平台矩阵标 `BLOCKED（runner 凭据）` | 部分 PASS | 12-29 前确认 runner 配额 |

**规则**：`BLOCKED` ≠ PASS。G6 证据表中出现任一 `BLOCKED`，W6 只能签发"条件 GO"，且必须在 RELEASE 与 §7 记录中写明"哪一段未经彩排"。**不得**把 BLOCKED 记成 N/A 或 PASS —— 这是本次彩排最容易发生的失真。

**升级**：12-29 18:00 仍无凭据 → W6 上报用户，二选一：①延后 beta.0（不推荐，D6 已被 T-02 占用）；②接受"发布动作未彩排"的残余风险并书面签字。

---

## 6. 判定汇总（现场一页版）

| 门 | 判定为 PASS 的最小证据集 | 判定为红时 | 谁判 |
|---|---|---|---|
| G0 | R-13 15/15 + R-17 0 violations + 指纹一致 | 停，修契约 | W1 |
| G1 | 退出 0 + purity ok + schema valid + 两次哈希相同 | 停，修 CLI | W3 |
| G2 | model verify ok + 12 条 + golden 6 + 无未登记 ID | 停，修模型 | W2 |
| G3 | 三平台产物 + `file` 架构正确 + mac codesign 通过 | 矩阵例外或停 | W4 |
| G4 | size/coldstart 全 PASS + upx --test + 离线 + golden | D1→D2→alpha | W4+W5 |
| G5 | check_assets 7 项 + sha256 -c + SBOM 合法 + PSF | 补齐或红 | W4 |
| G6 | 七门 7 行 PASS + 无 N/A + 无未声明 BLOCKED | NO-GO / alpha | W6 |

---

## 7. 记录表（彩排当天逐行填写）

| 阶段 | 计划时刻 | 实际开始 | 实际结束 | 偏差 | 结论（PASS/FAIL/BLOCKED） | 证据 | 记录人 |
|---|---|---|---|---|---|---|---|
| 预检 | 07:30 | | | | | `evidence/preflight.log` | |
| 开工门 | 08:00 | | | | | issue #1 | |
| G0 | 10:00 | | | | | `evidence/g0.log` | |
| G1 | 12:00 | | | | | `evidence/g1.log` | |
| G2 | 14:00 | | | | | `evidence/g2.log` | |
| G3 | 16:30 | | | | | `dist/` + `file` 输出 | |
| G4 | 18:00 | | | | | `evidence/g4-budget.log` | |
| G5 | 19:30 | | | | | `dist/` + check_assets | |
| G6 | 20:30 | | | | | `evidence/gates-<date>.md` | |
| 发布 | 21:00 | | | | | Release URL | |
| 复验 | 21:30 | | | | | `dl/` + sha256 | |

**复盘素材**：偏差列（> 15 min 的必须写原因）、BLOCKED 列（按 §5 标注）、失败分支的实际走向（是否走了 D1/D2/alpha）。T-23 复盘会的输入即本表 + 各门日志。

---

## 8. 彩排与正式发布的差异（必须显式承认）

| 项 | 彩排（12-30） | 正式（12-31） |
|---|---|---|
| 仓库 | `xfast-rehearsal`（私有、一次性） | `xfast`（发布后转公开） |
| 产物 | 真实构建（可用占位规则，但管线真实） | 真实规则 + 真实模型 |
| 判据 | 与正式**完全相同** | 同 |
| 无法彩排的部分 | 发布凭据相关步骤（§5）、三平台 runner 实跑（若配额不足） | 全部 |
| 结论效力 | 只证明"管线可执行 + 门可判定" | 真正的发布 |

**修订史**：v0.1（12-27 13:50，骨架）→ v0.2（16:22，58 步细化 + T-17 对齐）→ **v1.0（18:35，定稿：UPX 5.0.2、8,388,608 B、脚本化入口、凭据阻塞处置）**。v1.0 之后只允许因 CR 修订；彩排当天不得改本文件（现场偏差记 §7，不改判据）。

---

## 9. 联署

| 角色 | 内容 | 状态 |
|---|---|---|
| 架构师 | 全文、§4 口径（ADR-013 引用）、§5 BLOCKED 规则 | **已签（12-27 18:35）** |
| 构建发布 | R-31–R-58 的可执行性、`tools/*` 脚本入口、§5 的凭据处置 | **已签（2026-12-27 21:20）**，附注与两处路径缺口见下 |
| 测试 | G4/G5 的判定证据集（§6）、负例抽查 | 知会 |

### 9.1 构建发布联署附注（2026-12-27 21:20）

**联署范围**：v1.0 全文的 W4 可执行性（R-31–R-58）、`tools/*` 脚本入口、§5 凭据阻塞处置、§6 判定汇总中 QG3/QG4/QG5/QG6 的构建侧证据。**不联署**：判据本身（属 §7.4 与 T-17）、W1/W2/W3/W5 的内部步骤。

**逐项核对结果**

| R-xx 段落 | runbook 引用入口 | 核对结果 |
|---|---|---|
| 07:30 预检（R-01–R-12） | `tools/ci/preflight.sh` | ✅ 已建薄入口，转发 `tools/preflight/preflight.sh`（T-24 权威实现，本机实测 `PREFLIGHT` 三态输出与退出码 0/1/3） |
| 08:00 建仓/保护（R-13–R-23） | `tools/ci/setup_protection.sh` | ✅ 已建薄入口，转发 `tools/release/apply_branch_protection.sh`（内含 `verify_branch_protection.sh` 7 项断言）；无凭据时按 §5 记 `BLOCKED` |
| 16:30 / 18:00（R-31–R-47） | `tools/release/measure_all.sh`、`golden_all.sh`、`size_assert.py`、`coldstart.py`、`assemble.sh`、`check_assets.sh`、`stdout_purity.py` | ✅ 全部存在且已实测（UPX 41.99%、冷启动 11.3 ms 中位、G5 门正负例各一） |
| 18:00 依赖方向（P0 引用） | `tools/ci/dep_check.sh` | ✅ 已按 T-13 §2.1/§2.3 实现并自测：无 crate 时退出 **2**（按 T-13 视为失败）；注入 DR-1/DR-2/DR-3 违规各 1 例均判红（退出 1） |
| §5 凭据处置 | `--dry-run`/本地演练 + `BLOCKED` 记账 | ✅ 同意「`BLOCKED` ≠ PASS」；`publish_drill.sh --dry-run` 已可离线预演 21:00/21:30 |

**两处非 W4 路径缺口（不阻断本次联署，转对应 owner）**

| # | runbook 路径 | 现状 | owner / 时限 |
|---|---|---|---|
| 1 | `tools/validate_yaml_contract.py` | 文件不存在（W1 契约校验入口） | W1（Rust 核心）：12-29 10:00 前落库，或以 `cargo xtask schema check` 替代并在 runbook 下次 CR 修订时改路径 |
| 2 | `tools/ci/rule_count.py` | 文件不存在（12 条规则计数，T-16/W5 侧） | W5（测试）：12-29 18:00 前落库；彩排时若缺失，该步记 `BLOCKED（工具未就绪）`，不得改用人工数数当 PASS |

**联署条件（均不改判据）**：① 上表两处路径在 12-30 08:00 前就绪，否则 §7 记录中相应步骤必须标 `BLOCKED`；② 若 12-29 18:00 仍无 GitHub 凭据，按 §5 升级，构建侧不承诺"发布段已彩排"。
