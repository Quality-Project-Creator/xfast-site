# Flow 变更建议（v1.1）——仅建议，不改 Flow 定义

> 依据：变更提案 CR-010。**本文不修改任何 Flow 定义文件**；如需落地，由 Flow 维护方按本表评审后再改。
> 现有 Flow 定义不在本仓库（已检索 `design/`、`docs/`，无 Flow 定义文件），因此本文只给出**增量节点/边/门禁**，并保证「不加也不影响 beta.0」。

---

## 1. 建议新增节点

| 节点 | 职责 | 输入 | 输出 | 失败语义 |
|---|---|---|---|---|
| `N-Contract` | 定位 + 校验 C-5，冻结只读快照 | 仓库根 / `--contract` | `ProjectSpec`（指纹） | **硬失败**（exit 64/65/66），下游不执行 |
| `N-Plan` | 规模分档 + 定档 + 分片计划 | `ProjectSpec`、inventory | `Plan{scale,tier,workers,shards}` | 冲突取更保守；不可失败 |
| `N-Sched` | 分片调度（LPT 装箱） | `Plan` | `Shard[]` | 分片异常 → 该片降级 |
| `N-Eval`（可多实例） | 纯函数推理：shard → findings | `Shard`、ruleset | `ShardResult` | panic → `degraded=true` |
| `N-Merge` | 确定性 K 路归并 + 冲突阶梯 | `ShardResult[]` | `findings[]`（全序） | 不可失败（顺序由 D1/D2 决定） |
| `N-Budget` | 三路守卫（墙钟/RSS/节点） | 运行时指标 | 收敛信号 | 触顶 → `partial=true` |
| `N-Optimize` | patch 生成 + scope 过滤 | `findings[]`、`scope` | `patches[]` | 越界丢弃，记 `blocked_by_scope` |
| `N-Verify` | build/test/bench 复测 | `patches[]`、`commands` | 通过/失败/不可验证 | 任一红 → `unsafe` |
| `N-Parity` | 树一致性（beta.2） | 树 IR、向量 | `parity{agree,total}` | <100% → 阻塞 QG10 |

## 2. 建议新增边

| 边 | 从 → 到 | 条件 |
|---|---|---|
| `E-01` | `N-Contract` → `N-Plan` | 仅当契约校验通过（否则终止） |
| `E-02` | `N-Plan` → `N-Sched` | 总是 |
| `E-03` | `N-Sched` → `N-Eval×N` | `workers = plan.workers`；T0 时为 1（不建池） |
| `E-04` | `N-Eval×N` → `N-Merge` | 全部完成或 `N-Budget` 收敛 |
| `E-05` | `N-Budget` → `N-Sched` | 反馈边：降并发/停发新分片 |
| `E-06` | `N-Merge` → `N-Optimize` | `tier ≥ T1`；T0 直接 → 输出 |
| `E-07` | `N-Optimize` → `N-Verify` | 仅当 `patches` 非空且 tier ≥ T2（T1 只做 `apply --check`） |
| `E-08` | `N-Verify` → 输出 | 总是（失败项标 `unsafe`） |
| `E-09` | `N-Parity` → `N-Merge` | beta.2 起：parity 未过则禁止把树建议并入 findings |

**不可新增的边**（防越权）：`N-Eval` → `N-Optimize`（绕过归并会产生不确定性）；`N-Parity` → `N-Optimize`（树不得直接产出 patch）。

## 3. 建议新增门禁

| 门 | 位置 | 判据 | 放行条件 | 与旧门关系 |
|---|---|---|---|---|
| `G8 Contract` | `E-01` 前 | C-5 schema + VR1–VR7；反例 ≥6 全被拒 | 全绿 | 新增，beta.1 起 |
| `G9 Tier` | 输出前 | 各档耗时/节点/产出义务；T0 无 patch；T3 无自动应用 | 全绿 | 新增，beta.1 起 |
| `G10 Parity` | beta.2 输出前 | parity 100%；`workers=1 vs 8` 逐字节；RSS ≤180 MB | 全绿 | 新增，beta.2 起 |

**三条硬约束**：
1. 新门**不替代** QG1–QG7；冲突时旧门优先，新门记 `BLOCKED`（沿用 T-19 §5：`BLOCKED ≠ PASS`）。
2. 新门**不得**降低任何阈值；G9 的 T1 数字 = §2.3 现值。
3. 新门只在 beta.1+ 生效；**beta.0 的 Flow 图必须与现状完全一致**——建议以 feature flag `flow.v11=false` 保证。

## 4. 变更影响评估

| 维度 | 影响 | 处置 |
|---|---|---|
| beta.0 | 无（flag 关闭，节点不注册） | 默认关闭，Day-1 不动 |
| 失败面 | 新增 3 个硬失败点（契约、档位、parity） | 每个都有明确错误码与 owner |
| 可观测 | 新增 `Plan`/`Budget`/`Merge` 指标 | 进 CI 报告，不进产物 |
| 回滚 | 关 flag 即回到 v1.0 流程 | 无需改 Flow 定义文件 |
| 责任 | 新增 3 个 owner（契约=产品、调度=Rust 核心、parity=测试） | 见提案 §12 |

## 5. 未落地前的一致性问题（提前暴露）

1. **Flow 定义不在本仓库**：无法给出精确 diff，只能给增量表；落地需 Flow 维护方确认节点 ID 命名空间。
2. **`N-Verify` 会执行用户命令**（build/test/bench），在 `network=deny` 下需确认 Flow 侧是否允许子进程；不允许则 `N-Verify` 只能做 `apply --check`，T2 的证据链降级为「用户自行复测」——这会使 QG9 的 T2 项改为 `NOT-RUN`，**属能力缺失而非判据放宽**。
3. **并行节点的确定性**：Flow 若自行做 fan-out/fan-in，则必须复用 D1/D2 排序键，否则 `N-Merge` 的确定性保证会被 Flow 层破坏。这是最容易出错的地方，建议在 Flow 侧只做分发、不做聚合。

---

## 6. 结论

建议采纳：`N-Contract/N-Plan/N-Sched/N-Eval/N-Merge/N-Budget/N-Optimize/N-Verify`（beta.1），`N-Parity`（beta.2），配套 `E-01…E-09` 与 `G8/G9/G10`；全部以 `flow.v11` flag 保护，**改动 Flow 定义文件本身仍需其维护方评审**。
