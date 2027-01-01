# Xfast Agent 协议 v1（NDJSON over stdio）

| 项 | 值 |
|---|---|
| 任务 | T-10（NDJSON 协议 v1） |
| 版本 | **frozen 1.0.0**（原字面 `agent-protocol-v1.0（冻结候选）`，CR-009 统一为机器可读形式） |
| 状态 | **架构师已签（2026-12-27）**；Rust 核心联署待签（12-28 20:00） |
| 元数据 | `x-xfast-contract: contract_id=C-4 / name=agent-protocol / version=1.0.0 / status=frozen / frozen_at=2026-12-27` |
| owner | 架构师（协议语义/降级策略） + Rust 核心（实现约束/错误处理） |
| 截止 | 2026-12-28 20:00 |
| 依据 | 设计 §3.4（外部进程适配器）、§4.2（pyagent 子进程 + 字段）、§4.5（capabilities 降级）、T-11 冻结卡 C-4 |
| 适用 | `xfast-pyagent`（Nuitka standalone）与未来 `xfast-adapter-*` 外部进程；beta.0 只发 slim（不启动 pyagent），协议先冻结 |

## 0. 设计约束（先写结论）

1. **一行一个 JSON 对象**（NDJSON）；stdout 只允许协议帧，诊断日志只走 stderr（设计 §4.4 协议纯净性）。
2. **字段以 T-11 冻结卡 C-4 为准**：请求 `v/id/cmd/target/budget_ms/collect`，成功 `v/id/ok=true/data`，失败 `v/id/ok=false/err{code,message}`。本文件只做**增量可选字段**（`synthetic`、`data.partial`），并登记为 v1.1 MINOR，不改既有语义。
3. **失败即降级，不崩溃**：预算超限、硬超时、崩溃、被杀软删除都不得让 `analyze` 失败；主机继续静态分析，并在 YAML `capabilities` 上显式降级。
4. **不做双向流式**：一次请求对应一次响应，按请求顺序返回；不做服务器推送、不做分片。

## 1. 传输与分帧

| 规则 | 值 |
|---|---|
| 介质 | 子进程 stdin / stdout（`Stdio::piped()`） |
| 编码 | UTF-8，**无 BOM** |
| 帧 | 单个 JSON 对象 + `\n`（LF）；禁止 CRLF、禁止多行美化 JSON |
| 单帧上限 | **1 MiB**（含换行）；超限 → `protocol` 错误，主机杀进程并降级 |
| 并发 | 主机可连续写多个请求；代理**必须按接收顺序**逐条响应（单线程） |
| 结束 | stdin EOF = 会话结束；代理应在 200 ms 内退出，退出码 0 |
| stderr | 自由文本，仅诊断；默认丢弃，`--verbose` 时转发到主机 stderr |

## 2. 会话生命周期

```
host                                   agent
 │  spawn(agent, stdin/stdout piped)     │
 │ ── {"v":1,"id":"h1","cmd":"hello"} ─► │   ① 握手（默认 3000 ms 超时）
 │ ◄─ {"v":1,"id":"h1","ok":true,...} ── │
 │ ── profile（budget_ms） ────────────► │   ② 业务请求（可多次）
 │ ◄─ 响应 / err ─────────────────────── │
 │ ── {"v":1,"id":"v1","cmd":"version"} ►│   ③ 可选：版本/能力复核
 │ 关闭 stdin                            │   ④ 代理退出
```

硬性规则：

- **握手必做**：会话第一个请求必须是 `hello`，超时 **3000 ms**。超时 → `degraded_reason=pyagent_unavailable`，**重试不超过 1 次**（C-4）。
- **能力门**：`hello.data.cmds` 不含 `profile` → 本会话禁止发 `profile`，主机置 `measurement: unavailable`。
- **id 唯一**：`id` 由主机生成，会话内唯一，匹配 `^[A-Za-z0-9._-]{1,32}$`；响应必须原样回带。重复 id / 未知 id → `protocol` 错误。
- **顺序响应**：代理不得并发回包；响应 `id` 与队首不匹配 → `protocol` 错误并杀进程。
- **退出**：主机优先关闭 stdin；代理 200 ms 内未退出则 SIGTERM，再 200 ms 后 SIGKILL。

## 3. 请求（host → agent）

| 字段 | 类型 | 必填 | 约束 | 说明 |
|---|---|---|---|---|
| `v` | int | ✅ | 必须 `1` | 不支持 → `protocol` |
| `id` | string | ✅ | `^[A-Za-z0-9._-]{1,32}$`，会话内唯一 | 请求关联 id |
| `cmd` | enum | ✅ | **`hello` \| `profile` \| `version`** | 命令集以 C-4 为准 |
| `target` | string | profile 必填 | 相对路径；禁止绝对路径/盘符/`..`；≤1024 字符 | 被测入口（相对扫描根） |
| `budget_ms` | int | 可选 | `100..60000`，缺省 `5000` | 预算；到期由主机杀进程（§5） |
| `collect` | array | 可选 | 元素 ∈ `cProfile` \| `tracemalloc`；≤2 项；缺省 `["cProfile"]` | 采集器 |

### 3.1 命令语义

| cmd | 语义 | 必带字段 | 允许响应 |
|---|---|---|---|
| `hello` | 握手/能力探测；不执行用户代码 | 无 | `ok:true` + `data` |
| `profile` | 在预算内运行目标并采集 | `target` | `ok:true`（可 `data.partial=true`）或 `err` |
| `version` | 版本/协议复核 | 无 | `ok:true` + `data` |

### 3.2 请求拒绝

| 情形 | 错误码 |
|---|---|
| 非 JSON / 多 JSON / 非对象 / 帧超限 | `protocol` |
| `v != 1` | `protocol` |
| 未知 `cmd` | `unsupported_target` |
| `target` 绝对路径 / 含 `..` / 超出扫描根 / 语言不支持 | `unsupported_target` |
| `budget_ms` / `collect` 越界 | `protocol` |

## 4. 响应（agent → host）

### 4.1 成功

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `v` | int | ✅ | `1` |
| `id` | string | ✅ | 与请求一致 |
| `ok` | bool | ✅ | `true` |
| `data` | object | ✅ | 按 `cmd` 定义，见 §4.2 |

**`profile.data`（C-4 冻结）**

| 字段 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `wall_ms` | int | ≥0 | 目标执行墙钟毫秒 |
| `top` | array | **≤20 项**，按 `cum_ms` 降序 | 热点列表 |
| `top[].func` | string | ≤128 字符，单行 | 函数标识 |
| `top[].cum_ms` | number | ≥0 | 累计耗时 |
| `top[].ncalls` | int | ≥1 | 调用次数 |
| `peak_mem_kb` | int \| null | ≥0 | 未采集/不可用为 `null` |
| `partial` | bool | 可选，缺省 `false`（**v1.1 增量**） | `true` 表示结果不完整但可用 |

**`hello.data` / `version.data`（v1.1 增量，C-4 未冻结其形状）**

```json
{"agent_version":"0.1.0","python":"3.11.9","cmds":["hello","profile","version"]}
```

`version.data` 额外含 `protocol: "1"`。

> **禁止伪造**：未采集的指标必须是 `null` 或缺失，**不允许填 0**。0 是有效测量值，会污染下游预算判定。

### 4.2 失败

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `v` | int | ✅ | `1` |
| `id` | string | ✅ | 与请求一致（主机合成记录可为被杀请求的 id） |
| `ok` | bool | ✅ | `false` |
| `err` | object | ✅ | `{code, message}` |
| `err.code` | enum | ✅ | `timeout` \| `oom` \| `unsupported_target` \| `protocol` \| `internal` |
| `err.message` | string | ✅ | 英文、单行、≤200 字符、不含绝对路径 |
| `synthetic` | bool | 可选（**v1.1 增量，仅主机**） | 主机侧合成记录标记；代理不得发送 |

## 5. 四类消息（budget / timeout / error / degraded）

| 类别 | 触发方 | 线上形态 | 判定与动作 |
|---|---|---|---|
| **budget** | 主机 | `ok:false` + `err.code=timeout`（`synthetic:true`） | 请求 `budget_ms` 到期：主机**必须杀进程**（Windows 结束进程树），并在 **≤100 ms** 内产出 `err.code=timeout`；不得无限等待 |
| **timeout** | 主机 | 同上，或握手超时 | 首次 `hello` 超时默认 **3000 ms** → `degraded_reason=pyagent_unavailable`，重试 ≤1 次；`profile` 硬超时 = `budget_ms`（C-4），不再叠加宽限 |
| **error** | 代理/主机 | `ok:false` + `err` | 按 §5.1 分级：协议类终止会话；业务类仅本次降级；`err.message` 单行、≤200、英文、无绝对路径 |
| **degraded** | 主机（能力） | YAML `capabilities` | 代理崩溃/被杀软删除/架构不符/解包失败 → `analyze` 继续静态模式；`measurement=degraded`（或 `unavailable`）+ 冻结的 `degraded_reason`；退出码不得为 5（除非用户显式 `--no-degrade`） |

- **degraded 与 error 的区别**：能给出部分可用数据时用成功响应 + `data.partial=true`，**不得**用错误码丢掉可用结果；完全不可用时才由主机写降级能力。
- **YAML `degraded_reason` 是闭集**（C-1 冻结）：`pyagent_unavailable` / `no_runtime_metrics_imported` / `pyagent_timeout` / `arch_mismatch`。协议码 → YAML 原因映射见 §5.2。

### 5.1 错误码表

| code | 触发 | 会话 | 主机动作 | YAML `degraded_reason` |
|---|---|---|---|---|
| `timeout` | 预算到期 / 握手超时 | **终止**（进程被杀） | 杀进程；本次测量缺失 | `pyagent_timeout`（握手超时用 `pyagent_unavailable`） |
| `oom` | 内存/CPU 超上限 | **终止** | 杀进程；本次测量缺失 | `pyagent_unavailable` |
| `unsupported_target` | 未知 cmd / 语言或目标不支持 | 继续 | 丢弃该请求 | `pyagent_unavailable` |
| `protocol` | 非法帧 / 版本不符 / id 不匹配 | **终止** | 杀进程；降级 | `pyagent_unavailable` |
| `internal` | 代理内部异常 | 继续（代理存活） | 丢弃该请求 | `pyagent_unavailable` |

> `arch_mismatch` 由主机在启动前判定（二进制架构与平台不符），不经过协议。

## 6. 资源上限（C-4 冻结）

| 项 | Linux / macOS | Windows |
|---|---|---|
| 地址空间 | `RLIMIT_AS = 2 GiB` | Job Object 内存上限 2 GiB |
| CPU 时间 | `RLIMIT_CPU = ceil(budget_ms/1000)+1` 秒 | Job Object `PerJobUserTimeLimit` 同值 |
| 预算到期 | SIGKILL（≤100 ms 内产出 `timeout` 记录） | `TerminateProcess`（进程树） |
| 子进程 | 代理不得再 fork | 不得创建子进程 |
| 文件写入 | 只允许临时目录；不得写被测仓库 | 同左 |

代理侧必须：捕获异常转 `internal`（不把 traceback 打 stdout）；不读凭据环境变量；不联网；不跨会话缓存。

## 7. 样例

NDJSON（可直接逐行解析）位于 `spec/examples/agent-protocol/`；T-11 核对用的 JSON 样例位于 `spec/examples/agent/`（2 组请求/响应）。

| 文件 | 覆盖 | 帧数 |
|---|---|---|
| `01-ok.ndjson` | 2 组：`hello` → 成功；`profile` → 成功 | 4 |
| `02-budget-timeout.ndjson` | budget 到期 → 主机合成 `timeout` | 2 |
| `03-degraded.ndjson` | `profile` → 成功但 `partial=true`、`peak_mem_kb=null` | 2 |
| `04-error.ndjson` | `profile` → `unsupported_target` | 2 |

```json
{"v":1,"id":"h1","cmd":"hello"}
{"v":1,"id":"h1","ok":true,"data":{"agent_version":"0.1.0","python":"3.11.9","cmds":["hello","profile","version"]}}
{"v":1,"id":"p1","cmd":"profile","target":"app.py","budget_ms":5000,"collect":["cProfile","tracemalloc"]}
{"v":1,"id":"p1","ok":true,"data":{"wall_ms":1830,"top":[{"func":"parse_rows","cum_ms":1120,"ncalls":1}],"peak_mem_kb":41230}}
```

```json
{"v":1,"id":"p2","cmd":"profile","target":"worker.py","budget_ms":2000,"collect":["cProfile"]}
{"v":1,"id":"p2","ok":false,"synthetic":true,"err":{"code":"timeout","message":"agent killed at budget 2000 ms after 2003 ms"}}
```

```json
{"v":1,"id":"p3","cmd":"profile","target":"api/server.py","budget_ms":5000,"collect":["cProfile","tracemalloc"]}
{"v":1,"id":"p3","ok":true,"data":{"wall_ms":840,"top":[],"peak_mem_kb":null,"partial":true}}
```

```json
{"v":1,"id":"p4","cmd":"profile","target":"generated.jsx","budget_ms":5000,"collect":["cProfile"]}
{"v":1,"id":"p4","ok":false,"err":{"code":"unsupported_target","message":"target language is not supported"}}
```

## 8. 与 C-4 / 设计 §4.2 的字段对照

| C-4 冻结项 | 本协议 | 一致性 |
|---|---|---|
| `v/id/cmd/target/budget_ms/collect` | 同 | ✅ |
| `cmd ∈ {hello, profile, version}` | 同 | ✅ |
| 成功 `v/id/ok=true/data` | 同 | ✅ |
| `profile.data = {wall_ms, top≤20, peak_mem_kb}` | 同（`top` 按 `cum_ms` 降序） | ✅ |
| 失败 `v/id/ok=false/err{code,message}` | 同 | ✅ |
| `code ∈ {timeout, oom, unsupported_target, protocol, internal}` | 同 | ✅ |
| budget 到期主机 SIGKILL 且 ≤100 ms 产出 `timeout` | §5 | ✅ |
| 握手超时 3000 ms、重试 ≤1 | §2 | ✅ |
| 降级由主机写 YAML `capabilities` | §5 / §5.2 | ✅ |

**增量字段登记（v1.1，属 MINOR，需架构师联署）**：`synthetic`（主机）、`data.partial`（代理）、`hello/version.data` 形状。均为可选，旧消费者忽略即可；不改变 C-4 既有字段语义。

## 9. 兼容与版本

- `v` 只在破坏性变更时递增；新增可选字段保持 `v:1`。
- 主机遇 `v>1` 响应 → `protocol` 终止会话（不尝试兼容解析）。
- 代理不支持某 `collect` 项：不得报错，返回成功 + `data.partial=true` + 对应指标 `null`。
- 不做身份认证（本机子进程，继承父进程权限）；不监听端口、不做 IPC socket。
- 未识别字段必须忽略；未知 `cmd` 必须回 `unsupported_target`（不得静默成功）。

## 10. QA 可断言的契约（供 T-16/T-17）

1. `01-ok.ndjson` 逐行可 `JSON.parse`；请求/响应 `id` 一一对应且顺序一致；`top` 长度 ≤20。
2. `02-budget-timeout.ndjson`：`ok=false`、`synthetic=true`、`err.code=timeout`；记录在预算到期后 ≤100 ms 落地（用主机日志时间戳断言）。
3. `03-degraded.ndjson`：`ok=true`、`data.partial=true`、`peak_mem_kb=null`（**不得**用 0 冒充）；主机据此写 `measurement=degraded`、`degraded_reason=no_runtime_metrics_imported`。
4. `04-error.ndjson`：`err.code=unsupported_target`；会话可继续（后续请求仍能成功）。
5. 非法 NDJSON（多行/空行/非对象/超 1 MiB）→ 主机不 panic，`protocol` 终止会话并降级，`analyze` 退出码仍为 0/1。
6. slim 变体（无 pyagent）→ `measurement: unavailable`、`degraded_reason: pyagent_unavailable`，退出码 0。
7. `hello` 3000 ms 无响应 → `pyagent_unavailable`，重试 ≤1 次（用假代理断言尝试次数）。

## 11. 联署与变更

| 角色 | 范围 | 状态 | 日期 |
|---|---|---|---|
| 架构师 | §0 约束、§5 四类消息、§6 资源上限、§9 版本策略 | **待签**（12-28 20:00 前回执） | — |
| Rust 核心 | §1–§4 帧/信封/数据、§7 样例、§10 可断言项 | **已签**（v1.0） | 2026-12-27 |

变更规则（设计 §7.0.5 / T-11 §5）：字段增删需**架构师 + Rust 核心联署**，并在本文件 `changelog` 记录；冻结后只允许新增可选字段（MINOR），不得改既有字段语义或错误码含义。

### changelog

- 2026-12-27：v1.0 首版，与 T-11 C-4 对齐：命令集 `hello/profile/version`、错误键 `err`、5 个错误码、`top ≤20`、预算到期主机 SIGKILL + `timeout` 记录、握手 3000 ms 重试 ≤1。
- 2026-12-27：登记 v1.1 增量可选字段 `synthetic`、`data.partial`、`hello/version.data` 形状（待架构师联署）。
