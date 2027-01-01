# 勘误 — C-1 YAML v1 契约升级至 1.0.1（CR-012）

日期：2027-01-01 · 适用：r4 及之后候选包 · **旧 HOLD 包字节未改动**

> 本文件随 r4 候选包分发（包内路径 `ERRATA-C1-1.0.1.md`），同时镜像到下载页。

## 事实

| 项 | 旧值（1.0.0） | 新值（1.0.1，CR-012） |
|---|---|---|
| C-1 版本 | 1.0.0 | **1.0.1** |
| `spec/yaml-v1.schema.json` SHA-256 | `b30dbf0f825a0c78b5e13f82f68bcb808c5bffc47cf7ef8eb772f4716d82661c` | **`34ffc74769251e17d9c397bc6cf5e4995a80325cf12b6724cb29e20e35853e1f`** |
| 变更内容 | — | `suppressed.reason` pattern：`^[a-z][a-z0-9_]{2,63}$` → `^[a-z][a-z0-9_.]{2,63}$`（允许 `.`，兼容 F4 黄金 `conflict_with_react.rerender.simple_expression_in_memo`）；其余语义、键序、计数不变量不变 |
| 状态 | 作废 | 已生效（架构师签发 CR-012；Rust 核心联署与用户追签待签） |

实测复核（r4 构建暂存）：schema sha256 = `34ffc74769251e17d9c397bc6cf5e4995a80325cf12b6724cb29e20e35853e1f`；
`validate_c1.py <schema>` → **17/17 PASS**（F1–F6 YAML/JSON schema+键序 14 项、空事实目录骨架 exit 5 两份 2 项、退出码 3 项）。

## 旧 HOLD 包为何未改

| 位置（相对只读发布基目录） | 内容 | 处置 |
|---|---|---|
| `dist-hold/`（13 文件，`SHA256SUMS` 12/12 仍 OK） | 其 `RELEASE.md` 仍记 C-1 `1.0.0` / `b30dbf0f…` | **未改动一字节**（HOLD 物资按原样封存） |
| `xfast-alpha.0-hold/`（工作区只读副本） | 同上 | **未改动一字节** |

> 旧 HOLD 包是 2027-01-01 早期封存的 alpha 契约骨架快照；CR-012 在其封存之后落地。
> 按其自身规则「HOLD 包字节不动、历史 evidence 不改」，本次不修改其任何文件，改以本勘误说明差异：
> **阅读旧 HOLD 包的 C-1 章节时，请以 1.0.1（`34ffc747…`）为准。**

## 对候选包的影响

- r4 的 `RELEASE.md`、`VERIFY-MATRIX.md`、下载页与本文件均按 **C-1 1.0.1 / `34ffc747…`** 记录，并在本机用该 schema 完成 17/17 校验。
- r1 / r2 / r3 历史文档保留当时记录（r2/r3 记 C-1 1.0.0），归档分别位于 `archives/superseded-r1/`、`superseded-r2/`、`superseded-r3/`，仅审计留档、不再分发。
- 实现未改任何 `spec/` 或 `design/` 文件；CR-012 由架构师落地。
