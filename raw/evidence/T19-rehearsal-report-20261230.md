# T-19 发布日彩排报告（2026-12-30，压缩执行）

| 项 | 值 |
|---|---|
| 任务 | T-19 彩排 runbook 执行（D5；阻断 T-26） |
| 对象 | `xfast-rehearsal`（§5 降级为本地一次性仓库 `/home/user/xfast-rehearsal`） |
| runbook | `spec/dress-rehearsal.md` **v1.0**（未修改；全部偏差记本报告 §4） |
| 判据 | `spec/quality-gates.md` v1.0（QG1–QG7）、`spec/release-assets.md` §8、`spec/budget-assertions.md`（**与 12-31 正式发布完全相同，未放宽、未跳过**） |
| 执行方式 | 会话内按阶段顺序压缩执行（不真实等待到 20:30/21:00），实际时刻见 §4 |
| 执行人 | 构建发布（W4）。W1/W2/W3/W5/W6 未在岗 → 见问题单 I-01（代记与代判定点已被逐条标注） |
| 执行时长 | 07:32:34 → 07:35:56（GMT+8，约 3 分 22 秒；当日 63 份日志 = 56 份权威 + 7 份作废/被替代，见证据索引） |
| **最终结论** | **NO-GO**：QG1–QG7 全红（0/7），4 项 BLOCKED 未消除；不得发布 `v0.8.0-beta.0`，`alpha.0` 路径同样不成立 |

---

## 1. 执行摘要

1. **管线可执行、门可判定**：56 份权威证据日志中，`preflight`、`size_assert`、`coldstart`、`assemble`、`check_assets`、`check_licenses`、`golden_all`、`dep_check`、`stdout_purity`、`validate_yaml_contract`、`publish_drill --dry-run` 全部按 runbook 的入口真实跑通或按设计判红；没有一条门被跳过、放宽或记成 `N/A`。
2. **门禁结论是红的，且红得具体**：G0 = FAIL（`dep_check` 退出 2，按 T-13 视为失败）；G1 = FAIL（`summary.by_severity` 缺失、JSON 出口未实现）；G2 = FAIL（无模型/无规则输出）；G3 = FAIL（1/3 平台）；G4 = FAIL（体积/冷启动只够 Linux 一份读数）；G5 = FAIL（缺 2 平台资产、缺 zip、缺 `RELEASE.md`、`xfast licenses` 无 5 段全文）；QG7 = FAIL（无当日 `RELEASE.md`）。
3. **BLOCKED 单独记账，未折算成 PASS**：R-01/R-02/R-06（凭据）、R-07/R-08/R-09（建仓与保护）、R-18（issue 通道）、R-27（工具未交付）、R-31（CI 实跑）、R-34/R-35（mac 签名）、R-52–R-55 与 R-58（发布/撤稿）共 **16 步**判 `BLOCKED`（另 R-56/R-57 的"真实下载/容器"段落亦 `BLOCKED`，仅有等价本地复验）；根因三类：**无 `GH_TOKEN`**（`api.github.com` 对 `xfast-tools` 与 `xfast-tools/xfast-rehearsal` 均返回 404）、**无 mac 主机/无 runner**、**工具未交付**。
4. **彩排暴露的真问题不在流程，而在"被测对象尚不存在"**：仓库无 `src/`、无根 `Cargo.toml`（M0 开工门 2027-01-01 08:00 才允许产品 crate），fixture 数据只有 `react-mini/input`（无任何 `expected.yaml`），`tools/ci/rule_count.py` 与 `cargo xtask` 未交付。这使 G1–G5 在本日只能用占位产物验证"管线"，不能验证"产品"。按 `dress-rehearsal-findings.md` F-13 的纪律，本报告**不**把占位产物的绿灯当作 QG5/QG2 已通过。
5. **未产生任何真实 Release**：`gh release create` 直接执行返回 `gh: ... set the GH_TOKEN ...`（exit 4），未改用个人账号；发布段全部以 `publish_drill.sh --dry-run` + payload 静态预演 + 404 探针取证。

---

## 2. 判定汇总（7 门）

| 门 | 判定 | 一句话原因 | 证据 |
|---|---|---|---|
| QG1 契约 | **FAIL** | schema 出口缺 `summary.by_severity`；JSON 出口未实现；6 例只 1 例 | `evidence/0746-R21-schema-valid.log`、`0746-R23-json-output.log` |
| QG2 规则 | **FAIL** | 无 `xfast-modelgen`/`.xfd`/`model verify`；fixture 期望全缺，recall/precision 不可计算 | `evidence/0748-R25-modelgen.log`、`0749-R28-golden.log` |
| QG3 产物 | **FAIL** | 仅 Linux 产物；Windows/macOS `BLOCKED` | `evidence/0753-R32-R38-package-linux.log`、`0753-R32-missing-platforms.log` |
| QG4 离线 | **FAIL** | A0 自检 PASS + 单例通过，但 6 例覆盖 1/6；`sudo unshare -n` 被 seccomp 拒，降级 `unshare -rn` | `evidence/0758-R39-offline-gate.log` |
| QG5 体积 | **FAIL** | Linux 读数全 PASS（172,876 B / 0.42 / 19.2 ms），另两平台无读数 | `evidence/0755-R37-size-assert.log`、`evidence/budget-0.8.0-beta.0-linux-x86_64.yaml` |
| QG6 合规 | **FAIL** | 文件级 6 份声明 PASS；`xfast licenses` 输出 0 段全文 | `evidence/0802-R47-licenses.log` |
| QG7 诚实 | **FAIL** | 无当日 `RELEASE.md`（仅模板） | `evidence/0803-QG7-honesty.log` |

七门证据表正本：`/home/user/xfast/evidence/gates-20261230.md`（R-48/R-49 的读取与计数见 `evidence/0810-R48-gates-read.log`、`evidence/0813-R49-gates-count.log`：PASS 门数 **0/7**，空值占位 **0**）。

---

## 3. 环境事实（影响判定的硬前提）

| 项 | 实测 | 影响 |
|---|---|---|
| GitHub 凭据 | `gh auth status` = 未登录；`api.github.com/repos/xfast-tools/xfast-rehearsal` = **404**；`/orgs/xfast-tools` = **404** | 建仓/保护/CI/发布/撤稿全 `BLOCKED` |
| 仓库形态 | `/home/user/xfast` **不是 git 仓库**；§5 降级：快照到 `/home/user/xfast-rehearsal` 后 `git init` → 基线 `7aa33d3` | R-07/R-11/R-12 仅验证 git 管道 |
| 产品代码 | 无 `src/`、无根 `Cargo.toml`；只有 `tools/drill`（占位 crate，410,712 B → UPX 172,876 B） | G1/G2/G3/G5 的被测对象是占位产物 |
| 工具链 | rustc/cargo 1.96.0（`~/.cargo/bin`，仓库无 `rust-toolchain.toml`）；`jq`、`jsonschema 4.26`、`pyyaml 6.0.3`、`zip/unzip`、`sha256sum` 可用；**无 `docker`、无 `file(1)`、无 `codesign/xattr`、无 mingw 链接器** | R-05/R-33/R-34/R-35/R-57 需降级或 `BLOCKED` |
| 离线载体 | `unshare -n`（含 `sudo`）被 seccomp 拒；`unshare -rn` 可用，且 A0 自检证明 netns 内 `1.1.1.1:443` 不可达 | QG4 用 rootless 路径判定（偏差已记） |
| UPX | 5.0.2 已在本机（`~/tools/upx-5.0.2-amd64_linux/upx`），`preflight` 的 `upx-pin-download` 与 `upx-installed` 均 PASS | QG5 的 pin 口径与正式一致 |
| fixture | `tests/fixtures/` 仅 `react-mini/input`、`agent-protocol/`、`spec/`；**无任何 `expected.yaml` / `expected.findings.json`**，缺 5 个 fixture 目录 | QG1/QG2/QG4 无法按 6 例判定 |

---

## 4. 偏差记录（runbook §7 要求：> 15 min 必须写原因）

### 4.1 时刻偏差（全部为「压缩彩排」偏差，非流程偏差）

| 阶段 | 计划 | 实际开始 | 实际结束 | 偏差 | 原因 |
|---|---|---|---|---|---|
| 预检 | 07:30 | 07:32:34 | 07:32:50 | +2 min | 会话起手读规格；无「等待」类偏差 |
| 开工门 | 08:00 | 07:33:06 | 07:33:29 | **−27 min** | 压缩彩排：不真实等到 08:00；凭据层本节无法产生有效结论（BLOCKED），等待无收益 |
| G0 | 10:00 | 07:33:37 | 07:33:40 | **−146 min** | 压缩彩排（同上） |
| G1 | 12:00 | 07:33:58 | 07:34:05 | **−266 min** | 压缩彩排（同上） |
| G2 | 14:00 | 07:34:05 | 07:34:05 | **−386 min** | 压缩彩排（同上）；本节 6 步全红/阻塞，无一需要「修后复跑」的时间窗 |
| G3 | 16:30 | 07:34:10 | 07:34:26 | **−536 min** | 压缩彩排（同上）；Windows/macOS 无 runner，等待排队无意义 |
| G4 | 18:00 | 07:34:33 | 07:34:40 | **−686 min** | 压缩彩排（同上） |
| G5 | 19:30 | 07:34:48 | 07:34:57 | **−776 min** | 压缩彩排（同上） |
| G6 | 20:30 | 07:35:35 | 07:35:56 | **−894 min** | 压缩彩排（同上） |
| 发布 | 21:00 | 07:35:49 | 07:35:50 | **−805 min** | 压缩彩排；且凭据缺失，`gh release create` 不可能成功 |
| 复验 | 21:30 | 07:35:50 | 07:35:56 | **−834 min** | 压缩彩排；无 release 可下载，只能做等价本地复验 |

> 说明：上表时间为**真实墙钟**（`date -Iseconds`，GMT+8），未伪造；所有偏差同一根因（任务要求压缩执行），不涉及判据时刻与阈值——runbook §3 的「门在几点判定」在本次彩排中未被改写，只是被压缩。

### 4.2 步骤级偏差（含降级与替代手段）

| # | 步骤 | runbook 写法 | 实际做法 | 理由 / 是否改变判据 |
|---|---|---|---|---|
| D-1 | R-01/R-02 | 期望 `PREFLIGHT: PASS`（4 行 PASS） | 实得 `PREFLIGHT: UNVERIFIED`（exit 3）：12 PASS / 3 UNVERIFIED（`github-auth`、`runner-quota`、`unshare-net`） | 判 `BLOCKED`（凭据 + 沙箱 seccomp），**不改判据** |
| D-2 | R-03 | `timedatectl \| grep synchronized` = yes | 本机有 `timedatectl` 但无 systemd 总线，`synchronized` 无输出；以 `date -u` 与 `TZ=Asia/Shanghai date` 相差 8 h 作为时钟正确性证据 | 记录偏差，不阻断（runbook 原文允许记录） |
| D-3 | R-04 | 与 `rust-toolchain.toml` 比对 | 仓库**无** `rust-toolchain.toml`；记录 rustc/cargo 1.96.0 | runbook 原文「记录偏差；不阻断」 |
| D-4 | R-05 | `docker run --network none` | 无 docker；`sudo unshare -n` 被 seccomp 拒；改用 `unshare -rn` 并做 A0 自检（netns 内不可达） | runbook §3.1 R-05 失败分支 + T-17 §4.1 的 rootless 备选；**未放宽门** |
| D-5 | R-07/R-08/R-09 | `gh repo view / gh api ...` | `BLOCKED`；按 §5 用本地 `git init` + payload 静态校验（`jq` 断言 contexts/enforce_admins/force_push/deletions） | §5 明文允许；`BLOCKED` 不计 PASS |
| D-6 | R-14 | `cargo xtask yaml-keyorder --dir spec/examples/valid` | 入口不存在（无 workspace/xtask）；降级用 `spec/tools/validate_yaml_contract.py` 对 3 个 valid 示例逐文件（含 ORDER/键序断言）→ 3/3 PASS | 工具未就绪记 I-08；判据（键序）未变 |
| D-7 | R-19…R-23 | `./target/release/xfast` | 无该路径；改用 `tools/release/build_drill.sh linux` 产出的占位产物 `/tmp/t19/out/xfast` | §8「彩排可用占位产物，管线真实」；占位产物非手工构造（管线脚本产出），不适用 `injected-` 命名 |
| D-8 | R-31/R-32 | `gh workflow run` + `gh run download -D out/` | `BLOCKED`；改本地单平台构建 + UPX 5.0.2 | §5 降级；产物标注「彩排占位」 |
| D-9 | R-33 | `file out/xfast-slim-*` | 镜像无 `file(1)`；用 ELF 头解析（`ELF 64-bit LSB, e_type=3 DYN/PIE, machine=x86_64`）+ `ldd` = 「不是动态可执行文件」 | 判定等价（架构/静态性），偏差已记 I-11 |
| D-10 | R-34/R-35 | `codesign --verify` / `xattr -d` | `BLOCKED`（无 mac 产物、无 mac 主机） | 不降级、不跳过；记 B-3 |
| D-11 | R-39 | `sudo unshare -n` | `unshare -rn`（rootless）+ A0 自检 | 同 D-4 |
| D-12 | R-43 | 三平台全量 `assemble.sh` | 先按原样执行（exit 1，缺 win/mac/zip/RELEASE.md），再以 `--allow-partial` 组装可用子集，**仅为继续 R-45/R-46** | 不改变 G5 红判定；两次日志并列留档 |
| D-13 | R-52 | `gh release create --draft` | 直接执行被凭据阻塞（exit 4）；`publish_drill.sh --dry-run` 预演 | §5 明文；**未改用真实账号** |
| D-14 | R-56/R-57 | `gh release download` + `docker run --network none` | 无 release 可下载 → 用 `dist/` 复制到干净目录 `/tmp/t19/dl` 做 `sha256sum -c`；无 docker → `unshare -rn` 跑下载件 | 判 `BLOCKED`（真实下载）/`PASS`（等价本地复验），两者分开写，不混算 |
| D-15 | 执行顺序 | G6(20:30) → 发布(21:00) → 复验(21:30) | 首轮把 R-52…R-55 提前到 07:35:04（早于 G6 的 07:35:35），随后已按序重跑（07:35:49）。首轮日志 `0805/0806/0807/0808` 保留并在索引中标注为「早跑探针」 | 顺序偏差 31 s，属执行纪律问题 → I-14 |
| D-16 | 门禁报表 | T-17 §0.2 要求每门出 `artifacts/qg<N>/gate-report-<STAMP>.md` | 本次以 `evidence/gates-20261230.md` 七门汇总 + 56 份逐命令日志替代，未逐门生成 gate-report 文件 | 记偏差 I-15；正式日必须逐门出表 |

---

## 5. 逐阶段判定（R-01…R-58）与 runbook §7 记录表

判定口径：`PASS` = 期望达成且有证据；`PASS(降级)` = 期望以等价手段达成，偏差已记 §4.2；`FAIL` = 期望未达成；`BLOCKED` = 因外部能力缺失无法判定（**不计 PASS**）。W6 代判定处以「代」标注（I-01）。

### 5.1 预检 07:30（R-01…R-06）

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-01 | `PREFLIGHT: PASS`（含 upx-pin/org-access/runner-quota PASS） | **BLOCKED** | `evidence/0741-R01-preflight.log` | exit 3：12 PASS、3 UNVERIFIED；upx-pin-download 与 upx-installed 均 PASS（5.0.2） |
| R-02 | 4 行全 PASS 且含 upx 5.0.2 | **BLOCKED** | `evidence/0733-R02-preflight-grep.log` | 实得 2 行：`upx-pin-download PASS`、`runner-quota UNVERIFIED`；`org-access` 因无凭据未执行 |
| R-03 | 时钟同步 yes + UTC/本地差 8 h | **PASS(降级)** | `evidence/0733-R03-clock.log` | 2026-12-29 23:32:44 UTC / 2026-12-30 07:32:44 GMT+8；无 systemd 故 `synchronized` 不可读 |
| R-04 | 与 `rust-toolchain.toml` 一致 | **PASS(降级)** | `evidence/0733-R04-toolchain.log` | rustc 1.96.0 / cargo 1.96.0；仓库无 toolchain 文件（偏差） |
| R-05 | `docker run --network none ... echo ok` | **PASS(降级)** | `evidence/0733-R05-container-offline.log`、`0734-R05b-unshare-rn.log` | 无 docker；`unshare -rn` 可用，A0 自检「Network unreachable」 |
| R-06 | rate_limit ≥ 4000 | **BLOCKED** | `evidence/0733-R06-gh-ratelimit.log` | `GH_TOKEN` 未设置，exit 4 |

### 5.2 开工门 08:00（R-07…R-12）

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-07 | 私有仓库、默认 main | **BLOCKED** | `evidence/0736-R07-repo.log` | gh exit 4；§5 降级：本地仓库 `git init` + 基线 commit `7aa33d3` |
| R-08 | 分支保护 5 项 contexts | **BLOCKED** | `evidence/0737-R08-branch-protection.log` | `setup_protection.sh` exit 3；payload 静态校验通过（contexts/enforce_admins/force-push/deletions 全部合规） |
| R-09 | Actions 已启用 | **BLOCKED** | `evidence/0737-R09-actions-permission.log` | gh exit 4；本地两套 workflow 的 P0/P1/P2 阶段名与分支保护一致 |
| R-10 | 六方签名 6/6 | **PASS** | `evidence/0738-R10-six-party.log` | 6 行齐（PM/ARCH/CORE/MODEL/BUILD/QA），含签署时刻 |
| R-11 | 工作区干净或仅 evidence | **PASS(降级)** | `evidence/0738-R11-worktree.log` | 本地仓库 `status --porcelain` 为空；**同时暴露**无 `src/`、无根 `Cargo.toml` |
| R-12 | W6 宣布开始 + 基线 commit | **PASS(代)** | `evidence/0819-R12-baseline.log` | 基线 `7aa33d3`；W6 未在岗，由执行人代记（I-01） |

### 5.3 G0 契约冻结 10:00（R-13…R-18）→ **G0 = FAIL**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-13 | `15/15 contract examples behave as declared` | **PASS** | `evidence/0740-R13-contract-selfcheck.log` | 15/15，含 12 条 invalid 的「按声明理由被拒」 |
| R-14 | `keyorder: 3 files ok` | **PASS(降级)** | `evidence/0740-R14-keyorder.log` | 入口 `cargo xtask` 不存在（I-08）；参考校验器 3/3 PASS（含 ORDER 断言） |
| R-15 | C-1…C-4 均有 name/version/status/frozen_at | **PASS(附缺陷)** | `evidence/0741-R15-contract-metadata.log` | C-1/C-2 四字段齐（1.0.0 / 1.0.1）；C-4 有 `x-xfast-contract` 元数据行；C-3 为 md 表格（冻结版本 1.1.0 有，四元组未字段化）→ 记 G0 附属缺陷，不阻断 |
| R-16 | 指纹与 T-11 快照一致 | **PASS** | `evidence/0741-R16-fingerprints.log` | 5/5 `OK`（schema/rule-ir/xfd-header/agent-protocol/facts-v0） |
| R-17 | `dep-check: 0 violations` | **FAIL** | `evidence/0742-R17-dep-check.log` | exit 2「仓库尚无 Cargo.toml」；按 T-13，退出 2 **视为失败**，不得当 PASS |
| R-18 | W1 在 issue #1 贴 G0 结论 | **BLOCKED** | `evidence/0819-R18-g0-conclusion.log` | 无 issue 通道；结论仅落 evidence |

### 5.4 G1 冒烟 12:00（R-19…R-24）→ **G1 = FAIL**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-19 | `analyze --format yaml` 退出 0 | **PASS** | `evidence/0745-R19-smoke-analyze.log` | exit 0；输出为占位骨架（`findings: []`），`./target/release/xfast` 不存在 |
| R-20 | `stdout purity: ok` | **PASS** | `evidence/0745-R20-stdout-purity.log` | `P4 stdout purity: PASS` |
| R-21 | 契约校验 `valid` | **FAIL** | `evidence/0746-R21-schema-valid.log` | `SCHEMA summary: 'by_severity' is a required property`（占位实现未跟上 C-1 1.0.0，I-09） |
| R-22 | 两次哈希相同 | **PASS** | `evidence/0746-R22-determinism.log` | 两次 `aa1b85ef…`，`diff` 为空 |
| R-23 | 合法 JSON 且与 YAML 等价 | **FAIL** | `evidence/0746-R23-json-output.log` | `--format json` 被忽略，输出仍是 YAML，`json.load` 报错 |
| R-24 | W3 记录 `G1 PASS @ ts` | **FAIL（记录为 G1 红）** | 同上 | 记录结论 = G1 FAIL（代 W3 记录） |

### 5.5 G2 规则与模型冻结 14:00（R-25…R-30）→ **G2 = FAIL**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-25 | 生成 `model.xfd` 无 warning | **FAIL** | `evidence/0748-R25-modelgen.log` | `could not find Cargo.toml`（无 workspace，无 `xfast-modelgen`） |
| R-26 | `model ok: xfd-core-0.8.0 … nodes=<n>` | **FAIL** | `evidence/0748-R26-model-verify.log` | `model` 子命令不存在（usage exit 2），无 `.xfd` |
| R-27 | `12 rules: async 6 / bundle 4 / rerender 2` | **BLOCKED** | `evidence/0748-R27-rule-count.log` | `tools/ci/rule_count.py` 未交付（runbook §9.1 缺口 #2，I-07）；`rule-src/samples` 9 个文件**仅作旁证，未计 PASS** |
| R-28 | `6/6 pass` | **FAIL** | `evidence/0749-R28-golden.log` | `no golden fixtures found under --subset`（脚本不支持 `--subset`，且无 `expected.yaml`）→ I-06 |
| R-29 | ≥ 6 个 `- id:` 且 ID ⊆ 冻结集 | **FAIL** | `evidence/0749-R29-rule-ids.log` | 计数 0 |
| R-30 | `G2 PASS @ ts, model=<bytes>` | **FAIL** | `evidence/0749-R30-model-size.log` | 无模型产物可记账 |

### 5.6 G3 三平台出包 16:30（R-31…R-35）→ **G3 = FAIL**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-31 | CI 5 阶段全绿 | **BLOCKED** | `evidence/0751-R31-ci-workflow.log` | `gh workflow run` 需凭据；B-2 |
| R-32 | 三平台各 1 个非空可执行 | **FAIL**（1/3，2 平台 BLOCKED） | `evidence/0753-R32-R38-package-linux.log`、`0753-R32-missing-platforms.log`、`0752-R32b-windows-crossbuild.log` | Linux 172,876 B；Windows 交叉构建失败（`x86_64-w64-mingw32-gcc` not found）；macOS 无主机 |
| R-33 | `file` 显示正确架构 | **PASS(降级，仅 Linux)** | 同上 | `ELF 64-bit LSB, e_type=3 (PIE), machine=x86_64`；`ldd` = 不是动态可执行文件（静态）；Windows/mac 不可判 |
| R-34 | mac `codesign --verify` + `Signature=adhoc` | **BLOCKED** | `evidence/0753-R32-missing-platforms.log` | 无 mac 产物、无 `codesign`；B-3 |
| R-35 | 去隔离后可运行 | **BLOCKED** | 同上 | 无 `xattr`、无 mac 产物 |

### 5.7 G4 打包冻结 18:00（R-36…R-42）→ **G4 = FAIL**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-36 | 每条 `QG5 size gate: PASS` / `coldstart gate: PASS` | **PASS(仅 Linux)** | `evidence/0755-R36-R41-g4-measure.log` | size 0.16 MiB PASS；冷启动中位 19.2 ms PASS |
| R-37 | 逐平台 ≤ 8,388,608 B | **FAIL**（1/3 有读数） | `evidence/0755-R37-size-assert.log` | Linux 172,876 B PASS、压缩比 0.42、`size_band: ok`；win/mac 文件不存在 |
| R-38 | `upx --test` 0 error（Win/Linux） | **FAIL**（仅 Linux） | `evidence/0756-R38-upx-test.log` | Linux `[OK] Tested 1 file`；Windows 文件缺失 `Tested 0 files` |
| R-39 | netns 内 6 例全流程 | **FAIL（覆盖不足）/ PASS（机制）** | `evidence/0758-R39-offline-gate.log` | A0 PASS、A1/A2 PASS，但 fixture 覆盖 1/6；`sudo unshare -n` 不可用 → `unshare -rn` |
| R-40 | `P2 contract gate: PASS (6 cases)` | **FAIL** | `evidence/0757-R40-golden-g4.log` | `no golden fixtures found` |
| R-41 | 中位 < 250 ms（mac 150） | **PASS(仅 Linux)** | `evidence/0755-R36-R41-g4-measure.log` | 中位 19.2 ms（min/max 18.8/20.7，p90 20.7）；无 `drop_caches` 权限（0/7）→ 已如实记录 |
| R-42 | 三份 `budget-<ver>-<platform>.yaml` | **FAIL** | `evidence/0820-R42-budget-records.log`、`evidence/budget-0.8.0-beta.0-linux-x86_64.yaml` | 实得 1 份（Linux）；T-18 §6 格式齐（含 UPX 版本与压缩比） |

### 5.8 G5 合规物资 19:30（R-43…R-47、QG7）→ **G5 = FAIL**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-43 | `dist/` 含 7 类资产 | **FAIL** | `evidence/0800-R43-assemble.log`、`0800-R43b-assemble-partial.log` | 全量参数 → exit 1（缺 win/mac/zip/RELEASE.md）；`--allow-partial` 后产出 5 项（linux、sbom、NOTICES、licenses、SHA256SUMS） |
| R-44 | 7 项逐项 PASS | **FAIL** | `evidence/0801-R44-check-assets.log` | `missing windows.exe / windows.zip / macos-arm64`、`missing RELEASE.md`、SHA256SUMS 未覆盖 3 项 |
| R-45 | `sha256sum -c` 全 OK | **PASS（覆盖内）** | `evidence/0801-R45-sha256.log` | 3 个文件 `OK`；覆盖范围不全（缺 2 平台）已在 R-44 判红 |
| R-46 | SBOM `bomFormat == CycloneDX` | **PASS** | `evidence/0802-R46-sbom.log` | CycloneDX 1.5，1 component（部分组装） |
| R-47 | 5 段许可 + PSF | **FAIL** | `evidence/0802-R47-licenses.log` | `xfast licenses` 输出 `## ` 段数 **0**（期望 5）；`THIRD-PARTY-NOTICES.md` 含 PSF（6 处）；文件级 `check_licenses.sh` **PASS**（5 MIT + PSF = 6 份） |
| QG7 | `RELEASE.md` 八项 + 缺口 + 8 行 | **FAIL** | `evidence/0803-QG7-honesty.log` | 无当日 `RELEASE.md`（仅 `RELEASE.template.md`）；模板缺口关键词齐全；`--version` 含 `capacity: contract-preview` |

### 5.9 G6 go/no-go 20:30（R-48…R-51）→ **NO-GO**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-48 | 七门各有 PASS + 证据路径 | **PASS（表已生成）** | `evidence/0810-R48-gates-read.log`、`evidence/gates-20261230.md` | 表内 7 门均为 FAIL，证据路径逐条可点 |
| R-49 | 7 行全 PASS、无 `N/A` | **PASS（检查动作）→ 内容为红** | `evidence/0813-R49-gates-count.log` | PASS 门数 **0/7**；空值占位 **0**（未用 N/A 掩盖） |
| R-50 | 复核擦线标注 | **PASS** | `evidence/0811-R50-size-band.log` | Linux `size_band: ok`，距擦线下界 7,827,124 B，无需单列；另两平台无读数（已在 QG5 备注） |
| R-51 | W6 签发 GO / NO-GO | **NO-GO（W6 未签发 → 默认 NO-GO）** | `evidence/0811-R51-gonogo-decision.log` | 执行人记录 NO-GO 建议；W6 不在岗（I-01） |

### 5.10 发布 21:00（R-52…R-55）→ **BLOCKED**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-52 | 草稿含 7 资产 | **BLOCKED** | `evidence/0815-R52-release-create-rerun.log`（首轮 `0805-…`） | `gh release create` exit 4（无 `GH_TOKEN`）；`publish_drill.sh --dry-run` 完整打印 7 资产命令序列 |
| R-53 | `assets == 7` | **BLOCKED** | `evidence/0816-R53-R55-release-verify-rerun.log` | gh exit 4 |
| R-54 | 转公开 + 仓库转 public | **BLOCKED** | 同上 | gh exit 4（两条命令均被拦） |
| R-55 | `HTTP/2 200`（A1 ≤ 600 s） | **BLOCKED** | 同上 | release API **404**（release 从未创建）；`dist/` 本地只有 5 项，资产数为 5/7 |

### 5.11 复验与撤稿 21:30（R-56…R-58）→ **BLOCKED（真实）/ PASS（等价本地复验）**

| ID | 期望 | 判定 | 证据 | 说明 |
|---|---|---|---|---|
| R-56 | 下载后 `sha256sum -c` 全 OK | **BLOCKED（真实下载）/ PASS（等价）** | `evidence/0817-R56-R57-download-reverify.log` | 无 release→用 `dist/` 复制到 `/tmp/t19/dl`；3 文件 `OK` |
| R-57 | 容器内离线运行下载件 | **BLOCKED（docker）/ PASS（等价）** | 同上 | `unshare -rn` 内运行 `/tmp/t19/dl` 的 Linux 产物 → 退出 0 |
| R-58 | 撤稿 ≤ 5 min | **BLOCKED** | `evidence/0818-R58-retraction-drill.log` | 未创建真实 release；本地 tag 往返 240 ms（仅证明 tag 动作）；撤稿命令序列已静态预演；权限前提（repo admin）未满足（F-04 未关闭） |

### 5.12 runbook §7 记录表（填写结果）

| 阶段 | 计划时刻 | 实际开始 | 实际结束 | 偏差 | 结论（PASS/FAIL/BLOCKED） | 证据 | 记录人 |
|---|---|---|---|---|---|---|---|
| 预检 | 07:30 | 07:32:34 | 07:32:50 | +2 min | **BLOCKED**（局部 PASS：upx pin/工具链/离线载体） | `evidence/0741-R01-preflight.log` 等 6 份 | 构建发布 |
| 开工门 | 08:00 | 07:33:06 | 07:33:29 | −27 min（压缩） | **BLOCKED**（R-07/08/09；R-10/11/12 分别 PASS/降级/代记） | `evidence/0736-R07-repo.log` 等 6 份 | 构建发布（W6 代） |
| G0 | 10:00 | 07:33:37 | 07:33:40 | −146 min（压缩） | **FAIL**（R-17 exit 2；R-18 BLOCKED） | `evidence/0740…0742` 6 份 | 构建发布（W1 代） |
| G1 | 12:00 | 07:33:58 | 07:34:05 | −266 min（压缩） | **FAIL**（R-21、R-23 红） | `evidence/0745…0746` 5 份 | 构建发布（W3 代） |
| G2 | 14:00 | 07:34:05 | 07:34:05 | −386 min（压缩） | **FAIL**（R-25/26/28/29/30 红；R-27 BLOCKED） | `evidence/0748…0749` 6 份 | 构建发布（W2 代） |
| G3 | 16:30 | 07:34:10 | 07:34:26 | −536 min（压缩） | **FAIL**（1/3 平台；R-31/34/35 BLOCKED） | `evidence/0751…0753` 4 份 | 构建发布 |
| G4 | 18:00 | 07:34:33 | 07:34:40 | −686 min（压缩） | **FAIL**（R-37/38/40/42 红） | `evidence/0755…0758` 6 份 + 1 份 budget yaml | 构建发布 |
| G5 | 19:30 | 07:34:48 | 07:34:57 | −776 min（压缩） | **FAIL**（R-43/44/47、QG7 红） | `evidence/0800…0803` 6 份 | 构建发布 |
| G6 | 20:30 | 07:35:35 | 07:35:56 | −894 min（压缩） | **NO-GO**（0/7 门 PASS） | `evidence/gates-20261230.md` + `0810…0813` | 构建发布（W6 未签发） |
| 发布 | 21:00 | 07:35:49 | 07:35:50 | −805 min（压缩） | **BLOCKED**（凭据） | `evidence/0815-R52…0816-R55` | 构建发布 |
| 复验 | 21:30 | 07:35:50 | 07:35:56 | −834 min（压缩） | **BLOCKED**（真实）/PASS（等价本地） | `evidence/0817…0818` | 构建发布 |

> 复盘素材（T-23 输入）：本表 + `evidence/` 56 份权威日志（索引见 `T19-index-20261230.md`）+ §4 偏差表 + §6 问题单。失败分支的实际走向：**未走 D1/D2**（体积不是瓶颈）、**未走 alpha.0**（alpha 同样需要三平台资产与合规文档，当前红因不在"阈值"而在"实现缺失"）。

---

## 6. 问题单（owner / 时限 / 影响门禁）

| ID | 问题 | 证据 | 影响 | owner | 时限 | 处置建议 |
|---|---|---|---|---|---|---|
| **I-01** | W6 全程未在岗：go/no-go 未签发、§7 记录人由执行人代记、"失败即停"之后的"继续并记录"亦由执行人代行 | 本报告 §5.2/§5.9；`evidence/0811-R51-gonogo-decision.log` | G6 决策权（Q12） | 架构师（W6） | 12-30 12:00 前追认本次代记；正式日全程在岗 | 逐条追认或推翻；正式日 W6 必须现场签发 |
| **I-02** | GitHub 凭据缺失（`GH_TOKEN` 未注入；org `xfast-tools` 与 repo `xfast-rehearsal` 均 404） | `evidence/0733-R06…`、`0736-R07…`、`0816-R53-R55…` | R-07/08/09、R-31、R-52–R-55、R-58（B-1/B-2/B-4） | 构建发布 + PM | **12-31 12:00**（T-26 前） | 按 §5 升级：拿到 token 或书面接受"发布动作未彩排"；不得改用个人账号 |
| **I-03** | 三平台 runner 配额无法验证；本机无 mingw 链接器 → Windows 产物无法产出 | `evidence/0741-R01…`、`0752-R32b-windows-crossbuild.log` | G3/G4/G5（2/3 平台缺产物） | 构建发布 | 12-31 12:00（T-24） | 确认 runner 配额；或按 §5 降级为"双平台 + mac 本地构建"并取得 W6 批准 |
| **I-04** | macOS 无主机/runner → `codesign --verify`、`xattr`、Mach-O 产物均无法彩排 | `evidence/0753-R32-missing-platforms.log` | QG3-A3、R-34/R-35（B-3） | 构建发布 | 12-31 12:00 | 落实 mac runner；对应 F-01/F-06 仍未验证 |
| **I-05** | 产品 crate 未落 `src/`、无根 `Cargo.toml`（M0 开工门未到）→ G1–G5 只能验证"管线"，不能验证"产品" | `evidence/0738-R11-worktree.log`、`0742-R17-dep-check.log`、`0748-R25-modelgen.log` | QG1/QG2/QG3/QG5/QG6 的全部断言 | 架构师 + Rust 核心 | 按 M0 计划 2027-01-01 08:00；彩排侧影响需在 T-23 明确写入 | 正式日 18:00 前不得引用彩排的绿灯（F-13） |
| **I-06** | T-16 fixture 数据未交付：`tests/fixtures/` 只有 `react-mini/input`，无任何 `expected.yaml`/`expected.findings.json`，缺 5 个 fixture 目录 | `evidence/0749-R28-golden.log`、`0757-R40-golden-g4.log` | QG1（6 例）、QG2（recall/precision）、QG4（6 例） | 测试（W5）+ 架构师（T-16） | **12-31 12:00** | 交付 6 例 input + 两份期望文件并锁定；否则 G1/G2/G4 在正式日同样不可判定 |
| **I-07** | `tools/ci/rule_count.py` 未交付（runbook §9.1 缺口 #2 未关闭） | `evidence/0748-R27-rule-count.log` | R-27（G2） | 测试（W5） | 12-31 12:00 | 落库该脚本；本次按 §9.1 记 `BLOCKED`，未用人工数数代替 |
| **I-08** | `cargo xtask yaml-keyorder` 入口不存在（无 workspace/xtask） | `evidence/0740-R14-keyorder.log` | R-14 | Rust 核心 | 12-31 12:00 | 实现 xtask 或按 CR 修订 runbook 路径 |
| **I-09** | 占位产物与 C-1 冻结契约漂移：`summary.by_severity` 缺失、`--format json` 未实现、`licenses` 无全文段 | `evidence/0746-R21…`、`0746-R23…`、`0802-R47…` | G1/QG6 的彩排判红；也说明 drill 未随契约更新 | 构建发布（drill 维护） | 12-31 12:00 | 更新 `tools/drill` 以对齐 C-1 1.0.0（仅为让彩排能验证管线，不进 `src/`） |
| **I-10** | `preflight.sh` 的离线自检只试 `unshare -n`，未覆盖 rootless `unshare -rn`，在本沙箱误报 UNVERIFIED（实际可用） | `evidence/0741-R01-preflight.log`、`0734-R05b-unshare-rn.log` | 07:30 预检的"0 个待确认"要求（T-24） | 构建发布 | 12-31 12:00 | 自检加 `unshare -rn` 备选分支（不改任何门禁判据） |
| **I-11** | 镜像缺 `file(1)` 与 `docker`；R-33/R-57 只能用等价手段（ELF 头解析 / `unshare -rn`） | `evidence/0753-R32-R38-package-linux.log`、`0817-R56-R57…` | R-33/R-57 的取证方式 | 构建发布 | 12-31 12:00 | 正式日在标准镜像（含 `file`、`docker`）上执行，避免取证口径争议 |
| **I-12** | 无当日 `RELEASE.md`（仅 `RELEASE.template.md`）→ QG7 无法判定 | `evidence/0803-QG7-honesty.log`、`0801-R44-check-assets.log` | QG7、G5 资产门 | PM + 架构师（T-15/T-27） | 12-31 19:30 | 按模板生成当日 `RELEASE.md`（含 8 行范围表 + 缺口 + mac 去隔离） |
| **I-13** | runbook 路径与实际仓库不符：`./target/release/xfast`、`cargo run -p xfast-modelgen`、`tools/validate_yaml_contract.py`（实际在 `spec/tools/`）、`golden_all.sh --subset`（脚本无此参数） | 各步日志 | R-19/R-25/R-28 等 5 处 | 架构师 + 构建发布 | 12-31 前提 CR-010 | **当天不改 runbook**（遵守 §1 判据不变），走 CR 修订 |
| **I-14** | 发布段首轮在 G6 之前执行（07:35:04 vs 07:35:35），违反"G6 未签发不得发布"的顺序约束（已按序重跑） | `evidence/0805-…`（首轮）、`0815-…`（按序重跑） | 流程纪律 | 构建发布 | 即时 | 压缩执行时也必须守住"门 → 决策 → 发布"顺序；日志并列留档 |
| **I-15** | 未逐门生成 `artifacts/qg<N>/gate-report-<STAMP>.md`（T-17 §0.2 要求），以 `evidence/gates-20261230.md` 汇总替代 | 本报告 §4.2 D-16 | 门禁报表规范 | 测试（W5）+ 构建发布 | 12-31 12:00 | 正式日逐门出报表；本次差异需在 T-23 备案 |

---

## 7. go/no-go 模拟结论

| 项 | 结论 |
|---|---|
| 七门状态 | QG1 FAIL / QG2 FAIL / QG3 FAIL / QG4 FAIL / QG5 FAIL / QG6 FAIL / QG7 FAIL（0/7 PASS，0 个空值占位） |
| BLOCKED | **16 步**（B-1 建仓与保护、B-2 CI 实跑、B-3 mac 签名、B-4 发布/撤稿；另 R-18 issue 通道、R-27 工具未交付，及 R-56/R-57 的真实下载/容器段落），**未折算为 PASS** |
| 唯一降级路径（alpha.0） | **不适用**：alpha 同样要求三平台资产（或矩阵发布批准）、6 份合规声明与 `RELEASE.md`；当前红因是"实现与资产缺失"，不是"阈值超标"，降级不解决任何红项 |
| 矩阵发布（QG3 例外） | **不可用**：需 W6 书面批准 + `RELEASE.md` 显式标注；W6 未在岗且 `RELEASE.md` 不存在 |
| 签发 | **W6 未签发** → 按 runbook §3.9 默认 **NO-GO** |
| **模拟判定** | **NO-GO**：`v0.8.0-beta.0` 不具备发布条件；彩排本身也只证明了"管线可执行 + 门可判定"，未证明"产品达标" |

---

## 8. 彩排 vs 正式：未覆盖部分（必须显式承认）

| # | 未覆盖项 | 原因 | 正式日（12-31）需要什么 |
|---|---|---|---|
| U-1 | GitHub 建仓、分支保护、Actions 权限 | 无凭据（B-1） | 有效 `GH_TOKEN`（repo admin/org owner）；`apply_branch_protection.sh` 真跑一次 |
| U-2 | 三平台 CI 实跑（P0–P5） | 无凭据/无 runner（B-2） | runner 配额确认；`ci.yml` 真跑；macOS 排队时间实测（F-01） |
| U-3 | Windows 产物 + `upx --test` | 无 runner、无 mingw（I-03） | `windows-2022` runner 产出 `.exe` 并用 pinned UPX 压测 |
| U-4 | macOS 产物 + ad-hoc 签名 + 去隔离 | 无 mac 主机（B-3） | `macos-14` runner；`strip -x → codesign -s - --force --deep → codesign --verify --strict` 顺序验证（F-06） |
| U-5 | 真实产物的体积/冷启动 | 占位程序 0.17 MiB，不加载模型（F-13） | 真实 slim（预期 4–7 MiB）、`drop_caches` 权限、真机读数 |
| U-6 | Release 草稿 → 公开 → 下载 → 撤稿全链 | 无凭据（B-4） | token + 仓库；撤稿权限前提（F-04，repo admin）先解决 |
| U-7 | 干净机/真机下载复验 | 只有容器与 rootless netns（F-08） | 一台真机 + 一台 VM 并行；含 AV 误报观察 |
| U-8 | issue #1 协作回执、六方现场签名 | 无 issue 通道 | 仓库可用后补录，作为 G0/G1 的团队可见回执 |
| U-9 | 逐门 `artifacts/qg<N>/gate-report-<STAMP>.md` | 以汇总表替代（D-16/I-15） | 正式日按 T-17 §0.2 逐门出报表 |

---

## 9. 建议（均不改判据）

1. **12-31 12:00 前必须关闭**：I-02（凭据）、I-06（fixture 数据）、I-07（`rule_count.py`）、I-03/I-04（runner 与 mac）；否则 G1/G2/G4 在正式日仍不可判定，发布必然 NO-GO。
2. **彩排数据不得用于正式日的体积/启动结论**：占位产物的 172,876 B / 19.2 ms 只证明断言链路可用（F-13）。
3. **对 runbook 的修订走 CR（I-13）**：`./target/release/xfast`、`cargo run -p xfast-modelgen`、`tools/validate_yaml_contract.py` 路径、`golden_all.sh --subset` 参数，四处与仓库现状不符；当天不改，彩排按降级路径执行并留证。
4. **`preflight.sh` 增补 rootless 离线自检（I-10）**，避免 T-24 的"0 个待确认"被工具缺陷误伤。
5. **保持"BLOCKED ≠ PASS"的记账习惯**：本次 16 步 BLOCKED 全部单列，未出现在任何 PASS 计数里；这是本报告最需要被复核的部分（§5 的 BLOCKED 行 + §2 的表）。
6. **T-23 复盘输入**：本报告 §4（偏差）+ §5（逐条判定）+ §6（问题单）+ `evidence/gates-20261230.md`；`dress-rehearsal-findings.md` 的 F-01/F-04/F-06/F-08/F-13 在本日**均未被证明已关闭**（F-02 仍为已关闭）。

---

## 10. 证据索引

- 证据目录：`/home/user/xfast/evidence/`（当日 63 份日志，其中 56 份权威 + `gates-20261230.md` + 1 份 budget yaml）
- 索引与作废/替代关系：`/home/user/xfast/evidence/T19-index-20261230.md`
- 七门证据表：`/home/user/xfast/evidence/gates-20261230.md`
- 本报告（正本）：`/home/user/xfast/evidence/T19-rehearsal-report-20261230.md`
- 可交付副本：`[workspace]/T19-dress-rehearsal-report-20261230.md`、`[workspace]/T19-issues-20261230.md`、`[workspace]/T19-evidence/`（日志副本）

**声明**：本报告未修改 `spec/dress-rehearsal.md` 与任何判据文件；未写入 `src/`；未创建任何真实 Release；所有 `BLOCKED` 均按 runbook §5 标注且未计入 PASS。
