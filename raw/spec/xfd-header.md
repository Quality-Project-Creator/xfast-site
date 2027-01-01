# T-09 `.xfd` 模型头契约（frozen 1.1.0）

| 项 | 值 |
|---|---|
| 任务 | T-09（`.xfd` 头契约） |
| 负责人 | 模型 + 架构师（架构师签发；模型联署） |
| 冻结版本 | **frozen 1.1.0**（取代 12-27 17:xx 的 1.0.0 草案：头长 256→512、拒载判据 7→18） |
| 变更依据 | CR-005（`design/cr-log.md`）：模型侧实现稿按 512B/18 条设计，且 512B 预留区可避免早期 format bump；**无任何已生成产物或实现依赖 1.0.0**，故未走 MAJOR |
| 不变项 | `format_version` 仍为 `1`；`min_tool_version` 语义不变；`magic` 不变；0–255 的字段偏移与语义**完全不变** |
| 依据 | 设计 §5.9、§4.1、§5.4（16 字节节点）、§4.6（退出码） |
| 消费者 | `xfast-model`（加载 + 校验）、`xfast-modelgen`（产出）、`xfast model verify` |
| 关联 | YAML v1 `run.model{id,nodes,checksum}` 必须与本头一致（C-1）；`corpus_*` 与 `spec/corpus-manifest.yaml` 同源（C-3↔T-03） |

---

## 1. 冻结目标（设计 §5.9 四项能力）

| 设计判据 | 落地 |
|---|---|
| 能表达 `corpus` | `corpus_name` / `corpus_version` / `corpus_commit`（40 位全哈希） |
| 能表达 `nodes` | `nodes`(u32)，且必须 `= node_array.len / 16` |
| 能表达 `checksum` | `payload_crc32c`（快检）+ `payload_sha256`（强校验），覆盖 `[header_size, EOF)`；另有 `header_crc32c` |
| 能表达 `min_tool_version` | 16 字节 ASCII semver，工具版本更低即拒载 |
| 含拒绝加载判据 | **R01–R18 共 18 条** + 8 个错误标识 + 退出码 4（§4） |

---

## 2. 字节布局（v1，固定 **512** 字节头，小端）

> 规则：头内自描述；任何 offset/长度写在头或段表里；**禁止**写死平台常量或依赖编译器结构体布局。

### 2.1 used 区（0–255，与 1.0.0 完全一致）

| Offset | 字段 | 类型 | 长度 | 约束 |
|---:|---|---|---:|---|
| 0 | `magic` | ASCII | 4 | 必须 `XFD1` |
| 4 | `format_version` | u16 | 2 | 必须 `1` |
| 6 | `flags` | u16 | 2 | bit0=`has_dataset_hash`；其余位必须 0 |
| 8 | `header_size` | u32 | 4 | **必须 `512`** 且 8 字节对齐 |
| 12 | `endianness` | u32 | 4 | 必须 `0x01020304` |
| 16 | `schema` | ASCII | 16 | `xfd-core-0.8` |
| 32 | `model_id` | ASCII | 32 | `xfd-core-0.8.0`；★ 必须等于 YAML `run.model.id` |
| 64 | `min_tool_version` | ASCII | 16 | 形如 `0.8.0-beta.0` |
| 80 | `corpus_name` | ASCII | 32 | `performance-experts` |
| 112 | `corpus_version` | ASCII | 16 | `1.0.3` |
| 128 | `corpus_commit` | ASCII | 40 | 40 位十六进制（8 位短哈希不合法） |
| 168 | `nodes` | u32 | 4 | 节点总数 |
| 172 | `section_count` | u16 | 2 | v1 固定 `4` |
| 174 | `reserved0` | u16 | 2 | 必须 0 |
| 176 | `checksum_algo` | u32 | 4 | `2`=sha256（v1 唯一合法值） |
| 180 | `payload_crc32c` | u32 | 4 | 覆盖 `[header_size, EOF)` |
| 184 | `payload_sha256` | bytes | 32 | 覆盖 `[header_size, EOF)`；= YAML `run.model.checksum` |
| 216 | `dataset_hash` | bytes | 32 | fixture 标注集哈希；`flags.bit0=0` 时全 0 |
| 248 | `header_crc32c` | u32 | 4 | 覆盖 `[0, 248)` |
| 252 | `reserved1` | u32 | 4 | 必须 0 |

### 2.2 reserved 区（256–511）

| Offset | 长度 | 约束 |
|---:|---:|---|
| 256 | 256 | **必须全 0**；解析方不得依赖其内容，写入方不得使用（v1）。未来新增字段在此区内定义需 CR（MINOR），`header_size` 不变 |

### 2.3 段表（从 `header_size` = 512 开始，每条 32 字节，`section_count` 条）

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | u16 | `1`=fact_table｜`2`=node_array（16 B/节点，§5.4）｜`3`=leaf_payload｜`4`=string_table |
| `flags` | u16 | 保留，必须 0 |
| `offset` | u64 | 相对文件起点，≥ `header_size` 且 8 字节对齐 |
| `len` | u64 | 段长度，不得越界 |
| `crc32c` | u32 | 段级校验 |
| `pad` | u32 | 0 |

**节点区**：§5.4 的 `#[repr(C)] Node{op:u8,_pad:u8,fact:u16,rhs:f32,yes:u32,no:u32}`（16 B），BFS 顺序。

---

## 3. 与 YAML v1 / 语料的绑定

| 契约点 | 规则 |
|---|---|
| `run.model.id` | 逐字节等于头内 `model_id`（32 字节零填充截断后的值） |
| `run.model.nodes` | 等于头内 `nodes` |
| `run.model.checksum` | `sha256:` + 头内 `payload_sha256` 的 64 位十六进制 |
| `tool.corpus` | `<corpus_name>@<corpus_version>` |
| `impact_source` 溯源 | 由 `leaf_payload` + `string_table` 解析；头不重复存规则清单 |
| 语料一致性 | `xfast model verify` 复算 `spec/corpus-manifest.yaml` 规范哈希后与 `corpus_commit` 比对；不符即 R10 |

---

## 4. 拒绝加载判据（frozen：R01–R18；任一命中即拒，退出码 4）

> 失败形态：stderr **一行**（`<错误标识>: 一行原因`），stdout **不得**输出 YAML（§4.4）。

| # | 判据 | 错误标识 | 检测点 / 附加要求 |
|---|---|---|---|
| R01 | 文件长度 < `header_size`，或 `magic != XFD1` | `model_bad_magic` | 不读段表 |
| R02 | `format_version != 1` | `model_unsupported_format` | 一行提示支持的版本 |
| R03 | `endianness != 0x01020304` | `model_corrupt_header` | 明确"字节序/头损坏" |
| R04 | `header_crc32c` 不符 | `model_corrupt_header` | 重算 `[0,248)` |
| R05 | `header_size != 512` 或未 8 字节对齐，或 `header_size > 文件长度` | `model_corrupt_header` | 不接受"猜测的更大头" |
| R06 | `flags` 含未登记位，或 `reserved0/reserved1 != 0` | `model_corrupt_header` | 前向兼容**不**覆盖 flags |
| R07 | `schema` 不在工具支持列表 | `model_unsupported_format` | 输出支持列表（一行） |
| R08 | 工具 semver < `min_tool_version` | `model_requires_newer_tool` | 输出两端版本；不得"尽力加载" |
| R09 | `corpus_name`/`corpus_version` 与随包语料清单不符 | `model_corpus_mismatch` | 与 `corpus-manifest.yaml` 头字段比对 |
| R10 | `corpus_commit` ≠ 清单 commit（仅 `model verify` 场景） | `model_corpus_mismatch` | `analyze` 不阻断，只 verify 判失败 |
| R11 | `payload_sha256` 不符 | `model_checksum_mismatch` | — |
| R12 | `payload_crc32c` 不符 | `model_checksum_mismatch` | 快检失败即拒，不进入全量 sha256 |
| R13 | 任一段 `crc32c` 不符 | `model_checksum_mismatch` | 指明段 `id` |
| R14 | `section_count != 4`（且非已登记扩展） | `model_corrupt_section` | v1 只认 4 |
| R15 | 段 `id` 重复或存在未知 `id` | `model_corrupt_section` | 未知 `id` 一律拒（不静默跳过） |
| R16 | 段 `offset`/`len` 越界或未 8 字节对齐，或段间重叠 | `model_corrupt_section` | — |
| R17 | `node_array.len != nodes × 16` | `model_truncated` | 防止"声称的节点数"与负载不符 |
| R18 | `leaf_payload` / `string_table` 引用越界，或 `string_table` 非法 UTF-8 | `model_corrupt_section` | 规则 ID / 文案键 / 模板 ID 的索引必须落在段内 |

**错误标识闭合集（8 个）**：`model_bad_magic`｜`model_unsupported_format`｜`model_corrupt_header`｜`model_requires_newer_tool`｜`model_corpus_mismatch`｜`model_checksum_mismatch`｜`model_corrupt_section`｜`model_truncated`。新增需 CR。

**禁止的宽容行为**：忽略 `flags` 未知位；按 `header_size` 猜测；checksum 失败仍加载；`corpus` 缺失仍运行；未知段 `id` 静默跳过。任一发生，"模型确实来自这份 ZIP"即失效。

---

## 5. `xfast model verify` 输出契约

```
model ok: xfd-core-0.8.0 corpus performance-experts@1.0.3#7c180d9044c9ae2b442b567aad4e42a28dd5ed62 nodes=1842
```

| 场景 | 输出 | 退出码 |
|---|---|---|
| 通过 | 上面一行（stdout） | 0 |
| 头/校验/段失败 | `model verify: <错误标识>: <一行原因>`（stderr） | 4 |
| 语料不符 | `model verify: model_corpus_mismatch: corpus commit <a> != manifest <b>`（stderr） | 4 |

`--format json`：`{"ok":true,"model":{...},"corpus":{...}}`（字段同上，便于 CI 断言）。

---

## 6. 版本与兼容

| 变更 | 处理 |
|---|---|
| 在 256–511 预留区新增字段 | MINOR（CR）；`header_size` 不变，旧解析方忽略 |
| 扩 `section_count` 增段 | MINOR（CR）；R14 放宽为"≥4 且含已登记 id" |
| 改既有字段偏移/语义、改 `magic`/`header_size` | MAJOR：抬 `format_version` + `min_tool_version` |
| 模型与规则库版本 | 同版本绑死（§5.9）：`xfd-core-0.8.0` ↔ `performance-experts@1.0.3` |

---

## 7. 校验方法（可复制）

```bash
# 1) 头字段自查（512B / R01–R06 的最小实现）
python3 - <<'PY'
import struct
b=open("model.xfd","rb").read()
assert b[:4]==b"XFD1", "model_bad_magic"
ver,flags,hs,endian=struct.unpack_from("<HHII",b,4)
assert ver==1, "model_unsupported_format"
assert endian==0x01020304 and hs==512 and (hs%8==0) and hs<=len(b), "model_corrupt_header"
assert flags & ~1==0, "model_corrupt_header(flags)"
nodes,=struct.unpack_from("<I",b,168)
print("model_id=",b[32:64].rstrip(b"\0").decode(),"nodes=",nodes,"header_size=",hs)
PY

# 2) 与 YAML 输出一致性
python3 - <<'PY'
import yaml,struct
d=yaml.safe_load(open("/tmp/a.yaml")); b=open("model.xfd","rb").read()
assert d["run"]["model"]["id"]==b[32:64].rstrip(b"\0").decode()
assert d["run"]["model"]["nodes"]==struct.unpack_from("<I",b,168)[0]
assert d["run"]["model"]["checksum"]=="sha256:"+b[184:216].hex()
print("yaml<->xfd: ok")
PY

# 3) 语料一致性
./xfast model verify
```

---

## 8. 联署与对齐结论（对模型侧 512B/18 条的处理）

| 项 | 结论 |
|---|---|
| 头长 512 vs 256 | **采用 512**（模型侧方案）：预留 256 字节使 v1 内的字段补充不必抬 `format_version`；成本为零（无已发布产物、无实现依赖 1.0.0） |
| 拒载判据 18 条 | **采用 18 条**（R01–R18，见 §4），并**收敛为 8 个错误标识**（模型侧若按判据逐条定义 id，需改映射：判据可以更细，`id` 必须闭合） |
| 0–255 字段 | **不变**（偏移与语义与 1.0.0 一致），因此 1.0.0 的解析代码可平移 |
| 需模型确认 | ①`R01–R18` 编号/命名与本表的逐条映射；②`leaf_payload` 编码（规则 ID 用 string_table 索引还是内联）；③段 `id` 分配（1–4） |
| 模型待办 | 若模型侧 18 条与本表存在"多/少/合并"差异 → 提 CR 并附逐条对照，**不得**在实现里各自定义 |
| 联署 | 架构师 **已签（2026-12-27，frozen 1.1.0）**；模型联署 12-28 20:00 前 |
