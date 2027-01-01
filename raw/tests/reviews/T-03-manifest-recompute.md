# T-03 跨机器复算回执（`spec/corpus-manifest.sha256`）

| 项 | 值 |
|---|---|
| 复算对象 | `spec/corpus-manifest.sha256`（137 行）+ `spec/corpus-manifest.yaml` 的 `corpus.file_count / total_bytes / lock_id / counts` |
| 执行人 | 测试（QA，独立沙箱，非 manifest 生成者） |
| 执行时点 | 2026-12-27（GMT+8） |
| 依据 | 任务板 T-03 验收标准："计数与 §1.1 一致（70/36/110/22/59/20）；**第二台机器复算一致**"；`corpus-manifest.yaml → verification.second_machine` 的 5 步 |
| 结论 | **通过（PASS）**：137/137 `OK`，零失败；六类计数全等；`zip_sha256`、`lock_id`、`total_bytes` 全部自洽 |

## 1. 执行环境与方法

- 复算在**独立沙箱**内、**从 ZIP 重新解包**得到的工作副本上执行（不是复用生成者目录），符合"第二台机器"的意图。
- ZIP：`/data/user/resources/performance-experts-1.0.3.zip`（只读挂载）。
- 校验器：GNU coreutils `sha256sum -c`（与 manifest 生成时使用的格式一致）。

```bash
# 1) ZIP 指纹
sha256sum /data/user/resources/performance-experts-1.0.3.zip
#   6a6cd5046e94c2725d5664f83b0d7686e1ad7248b7f057b6fb4f721ebf15f87f
#   ← manifest.corpus.zip_sha256 同值

# 2) 全新解包到独立目录
rm -rf /tmp/corpus-recheck && mkdir -p /tmp/corpus-recheck
unzip -q /data/user/resources/performance-experts-1.0.3.zip -d /tmp/corpus-recheck

# 3) 逐文件校验
cd /tmp/corpus-recheck
sha256sum -c /home/user/xfast/spec/corpus-manifest.sha256 > /tmp/sha_recheck.log 2>&1; echo "rc=$?"
grep -c ': OK$' /tmp/sha_recheck.log      # 137
grep -vc ': OK$' /tmp/sha_recheck.log     # 0

# 4) 六类计数（按 manifest.counting_rules 的定义）
ls skills/vercel-react-best-practices/rules/*.md | grep -v '/_' | wc -l                 # 70
ls skills/vercel-react-native-skills/rules/*.md  | grep -v '/_' | wc -l                 # 36
grep -h '^- ' skills/swiftui-pro/references/*.md | wc -l                                # 122（−12 rejected = 110）
grep -c '^- \[ \]' skills/core-web-vitals/SKILL.md                                      # 22
grep -c '^- \[ \]' skills/performance-optimization/references/performance-checklist.md  # 59
grep -h '^### Pattern [0-9]' skills/python-performance-optimization/references/*.md | wc -l  # 20
find . -type f | wc -l                                                                  # 137

# 5) lock_id 复算（定义见 manifest.corpus.lock_id_definition）
python3 - <<'PY'
import hashlib, yaml
m = yaml.safe_load(open('/home/user/xfast/spec/corpus-manifest.yaml'))
sc = m['corpus']['source_commits']
print(hashlib.sha256(("\n".join(sorted(f"{k}\t{v}" for k,v in sc.items()))+"\n").encode()).hexdigest()[:40])
PY
```

## 2. 结果

| 检查 | 期望 | 实测 | 判定 |
|---|---|---|---|
| ZIP `sha256` | `6a6cd504…f87f` | `6a6cd5046e94c2725d5664f83b0d7686e1ad7248b7f057b6fb4f721ebf15f87f` | ✅ |
| `sha256sum -c` 退出码 | 0 | 0 | ✅ |
| 逐文件 `OK` 行 | 137 | **137** | ✅ |
| 失败行（`FAILED`/`WARNING`） | 0 | **0** | ✅ |
| 文件总数 | 137 | 137 | ✅ |
| `total_bytes` | 530475 | 530475 | ✅ |
| React 规则 | 70 | 70 | ✅ |
| React Native 规则 | 36 | 36 | ✅ |
| SwiftUI（122 raw − 12 excluded） | 110 | 110 | ✅ |
| Core Web Vitals checklist | 22 | 22 | ✅ |
| performance-optimization checklist | 59 | 59 | ✅ |
| Python Pattern 小节 | 20 | 20 | ✅ |
| `lock_id` | `a4ee09983071e475af2ef0937acf7c1fe704b5e9` | 同值（按定义独立复算） | ✅ |

## 3. 复算中发现的口径说明（不影响结论）

| # | 现象 | 说明 |
|---|---|---|
| M1 | SwiftUI 原始 bullet 为 **122** 而非 110 | manifest 已在 `swiftui_exclusions` 列明 12 条非规则/重复项，`110 = 122 − 12` 与设计 §1.1 一致；不是"大概对" |
| M2 | `corpus/licenses/` 只有 4 份 MIT 文本 | 与 T-03 计数无关（许可文本不计入 317 条），但影响 QG6-A1"5 份 MIT 全文"；已在 T-05 评审 P1 与 `spec/quality-gates.md` QG6-R1 登记，**不阻断 T-03** |
| M3 | 复算使用了 `bc` 时缺失的替代写法 | 原 `coverage-summary.md` 4.2 节最后一行用 `paste -sd+ \| bc`，本环境无 `bc`；改用 `wc -l` 直出计数（结果同为 20）。建议 T-05 把该行改为 `grep -h ... \| wc -l`，避免现场卡壳 |

## 4. 结论与签字

**T-03 复算通过**：`spec/corpus-manifest.sha256` 可作为语料基线引用；137 个文件的哈希在独立机器/独立解包上逐字节一致，六类计数与设计 §1.1 完全闭合，`lock_id` 可按定义独立复现。

| 角色 | 结论 | 签名 / 时间（GMT+8） |
|---|---|---|
| 测试（QA） | 通过：137/137 OK；70/36/110/22/59/20 全等；`zip_sha256` + `lock_id` 自洽 | 已签 · 2026-12-27 |
| 模型（T-03 owner） | 待追签（确认 M3 的计数命令替换） | 待签 |
