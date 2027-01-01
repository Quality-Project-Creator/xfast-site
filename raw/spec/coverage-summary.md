# T-05 覆盖登记表 — 计数闭合说明

| 项 | 值 |
|---|---|
| 任务 | T-05（覆盖登记表） |
| 负责人 | 模型（决策树模型工程师）+ 测试（联署待签） |
| 截止 | 2026-12-28 18:00 GMT+8 |
| 产出物 | `spec/coverage.csv`（332 数据行）+ 本说明 |
| 上游 | T-03 `spec/corpus-manifest.yaml`、T-04 `rule-src/samples/` 与 `advisory/samples/` |
| 口径 | `disposition ∈ {rule-src, advisory, rejected}`；`counted=true` 表示计入 T-03 六类规则计数 |

## 1. 计数闭合（与 T-03 对得上）

| Skill | T-03 计数 | 登记行（counted） | rule-src | advisory | rejected |
|---|---:|---:|---:|---:|---:|
| vercel-react-best-practices | 70 | 70 | 70 | 0 | 0 |
| vercel-react-native-skills | 36 | 36 | 36 | 0 | 0 |
| swiftui-pro | 110 | 110 | 110 | 0 | 12 |
| core-web-vitals | 22 | 22 | 14 | 8 | 0 |
| performance-optimization | 59 | 59 | 44 | 15 | 0 |
| python-performance-optimization | 20 | 20 | 15 | 5 | 0 |
| **合计** | **317** | **317** | **289** | **28** | **12** |

- `317 = 289 (rule-src) + 28 (advisory)`；`rejected` 12 条**不计入** 317（均为 SwiftUI 原始 122 条 bullet 中被判定为非规则/重复的项，`counted=false`）。
- SwiftUI：原始 122 条 bullet − 12 条 rejected = **110**，与 §1.1 的 110 一致；12 条排除项逐条列在 `corpus-manifest.yaml → swiftui_exclusions`，原因写在 `coverage.csv → reason`。
- 补充登记（`counted=false`，不进入六类计数）：
  - `router.first_load`、`router.backend_api`：通道 d 症状决策树节点，转译 L1 Router 骨架（2 行）。
  - `web.performance.suggestions`：`skills/performance/SKILL.md` 的散文建议（约 45 条）无法确定性枚举条目边界，按文件级登记，beta.2 展开（1 行）。
- 行数核对：`317 + 12 rejected + 2 router + 1 文件级 = 332`。

## 2. 批次分布（counted 行）

| Skill | beta.0 | beta.1 | beta.2 | D1（样例） |
|---|---:|---:|---:|---:|
| React | 12 | 58 | 0 | 0（样例已含在 beta.0 12 条内） |
| React Native | 0 | 35 | 0 | 1 |
| SwiftUI | 0 | 0 | 109 | 1 |
| Core Web Vitals | 0 | 0 | 19 | 3（1 条 rule-src + 2 条 advisory） |
| performance-optimization | 0 | 0 | 57 | 2（1 条 rule-src + 1 条 advisory） |
| Python | 0 | 0 | 19 | 1 |
| **合计** | **12** | **93** | **204** | **8** |

- `beta.0` 的 12 条与 T-06 `spec/beta0-rules.md` 一一对应（async 6 / bundle 4 / rerender 2）。
- `D1` 8 行 = 5 条语料条目（RN 1、CWV 1、perf-opt 1、SwiftUI 1、Python 1）+ 3 条 advisory 样例；另有 `react.async.parallel`、`react.bundle.barrel_imports` 两条样例落在 `beta.0`（T-06 选定），与 d 通道 2 条补充行合计构成 T-04 的 9 条 Rule IR 样例。
  - 9 条 Rule IR 样例对应：`react.async.parallel`、`react.bundle.barrel_imports`、`rn.list.performance_virtualize`、`web.cwv.lcp.02`、`perf.checklist.database.01`、`swift.api.01`、`py.pattern.07` + `router.first_load`、`router.backend_api`。
  - 3 条 advisory 样例对应：`web.cwv.lcp.01`、`web.cwv.inp.01`、`perf.checklist.database.04`。

## 3. 判定口径（保证可复核，不依赖人工印象）

| disposition | 判定标准 | 输出位置 |
|---|---|---|
| `rule-src` | 条目可归约为 ≥1 个可执行事实谓词（`automation=auto` 或 `advisory`；advisory 仅表示不自动改写） | `rule-src/<skill>/<entry_id>.rule.yaml` 或样例路径 |
| `advisory` | 无可静态判定谓词，必须依赖导入的测量产物、运行期数据或基础设施配置 | `advisory/<skill>/<entry_id>.yaml` |
| `rejected` | 非规则：逐字重复、纯信息说明、无违规形态、工具偏好、总则式表述 | 无（`reason` 必填） |

`automation` 三值：`auto`（允许自动判定，patch 另受 G1–G4 闸门约束）、`advisory`（判定但不自动改写）、`import_only`（仅在用户导入 Lighthouse/trace/配置事实后可判定）。

## 4. 复核命令（可直接复制）

```bash
# 4.1 语料哈希与文件数（137 ZIP 文件；另有 2 份 QG6 补充许可见 §5.1）
cd <corpus-root> && sha256sum -c /home/user/xfast/spec/corpus-manifest.sha256 | tail -1

# 4.2 六类计数原始复算
ls skills/vercel-react-best-practices/rules/*.md | grep -v '/_' | wc -l        # 70
ls skills/vercel-react-native-skills/rules/*.md  | grep -v '/_' | wc -l        # 36
grep -h '^- ' skills/swiftui-pro/references/*.md | wc -l                      # 122 原始；减 12 = 110
grep -c '^- \[ \]' skills/core-web-vitals/SKILL.md                            # 22
grep -c '^- \[ \]' skills/performance-optimization/references/performance-checklist.md  # 59
grep -hc '^### Pattern [0-9]' skills/python-performance-optimization/references/*.md | paste -sd+ | bc  # 20

# 4.3 覆盖表闭合（317 counted；12 rejected 且 reason 非空）
python3 - <<'PY'
import csv
rows = list(csv.DictReader(open('spec/coverage.csv', encoding='utf-8')))
counted = [r for r in rows if r['counted'] == 'true']
rej = [r for r in rows if r['disposition'] == 'rejected']
assert len(counted) == 317, len(counted)
assert len(rej) == 12 and all(r['reason'].strip() for r in rej)
from collections import Counter
print(Counter((r['skill'], r['disposition']) for r in counted))
print('rows', len(rows))
PY
```

## 5. 结论与遗留

- 计数闭合：317 条 counted 行全部有唯一归属；12 条 rejected 均带原因；与 `corpus-manifest.yaml` 的 `counts`、`files[].rule_entries` 之和一致。
- 唯一需要在第二台机器/独立 Agent 复核的是 T-03 的哈希基线（`corpus-manifest.sha256`），coverage 本身可在单机由 4.3 命令复算。
- 未发现需修正 manifest 的计数偏差；SwiftUI 的 122→110 差异已通过显式排除表解释，不是"大概对"。

## 5.1 QG6 许可补充（2026-12-27）

| 文件 | 来源 | sha256 | 字节 | 性质 |
|---|---|---|---:|---|
| `licenses/MIT-VERCEL.txt` | `vercel-labs/agent-skills@7c180d90`；上游无 LICENSE 文件（GitHub tree + `/license` API 均 404），MIT 由两份 `SKILL.md` 声明；按标准 MIT 模板重建全文，版权方记 Vercel, Inc. | `779258e3…3e92ee` | 1069 | 补充（不在 ZIP 内） |
| `licenses/PSF-2.0.txt` | BUILD（T-15）占位：slim 不捆绑 CPython/libpython，PSF 义务未触发；声明 standard 变体起生效（ADR-010/Q3） | `a1852981…74f567` | 864 | 补充（不在 ZIP 内） |

- 文件数口径：**137（ZIP 原始）+ 2（QG6 补充）= 139（磁盘实际）**；六类规则计数仍为 317，`coverage.csv` 不变。
- QG6-A1：`grep -c 'Permission is hereby granted' licenses/*.txt` = **5**（4 份原有 + MIT-VERCEL）；QG6-A3 的 PSF 段存在且注明 standard 变体。
- manifest：`corpus.supplemental_file_count=2`、`effective_file_count=139`；`supplemental_files[]` 含两文件来源与重建说明；`qg6.status=closed`。
- 校验文件：`spec/corpus-manifest.sha256`（137 行）+ `spec/corpus-supplemental.sha256`（2 行）。
- 新 manifest sha256：`6881626c…38ee2b`（QG6 补充后重算；T-11 的 T-03 快照需同步刷新）。

## 6. 联署



| 角色 | 结论 | 签名 / 日期 |
|---|---|---|
| 模型（决策树模型工程师） | 计数闭合，提交联署 | 已签 · 2026-12-27 |
| 测试（QA） | 待复核 4.1–4.3 命令输出后签字 | 待签 |
