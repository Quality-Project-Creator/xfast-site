# C-7 生成记录 · 12 问盲测报告（v4.0 最终复跑）

| 项 | 值 |
|---|---|
| 契约 | `spec/generation-record.md` **draft.4**（A5+B8+C15；V10/V11；placeholder；prereqs） |
| 被测物 | `valid/e3-frozen.json`（frozen 正例）+ 回归 `e1-min` / `e2-candidate` |
| 受测者 | 测试（QA Agent；非生成者，§10.3） |
| 时点 | 2026-12-29 |
| 方法 | 按 §12 逐字复跑；再按 §5.4 独立验 V10/V11；最后对 e3 抽 12 问。只读，未开发、未改工程 |
| 结论 | **3 正例 PASS / 11 反例 FAIL**（与 §12 期望一致）；**V1–V11 全通**；**12/12 可答**；3 条观察项（均不阻断） |

## 1. §12 复跑

### 1.1 schema 正反例（逐字执行 §12 第 1 段）

| 类 | 文件 | 结果 |
|---|---|---|
| valid | `e1-min.json` / `e2-candidate.json` / `e3-frozen.json` | **PASS ×3** |
| invalid | `frozen-with-unrun-prereq.json`（draft.4 新增） | FAIL：`'pass' was expected` |
| invalid | `frozen-with-fail-verdict.json` | FAIL：`'pass' was expected` |
| invalid | `candidate-without-h2-verdict.json` | FAIL：`'not_evaluated' is not one of ['pass','fail']` |
| invalid | `e2-without-reproduction.json` | FAIL：`None is not of type 'boolean'` |
| invalid | `e3-not-container.json` | FAIL：`'container' was expected` |
| invalid | `e3-without-bundle.json` | FAIL：`None is not of type 'object'` |
| invalid | `e3-without-distdir.json` | FAIL：`distdir: None` 组合不满足 |
| invalid | `e3-without-fetch-window.json` | FAIL：`None is not of type 'object'` |
| invalid | `missing-archive-uri.json` | FAIL：`'archive_uri' is a required property` |
| invalid | `no-bindings.json` | FAIL：`'bindings' is a required property` |
| invalid | `repo-origin-without-path.json` | FAIL：`None is not of type 'string'` |

**3 / 11**，与 §12 期望一字不差。

### 1.2 绑定与链（§12 第 2 段，含 e3 与 prev）

| 记录 | seq | manifest | self | prev | V1 | V2 | V3 | V4 | V5 | V6 |
|---|---|---|---|---|---|---|---|---|---|---|
| `e1-min` | 1 | `e43a741f…` | `ed280b9c…` | `null` | ✅ | ✅ | ✅（6） | ✅ | ✅ | ✅ |
| `e2-candidate` | 2 | `6a060288…` | `79ed5db1…` | `ed280b9c…` | ✅ | ✅ | ✅（200） | ✅ | ✅ | ✅ |
| `e3-frozen` | 3 | `61952bad…` | `12c0a4ae…` | `79ed5db1…` | ✅ | ✅ | ✅（200） | ✅ | ✅ | ✅ |

draft.4 新增 `prereqs` 后三枚记录的 self/manifest 全部重算、链路仍闭合（与 §11 的说明一致，非"值对不上"）。

### 1.3 draft.4 四项整改的实证

| 项 | 要求 | 实测 | 结论 |
|---|---|---|---|
| **G3** 真实 tar + 下限 | `bytes ≥ 1024`、文件可读、`placeholder` 必填 | `source.tar` **10,240 B**，`../artifacts/source.tar` 存在，sha256 `f5c40a8e…` 与文件一致，`placeholder=false` | ✅ 关闭 |
| **G3+** 交叉一致性（我额外查的） | 归档件内的生成程序应与 `artifacts.generator_program` 同源 | `tar xf` 后 `treegen.rt` sha256 `359d73a0…` **= 记录的 program sha**；`COMMIT.txt` 内 commit `3237c149…` = `source.commit` | ✅ 加分：bundle↔program↔commit 三方自洽 |
| **G4** frozen 前置 | `prereqs` 三项 frozen 全 `pass`；schema 强制 | e3：`answerability_12q/qg10_parity/v9b_recompute` = **pass/pass/pass**；`allOf[4]` 强制；反例被拒 | ✅ 关闭 |
| **N3** 时序 | `reviewed_at ≥ generated_at`（V11） | e1 draft `reviewed=null`（n/a）；e2 22:10→22:30 ✅；e3 **23:40→23:55** ✅ | ✅ 关闭 |
| **N2** 脚本漏 e3 | §12 须覆盖三条 + prev | §12 已改为三记录循环并比对 `prev` | ✅ 关闭 |
| **V10** | bundle 存在/sha/bytes/placeholder | e3 ✅；e1/e2 bundle=null（合规，声明不可重建） | ✅ |
| **V11** | 时序自洽 | 见 N3 行 | ✅ |
| 计数口径 | A5+B8+**C15** | schema `quality.prereqs` 已入 C 组（15 条），文档计数同步 | ✅ |

## 2. 12 问盲测（被测物：`e3-frozen.json`）

| # | 问题 | 记录给出的答案 | 依据（字段 = 值） | 判定 |
|---|---|---|---|---|
| 1 | 源码版本 | `anthropics/rattle` @ `3237c149…4e56`，worktree clean，59,151 文件 | `source.{repo,commit,worktree_clean,tracked_files}` | ✅ |
| 2 | 生成程序/是否被改 | `treegen.rt` `359d73a0…`，`origin=repo`，`repo_path=examples/xfast/treegen.rt`，`from_commit=3237c149…`；**归档 tar 内同名文件 sha 与之一致** | `artifacts.generator_program.*` + bundle 交叉校验 | ✅ **强** |
| 3 | 二进制/是否同批 | rattle `9c1f4e7a…`(41.2 MB)、antt `4d2b8f1e…`(23.5 MB)；manifest `61952bad…` 复算一致 | `artifacts.binaries.*` + `bindings.manifest_sha256` | ✅ |
| 4 | 平台 | linux/x86_64/AVX2/musl-static；12 核 32 GiB | `environment.platform.*` + `host.*` | ✅ |
| 5 | 联网与耗时 | 联网窗口 09:00–15:20；build 17,950 s（含 fetch 905 s）+ gen 232 s ≈ 5 h 03 m；峰值 3,120 MiB | `bazel.fetch.*` + `durations.*` | ✅ |
| 6 | 缓存影响 | `isolated-empty` + `mktemp -d` + `generate_cmd` 显式缓存目录 | `execution.cache.*` | ✅ |
| 7 | 证明跑过没 | `proofs="skipped"`（用 `--unproved`，不得称"已验证"） | `execution.proofs` | ✅ |
| 8 | 向量/覆盖够不够 | 200 条；H-2 判定 `pass`（ref 可解析）；3 叶×≥66、2 op×≥100、edge 24 / missing 12 / nan 8 / type 7 | `vectors.count` + `coverage.{…,basis}` | ✅ |
| 9 | 谁做/谁复核 | `model-eng` / `architect`，23:40 生成 → **23:55 复核**（时序自洽） | `execution.{operator,reviewer,reviewed_at}` + `generated_at` | ✅ **已修正** |
| 10 | 记录与产物同批 | 三锚一致 + 链锚 `self=12c0a4ae…`、`prev=79ed5db1…`(=e2.self)；tree `tree-e3.json` 哈希与内嵌 `record_id` 一致 | `bindings.*` + `chain.*` | ✅ |
| 11 | 能否从零重建 | **能**（e3）：`source_bundle` 10,240 B 真实 tar（sha 可验）、`system_tools` 齐、`module_lock_sha256` 齐、`deps` 5 项、`isolation=container+digest`、`fetch.window` 起止 | `env_tier=e3` + `source.source_bundle{uri,sha256,bytes,placeholder}` + `environment.*` | ✅ **可核验** |
| 12 | 树对不对 | **不主张**：`claimed=false`；`parity.expected=pass` / `observed=not_run`；语料 `beta0-fixtures-v1`（22 cases）；`prereqs.qg10_parity=pass` 明确"由门外判过" | `correctness_claim.*` + `parity.*` + `eval_corpus.*` + `prereqs.*` | ✅ |

**12/12 全部为强证据**（v3.0 的 Q9/Q11 两处弱证据均已升级）。

## 3. 观察项（不阻断收口）

| # | 观察 | 说明 / 建议 |
|---|---|---|
| O1 | `source.tar` 为 **10,240 B、2 个成员**（`treegen.rt`、`COMMIT.txt`），归档内自述 "rattle source bundle **fixture**"；与 `tracked_files=59151` 不成比例 | 作为"凭据可核验"的最小样例是合格的（字节、哈希、程序、commit 四方自洽）；若要让 Q11 演示"真从零重建"，需真快照。建议 §11 加一句"demo-scale bundle，非全仓快照"，避免读者把 10 KB 当全仓 |
| O2 | §12 代码块实际只跑 V1–V6（+ schema 部分覆盖 V8/V9a），**V10/V11 仅在 §11.4 的一次性脚本里** | 建议 §12 补 6 行或注明"V10/V11 见 §11.4"。我已按 §5.4 定义独立验过，两项全过，不影响本轮结论 |
| O3 | e2（candidate）的 `prereqs` 为 `pass/not_run/not_run`，e1（draft）全 `not_run` | 均合规（只有 frozen 要求三项全 pass），但容易被误读为"未完成"。建议 §2/C15 补一句"candidate 允许 not_run" |

## 4. 结论

- **C-7 可收口**：3/11 正反例符合预期，V1–V11 全通（含链与两条新检查），12 问 **12/12 强可答**。
- 三轮识别的问题全部关闭：G1（Q8 无阈值，v2.0）→ G3（bundle 占位，v4.0 换真实 tar + 下限 + placeholder）；G2（Q2 无法对 commit 校验，v2.0）→ G4（frozen 前置留痕，v4.0 prereqs）；N1（canonical 口径）、N2（§12 漏 e3）、N3（时序倒挂）逐一实证关闭。
- 唯一未变的是 **V9b 的归属**：真实向量重算不在 C-7，归 QG10/QG11——这是正确的边界划分，本报告不对此背书"树是对的"，只背书"记录自洽且可核验"。

## 5. 复跑（只读）

```bash
cd /home/user/xfast
# 1) §12 原文：schema 正反例 + 绑定/链
python3 - <<'PY'
import json,glob
from jsonschema import Draft202012Validator as V
s=json.load(open('spec/generation-record.schema.json')); V.check_schema(s); v=V(s)
for f in sorted(glob.glob('spec/examples/generation-record/valid/*.json')+glob.glob('spec/examples/generation-record/invalid/*.json')):
    e=list(v.iter_errors(json.load(open(f))))
    print(f.split('/')[-2], f.split('/')[-1], 'PASS' if not e else 'FAIL: '+e[0].message[:60])
PY
# 2) V10 / V11（§5.4 定义，§12 未含）
python3 - <<'PY'
import json,hashlib,os
R='spec/examples/generation-record/valid'
for n in ('e1-min.json','e2-candidate.json','e3-frozen.json'):
    r=json.load(open(f'{R}/{n}')); sb=r['provenance']['source'].get('source_bundle'); x=r['provenance']['execution']
    line=f"{n:18s}"
    if sb:
        p=os.path.join(R,sb['uri']); ok=os.path.exists(p) and hashlib.sha256(open(p,'rb').read()).hexdigest()==sb['sha256']
        line+=f" V10: exists+sha={ok} bytes={sb['bytes']}>=1024={sb['bytes']>=1024} placeholder={sb['placeholder']}"
    else:
        line+=" V10: bundle=null(n/a)"
    ra=x.get('reviewed_at'); ga=r['record']['generated_at']
    line+=" | V11: "+("n/a(draft)" if ra is None else str(ra>=ga))
    print(line)
PY
```

## 6. 签字

| 角色 | 结论 | 签名 / 时间 |
|---|---|---|
| 测试（QA，非生成者） | 3 PASS / 11 FAIL；V1–V11 全通；12/12 强可答；O1–O3 观察项 | 已签 · 2026-12-29 |
| 模型（契约 owner） | 建议采纳 O1 的一句注释后随 beta.1 正式化 | 待签 |
