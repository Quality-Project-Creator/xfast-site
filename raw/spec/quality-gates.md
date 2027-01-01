# Xfast v0.8.0-beta.0 当日质量门禁规格（QG1–QG7）

| 项 | 值 |
|---|---|
| 任务 | T-17 QG1–QG7 门禁规格 |
| 版本 | v1.0 |
| 日期 | 2026-12-27 |
| 负责人 | 测试（判据与命令 owner）／架构师（联署，go/no-go 签发） |
| 依据 | `design/Xfast-v0.8.0-beta-design.md` v1.0 §7.4（判据原文）、§7.2（范围表）、§7.3（时刻表）、§6.2/§6.4、§4.5/§4.6；`design/adr-013-toolchain-pin-and-size-unit.md`（D-2 体积单位）；`design/cr-log.md` CR-006/CR-007；`design/day1-task-board.md` T-17 |
| 直接上游 | `tests/fixtures/spec/00-overview.md`（T-16 v2.0）、`spec/ci-stages.md`（T-14）、`spec/budget-assertions.md`（T-18）、`spec/dress-rehearsal.md`（T-19 v1.0） |
| 状态 | 判据已定稿；**CR-007 / QG5 读数口径已联署（12-27）**；§11 其余联署项待架构师确认 |

> **总则（不可协商）**：本文件把 §7.4 的七道门翻译成可执行命令与判定脚本，**判据一律不放宽**。任何"临时调低阈值、删 fixture 期望、跳过某个平台、把 UPX 关掉再测体积、把 `--fail-on` 抬高让退出码变 0"的做法都属违规，唯一合法降级是 §7.4 的 `v0.8.0-alpha.0` 路径（以及 QG3 的矩阵发布例外）。判据可执行化过程中暴露的契约歧义，走 §7.0.5 的 CR 回设计文档修，不在本文件私改。

---

## 0. 使用约定

### 0.1 环境变量与前置

所有门禁命令都在**仓库根**执行，且假设下列变量已导出（附录 A 给出一次性设置）：

```bash
set -euo pipefail
export REPO="$(pwd)"                                   # 仓库根
export XFAST="${XFAST:-$REPO/target/release/xfast}"    # 被测二进制
export FIX="$REPO/tests/fixtures"
export ART="$REPO/artifacts"                           # 证据落盘目录
export STAMP="$(date +%Y%m%dT%H%M%S)"                  # GMT+8
mkdir -p "$ART"/qg{1,2,3,4,5,6,7}
```

前置检查（07:30 预检项，T-24 的一部分；缺项按 §7.3 立即上报 W6，**不在门禁现场改判据**）：

| 前置 | 检查命令 | 缺了怎么办 |
|---|---|---|
| 二进制存在且可执行 | `test -x "$XFAST" && "$XFAST" --version` | 停在 QG1 之前，属构建未完成（W4） |
| JSON Schema 校验器可用 | `python3 -c 'import jsonschema; print(jsonschema.__version__)'` | 上报 W6；预检未过不允许进入 20:30 G6 |
| `jq` 可用 | `jq --version` | 同上（QG2/QG5/QG6/QG7 依赖） |
| `diff`/`sha256sum`/`stat` 可用 | `command -v diff sha256sum stat` | 同上 |
| fixture 6 例齐全 | `ls -d "$FIX"/react-{mini,async-waterfall,bundle,rerender,guards,clean}` | 属 T-16 未完成，升级架构师 |
| `expected.yaml` 与 `expected.findings.json` 已锁定 | `ls "$FIX"/*/expected.yaml "$FIX"/*/expected.findings.json` | 属 T-16 未完成，升级架构师 |
| fixture 规格自检通过（T-16 v2.0） | `python3 spec/tools/check_fixture_coverage.py` | 规格与 T-06/facts-v0 脱钩，QG2 判定无效 |

> `expected.findings.json`：与 `expected.yaml` 同时锁定的**断言子集**（只含 `rule`/`location`/`impact_source`/`confidence`/`patch.safe`），供 QG2 计算 recall/precision 用，避免门禁依赖 YAML 解析器。生成方式见 §2.2。

### 0.2 责任与记录

| 角色 | 门禁中的职责 |
|---|---|
| 测试（QA） | 执行命令、判定 PASS/FAIL、写 `gate-report`、提出失败动作 |
| W1 契约与输出 | QG1 失败的修复 owner |
| W2 语料与模型 | QG2 失败的修复 owner |
| W3 适配与 CLI | QG2/QG4 失败的修复 owner（事实抽取、退出码） |
| W4 打包与 CI | QG3/QG4/QG5 失败的修复 owner |
| W6 决策与文档 | QG7 判定与 `RELEASE.md` 修改 owner；矩阵发布批准 |
| 架构师 | QG1–QG7 全绿确认，**20:30 G6 唯一 go/no-go 签发人**（Q12） |

每次执行必须产出 `artifacts/qg<N>/gate-report-<STAMP>.md`，字段固定：

```
门: QGx            时刻: <HH:MM GMT+8>     执行人: <W5 值班人>
命令: <本文件对应小节>
原始输出: <stdout/stderr 落盘路径>
判定: PASS | FAIL   失败断言: <ID>
失败动作: <本文件 §x 规定的动作>
见证人: <第二人>    证据: <artifacts/... 路径列表>
```

### 0.3 失败动作词表（与 §7.4 逐字对应）

| 词 | 展开后的动作 | 时限 |
|---|---|---|
| **不发** | 停止发布；21:00 前若能在 30 分钟内修复则复跑该门；否则按唯一降级路径发 `v0.8.0-alpha.0` | 20:30 前决定 |
| **降条数；再不行转 alpha** | 12 → 8 条（去掉 4 条最难判定的），由架构师 + 模型按 §7.0.5 记入 `spec/beta0-rules.md` 版本号；QC 只删对应期望条目 | 30 分钟内 |
| **该平台不上架，其余照发** | 该平台产物不进 Release；`RELEASE.md` 显式标注该平台缺失与原因；须 W6 书面批准（矩阵发布） | 立即 |
| **砍模型/规则子集，不砍契约** | 只允许缩规则/模型规模；契约（YAML/schema/退出码）不得削 | 30 分钟内 |

---

## 1. QG1 契约门

**判据（§7.4 原文）**：schema 校验通过；同输入两次运行逐字节相同。
**不通过**：不发。

**执行时点**：18:00 G4（打包冻结前置）+ 20:30 G6 复跑。

### 1.1 命令

```bash
set -euo pipefail
CASES="react-mini react-async-waterfall react-bundle react-rerender react-guards react-clean"
: > "$ART/qg1/qg1.log"

# A1: schema 校验（YAML 与 JSON 两个出口都必须过）
for c in $CASES; do
  "$XFAST" analyze "$FIX/$c/input" --deterministic --format json > "$ART/qg1/$c.json"
  python3 -m jsonschema -i "$ART/qg1/$c.json" "$REPO/spec/yaml-v1.schema.json" \
    >> "$ART/qg1/qg1.log" 2>&1 || { echo "QG1 FAIL schema $c"; exit 1; }
done

# A2: 逐字节确定性（同输入两次）
for c in $CASES; do
  "$XFAST" analyze "$FIX/$c/input" --deterministic --format yaml > "$ART/qg1/$c.a.yaml"
  "$XFAST" analyze "$FIX/$c/input" --deterministic --format yaml > "$ART/qg1/$c.b.yaml"
  diff -q "$ART/qg1/$c.a.yaml" "$ART/qg1/$c.b.yaml" >/dev/null \
    || { echo "QG1 FAIL determinism $c"; diff -u "$ART/qg1/$c.a.yaml" "$ART/qg1/$c.b.yaml" | head -40; exit 1; }
done

# A3: 并行度无关（1 线程 vs 4 线程）
for c in $CASES; do
  "$XFAST" analyze "$FIX/$c/input" --deterministic --max-threads 1 --format yaml > "$ART/qg1/$c.t1.yaml"
  "$XFAST" analyze "$FIX/$c/input" --deterministic --max-threads 4 --format yaml > "$ART/qg1/$c.t4.yaml"
  diff -q "$ART/qg1/$c.t1.yaml" "$ART/qg1/$c.t4.yaml" >/dev/null \
    || { echo "QG1 FAIL threads $c"; exit 1; }
done

# A4: 顶层键序（§4.5 第 2 条）
WANT="schema_version,tool,run,environment,capabilities,findings,budgets,metrics,verdict,summary,suppressed"
for c in $CASES; do
  GOT="$(jq -r 'keys_unsorted | join(",")' "$ART/qg1/$c.json")"
  [ "$GOT" = "$WANT" ] || { echo "QG1 FAIL key-order $c: $GOT"; exit 1; }
done

# A5: stdout 纯净（一个 document，`---` 至多 1 次）
for c in $CASES; do
  n=$(grep -c '^---$' "$ART/qg1/$c.a.yaml" || true)
  [ "$n" -le 1 ] || { echo "QG1 FAIL stdout-purity $c ($n)"; exit 1; }
done

# A6: 无时间戳/主机名/绝对路径泄漏（§4.5 第 4 条）
! grep -Eq "$(hostname)|/home/|/Users/|$(date +%Y-%m-%d)" "$ART/qg1"/*.a.yaml \
  || { echo "QG1 FAIL env-leak"; exit 1; }

# A7: findings 排序 (file, line, rule) 升序
for c in $CASES; do
  jq -e '[.findings[] | [.location.file, .location.line, .rule]] as $a | ($a == ($a | sort))' \
    "$ART/qg1/$c.json" >/dev/null || { echo "QG1 FAIL order $c"; exit 1; }
done

echo "QG1 PASS"
```

### 1.2 判定表

| ID | 判据 | 失败含义 |
|---|---|---|
| QG1-A1 | 6 个 fixture 的 JSON 输出全部通过 `spec/yaml-v1.schema.json` | 契约不完整（W1） |
| QG1-A2 | 同输入两次 YAML 逐字节相同 | 非确定性（哈希序/浮点格式化/并发合并） |
| QG1-A3 | `--max-threads 1` 与 `4` 输出相同 | 并行影响输出（§3.5 硬约束） |
| QG1-A4 | 顶层键序 = §4.5 列表 | 契约键序破坏 |
| QG1-A5 | stdout 中 `---` ≤ 1 次 | 多 document（管道消费方会崩） |
| QG1-A6 | 无主机名/绝对路径/日期 | 环境泄漏（破坏可复现） |
| QG1-A7 | `findings` 已按 `(file,line,rule)` 排序 | 排序契约破坏 |
| QG1-A8 | 3 条协议负例（`n1`/`n2`/`n3`）均判 **`protocol`** | 协议越界被放行：主机无法区分"残缺可用"与"失败"（详见 §1.5） |
| QG1-A9 | 3 条协议正控（`p1`/`p2`/`p3`）均判 **`accept`** | 前向兼容被破坏：合法的 C-4 1.0.0 帧或 X-5 合法用法会被误杀，旧代理直接不可用 |

### 1.3 失败动作

- 判 **不发**。
- 归 W1 修复；21:00 前 30 分钟窗口内可修复则复跑本小节全量命令。
- 复跑仍失败 → 按 §7.4 唯一降级路径转 `v0.8.0-alpha.0`（同日同仓库；Release 标题 "contract + skeleton preview"）。
- **禁止**用"去掉某字段/放宽 schema `additionalProperties`/调换键序"来让 A1 变绿；schema 变更须 CR（架构师 + Rust 核心联署）。
- **A8 失败**（负例被 `accept`）：禁止改向量、禁止改期望值——向量与期望来自 `agent-protocol-cosign.md` §2/§4，改它等于改 C-4，须 ARCH + Rust 核心联署。正确处理是修解析器。
- **A9 失败**（正控被 `protocol`）：说明解析器收紧过度（过拟合负例），同样按"不发"处理；**不得**为了绿而删 `p1`。

### 1.4 已知失败模式

| 现象 | 根因 | 处置 |
|---|---|---|
| A2 只在 `react-bundle` 失败 | `suppressed[]` 排序用了 HashMap 迭代序 | W1 修排序键（§4.5 第 3 条） |
| A3 在 4 线程下 diff 非空 | 事实合并阶段未严格排序 | W3 修 merge 排序 |
| A6 命中 `/home/` | `location.file` 输出绝对路径 | W3 改为相对输入根 |
| A4 只在 `--format json` 下失败 | JSON 用字典序 map | W1 统一键序（同 F6-A6） |
| A8 中 `n1` 被 `accept` | 主机把 `synthetic` 当"协议扩展字段"忽略 | W1：`synthetic` 只允许主机侧**写出**，解析代理帧时出现即 `protocol` |
| A8 中 `n2` 被 `accept` | 失败帧分支先看 `data` 再看 `ok`，把 `partial` 当降级 | W1：**`ok` 优先**；`ok=false` 帧一律不得带 `data` |
| A8 中 `n3` 被 `accept` | JSON 数字/字符串被宽松比较（`1 == "1"`） | W1：`protocol` 按字符串严格比较，不做类型转换 |

### 1.5 C-4 / X-5 协议向量（负例 + 正控）

**背景**：Rust 核心联署 C-4 frozen 1.0.0 + X-5 v1.1 时留下 3 条负例（`spec/agent-protocol-cosign.md` §4 第 1 项）。三者都不是"未知字段"（未知字段按 C-4 忽略），而是**已登记字段出现在非法位置或错类型**，按 cosign §2 一律判 `protocol` → 终止会话 + 降级 `pyagent_unavailable`。

**向量集**：`tests/fixtures/agent-protocol/`（6 个单帧 NDJSON，规格见 `tests/fixtures/spec/F7-agent-protocol-negatives.md`）。

```bash
set -euo pipefail
mkdir -p "$ART/qg1"
python3 tools/ci/proto_negative_check.py --dir tests/fixtures/agent-protocol --verbose \
  | tee "$ART/qg1/proto-negative.log"
```

期望末两行：

```
proto-negative: n1=protocol n2=protocol n3=protocol p1=accept p2=accept p3=accept
proto-negative: PASS (3 negatives → protocol, 3 positives → accept)
```

| 向量 | 帧特征 | 期望 | 依据（cosign §2） |
|---|---|---|---|
| `n1` | 代理回包顶层带 `synthetic:true` | `protocol` | `synthetic` 仅主机侧；代理不得发送 |
| `n2` | `ok:false` 且带 `data.partial` | `protocol` | 失败帧形状无 `data`；`partial` 只在 `ok=true` 内 |
| `n3` | `version.data.protocol = 1`（数字） | `protocol` | 必须是**字符串** `"1"`；类型错 → `protocol` |
| `p1` | C-4 1.0.0 最小形状，无任何 v1.1 字段 | `accept` | **前向兼容正控**：证明负例没有误伤旧帧 |
| `p2` | `ok:true` + `partial:true` + `peak_mem_kb:null` | `accept` | X-5 合法降级用法 |
| `p3` | `protocol:"1"`（字符串） | `accept` | 类型正确 |

**边界说明（防止误读）**：

1. 本门只验**判定**（`protocol` / `accept`）。`protocol` 之后的**终止与降级**（杀进程、`pyagent_unavailable`）由 W1 的集成测试断言；本门为进程内判定，不需要起代理。
2. `p1` 不可省：没有它，把 `any protocol field → protocol` 写成过拟合也能让 A8 全绿。
3. `n2` 的判定顺序是 **`ok` 优先**：主机不得用 `data` 的存在性覆盖 `ok=false`（否则"残缺可用"会被当"成功"报出，与 cosign §2"能给出部分可用数据时用成功响应"的语义相反）。
4. `synthetic` 的合法用法（主机合成 timeout 记录）不经本解析器，故不作为向量输入；`n1` 的说明必须写清"这是代理回包"。

---

## 2. QG2 规则门

**判据（§7.4 原文）**：12 条规则在 6 个 fixture 上 recall ≥ 0.90 / precision ≥ 0.95（样本小，允许逐条人工复核）。
**不通过**：降条数；再不行转 alpha。

**执行时点**：18:00 G4 + 20:30 G6 复跑。

### 2.1 命令

```bash
set -euo pipefail
CASES="react-mini react-async-waterfall react-bundle react-rerender react-guards react-clean"
for c in $CASES; do
  "$XFAST" analyze "$FIX/$c/input" --deterministic --format json > "$ART/qg2/$c.actual.json"
  diff -u "$FIX/$c/expected.yaml" \
          <("$XFAST" analyze "$FIX/$c/input" --deterministic --format yaml) \
    > "$ART/qg2/$c.golden.diff" || true
done
```

golden diff 非空并不直接判 FAIL（golden 由 A2 逐字节门负责），QG2 只看指标：

```bash
python3 - "$FIX" "$ART/qg2" <<'PY'
import json, sys, pathlib
fix, art = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
cases = ["react-mini","react-async-waterfall","react-bundle","react-rerender","react-guards","react-clean"]
TOL = 2          # 行容差（锚点对齐），仅此一处允许容差
TP = FP = FN = 0
rows = []
for c in cases:
    exp = json.loads((fix/c/"expected.findings.json").read_text())["findings"]
    act = json.loads((art/f"{c}.actual.json").read_text())["findings"]
    used, tp = [False]*len(act), 0
    for e in exp:
        for i, a in enumerate(act):
            if used[i]: continue
            if (a["rule"] == e["rule"]
                and a["location"]["file"] == e["location"]["file"]
                and abs(a["location"]["line"] - e["location"]["line"]) <= TOL):
                used[i] = True; tp += 1; break
    fp, fn = len(act)-tp, len(exp)-tp
    TP += tp; FP += fp; FN += fn
    rows.append(f"{c:22s} exp={len(exp):2d} act={len(act):2d} tp={tp:2d} fp={fp:2d} fn={fn:2d}"
                + ("  <-- ZERO-FINDING VIOLATION" if c in ("react-guards","react-clean") and len(act) else ""))
recall = TP/(TP+FN) if TP+FN else 1.0
precision = TP/(TP+FP) if TP+FP else 1.0
print("\n".join(rows))
print(f"TOTAL tp={TP} fp={FP} fn={FN} recall={recall:.4f} precision={precision:.4f}")
print("QG2", "PASS" if (recall >= 0.90 and precision >= 0.95) else "FAIL")
sys.exit(0 if (recall >= 0.90 and precision >= 0.95) else 1)
PY
```

逐条人工复核（判据允许，但**复核结果必须留档**）：

```bash
# 输出逐条对照表（期望 vs 实际），供两个人对账签字
for c in $CASES; do
  jq -r '.findings[] | "\(.rule)\t\(.location.file):\(.location.line)\t\(.impact_source)"' \
    "$ART/qg2/$c.actual.json" | sed "s/^/$c\t/"
done | sort > "$ART/qg2/qg2-findings.tsv"
```

### 2.2 期望子集生成（T-16 锁定阶段执行一次）

```bash
for c in react-mini react-async-waterfall react-bundle react-rerender react-guards react-clean; do
  "$XFAST" analyze "$FIX/$c/input" --deterministic --format json \
  | jq '{findings: [.findings[] | {rule, location: {file: .location.file, line: .location.line},
                                  impact_source, confidence,
                                  patch_safe: (.patch.safe // null)}],
         suppressed: [.suppressed[] | {rule, reason, overruled_by, location}]}' \
    > "$FIX/$c/expected.findings.json"
done
```

> 该文件必须由 QA 对照 `tests/fixtures/spec/F*.md` 逐条核对后锁定，**不自动接受实现输出**（否则等于让实现自己出题）。

### 2.3 判定表

| ID | 判据 | 失败含义 |
|---|---|---|
| QG2-A1 | `recall ≥ 0.90`（TP/(TP+FN)，6 例微平均） | 漏报（模型/事实缺失） |
| QG2-A2 | `precision ≥ 0.95`（TP/(TP+FP)） | 误报（guard 失效或规则过宽） |
| QG2-A3 | `react-guards`、`react-clean` 的 `findings` 必须为 0 | 零 findings 反例被破坏 = precision 不可信 |
| QG2-A4 | `react-rerender` 的 `suppressed` 必须恰好 1 条（`memoization` 冲突组：R11 被 R12 抑制），且 reason/overruled_by 匹配；`react-bundle` 的 `suppressed` 必须为 0 | §1.3 抑制机制失效，或旧 bundle 冲突用例未随 R10 下线 |
| QG2-A5 | 12 条规则每条至少被命中 1 次（跨 6 例合计） | 规则未接线（"冻结了但没跑"） |
| QG2-A6 | 逐条人工复核表已签字（2 人） | 判据要求的复核证据缺失 |

配套的一行式覆盖断言：

```bash
jq -s '[.[].findings[].rule] | unique' "$ART"/qg2/*.actual.json   # 期望 12 个 rule id
```

### 2.4 失败动作

1. **先降条数**：12 → 8。由架构师 + 模型按 §7.0.5 执行（记 `spec/beta0-rules.md` 版本号），QA 同步删除对应 fixture 期望条目（**只删不改**），重跑 §2.1。
2. 8 条仍不达标 → 按 §7.4 唯一降级路径发 `v0.8.0-alpha.0`。
3. **禁止**：放大 `TOL`、把 `react-guards`/`react-clean` 从统计里剔除、把门槛从 0.90/0.95 下调、把逐条复核当"自动忽略误报"。

### 2.5 已知失败模式

| 现象 | 根因 | 处置 |
|---|---|---|
| recall 0.85，缺的都在 F2 | `js.await.scope` 未抽 `api_route` | W3 补事实 |
| precision 0.92，FP 集中在 F5 | guard 只在单文件内判定（`suspense_ancestor`） | W3 补项目级事实 |
| 12 条里有 1 条 0 命中 | 规则编进 `.xfc` 但 Router 未路由到 react 树 | W2 查 route 表 |

---

## 3. QG3 产物门

**判据（§7.4 原文）**：三平台各自跑通 `analyze fixtures/react-mini`。
**不通过**：该平台不上架，其余照发（矩阵发布，须 W6 批准）。

**执行时点**：16:30 G3（构建机冒烟）+ 21:30 发布后复验（**必须用从 Release 下载的产物**，干净机）。

### 3.1 命令（每个平台各执行一次）

Linux x86_64：

```bash
BIN="$ART/qg3/xfast-slim-v0.8.0-beta.0-linux-x86_64"
"$BIN" --version | tee "$ART/qg3/version-linux.txt"
grep -q 'capacity: contract-preview' "$ART/qg3/version-linux.txt"
"$BIN" analyze "$FIX/react-mini/input" --deterministic --format yaml > "$ART/qg3/mini-linux.yaml"
diff -u "$FIX/react-mini/expected.yaml" "$ART/qg3/mini-linux.yaml"
```

macOS arm64（ad-hoc 签名 + 去隔离）：

```bash
BIN="$ART/qg3/xfast-slim-v0.8.0-beta.0-macos-arm64"
xattr -c "$BIN" 2>/dev/null || xattr -d com.apple.quarantine "$BIN"
codesign --verify --verbose=2 "$BIN" 2>&1 | tee "$ART/qg3/codesign-mac.txt"
codesign -dv --verbose=4 "$BIN" 2>&1 | grep -q 'Signature=adhoc'
"$BIN" analyze "$FIX/react-mini/input" --deterministic --format yaml > "$ART/qg3/mini-mac.yaml"
diff -u "$FIX/react-mini/expected.yaml" "$ART/qg3/mini-mac.yaml"
```

Windows x86_64（PowerShell）：

```powershell
$bin = "$env:ART\qg3\xfast-slim-v0.8.0-beta.0-windows-x86_64.exe"
& $bin --version | Select-String 'capacity: contract-preview'
& $bin analyze "$env:FIX\react-mini\input" --deterministic --format yaml > "$env:ART\qg3\mini-win.yaml"
if ($LASTEXITCODE -ne 0) { Write-Error "QG3 FAIL exit=$LASTEXITCODE" }
& $bin licenses --format text > "$env:ART\qg3\licenses-win.txt"   # QG6 交叉项
```

三平台一致性：

```bash
# Windows 产物产出的 YAML 与 Linux/mac 必须逐字节相同（同一模型、同一确定性契约）
diff -u "$ART/qg3/mini-linux.yaml" "$ART/qg3/mini-mac.yaml"
diff -u "$ART/qg3/mini-linux.yaml" "$ART/qg3/mini-win.yaml"
```

下载复验（21:30 之后，从 Release 下载而非本地构建产物）：

```bash
mkdir -p "$ART/qg3/download" && cd "$ART/qg3/download"
gh release download v0.8.0-beta.0 -R xfast-tools/xfast -p '*'
sha256sum -c SHA256SUMS
```

### 3.2 判定表

| ID | 判据 | 失败含义 |
|---|---|---|
| QG3-A1 | 三平台产物均能执行 `--version` 且含 `capacity: contract-preview` | 诚实标注缺失（同时是 QG7 交叉项） |
| QG3-A2 | 三平台 `analyze react-mini` 输出与 `expected.yaml` 逐字节一致 | 平台间行为漂移（浮点/排序/换行） |
| QG3-A3 | mac 产物 `codesign --verify` 通过且 `Signature=adhoc` | ad-hoc 签名被破坏（UPX/重打包）→ arm64 直接 `killed: 9` |
| QG3-A4 | 下载复验 `sha256sum -c SHA256SUMS` 全绿 | 产物与校验和不一致 |
| QG3-A5 | 干净机（无 Rust/Python/node、无网络）可运行 | 隐式依赖泄漏 |

### 3.3 失败动作

- **该平台不上架，其余照发**（§7.4 明文；属唯一允许的"矩阵发布"情形）。
- 前置条件：W6 **书面批准** + `RELEASE.md` 显式标注缺失平台与原因 + `SHA256SUMS` 只列实发产物。
- 失败平台必须给出台阶：`RELEASE.md` 写明"该平台产物缺失，原因 <X>，跟踪 issue <#N>"。
- **禁止**：把 mac 的 `codesign --verify` 跳过、把三平台一致性 diff 用 `--ignore-space-change` 掩盖、把"冒烟失败"重跑一次就当过（只允许 1 次重试，且必须记录首次失败日志，§8.1 R7）。

---

## 4. QG4 离线门

**判据（§7.4 原文）**：Linux `unshare -n` 下跑通全流程。
**不通过**：不发（离线是核心承诺）。

**执行时点**：18:00 G4 + 20:30 G6 复跑。

### 4.1 命令

```bash
set -euo pipefail
# A0: 先证明"网络确实不可达"（否则后面全是假绿）
if sudo unshare -n curl -sS -m 3 https://example.com >/dev/null 2>&1; then
  echo "QG4 FAIL: network reachable inside netns — 门禁环境无效"; exit 1
fi

sudo unshare -n sh -c '
set -e
ip link set lo up || true
case "$(uname -s)" in Linux) ;; *) exit 1;; esac
for c in react-mini react-async-waterfall react-bundle react-rerender react-guards react-clean; do
  "$XFAST" analyze "'"$FIX"'/$c/input" --deterministic --format yaml > /dev/null
done
"$XFAST" analyze "'"$FIX"'/react-mini/input" --deterministic --format json > /dev/null
"$XFAST" licenses --format text > /dev/null
"$XFAST" --version > /dev/null
echo "QG4 PASS (netns)"
'
```

容器/无 `sudo` 场景用用户命名空间：

```bash
unshare -rn sh -c '"$XFAST" analyze "'"$FIX"'/react-mini/input" --deterministic > /dev/null && echo OK'
```

`$HOME` 缺失（容器）回退验证（§4.3 Linux 条款）：

```bash
env -i PATH=/usr/bin:/bin HOME=/nonexistent "$XFAST" analyze "$FIX/react-mini/input" --deterministic \
  > "$ART/qg4/home-missing.yaml" 2> "$ART/qg4/home-missing.err"
jq -e '.findings | length == 3' "$ART/qg4/home-missing.yaml"   # YAML 内容不受影响
grep -q 'xfast-'"$(id -u)" "$ART/qg4/home-missing.err"          # warning 只出现在 stderr
```

Windows（CI 的 P4 阶段）：

```powershell
New-NetFirewallRule -DisplayName "xfast-offline" -Direction Outbound -Action Block -Profile Any | Out-Null
try {
  & $env:XFAST analyze "$env:FIX\react-mini\input" --deterministic | Out-Null
  if ($LASTEXITCODE -ne 0) { throw "QG4 FAIL win offline rc=$LASTEXITCODE" }
} finally { Remove-NetFirewallRule -DisplayName "xfast-offline" }
```

### 4.2 判定表

| ID | 判据 | 失败含义 |
|---|---|---|
| QG4-A0 | netns 内网络不可达（命令自检） | 门禁环境无效，判定作废 |
| QG4-A1 | netns 内 6 例 `analyze` 全部成功（退出码 0/1） | 存在网络依赖 |
| QG4-A2 | netns 内 `licenses`、`--version` 成功 | 静态资源也被网络化 |
| QG4-A3 | `HOME=/nonexistent` 下仍成功，且 warning 只在 stderr | 容器场景硬失败 / stdout 被污染 |
| QG4-A4 | `unshare` 内 stdout 无 `http_proxy`/DNS 相关错误 | 隐式网络回退 |

### 4.3 失败动作

- 判 **不发**（§7.4：离线是核心承诺，无例外）。
- 归 W3/W4：常见根因是 `reqwest`/`ureq` 被间接引入、`cargo` feature 默认开网络、或 `licenses` 从远端拉取。
- 修复后必须**重跑 A0**（自检网络不可达）再判定，防止"网络其实通着"的假绿。

---

## 5. QG5 体积门

**判据（§7.4 原文）**：**beta.0 只发 slim：≤ 8 MB**（standard 的 28 MB 门禁从 beta.2 起生效）。
**不通过**：砍模型/规则子集，不砍契约。

**读数口径（ADR-013 D-2 / CR-007，2026-12-27 架构师裁定 + 测试联署）**：

- 门禁中 `1 MB ≡ 1 MiB = 1,048,576 B`；**8 MiB = 8,388,608 B**，此数值一经裁定不得再变。
- 日志同时打印 MiB 与十进制 MB（`QG5 size gate: <label> <mib> MiB (<mb> MB)`），避免读者把 8.38 MiB 误读为超限。
- 落在 **(8,000,000, 8,388,608]** 区间的产物属"擦线通过"：**仍判通过（不降级）**，但必须在 `size.log` 标注 `size_band: decafail_margin`，并在 20:30 G6 材料中单列一行、由 **W6 表态**（发 / 砍子集 / 转 alpha）；**不得静默发布**。
- 这是**口径澄清**而非判据放宽：基线此前从未定义单位（ADR-013 §D-2"为什么这不构成放宽"）。

**执行时点**：18:00 G4（打包冻结）。

### 5.1 命令

```bash
set -euo pipefail
LIMIT_MIB=8          # ADR-013 D-2 / CR-007：8 MiB = 8,388,608 B
LIMIT_BYTES=8388608
BAND_LO=8000000      # 擦线区间下界：(8,000,000, 8,388,608]
: > "$ART/qg5/size.log"

for f in "$ART"/qg5/xfast-slim-v0.8.0-beta.0-{linux-x86_64,macos-arm64,windows-x86_64.exe}; do
  [ -f "$f" ] || { echo "QG5 FAIL missing $f"; exit 1; }

  # 权威入口（与 T-19 v1.0 R-37 同一条命令）：超限退出码 1，读数含 MiB 与十进制 MB
  python3 tools/release/size_assert.py --file "$f" --limit-mib "$LIMIT_MIB" \
    --label "$(basename "$f")" --json | tee -a "$ART/qg5/size.log"

  # 独立复核：不信单一工具，用 stat 再算一次（防脚本与判据漂移）
  size=$(stat -c %s "$f" 2>/dev/null || stat -f %z "$f")
  [ "$size" -le "$LIMIT_BYTES" ] \
    || { echo "QG5 FAIL size $(basename "$f") = $size > $LIMIT_BYTES" | tee -a "$ART/qg5/size.log"; exit 1; }

  if [ "$size" -gt "$BAND_LO" ]; then
    echo "size_band: decafail_margin $(basename "$f") ${size}B ∈ (8000000, 8388608]" | tee -a "$ART/qg5/size.log"
  else
    echo "size_band: ok $(basename "$f") ${size}B" | tee -a "$ART/qg5/size.log"
  fi
done

# 擦线项的处理义务（ADR-013 D-2 补充约束）：G6 必须单列 + W6 表态
if grep -q 'size_band: decafail_margin' "$ART/qg5/size.log"; then
  echo "ACTION: 存在擦线产物 → 写入 G6 go/no-go 材料单列行，W6 必须表态（发 / 砍子集 / alpha）" | tee -a "$ART/qg5/size.log"
fi

# Win/Linux 必须真的 UPX 过（防止"忘了 UPX 也算过"）
for f in "$ART"/qg5/xfast-slim-v0.8.0-beta.0-{linux-x86_64,windows-x86_64.exe}; do
  upx --test "$f" | tee -a "$ART/qg5/upx-test.log"
done

# 压缩比 ≤ 0.80（T-18 M1：必须记录 UPX 前/后两个数；原始产物命名 *.raw 或 *.unstripped）
python3 - "$ART/qg5" <<'PY'
import sys, pathlib
pairs = []
for pat in ("*.raw", "*.unstripped"):
    for raw in pathlib.Path(sys.argv[1]).glob(pat):
        packed = raw.with_name(raw.name.rsplit(".", 1)[0])
        if packed.exists():
            pairs.append((raw, packed))
assert len(pairs) >= 2, "缺少 UPX 前原始产物（linux + windows 各一），无法证明 UPX 生效"
for raw, packed in pairs:
    r, p = raw.stat().st_size, packed.stat().st_size
    print(f"{packed.name}: raw={r} packed={p} ratio={p / r:.2f}")
    assert p <= int(r * 0.80), f"QG5-A3 不达标（UPX 未生效）: {packed.name} ratio={p / r:.2f}"
PY

file "$ART"/qg5/xfast-slim-v0.8.0-beta.0-linux-x86_64 | grep -q 'statically linked'
```

### 5.2 判定表

| ID | 判据 | 失败含义 |
|---|---|---|
| QG5-A1 | 三个 slim 产物均 ≤ **8,388,608 B**，且 `size_assert.py --limit-mib 8` 逐平台返回 `status: pass` | 超体积预算 |
| QG5-A2 | Win/Linux 产物 `upx --test` 通过 | UPX 损坏产物（不可执行） |
| QG5-A3 | UPX 后体积 ≤ 原始 80%（`--raw` 或 §5.1 的比值断言） | UPX 未实际生效（门禁假绿） |
| QG5-A4 | Linux 产物 `statically linked` | musl 静态目标漂移 |
| QG5-A5 | 产物中**不含** pyagent blob（beta.0 只发 slim） | 发了 standard（28 MiB 门禁未生效却已超标） |
| QG5-A6 | 冷启动测量按 `spec/budget-assertions.md`（≥5 次取中位）留档 | 支撑断言缺失（不单独作为 QG5 判据，但作为 G4 报告附件） |
| QG5-A7 | 落在 (8,000,000, 8,388,608] 的产物在 `size.log` 标 `size_band: decafail_margin`，且 G6 材料单列 + W6 表态有留痕 | 静默发布擦线产物（ADR-013 D-2 补充约束；最坏情形是"没人知道我们差点超限"） |

### 5.3 失败动作

- 超限（> 8,388,608 B）：**砍模型/规则子集，不砍契约**（§7.4）：先降 `.xfd` 规模与规则条数（同时触发 QG2 重跑），契约字段一个不许少。
- 若"砍完仍超"（beta.0 理论不会，slim 预期 4–7 MiB）：按 Q11 关 UPX 换 `strip` + 出未压缩 `.zip`，**须 W6 批准**，并在 `RELEASE.md` 标注"体积未达标"。
- 擦线（(8,000,000, 8,388,608]）：**不算失败**，但必须完成 QG5-A7 的三件事——标注、G6 单列、W6 表态（可表态"照发"）。W6 未表态即视为门禁未完成，20:30 不得进 go/no-go。
- **禁止**：把 8 MiB 读成 > 8,388,608 B（例如 8.4 MB / 8,500,000 B）；只测一个平台；跳过 `upx --test`；把"体积"改成"压缩包体积"；把擦线产物当普通通过而不标注。

---

## 6. QG6 合规门

**判据（§7.4 原文）**：`xfast licenses` 输出 5 份 MIT 全文 + NOTICE 内嵌（beta.0 无 CPython，PSF 段注明"standard 变体起生效"）。
**不通过**：不发。

**执行时点**：19:30 G5。

### 6.1 命令

```bash
set -euo pipefail
"$XFAST" licenses --format text > "$ART/qg6/licenses.txt"

# A1: 5 份 MIT 全文（以 "Permission is hereby granted" 作为全文特征）
[ "$(grep -c 'Permission is hereby granted' "$ART/qg6/licenses.txt")" -ge 5 ] || { echo "QG6 FAIL MIT count"; exit 1; }

# A1（文件级增补，BUILD 2026-12-27 / 关闭 QG6-R1、R2）：包内必须有 6 份声明文件
# 5 MIT（ADDY-2025 / ADDY-2026 / PAUL-HUDSON / SETH-HOBSON / VERCEL）+ PSF 占位
bash tools/release/check_licenses.sh --dir corpus/licenses --notices THIRD-PARTY-NOTICES.md \
  || { echo "QG6 FAIL license inventory"; exit 1; }

# A2: 5 个上游项目与 commit 必须可查（Q6/Q8 可追溯性）
for repo in addyosmani/agent-skills addyosmani/web-quality-skills vercel-labs/agent-skills \
            twostraws/SwiftUI-Agent-Skill wshobson/agents; do
  grep -qi "$repo" "$ART/qg6/licenses.txt" || { echo "QG6 FAIL missing $repo"; exit 1; }
done
grep -qE '7c180d9044c9ae2b442b567aad4e42a28dd5ed62' "$ART/qg6/licenses.txt"
grep -qE '7676817c12a1317454ae3898a0c5c1eacf5dd3d5' "$ART/qg6/licenses.txt"

# A3: PSF 占位段（slim 不含 CPython，但必须显式说明自 standard 起生效）
grep -qi 'PSF' "$ART/qg6/licenses.txt"
grep -qi 'standard' "$ART/qg6/licenses.txt"

# A4: NOTICE 内嵌（二进制里能搜到，不依赖外部文件）
strings "$XFAST" | grep -q 'Third-Party Notices'
strings "$XFAST" | grep -q 'Permission is hereby granted'

# A5: Rust 依赖许可白名单
cargo deny check licenses 2>&1 | tee "$ART/qg6/cargo-deny.log"
```

### 6.2 判定表

| ID | 判据 | 失败含义 |
|---|---|---|
| QG6-A1 | MIT 全文 ≥ 5 份（文件级：`corpus/licenses/MIT-*.txt` 恰好 5 份且含完整 MIT 正文；声明总数 6 = 5 MIT + PSF 占位） | 再分发义务未履行（D8）；或缺 PSF 占位导致声明数 5 |
| QG6-A2 | 5 个上游仓库 + commit 可查 | 无法核对"模型来自这份语料"（§5.8） |
| QG6-A3 | PSF 段存在且注明 standard 变体起生效 | Q3 传导项缺失 |
| QG6-A4 | NOTICE 与 MIT 全文已内嵌二进制 | 只提供外部文件不符合"随二进制分发" |
| QG6-A5 | `cargo deny check licenses` 通过（白名单：Apache-2.0/MIT/BSD/ISC/Unicode-3.0/PSF-2.0） | 引入 GPL 类依赖 |
| QG6-A6 | 与 §6.4 的 7 类发布资产逐项对账（含 `THIRD-PARTY-NOTICES.md` + `licenses/`） | 发布物缺件 |

### 6.3 已知缺口（评审已发现，须在 18:00 前关闭）

| # | 问题 | 证据 | 影响 | owner |
|---|---|---|---|---|
| QG6-R1 | 语料 `corpus/licenses/` 只有 **4** 份 MIT 文本，第 5 个上游（`vercel-labs/agent-skills`）无独立全文文件 | 原 `ls corpus/licenses/` | QG6-A1 会失败（4 < 5） | 模型 + 构建发布 → **已关闭 2026-12-27（BUILD）**：补 `corpus/licenses/MIT-VERCEL.txt`，见下 R1 关闭记录 |
| QG6-R2 | 若把第 5 份"补"成从 SKILL.md 抽出的许可声明，其文本可能不含 `Permission is hereby granted` 完整段 | 已核对 | A1 的机械判定会误杀 | 构建发布 → **已关闭 2026-12-27**：`MIT-VERCEL.txt` 采用标准 MIT 正文（含完整授权段与免责段），A1 特征可命中 |

处置（已执行）：QG6-R1 已于 2026-12-27 关闭——补齐第 5 份为 `corpus/licenses/MIT-VERCEL.txt`，判据不变（仍为“≥5 份 MIT 全文”，未放宽为“≥4”）。

**R1 关闭记录（BUILD，2026-12-27）**

| 项 | 事实 |
|---|---|
| 文件 | `corpus/licenses/MIT-VERCEL.txt`（与 `MIT-ADDY-2025/2026`、`MIT-PAUL-HUDSON`、`MIT-SETH-HOBSON` 同目录、同命名规范） |
| 文本构成 | 标准 MIT 正文（与其余 4 份逐字一致，仅版权行不同）+ 末尾 `Provenance` 段（非许可条款） |
| 上游取证 | `vercel-labs/agent-skills` @ `7c180d90` 的 git tree 共 475 个路径，`licen` 匹配 **0**（无 LICENSE/LICENSE.md/LICENSE.txt/COPYING）⇒ 无法"从 LICENSE 取原文"；MIT 声明只在各 `SKILL.md` frontmatter（`license: MIT`、`metadata.author: vercel`） |
| 版权行依据 | 取自上游 metadata `author: vercel`，未虚构年份与个人；取证过程写在文件内 `Provenance` 段，可被审计 |
| 追加声明 | 新增 `corpus/licenses/PSF-2.0.txt` 占位（slim 不含 CPython 但声明位必须在，否则声明数变 5 ⇒ A1 红） |
| 机械校验 | `bash tools/release/check_licenses.sh --dir corpus/licenses --notices THIRD-PARTY-NOTICES.md` → `QG6 license gate: PASS（5 MIT 全文 + PSF 占位 = 6 份声明；NOTICE 5 上游可核对）` |
| 归档 | 该脚本已接入 `tools/release/check_assets.sh`（G5 资产门），发布日 19:30 会随之执行 |
| 待模型侧确认 | `corpus/THIRD-PARTY-NOTICES.md`（上游原件）中 Vercel 段只写 "each included upstream SKILL.md declares MIT"，请在语料清单中登记本文件的补齐来源 |

### 6.4 失败动作

- 判 **不发**。
- 缺件即补件：文本类缺口（R1）在 19:30 前可由构建发布直接补齐并复跑；若无法补齐 → 不发 / 转 alpha（alpha 同样需要合规，合规缺失不能靠降级绕过）。

---

## 7. QG7 诚实门

**判据（§7.4 原文）**：`RELEASE.md` 范围表与 §7.2 逐条一致，缺口显式列出。
**不通过**：不发。

**执行时点**：19:30 G5 起草后判定 + 20:30 G6 复核。

### 7.1 命令

```bash
set -euo pipefail
REL="$REPO/docs/RELEASE.md"        # 或仓库根 RELEASE.md，以 T-15 模板为准
[ -f "$REL" ] || { echo "QG7 FAIL no RELEASE.md"; exit 1; }

# A1: 八项必交付逐条出现（每项一个特征串，缺一即 FAIL）
declare -a NEED=(
  "P0"                          # 1 公开仓库 + 分支保护 + CI 绿
  "analyze"                     # 2 CLI 子命令与退出码
  "schema_version"              # 3 YAML v1 契约
  "12"                          # 4 React 12 条规则
  "nodes"                       # 5 模型节点数（1.5–2k）
  "arm64"                       # 6 三平台（含 macOS arm64）
  "licenses"                    # 7 合规物资
  "SHA256SUMS"                  # 8 发布物资
)
for k in "${NEED[@]}"; do
  grep -q -- "$k" "$REL" || { echo "QG7 FAIL missing deliverable keyword: $k"; exit 1; }
done

# A2: 已知缺口必须显式（Q11 三项 + Q7 无 apply + Q4 未签名）
for k in "未签名" "未公证" "aarch64" "apply" "slim"; do
  grep -q -- "$k" "$REL" || { echo "QG7 FAIL missing gap note: $k"; exit 1; }
done
grep -qi 'xattr -d com.apple.quarantine' "$REL"
grep -qi 'contract-preview' "$REL"

# A3: 范围表必须是 8 行（与 §7.2 表格行数一致）
rows=$(awk '/^## .*Scope/{f=1;next} /^## /{f=0} f && /^\| *[1-8] *\|/' "$REL" | wc -l)
[ "$rows" -eq 8 ] || { echo "QG7 FAIL scope rows=$rows (want 8)"; exit 1; }

# A4: 范围表内不得出现能力夸大（只在 Scope 段内检查，避免误伤"缺口说明"）
awk '/^## .*Scope/{f=1;next} /^## /{f=0} f' "$REL" > "$ART/qg7/scope-section.md"
! grep -Eqi '自动修复|全能力|production-ready|生产可用|AI (优化|驱动)|supports apply' "$ART/qg7/scope-section.md" \
  || { echo "QG7 FAIL overclaim in scope table"; exit 1; }

# A5: 二进制的自我陈述与文档一致
"$XFAST" --version | tee "$ART/qg7/version.txt"
grep -q 'capacity: contract-preview' "$ART/qg7/version.txt"
```

> 路径与标题假设：`RELEASE.md` 的位置与范围段标题以 T-15 `RELEASE.template.md` 为准；若模板用中文标题（如 `## 范围`），把上面 `awk` 的模式改成对应标题即可——**只改匹配写法，不改判据内容**。

### 7.2 判定表

| ID | 判据 | 失败含义 |
|---|---|---|
| QG7-A1 | §7.2 八项必交付在 `RELEASE.md` 均可检出 | 范围表不完整 |
| QG7-A2 | 已知缺口（未签名/未公证/无 aarch64/无 apply/仅 slim）全部显式 | 隐瞒缺口 = 唯一不可接受的结果（§7.1） |
| QG7-A3 | 范围表恰好 8 行 | 增删交付项未走 CR |
| QG7-A4 | Scope 段无能力夸大措辞 | 误导性宣称（R12） |
| QG7-A5 | `--version` 含 `capacity: contract-preview` | 运行时自我陈述缺失（RD6） |
| QG7-A6 | mac 去隔离指引两条路径（`xattr -d` 与"右键 → Open"）均在文档中 | Q4 传导项缺失 |

### 7.3 人工逐条对账表（必须 2 人签字）

| §7.2 项 | 判据原文（摘要） | `RELEASE.md` 对应位置 | 一致？ | 签字 |
|---|---|---|---|---|
| 1 | 公开仓库 + 分支保护 + CI P0–P2 绿 | | | |
| 2 | CLI：`analyze`/`licenses`/`--version`/`--format yaml\|json`，退出码 0/1/2/3/4 | | | |
| 3 | YAML v1 完整 + 两次运行逐字节相同 | | | |
| 4 | React 12 条（async 6/bundle 4/rerender 2），每条有 predicates+span+impact+出处 | | | |
| 5 | 模型约 1.5–2k 节点，`.xfd` v1 可加载，header 含语料 commit | | | |
| 6 | 三平台 slim 产物（Win UPX / Linux musl+UPX / mac ad-hoc 未 UPX） | | | |
| 7 | 合规物资：内嵌 NOTICE + `xfast licenses` 5 份 MIT | | | |
| 8 | `SHA256SUMS`、SBOM、未压缩 `.zip`、`RELEASE.md` | | | |

### 7.4 失败动作

- 判 **不发**（§7.4：QG7 无降级路径）。
- 归 W6 改文档；只允许"把已实现的能力写准确"，**不允许**"把没实现的能力写成已实现"，也不允许"把缺口挪到文档末尾小字"。
- alpha 降级时，QG7 判据不变，只是标题与缺口表述改为 "contract + skeleton preview"。

---

## 8. 门禁与时刻表映射（§7.3）

| 时刻 | 环节 | 涉及门 | 判定产物 |
|---|---|---|---|
| 07:30 | 预检 | §0.1 前置项 | 预检记录（T-24） |
| 10:00 | G0 契约冻结 | 契约文件就位（QG1 前置，不判定） | 冻结记录（T-11） |
| 12:00 | G1 冒烟 | QG1 的 A1/A5/A6 预跑（允许 fail） | 冒烟日志 |
| 14:00 | G2 规则与模型冻结 | QG2 预跑（允许 fail） | 预跑指标 |
| 16:30 | G3 三平台出包 | QG3-A1/A2/A3 | `artifacts/qg3/` |
| 18:00 | **G4 打包冻结** | **QG1 + QG2 + QG4 + QG5** | 4 份 gate-report |
| 19:30 | G5 合规物资 | **QG6 + QG7（初判）** | `artifacts/qg6/`、`qg7/` |
| 20:30 | **G6 go/no-go** | **QG1–QG7 全绿**（复跑 QG1/QG2/QG4） | 全量 gate-report + 架构师签字 |
| 21:00 | 发布 | — | Release 链接 |
| 21:30 | 发布后复验 | **QG3（下载产物）+ 撤稿演练复验**（T-22） | 复验记录；失败则 5 分钟内撤 Release |

规则：**G4 之后任何门禁的判据、命令、fixture 期望都不得修改**；只允许修代码后复跑。20:30 后仍在修复 → 直接走 alpha 路径。

---

## 9. 门禁执行清单（20:30 前逐项勾选）

| 门 | 执行人 | 见证人 | 时刻 | 结果 | 证据路径 | 失败动作已执行 |
|---|---|---|---|---|---|---|
| QG1 契约 | | | | PASS/FAIL | `artifacts/qg1/` | |
| QG2 规则 | | | | PASS/FAIL | `artifacts/qg2/` | |
| QG3 产物 | | | | PASS/FAIL | `artifacts/qg3/` | |
| QG4 离线 | | | | PASS/FAIL | `artifacts/qg4/` | |
| QG5 体积 | | | | PASS/FAIL | `artifacts/qg5/` | |
| QG6 合规 | | | | PASS/FAIL | `artifacts/qg6/` | |
| QG7 诚实 | | | | PASS/FAIL | `artifacts/qg7/` | |

go/no-go 结论：☐ 全绿发 `v0.8.0-beta.0` ／ ☐ 转 `v0.8.0-alpha.0` ／ ☐ 矩阵发布（缺失平台：____）
架构师签字：____________  TPM 副署：____________  时刻：______

---

## 10. 判据冻结与"不得放宽"的边界

**允许**（不属于放宽）：

- 修实现让门禁变绿；
- 按 §7.4 的唯一降级路径发 `alpha.0`；
- QG3 的矩阵发布（失败平台不上架）；
- QG2 的 12 → 8 条（架构师 + 模型，记 `spec/beta0-rules.md` 版本号，QA 只删对应期望）。

**不允许**（放宽判据，视为发布纪律事故）：

| 手法 | 违反 |
|---|---|
| 下调 recall/precision 阈值（0.90→0.85、0.95→0.90） | §7.4 QG2 |
| 放大匹配行容差（2 → 5 行）或改匹配键为"只比 rule" | §7.4 QG2 的"可逐条人工复核"被滥用 |
| 把 `react-guards`/`react-clean` 从统计中剔除 | §7.4 + T-16 必含项 |
| 把 8 MiB 读成 > 8,388,608 B（如 8.4 MB / 8,500,000 B）、只测一个平台 | §7.4 QG5 + ADR-013 D-2 |
| 擦线产物（(8,000,000, 8,388,608]）不标 `size_band: decafail_margin`、不上 G6、W6 不表态 | ADR-013 D-2 补充约束 |
| 关掉 UPX 再测体积 | §4.3 + QG5-A3 |
| 抬高 `--fail-on` 让退出码变 0 | §4.6 退出码语义 |
| schema 放宽 `required`/加 `additionalProperties: true` | §4.5 契约 |
| 跳过 mac `codesign --verify` 或三平台一致性 diff | §7.4 QG3 + R2/RD3 |
| 把 QG6 的"5 份 MIT"改成"≥4" | §7.2 第 7 项 + §6.4 D8 |
| 在 Scope 段用模糊措辞掩盖缺口 | §7.4 QG7 + R12 |

任何一条触碰 = 门禁无效，按"未通过"处理并记入当日复盘（T-23）。

---

## 11. 联署确认项（架构师）

本规格把 §7.4 的七句话翻译成可执行判据，其中以下解释需要架构师书面确认（确认前本文件状态为"判据已定稿、待联署"）：

| # | 待确认解释 | 本文件取值 | 依据 |
|---|---|---|---|
| S1 | `severity` 是否由 `impact` 固定映射（beta.0 未实装 Policy 层） | 不由 fixture 断言，仅断言 `impact_source` | §4.5 示例中 `async.parallel` 的 `severity: high` 与 `impact=CRITICAL` 不同源，说明 severity 属 Policy 输出 |
| S2 | ~~8 MB 的字节解释~~ | **已关闭**：8 MiB = 8,388,608 B（ADR-013 D-2 / CR-007，架构师 12-27 裁定，测试同日联署）；擦线区间另见 §5 与 QG5-A7 | ADR-013 D-2 |
| S3 | QG2 的 recall/precision 聚合方式 | 6 例微平均（micro）+ 行容差 2 | §7.4"6 个 fixture 上 recall≥0.90/precision≥0.95" |
| S4 | QG3 矩阵发布的批准人 | W6 书面批准，架构师签发 | §7.4/§7.2 第 6 项 |
| S5 | QG6 第 5 份 MIT 全文的来源（`vercel-labs`） | 补 `licenses/MIT-VERCEL.txt`，不放宽为"≥4" | §7.2 第 7 项、§6.4 |
| S6 | `summary.estimated_total_gain` 零 findings 取值 | `"none"` | §4.5 示例为 `"medium"`，零值未定义 |

---

## 附录 A：一键串行执行（贴在 G4/G6 的终端里）

```bash
set -euo pipefail
export REPO="$(pwd)"
export XFAST="${XFAST:-$REPO/target/release/xfast}"
export FIX="$REPO/tests/fixtures"
export ART="$REPO/artifacts"
export STAMP="$(date +%Y%m%dT%H%M%S)"
mkdir -p "$ART"/qg{1,2,3,4,5,6,7}
for g in 1 2 4 5 6 7; do
  echo "=== QG$g @ $STAMP ==="
  bash "scripts/gates/qg$g.sh" 2>&1 | tee "$ART/qg$g/gate-$STAMP.log" || { echo "QG$g FAILED"; break; }
done
```

> QG3 不在本循环内：它需要在三台平台机上执行（§3），本机只能跑当前平台那一份。

> `scripts/gates/qg*.sh` 是本文件 §1–§7 命令块的**逐字落地**（T-19 runbook 直接调用它）。落地要求：脚本内容与本文件 diff 为空，除变量外不得有额外分支——脚本与规格不一致时以本文件为准。

## 附录 B：失败动作速查

| 门 | 失败动作（§7.4） | 关键操作 |
|---|---|---|
| QG1 | 不发 | 修契约 → 复跑；否则 alpha |
| QG2 | 降条数；再不行转 alpha | 12→8（CR）→ 复跑；否则 alpha |
| QG3 | 该平台不上架，其余照发 | W6 批准 + RELEASE 标注 + SHA256SUMS 只列实发 |
| QG4 | 不发 | 修网络依赖 → 重跑自检 A0 |
| QG5 | 砍模型/规则子集，不砍契约 | 缩 `.xfd`/规则 → QG2 重跑；仍超 → 关 UPX（W6 批准） |
| QG6 | 不发 | 补 MIT 全文/NOTICE → 复跑 |
| QG7 | 不发 | 改文档如实描述；缺口必须显式 |

## 附录 C：与其它规格的接口

| 上游/下游 | 接口点 |
|---|---|
| T-16 `tests/fixtures/spec/*.md` | QG1/QG2 的 6 例与逐条期望；`expected.findings.json` 由其 §3 表生成 |
| T-14 `spec/ci-stages.md` | P0–P5 的 CI 侧重复执行同一批命令；CI 的负例证明"阶段能被证伪" |
| T-18 `spec/budget-assertions.md` | 冷启动 ≥5 次中位、UPX 前后测量法（QG5 附件） |
| T-19 `spec/dress-rehearsal.md` | 每个时刻调用 `scripts/gates/qg*.sh`，失败分支引用本文件 §0.3 |
| T-22 撤稿演练 | 21:30 复验失败 → 5 分钟内撤 Release；复验清单见 `tests/reviews/T-22-release-rehearsal-qa.md` |
