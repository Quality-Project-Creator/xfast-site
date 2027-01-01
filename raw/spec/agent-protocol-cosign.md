# T-10 / C-4 联署记录（Rust 核心）

| 项 | 值 |
|---|---|
| 联署对象 | C-4 Agent NDJSON 协议 **frozen 1.0.0** + **X-5 v1.1 增量**（`synthetic` / `data.partial` / `hello.version.data`） |
| 联署人 | Rust 核心（核心引擎） |
| 日期 | 2026-12-27（早于 12-28 20:00 截止） |
| 对端 | 架构师（C-4 于 17:45 已签；v1.1 增量于 18:40 确认，见 T-11） |
| 冻结件 | `spec/agent-protocol.md`，sha256 `838e2f5cfdb1c6089ac55a9142db03ede5c28bf67745f61b9c84235877bd5e37` |
| 原则 | **冻结件零改动**：联署不修改协议文件，指纹与 T-11 记录保持一致 |

> 说明：`agent-protocol.md` 头表格中"Rust 核心联署待签"是冻结字节内的历史字面。为使 `838e2f5c…` 指纹继续成立，本次联署不改该文件；**权威签署以本记录 + T-11 §8 为准**。如需刷新头表格，由架构师按 E 级 CR 统一处理并同步指纹。

## 1. 联署结论

**同意 C-4 frozen 1.0.0，同意 X-5 的 3 个 v1.1 增量。自本记录起：实现可以依赖，golden 可以引用。**

## 2. 增量字段的精确语义（联署即认可）

| 字段 | 位置 | 语义与约束 |
|---|---|---|
| `synthetic` | 响应顶层，`ok=false` 帧 | **仅主机侧**合成记录标记（预算到期/硬超时）。代理**不得**发送；代理帧出现 `synthetic` → `protocol` 终止。`ok=true` + `synthetic` 非法。 |
| `data.partial` | `ok=true` 的 `data` 内 | 结果不完整但可用；要求至少一项指标为 `null`/缺失。`ok=false` 帧带 `partial` → `protocol`；`partial=false` 与缺省等价。 |
| `hello.data` | 成功响应 | 必填 `agent_version`（语义化版本）、`python`（`X.Y.Z`）、`cmds`（`{hello,profile,version}` 的非空子集）；未知键忽略。 |
| `version.data` | 成功响应 | `hello.data` + `protocol: "1"`（**字符串**）；缺字段/类型错 → `protocol`。 |

## 3. 校验证据（2026-12-27 实跑）

| 检查 | 结果 |
|---|---|
| 冻结件指纹 | `838e2f5c…7bd5e37`，与 T-11 §1/§3 记录一致 |
| NDJSON 帧 | 4 文件 / **10 帧**全部可解析；`v=1`、`id` 合规、请求顺序与响应 `id` 一一对应 |
| 核心信封 | 成功帧 `v/id/ok/data`；失败帧 `v/id/ok/err`（+ 可选 `synthetic`）；`err.code` ∈ 5 值闭集 |
| 样例语义 | `02` 的 `synthetic:true` 仅出现在主机合成 `timeout` 记录；`03` 的 `partial:true` 与 `peak_mem_kb:null` 同现且 `ok=true` |
| v1.1 形状探针 | `version.data.protocol="1"` 通过；`hello.data` 三字段类型正确 |
| v1.0.0 前向兼容 | 移除 3 个 v1.1 字段后，帧仍满足 C-4 1.0.0 判据 |

## 4. 遗留（非阻塞）

1. ~~T-16 需补 3 条负例：代理帧带 `synthetic`、`ok=false` 带 `partial`、`version.data.protocol` 为数字 `1` → 均应 `protocol`。~~ **已关闭（12-27）**：向量见 `tests/fixtures/agent-protocol/`（`n1`/`n2`/`n3`，另加 `p1`/`p2`/`p3` 正控），规格 `tests/fixtures/spec/F7-agent-protocol-negatives.md`，门禁 `spec/quality-gates.md` §1.5（QG1-A8/A9）。
2. 协议文件头"待签"字面由架构师 E 级刷新时，同步更新 T-11 指纹为新的 sha256；在此之前以本记录为准。

## 5. 签名

| 角色 | 结论 | 日期 |
|---|---|---|
| Rust 核心 | 同意 C-4 1.0.0 + v1.1 增量（`synthetic` / `data.partial` / `hello.version.data`） | 2026-12-27 |
| 架构师 | 已签 C-4 1.0.0（17:45）；已确认 v1.1 增量（18:40） | 2026-12-27 |

变更规则：C-4 字段增删/值域变化需架构师 + Rust 核心联署；v1.1 增量内的语义变更视同 C-4 变更；新增可选字段须在协议 `changelog` 与本记录同步登记。
