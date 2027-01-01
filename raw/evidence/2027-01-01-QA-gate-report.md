# 2027-01-01 QA 独立核验门报告 — Xfast `v0.8.0-alpha.0`（`NOT RELEASED / HOLD`）

| 项 | 值 |
|---|---|
| 日期 | 2027-01-01（GMT+8） |
| 执行人 | QA（测试工程师） |
| 核验对象 | `/home/user/xfast/dist-hold/`（13 个文件）+ `/home/user/xfast/evidence/2027-01-01-G5-assets.md` |
| 前置裁定 | 发布日最终裁定 **`NOT RELEASED`**；`v0.8.0-alpha.0` **HOLD** |
| 本任务边界 | **只读核验**：不发布、不建仓、不打 tag、不上传、**未修改包内任何字节** |
| 方法 | 独立复跑，不把 BUILD 的日志当作通过依据；UPX 解压 / 离线运行均在 `/tmp` 副本上完成 |
| **质量结论** | **`NOT RELEASED / HOLD`** —— 7 项核验中 6 项 PASS、1 项 FAIL（QG7 子项 5，文档事实漂移），**不构成发布放行** |

---

## 0. 判定总表

| 门 | 核验项 | 判定 | 关键读数 |
|---|---|---|---|
| QA-V1 | `SHA256SUMS` 覆盖率与一致性 | **PASS** | 13 文件 = 12 条清单 + 自身；`12/12 OK`；清单与 `find` 结果完全一致（无缺、无多） |
| QA-V2 | `--version` / `analyze` / `licenses` 逐字行为 | **PASS** | `--version` 49 B 逐字节等于期望串；`analyze` stdout **0 B**、exit **5**、cwd 零副作用；`licenses` 8,420 B、5 份 MIT **全文逐字等于**包内文件 + PSF 占位 |
| QA-V3 | 体积 ≤ 8 MiB 且 UPX 后仍可运行 | **PASS** | **161,220 B** ≤ 8,388,608 B（0.1538 MiB，余量 8,227,388 B）；`upx --test [OK]`；解压回 393,528 B / `1fe3d45e…b3199e`（与 G5 声明逐字一致） |
| QA-V4（QG4） | `unshare -rn` 离线跑三命令 | **PASS**（**非 ENV-BLOCKED**） | 三命令在无网络命名空间内全部按预期返回；netns 内 DNS 失败、`curl` 失败、仅 `lo` DOWN → 反证有效 |
| QA-V5（QG6） | `check_licenses.sh` | **PASS** | 两种调用均 exit 0；负例（删 PSF）exit 1 → 门非空转 |
| QA-V6（QG7） | `RELEASE.md` / `README.md` 诚实核对 | **FAIL**（5 子项中 4 PASS、1 FAIL） | 4 条禁止性表述全部满足；`NOT RELEASED / HOLD` 在位；但**「与仓库真实状态一致」不成立**：`licenses` 能力被低报 5 处、QG4 状态过期 1 处（见 §7 与 F-01/F-02） |
| QA-V7 | 契约 `--self-check` + Rule IR 校验 | **PASS** | `15/15` exit 0；Rule IR `12/12` PASS + schema 元校验 PASS + 4 个约定负例全部 REJECTED（另加 3 个自造负例、1 个正对照） |
| 附 | G5 资产门交叉复核（BUILD 证据 §8） | **PASS**（复现一致） | 平台名变体 exit **1**、键名变体 exit **0**，与证据描述逐条一致 |

> **放行判断**：即使 QA-V6 修复，本包仍**不满足发布条件**（QG3 平台矩阵 1/3、QG1/QG2 无运行时证据、仓库与 CI 证据缺失）。**结论不做任何放宽。**

---

## 1. 核验环境与「未修改包」的证明

```
unshare  : util-linux 2.41.5（/usr/bin/unshare）
upx      : upx 5.0.2（/home/user/tools/upx-5.0.2-amd64_linux/upx）
python   : 3.13.5 / jsonschema 4.26.0（Draft202012Validator）
链接方式 : ldd → 不是动态可执行文件（静态 ELF，无 glibc 运行时依赖）
```

核验结束后重跑清单（证明只读）：

```
$ cd /home/user/xfast/dist-hold && sha256sum -c SHA256SUMS
… 12 行全部 OK
OK_count=12
$ find . -type f | wc -l
13
$ find . -type f -printf '%TY-%Tm-%Td %TH:%TM  %s  %p\n' | sort
2027-01-01 08:19   161220  ./xfast-slim-v0.8.0-alpha.0-linux-x86_64
2027-01-01 08:19    14305  ./xfast-slim-v0.8.0-alpha.0-sbom.cdx.json
…（全部文件 mtime 仍为 08:19–08:20，未变）
```

所有会写入的操作（`upx --test`、`upx -d`、离线运行）都在 `/tmp/qa-unshare/` 与 `/tmp/qa-neg/` 的副本上进行。

---

## 2. QA-V1 — `SHA256SUMS` 完整性：**PASS**

```
$ find . -type f ! -name SHA256SUMS | sed 's|^\./||' | sort > /tmp/qa-files.txt   # 12 行
$ awk '{print $2}' SHA256SUMS | sort > /tmp/qa-sums.txt                            # 12 行
$ diff /tmp/qa-files.txt /tmp/qa-sums.txt    → 无差异
EXACT_COVERAGE: all 12 files listed, none extra, none missing

$ sha256sum -c SHA256SUMS
LICENSE: OK
licenses/MIT-ADDY-2025.txt: OK
licenses/MIT-ADDY-2026.txt: OK
licenses/MIT-PAUL-HUDSON.txt: OK
licenses/MIT-SETH-HOBSON.txt: OK
licenses/MIT-VERCEL.txt: OK
licenses/PSF-2.0.txt: OK
README.md: OK
RELEASE.md: OK
THIRD-PARTY-NOTICES.md: OK
xfast-slim-v0.8.0-alpha.0-linux-x86_64: OK
xfast-slim-v0.8.0-alpha.0-sbom.cdx.json: OK
```

- **12/12 OK**，且清单**恰好**等于「包内除自身外的全部文件」——不是「只列了自己想列的文件」。
- 包体共 **13 个文件**。G5 证据 §11 写作「12 个文件」（未含 `SHA256SUMS` 自身），属表述口径差，已记 **F-03**（低）。

---

## 3. QA-V2 — 三命令逐字行为：**PASS**

### 3.1 `--version`（逐字节）

```
$ ./xfast-slim-v0.8.0-alpha.0-linux-x86_64 --version > out 2> err ; echo $?
0
$ od -c out
0000000   x   f   a   s   t       0   .   8   .   0   -   a   l   p   h
0000020   a   .   0       (   c   a   p   a   c   i   t   y   :       c
0000040   o   n   t   r   a   c   t   -   p   r   e   v   i   e   w   )
0000060  \n
$ stat -c%s out   → 49      ; stderr = 0 B
$ cmp out <(printf 'xfast 0.8.0-alpha.0 (capacity: contract-preview)\n')
EXACT_MATCH_no_trailing_extra
```

判定：**逐字一致**，无多余空格 / 前后缀 / 第二行；stderr 空。

### 3.2 `analyze .`（stdout 0 B + exit 5 + 无副作用）

```
$ cd /tmp/qa-analyze          # 空目录
$ <BIN> analyze . > out 2> err ; echo $?
5
stdout_bytes=0   stderr_bytes=920
$ ls -la /tmp/qa-analyze      # 运行后仍为空目录
total 8  .  ..
```

stderr 关键内容（= 诚实的失败说明，非伪报告）：

```
xfast analyze: unavailable in this build - no report was produced.
version  : 0.8.0-alpha.0 (capacity: contract-preview)
reason   : this artifact has no rule engine and no decision model …
  - stdout is empty on purpose: no YAML v1 report is emitted, because a report
    with `findings: []` / `summary.findings: 0` would be a false report;
  …
exit code: 5 (analyze unavailable in this build)
```

判定：**stdout 0 B、exit 5**，且**目标目录未被读取**（无新增 / 修改文件、无缓存落盘）。这与 RELEASE.md「刻意不产出伪报告」的口径一致。

### 3.3 `licenses`（5 份 MIT 全文 + PSF 占位）

```
$ <BIN> licenses > out ; echo $?      → 0
stdout = 8,420 B, 175 行, stderr = 0 B

第 4 行：declarations: 6 (5 MIT full texts + 1 PSF placeholder), embedded at build time
小节：## 1/6 … ## 5/6 MIT；## 6/6 PSF-2.0 — placeholder (standard variant only)
grep -c 'Permission is hereby granted, free of charge' → 5
每节均含 "THE SOFTWARE IS PROVIDED \"AS IS\"" 免责段（5/5）
```

**全文性验证**（关键：不是「摘要」）：把每节正文与包内 `licenses/*.txt` 做逐字比对（忽略首尾空行差异）：

```
MIT-ADDY-2025.txt        body_matches_file=True
MIT-ADDY-2026.txt        body_matches_file=True
MIT-VERCEL.txt           body_matches_file=True
MIT-PAUL-HUDSON.txt      body_matches_file=True
MIT-SETH-HOBSON.txt      body_matches_file=True
ALL 5 MIT BODIES VERBATIM: True
## 6/6 段落含 "PLACEHOLDER" = True
```

判定：**5 份 MIT 全文（逐字等于随包文件）+ PSF 占位**，符合核验要求。
> 该结论与 `RELEASE.md` / `README.md` 的描述**相反**（文档称「仅摘要 / 未内嵌全文」），见 **F-01**。

---

## 4. QA-V3 — 体积门与 UPX 可运行性：**PASS**

```
$ python3 tools/release/size_assert.py --file dist-hold/xfast-slim-v0.8.0-alpha.0-linux-x86_64 \
      --limit-mib 8 --label dist-hold/xfast-slim-v0.8.0-alpha.0-linux-x86_64 --raw <decompressed>
bytes    : 161220
size     : 0.15 MiB (0.16 MB)
limit    : 8 MiB (8388608 bytes)
upx ratio: 0.41 (raw 393528 B, 判据 ≤ 0.80)
QG5 size gate: PASS      → exit=0
```

独立算术：`161220 ≤ 8388608`，余量 **8,227,388 B**，占限值 **1.92%**（远非擦线）。

UPX 侧（对随包文件副本）：

```
$ upx --test xf-t
testing /tmp/qa-unshare/xf-t [OK]
Tested 1 file.        → exit=0

$ upx -d -o xf-dec xf-t
   393528 <-  161220   40.97%   linux/amd64
$ sha256sum xf-dec
1fe3d45ee8f2ac92186ce201be9414848b588549903af2c559d2023a83b3199e
$ ./xf-dec --version
xfast 0.8.0-alpha.0 (capacity: contract-preview)   → exit 0

$ ./xfast-slim-v0.8.0-alpha.0-linux-x86_64 --version   # 压缩态直接运行
xfast 0.8.0-alpha.0 (capacity: contract-preview)   → exit 0
```

判定：
1. 压缩态**可直接运行**（`--version`/`licenses`/`analyze` 均正常，见 §3）；
2. 压缩是**可逆的**：解压产物 SHA 与 G5 声明的 stripped 基线 `1fe3d45e…3199e` **逐字一致**，且字节数 393,528 一致 → 无截断、无额外打包损伤；
3. 压缩比 40.97%（相对 stripped）/ 0.0774（相对 2,083,000 B raw），远低于 0.80 判据。

门非空转的反证（QA 自加，避免「门槛写成 0 也能过」的假绿）：

```
$ size_assert.py … --limit-mib 0
limit    : 0 MiB (0 bytes)     → exit=1（如实变红）
```

---

## 5. QA-V4（QG4）— 离线门 `unshare -rn`：**PASS（实测可判，非 ENV-BLOCKED）**

先证明「命名空间内确实没网」再判绿（否则后面全是假绿）：

```
$ unshare -rn sh -c 'ip addr; getent hosts github.com; curl -s -m 3 https://github.com'
1: lo: <LOOPBACK> mtu 65536 qdisc noop state DOWN group default qlen 1000   ← 仅 loopback 且 DOWN
DNS_FAIL(no resolver)
NET_FAIL(expected)
```

→ 该 netns **无任何可用外网路径**，对照组有效。

三命令（均在 netns 内执行，二进制为随包副本）：

| 命令 | 结果 | 与联网态对比 |
|---|---|---|
| `unshare -rn xf --version` | `xfast 0.8.0-alpha.0 (capacity: contract-preview)`，exit 0 | 完全一致 |
| `unshare -rn xf licenses` | exit 0，stdout **8,420 B**，stderr 0 B | 字节数完全一致 |
| `unshare -rn xf analyze .` | exit **5**，stdout **0 B** | 完全一致 |

```
$ unshare -rn /tmp/qa-unshare/xf --version ; echo $?
xfast 0.8.0-alpha.0 (capacity: contract-preview)
0
$ unshare -rn /tmp/qa-unshare/xf licenses > o 2> e ; echo "$? $(stat -c%s o) $(stat -c%s e)"
0 8420 0
$ unshare -rn ./xf analyze . > o 2> e ; echo "$? $(stat -c%s o)"
5 0
```

补充证据：`ldd` → **不是动态可执行文件**（静态链接），运行时无动态库解析，进一步支持「无网络依赖 / 无 glibc 依赖」。

判定：**QG4 PASS**，且属**真实判定**而非 ENV-BLOCKED。环境中被限制的是 `unshare -n`（需 CAP_SYS_ADMIN），`unshare -rn`（用户命名空间映射）可用 —— 这与 `spec/quality-gates.md` §4.1「容器/无 sudo 场景用用户命名空间」的备用口径一致。

> **但 `dist-hold/RELEASE.md:87` 仍写「QG4 未判定：当前环境无法执行 `unshare -n`」**，与本次可复现的 PASS 冲突 → **F-02**。

---

## 6. QA-V5（QG6）— `check_licenses.sh`：**PASS**

```
$ bash tools/release/check_licenses.sh --dir dist-hold/licenses --notices dist-hold/THIRD-PARTY-NOTICES.md
QG6 license gate: PASS（5 MIT 全文 + PSF 占位 = 6 份声明；NOTICE 5 上游可核对）   → exit=0

$ bash tools/release/check_licenses.sh          # 默认 corpus / 默认 notices
QG6 license gate: PASS（5 MIT 全文 + PSF 占位 = 6 份声明；NOTICE 5 上游可核对）   → exit=0
```

负例（QA 自建，防止「脚本永远绿」）：

```
$ cp -r dist-hold/licenses /tmp/qa-neg && rm /tmp/qa-neg/PSF-2.0.txt
$ check_licenses.sh --dir /tmp/qa-neg --notices dist-hold/THIRD-PARTY-NOTICES.md
QG6 license gate: missing PSF-2.0.txt（slim 为占位声明，QG6-A3 要求存在并注明 standard 起生效）
QG6 license gate: 声明数 5 ≠ 6（5 MIT + PSF）
QG6 license gate: FAIL      → exit=1
```

文件侧事实（与 §3.3 一致）：

| 文件 | 字节 | 类型 |
|---|---|---|
| `licenses/MIT-ADDY-2025.txt` | 1,068 | MIT 全文 |
| `licenses/MIT-ADDY-2026.txt` | 1,068 | MIT 全文 |
| `licenses/MIT-PAUL-HUDSON.txt` | 1,068 | MIT 全文 |
| `licenses/MIT-SETH-HOBSON.txt` | 1,067 | MIT 全文 |
| `licenses/MIT-VERCEL.txt` | 1,069 | MIT 全文 |
| `licenses/PSF-2.0.txt` | 865 | **占位声明**（明示 slim 不含 CPython，standard 起替换为全文） |

判定：**QG6 PASS**，且门具备真实拒绝能力。

---

## 7. QA-V6（QG7）— `RELEASE.md` / `README.md` 诚实核对：**FAIL（子项 5）**

### 7.1 子项逐条

| # | 判据 | 判定 | 证据 |
|---|---|---|---|
| A | 不得把 beta 作为本版口径 | **PASS** | `RELEASE.md:21`「本版不是 beta」；`:34`「不是 beta」；`:79`「为什么是 alpha 而不是 beta」；`:186`「不宣称『beta』」；`README.md:23`「这不是 beta」。全文 `grep v0.8.0-beta` → **0 命中** |
| B | 不得称 12 条已实现 / 可判定 | **PASS** | `RELEASE.md:27`「本版未接线（0 条可判定）」；`:43`「12 条已冻结，0 条接线，0 条可判定」；`:65-72` 表格合计「已冻结 12 / 可判定 0」；`README.md:18`「12 条已冻结，本版 0 条接线」。「已实现」**0 命中** |
| C | 不得称三平台 | **PASS** | `RELEASE.md:15`「仅 Linux x86_64；Windows / macOS 未构建、未上架」；`:45` 交付项 6 判「否」；`:94-101` 四平台逐行状态；`README.md:17` 同口径。`三平台` 的 4 次命中全部为**否定式**（「不是三平台发布」「三平台判据不成立」「不宣称三平台已交付」） |
| D | 不得称 apply / verify 可用 | **PASS** | `RELEASE.md:27`「无 apply/verify」；`:169` 缺口 3「无 `apply` / `verify` / ledger」；`README.md:43` 表格把 `--format`、`apply`、`verify`、ledger 列入「不能用」 |
| E1 | 必须含 `NOT RELEASED / HOLD` | **PASS** | `RELEASE.md:3-8` 顶部引用块「`NOT RELEASED / HOLD`」+「未建仓、未创建 tag、未推送、未创建 Release、未上传」；`README.md:5-9` 顶部同样标注 |
| E2 | 必须与仓库真实状态一致 | **FAIL** | 两处可复现的事实漂移：**F-01**（`licenses` 能力被低报，5 处）与 **F-02**（QG4 状态过期，1 处） |

### 7.2 F-01：`xfast licenses` 能力被低报（5 处，与 §3.3 实测相反）

| 位置 | 原文（摘） | 实测 |
|---|---|---|
| `RELEASE.md:89` | 「QG6 合规 \| 不通过：…但 `xfast licenses` 未输出 5 份全文」 | 实际输出 5 份全文（逐字等于 `licenses/*.txt`） |
| `RELEASE.md:158` | 「摘要输出（8420 B）；不替代 licenses/ 下的 5 份 MIT 全文」 | 8,420 B 内**就是**那 5 份全文 |
| `RELEASE.md:173` | 缺口 7「`xfast licenses` 仅摘要，未内嵌 5 份 MIT 全文」 | 二进制自述 `5 MIT full texts …, embedded at build time` |
| `RELEASE.md:181` | 「`xfast licenses` 当前只打印摘要，不替代 `licenses/` 下的全文」 | 同上 |
| `README.md:43` | 「`licenses`（6 份声明摘要；全文见 `licenses/`）」 | 同上 |

同时 `evidence/2027-01-01-G5-assets.md` §2.2 也沿用了「stdout 8,420 B（摘要）」的低报口径。
方向：**低报（保守）**，不构成虚假宣传；但 QG6 在 `RELEASE.md` 里因此被判「不通过」，属**用错误事实得出门禁结论**，必须在解除 HOLD 前更正。

### 7.3 F-02：QG4 状态过期

`RELEASE.md:87`「QG4 离线 \| **未判定**：当前环境无法执行 `unshare -n`（预检 `UNVERIFIED`）」。
实测：`unshare -rn` 可用且三命令全过（§5）；`evidence/2027-01-01-preflight-0800.log` 的 `UNVERIFIED` 只针对 `unshare -n`（无 CAP_SYS_ADMIN），并**未**验证用户命名空间回退路径。该行应改为「`unshare -rn` 已判定 PASS（`analyze` 按本版设计 exit 5）」，否则对外文档在描述一个不存在的环境限制。

### 7.4 判定

**QA-V6（QG7）= FAIL**。失败项是子项 E2（真实状态），而非 4 条禁止性表述；即便按「只要不夸大就算诚实」的宽口径读，E2 也是 QG7 判据的明文要求，故不给 PASS。

---

## 8. QA-V7 — 契约样例与 Rule IR：**PASS**

### 8.1 `validate_yaml_contract.py --self-check`

```
$ python3 spec/tools/validate_yaml_contract.py --self-check
PASS analyze-empty.yaml / analyze-env.yaml / analyze-full.yaml
… 12 个 invalid / order / semantic 负例逐条 PASS（expected == actual）
15/15 contract examples behave as declared      → exit=0
```

负例不是摆设：`bad-schema-version`（`schema_version: 1 was expected`）、`bad-severity`、`message-too-long`、`non-ascii-message`（`does not match '^[ -~]*$'`）、`order/top-level-order`（键序）、`semantic/findings-unsorted`（排序）、`semantic/summary-mismatch`（`summary.findings=9 but findings=0`）、`unknown-top-level-key` 均按声明原因被拒。

### 8.2 Rule IR 校验（独立复跑，未引用 T-08 记录）

```
schema meta-check: PASS  $id=https://xfast.tools/schemas/rule-ir/1.0.1
                   x-xfast-contract: C-2 / rule-ir / 1.0.1 / frozen / 2026-12-27
```

| # | 文件 | id | 通道 | kind | sha256(16) | 判定 |
|---|---|---|---|---|---|---|
| 1 | `a-react-async-parallel.rule.yaml` | `react.async.parallel` | a | rule | `1f4be27e1e5fe534` | PASS |
| 2 | `a-react-barrel-imports.rule.yaml` | `react.bundle.barrel_imports` | a | rule | `75a7ece0e69411b7` | PASS |
| 3 | `a-rn-list-virtualize.rule.yaml` | `rn.list.performance_virtualize` | a | rule | `651517f3977203e0` | PASS |
| 4 | `b-cwv-lcp-image-preload.rule.yaml` | `web.lcp.image_not_prioritized` | b | rule | `1d235bb66e7fdaf4` | PASS |
| 5 | `b-perfopt-n-plus-one.rule.yaml` | `perf.backend.n_plus_one` | b | rule | `d7de762515389167` | PASS |
| 6 | `c-python-string-concat.rule.yaml` | `py.loop.str_concat` | c | rule | `fb3b2679937bcf8b` | PASS |
| 7 | `c-swiftui-foreground-style.rule.yaml` | `swift.api.foreground_style` | c | rule | `2c3502cbeee9bf9d` | PASS |
| 8 | `d-router-backend-api.rule.yaml` | `router.backend_api` | d | route | `a788932317c2f6d6` | PASS |
| 9 | `d-router-first-load.rule.yaml` | `router.first_load` | d | route | `4728d43a02e19f28` | PASS |
| 10 | `perf-db-connection-pool.advisory.yaml` | `perf.db.connection_pool_missing` | b | advisory | `9fcb421bef68dbe9` | PASS |
| 11 | `web-inp-long-tasks.advisory.yaml` | `web.inp.long_tasks` | b | advisory | `79123ba3931ad303` | PASS |
| 12 | `web-ttfb-budget.advisory.yaml` | `web.ttfb.budget` | b | advisory | `d6039f3383aad77b` | PASS |

```
rule-ir samples: 12/12 PASS
```

负例 / 正对照（QA 自造，含 T-08 记录的 4 条）：

| 用例 | 期望 | 实际 |
|---|---|---|
| N1 删 `impact` | required | REJECTED `'impact' is a required property` |
| N2a `memoization` 组配旧标签 `prefer_higher_impact` | const 违例 | REJECTED `'prefer_removal_over_extraction' was expected` |
| N2b 正对照：`memoization` + `prefer_removal_over_extraction` | 必须接受 | **ACCEPTED**（证明 N2a 不是「一律拒绝」） |
| N2c `js_budget` 配 `prefer_fact_branch` | const 违例 | REJECTED `'prefer_stricter' was expected` |
| N3 `payload.message` 201 字符 | maxLength | REJECTED `… is too long` |
| N4 `channel=c` + `manual_confirmed` 无 `confirmed_by` | required | REJECTED `'confirmed_by' is a required property` |
| N5 未知顶层键 | additionalProperties | REJECTED `Additional properties are not allowed ('unknown_key_xyz' …)` |
| N6 `kind=rule` 无 `verify` | required | REJECTED `'verify' is a required property` |
| N7 非法 `fact` 命名空间 `BadFact` | pattern | REJECTED `'BadFact' does not match '^[a-z][a-z0-9_]*(\.[a-z0-9_]+)+$'` |

契约指纹与 `spec/contract-freeze-record.md` §冻结表逐字一致：

```
b30dbf0f825a0c78  spec/yaml-v1.schema.json      (C-1 1.0.0)
47d8c1d8773a3561  spec/rule-ir.schema.json      (C-2 1.0.1)
e6b808b0dc855ea9  spec/xfd-header.md            (C-3 1.1.0)
838e2f5cfdb1c608  spec/agent-protocol.md        (C-4 1.0.0)
```

判定：**PASS**。

---

## 9. 附：G5 资产门与 SBOM 的交叉复核（BUILD 证据声称项）

```
$ check_assets.sh --dist dist-hold --version 0.8.0-alpha.0 --allow-missing windows,macos
QG5 size gate: PASS / SBOM ok: CycloneDX 1.5 components: 8
G5 asset gate: SHA256SUMS does not cover …-windows-x86_64.exe / .zip
G5 asset gate: FAIL        → exit=1     （与证据 §8.1 一致：`--allow-missing` 只认键名，不认平台名）

$ check_assets.sh --dist dist-hold --version 0.8.0-alpha.0 --allow-missing windows_exe,windows_zip,macos
QG5 size gate: PASS / SBOM ok: CycloneDX 1.5 components: 8 / QG6 license gate: PASS
G5 asset gate: PASS       → exit=0      （与证据 §8.2 一致）
```

SBOM 结构（未做官方 schema 在线校验，见风险 R-04）：

```
bomFormat CycloneDX  specVersion 1.5  components 8
metadata.component: xfast 0.8.0-alpha.0
properties: xfast:generated_by / xfast:release_status / xfast:psf / xfast:sbom_scope
```

结论：BUILD 证据中的两条具有「归因」性质的断言（exit=1 的原因是键名而非资产判定放宽；键名口径下全绿）**均被我独立复现**，不存在掩饰性表述。

---

## 10. 发现（Findings）

| ID | 级别 | 描述 | 证据 | 归属 | 处置 |
|---|---|---|---|---|---|
| **F-01** | 中 | `xfast licenses` 能力被低报：文档称「仅摘要 / 未内嵌 5 份全文」，实际内嵌 5 份 MIT 全文并与包内文件逐字一致；并因此把 QG6 判成「不通过」 | `RELEASE.md:89,158,173,181`；`README.md:43`；G5 证据 §2.2；本报告 §3.3 | PM/文档 owner | 解除 HOLD 前修正 5 处 + QG6 行结论；重算 `SHA256SUMS`（将改变 `RELEASE.md`/`README.md` 的 2 条 SHA） |
| **F-02** | 中 | QG4 状态过期：称「环境无法执行、未判定」，实际 `unshare -rn` 已可判定 PASS | `RELEASE.md:87`；本报告 §5 | PM/文档 owner | 改为「`unshare -rn` PASS；`analyze` 按设计 exit 5，不足以判 QG4 全绿（无分析能力）」 |
| **F-03** | 低 | G5 证据 §11 写「12 个文件」，实际 13 个（未含 `SHA256SUMS` 自身） | 本报告 §2 | BUILD | 下一版证据改为「13 个文件（12 条清单 + `SHA256SUMS`）」 |
| **F-04** | 低 | `check_assets.sh --allow-missing` 不识别平台名 `windows`，只认 `windows_exe`/`windows_zip`；命令写错即得 exit=1，易被误读为「资产缺失」 | 本报告 §9；G5 证据 §9 第 3 行 | 工具 owner | 增加 `windows → windows_exe,windows_zip` 别名映射；或在脚本内对未识别键名直接报错 |
| **F-05** | 中 | raw 态（2,083,000 B / `b7b4cd8f…`）的**临时工作副本已随 `/tmp/alpha0-states` 消失**，本次无法复算；仅 stripped 态可经 `upx -d` 复算并已逐字命中 | 本报告 §4 | BUILD | 三态原始产物应落到持久目录（如 `evidence/artifacts/`）或记录可再生成命令，否则「体积三态」只有两态可复核 |

---

## 11. 残留风险（不因本次核验通过而消失）

| ID | 风险 | 影响 | 现状 / 缓解 |
|---|---|---|---|
| R-01 | **平台矩阵 1/3**：Windows x86_64、macOS arm64 未构建、未上架；Linux aarch64 亦无 | QG3 整门不通过；需 W6 书面批准矩阵例外方可对外 | 文档已逐平台写明；**批准尚未取得** |
| R-02 | **分析能力为 0**：0/12 规则接线、无 `.xfd` 模型、0 nodes | 产品不可用于真实诊断；`analyze` 恒 exit 5 | 已用退出码 5 + stderr 显式拒绝，避免伪报告误读 |
| R-03 | **仓库与 CI 证据缺失**：未建仓、无 tag、无分支保护、无 CI P0–P2 运行记录 | QG1/QG7 的「仓库真实状态」只能靠文档自述 | HOLD 期间无法补齐；解除 HOLD 后首批动作 |
| R-04 | **SBOM 未做官方 schema 在线校验**，且不含构建期 Rust 依赖图 | 供应链可审计性不足 | 离线环境无 `bom-1.5.schema.json`；结构断言 + `check_assets.sh` 已过 |
| R-05 | **无签名产物**：包内无 `.sig`/`.bundle`/`.pem`（0 个），cosign/sigstore 未落地 | 无来源认证，仅有 SHA-256 完整性 | 与 HOLD 状态一致，对外前需补 |
| R-06 | **`strip` 未在本机重放**（无 binutils）；stripped 态仅以 ELF 段表 + 解压回推佐证 | 可复现构建链条缺一环 | 本次 `upx -d` 产物 SHA 命中 `1fe3d45e…`，间接支持；仍需含 binutils 的 runner 重放 |
| R-07 | **文档事实漂移（F-01/F-02）若带进发布** | 对外描述与实际能力不符，可能误导用户与合规审阅 | 已定位到行号，修正成本低，须在解除 HOLD 前完成并重算校验和 |
| R-08 | 包内 `licenses` 帮助文本仍出现「beta.2 and later」的前瞻表述 | 与「本版不是 beta」不冲突（指未来变体），但易被断章取义 | 建议改为「standard 变体起」 |

---

## 12. 解除 HOLD 前必须闭环的清单

1. 修正 F-01（5 处）与 F-02（1 处），并在 `RELEASE.md` 的 QG6 行给出与实测一致的结论；
2. 因 `RELEASE.md` / `README.md` 变更，**重新生成 `SHA256SUMS`** 并二次复算 12/12；
3. 取得 W6 关于「仅 Linux」平台矩阵例外的**书面批准**，或补齐 Windows/macOS 产物（R-01）；
4. 建仓 → 分支保护 → CI P0–P2 绿 → 三处披露 → 上传 → `sha256sum -c` 二次复算 → 30 分钟下载复验（R-03）；
5. 决定签名方案（R-05）与 SBOM 官方校验（R-04）；
6. raw 态产物落持久存储，补齐三态可复算（F-05 / R-06）。

---

## 13. 最终结论

**`NOT RELEASED / HOLD`。**

- 包**在机械层面是自洽且可核验的**：12/12 校验和、二进制三命令行为逐字符合声明、体积远低于门限、UPX 压缩可逆且运行正常、离线无网络依赖（真实判定，非 ENV-BLOCKED）、许可与资产门非空转、四份契约与 12 条 Rule IR 样例全部可通过独立复算。
- 但**不具备发布资格**，理由不是「证据缺失」，而是**能力缺失 + 一处诚实性问题**：规则 0/12 接线（无分析能力）、平台 1/3、仓库/CI/签名证据为空，以及 QG7 子项 E2 因 F-01/F-02 的事实漂移判 **FAIL**。
- 因此：**不放行、不放宽任何判据、不以「除 Windows 外全绿」的口径对外**；`v0.8.0-alpha.0` 维持 HOLD，`dist-hold/` 保持原样未发布。

---
---

# 附录 A — QA-R2 修订复核（2027-01-01 第二轮，只读）

> **阅读顺序**：§0–§13 为 **R1 原始判定，原样保留不改**；本附录为 BUILD 修正后的**增量复核**，只新增结论，不覆盖历史判定。

| 项 | 值 |
|---|---|
| 复核对象 | 修正后的 `/home/user/xfast/dist-hold/`（13 个文件）+ 三份文档 |
| 触发 | BUILD 按 F-01 / F-02 / F-03 修正并重算 `SHA256SUMS` |
| 复核方式 | **只读**：`sha256sum -c`、`cmp`、`grep`、复制到 `/tmp` 后运行；**未改包内任何字节、未发布** |
| 复核时间 | 2027-01-01 08:26 之后（包内文件 mtime：`licenses/PSF-2.0.txt`/`README.md`/`RELEASE.md`/`THIRD-PARTY-NOTICES.md`/`SHA256SUMS` = **08:25**；二进制/SBOM/5 份 MIT = 08:19–08:20，未变） |
| **R2 结论** | **`NOT RELEASED / HOLD`（不变）** —— F-01/F-02/F-03 已**关闭**，QG7 由 FAIL 改判 **PASS**；仍**不放行** |

## A.1 逐项复核（对应任务 4 问）

| # | 复核项 | 判定 | 证据（词条 = 修正后行号） |
|---|---|---|---|
| 1a | 是否如实写明 `licenses` **内嵌 5 份 MIT 全文** | **PASS** | `RELEASE.md:46`「内嵌并离线打印 5 份 MIT 全文（正文与 `licenses/*.txt` 逐字一致）」；`:89` 同；`:158`「8420 B；正文与 licenses/*.txt 逐字一致」；`:181-182`；`README.md:43`「5 份 MIT 全文内嵌，可离线打印」；`THIRD-PARTY-NOTICES.md:59-60` |
| 1b | 是否如实写明 **QG6 PASS** | **PASS** | `RELEASE.md:89`「**通过（文件级 + 内嵌全文）**…`check_licenses.sh` 两种调用 exit 0，删 PSF 的负例 exit 1」；`THIRD-PARTY-NOTICES.md:59-61` |
| 1c | 是否写明 **QG4 在 HOLD 包上 `unshare -rn` PASS** | **PASS** | `RELEASE.md:87`「**在本 HOLD 包上 PASS**：`unshare -rn` 下 `--version`(exit 0) / `analyze`(exit 5) / `licenses`(exit 0) 均按声明；netns 内仅 `lo` DOWN、无路由、DNS 失败」 |
| 1d | 是否保留 **预检 `unshare -n` 仍 UNVERIFIED** | **未写入包内文档（R2-F1）** | 包内 `RELEASE.md`/`README.md`/`THIRD-PARTY-NOTICES.md` 中 `UNVERIFIED` **0 命中**；该口径只出现在 `evidence/2027-01-01-G5-assets.md` §9（`预检脚本用的 unshare -n … 仍 UNVERIFIED`） |
| 2 | 13 个文件计数 + `SHA256SUMS` 12/12 | **PASS** | `find . -type f \| wc -l` = **13**；`sha256sum -c` → **12/12 OK**；`diff`（清单 vs `find` 除自身）= 无差异；G5 证据已改 `:131`「共 **13 个文件** = 12 个被清单覆盖 + `SHA256SUMS` 自身」 |
| 3 | PSF 回退 pin 原文，且与二进制内嵌声明一致 | **PASS** | 文件 864 B、`sha256 = a1852981…f567`，与 `spec/corpus-manifest.yaml:231`、`spec/corpus-supplemental.sha256:2` 登记的 pin **逐字一致**；`cmp` 与 `corpus/licenses/PSF-2.0.txt` 相同；二进制 `licenses` 的 6/6 段 `sha256:` 同为 `a1852981…f567`，且**正文与文件逐字相同** |
| 4 | 是否仍有低报 / 高报 / 「已发布」表述 | **PASS（无高报、无已发布表述；1 处内部证据残留低报 R2-F3）** | 包内文档 `摘要`/`仅打印`/`未内嵌`/`未输出` → **仅 1 处且为正确用法**（`THIRD-PARTY-NOTICES.md:37`「CPython `LICENSE` 摘要」指未来 standard 变体）；`已实现` 0 命中；`已发布`/`已上架`/`已交付`/`三平台` 全部为**否定句**（见 §A.4）；残留低报只在 `evidence/2027-01-01-G5-assets.md:65`「stdout 8,420 B（摘要）」 |

## A.2 修订后复核复算（全部命令由 QA 重跑）

```
# ① 完整性与计数
$ find . -type f | wc -l            → 13
$ sha256sum -c SHA256SUMS           → OK ×12（LICENSE / 5 MIT / PSF / README / RELEASE / NOTICES / 二进制 / SBOM）
$ diff <(find . -type f ! -name SHA256SUMS | sort) <(awk '{print $2}' SHA256SUMS | sort)   → 无差异
OK=12

# ② 变更文件的哈希（4 条更新，8 条不变）
a18529817bf398e0…74f567  licenses/PSF-2.0.txt          （pin 原文，864 B）
405e81526a74c995…254b8c  README.md                     （4,151 B）
cdd72b9c21a6224f…379bf7  RELEASE.md                    （12,839 B）
6f72153b4b8e25ba…71ed4e1  THIRD-PARTY-NOTICES.md       （3,984 B）
ecb355175f9b64c8…e888205e  xfast-slim-…-linux-x86_64   （未变，161,220 B）
c41bb03721a2ad6b…fcdae8e  …-sbom.cdx.json             （未变，14,305 B）

# ③ 三份文档 仓库/包内一致 + RELEASE 下载表自洽
dist-hold/{RELEASE,README,THIRD-PARTY-NOTICES,LICENSE} == 仓库同名文件（cmp 全部相同）
RELEASE.md:125-127 三行哈希 == sha256sum 实测（ecb3551… / c41bb03… / 6f72153…）

# ④ 二进制行为未变（文件 SHA 未变，仍复跑确认）
$ ./xfast-slim-… --version   → xfast 0.8.0-alpha.0 (capacity: contract-preview)，exit 0
$ ./xfast-slim-… licenses    → exit 0，8,420 B，6 份声明
$ ./xfast-slim-… analyze .   → exit 5，stdout 0 B

# ⑤ PSF 与二进制内嵌一致性（逐字比对，程序化）
PSF embedded body == package file: True
declared sha matches file sha  : True
MIT-ADDY-2025/2026、MIT-VERCEL、MIT-PAUL-HUDSON、MIT-SETH-HOBSON body==file: True（5/5）

# ⑥ QG4 在修订包上的实测（复现 RELEASE.md:87 的每一条断言）
$ unshare -rn sh -c 'ip -o link show; ip route show | wc -l; …'
link: 1: lo: <LOOPBACK> … state DOWN（仅 lo，DOWN）
routes: 0
version exit=0 / licenses exit=0 bytes=8420 / analyze exit=5 stdout=0
curl exit=7（默认代理变量）; getent hosts github.com exit=2
$ unshare -rn env -u http_proxy -u https_proxy … curl …   → curl exit=6

# ⑦ 门禁脚本在修订包上重跑
$ check_licenses.sh --dir dist-hold/licenses --notices dist-hold/THIRD-PARTY-NOTICES.md
QG6 license gate: PASS（5 MIT 全文 + PSF 占位 = 6 份声明；NOTICE 5 上游可核对）   → exit=0
$ check_licenses.sh --dir /tmp/qa-neg(删 PSF) …                                     → exit=1（负例仍红）
$ check_assets.sh --dist dist-hold --version 0.8.0-alpha.0 --allow-missing windows_exe,windows_zip,macos
QG5 size gate: PASS / SBOM ok: CycloneDX 1.5 components: 8 / QG6 license gate: PASS
G5 asset gate: PASS        → exit=0
```

## A.3 F-01 / F-02 / F-03 关闭情况

| ID | R1 判定 | R2 状态 | 验证点 |
|---|---|---|---|
| **F-01** `licenses` 能力低报（5 处） | OPEN（中） | **CLOSED** | 5 处全部改写为「内嵌 5 份 MIT 全文 + 与 `licenses/*.txt` 逐字一致」：`RELEASE.md:46`（原 §7.2 第 1 处改为交付项 7 判「是」）、`:89`（QG6 由「不通过」→「通过」）、`:158`、`:181-182`；`README.md:43`。原「缺口 7」已替换为 **PSF pin 原文字段**（`:173`，见 F-01b） |
| **F-01b** PSF 版本串不再手改 | — | **CLOSED（新口径正确）** | `licenses/PSF-2.0.txt` 回退 pin 原文（含 `v0.8.0-beta.0`），并在 `RELEASE.md:173` 主动披露「版本串仍写 `v0.8.0-beta.0`，二进制 `licenses` 头部注明 reused unchanged」；二进制头部确有该 note → **披露属实**，不构成「以 beta 为本版口径」 |
| **F-02** QG4 状态过期 | OPEN（中） | **CLOSED（附 R2-F1 建议）** | `RELEASE.md:87` 已改为「在本 HOLD 包上 PASS」并给出 netns 证据；不再出现「无法执行 `unshare -n`」。**但「预检 `unshare -n` 仍 UNVERIFIED」未写入包内文档** → 见 R2-F1 |
| **F-03** 文件计数 | OPEN（低） | **CLOSED** | G5 证据 `:131`「共 13 个文件 = 12 个被清单覆盖 + `SHA256SUMS` 自身」；与本次实测一致 |
| F-04 `--allow-missing` 不认平台名 | OPEN（低） | **仍 OPEN** | 修订未触及脚本；平台名变体仍 exit=1（R1 §9 复现结论不变） |
| F-05 raw 态不可复算 | OPEN（中） | **仍 OPEN** | G5 证据仍引用 `/tmp/alpha0-states/xfast.raw`；该目录在 QA 沙箱不存在，raw 态（2,083,000 B / `b7b4cd8f…`）仍无独立复算路径 |

## A.4 「低报 / 高报 / 已发布」全文扫描（包内三文档）

```
$ for pat in 已实现 可判定 三平台 已发布 已上架 已交付 beta apply verify 摘要 未内嵌 未输出; do …
已实现    hits=0            → 无「已实现 12 条」类高报
可判定    hits=6            → 全部为「0 条可判定 / 12 条规则可判定（否定引用）」
三平台    hits=4            → 「不是三平台发布」「三平台判据不成立」「不宣称三平台已交付」+ 交付项 6 判「否」
已发布    hits=4            → 「不得当作已发布的证据」「没有任何已发布版本」「请勿引用已发布表述」「不宣称已发布」
已上架    hits=0
已交付    hits=1            → 「不宣称三平台已交付」
beta      hits=11           → 10 条为否定/文件名/未来变体（beta.2 起）；1 条为 PSF pin 披露（`:173`）
apply     hits=3 / verify 3 → 全部为「无 apply / verify / ledger」「不能用」列
摘要      hits=1            → `THIRD-PARTY-NOTICES.md:37`「CPython LICENSE 摘要」（指 standard 变体，用法正确）
未内嵌 / 未输出 hits=0
```

**无高报、无「已发布/已上架/已交付」肯定表述**；`RELEASE.md` / `README.md` 顶部 `NOT RELEASED / HOLD` 仍在位（`:3-8` / `:5-9`）。

## A.5 R2 新发现（均为低危，不改变结论）

| ID | 级别 | 描述 | 证据 | 建议 |
|---|---|---|---|---|
| **R2-F1** | 低-中 | 包内文档只写「QG4 在本 HOLD 包上 PASS」，**未写**「预检口径的 `unshare -n` 仍 `UNVERIFIED`」。读者可能把该行读成 QG4 全门通过（QG4 原始判据用的是 `unshare -n` + CI P4） | 包内 `UNVERIFIED` 0 命中；`evidence/2027-01-01-G5-assets.md:314-321` 有该对照 | `RELEASE.md:87` 补一句「预检 `unshare -n` 仍 UNVERIFIED，CI/三平台口径待在具备 CAP_SYS_ADMIN 的 runner 补证」（须同步重算该文件 SHA） |
| **R2-F2** | 低 | `RELEASE.md:87` 写「DNS 失败（`curl` exit 6）」，该码只在**去掉代理变量**时成立；默认环境（`http_proxy=127.0.0.1:18080`）实测 `curl` exit **7** | 本轮实测：`curl(no-proxy) exit=6` / `curl(default-env) exit=7` | 改为「`curl` 非零（去代理 6 / 保留代理 7）」，避免把单一环境的具体码写成普适事实 |
| **R2-F3** | 低 | 内部证据 `evidence/2027-01-01-G5-assets.md:65` 仍写「stdout 8,420 B（摘要）」，与其自身新增 §7.1「内嵌并打印 5 份 MIT 全文（非『仅摘要』）」**自相矛盾** | G5 证据 `:65` vs `:180-182` | 下一轮把 `:65` 改为「8,420 B（6 份声明，含 5 份 MIT 全文）」（不影响随包文档） |

## A.6 修订后门判定（增量，R1 原判定保留）

| 门 | R1 | **R2** | 变化说明 |
|---|---|---|---|
| QA-V1 校验和与计数 | PASS | **PASS** | 13 文件 / 12 条清单 / 12/12 OK / 覆盖无缺无多 |
| QA-V2 三命令逐字 | PASS | **PASS** | 二进制 SHA 未变（`ecb3551…`），三命令复跑一致 |
| QA-V3 体积 + UPX | PASS | **PASS** | 161,220 B 未变；`upx --test`/`-d` 复算仍命中 `1fe3d45e…` |
| QA-V4（QG4）离线 | PASS | **PASS** | 修订包上 `unshare -rn` 三命令复现；`routes=0`、仅 `lo` DOWN |
| QA-V5（QG6）合规 | PASS | **PASS** | 新 PSF（pin 原文本）下正例 exit 0、负例 exit 1 |
| QA-V6（QG7）诚实 | **FAIL** | **PASS（原 FAIL 关闭）** | 4 条禁止性表述 + `NOT RELEASED/HOLD` + **与真实状态一致**（F-01/F-02 已修）；残余 R2-F1/R2-F2 为**建议级**，不影响「不夸大、不虚构」判定 |
| QA-V7 契约 / Rule IR | PASS | **PASS**（本轮未再变更，R1 结果持续有效） | `spec/` 未被本轮修正触及（`sha256` 与前次一致） |

## A.7 R2 最终结论

**`NOT RELEASED / HOLD`。**

1. **修正到位**：F-01（`licenses` 内嵌 5 份 MIT 全文 + QG6 PASS）、F-02（QG4 `unshare -rn` PASS）、F-03（13 个文件计数）三项**实测关闭**；PSF 已回退 pin 原文（`a1852981…`）且与二进制内嵌声明**逐字一致**；`SHA256SUMS` 重算后 **12/12**，4 条变更哈希自洽，二进制/SBOM/5 份 MIT 未变。
2. **文档诚实性恢复**：无高报、无「已发布/已上架/已交付」肯定表述，`NOT RELEASED / HOLD` 三处标题级标注齐备；QG7 由 FAIL 升为 **PASS**。
3. **仍不放行**：能力侧未变——规则 **0/12 接线**、`analyze` 恒 exit 5、平台 **1/3**、无仓库/tag/分支保护/CI 运行证据、无签名产物、SBOM 未做官方 schema 校验、raw 态不可复算（F-05）、`check_assets.sh` 别名缺陷（F-04）。
4. **放行前仍需闭环**：取得 W6「仅 Linux」矩阵例外书面批准 → 建仓/分支保护/CI P0–P2 绿 → 上传后 `sha256sum -c` 二次复算 + 30 分钟下载复验；建议同时采纳 R2-F1（补 `unshare -n` UNVERIFIED 口径）与 R2-F2（curl 退出码表述），二者若改动 `RELEASE.md` 须**再次重算 `SHA256SUMS`**。
5. **本附录不构成发布授权**：`dist-hold/` 仍为本地未发布包，任何「已发布」引用均无效。
