# T-22 发布/撤稿演练 — QA 复验清单

| 项 | 值 |
|---|---|
| 任务 | T-22 发布与撤稿演练（owner：构建发布 + 产品经理；**测试参与复验**） |
| 复验时点 | 演练 2026-12-30 17:00；正式发布后复验 2027-01-01 21:30 |
| 依据 | `design/Xfast-v0.8.0-beta-design.md` §7.3（21:00 发布 / 21:30 复验 / 撤稿 5 分钟内）、§6.4（发布物 7 类 + slim 命名）、§7.2（八项必交付）、§8.1 R12 |
| 判据来源 | 任务板 T-22 验收标准："草稿 → 公开 → 撤回全流程 ≤ 10 分钟；撤回后仓库状态干净" + `spec/quality-gates.md` §3（QG3 下载复验） |
| 结论 | 待填（12-30 演练后） |

## 1. 演练要证明的两件事

1. **发得出**：草稿 → 公开 → 三平台产物可下载、校验和正确、干净机可跑（复用 QG3）。
2. **撤得回**：从决定撤稿到"下载链接不可用 + 公告已发 + 仓库无残留"≤ 10 分钟；且撤稿后**能重新发**。

QA 的复验立场：不看屏幕截图，只看**可复现命令的输出**与**时间戳证据**。

## 2. 复验项与判据

### 2.1 发布物完整性与命名（R1–R3）

```bash
REL=v0.8.0-beta.0
gh release view "$REL" -R xfast-tools/xfast --json tagName,isDraft,publishedAt,assets \
  | tee artifacts/t22/release.json
jq -r '.assets[].name' artifacts/t22/release.json | sort
```

| ID | 判据 | 失败含义 |
|---|---|---|
| R1 | 资产集合 = `xfast-slim-v0.8.0-beta.0-{windows-x86_64.exe,windows-x86_64.zip,linux-x86_64,macos-arm64}` + `xfast-v0.8.0-beta.0-sbom.cdx.json` + `SHA256SUMS` + `THIRD-PARTY-NOTICES.md` + `licenses/`（若为单文件则 `.zip`） | 发布物资缺件（§6.4 七类） |
| R2 | **不出现** standard 变体资产（beta.0 只发 slim） | 发了不该发的变体（与 QG5-A5 冲突） |
| R3 | `isDraft == false` 且 `publishedAt` 非空；tag 与设计一致（`v0.8.0-beta.0`） | 发布状态/命名错 |

### 2.2 校验和与下载冒烟（R4–R7）

```bash
mkdir -p artifacts/t22/dl && cd artifacts/t22/dl
gh release download "$REL" -R xfast-tools/xfast -p '*'
sha256sum -c SHA256SUMS | tee ../sha256.log
```

| ID | 判据 | 失败含义 |
|---|---|---|
| R4 | `sha256sum -c SHA256SUMS` 全 OK，且 `SHA256SUMS` 只列实际存在的资产 | 校验和与实际不符（R12） |
| R5 | 在**干净机**（无 Rust/Python/node、断网）运行下载产物：`xfast analyze tests/fixtures/react-mini/input --deterministic` 输出与 `expected.yaml` 逐字节一致 | 下载物不可用 / 行为漂移 |
| R6 | mac 产物：`xattr -c` 后 `codesign --verify --verbose=2` 通过且 `Signature=adhoc` | ad-hoc 签名损坏（arm64 直接 `killed: 9`） |
| R7 | `.zip` 备用包解压后二进制 sha256 与 `SHA256SUMS` 中同名条目一致 | 备用包与主产物不同源（AV 误报退路失效） |

### 2.3 撤回动作（R8–R11）

演练时按下表记录**秒级时间戳**（`date -Is`），并在撤稿决定点开始计时：

```bash
# 记时三要素
date -Is                                        # t0 决定撤稿
gh release delete "$REL" -R xfast-tools/xfast --yes --cleanup-tag   # 或按预案改为 draft
date -Is                                        # t1 撤回完成
gh release view "$REL" -R xfast-tools/xfast; echo "rc=$?"            # 期望非 0（已不存在）
curl -sSI "https://github.com/xfast-tools/xfast/releases/download/$REL/SHA256SUMS" | head -1 | tee -a ../withdraw.log
```

| ID | 判据 | 失败含义 |
|---|---|---|
| R8 | `t1 - t0 ≤ 10 分钟`（含公告发布） | 撤回超时（R12 的应急能力不达标） |
| R9 | 撤回后 `gh release view` 返回非 0；下载 URL 返回 `404`/`410`（**记录 HTTP 状态码**） | CDN/缓存导致"名义撤回但还能下" |
| R10 | 仓库状态干净：`git tag -l "$REL"` 为空（若采用删 tag 策略）或 tag 保留但无 Release；`gh release list --json tagName,isDraft` 无 `$REL` 残留草稿 | 残留导致"撤了又像没撤" |
| R11 | 撤稿公告已按 T-27 模板发出，且与 `RELEASE.md` 的缺口表述一致 | 对外口径矛盾（比技术故障更伤） |

### 2.4 撤后再发（R12）

| ID | 判据 |
|---|---|
| R12 | 撤回后能重新上传资产并公开（用同一 tag 或 `-r1` 后缀），步骤时长记录在案；同一 Release 下不出现重复/孤儿资产 |

## 3. 判定与失败动作

| 情形 | 动作 |
|---|---|
| R1–R7 任一失败（演练期） | 记入 `spec/dress-rehearsal-findings.md`（T-23）问题单：问题 / owner / 截止 / 影响门禁；**12-31 前必须关闭**，否则 G6 前升级架构师 |
| R1–R7 任一失败（正式发布后 21:30） | **5 分钟内撤 Release**（§7.3），按 T-27 撤稿公告发布，回归 G6 重新判定 |
| R8 > 10 分钟 | 演练不通过；给出"预热步骤/权限预授权"改进项，12-31 前复演一次（时间盒 15 分钟） |
| R9 仍可下载 | 视为**未完成撤回**；补做 CDN 刷新/删除 asset 再验证，记录实际生效延迟 |
| R10/R11 有残留 | 不通过；写明清理命令与责任人 |
| R12 不可重发 | 不通过（"撤得回但发不回去"会在正式日造成二次事故） |

## 4. 记录表（演练与正演各一份）

| 时刻 | 动作 | 执行人 | 证据（命令输出/链接） | 用时 |
|---|---|---|---|---|
| | 草稿创建 | | | |
| | 资产上传完成 | | | |
| | 转公开 | | | |
| | `sha256sum -c` 通过 | | | |
| | 干净机冒烟通过 | | | |
| | t0 决定撤稿 | | | |
| | t1 撤回完成 | | | |
| | 下载 404 验证 | | | |
| | 公告发布 | | | |
| | 撤后再发完成 | | | |

QA 结论：☐ 通过 ／ ☐ 有条件通过（问题单：____）／ ☐ 不通过
QA 签字：__________  构建发布签字：__________  产品经理签字：__________

## 5. 复验前必须就位的东西

1. `spec/release-assets.md` + `RELEASE.template.md`（T-15）——缺则无法判定"发布物是否齐"（§7.0.4 依赖风险原文）。
2. T-27 的撤稿公告模板——缺则 R11 无法判。
3. `xfast-tools/xfast` 组织权限与 `gh` 登录态（`gh auth status`）——演练前 10 分钟确认。
4. `tests/fixtures/react-mini/expected.yaml` 已锁定——否则 R5 的冒烟没有比对基准。
