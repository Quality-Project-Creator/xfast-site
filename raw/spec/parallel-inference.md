# 设备侧并行推理架构与预算 v1.0.0-draft

> 依据：变更提案 §6。状态 draft（CR-010）。目标：**变快，但输出一个字节都不许变**。

---

## 1. 结构

```
Contract(C-5) → Planner ─ scale/tier/workers/shard_plan
                     │
                     ├── ShardScheduler（LPT 装箱，分片下限 32 文件）
                     │        ├─ worker#0  eval(shard) → findings（纯函数）
                     │        ├─ worker#1  eval(shard) → findings
                     │        └─ worker#N …
                     │
                     ├── BudgetGuard（墙钟 / RSS / 节点数，三路独立）
                     └── DeterministicMerge（K 路有序归并 → 冲突阶梯 → 排序输出）
```

### 1.1 worker 契约（纯函数）

```
eval(shard: &Shard, ruleset: &Ruleset, ctx: &ReadOnlyCtx) -> ShardResult
```

- **不得**读全局可变状态、写盘、读环境变量差异、依赖调用顺序；
- 输入 `Shard` 自包含（文件列表 + 预解析 AST + 规则子集）；
- 输出 `ShardResult` 只含 `findings[]`、`stats`、`pruned[]`；
- 任何 panic → 该分片降级为 T0 结论并标 `degraded=true`（不整仓失败）。

### 1.2 调度

- 权重 = `文件数 × 规则复杂度`（规则复杂度取静态表，A 级 1.0、B 级 1.5、C 级 2.0）；
- LPT 贪心装箱，保证最大分片 ≤ 均值 × 1.3；
- 分片数下限：`max(workers, ceil(files / 512))`，且每片 ≥32 文件——过小则归并开销吃掉收益。

---

## 2. 确定性合并

### 2.1 五条硬规则

| # | 规则 | 违反后果 |
|---|---|---|
| D1 | 分片结果先按 `(file, line, rule_id)` 排序，K 路归并 | 顺序随线程数变化 |
| D2 | 冲突裁决阶梯：显式 policy > auto 胜 advisory > impact > `rule_id` 字典序 | golden 漂移 |
| D3 | 浮点一律 f64，禁止 FMA 归约；汇总用整数/定点 | 平台间末位差异 |
| D4 | 输出前所有 map 按 key 排序，禁止迭代序 | 同机两次不同 |
| D5 | 不使用「完成先后」「线程 ID」「时间戳」做任何 tie-break | 不可复现 |

D2 与 A5-3 裁决一致（`spec/a5-memoization-conflict-ruling.md`），并行化不得引入新裁决键。

### 2.2 八项自检（进 CI）

| # | 用例 | 期望 |
|---|---|---|
| S1 | 同输入 `workers=1` vs `8` | `cmp` 逐字节相同 |
| S2 | 同输入跑 3 次 `workers=4` | 三次 sha256 相同 |
| S3 | 打乱分片顺序（注入 seed） | 输出不变 |
| S4 | 单分片 panic 注入 | 该片降级，其余不变，退出码仍 0 |
| S5 | RSS 峰值采样 | ≤180 MB |
| S6 | 归并耗时占比 | ≤3% |
| S7 | 加速比 2C / 4C | ≥1.6× / ≥2.8× |
| S8 | 空仓 / 单文件 / 全不可读 | 不 panic，输出 `partial` 或空集 |

---

## 3. 性能预算（10k 文件 / 2C4G / SATA SSD）

| 项 | 预算 | 备注 |
|---|---|---|
| T1 总耗时 | ≤ 60 s | 与 §2.3 一致（不放宽） |
| T0 总耗时 | ≤ 15 s | 不建 worker 池 |
| T2 总耗时 | ≤ 180 s | 仅 hot 子集可选 |
| 单节点判定 | < 1 µs | 同一规则不得因并行而变慢 |
| 归并开销 | ≤ 3% | 超则减 worker |
| 峰值 RSS | ≤ 180 MB | 分片 arena + 流式 |
| 冷启动 | ≤ 250 ms | 惰性建池 |
| 并行加速比 2C | ≥ 1.6× | 未达标先查 I/O 与归并 |

**加速比不达标时的处置顺序**（禁止直接加 worker 掩盖）：① 查归并占比 → ② 查单分片负载倾斜 → ③ 查 I/O 并发 → ④ 才考虑调 worker 数。

---

## 4. 中低端机策略

| 条件 | workers | 档位 | 说明 |
|---|---|---|---|
| 默认 | `min(cores, 4)` | 按 C-5 | — |
| RSS > 150 MB | 4 → 2 | 不变 | 流式归并开启 |
| RSS > 170 MB | 2 → 1 | 降 T1 | 关闭 AST 缓存 |
| cores = 2 | 2 | 不变 | **必须过 T1 60 s 门** |
| 无 SSE4.2/AVX | 不变 | 不变 | 不依赖 SIMD 指令集 |

「中低端机也能跑」的可验证表述就是上表最后一行 + QG9 的 2C4G 用例，不接受「在我们机器上很快」这种说法。

---

## 5. 与 v1.0 协议的关系

- 输出字段**只增不改**：`run.tiers`、`run.workers`、`run.partial`、`run.coverage`、`stats.merge_ms`；
- 既有字段语义不变 → C-1/C-2/C-3/C-4 指纹不动；
- 新增字段须在 beta.1 上升 C-1 的 MINOR（1.0.0 → 1.1.0），按 §5 走 CR，**不静默加**。

---

## 6. 待签字

| 项 | 决策人 | 默认 |
|---|---|---|
| workers 上限 4（可显式调到 8） | 产品 | 采纳（Q-04） |
| 归并 ≤3% 预算 | 架构师 | 采纳 |
| RSS 降级阶梯 150/170/180 | Rust 核心 | 采纳 |
| 加速比门槛 1.6×/2.8× | 架构师 | 采纳（未达标不阻断发布，仅记风险） |
