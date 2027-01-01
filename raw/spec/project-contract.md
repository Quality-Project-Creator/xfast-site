# C-5 项目契约（project-contract）v1.0.0-draft

> **状态**：draft，随 CR-010 评审。签定后才能作为 beta.1 的硬输入。
> **机读定义**：`spec/project-contract.schema.json`（唯一权威）。本文件只解释**语义**与 schema 表达不了的规则。
> **一句话**：没有契约，工具不扫描、不推断、不优化——直接拒绝。

---

## 1. 读取顺序（硬约束）

```
0. locate: ./xfast.project.json → --contract <path> → XFAST_CONTRACT env
1. parse + JSON Schema 校验       失败 → exit 64，输出 E-C5-xx
2. VR1–VR7 语义校验               失败 → exit 64
3. 契约版本闸：schema_version=="1.0"   否则 exit 65（不做兼容猜测）
4. 冻结只读快照（指纹 sha256），后续阶段只读快照，不二次读盘
5. 进入 inventory 扫描
```

**禁止行为**：契约缺失时用默认值继续；`schema_version` 不匹配时「尽力解析」；以 `scale_hint` 替代实际扫描。

---

## 2. 各段语义

### 2.1 `project`

| 字段 | 语义 | 注意 |
|---|---|---|
| `id` | 稳定标识，用于产物命名与基线归档 | 变更即视为不同项目，基线不继承 |
| `root` | 项目根 | 必须真实存在；`..` 逃逸直接拒（VR2） |
| `language` | 主语言 | `mixed` 时规则集取并集，`monorepo` 由 Q-06 另行处理 |
| `vcs` | `git` 时允许用 commit 作为基线锚点；`none` 时基线只能用时间戳 | — |
| `scale_hint` | 仅调度初值 | **不得**据此跳过扫描或直接定档 |

### 2.2 `commands`

- `build` / `test` **必填**：它们是「优化是否可信」的唯一证据来源。
- `expect_exit` 支持整数或数组：`pytest` 无测试时返回 5，属正常，需 `[0,5]`。
- `timeout_s` 缺省 600，硬上限 3600；超时记为 `E-CMD-TIMEOUT`，该阶段结论标 `unverified`。
- `env` 最多 64 项，仅追加不覆盖父进程（避免把 CI 变量意外改掉）。

### 2.3 `entrypoints`

- `kind` 决定探针：`cli`→执行+退出码；`http`→起服务+健康检查；`lib`→仅符号存在性；`worker`→起停+一次空转；`bench`→按 bench 口径。
- `hot=true` 只提升优化候选优先级，**不改变任何规则判定**（否则 golden 会漂移）。
- `probe.timeout_s` 缺省 30；探针失败不阻断分析，只使该入口相关 patch 标 `unsafe`。

### 2.4 `bench`

- 有 `bench` 段 → 性能声明必须引用 `metric`；无 → **禁止声称性能改进**（可报结构性发现与静态估算，须标 `estimated=true`）。
- `samples ≥ 3`（建议 7）、`warmup ≥ 0`，统计用中位数 + MAD，禁用均值（抗离群）。
- `regression_budget_pct` 默认 5：改后劣化超过它即判 `unsafe`，即使功能测试全绿。

### 2.5 `scope`

| 字段 | 默认 | 语义 |
|---|---|---|
| `allowed_paths` | 空=全仓（受禁区约束） | glob，`**` 跨目录 |
| `forbidden_paths` | **必填非空** | 优先级高于 `allowed_paths`；命中即丢弃 patch，记 `blocked_by_scope` |
| `max_files_changed` | 不限 | 超出则按 impact 降序截断，并标 `truncated=true` |
| `max_diff_lines` | 不限 | 同上 |
| `allow_dependency_change` | `false` | 为 false 时锁文件变更即 `unsafe` |
| `allow_public_api_change` | `false` | 为 false 时导出符号变化即 `unsafe` |
| `allow_test_edit` | `false` | 为 false 时改动测试文件即 `unsafe`——**改测试后「通过」不再是证据** |

### 2.6 `constraints`

- `budget_wall_s`：整个 pipeline 的硬墙（默认 600，上限 7200）。触墙 → 立即收敛输出 `partial=true`。
- `max_tier`：用户降档权，工具只能取 `min(自动定档, max_tier)`。
- `network`：`deny` 时任何联网命令记 `E-C5-NET` 并使相关结论 `unverified`。
- `workers`：上限，实际取 `min(workers, cpu_cores, 4)`，被夹紧时输出 `clamped=true`。

### 2.7 `baseline`

存在时：改进声明必须相对 `baseline.metrics`；不存在时：只能报「相对本次测量（不可比）」。**禁止跨项目借用基线。**

---

## 3. 规则 VR1–VR7

| ID | 规则 | 失败码 | 级别 |
|---|---|---|---|
| VR1 | `allowed_paths` 与 `forbidden_paths` 无字面/前缀重叠 | E-C5-01 | 拒绝 |
| VR2 | `root` 存在、是目录、解析后无 `..` 逃逸 | E-C5-02 | 拒绝 |
| VR3 | `commands.*.cwd` 落在 `root` 内 | E-C5-03 | 拒绝 |
| VR4 | `entrypoints[].path` 存在（`kind=lib` 时允许缺失，由 probe 决定） | E-C5-04 | 拒绝 |
| VR5 | 有 `bench.metric` 则须有 `commands.bench` 或可复现 `bench.dataset` | E-C5-05 | 拒绝 |
| VR6 | `workers > cpu_cores` → 夹紧并 `clamped=true` | W-C5-01 | 警告 |
| VR7 | 合规目录（`spec/**`、`licenses/**`、`.github/**`）命中 `forbidden_paths` 时不得被删除 | E-C5-06 | 拒绝 |

---

## 4. 错误码

| 码 | 含义 | 退出码 |
|---|---|---|
| E-C5-01…06 | VR 校验失败 | 64 |
| E-C5-07 | JSON 解析失败 / schema 校验失败 | 64 |
| E-C5-08 | `schema_version` 不匹配 | 65 |
| E-C5-09 | 契约文件找不到 | 66 |
| E-CMD-TIMEOUT | 命令超时 | 非致命（该阶段 `unverified`） |
| E-C5-NET | `network=deny` 却发生联网 | 非致命（该结论 `unverified`） |

退出码与 v1.0 既有码不冲突（v1.0 用 0/1/2，本文用 64–66，遵循 sysexits 习惯）。

---

## 5. 示例

见 `spec/examples/project-contract/`：

| 文件 | 期望 |
|---|---|
| `valid/min.json` | PASS（仅必填 + scope 禁区） |
| `valid/full.json` | PASS（含 bench/baseline/constraints） |
| `invalid/no-forbidden.json` | FAIL：`'forbidden_paths' is a required property`（已实测） |

复跑：

```bash
python3 - <<'PY'
import json,glob
from jsonschema import Draft202012Validator
v=Draft202012Validator(json.load(open('spec/project-contract.schema.json')))
for f in sorted(glob.glob('spec/examples/project-contract/*/*.json')):
    e=list(v.iter_errors(json.load(open(f))))
    print(f.split('/')[-2], f.split('/')[-1], 'PASS' if not e else 'FAIL:'+e[0].message[:60])
PY
```

期望输出：`invalid no-forbidden.json FAIL:...`、`valid full.json PASS`、`valid min.json PASS`。

---

## 6. 待签字项

| 项 | 决策人 | 默认 |
|---|---|---|
| `forbidden_paths` 必填非空 | 产品 | 采纳，不许放宽 |
| `allow_test_edit` 默认 false | 测试 | 采纳 |
| 退出码 64–66 段位 | Rust 核心 | 采纳（不与 0/1/2 冲突） |
| 是否支持 monorepo 多契约 | 架构师 | beta.1 不支持（Q-06） |
