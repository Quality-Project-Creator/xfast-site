# CR-007 / QG5 体积读数口径 — 测试联署与复核记录

| 项 | 值 |
|---|---|
| 对象 | `CR-007`（QG5 体积单位）、`design/adr-013-toolchain-pin-and-size-unit.md` D-2、`spec/quality-gates.md` §5 |
| 联署角色 | 测试（QA，QG5 判据与读数 owner） |
| 时点 | 2026-12-27（GMT+8） |
| 复核入口 | `python3 tools/release/size_assert.py --file <bin> --limit-mib 8`（T-19 v1.0 R-37 同一条命令） |
| 结论 | **同意联署**：8 MiB = **8,388,608 B**；擦线区间 (8,000,000, 8,388,608] 标 `size_band: decafail_margin`、G6 单列、W6 表态。判据数值本身未变，属口径澄清 |

## 1. 联署声明

1. **同意** ADR-013 D-2 的裁定：门禁 `1 MB ≡ 1 MiB = 1,048,576 B`，slim 上限 **8,388,608 B**，此数值不再变。
2. **同意**"这不是放宽"的定性：设计 §7.4 只写"≤ 8 MB"，从未定义 10⁶ 还是 2²⁰，因此不存在被放宽的既有判据；且裁定方向与已落地的 T-14 §3.6、T-15 §8、T-17 §5、`size_assert.py` 一致。
3. **附加约束（QA 要求，已写入 QG5-A7）**：擦线产物**仍判通过**，但必须同时满足三件事——`size.log` 标注 `size_band: decafail_margin`、G6 go/no-go 材料单列一行、**W6 表态留痕**（发 / 砍子集 / alpha）。三件缺一即视为门禁未完成，20:30 不得进 go/no-go。理由：这不是技术门禁问题，而是"没人知道我们差点超限"的交付风险。
4. **同意** UPX pin = 5.0.2（D-1，构建侧决策）；该 pin 影响压缩比进而影响 QG5 读数，故体积数据只可与 5.0.2 读数比较，彩排与正式发布之间禁止换 pin。

## 2. 读数口径（QG5 执行口径表）

| 项 | 值 | 说明 |
|---|---|---|
| 门禁阈值 | **8,388,608 B** | 8 × 1,048,576；`size_assert.py --limit-mib 8` 的唯一判定值 |
| 十进制对照 | 8.39 MB | 仅用于人工阅读，**不参与判定** |
| 通过 | `size ≤ 8,388,608` | `size_assert.py` 返回 0，`status: pass` |
| 擦线 | `8,000,000 < size ≤ 8,388,608` | **通过**，但标 `decafail_margin` + G6 单列 + W6 表态（QG5-A7） |
| 超限 | `size > 8,388,608` | 返回 1，按 §5.3 砍模型/规则子集，不砍契约 |
| 日志格式 | `QG5 size gate: <label> <mib> MiB (<mb> MB)` | MiB 与 MB 同时打印，避免读者把 8.38 MiB 误读为超限 |
| 判定 owner | 测试执行、W6 放行 | 擦线项的表态权在 W6，不在 QA |

## 3. 复核执行（可复制）

### 3.1 边界四例（`size_assert.py --limit-mib 8`）

```bash
cd /tmp && mkdir -p qg5check && cd qg5check
python3 - <<'PY'
for name, size in [("exact8388608", 8388608), ("over8388609", 8388609),
                   ("band8100000", 8100000), ("under7999999", 7999999)]:
    open(name, "wb").truncate(size)
PY
for f in exact8388608 over8388609 band8100000 under7999999; do
  python3 /home/user/xfast/tools/release/size_assert.py --file "$f" --limit-mib 8 --label "$f"; echo "rc=$?"
done
```

实测结果：

| 样例 | 字节 | 判定 | 输出要点 |
|---|---|---|---|
| `exact8388608` | 8,388,608 | **PASS**（rc=0） | `limit : 8 MiB (8388608 bytes)`，`QG5 size gate: PASS` |
| `over8388609` | 8,388,609 | **FAIL**（rc=1） | `QG5 size gate: over8388609 8.00 MiB (8.39 MB) > 8 MiB limit` |
| `band8100000` | 8,100,000 | PASS（rc=0） | `7.72 MiB (8.10 MB)` —— 落在擦线区间，需 QG5-A7 标注 |
| `under7999999` | 7,999,999 | PASS（rc=0） | `7.63 MiB (8.00 MB)`，不属擦线 |

> 关键点：`8,388,609` 精确失败、`8,388,608` 精确通过，说明判定值是 2²⁰ 而非 10⁶；同时可见十进制对照列会把 8.39 MiB 显示成 8.39 MB——这正是 ADR 要求双单位打印的原因。

### 3.2 QG5 全流程（§5.1 命令块，含 band 标注与 ACTION）

用一个临时 `$ART/qg5` 目录模拟三平台产物（linux 8,100,000 / mac 5,000,000 / win 8,388,608），执行 §5.1 中"体积 + band"段：

```bash
# 略去文件构造；执行的是 quality-gates.md §5.1 的原样代码（ART 指向临时目录）
bash /tmp/qg5_sim.sh
```

实测输出（`size.log` 摘要）：

```
{"artifact":"xfast-slim-...-linux-x86_64","bytes":8100000,"mib":7.72,"mb":8.10,"limit_mib":8.0,"status":"pass"}
QG5 size gate: PASS
size_band: decafail_margin xfast-slim-...-linux-x86_64 8100000B ∈ (8000000, 8388608]
{"artifact":"xfast-slim-...-macos-arm64","bytes":5000000,...,"status":"pass"}
size_band: ok xfast-slim-...-macos-arm64 5000000B
{"artifact":"xfast-slim-...-windows-x86_64.exe","bytes":8388608,"mib":8.00,"mb":8.39,"limit_mib":8.0,"status":"pass"}
size_band: decafail_margin xfast-slim-...-windows-x86_64.exe 8388608B ∈ (8000000, 8388608]
ACTION: 存在擦线产物 → 写入 G6 go/no-go 材料单列行，W6 必须表态（发 / 砍子集 / alpha）
```

结论：边界值恰好落在 8,388,608 时**通过但被标为擦线**（符合 ADR"仍算通过、必须显式标注"的要求）；ACTION 行会自动出现在日志里，构成 W6 表态的触发凭据。

## 4. 本次改动清单

| 文件 | 改动 |
|---|---|
| `spec/quality-gates.md` §5 | 新增"读数口径（ADR-013 D-2 / CR-007）"段：8,388,608 B、双单位打印、擦线区间三件义务；§5.1 改为 `size_assert.py --limit-mib 8` 权威入口 + `stat` 独立复核 + band 判定 + ACTION 提示；UPX 压缩比断言改为同时接受 `*.raw` / `*.unstripped` |
| `spec/quality-gates.md` §5.2 | QG5-A1 明确"`size_assert.py --limit-mib 8` 逐平台 `status: pass`"；新增 **QG5-A7**（擦线标注 + G6 单列 + W6 表态） |
| `spec/quality-gates.md` §5.3 | 新增擦线处理条；"禁止"清单由"读成 8,000,000"改为"读成 > 8,388,608 B"与"擦线不标注" |
| `spec/quality-gates.md` §10 / §11 | 禁止放宽表同步两行；S2（8 MB 字节解释）标记**已关闭** |
| `spec/quality-gates.md` 头部 | 依据补 ADR-013 / CR-006/007；状态改为"CR-007 已联署" |
| `design/cr-log.md` CR-007 | 审批/联署列：**测试已联署（12-27）** |

## 5. ADR-013 §3 一致性检查（QA 复核）

| 检查 | 期望 | 实测 | 判定 |
|---|---|---|---|
| `grep -rn '4\.2\.4' spec/ docs/` | 仅修订史/被取代记录 | `ci-stages.md:188`（记录"runbook v0.2 曾写 4.2.4"）、`dress-rehearsal.md:17`（修订史）、`dress-rehearsal-findings.md:31`（F-02 历史）、`preflight-checklist.md:26`（备注）、`docs/D0-status-summary.md:45`（风险条目） | ✅ 实现与 runbook 中为 0 处 |
| `grep -rn '8,000,000\|8000000' spec/` | 仅出现在 ADR 方案 B 与擦线定义 | `budget-assertions.md:22/24`（历史口径与歧义登记）、`dress-rehearsal.md:137/187`（擦线定义）、`quality-gates.md` §5（擦线定义与 `BAND_LO`） | ✅ 无"十进制当门禁"的残留 |
| `size_assert.py --limit-mib 8` 判定值 | 8,388,608 B | `limit : 8 MiB (8388608 bytes)`；8,388,608 通过 / 8,388,609 失败 | ✅ |
| `preflight.sh` UPX pin | 5.0.2 + 双平台 sha256 | `tools/preflight/preflight.sh:7-8`：`UPX_PIN="5.0.2"` + linux sha256；`.github/workflows/ci.yml:21` `UPX_VERSION: "5.0.2"` | ✅ |
| QG5 判据本身 | 未改动（≤ 8 MiB / 250 ms / 150 ms） | §5.2 判据条数 6 → 7（新增 A7 为**记录义务**，不改变通过与否）；A1 阈值未变 | ✅（A7 不是新增失败判据，见 §1 第 3 条） |

## 6. 遗留与移交（不阻断联署）

| # | 现象 | 影响 | owner | 建议 |
|---|---|---|---|---|
| L1 | `spec/budget-assertions.md:24` 仍写着"若架构师认为应取更严的 8,000,000 需走 CR"的歧义登记 | 读者可能误以为口径未定 | 构建发布（T-18 owner） | 改为"已由 CR-007 关闭：取 2²⁰ = 8,388,608 B，擦线区间见 T-17 QG5-A7" |
| L2 | `spec/dress-rehearsal-findings.md:31` 的 F-02 仍标"pin upx 4.2.4…未关闭（阻塞 QG5 测法）" | 与 ADR-013 D-1（5.0.2）与 T-18 已交付事实不符，复盘时会误判遗留项 | 构建发布 + 架构师 | 更新为"已关闭（ADR-013 D-1）；T-18 已交付 `size_assert.py`/`coldstart.py`" |
| L3 | `tools/release/size_assert.py` 未直接输出 `size_band` 字段 | 擦线标注目前由 QG5 §5.1 的 shell 分支完成 | 构建发布 | 若希望 CI 侧也自动带 band，可在 `--json` 里加 `size_band` 字段（**只增字段**，不改判定）；非必要 |

## 7. 签字

| 角色 | 结论 | 签名 / 时间（GMT+8） |
|---|---|---|
| 测试（QA） | 联署 CR-007 与 QG5 读数口径；QG5-A7 擦线义务已落纸；边界四例与全流程实测通过 | 已签 · 2026-12-27 |
| 构建发布 | 待追签（L1/L2 文字修订） | 待签 |
| 架构师 | ADR-013 已签（18:30） | 已签 |
