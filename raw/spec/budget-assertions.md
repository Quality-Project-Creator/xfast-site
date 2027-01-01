# 体积与启动断言规格（T-18）

| 项 | 值 |
|---|---|
| 任务 | T-18 体积与启动断言规格（构建发布） |
| 截止 | 2026-12-29 20:00（GMT+8） |
| 上游依据 | 设计 §2.3（体积/启动验收）、§4.1（UPX 与模型冲突）、§6.2（体积预算）、§7.4 QG5、§7.3 G4 |
| 落地物 | 本文 + `tools/release/size_assert.py` + `tools/release/coldstart.py` + `tools/release/measure_all.sh` |
| 被谁引用 | T-14 的 P5、T-17 的 QG5、T-19 的 18:00/21:30 两步、T-21 的读数、T-24 的预检 |

---

## 1. 阈值（唯一定义）

| 断言 | 阈值 | 适用版本 | 出处 |
|---|---|---|---|
| slim 单产物体积 | **≤ 8 MiB（8,388,608 B）** | beta.0 起 | §7.4 QG5；字节口径与 T-17 `spec/quality-gates.md` §5 一致 |
| standard 单产物体积 | ≤ 28 MiB（29,360,128 B） | beta.2 起 | §2.3 / §6.2 |
| 冷启动中位数（Win / Linux） | **≤ 250 ms** | beta.0 起 | §2.3 |
| 冷启动中位数（macOS） | ≤ 150 ms | beta.0 起 | §2.3 |

**单位口径（跨角色已对齐）**：门禁中的 1 MB 一律按 **1 MiB = 1,048,576 字节** 解释，8 MB = 8,388,608 B。依据：T-17（门禁判据 owner）`spec/quality-gates.md` §5.1 明确 `LIMIT=8388608`。本文早期草案曾按十进制（8,000,000）实现，**已废止**；断言输出同时给出十进制 MB 仅用于人工对照。

> **歧义已由 CR-007 关闭**（2026-12-27，测试联署）：设计 §2.3/§7.4 的“≤ 8 MB”按 **1 MiB = 1,048,576 B** 解释，
> 即 slim 门禁 = **8,388,608 B**，T-17 §5.1 与本文件两侧已同步，不再保留“是否取 8,000,000”的待决项。
> 该口径为最终口径：任何再改（含改回 10⁶）都必须新开 CR 并同时改两处，否则 CI 与 G4 报告会互相打架。
> `size_assert.py --json` 输出的 `size_band` 仅为**观测带**（不参与判定），用于 18:00 G4 记录趋势，判据仍只看 `status`。

**判定对象**：`dist/` 里**将要上传的那个文件**（已 strip、已 UPX、已签名），不测 debug 构建、不测中间产物。`.zip` 备用包单独记录、不入门禁（它是 compress 后的容器，语义不同）。

## 2. 体积测量法

```bash
# 单产物（跨平台等价写法）
stat -c %s <bin>            # Linux
stat -f %z <bin>            # macOS
(Get-Item <bin>).Length     # Windows PowerShell

# 统一入口（CI 与本地同一份实现）
python3 tools/release/size_assert.py --file <bin> --limit-mib 8 --label xfast-slim-v0.8.0-beta.0-linux-x86_64
# 有未压缩产物时加 --raw <file>：同时断言 UPX 后 ≤ 原始 80%（T-17 QG5-A3）
```

要求：

| # | 要求 | 理由 |
|---|---|---|
| M1 | 必须记录 **UPX 前 / UPX 后**两个数以及压缩比，并用 `--raw` 断言 ≤ 0.80 | 判断“UPX 是否真作用于该产物”（T-17 QG5-A3）；mac 无 UPX 时注明 `n/a` |
| M2 | UPX 版本与参数固定（`5.0.2`，`--best --lzma`），版本进断言日志 | 压缩比随版本变化，换版本必须走 CR 并重刷基线 |
| M3 | 断言输出必须含 `artifact / bytes / size(MB) / limit` 四行，失败另附一行 `QG5 size gate: ...` | 值班可直接贴进 18:00 的 G4 记录 |
| M4 | 同一产物连续断言两次结果必须相同（文件大小是确定量） | 排除“脚本读错文件”这类假绿 |
| M5 | 体积读数写进发布记录（`spec/drills/T-21-*.md` 的读数表），随 Release 留存 | 21:30 复验要与 18:00 对得上 |

## 3. 冷启动测法

**定义**：进程 spawn 到 **stdout 首行**出现的墙钟时间。含 UPX 自解压、模型加载、YAML 首行渲染；不含 shell 启动与磁盘下载。

```bash
python3 tools/release/coldstart.py \
  --bin <bin> \
  --args "analyze tests/fixtures/react-mini" \
  --runs 7 --limit-ms 250 [--drop-caches]
```

| # | 要求 | 理由 |
|---|---|---|
| S1 | **≥ 5 次**，默认 7 次，取**中位数**；同时打印 min/max/p90 | 设计 §2.3 明写“≥5 次取中位”；中位数抗单次抖动 |
| S2 | 每次运行前 `sync`+`drop_caches`（Linux 需 sudo；Win/mac 退化为 `sync`/无），无权限时在日志里写明 `drop_caches: n/N` | 不伪装“冷” |
| S3 | 被测对象是**发布态产物**（UPX 后），不是 `cargo run` | UPX 解压开销必须计入（§4.1 明写 ~100 ms） |
| S4 | 主指标用 `analyze tests/fixtures/react-mini`；`--version` 只作辅助读数 | `--version` 可能不加载模型，会低估 |
| S5 | 平台阈值分开（250 / 150 ms），不允许拿一个数跨平台比 | §2.3 |
| S6 | 失败判定只看中位数；p90 超 1.25× 阈值时报警但不判红，记入 T-23 复盘 | 避免 CI 抖动误杀 |

**测量噪声声明**：CI runner 与开发机、云沙箱的 CPU/IO 差异可达 2–3 倍。本文的断言用于**同机回归**，不用于跨机比较；对外宣称的性能数字必须来自 §2.3 规定的 2C4G SATA SSD 真机（beta.1 交付，beta.0 不做真机认证，见 §7.2“当天砍掉”）。

## 4. 断言挂载点

| 位置 | 时机 | 命令 | 失败动作 |
|---|---|---|---|
| CI `P5 package` | 每 PR | size_assert + coldstart（见 `spec/ci-stages.md` §3.6） | 该 PR 红，不合入 |
| G4 打包冻结 | 01-01 18:00 | `tools/release/measure_all.sh --dist dist` | 走 §5 降级，不砍契约 |
| G5 资产门 | 19:30 | `check_assets.sh`（内含体积门） | 缺项即不发 |
| 21:30 复验 | 发布后 | 从 Release 下载三产物，重跑 `measure_all.sh` | 与 18:00 读数不一致 ⇒ 5 分钟内撤 Release（§7.3） |

## 5. 超限降级路径（与 §7.4 G4 唯一路径一致，不得自创）

| 顺序 | 触发 | 动作 | 审批 |
|---|---|---|---|
| D1 | slim > 8 MiB **但** 契约与 golden 全绿 | 先砍**模型/规则子集**（如 12 条 → 8 条，节点数下调），**不砍契约** | 架构师当场 |
| D2 | D1 后仍超限 | **关 UPX，改 strip**，并按 Q11 出未压缩 `.zip` 为主下载；Release 显式标注“未 UPX，体积较大” | 须 **W6 批准** |
| D3 | 冷启动中位数 > 阈值 | 先确认是否为 UPX 解压开销（对比未 UPX 产物）；必要时 D2；分块惰性解压属 beta.1 优化项，**当日不实现**（§4.1） | 架构师 |
| D4 | 仍不可达标 | 转 `v0.8.0-alpha.0`（同日同仓库），标题写 contract + skeleton preview | 架构师（唯一签发人，Q12） |

红线上限：**不允许**放宽 8 MiB / 250 ms 阈值来换发布（§7.0.5：门禁判据放宽不允许）。

## 6. 记录格式（随 Release 留档）

```yaml
# evidence/budget-<version>-<platform>.yaml
artifact: xfast-slim-v0.8.0-beta.0-linux-x86_64
size:
  bytes_pre_upx: 0
  bytes_post_upx: 0
  mb: 0.00
  limit_mib: 8
  status: pass
  upx: { version: "5.0.2", flags: "--best --lzma" }
coldstart:
  argv: [analyze, tests/fixtures/react-mini]
  runs: 7
  drop_caches: 0/7
  samples_ms: []
  median_ms: 0.0
  p90_ms: 0.0
  limit_ms: 250
  status: pass
measured_at: 2027-01-01T18:00:00+08:00
measured_by: build
```

## 7. 本地演练读数（方法验证，**不可外推**）

| 产物 | UPX 前 | UPX 后 | 压缩比 | 冷启动中位 | 结论 |
|---|---|---|---|---|---|
| `xfast-slim-v0.8.0-beta.0-linux-x86_64`（演练占位） | 416,824 B | 175,036 B | 41.99% | 11.5 ms（7 次，无 drop_caches 权限） | 断言链路通；**数值不代表真实产物**（占位程序不加载 2 MB 模型） |

证据：`evidence/T21-upx-and-size.log`、`evidence/T21-coldstart.log`。

**已知偏差**：① 占位程序体积仅 ~0.4 MB，真实 slim 产物 4–7 MB，UPX 后解压耗时随体积上升；② 沙箱无 `drop_caches` 权限且与 CI runner 机型不同；③ 真实读数须在 18:00 G4 用三平台正式产物重取。

## 8. 待办与依赖

| 项 | owner | 截止 |
|---|---|---|
| `measure_all.sh` 在三平台落同一份读数表（`--dist` 批量） | 构建发布 | 12-30 彩排 |
| `tests/model-baseline.json` 与节点数记录（体积构成对账） | 模型 | 12-29 20:00 |
| 真机 2C4G 基线（仅 beta.1） | 构建发布 | beta.1 |
