# Xfast D1 契约交接单（T-06 / T-06b / T-07 / T-10 / T-13）

| 项 | 值 |
|---|---|
| 交接人 | Rust 核心 |
| 接收方 | 测试（T-16/T-17）、模型（T-06/T-08 联署）、架构师（T-10/T-13 联署、T-11 冻结） |
| 交接时点 | **2026-12-27（提前交付；计划门 2026-12-28 20:00 GMT+8）** |
| 状态 | 规则/事实 **FROZEN**；YAML 契约 **frozen 1.0.0 候选**；协议 **v1.0 候选**；依赖规则 **v1.0 候选** |
| 纪律 | 全部产出在 `spec/`、`examples/`，**未写 `src/` 产品代码**（设计 §7.0.5） |

## 1. 交付物与校验和

| 任务 | 文件 | 版本 | 状态 | sha256（前 16） |
|---|---|---|---|---|
| T-06 | `spec/beta0-rules.md` | beta0-rules/1.0.0 | 模型已签 / Rust 核心已签 | `82bd4672e2674439` |
| T-06b | `spec/facts-v0.md` | facts-v0 FROZEN（45 事实） | 已冻结 | `5872c73633c95608` |
| T-07 | `spec/yaml-v1.schema.json` | yaml-v1 1.0.0 | 候选（对齐 T-11 C-1） | `b30dbf0f825a0c78` |
| T-07 | `spec/examples/valid/*.yaml`（3）+ `invalid/*.yaml`（9 个 schema 级 + `invalid/order/` 1 + `invalid/semantic/` 2） | 1.0.0 | 全部按声明通过/拒绝 | — |
| T-07 | `spec/tools/validate_yaml_contract.py` | — | 参考校验器（非产品代码） | `b21bf9c9b5870a00` |
| T-10 | `spec/agent-protocol.md` | agent-protocol 1.0 | 候选（对齐 T-11 C-4） | `ccc2bf1ed16959fa` |
| T-10 | `spec/examples/agent-protocol/*.ndjson`（4）+ `spec/examples/agent/*.json`（4） | 1.0 | 10 帧 NDJSON + 2 组 JSON | — |
| T-13 | `spec/dep-rules.md` | dep-rules 1.0 | 候选（含 CR-002 联署意见 §9） | `5bce6edbc0d8304f` |

## 2. 验收证据（本次实跑）

| 检查 | 命令/方法 | 结果 |
|---|---|---|
| YAML 正反例 | `python3 spec/tools/validate_yaml_contract.py --self-check` | **15/15**（3 valid 全过；12 invalid 全部按 `SCHEMA/ORDER/SORT/COUNT` 预期拒绝） |
| T-11 C-1 schema-only 循环 | `check-jsonschema` 等价（`Draft202012Validator`）逐文件 | 3 valid 全过；`invalid/*.yaml` 9 个全部被 schema 拒绝；order/sort/count 3 个由契约校验器拒绝（见 §4 X6） |
| YAML schema 可解析 | `python -m json.tool spec/yaml-v1.schema.json` | PASS |
| 键序 | 校验器读 `x-xfast-key-order` 递归检查 | 与 §4.5 的 11 键顺序一致；`top-level-order.yaml` 被 `ORDER` 拒绝 |
| 排序/计数 | 校验器 `SORT`/`COUNT` 规则 | `findings/suppressed` 按 `(file,line,rule)`；`summary.findings` 与 `by_severity` 零值省略一致 |
| 规则×事实 | 脚本比对 `beta0-rules.md` 的 `F#` 与 `facts-v0.md` 表 | **12 规则、45 事实、0 不匹配**；41 个规则事实 + 4 个 Router 事实 |
| 协议样例 | NDJSON 逐行解析 + 信封/错误码/顺序断言 | 4 文件 10 帧 PASS；`spec/examples/agent/*.json` 4 文件可解析 |
| 事实范围 | 与 T-08 样例比对 | 8 个共享键全部在 facts-v0；20 个非 React 键不在范围（见 §4 X1） |

## 3. 交给测试（T-16 / T-17）即可开工的输入

1. **规则清单**：`beta0-rules.md` §2 的 R1–R12（12 条，条数冻结；12→8 需 CR）。分布 async 6 / bundle 4 / rerender 2；auto 10 条、advisory 2 条（R8、R11）。
2. **事实键**：`facts-v0.md` §2 的 F01–F45；finding 的 `evidence.fact` 必须是其中之一（beta.0 只允许 React/Next 键）。
3. **YAML 形状**：`yaml-v1.schema.json` 为唯一判据；fixture 期望按 `findings[]` 排序键与 `by_severity` 零值省略写。
4. **零 findings 反例**：`examples/valid/analyze-empty.yaml` 可直接作为 golden 基线形状（内容按 fixture 替换）。
5. **协议断言**：`agent-protocol.md` §10 的 7 条；样例文件可直接作为解析测试输入。
6. **不要测**：`apply`/`verify`/ledger 写入（beta.0 不实现）；`suppressed[]` 只做 C1 冲突专项 fixture。

## 4. 跨契约待裁决 / 风险（需架构师或模型回复）

| # | 事项 | 现状 | 影响 | 建议 |
|---|---|---|---|---|
| X1 | T-11 C-2 写"`predicates[].fact` 必须在 facts-v0 内"，但 T-08 的 9 条样例含 rn/web/db/py/swift 事实 | facts-v0 只覆盖 beta.0 React 45 键 | C-2 核对会把 7 条非 React 样例判为越界 | 架构师把 C-2 判据限定为"**beta.0 规则**的 fact 必须在 facts-v0 内"；或另建 `facts-beta1.md`。facts-v0 范围不放宽 |
| X2 | T-10/C-4 只冻结了 `profile.data`；`hello/version.data`、`synthetic`、`data.partial` 为新增 | 已在协议文档登记为 **v1.1 MINOR 增量** | 冻结卡与文件有"增量字段"差异 | 架构师联署 T-10 时一并确认 v1.1 增量；不改 C-4 既有字段 |
| X3 | T-13 三条硬规则的判定命令依赖 `Cargo.toml`/`Cargo.lock`，当前仓库尚无 crate | 方法、策略文件草案、xtask 契约、QA 负例已给定 | 无法在 12-27 实跑依赖检查 | M0 08:05 骨架落库后立即接 P0；T-14 负例按 `dep-rules.md` §9 制造 |
| X4 | CR-002（`xfast-api`）原为"待 Rust 核心联署" | 已在 `dep-rules.md` §5.3/§10 给出**有条件同意**并记入 `design/cr-log.md` | T-26 K-1 依赖该项 | 架构师确认后 W1 在 08:05 落 `xfast-api` 骨架；DR-2/DR-3 按 §5.3 执行 |
| X5 | T-06 事实键曾出现两版命名（T-08 样例 vs T-06b 初稿） | 已统一：F07/F08/F09/F31/F33 采用 T-08 拼写，其余按 facts-v0 | 无 | 后续改名走 CR；T-16 fixture 以 facts-v0 为准 |
| X6 | T-11 §4 的 C-1 命令用 `check-jsonschema` 只做 schema 校验，无法拒"键序/排序/计数"违规 | order/sort/count 3 个反例放在 `examples/invalid/{order,semantic}/`，`invalid/*.yaml` 仅保留 schema 级 | T-11 的 schema-only 循环不会误报；键序由 `cargo xtask yaml-keyorder`/本校验器覆盖 | 架构师在 T-11 §4 增加一行"键序/排序用契约校验器"；或直接引用 `spec/tools/validate_yaml_contract.py --self-check` |

## 5. 与 T-11 冻结卡的逐项对齐（C-1 / C-4）

| 冻结卡要求 | 本交付 | 状态 |
|---|---|---|
| 顶层 11 键固定顺序 | schema `x-xfast-contract.top_level_key_order` + 校验器 | ✅ |
| `analysis ∈ {full, partial}` | schema enum 已收紧（移除 unavailable） | ✅ |
| `measurement ∈ {full, degraded, unavailable}` | 同 | ✅ |
| `degraded_reason` 闭集 4 值 | `pyagent_unavailable` / `no_runtime_metrics_imported` / `pyagent_timeout` / `arch_mismatch` | ✅ |
| `budgets[].status ∈ {within, exceed, unknown}` | 已移除 `pass/warn`，样例同步 | ✅ |
| `by_severity` 省略零值键 | schema 仅允许 ≥1 的键；校验器按实际非零计数比对 | ✅ |
| `environment` 自由键、仅 `--include-env` | schema 自由对象（≤32 键，标量值） | ✅ |
| `patch.kind` 值域登记 | **仅 `rewrite`**（`safe:false` 表达风险）；结构性改动用 `patch:null` | ✅ |
| `message/recommendation ≤200` 英文 | `maxLength:200` + 可打印 ASCII 校验 | ✅ |
| C-4 命令集 `hello/profile/version` | 协议 §3 已改 | ✅ |
| C-4 失败 `err{code,message}`、5 个错误码 | 协议 §4.2/§5.1 已改 | ✅ |
| C-4 `top ≤20`、按 `cum_ms` 降序 | 协议 §4.1/样例 | ✅ |
| C-4 预算到期主机 SIGKILL + ≤100 ms `timeout` | 协议 §5/§6 | ✅ |
| C-4 握手 3000 ms、重试 ≤1 | 协议 §2 | ✅ |

## 5.1 补充记录（2026-12-27 15:22）

- **X-1 已修复**：`spec/examples/valid/*.yaml` 与全部 invalid 示例的 `run.model.id` 已改为 `xfd-core-0.8.0`，与 C-3/§5.9 一致；YAML 契约自检 **15/15**。
- **CR-002 已联署**：Rust 核心有条件同意，签名与条件见 `spec/dep-rules.md` §9、`design/cr-log.md` §2；待架构师在 T-26 K-1 复核关闭。
- **T-02 CORE 回执已提交**：`docs/T-02-six-party-signoff.md` §7.1（结论：同意，A1–A8 无异议）；当前 2/6 已签（CORE、MODEL）。
- **CR-008 已联署（2026-12-27）**：`policy` 新增 `prefer_removal_over_extraction`（既有 5 值未删）；`memoization` 组 const 更换按 S 级记录，非纯增量。见 `spec/rule-ir-validation.md` §8 与 `design/cr-log.md` CR-008；附 PATCH 级收尾（schema changelog、`$id` 对齐 1.0.1），不阻塞实现。
- **C-4 1.0.0 + X-5 v1.1 增量已联署（2026-12-27）**：`synthetic`（仅主机）、`data.partial`、`hello/version.data` 生效；冻结件零改动，sha256 `838e2f5c…` 与 T-11 一致。见 `spec/agent-protocol-cosign.md`；实现可依赖、golden 可引用。

## 6. 联署状态

| 契约 | Rust 核心 | 对端 | 待办 |
|---|---|---|---|
| T-06 规则集 | 已签（2026-12-27） | 模型 | 已签（`beta0-rules.md` §7） |
| T-06b 事实键 | 已冻结 | 架构师（契约联署） | 待回执 |
| T-07 YAML v1 | 已签（文件头 1.0.0） | 架构师 / 测试 | T-11 冻结核对 |
| T-10 协议 | 已签（v1.0.0 + v1.1 增量，2026-12-27） | 架构师 | 已签（17:45；v1.1 增量 18:40 确认） |
| T-13 依赖规则 | 已签（v1.0） | 架构师 | **待联署**（含 CR-002） |
| CR-002 | 已联署（有条件同意） | 架构师 | 已记 `cr-log.md`，待 W1 落骨架 |

> 本交接单不替代 T-11 的签发；冻结生效仍以 `spec/contract-freeze-record.md` §6 的"冻结卡 ≡ 文件"核对为准。

## 7. 复核命令（可直接复制）

```bash
cd /home/user/xfast

# YAML 契约（schema + 键序 + 排序 + 计数）
python3 spec/tools/validate_yaml_contract.py --self-check

# 协议样例
python3 - <<'PY'
import json, pathlib
for p in pathlib.Path('spec/examples/agent-protocol').glob('*.ndjson'):
    for line in p.read_text().splitlines():
        json.loads(line)
for p in pathlib.Path('spec/examples/agent').glob('*.json'):
    json.loads(p.read_text())
print('protocol samples: ok')
PY

# 规则 × 事实
grep -oE 'F[0-9]{2} `[a-z0-9_.]+`' spec/beta0-rules.md | sort -u | wc -l   # 期望 41
grep -cE '^\| F[0-9]{2} \|' spec/facts-v0.md                                  # 期望 45
```
