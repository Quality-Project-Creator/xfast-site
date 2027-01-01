# T-11 契约评审与冻结记录（4 份契约 + 变更规则）

| 项 | 值 |
|---|---|
| 任务 | T-11 契约评审与冻结公告（任务板 D2 收口） |
| 负责人 | 架构师（签发）；Rust 核心 / 模型（联署，见 §7） |
| 截止 | 2026-12-29 10:00（GMT+8） |
| 交付/冻结时刻 | **2026-12-27 17:45（提前冻结；早于截止，不改变任何判据）** |
| 状态 | **已生效（C-1/C-2/C-4 = frozen 1.0.0；C-3 = frozen 1.1.0，CR-005）** —— 逐份核对证据见 §3 |
| 验收对照 | 四份均标注 frozen 版本号（§1/§4）；CR 流程可查（§5，对应设计文档 §7.0.5 第 909–921 行） |
| 冻结语义 | 自本记录生效起：**只增字段，不改语义**（设计 §7.3「10:00 G0 契约冻结」） |
| 基线 | 设计文档 v1.0（sha256 `329b9247…2cf1da`） |

---

## 1. 冻结对象与版本号

| # | 契约 | 冻结版本 | 交付文件（owner） | SHA-256（冻结快照 18:25） | 冻结依据 |
|---|---|---|---|---|---|
| C-1 | YAML v1 输出契约 | **frozen 1.0.0** | `spec/yaml-v1.schema.json` + `spec/examples/{valid,invalid}/*.yaml` + 参考校验器 `spec/tools/validate_yaml_contract.py`（T-07，Rust 核心） | `b30dbf0f…16d82661c`（schema）<br>`b21bf9c9…`（校验器，18:50 快照） | §4.5、§4.6、§4.4 |
| C-2 | Rule IR 契约 | **frozen 1.0.1**（1.0.0 → 1.0.1：CR-008 增 `prefer_removal_over_extraction` 枚举值，纯增量；X-3 补 `x-xfast-contract` 元数据） | `spec/rule-ir.schema.json` + `spec/rule-ir-validation.md`（T-08，模型） | `47d8c1d8…5a245`（X-3 后刷新） | 附录 B、§1.3、§5.5 |
| C-3 | `.xfd` 模型头契约 | **frozen 1.1.0**（CR-005：512B / R01–R18） | `spec/xfd-header.md`（T-09，模型 + 架构师） | `e6b808b0…576aeb` | §5.9、§4.1、§5.4 |
| C-4 | Agent NDJSON 协议 | **frozen 1.0.0**（+ v1.1 增量已联署，见 §4 C-4） | `spec/agent-protocol.md` + `spec/examples/agent-protocol/*.ndjson`（T-10，架构师 + Rust 核心） | `838e2f5c…7bd5e37`（CR-009 后刷新） | §4.2、§3.4 |

**上游只读引用（不属于契约，但冻结时一并锁定指纹，防止"契约没变、依据变了"）**

| 文件 | SHA-256 | 作用 |
|---|---|---|
| `spec/facts-v0.md`（T-06b） | `5872c736…04f80047` | C-2 的 `predicate.fact` 取值域；C-1 的 `evidence.fact` 合法集合 |
| `spec/beta0-rules.md`（T-06） | `82bd4672…e7e72ff` | 12 条规则集（条数冻结） |
| `spec/corpus-manifest.yaml`（T-03） | `6881626c…b538ee2b`（19:25 刷新；`corpus.commit` 仍为 `7c180d90…`，C-3 绑定不变） | C-3 的 `corpus_*` 字段来源 |
| `spec/coverage.csv`（T-05） | `34fce125…db45a10a` | 覆盖率门禁的计数依据 |
| `spec/quality-gates.md`（T-17） | `2ece3bac…816aaea` | 引用 C-1/C-3 命令的门禁 |

> **指纹口径**：上表为 2026-12-27 **19:25 实测快照**，C-2 已于 X-3 后刷新为 `47d8c1d8…`；18:25 的旧值（C-2 `77ff77e7…`、T-03 `bba8bc19…`）随 CR-008、X-3 与 T-03 更新作废。此后再有任何字节变化 → 按 §5 走 CR 并在契约文件头 `changelog` 记一行；`yaml-v1.schema.json` 在 18:00 前后曾被回退过一次（`budget.status` 从 `pass/warn/exceed/unknown` 回退为 `within/exceed/unknown`），属冻结前收敛，不计为变更。

复算命令：

```bash
cd /home/user/xfast
sha256sum -c <(cat <<'EOF'
b30dbf0f825a0c78b5e13f82f68bcb808c5bffc47cf7ef8eb772f4716d82661c  spec/yaml-v1.schema.json
47d8c1d8773a3561887bf25e99194d916c7c7190e2dbdac3fcb6460eecd5a245  spec/rule-ir.schema.json
e6b808b0dc855ea9654af505f6baf0615cc24715578466371c6428ca96576aeb  spec/xfd-header.md
838e2f5cfdb1c6089ac55a9142db03ede5c28bf67745f61b9c84235877bd5e37  spec/agent-protocol.md
5872c73633c95608422011d03324591f44ade7d82b892a5b5bee1d8904f80047  spec/facts-v0.md
EOF
)
```

**版本号规则**：`MAJOR.MINOR.PATCH`。PATCH = 纯纠错（不改字段/值域）；MINOR = 新增**可选**字段；MAJOR = 语义变更/删字段/值域收窄 —— 需"架构师 + owner"联署，且 **01-01 当天禁止 MAJOR**（窗口内没有重跑 golden 的余量）。

---

## 2. 冻结口径（判定"增字段"与"改语义"的唯一标准）

| 判定 | 允许（记 PATCH/MINOR，写文件头 `changelog`） | 需 CR（架构师 + owner 联署） |
|---|---|---|
| 新增**可选**字段（旧消费者忽略即可） | ✅ | — |
| 新增顶层键（YAML/协议信封） | ❌ | ✅ 顶层键序固定，插入即破坏逐字节基线 |
| 字段改名/改类型/删字段 | ❌ | ✅ MAJOR |
| 枚举**新增值** | ❌（消费者必须有明确未知值语义） | ✅ |
| 枚举值收窄 | ❌ | ✅ MAJOR |
| 必填 ↔ 可选 互换 | ❌ | ✅（必填→可选属放宽，需 CR；可选→必填当天禁止） |
| 排序键/键序/缩进/转义 | ❌ | ✅ 直接破坏 QG1 |
| 文案/示例/错别字 | ✅ | — |

**"只增字段不改语义"的可执行定义**（三条同时成立）：①diff 只新增可选键；②已有键的名字/类型/必填性/值域零变化；③同输入两次运行仍逐字节相同（QG1 复跑无新 diff）。

---

## 3. 冻结核对（本次实际执行，非声明）

### 3.1 核对命令与结果

| # | 核对项 | 命令 | 实测结果 |
|---|---|---|---|
| V1 | 两份 schema 可解析 | `python3 -c "import json;json.load(open('spec/yaml-v1.schema.json'));json.load(open('spec/rule-ir.schema.json'))"` | 通过（`$id`：`urn:xfast:yaml:v1`、`https://xfast.tools/schemas/rule-ir/1.0.1`；均为 2020-12） |
| V2 | C-1 正例通过 + 反例按声明原因被拒 + 键序/排序/计数不变量 | `python3 spec/tools/validate_yaml_contract.py --self-check` | **`15/15 contract examples behave as declared`**（3 valid PASS；12 invalid 分别以 SCHEMA/ORDER/SORT/COUNT 被拒，与 `EXPECTED_REJECT` 期望一致） |
| V3 | C-2 样例校验（独立复跑，不引用 T-08 记录） | `Draft202012Validator(rule-ir.schema.json)` 对 9 条 `rule-src/samples/*.rule.yaml` + 3 条 `advisory/samples/*.yaml` | **12/12 PASS**（无 `additionalProperties` 违规，`conflicts` 组—策略条件约束生效） |
| V4 | C-4 样例帧可解析 | 逐行 `json.loads` 四个 `.ndjson` | 4 文件全通过（帧数 4/2/2/1） |
| V5 | C-3 头字段与拒载判据完备性 | 字段级静态断言 + 计数 | 512B 头（0–255 used / 256–511 reserved）+ 段表@512；`magic/format_version/header_size/endianness/schema/model_id/min_tool_version/corpus_*/nodes/section_count/checksum_algo/payload_crc32c/payload_sha256/dataset_hash/header_crc32c` 全定义；拒载 **R01–R18** 共 18 条、错误标识 8 个闭合集（`grep -c '^| R[0-9]'` = 18） |
| V6 | 契约与上游一致 | `facts-v0.md` 的事实名 vs C-2 样例 `predicate.fact` | 抽样一致（`js.await.*`、`react.import.*`、`web.is_lcp_candidate` 等均在冻结表内；Rust 核心负责实现期全量比对） |

**G0 语义映射**：V1–V6 即 01-01 10:00 G0 门的冻结前身。G0 当天只做**复跑**，不做重新设计。

### 3.2 冻结核对中吸收的差异（相对架构师 12-27 初稿的冻结卡）

> 性质：这些差异在**冻结动作内**被核对并采纳，属 1.0.0 的定稿内容，**不是冻结后的变更**（因此不产生 CR）。冻结生效之后再出现同类变更，一律按 §5 走 CR。

| # | 契约 | 初稿冻结卡 | 交付稿实际（18:25 快照） | 裁定 |
|---|---|---|---|---|
| A-1 | C-1 | `findings[]` 10 个键 | 11 个键：末位增 `advisory`（可选 bool，缺省 false） | **采纳**：B/C 级"仅建议"需显式标记；可选字段，旧消费者无感 |
| A-2 | C-1 | `suppressed[].location` = `{file,line,column}` 全必填 | `column` 可选（`file`+`line` 必填） | **采纳**：抑制项常无列信息；不改变已有字段语义 |
| A-3 | C-1 | `summary.by_severity` 省略零值键 | 省略零值键，且**出现的档位必须 ≥1**（`minimum: 1`） | **一致 + 加严**：显式写 `0` 与"省略"只能取其一，消除歧义；与设计 §4.5 示例（只列 critical/high）吻合 |
| A-4 | C-1 | `budget.status ∈ {within, exceed, unknown}` | 同左 | **一致**（冻结前曾短暂出现 `pass/warn/exceed/unknown`，已回退；回退发生在冻结动作内，不计变更） |
| A-5 | C-1 | `capabilities.analysis ∈ {full, partial}` | 同左 | **一致**（"关键能力不可用"由退出码 5 + `measurement: unavailable` 表达） |
| A-6 | C-2 | 必填 `id/version/source/impact/predicates/payload`；无 `kind/channel` | 必填增 `kind`{rule,advisory,route}、`channel`{a,b,c,d}、`applies_to`、`impact_weight`、`automation`、`provenance`；可选 `guards/verify/conflicts/precedence` | **采纳**：四通道与 advisory/route 形态必须可区分；c 通道"人工确认"由 `provenance.manual_confirmed + confirmed_by` 承载（T-04 验收项） |
| A-7 | C-2 | `conflicts = [{id, policy}]`，policy 四值 | `conflicts = [{group, rule, policy, resolution, evidence?}]`；`group` 五值对应 §1.3 五组；`policy ∈ {prefer_stricter, prefer_higher_impact, prefer_fact_branch, platform_isolation, degrade_measurement}`（CR-008 增第 6 值 `prefer_removal_over_extraction`，`memoization` const 同步，frozen 1.0.1），并以 `allOf` **强制组—策略对应** | **采纳（更优）**：冲突"属于哪组、怎么裁、依据是什么"进入契约；写错组—策略直接被 schema 拒绝，不依赖评审 |
| A-8 | C-2 | `predicates[]` 允许表达式串（`fact >= 2`） | 统一 `{fact, op, value, unit?}`，`op` 8 值 | **采纳**：结构化谓词才能编译成位测试/浮点比较（§5.4） |
| A-9 | C-4 | 命令 `{hello, profile, version}`；`err{code,message}`；5 个错误码 | 同左（与冻结卡一致） | **一致**；另登记三组 **v1.1 可选增量**（`synthetic` 主机侧、`data.partial` 代理侧、`hello/version.data` 形状），架构师已批、**Rust 核心已联署（2026-12-27，见 `spec/agent-protocol-cosign.md`）** → 见 §4 C-4 |
| A-10 | C-3 | 头长 256B + 拒载 R1–R7（7 条） | 模型侧实现稿：512B 头 + 18 条拒载判据 | **采纳 512B/18 条**（CR-005）：0–255 字段偏移语义不变，256–511 为 reserved（必须全 0）；18 条收敛为 **8 个错误标识**闭合集。理由：预留区使 v1 内补字段不必抬 `format_version`；拒载判据越细，负例测试越可证伪。**成本为零**（无已生成产物、无实现依赖 1.0.0），故按 S 级生效、`format_version` 不变 |
| A-11 | C-2 | "`predicates[].fact` 必须在 `facts-v0` 内"（无限定） | T-08 的 9 条样例含 rn/web/db/py/swift 事实，而 facts-v0 只覆盖 beta.0 的 React 45 键 | **采纳限定**（Rust 核心 X1）：该判据只约束 **beta.0 规则**（`applies_to.stack ⊆ {react,next}` 且 `channel ∈ {a,d}` 的 12 条）；非 React 样例允许引用 beta.1 事实，其事实表在 beta.1 冻结。**facts-v0 范围不放宽**（不得为通过校验而塞入非 React 键） |
| A-12 | C-2 | `policy` 枚举无 `prefer_removal_over_extraction` | 模型已按 CR-008 增该枚举值（`prefer_higher_impact` 保留，仅增不改） | **一致**；C-2 版本 1.0.0 → **1.0.1**（纯增量）。`x-xfast-contract` 已补（X-3 关闭，schema `47d8c1d8…5a245`），rule-ir 样例复核 **12/12** 通过、YAML 契约 **15/15** 通过 |
| A-13 | C-4 | 头表格写 `agent-protocol-v1.0（冻结候选）` + `状态：待架构师联署`（架构师实已签），且无 `frozen X.Y.Z` 字面 | 架构师改为 `frozen 1.0.0` + 正确状态行 + `x-xfast-contract` 元数据行（CR-009） | **已更正**：指纹 `ccc2bf1e…` → **`838e2f5c…7bd5e37`**；R-15（四份契约机器读版本）对 C-4 成立，语义零改动 |

### 3.3 附带修正项（不阻塞冻结，但必须在指定时点前关闭）

| ID | 内容 | owner | 截止 | 理由 |
|---|---|---|---|---|
| X-1 | `spec/examples/valid/*.yaml` 的 `run.model.id` 由 `xfd-react-0.8.0` 改为 `xfd-core-0.8.0` | Rust 核心 | 12-29 10:00 | **已完成（2026-12-27）**：valid 3 个 + invalid 12 个示例全量改为 `xfd-core-0.8.0`；YAML 契约自检 15/15。C-3 §3 要求 `run.model.id ≡ 头内 model_id`；设计 §5.9 明确 `xfd-core-0.8.0` |
| X-2 | ~~`by_severity` 四键必填 vs 设计示例~~ → **已消除**：现行为"省略零值键"，与 §4.5 示例一致 | 架构师 | 已裁定（A-3） | 不再需要额外裁定，示例可直接作为合法输出 |
| X-3 | ~~`spec/rule-ir.schema.json` 缺 `x-xfast-contract` 元数据块~~ → **已完成（2026-12-27）**：已补 `contract_id=C-2`、`name=rule-ir`、`version=1.0.1`、`status=frozen`、`frozen_at=2026-12-27`、`design_ref` 与两条 changelog（X-3 / CR-008）；`$id` 同步 `.../1.0.1`；runbook R-15 读取通过，rule-ir 12/12 | 模型 | ✅ 12-27 | G0 机器读版本号已可通过 |
| X-4 | ~~`xfd-header.md` 的模型联署位（段 ID、`leaf_payload` 编码）~~ → **已确认**（`docs/T-02-six-party-signoff.md` §3.1.1 条 1/2：段 ID `1–4`、leaf 用 string_table 的 u32 索引 + 定长 4×u32）；**段表偏移已更正**（§3.1.1 条 3：`[512,640)`、首段 `offset ≥ 640`；K-2b 关闭） | 模型 | ✅ 12-27 | 口径已统一，`modelgen`/`model` 无歧义 |
| X-5 | C-4 的 v1.1 增量（`synthetic`/`data.partial`/`hello.version.data`）核心联署 | Rust 核心 | 12-28 20:00 | **已完成（2026-12-27）**：Rust 核心已联署，证据见 `spec/agent-protocol-cosign.md`（10 帧校验、`synthetic` 仅主机、`partial` 语义、`version.data.protocol="1"`、v1.0.0 前向兼容）；实现可依赖、golden 可引用 |

---

## 4. 逐契约冻结卡（frozen 1.0.0，权威版本）

### C-1 YAML v1（frozen 1.0.0）

**顶层键序（11 键，位置敏感）**：`schema_version → tool → run → environment → capabilities → findings → budgets → metrics → verdict → summary → suppressed`
**必填**：除 `environment` 外全部（`environment` 仅 `--include-env` 时出现）。

| 结构 | 键 | 冻结要点 |
|---|---|---|
| `tool` | `name`(=`xfast`) / `version`(semver) / `corpus`(`<name>@<x.y.z>`) | 三者必填 |
| `run` | `id`(`sha256:`+64 hex) / `mode`{analyze,plan,apply,verify} / `target`(相对路径) / `stacks`[] / `offline` / `model{id,nodes,checksum}` | `target` 禁绝对路径与盘符；`model.id` 必须与 C-3 一致（X-1） |
| `capabilities` | `analysis`{full,partial} / `measurement`{full,degraded,unavailable} / `degraded_reason` | 任一非 full → `degraded_reason` 必填（schema `allOf` 强制）；`degraded_reason` 为**闭集**（`pyagent_unavailable` / `no_runtime_metrics_imported` / `pyagent_timeout` / `arch_mismatch`），新增需 CR |
| `findings[]` | `id`(`F-###`) / `rule` / `severity`{critical,high,medium,low} / `impact_source`(`skill#file#IMPACT`) / `confidence`[0,1] / `location{file,line,column}` / `evidence{fact,detail}` / `decision_path`(1–32 项) / `recommendation`(≤200 ASCII) / `patch{id,kind,template,safe}\|null` / `advisory?` | `decision_path` 非空（可解释性硬要求）；`patch=null` 表示无模板 |
| `budgets[]` | `metric` / `limit` / `declared_by`[]（≥1，**全部出处不得合并**）/ `observed`(number\|null) / `status`{within,exceed,unknown} | `declared_by` 是 §1.3 冲突一的表达；取更严者作 `limit` |
| `metrics` | 自由对象，键为点分小写，值为 number | 无导入时 `{}` |
| `verdict` | `keep[]` / `revert[]` / `ledger`(`.yaml` 相对路径) | beta.0 恒为空数组（不实现 apply/verify） |
| `summary` | `findings` / `by_severity`（**省略零值档位**，出现档位 ≥1） / `estimated_total_gain`{none,low,medium,high} | `summary.findings` 必须等于 `findings` 长度且等于各档之和（校验器 COUNT 不变量） |
| `suppressed[]` | `rule` / `location{file,line,column?}` / `reason`(snake_case) / `overruled_by` | 被抑制项**必须输出**（§1.3 设计结论） |

**排序与字符**：`findings[]`/`suppressed[]` 按 `(file,line,rule)` 升序；键名 `snake_case` 纯 ASCII；文案英文且 ≤200 字符；未识别键忽略（消费者侧）；stdout 只有 YAML（`---` ≤1 次）。

### C-2 Rule IR（frozen 1.0.0）

**必填**：`id` / `version` / `kind`{rule,advisory,route} / `channel`{a,b,c,d} / `source{skill,file,upstream_commit}` / `applies_to{stack[],min_version}` / `impact`{CRITICAL,HIGH,MEDIUM-HIGH,MEDIUM,LOW-MEDIUM,LOW} / `impact_weight` / `automation`{auto,advisory,import_only} / `predicates[]` / `payload` / `provenance`
**可选**：`guards[]`（任一为真即抑制）/ `verify{metric,direction,min_delta}` / `conflicts[]` / `precedence`

| 契约点 | 冻结规则 |
|---|---|
| `predicates` | AND 语义；`{fact,op,value,unit?}`；`op=exists` 可省 `value`；`fact` 取值见 A-11：**beta.0 规则**必须在 `facts-v0.md` 内，非 React 样例引用 beta.1 事实 |
| `kind=rule` | 强制 `verify` 与 `payload.patch_template/patch_safe` |
| `payload.message` | ≤200 字符英文；`message_key` 点分小写 |
| `conflicts[]` | `group ∈ {js_budget, memoization, lcp_loading, list_virtualization, measurement_priority}`（=§1.3 五组）；`policy` 受 `allOf` 约束（如 `js_budget ⇒ prefer_stricter`）；`resolution` 必填（人可读裁决） |
| `provenance` | `manual_confirmed=true` 时强制 `confirmed_by`（c 通道人工确认留痕） |
| 闭合性 | `additionalProperties: false`（未知键直接拒绝，防契约漂移） |

**§1.3 五组冲突可表达性**：①②③④由 `conflicts.group + policy + resolution` 表达；⑤（度量优先级）由 `measurement_priority ⇒ degrade_measurement` 表达，并与 C-1 的 `capabilities.measurement=degraded` 对齐。**验收：schema 已能拒绝"组—策略写错"的组合，不依赖人工 review。**

### C-3 `.xfd` 头（frozen 1.0.0，详表见 `spec/xfd-header.md`）

- 256 字节固定头 + 32 字节段表（4 段：fact_table / node_array(16 B/节点) / leaf_payload / string_table）。
- 头内自描述：`magic(XFD1)`、`format_version=1`、`header_size`、`endianness=0x01020304`、`schema=xfd-core-0.8`、`model_id=xfd-core-0.8.0`、`min_tool_version`、`corpus_{name,version,commit(40 hex)}`、`nodes`、`section_count`、`payload_crc32c`、`payload_sha256`、`dataset_hash`、`header_crc32c`。
- 拒绝加载 R1–R7（`model_bad_magic` / `model_unsupported_format` / `model_corrupt_header` / `model_requires_newer_tool` / `model_checksum_mismatch` / `model_truncated` / `model_corpus_mismatch`），一律退出码 4、stderr 一行、stdout 无 YAML。
- `xfast model verify` 输出固定一行：`model ok: <model_id> corpus <name>@<ver>#<commit> nodes=<n>`。

### C-4 Agent NDJSON（frozen 1.0.0，详表见 `spec/agent-protocol.md`）

- 传输：NDJSON/UTF-8 无 BOM，单帧 ≤ 1 MiB；stdout 仅协议帧；一次请求一次响应、**按序**返回；stdin EOF = 会话结束（200 ms 内退出）。
- 请求：`v=1` / `id`(`[A-Za-z0-9._-]{1,32}`) / `cmd ∈ {hello, profile, version}` / `target` / `budget_ms`(100–60000，缺省 5000) / `collect[] ⊆ {cProfile, tracemalloc}`。
- 响应：`ok:true` + `data{wall_ms, top[], peak_mem_kb}`，或 `ok:false` + `err{code,message}`；`code ∈ {timeout, oom, unsupported_target, protocol, internal}`。
- 四类消息可判定：**budget**（请求 `budget_ms` 到期 → 主机**必须**杀进程并 ≤100 ms 内产出 `err.code=timeout`）｜**timeout**（同上，或首次 `hello` 握手超时 3000 ms → `degraded_reason=pyagent_unavailable`，重试 ≤1 次）｜**error**（协议类终止会话，业务类仅丢弃该请求）｜**degraded**（主机侧写 `capabilities`；有部分结果时用 `data.partial=true`，不得用错误码丢弃可用结果）。
- 硬规则：首个请求必须 `hello`；`id` 会话内唯一、响应按序；stdout 仅协议帧；`degraded ≠ error`；`degraded_reason` 由主程序映射为 C-1 闭集，代理只发协议码。
- **v1.1 增量已联署（可选，架构师已批 / Rust 核心 2026-12-27）**：`synthetic`（主机侧合成记录标记）、`data.partial`（代理侧部分结果）、`hello.version.data` 形状。已生效：实现可依赖、golden 可引用（见 `spec/agent-protocol-cosign.md`）。

---

## 5. 变更规则（CR）与执行路径

依据：设计文档 §7.0.5（第 909–921 行），登记表 `design/cr-log.md`。

| 变更 | 审批 | 记录位置 | 有效期 |
|---|---|---|---|
| C-1…C-4 字段增删/值域变化 | **架构师 + Rust 核心**（C-2 涉及规则语义时加模型） | 契约文件头 `changelog` + `cr-log.md` | 自联署时刻生效 |
| 新增可选字段（MINOR） | 同上（4 小时内可异步答复，期间不阻塞实现） | 同上 | 当天允许，但不得触发 golden 重录 |
| 语义变更（MAJOR） | 同上 | 同上 | **01-01 当天冻结，不允许** |
| 用例/示例补充 | owner | 文件头 | 即时 |

**执行细则**

1. 冻结后改 `spec/*.schema.json` / `agent-protocol.md` / `xfd-header.md` 的 PR，CI 打 `CONTRACT CHANGE` 标签并 @ 架构师 + 核心（CODEOWNERS 实现，**非新门禁**）。
2. `changelog` 格式：`YYYY-MM-DD | CR-编号 | 版本 | 一行摘要 | 审批人`。
3. 实现侧以**本记录**为准；文件落后时修文件，不修冻结卡。
4. G0（01-01 10:00）之后，与冻结卡不一致的 schema 属于"实现缺陷"，不是"契约变更"。

---

## 6. 生效结论与残留风险

| 项 | 结论 |
|---|---|
| 四份是否齐备且可核对 | ✅ 齐备；V1–V6 全部通过（§3.1） |
| 是否标注 frozen 版本号 | ✅ C-1/C-2/C-4 = `frozen 1.0.0`；C-3 = `frozen 1.1.0`（CR-005） |
| CR 流程是否可查 | ✅ §5 + 设计 §7.0.5 + `design/cr-log.md`（CR-000…005） |
| 冻结时刻 | ✅ 2026-12-27 17:45 生效；C-3 于 18:40 经 CR-005 升至 1.1.0（不改变 G0 语义与任何判据） |
| 残留风险 | ①X-3 已关闭（`x-xfast-contract` 已补，R-15 通过）；②X-4 已关闭（段表 `[512,640)` 已在 T-02 §3.1.1 确认）；③X-5 已关闭（C-4 v1.1 增量已联署）；④T-18 `budget-assertions.md` 缺失（QG5 测法无依据）。X-1 已关闭 |

**顺延处置（若有人主张本冻结无效）**：按 §7.0.4「T-07~T-10 → T-11」规则，T-11 顺延将占用 D3 时间；本记录已在此刻关闭该风险，**不再接受"文件没写先口头冻结"以外的任何替代形式**（口头本就不成立）。

---

## 7. 联署与签发

| 角色 | 联署内容 | 状态 |
|---|---|---|
| 架构师 | 全部四份冻结卡、§3 delta 裁定（含 A-10/A-11）、§5 变更规则、C-4 的 v1.1 增量确认 | **已签（2026-12-27 17:45；18:40 追加 A-10/A-11 与 C-4 增量确认）** |
| Rust 核心 | C-1 键序与 `budget.status`、C-4 四类消息与错误码、CR-002（有条件同意）、X-1/X-3 修正、C-2 的 fact 范围限定（X1）、**C-4 frozen 1.0.0 + v1.1 增量（2026-12-27，见 `spec/agent-protocol-cosign.md`）** | **已签（2026-12-27 15:22；C-4 联署同日完成）** |
| 模型 | C-2 字段集与五组冲突映射、C-3 的 R01–R18 逐条映射与 `leaf_payload` 编码（CR-005）、**CR-008 的 policy 枚举（12-27 19:20 已确认并落 schema）**、X-3（元数据块仍缺） | **已签（C-2 1.0.1 / CR-008 确认）**；X-3 待补 |
| 测试 | §3.1 的 V2/V3/V4 命令可直接纳入 QG1/QG2 | 知会（T-17 时反馈） |

**联署合并说明（18:40）**：Rust 核心交接单 `spec/handoff-1228.md` 的 5 项待裁决已逐条落定 —— X1 → A-11（C-2 fact 范围限定）、X2 → C-4 v1.1 增量由架构师确认、X3 → 待 M0 08:05 骨架落库后接 P0、X4 → CR-002 已生效（`spec/dep-rules.md` §9）、X6 → 本记录 §3.1 V2 已改用 `spec/tools/validate_yaml_contract.py --self-check`（不再用 `check-jsonschema` 裸跑）。

**下游强依赖（不得绕过本记录）**：T-16 fixture 判据、T-17 的 QG1/QG2 命令、T-19 runbook 的 G0 与 12:00 冒烟段、T-26 开工确认的"契约冻结"绿项，均引用本记录版本号（C-1/C-2/C-4 = `frozen 1.0.0`，C-3 = `frozen 1.1.0`）。
