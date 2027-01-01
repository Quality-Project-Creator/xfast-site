# D0 状态汇总（2026-12-27 设计基线日）

| 项 | 值 |
|---|---|
| 汇总人 | 产品经理（PM） |
| 快照时刻 | 2026-12-27 15:30（GMT+8） |
| 依据 | 设计文档 v1.0（Signed）§7.0.3 / §7.0.4；`design/T-01-freeze-declaration.md`（基线指纹）；证据文件与命令输出（逐项注明） |
| 性质 | **汇报件**：只汇总状态与证据，不改设计结论、不改门禁判据、不新增 Q13+ |
| 范围基线 | `SCOPE-beta.0-v1`（= 设计文档 §7.2 原文；锁定于 `docs/T-02-scope-alignment-minutes.md`） |

---

## 1. D0 三项（设计基线）

| ID | 任务 | 负责人 | 截止 | 状态 | 证据 | 缺口 |
|---|---|---|---|---|---|---|
| T-01 | 设计文档冻结 | 架构师 | 12-27 22:00 | ✅ **完成** | `design/T-01-freeze-declaration.md`（三项验收 + 指纹复算）；本文件 §6 复算通过 | 无 |
| T-02 | 范围表对齐会 | 产品经理 | 12-27 23:00 | ✅ **完成** | 纪要 `docs/T-02-scope-alignment-minutes.md`；回执 `docs/T-02-six-party-signoff.md`（**6/6**，PM 15:30 追签） | §7.3 QA 回执原文因文件并发写入截断丢失，待 QA 补录（不影响回执效力） |
| T-03 | 语料 manifest | 模型 | 12-27 23:00 | ✅ **完成** | `spec/corpus-manifest.yaml` + `.sha256`；跨机器复算回执 `tests/reviews/T-03-manifest-recompute.md`：137/137 `OK`，六类计数 70/36/110/22/59/20，`zip_sha256`/`lock_id`/`total_bytes` 自洽 | 无 |

**D0 结论**：D0 三项全部关闭；范围基线 `SCOPE-beta.0-v1` 有六方书面凭据，可作为 D1 起各任务的引用版本。

---

## 2. PM 负责/配合项状态

| ID | 任务 | 时点 | 状态 | 交付物 | 未闭合项 |
|---|---|---|---|---|---|
| T-02 | 范围确认纪要 + 六方回执 | 12-27 23:00 | ✅ 完成（6/6） | `docs/T-02-scope-alignment-minutes.md`、`docs/T-02-six-party-signoff.md` | QA 回执原文待补录（§7.3） |
| T-25 | 两班值班表 + 交接单 | 12-31 15:00 | 🟡 进行中 | `docs/T-25-roster-and-handover.md`（A/B 班各 5 人覆盖 W1–W5；W6 = `ARCH-0` + `PM-0` 全程岗；交接单含「当前门禁状态」G 门表） | 值班人员姓名 / 联系方式 / 实际到岗数待 12-31 15:00 补录 |
| T-26 | 开工门 C1–C4 + 范围锁定（配合 ARCH） | 12-31 18:00 | 🟡 进行中 | PM 侧 `docs/T-26-m0-gate-readiness.md`；ARCH 侧 `design/T-26-M0-start-confirmation.md` | C2 待 T-24 证据、C3 待人员到岗；两者未绿不签发 |
| T-27 | 三套公告模板 | 12-31 18:00 | ✅ 完成 | `docs/announcements/00-selection-guide.md` + `release-normal.md` / `release-alpha-degraded.md` / `release-retraction.md` | 附注：资产命名已按 T-15 `spec/release-assets.md` §1 对齐，12-31 填实版本号与 SHA256 |
| T-22 | 发布/撤稿演练（配合 BUILD） | 12-30 17:00 | 🟡 PM 侧就绪 | `docs/T-22-release-retraction-drill.md`（S1–S12 脚本、T0–T4 计时、干净核验 9 项） | 现场执行与用时数据依赖 BUILD 与凭据 |

> 说明：任务板（v1.0.3，2026-12-27 15:35）已把 T-02 记为完成、T-25/T-26 记进行中、T-27 记完成，与本表一致；看板其余行的状态刷新由各 owner 负责（改状态列须同步基线指纹，见 §6）。

---

## 3. 当前红灯 / 黄灯（按对开工门的影响排序）

| # | 事项 | 现状（证据） | 影响 | owner | 关闭时点 |
|---|---|---|---|---|---|
| 1 | **外部凭据缺失** | `evidence/T24-preflight.log`（15:25 复跑）：`github-auth`、`runner-quota`、`unshare-net` 三项 **UNVERIFIED**，`PREFLIGHT: UNVERIFIED`，`exit=3`；`upx-pin-download` / `upx-installed` / 四个镜像 / 工具链 / assert 脚本均 PASS | **C2 不能转绿** → T-26 不能签发；T-20/T-22 无法实演；P4 离线负例为 ENV-BLOCKED | 构建发布（升级 ARCH / 用户提供 `GH_TOKEN` 与 runner） | 12-31 12:00（T-24 关闭前） |
| 2 | C3 人员证据 | `docs/T-25-roster-and-handover.md` 已排 5+5 位，但姓名/联系方式/到岗数空缺 | C3 只能记「条件绿」 | PM + 各角色 | 12-31 15:00 |
| 3 | UPX pin 口径不一致 | BUILD 回执（§7.4 条件①）定 **5.0.2**；`spec/dress-rehearsal.md` R-07/R-08 写 4.2.4 | T-19 v1.0 定稿时可能残留错误版本号 | 架构师裁定 | 12-30 08:00（T-19 v1.0） |
| 4 | X-1 示例命名 | `spec/examples/valid/*.yaml` 的 `run.model.id` 与 `spec/xfd-header.md` §3 不一致 | QG3 的 `expected.yaml` 可能据此写错 | Rust 核心 | 12-29 10:00 |
| 5 | CR-003 待联署 | G5/G3/UPX 时点前移草案；构建侧待三平台读数齐后联署 | 彩排时刻表可能与时序不符 | 架构师 + 构建发布 | 12-30 19:00（T-23） |
| 6 | 看板状态落后于交付 | 任务板仍有 T-03/T-04/T-05/T-06 等显示「未开始」，但 `spec/` 下产物与架构师复核（`design/critical-path-tracker.md` §2.1）已判 ✅ | 团队按看板读状态会误判关键路径 | 各 owner 自查 + 助理统一刷新 | D1 开始前 |

> **判据未变提醒**：以上任何一项都**不构成放宽门禁判据的理由**。唯一降级路径仍是 §7.4「21:00 前任一硬门失败且 30 分钟内不可修 → 发 `v0.8.0-alpha.0`」。

---

## 4. 范围与判据未变声明（供 M0 引用）

1. §7.2 八项必交付、§7.4 七门、§7.6 Q9–Q12：**未修改**，内容 = 设计文档 v1.0 原文（`SCOPE-beta.0-v1`）。
2. 三条敏感口径（只发 slim / 无 apply / mac 未签名）：六方回执逐条无异议（`docs/T-02-six-party-signoff.md` §2 A1–A3）。
3. 本次 D0 汇总**未触发任何 CR**；D0 期间登记在 `design/cr-log.md` 的变更与本文件无关，按 §7.0.5 各自审批。
4. D1 起（12-28）任何新增需求进 beta.1 清单，不在当日讨论（R11）。

---

## 5. 下一步（按截止排序）

| 时点 | 事项 | owner | 交付判据 |
|---|---|---|---|
| 12-28 12:00 | T-04 四通道样例 | 模型 | 9 条过 Rule IR schema；c 通道有「人工确认」痕迹 |
| 12-28 18:00 | T-05 覆盖表 / T-06 12 条规则 | 模型 + 测试 / 模型 + 核心 | 计数闭合；async 6 / bundle 4 / rerender 2 |
| 12-28 20:00 | T-06b / T-07 / T-08 / T-09 / T-10 | 核心 / 模型 / 架构 | 四份契约齐（T-11 前置） |
| 12-30 17:00 | T-22 发布/撤稿演练 | 构建发布 + PM | 草稿→公开→撤回 ≤ 10 分钟；仓库干净（PM 脚本已备） |
| 12-31 12:00 | T-24 预检全绿 | 构建发布 | 四项均有证据、无「待确认」（当前 UNVERIFIED，**最高风险**） |
| 12-31 15:00 | T-25 定稿（补录人员） | PM + 各角色 | ≥5 人到岗实证 |
| 12-31 18:00 | T-26 开工门签发 | 架构师（唯一）+ PM 副署 | C1–C4 全绿；§7.2 锁定；无 Q13+ |

---

## 6. 复算（任何人可执行，验证本文件结论）

```bash
cd /home/user/xfast/design
# 1) 基线指纹（设计文档必须一致；任务板 v1.0.3 随状态同步更新）
sha256sum -c <<'EOF'
329b92474c5e38c63fe9f250f10f3d55c31989b4abcaa79b38d9ddb3226cf1da  Xfast-v0.8.0-beta-design.md
441823118d7951cbdc2dcb4065bbc3cde2a81a2db435ce812dbe5bdcdccb544a  day1-task-board.md
EOF

# 2) T-02 六方回执到齐
grep -c '本文件追签' docs/T-02-six-party-signoff.md    # 预期 ≥ 6

# 3) T-03 计数（六类）
cd /tmp && rm -rf corpus-recheck && mkdir corpus-recheck && unzip -q /data/user/resources/performance-experts-1.0.3.zip -d corpus-recheck
cd corpus-recheck && sha256sum -c /home/user/xfast/spec/corpus-manifest.sha256 | grep -c ': OK$'   # 预期 137

# 4) C2 现状（预检必须 0 个 UNVERIFIED 才能转绿）
bash /home/user/xfast/tools/preflight/preflight.sh; echo "exit=$?"   # 当前 exit=3
```

---

## 7. 自检（本文件自身的口径）

| 检查 | 结果 |
|---|---|
| 是否新增/修改设计结论与判据 | 否（只汇总，引用原文与证据） |
| 是否新增 Q13+ | 否 |
| 状态是否都有证据链接 | 是（文件路径 / 日志 / 复算命令） |
| 是否把 🟡 写成 🟢 | 否：C2/C3 明确标「待证据」，T-24 明确 UNVERIFIED |
| 基线指纹是否复核 | 是（§6 第 1 项已实测通过） |
