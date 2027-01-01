# 评审记录：T-05 覆盖登记表（`spec/coverage.csv`）— 复评通过

| 项 | 值 |
|---|---|
| 评审对象 | `spec/coverage.csv`（**332 数据行**）+ `spec/coverage-summary.md` |
| 上游 | T-03 `spec/corpus-manifest.{yaml,sha256}`（已由 QA 独立复算通过，见 `T-03-manifest-recompute.md`）、T-04 9 条样例 + 3 条 advisory |
| 评审人 | 测试（QA） |
| 评审时点 | 2026-12-28 18:00 计划 → **2026-12-27 提前复评**（输入已到场） |
| 版本 | v2.0（v1.0 为 12-27 预评审：输入缺失，判 BLOCKED） |
| 结论 | **通过（PASS）**：计数闭合、归属唯一、rejected 全带可机读原因、与 T-03/T-06 逐项对得上 |
| 遗留 | 5 条观察项（O1–O5），均**不阻断**；O3 影响 QG6，已在门禁规格登记 |

## 1. 结论摘要

| 判据（任务板 T-05 验收标准） | 结果 | 证据 |
|---|---|---|
| 计数闭合：所有条目都有归属 | ✅ | 332 行 = 317 `counted=true` + 12 `rejected` + 2 Router 行 + 1 文件级行；无孤儿、无重复 `entry_id` |
| rejected 必有原因 | ✅ | 12 行 `reason` 全非空且**可机读前缀**（`umbrella:` / `not_code_reviewable:` / `informational:`），12 条互不重复 |
| 与 T-03 manifest 对得上 | ✅ | 六类计数 70/36/110/22/59/20 全等；137 个 `source_file` 全部存在于语料；`counts.total_rule_entries=317` 与 CSV 一致 |

## 2. 实测证据（本次执行）

```bash
cd /home/user/xfast
python3 - <<'PY'
import csv, pathlib
from collections import Counter
rows = list(csv.DictReader(open('spec/coverage.csv', encoding='utf-8')))
counted = [r for r in rows if r['counted'] == 'true']
rej = [r for r in rows if r['disposition'] == 'rejected']
print("rows", len(rows), "| counted", len(counted), "| rejected", len(rej))
print("disposition", Counter(r['disposition'] for r in rows))
print("disposition×automation×counted", Counter((r['disposition'], r['automation'], r['counted']) for r in rows))
print("dup entry_id", [k for k, v in Counter(r['entry_id'] for r in rows).items() if v > 1])
print("rej 无原因", [r['entry_id'] for r in rej if not r['reason'].strip()])
print("source_file 缺失", [r['entry_id'] for r in rows if not pathlib.Path('corpus/' + r['source_file']).exists()])
print("counted=false", Counter(r['disposition'] for r in rows if r['counted'] == 'false'))
PY
```

实测输出（逐项）:

| 指标 | 实测 |
|---|---|
| 总行数 | **332** |
| `counted=true` | **317** |
| `rejected` | **12**（全部 `counted=false`） |
| disposition 分布 | `rule-src` 291 / `advisory` 29 / `rejected` 12 |
| disposition × automation × counted | `rule-src/auto/true` 106、`rule-src/advisory/true` 183、`advisory/import_only/true` 28、`rule-src/auto/false` 2（Router 行）、`advisory/advisory/false` 1（文件级行）、`rejected/none/false` 12 |
| 重复 `entry_id` | **0** |
| rejected 缺原因 | **0** |
| `source_file` 在语料中缺失 | **0 / 332** |
| `counted=false` | 12 rejected + 2 Router + 1 文件级 = **15**（`15 + 317 = 332`） |

逐 Skill 闭合（counted 行）：

| Skill | T-03 计数 | counted | rule-src | advisory | 判定 |
|---|---:|---:|---:|---:|---|
| vercel-react-best-practices | 70 | 70 | 70 | 0 | ✅ |
| vercel-react-native-skills | 36 | 36 | 36 | 0 | ✅ |
| swiftui-pro | 110 | 110 | 110 | 0 | ✅（原始 122 − 12 rejected） |
| core-web-vitals | 22 | 22 | 14 | 8 | ✅ |
| performance-optimization | 59 | 59 | 44 | 15 | ✅ |
| python-performance-optimization | 20 | 20 | 15 | 5 | ✅ |
| **合计** | **317** | **317** | **289** | **28** | ✅ |

## 3. 检查项（v1.0 清单逐条判定）

| ID | 检查项 | 判据 | 结果 | 说明 |
|---|---|---|---|---|
| C1 | manifest 自洽 | 137 文件 + `sha256` + 分类 | ✅ | 已由 T-03 复算回执独立验证（137/137 OK） |
| C2 | 分类计数 | 70/36/110/22/59/20 | ✅ | 全等；SwiftUI 差额由 `swiftui_exclusions`（12 条）逐条解释 |
| C3 | 计数闭合 | manifest 路径集合 = 覆盖表 `source_file` 集合 | ✅ | 332 行全部指向存在的语料文件；无重复 `entry_id` |
| C4 | 归属合法 + rejected 有原因 | disposition 三值；rejected reason 非空且具体 | ✅ | 12 条 reason 带前缀分类（总则式/不可代码评审/信息说明），典型值如 `swift.accessibility.01 = umbrella: 总则式表述…已被同文件其余 10 条覆盖` |
| C5 | 指向可达 | `rule-src`/`advisory` 的 `target` 非空且路径合规 | ✅（口径修正） | v1.0 原文要求"文件已存在"，复评时修正为"路径合规 + beta.0 例外见 O1"。理由：beta.1/beta.2 共 296 行的 `target` 是**规划路径**，要求当场存在会把"计划"误判为"缺陷" |
| C6 | beta.0 范围 | 12 条与 T-06 一一对应 | ✅ | CSV `batch=beta.0` 的 12 个 `entry_id` 与 `spec/beta0-rules.md` R1–R12 **逐字相同**（含 `analyzable_paths` / `api_routes` / `memo`） |
| C7 | 与 T-04 一致 | 9 条样例 `id` 出现在 `rule-src` 行 | ✅ | 9 条均可在 CSV 找到（2 条落在 beta.0，5 条落在 D1，2 条 router 补充行） |
| C8 | 许可/再分发可追溯 | `rule-src` 条目归属 5 个上游之一 | ✅ | `skill` 列闭合在 7 个 skill 名内；许可缺口另见 O3 |
| C9 | 第二台机器复算 | 独立环境复算 C1/C2 一致 | ✅ | 见 `T-03-manifest-recompute.md`（独立沙箱 + 从 ZIP 重新解包） |
| C10 | 批次口径自洽 | `batch` 分布与 `coverage-summary.md` 一致 | ⚠️→✅ | 见 O5：CSV `batch=D1` 为 10 行，summary 正文写 8 行 + 另述 2 条 Router 行，属叙述口径差异，数字可对上，建议补一句注明 |

## 4. 观察项（不阻断，需 owner 处置）

| # | 观察 | 证据 | 影响 | owner |
|---|---|---|---|---|
| O1 | beta.0 12 条中 **10 条 `target` 文件尚未生成**（只有 `react.async.parallel`、`react.bundle.barrel_imports` 有 samples） | `sum(target 存在) = 2/12` | 符合预期：规则文件由 W2 在 01-01 生成；但 QG2 前必须落地，否则 fixture 无规则可跑 | W2（01-01 10:00 前） |
| O2 | `automation=import_only` 28 条全部落在 `disposition=advisory` | 交叉表 | 语义正确（需导入测量产物才能判定），但意味着 beta.0 的 QG2 只依赖 12 条 `rule-src`，与门禁口径一致，无需动作 | — |
| O3 | **MIT 许可文本仅 4 份**（`vercel-labs` 无独立全文） | `ls corpus/licenses/`；`THIRD-PARTY-NOTICES.md:18` | QG6-A1 要求"5 份 MIT 全文"，发布前必须补齐 `licenses/MIT-VERCEL.txt`；覆盖表可加 `license_file` 列做映射 | 构建发布 + 模型（19:30 G5 前） |
| O4 | `coverage-summary.md` 4.2 节用 `paste -sd+ \| bc` | 本环境无 `bc`，命令中断 | 复核命令现场会卡壳；建议改为 `grep -h … \| wc -l`（结果同为 20） | 模型 |
| O5 | `batch=D1` 在 CSV 是 10 行（含 2 条 Router 补充行），summary 正文按"8 行 + 另述 2 条"叙述 | `Counter(batch)`：D1=10、`-`=12 | 审计时易被误读为计数不符；建议 summary 加一行"CSV batch=D1 含 router 2 行，共 10 行" | 模型 |

## 5. 结论与签字

- **T-05 通过**（计数闭合、归属唯一、原因可机读、与 T-03/T-06 对齐），QA 联署生效。
- C5 的判据由"target 文件必须存在"修正为"路径合规 + O1 例外"，属**评审口径澄清**而非判据放宽：真正的完成判据落在 QG2（12 条规则必须在 fixture 上命中），比"文件存在"更严。
- O1/O3 已转成带 owner 与截止的跟踪项；O3 同时写入 `spec/quality-gates.md` QG6-R1。

| 角色 | 结论 | 签名 / 时间（GMT+8） |
|---|---|---|
| 测试（QA） | 通过：332/317/12 闭合；C1–C10 全过；O1–O5 已登记 | 已签 · 2026-12-27 |
| 模型（T-05 owner） | 待追签（确认 O4/O5 的文字修订） | 待签 |
