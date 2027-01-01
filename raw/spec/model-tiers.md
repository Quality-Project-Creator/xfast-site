# 档位与规模分档（T0–T3 / S–XL） v1.0.0-draft

> 依据：`design/Xfast-v0.8.0-beta-design-v1.1-CHANGE-PROPOSAL.md` §5。状态 draft（CR-010）。
> **不改 §2.3 既有行**：T1 = v1.0 的现值，其余档为新增。

---

## 1. 档位定义

| 档 | 名称 | 目的 | 决策树节点上限 | 10k 文件耗时上限 | 默认 |
|---|---|---|---|---|---|
| T0 | 快扫 Scan | 巨型仓库首轮摸底、CI 预检 | 25 k | 15 s | 否 |
| T1 | 标准 Standard | 日常优化（= v1.0 能力） | 200 k | **60 s** | ✅ |
| T2 | 深调 Deep | 有 bench 的性能优化 | 2 M | 180 s | 否 |
| T3 | 重写提案 Rewrite-Proposal | 模块级重构建议 | 10 M | 600 s | 否，需显式授权 |

### 1.1 每档产出义务（这是「档位」的核心，不是速度）

| 档 | 允许的产出 | 禁止的产出 |
|---|---|---|
| T0 | 结构性发现、热点排序、`coverage` | **任何 patch**；任何「已优化」表述 |
| T1 | `safe=true` 的可应用 patch；`unsafe` 仅供阅读 | 无 bench 却声称性能收益 |
| T2 | patch + bench 前后对比 + `verify_cmd` | 越 `scope` 的 patch；改测试 |
| T3 | 重写提案（模块边界/替换方案/迁移步骤/风险） | **自动应用**；直接改文件即违规 |

### 1.2 判定「生产可用」的三条（写入 §2.3 追加行）

1. **可执行**：unified diff，`git apply --check` 通过；
2. **可复测**：附 `verify_cmd`（取自 C-5 `commands.test` / `commands.bench`），且命令在契约 `timeout_s` 内可完成；
3. **可回滚**：不满足 `scope` 的 patch 不进可应用集；`apply` 后 `git diff` 可反向应用。

`apply` 既有判据（通过 gate ≥60%、误改率 ≤2%）**不放宽**。T2/T3 不提高这两个数，只增加「证据」要求。

---

## 2. 规模分档

| 规模 | 文件数 | 策略 | 备注 |
|---|---|---|---|
| S | < 1 k | 单分片，T1 全量 | 归并不启用（开销大于收益） |
| M | 1 k–20 k | 分片并行，T1 全量 | 默认场景 |
| L | 20 k–200 k | 分片 + 流式归并，T1 全量、T2 仅 hot 子集 | hot = entrypoints 可达 + 改动热点 |
| XL | > 200 k | **两段式**：T0 全量 → hot 子集 T1/T2 | 禁止 XL 直接跑 T2 全量 |

### 2.1 XL 的两段式（强制）

```
段 1：T0 全量  ≤ 300 s（200k 文件按 15s/10k 线性外推 + 30% 余量）
段 2：T1/T2 仅 hot 子集（≤ 5% 文件），受 budget_wall_s 约束
```

输出必须带 `scale=xl`、`phases[2]`、`coverage{pct, skipped[]}`。**不得**把段 1 的结果描述为「分析完成」。

---

## 3. 定档算法（确定性）

```
tier = T1
if constraints.max_tier < tier: tier = constraints.max_tier
if scale == xl and tier > T0 and not user_explicit_tier: tier = T0   # 两段式第一段
if tier >= T2 and not contract.bench: tier = T1                       # 无 bench 不可验证
if tier == T2 and bench.metric missing: tier = T1
if rss_projected > 170MB: tier = min(tier, T1)
```

所有降档必须写入输出 `tier_reasons[]`（例：`"no_bench→T1"`），不允许静默降档。

---

## 4. 预算守卫

| 守卫 | 阈值 | 动作 |
|---|---|---|
| 墙钟 | 80% `budget_wall_s` | 停止发起新分片，只完成在飞分片 |
| 墙钟 | 100% | 立即收敛，`partial=true` |
| 节点数 | 档位上限 | 停止展开，未展开子树记 `pruned[]` |
| RSS | 150 MB | worker 4→2 |
| RSS | 170 MB | worker 2→1，档位降 T1 |
| RSS | 180 MB | 强制流式，禁用缓存 |

`partial=true` 时摘要首行必须是：`PARTIAL result (coverage 62%, budget wall 600s)`，不允许埋在末尾。

---

## 5. 验收（QG9，仅 beta.1 起）

| 检查 | 方法 | 通过标准 |
|---|---|---|
| 各档耗时 | 10k 合成语料 × 3 次取中位数 | T0 ≤15 s / T1 ≤60 s / T2 ≤180 s / T3 ≤600 s |
| 节点上限 | 输出 `stats.nodes` | 不超档位上限 |
| T0 无 patch | 检查输出 | `patches=[]` |
| T3 无自动应用 | `git status --porcelain` 前后一致 | 无改动 |
| 降档可解释 | `tier_reasons[]` 非空（发生降档时） | 每条降档都有原因码 |
| partial 标注 | 构造超预算用例 | 首行含 `PARTIAL` + 覆盖率 |
| 2C4G 可用 | 限核限内存跑 T1 | 60 s 内完成且 RSS ≤180 MB |

反例（必须失败）：无 bench 却输出性能改进声明；T0 输出 patch；XL 声称「分析完成」；降档无原因码。

---

## 6. 与既有门禁的关系

- 本文件**不新增**对 beta.0 的要求；beta.0 仍只跑 QG1–QG7。
- QG9 与 QG1–QG7 独立；冲突时旧门优先，新门记 `BLOCKED`。
- T1 的数字就是 §2.3 的数字，因此**没有任何既有判据被放宽**。
