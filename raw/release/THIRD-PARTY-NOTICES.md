# THIRD-PARTY NOTICES — Xfast v0.8.0-alpha.0

| 项 | 值 |
|---|---|
| 版本 | `v0.8.0-alpha.0`（slim，Linux x86_64） |
| 状态 | **定稿**（G5 合规物资；无“草案”字样，随包分发） |
| 语料 | `performance-experts@1.0.3` |
| 声明总数 | **6**（5 份 MIT 全文 + 1 份 PSF 占位） |
| 维护 | 构建发布（组装）+ 模型（语料出处与清单核对） |

> 本文件是随发布物分发的第三方声明，**不替代** `licenses/` 下的许可全文；两者须同时存在
> （QG6 文件级断言 `tools/release/check_licenses.sh`）。

## Xfast 自有代码

Apache License 2.0，全文见仓库根 `LICENSE`（本文件不重复自有代码许可条款）。

## 内置语料（MIT，共 5 份声明）

| # | Skill | 上游仓库 | 锁定 commit | 许可全文文件 |
|---|---|---|---|---|
| 1 | `performance-optimization` | addyosmani/agent-skills | `7676817c` | `licenses/MIT-ADDY-2025.txt` |
| 2 | `performance` | addyosmani/web-quality-skills | `95d6e255` | `licenses/MIT-ADDY-2026.txt` |
| 3 | `core-web-vitals` | addyosmani/web-quality-skills | `95d6e255` | `licenses/MIT-ADDY-2026.txt` |
| 4 | `vercel-react-best-practices` | vercel-labs/agent-skills | `7c180d90` | `licenses/MIT-VERCEL.txt` |
| 5 | `vercel-react-native-skills` | vercel-labs/agent-skills | `7c180d90` | `licenses/MIT-VERCEL.txt` |
| 6 | `swiftui-pro` | twostraws/SwiftUI-Agent-Skill | `be297ff8` | `licenses/MIT-PAUL-HUDSON.txt` |
| 7 | `python-performance-optimization` | wshobson/agents | `c4b82b0a` | `licenses/MIT-SETH-HOBSON.txt` |

> 7 个 Skill 来自 4 位作者、5 个上游仓库/commit；MIT 声明按**上游仓库**计数为 5 份（同一仓库的多个 Skill 共用一份声明）。
> 表中最后 3 行（SwiftUI / Python）在 `v0.8.0-alpha.0` 未接入规则，但语料原文仍随二进制分发（`xfast licenses` 全量输出），故声明不可省略。

## CPython / PSF（占位声明）

`v0.8.0-alpha.0` 为 **slim** 变体，不含内置 Python 运行时（Q3/D9），因此不触发 PSF 再分发义务。
`licenses/PSF-2.0.txt` 在 slim 包内为占位说明（**占位文件必须随包存在**，否则 `xfast licenses`
的声明数会变成 5，QG6-A1 判红）；`standard` 变体（beta.2 起）才替换为 PSF 全文与 CPython `LICENSE` 摘要。
声明条数在 slim 与 standard 之间恒为 6，差异只在 PSF 正文。

## Vercel 许可全文的取证说明（QG6-R1）

`vercel-labs/agent-skills` 在锁定 commit `7c180d9044c9ae2b442b567aad4e42a28dd5ed62` 上**没有**
`LICENSE` / `LICENSE.md` / `COPYING` 文件（已扫该 commit 的 475 个路径，`licen` 匹配 0 条）；
其 MIT 声明只存在于各 `SKILL.md` 的 frontmatter（`license: MIT`、`metadata.author: vercel`）。
因此 `licenses/MIT-VERCEL.txt` 为标准 MIT 正文＋版权人取自上游 metadata，文件末尾附
`Provenance` 段说明取证过程（不新增、不改写任何许可条款）。

## 全文位置（6 份声明：5 MIT + PSF 占位）

| 文件 | 上游 | 说明 |
|---|---|---|
| `licenses/MIT-ADDY-2025.txt` | addyosmani/agent-skills | 语料 ZIP 原文件，逐字保留版权行 |
| `licenses/MIT-ADDY-2026.txt` | addyosmani/web-quality-skills | 同上 |
| `licenses/MIT-PAUL-HUDSON.txt` | twostraws/SwiftUI-Agent-Skill | 同上 |
| `licenses/MIT-SETH-HOBSON.txt` | wshobson/agents | 同上 |
| `licenses/MIT-VERCEL.txt` | vercel-labs/agent-skills | 上游无 LICENSE 文件；标准 MIT 正文 + 取证说明（见上节） |
| `licenses/PSF-2.0.txt` | PSF / CPython | **slim 为占位声明**：注明自 `standard` 变体（beta.2）起补全文 |

- 二进制内嵌同一份 NOTICE；`xfast licenses --format text` **离线打印上述 6 份声明**，其中 5 份 MIT 为全文
  且与 `licenses/*.txt` 逐字一致（`licenses` 段头逐个给出对应 `sha256`）；PSF 段为占位文本。
- 机械校验：`bash tools/release/check_licenses.sh --dir licenses --notices THIRD-PARTY-NOTICES.md`。
