# CI 阶段与负例规格（T-14）

| 项 | 值 |
|---|---|
| 任务 | T-14 CI 阶段与负例规格（构建发布 + 测试 联署） |
| 截止 | 2026-12-29 18:00（GMT+8） |
| 上游依据 | `design/Xfast-v0.8.0-beta-design.md` §6.1 / §6.2 / §7.3 / §7.4；契约 T-07～T-11 |
| 落地物 | `.github/workflows/ci.yml`（产品流水线）、`.github/workflows/drill-pr.yml`（D5 彩排）、`tools/ci/*` |
| 联署 | 测试：负例判据与 QG1–QG7 对齐（T-17 引用本文的 P0–P5 命令） |

**一句话**：每个阶段都必须“能被证伪”——若阶段删掉或门禁空转，必须有一个用例让它红。本文给出 P0–P5 的六个负例，以及它们的**期望失败输出原文**。

---

## 1. 不变量（改动本文前先看）

| # | 不变量 | 违反后果 |
|---|---|---|
| I1 | 阶段名即 GitHub check 名：`P0 static` / `P1 unit` / `P2 contract`；分支保护按这三个名字要求 | 保护规则失效，PR 可绕过门禁合并 |
| I2 | 门禁判据只允许来自设计 §6.1/§7.4；本文只给实现，不放宽阈值 | 触发 CR（§7.0.5），门禁判据不在本文件内调整 |
| I3 | 任何阶段失败必须打一行机器可解析的诊断（`P<n> <stage> gate: <reason>`） | 值班无法在 30 分钟内定位（G4 之后时间极贵） |
| I4 | 断言脚本失败即非 0 退出，**不允许**“打印警告后继续” | 空转门禁 |
| I5 | 负例永久留在 CI（`negatives` job），不允许“通过就删掉” | 无法证明门禁仍有牙齿 |

---

## 2. 阶段总表

| 阶段 | check 名 | 触发 | 平台 | 判据（硬） | 耗时预算 |
|---|---|---|---|---|---|
| P0 静态 | `P0 static` | 每 push / PR | ubuntu-22.04 | `fmt --check` 干净；`clippy -D warnings` 零告警；`cargo-deny` 无 GPL/无 RUSTSEC 命中 | ≤ 3 min |
| P1 单测 | `P1 unit` | 每 push / PR | ubuntu / windows / macos | 全部单测 + 集成测试通过；退出码契约 0/1/2/3 有测试 | ≤ 6 min |
| P2 契约 | `P2 contract` | 每 PR | ubuntu-22.04 | schema 校验通过；golden 6 例逐字节相同；同输入两次 + 并行度 1/8 输出相同 | ≤ 4 min |
| P3 模型回归 | `P3 model regression` | 每 PR 且改动 `rule-src/`、`modelgen/` | ubuntu-22.04 | recall/precision/false_patch_rate 相对基线下降 ≤ 1pp | ≤ 5 min |
| P4 离线 | `P4 offline` | 每 PR | ubuntu-22.04 | `unshare -n` 内全流程跑通；stdout 不含任何诊断 | ≤ 3 min |
| P5 打包 | `P5 package` | 每 PR（main 亦跑） | 三平台矩阵 | 三平台出产物；`upx --test` 通过（Win/Linux）；mac `codesign --verify` 通过；体积/冷启动门通过 | ≤ 10 min |
| N 负例闸 | `N negative cases` | 每 push / PR | ubuntu-22.04 | 六个负例全部按期望失败（见 §4） | ≤ 6 min |

矩阵与缓存：`ubuntu-22.04` / `windows-2022` / `macos-14`；`Swatinem/rust-cache` + `sccache`。
总预算：P0–P4 ≤ 12 min（并行后墙钟），P5 ≤ 10 min，合计 ≤ 22 min（§6.1）。超出 22 min 视为 RD1 触发，值班须在 G4 前上报 W6。

---

## 3. 逐阶段规格

### 3.1 P0 静态

```bash
cargo fmt --all -- --check
cargo clippy --workspace --all-targets -- -D warnings
cargo deny check          # license / advisory / bans，白名单见 §6.4
```

- 判据：三条命令全部退出 0。
- 失败诊断：`P0 static gate: fmt drift` / `clippy denied warning` / `cargo-deny: <advisory|license>`。
- 负例：**P0-static-unused-var** —— 在 `main` 内注入 `let unused_var = 42;`。
  - 期望失败原文：`error: unused variable: `unused_var``（clippy 把 rustc warning 升级为 error）
  - 反向证明：去掉注入后同命令退出 0。

### 3.2 P1 单测

```bash
cargo test --workspace --all-targets --locked
```

- 判据：全绿；含 §4.6 退出码 0/1/2/3 的断言（4 = 内部错误，5 = 能力不可用，见 T-17）。
- 失败诊断：`P1 unit gate: <n> test(s) failed`，并打印失败用例名。
- 负例：**P1-unit-injected-assert** —— 注入 `assert_eq!(1, 2, "injected negative case")`。
  - 期望失败原文：`assertion `left == right` failed: injected negative case` 与 `test result: FAILED`。

### 3.3 P2 契约

```bash
cargo run -p xfast-xtask -- schema check --schema spec/yaml-v1.schema.json --examples examples
bash tools/ci/golden_all.sh        # tests/fixtures/<case>/expected.yaml 逐字节比对
bash tools/ci/determinism.sh       # 同输入两次 + XFAST_PARALLEL=1/8
```

- 判据：schema 的 valid 全通过、invalid 全被拒；golden 6 例 `cmp` 相同；四份输出两两相同。
- 失败诊断：`P2 contract gate: golden mismatch: label=<case> expected=<path> actual=<path> (first diff: line <n>)`；`P2 determinism gate: output differs between runs: a1 vs <x>`。
- 负例：**P2-nondeterministic-output** —— `XFAST_FAULT=nondet` 让产物在 YAML 头部多输出一行含 PID 的注释。
  - 期望失败原文：`P2 contract gate: golden mismatch: label=injected-nondet ... (first diff: line 1)`
  - 附带正例：同一产物干净跑两次必须 `P2 contract gate: PASS (determinism-control)`，防止“门禁永远红”。

### 3.4 P3 模型回归

```bash
cargo run -p xfast-modelgen -- corpus build --check
cargo run -p xfast-xtask -- model measure --out tests/model-measured.json
python3 tools/ci/model_regress.py --baseline tests/model-baseline.json --measured tests/model-measured.json
```

- 判据：`recall` / `precision` / `false_patch_rate` 任一相对基线下降 > 1pp 即失败（`false_patch_rate` 上升 > 1pp 亦失败）；`suppression_count` 只记录不判。
- 失败诊断：`P3 model regression: react.recall dropped 4.00pp (0.8800 vs baseline 0.9200) > 1.00pp tolerance`。
- 负例：**P3-recall-drop** —— 用一份 `recall=0.88` 的 measured 对 `0.92` 基线跑门槛。
  - 期望失败原文同上；同时附 `recall=0.925` 的对照必须 PASS（证明不是“永远红”）。

### 3.5 P4 离线

```bash
sudo unshare -n -- bash -c '
  timeout 3 bash -c "exec 3<>/dev/tcp/1.1.1.1/443" && exit 1   # 命名空间内必须无出网
  ./target/debug/xfast analyze tests/fixtures/react-mini --format yaml > /tmp/ns.yaml
  ./target/debug/xfast analyze tests/fixtures/react-mini --format json > /tmp/ns.json'
python3 tools/ci/stdout_purity.py /tmp/ns.yaml
```

- 判据：命名空间内两条格式都跑通；stdout 无 ANSI、无 `warning/error/progress` 行、只有一个 YAML document。
- 失败诊断：`P4 offline gate: namespace still has egress` / `P4 stdout purity: <problem>`。
- 负例：**P4-egress-reachable** —— 不加 `unshare -n`，直接跑会联网的产物（`XFAST_FAULT=network`）。
  - 期望失败原文：`P4 offline violation: outbound connection succeeded to 1.1.1.1:443`
  - 说明：**该负例只能在有出网的环境判定**。无出网的沙箱返回 `ENV-BLOCKED`（非 OK、非 FAILED），必须在 `ubuntu-22.04` runner 复跑取得 OK。

### 3.6 P5 打包

```bash
cargo build --release --locked --target <target> --no-default-features --features slim
strip <bin>                                   # mac 用 strip -x，保留 ad-hoc 签名
upx --best --lzma <bin> && upx --test <bin>   # 仅 Win/Linux
codesign --verify --strict --verbose=2 <bin>  # 仅 mac
python3 tools/release/size_assert.py --file <bin> --limit-mib 8
python3 tools/release/coldstart.py --bin <bin> --args "analyze tests/fixtures/react-mini" --runs 7 --limit-ms <250|150>
<bin> analyze tests/fixtures/react-mini      # 平台自跑冒烟（QG3）
```

- 判据：三平台各有产物；`upx --test` 通过；mac `codesign --verify` 通过；slim ≤ 8 MiB（8,388,608 B，口径见 `spec/budget-assertions.md` §1）；冷启动中位数 ≤ 250 ms（Win/Linux）/ ≤ 150 ms（macOS）。
- 失败诊断：`QG5 size gate: <label> <mib> MiB (<mb> MB) > 8 MiB limit` / `QG5 coldstart gate: <label> median <ms> ms > <limit> ms limit` / `upx: <file>: Exception: compressed data violation`。
- 负例（两条，同一阶段两种失败面）：
  1. **P5-oversize**：`truncate -s +9000000` 把产物撑到 9.41 MB → 期望 `QG5 size gate: injected-oversize 8.97 MiB (9.41 MB) > 8 MiB limit`。
  2. **P5-upx-corrupt**：`dd` 篡改 UPX 压缩数据 → 期望 `upx: ... Exception: compressed data violation`（`upx --test` 退出非 0）。

---

## 4. 负例矩阵（T-14 验收核心）

| # | 阶段 | 负例 id | 变异方式 | 期望失败原文（正则） | 若门禁空转的表现 |
|---|---|---|---|---|---|
| 1 | P0 | `P0-static-unused-var` | 注入未使用变量 | `error: unused variable: \`unused_var\`` | 打印 OK 仍绿 → 负例闸红 |
| 2 | P1 | `P1-unit-injected-assert` | 注入必失败断言 | `test result: FAILED` | 测试全绿 → 负例闸红 |
| 3 | P2 | `P2-nondeterministic-output` | 输出掺入 PID | `P2 contract gate: golden mismatch` | diff 为空 → 负例闸红 |
| 4 | P3 | `P3-recall-drop` | recall −4pp | `P3 model regression: react\.recall dropped` | 仍判 PASS → 负例闸红 |
| 5 | P4 | `P4-egress-reachable` | 去掉网络隔离后联网 | `P4 offline violation: outbound connection succeeded` | 联网仍判通过 → 负例闸红 |
| 6 | P5 | `P5-oversize` + `P5-upx-corrupt` | 撑大 / 篡改 | `QG5 size gate: .* > 8 MiB limit` / `compressed data violation` | 超限仍通过 → 负例闸红 |

总闸实现：`tools/ci/run_negatives.sh`，逐例判三种结局——`OK`（按期望失败）/ `FAILED`（门禁空转）/ `ENV-BLOCKED`（环境无法判定，仅 P4 可能，CI 上必须为 OK）。任一 `FAILED` 或（CI 中）`ENV-BLOCKED` ⇒ 整个 job 红。日志固定落 `evidence/ci-negatives.log` 并作为 artifact 上传。

---

## 5. 与发布日门禁的映射（§7.3）

| 时刻 | 当日门 | 依赖的 CI 阶段 | 说明 |
|---|---|---|---|
| 10:00 | G0 契约冻结 | P2（绿）+ 4 份 schema | 之后只增字段不改语义 |
| 12:00 | G1 冒烟 | P1 + 平台冒烟命令 | 允许 0 findings，但 YAML 必须合法 |
| 14:00 | G2 规则与模型冻结 | P3 | 12 条命中 6 个 fixture |
| 16:30 | G3 三平台出包 | P5（不跑体积门） | 先证明“出得来” |
| 18:00 | G4 打包冻结 | P5 全量（UPX + 体积 + 离线 + golden 6） | 超限按 §7.4 唯一路径处理 |
| 20:30 | G6 go/no-go | P0–P5 全绿 + QG1–QG7 | 架构师唯一签发 |

---

## 6. 本次演练的验证结果（可复算）

命令：`bash tools/ci/run_negatives.sh`（本地，UPX 5.0.2，rustc 1.96.0）

| 负例 | 结果 | 证据 |
|---|---|---|
| P0 | OK | `evidence/ci-negatives.log` |
| P1 | OK | 同上 |
| P2 | OK（含 determinism 正例 PASS） | 同上 |
| P3 | OK（含容差内对照 PASS） | 同上 |
| P4 | **ENV-BLOCKED**：沙箱无出网且 `unshare -n` 不允许（`Operation not permitted`），无法证明门禁有牙齿 | 同上 + `evidence/T24-preflight.log` |
| P5 | OK（体积门 + UPX 完整性两条） | 同上 |

结论：**6 个负例中 5 个已在本地取得 OK，P4 必须在 `ubuntu-22.04` runner 复跑取得 OK 后才算 T-14 关闭**。这一条已列入 T-24 预检与 D5 彩排的必过项，不允许降级。

---

## 7. 边界与外部依赖

| 项 | 现状 | 影响 | 去向 |
|---|---|---|---|
| `tools/ci/golden_all.sh` 依赖 T-16 fixture | 仅有 `tests/fixtures/react-mini/input` 占位 | P2 在 12-29 18:00 前只能跑自比（自 golden），不是真 golden | T-16 交付后替换 |
| schema 校验命令属 T-17/T-07 | `xfast-xtask schema check` 尚未实现 | P2 第一条命令现在为红（预期） | T-11 冻结后实现 |
| P3 依赖 `xfast-xtask model measure` | 未实现 | P3 只在 M0 之后可运行；负例已用 JSON 夹具先行验证判定逻辑 | M0 W2 |
| runner 配额（三平台） | **未验证**：无 GitHub 凭据，`gh auth status` 为空 | P1/P5 矩阵无法在本机演练 | 阻塞项，见 T-24 与上报 |
| 依赖方向硬规则（T-13） | `spec/dep-rules.md` 已交付（12-28） | 可追加为一个 P0 step（`tools/ci/dep_rules.sh` 待实现），不阻塞 T-14 | 架构师 + Rust 核心 |
| UPX pin 版本 | **已由 CR-006 / ADR-013 关闭**：pin = **5.0.2**（linux sha256 `ddc26540…`、win `1cff6d6e…`），T-19 v1.0 已同步（R-07/R-08 改为 `preflight.sh` pin 表）| 无冲突；改回 4.2.4 须新开 CR | 已闭合（12-27，构建发布联署 CR-006） |
| 体积阈值字节口径 | 已与 T-17 §5.1 对齐为 8 MiB = 8,388,608 B | 无冲突（本文早期十进制口径已废止） | 已闭合 |
