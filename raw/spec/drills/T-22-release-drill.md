# T-22 发布与撤稿演练（runbook + 记录）

| 项 | 值 |
|---|---|
| 任务 | T-22 发布与撤稿演练（构建发布 + 产品经理 联署） |
| 计划时点 | 2026-12-30 17:00（GMT+8），01-01 21:00 实战复用 |
| 本次执行 | **未执行（BLOCKED）** |
| 阻塞点 | 无 GitHub 凭据 ⇒ 无法创建草稿 Release / 转公开 / 撤回；无 T-21 的三平台产物 ⇒ 无法演练“资产齐全”路径 |
| 升级对象 | 架构师 / W6 |
| 依据 | 设计 §6.4、§7.2 必交付第 8 项、§7.3（21:00 发布 / 21:30 复验 / 5 分钟内可撤）、R12 |
| 联署 | 产品经理：撤稿后的对外措辞（T-27 撤稿模板）与是否重发 `alpha.0` |
| 与 PM 侧文档的关系 | 本文是**执行侧**（命令、计时、干净性判定）；PM 侧脚本与记录表见 `docs/T-22-release-retraction-drill.md`。演练统一用占位版本 **`v0.0.0-drill`**（私有仓库，不发任何对外公告），本文命令中的 `$VERSION` 在演练时取该值 |

---

## 1. 验收标准

| # | 判定项 | 判定方式 |
|---|---|---|
| A1 | 草稿 → 公开 ≤ 10 分钟 | 计时表（§4）总时长 ≤ 600 s |
| A2 | 撤回 ≤ 5 分钟（§7.3 要求） | 从“决定撤”到“页面 404 + tag 删除/保留决策完成” ≤ 300 s |
| A3 | 撤回后仓库状态干净 | `gh release list` 无该版本；`git ls-remote --tags` 无残留（按决策）；无 orphan asset |
| A4 | 撤稿公告同步 | T-27 撤稿模板已填并发出（PM 负责） |
| A5 | 撤回过程可复现 | 全部动作走脚本/命令，不依赖网页点击 |

## 2. 时间预算（A1 ≤ 600 s 的拆解）

| 步 | 动作 | 预算 | 说明 |
|---|---|---|---|
| 1 | 上传 7 个资产到草稿 | 90 s | 总体积 < 30 MB，正常 30–60 s |
| 2 | QG1–QG7 逐项核对并签字 | 180 s | 用 `spec/quality-gates.md` 的 checklist，禁止“目测” |
| 3 | 转公开（`--draft=false`） | 30 s | API 立即生效 |
| 4 | 页面自检（资产可见、大小与 SHA256SUMS 一致） | 90 s | 打开 7 个链接，抽 2 个下载 |
| 5 | 公告（PM，T-27 模板填空） | 120 s | 与转公开并行，不占串行时间 |
| 6 | 缓冲 | 90 s | 用于重试一次失败步骤 |
| — | 合计 | ≤ 510 s（余量 90 s） | — |

撤回预算：删 Release（10 s）+ 删 tag（10 s）+ 校验 404（30 s）+ 公告（120 s）≈ 170 s。

## 3. 命令序列（演练与实战同一套）

### 3.1 草稿

```bash
export GH_TOKEN=<repo-admin>
VERSION=0.8.0-beta.0
cd dist
gh release create "v$VERSION" --draft \
  --title "Xfast v$VERSION — contract + skeleton preview" \
  --notes-file RELEASE.md \
  xfast-slim-v$VERSION-windows-x86_64.exe \
  xfast-slim-v$VERSION-windows-x86_64.zip \
  xfast-slim-v$VERSION-linux-x86_64 \
  xfast-slim-v$VERSION-macos-arm64 \
  xfast-slim-v$VERSION-sbom.cdx.json \
  SHA256SUMS THIRD-PARTY-NOTICES.md

gh release view "v$VERSION" --json isDraft,assets \
  --jq '{draft:.isDraft, n:(.assets|length), names:[.assets[].name]}'
# 期望: {"draft":true,"n":7,...}
```

### 3.2 转公开

```bash
START=$(date +%s)
gh release edit "v$VERSION" --draft=false
gh release view "v$VERSION" --json isDraft --jq .isDraft      # false
END=$(date +%s); echo "publish seconds: $((END-START))"
```

### 3.3 撤回（决策点：是否保留 tag）

```bash
# 默认：保留 tag（便于复现构建与事后取证），只撤 Release 与资产
gh release delete "v$VERSION" --yes

# 若 W6 决定连 tag 一起撤（例如 tag 指向了错误提交）：
#   gh release delete "v$VERSION" --yes --cleanup-tag
#   注意：--cleanup-tag 会删除远端 tag，复现构建能力随之丢失，必须 W6 明确批准。

gh release view "v$VERSION" || echo "release gone (expected)"
gh api "repos/xfast-tools/xfast/releases/tags/v$VERSION" >/dev/null 2>&1 \
  && echo "API still returns release: 撤回未完成" || echo "API 404: ok"
```

### 3.4 “状态干净”的判定

```bash
gh release list --limit 20 | grep -c "v$VERSION"        # 期望 0
gh api "repos/xfast-tools/xfast/releases?per_page=100" \
  --jq '[.[] | select(.tag_name=="v'"$VERSION"'")] | length'   # 期望 0
git ls-remote --tags origin "v$VERSION"                 # 保留 tag 时有输出；删除后无输出
```

## 4. 记录表（演练时填写）

| 步 | 时间 | 执行人 | 结果 | 用时(s) | 证据 |
|---|---|---|---|---|---|
| 建草稿 | | 构建发布 | 未执行（无凭据） | — | — |
| QG 核对 | | 构建发布 + 测试 | 未执行 | — | — |
| 转公开 | | 构建发布 | 未执行 | — | — |
| 页面自检 | | 产品经理 | 未执行 | — | — |
| 撤回 | | 构建发布 | 未执行 | — | — |
| 干净性校验 | | 构建发布 | 未执行 | — | — |
| 撤稿公告 | | 产品经理 | 未执行 | — | — |
| **总计** | | | **未达成 A1/A2** | — | — |

## 5. 演练必须覆盖的三种“坏情况”（比顺利路径更有价值）

| # | 注入的坏情况 | 期望行为 | 判定 |
|---|---|---|---|
| E1 | 草稿里少一个平台产物 | `gh release create` 前被 `check_assets.sh` 拦住（G5 红），根本进不了草稿 | 必须先跑 G5，再建草稿 |
| E2 | 资产上传后才发现 mac 未签名 | 撤回决策在 5 分钟内做出；RELEASE 若已公开需同步撤稿公告（T-27） | 计时 ≤ 300 s |
| E3 | 转公开后 30 分钟下载复验发现坏包 | 按 §7.3 21:30 分支：撤 Release + 公告；**不回滚 tag**（便于定位坏包对应提交） | 干净性校验全过 |

## 6. 风险与对策（R12 落地）

| 风险 | 现象 | 对策 |
|---|---|---|
| CDN/页面缓存 | 撤回后 zip 直链仍可下载数分钟 | 以 API `404` 为判定依据，不以页面为准；公告里不承诺“立刻全部失效” |
| 资产已被人下载 | 撤回不等于收回 | 公告说明“该版本作废，请勿使用”，并保留 SHA256SUMS 说明 |
| tag 误删 | 复现构建断链 | 默认保留 tag；`--cleanup-tag` 需 W6 批准 |
| 撤稿后无版本可发 | 用户当天拿不到东西 | 按 §7.4 改发 `v0.8.0-alpha.0`（同日同仓库），标题写 contract + skeleton preview |

## 7. 复跑指令

```bash
GH_TOKEN=<repo-admin> bash tools/release/publish_drill.sh v0.8.0-beta.0 dist   # 见该脚本头注释
```
