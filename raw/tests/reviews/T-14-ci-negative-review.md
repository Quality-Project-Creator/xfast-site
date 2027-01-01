# 评审记录：T-14 CI 阶段与负例规格（`spec/ci-stages.md`）

| 项 | 值 |
|---|---|
| 评审对象 | T-14 产出物：`spec/ci-stages.md`（P0–P5 + 每阶段 1 个故意失败用例） |
| 共审 | 构建发布（owner）+ 测试（QA，**负例是否真的会红**的判定方） |
| 评审时点 | 计划 2026-12-29 18:00（GMT+8） |
| 实际执行 | 2026-12-27，预评审；**正式评审待输入到场** |
| 结论 | **阻塞（BLOCKED）** — `spec/ci-stages.md` 未出现在工作区；本记录已给出负例的可复制复现手法与 10 项检查，输入到场后 45 分钟内可出结论 |
| 升级对象 | 上级 Agent → 构建发布（T-14 owner）；影响链 T-14 → T-17（QG 命令复用）→ T-20（分支保护演练）→ T-22 |

## 1. 输入到场状态

| 输入 | owner | 期望路径 | 到场 |
|---|---|---|---|
| CI 阶段与负例规格 | 构建发布（+测试） | `spec/ci-stages.md` | ❌ |
| 契约（P2 前置） | Rust 核心 / 架构师 | `spec/yaml-v1.schema.json`、`spec/rule-ir.schema.json` | ❌ |
| 契约冻结记录（P2 触发依据） | 架构师 | T-11 冻结记录 | ❌ |
| 门禁规格（复用命令） | 测试 | `spec/quality-gates.md` | ✅（本日产出） |

## 2. 评审依据

1. **T-14 验收标准**（任务板）："6 个阶段各有 1 个负例；负例的期望失败信息写明"。
2. **设计 §6.1**（P0–P5 阶段表）与 **§6.3**（main 保护：P0–P4 绿 + 1 reviewer）。
3. **§7.2 第 1 项**：PR 必须过 P0/P1/P2。
4. **§6.2**：golden 24 例首日跑 6 例；模型回归"任何指标下降 > 1% 即失败"；体积断言 standard ≤ 28 MB / slim ≤ 8 MB（beta.0 只验 slim）。
5. **§8.1 R7**：CI 不稳定时"失败重试上限 1 次"——负例不得靠重试变绿。

## 3. 负例复现手法（每个阶段一条，可在本地复现）

CI 侧的负例必须**真红一次并留档**，不接受"纸面负例"。以下是 QA 认可的复现手法（在临时分支上做，合并前丢弃）：

### N-P0 静态检查（`fmt` / `clippy -D warnings` / `cargo-deny`）

```bash
git switch -c neg/p0-static
printf '\nfn neg_unused() { let x = 1; }\n' >> src/lib.rs          # 未使用变量 + 无空格排版
cargo fmt --check;            echo "P0-fmt rc=$?"        # 期望非 0，输出含 "Diff in"
cargo clippy --all-targets -- -D warnings; echo "P0-clippy rc=$?"  # 期望非 0，输出含 "error: unused variable"
# 许可负例：在 deny.toml 的 allow 列表外放一个 GPL 依赖（或用 -A 覆盖配置指向已知 GPL crate）
cargo deny check licenses;    echo "P0-deny rc=$?"       # 期望非 0，输出含 "license not allowed"
```

期望失败信息（三条任一命中即可判定"负例有效"）：`Diff in` / `error: unused variable` / `license not allowed`。

### N-P1 单元/集成测试（3 OS）

```bash
git switch -c neg/p1-unit
cat >> src/lib.rs <<'RS'
#[cfg(test)]
mod neg_tests { #[test] fn always_fails() { assert_eq!(1, 2); } }
RS
cargo test --workspace; echo "P1 rc=$?"     # 期望非 0，输出含 "assertion `left == right` failed"
```

### N-P2 契约（golden 逐字节 + schema + 确定性）

```bash
git switch -c neg/p2-contract
# 手法 A：给 golden 期望改 1 字节（模拟"输出漂移"）
printf ' ' >> tests/fixtures/react-mini/expected.yaml
# 手法 B：连跑两次加一行时间戳（模拟非确定性）
sed -i 's/^schema_version: 1$/schema_version: 1 # $(date)/' /dev/null   # 仅示意，实际由实现侧注入
diff -u tests/fixtures/react-mini/expected.yaml \
        <(target/release/xfast analyze tests/fixtures/react-mini/input --deterministic); echo "P2-golden rc=$?"
python3 -m jsonschema -i /tmp/broken.json spec/yaml-v1.schema.json; echo "P2-schema rc=$?"
```

期望失败信息：`golden mismatch` / `1c1` 形式的 diff / `is not of type`。

### N-P3 模型回归（precision/recall/误改率）

```bash
git switch -c neg/p3-model
# 从 rule-src 里删掉一条会命中的规则（例如 react.async.parallel），重编译 .xfc/.xfd
target/release/xfast-modelgen corpus build --rules rule-src/ --out model.xfd
target/release/xfast-modelgen eval --fixtures tests/fixtures --out /tmp/eval.json
jq . /tmp/eval.json     # 期望 recall 相对 tests/model-baseline.json 下降 > 1%
```

期望失败信息：`recall dropped` / `metric regression > 1%`。**注意**：P3 只在改 `rule-src/` 或 `modelgen` 时触发（§6.1），负例需在该路径上制造改动。

### N-P4 离线（`unshare -n`）

```bash
git switch -c neg/p4-offline
# 在 analyze 启动路径注入一次真实的网络解析（3 行），证明"有网络依赖就会红"
```
```rust
// 临时补丁示意（不得进入 main）
let _ = std::net::ToSocketAddrs::to_socket_addrs(&("example.com", 80)); // 需要 use std::net::ToSocketAddrs
```
```bash
sudo unshare -n sh -c 'target/release/xfast analyze tests/fixtures/react-mini/input > /dev/null'
echo "P4 rc=$?"    # 期望非 0，stderr 含 "Network is unreachable" 或 "failed to lookup address"
```

期望失败信息：`Network is unreachable` / `failed to lookup address information`。

### N-P5 打包（`upx --test` + 体积预算）

```bash
git switch -c neg/p5-package
cp dist/xfast-slim-v0.8.0-beta.0-linux-x86_64 /tmp/big
dd if=/dev/zero bs=1M count=1 >> /tmp/big            # 制造超限
size=$(stat -c%s /tmp/big); echo "size=$size"
[ "$size" -le 8388608 ] || echo "P5 size gate rc=1（期望红）"
upx --test /tmp/big; echo "P5-upx rc=$?"             # 破坏 UPX 头后期望非 0
```

期望失败信息：`size gate: ... > 8388608` / `upx: ... is not packed`。

## 4. 检查项与判据（对 `spec/ci-stages.md` 本身）

| ID | 检查项 | 判据 | 不通过动作 |
|---|---|---|---|
| N1 | 阶段完整性 | P0–P5 六段齐全，每段含 `触发 / 命令 / 超时 / 失败判据` | 退回构建发布 |
| N2 | 每阶段恰好 1 个负例 | 6 个负例，无"多阶段共用一个负例" | 退回 |
| N3 | 负例有期望失败信息 | 每条给出**可 grep 的失败串**（非"应当失败"这类描述） | 退回 |
| N4 | 负例真红过 | 每个负例有 CI run 链接或本地日志（含 exit code） | 视为纸面负例，不通过 |
| N5 | 负例痕迹可回收 | 负例在 `neg/*` 分支，合并前删除；main 上无负例残留（`git log --all --oneline -- src | grep neg` 为空） | 不通过 |
| N6 | 无掩盖手段 | `grep -RnE 'continue-on-error|\\|\\| true|if: always\\(\\)' .github/workflows/` 无命中（除 release 上传步骤且已注明例外） | 不通过 |
| N7 | 门禁与分支保护对齐 | main 保护要求 P0/P1/P2（§7.2 第 1 项）；§6.3 要求的 P3/P4 亦在保护规则中 | 不通过 |
| N8 | 判据与 QG 规格一致 | P2 = QG1（golden/schema/确定性）、P3 阈值 = QG2（下降 >1% 即失败）、P4 = QG4（`unshare -n`）、P5 = QG5（8 MiB slim） | 不一致即退回（两套标准会让"CI 绿但门禁红"） |
| N9 | 耗时预算 | P0–P4 ≤ 12 min、P5 ≤ 10 min、总计 ≤ 22 min（§6.1） | 记风险并给优化项，不阻断 |
| N10 | 重试策略 | 失败重试 ≤ 1 次且留首败日志（R7）；负例不得因重试变绿 | 不通过 |

```bash
# N6 快速核查（在工作区根执行）
grep -RnE 'continue-on-error|\|\| true|if: always\(\)' .github/workflows/ || echo "N6 OK"
# N5 残留核查
git log --all --oneline --grep '^neg/' -- . || echo "N5 OK"
```

## 5. 阶段 ↔ 门禁映射（评审时逐行对账）

| 阶段 | 设计 §6.1 内容 | 对应当日门禁 | 复用命令来源 |
|---|---|---|---|
| P0 | `fmt --check`、`clippy -D warnings`、`cargo-deny` | 无（发布独立性要求） | T-13 `spec/dep-rules.md` + 本机 |
| P1 | 单测（3 OS） | QG1 的退出码/排序断言前置 | QG 规格 §1 |
| P2 | golden 逐字节、schema、确定性 | QG1 | QG 规格 §1.1 |
| P3 | fixture precision/recall/误改率，下降 >1% 失败 | QG2 | QG 规格 §2.1 |
| P4 | Linux `unshare -n` 全量 analyze | QG4 | QG 规格 §4.1 |
| P5 | 三平台 build + strip + UPX + `upx --test` + 体积 | QG3 + QG5 | QG 规格 §3.1 / §5.1 |

**风险提示**：若 T-14 的 CI 判据与 `spec/quality-gates.md` 出现两份标准（例如 CI 用 8,000,000 而门禁用 8,388,608），必须统一到门禁规格——**门禁不放宽，CI 也不得另立更松的标准**。

## 6. 结论与升级

- **结论：阻塞（BLOCKED）**。`spec/ci-stages.md` 未到场，N1–N10 无法判定。
- **升级**：请上级 Agent 通知构建发布在 **2026-12-29 18:00** 前提交，并在 12-30 T-20 演练中同时验证 N4（负例真红）与 N7（分支保护）。
- **复评触发**：`spec/ci-stages.md` 提交后，QA 45 分钟内完成 N1–N10 并签字；负例真红证据可延到 T-20（12-30 10:00）补齐，但 N1/N3/N6 必须当场过。

## 7. 签字

| 角色 | 结论 | 时点 |
|---|---|---|
| 测试（QA） | 阻塞：规格未到场；负例复现手法与 10 项检查已就绪 | 2026-12-27 |
| 构建发布（owner） | 待签 | |
| 架构师（放行） | 待签 | |
