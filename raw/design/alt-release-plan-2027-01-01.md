# Xfast 替代发布路径方案（不依赖 GitHub）

| 项 | 值 |
|---|---|
| 文档 ID | `ALT-REL-2027-01-01` |
| 版本 / 状态 | v1.0 — **草案（draft）**：待用户 / PM 批准 + W6 签发；批准前不得据此对外发布 |
| 日期 | 2027-01-01（GMT+8） |
| 角色 | 架构师（方案 owner）；构建发布（载体执行）；产品经理（公告）；测试（复验判据） |
| 目的 | 用户要求「不依赖 GitHub 的替代发布路径，并保持原要求」。本文把发布载体从 GitHub 换成**自持静态发布源（origin）**，原 §7.2 / §7.4 的**判据与诚实口径一字不放宽**，只替换「载体与传输」 |
| 变更控制 | 记为 **CR-011**（`design/cr-log.md`），**不改 v1.0 签字页**（`design/Xfast-v0.8.0-beta-design.md` 指纹保持 `329b9247…2cf1da`） |
| 基线指纹 | 设计 v1.0 `329b92474c5e38c63fe9f250f10f3d55c31989b4abcaa79b38d9ddb3226cf1da`；签字补充单 `937b30e0…b1b554ee8`；QG 规格 `e815059f…6d82ac4b`；发布物资规格 `e856e2e6…f403feade`；CR 登记册（追加前）`7d68ca3e…f89750663` |
| HOLD 包基线 | `dist-hold/` **13 文件**；`SHA256SUMS` **1,080 B / 12 条 / 自身 `0774b934…3989e20`**；UPX 二进制 `161,220 B / ecb35517…88205e` |
| 今日结论 | **仍为 `NOT RELEASED`**：GitHub 不再是必要条件，但替代 origin 的公网入口今日同样不存在 → 不发布；本文只给可执行方案与验收判据 |

> **一句话**：把「GitHub Release」替换为「**一个可自证的静态 origin**（不可变路径 + `SHA256SUMS` 唯一权威 + 清单指纹外置 + 5 分钟可撤墓碑）」；代码面如需「公开仓库 + 分支保护 + CI」再由替代 forge（GitLab/Gitee/Gitea）承担。**能换的是载体，不能换的是判据与诚实**。

---

## 0. 摘要（一页读完）

### 0.1 裁定

| # | 结论 |
|---|---|
| 1 | **GitHub 从「唯一载体」降为「可选镜像之一」**：本方案不依赖 GitHub 的任何 API、Release、Pages、Actions 或凭据 |
| 2 | **替代路径 = 双平面**：分发面用「自持静态 origin（主）+ 只读镜像 + 冷归档」；代码面用「替代 forge 或自建 Gitea」，二者解耦，任一不可用不拖死另一方 |
| 3 | **原要求保留方式 = 9 条不变量**（§1.2）：同日单源、清单唯一权威、30 分钟下载复验、5 分钟可撤、能力逐字标注、合规随包、不改签字页、不降判据、不美化 |
| 4 | **今日可用性**：T0 本地/离线包 **可用**（已实测 12/12 校验、撤稿 0.025 s）；T1 自持 origin / T2 对象存储 / T3 替代 forge **均 BLOCKED**（无域名 TLS、无凭据、无账号） |
| 5 | **今天仍不发**：无公共 origin 即无「可下载 + 可复验 + 可撤」的发布对象；沿用 `evidence/2027-01-01-W6-decision.md` §10 的 `NOT RELEASED` 结论 |
| 6 | **可满足 / 受限的总账**：§7.2 八项中 **2 项完全可满足**（#3 契约、#7 合规）、**1 项部分**（#8，缺公共 origin 与 Windows zip）、**1 项条件可满足**（#1，需 T3 forge）、**4 项受实现/环境限制**（#2 部分、#4、#5、#6）——逐条见 §11 |

### 0.2 能做什么 / 不能做什么（今天）

| 能做（已实测或已有证据） | 不能做（环境受限，非方案缺陷） |
|---|---|
| 把 `dist-hold/` 原字节发布到任意静态 origin，并从 origin 下载后 `sha256sum -c` **12/12 OK** | 提供**公网**下载页：无域名 TLS（`xfast.tools` / `dl.xfast.tools` 握手中断）、无主机/对象存储凭据 |
| 由 `SHA256SUMS` 派生 `index.json`，页面数值不手抄 | 在 GitHub 建仓/发 Release：`createRepository` 403、`POST /user/repos` 403、组织 404（既有证据） |
| 撤稿：公开文件移出 web 根 + 墓碑页，origin 侧 **0.025 s**，二进制立即 404 | 替代 forge 建仓：GitLab/Gitee/Codeberg 可达，但**无账号与 token**（环境变量扫描为空） |
| 离线包内完成 NOTICE / `licenses/` / SBOM / 清单全量校验 | 代码签名：仅有 `openssl`，无 `cosign` / `minisign` / 密钥 → 只能**明示未签名** |
| 公告、能力标注、撤稿文案按模板出稿并做 QG7 对账 | Windows / macOS 产物：无交叉链接器、无 mac 主机（既有证据） |

---

## 1. 「保持原要求」的定义

### 1.1 原要求锚点（逐字引用，不改）

| 来源 | 原文要点 |
|---|---|
| §7.2 第 1 项 | 「公开仓库 + 分支保护 + CI P0–P2 绿」——主分支受保护，PR 必须过 P0/P1/P2 |
| §7.2 第 8 项 | 「发布物资：`SHA256SUMS`、SBOM、未压缩 `.zip` 备用包、`RELEASE.md`（含范围表、已知缺口、macOS 去隔离指引）」 |
| §7.3 21:00 | 「发布：仓库转公开 + Release + 三产物」；21:30「从 Release 下载三产物，干净机跑通」；失败「撤 Release（5 分钟内可撤）」 |
| §7.4 | 「唯一降级路径…→ 发 `v0.8.0-alpha.0`（**同日、同仓库**）…**允许不达标能力，不允许不诚实标注**」 |
| §7.0.4 | GitHub 组织与仓库创建权限缺失时「改用个人仓库起步，后续转移（需 PM 同意）」 |
| §7.0.5 | 「门禁判据放宽 → **不允许**，直接驳回」；§7.2 必交付项增删 → 用户/PM + 架构师 |
| W6 §10.3 | 禁止「Gist / 网盘 / 邮件附件 / 本地 zip 对外分发」，因其破坏「同日同仓库 + 可复验 + 5 分钟可撤」 |

### 1.2 不放宽的 9 条不变量（替代路径必须逐条满足）

| ID | 不变量 | 替代路径下的落地物 | 判据 |
|---|---|---|---|
| I1 | **同日、单源、单版本** | 一个发布单元 = 一个版本目录 + 一份 `SHA256SUMS`；同日只允许一个对外 origin | 目录与清单一一对应；同日第二个 origin = 第二个事实，禁止（除撤稿） |
| I2 | **清单唯一权威** | `SHA256SUMS` 覆盖除自身外全部文件；页面/`index.json` 全部由它派生 | `sha256sum -c` 全 OK；条目集合 ≡ 实发文件集合（无缺、无多） |
| I2a | **清单指纹外置**（替代 GitHub 的 Release 元数据可信锚） | 公告与替代 forge 记录中公布 `SHA256SUMS` 的 SHA-256 | 公告里必须有 64 位清单指纹；页面不得自称唯一可信源 |
| I3 | **30 分钟内从 origin 下载复验** | 干净目录/容器从 HTTP(S) 实际下载后校验，不允许拿本地包冒充 | 21:00 发布口径下 21:30 前完成；日志落盘 |
| I4 | **5 分钟内可撤** | 公开文件移出 web 根（或 ACL 拒绝）+ 墓碑页 + 索引更新 | 决定时刻 → 二进制 404 ≤ 5 min；墓碑 ≤ 10 min |
| I5 | **能力逐字标注** | `xfast 0.8.0-alpha.0 (capacity: contract-preview)`；0/12 规则；`analyze` exit 5；仅 Linux | §10 三方一致性断言（二进制 / `RELEASE.md` / `index.json`） |
| I6 | **合规随包** | `THIRD-PARTY-NOTICES.md` + `licenses/`（6 份）+ SBOM + `LICENSE` | `check_licenses.sh` exit 0；删 PSF 负例 exit 1 |
| I7 | **不改 v1.0 签字页** | 变更只进 CR-011 与本文件 | 设计文档指纹保持 `329b9247…` |
| I8 | **不降判据** | QG1–QG7 文本、阈值、退出码集合零改动 | QG 规格指纹保持 `e815059f…` |
| I9 | **不美化、不预支** | 未发布就写 `NOT RELEASED / HOLD`；BLOCKED 不写 PASS | 文案禁用词见 §9.3 |

> 说明：原文的「同仓库」是**载体描述**，不是判据本身。其判据目的是「同一时点、同一可信来源、可复验、可撤回」。CR-011 把载体词改为「同发布源（same origin）」，并新增 I2a 补上 GitHub Release 元数据原本提供的可信锚；**判据强度不降反升**（多一条清单指纹外置要求）。

---

## 2. 方案总览：双平面 + 一个发布单元

```text
[构建/打包]  dist-hold/（13 文件）
     │
     ├─ SHA256SUMS（唯一权威，12 条）
     │        │ 派生（不手抄）
     │        ├─> index.json（机器可读元数据：status/capacity/files/manifest）
     │        └─> index.html（人可读下载页：能力横幅/平台/校验命令/缺口/合规）
     │
     ├─> 分发面（本文重点）
     │      primary origin:  https://<origin>/xfast/v0.8.0-alpha.0/   （不可变路径）
     │      mirror(s):       同路径同字节，只读；不一致即视为该镜像撤稿
     │      cold archive:    /srv/xfast-archive/v0.8.0-alpha.0/（不在 web 根，留 12 个月）
     │
     └─> 代码面（可选，可后补）
            alt forge（GitLab / Gitee / 自建 Gitea）：源码、分支保护、CI P0–P2、issue
            —— 满足 §7.2 第 1 项与反馈入口；今日 BLOCKED（无账号/token）

[公告] 模板 A/B/C ← 数值从 SHA256SUMS + index.json 注入；清单指纹外置公布
[撤稿] 决定 → 文件移出 web 根 → 墓碑 RETRACTED.md/.json → 索引降级 → 公告
```

### 2.1 三条硬规则

| # | 规则 | 理由 |
|---|---|---|
| A1 | **发布单元原子性**：一个 manifest = 一个发布单元；不允许「部分文件先上线」 | 部分上线会产生「页面说全、下载不全」的第二个事实 |
| A2 | **版本目录不可变**：目录已存在即拒绝写入；字节不同只能升版本（`alpha.1`） | 覆盖写会让已公布的指纹失效，且破坏可复验 |
| A3 | **数值单一来源**：页面、`index.json`、公告的一切字节数/哈希从 `SHA256SUMS` 注入 | 手抄是 QG7 与「三个事实」的主要来源 |

### 2.2 信任模型（明确边界）

| 层 | 由谁保证 | 今日状态 |
|---|---|---|
| 传输真实性 | HTTPS（TLS 证书，主机名匹配） | **未具备**（无域名/证书） |
| 字节完整性 | `SHA256SUMS` + 下载后 `sha256sum -c` | 已具备（HOLD 包实测） |
| 清单真实性 | 清单指纹外置（公告 / forge 记录）+ 镜像交叉核对 | 机制已定，随发布执行 |
| 发布者身份 | **无**（未签名，G-6 未关闭） | 必须明示「未签名」，禁止任何签名/公证声明 |
| 可追溯 | 冷归档保留 12 个月 + 发布记录 | 机制已定 |

> 结论：**在未签名前提下，替代路径的安全性不高于「TLS + 校验和 + 指纹外置」**。这是现有条件能达到的上限，必须在页面与公告中写明，不得暗示「已签名/已公证」。

---

## 3. 载体选型与今日可用性

### 3.1 四级载体（按可用性排序）

| 级 | 载体 | 满足什么 | 今日状态 | 解除条件（owner） |
|---|---|---|---|---|
| **T0** | 本地/离线包（`dist-hold/` + `SHA256SUMS`） | 可校验、可复现、可内部交接；**不构成对外发布** | **可用**（实测 12/12 OK） | — |
| **T1** | 自持静态 origin（Nginx/Caddy/静态托管；建议 `dl.xfast.tools`） | §7.2 #8 的「可下载」+ I1/I2/I3/I4 | **BLOCKED**：`xfast.tools`/`dl.xfast.tools` TLS 握手中断（curl 35 / 000），无主机与证书 | 域名解析 + 有效证书 + 一台上传主机（用户/BUILD） |
| **T2** | 对象存储 + CDN（S3/R2/OSS，只读桶） | T1 的等价物；适合做镜像 | **BLOCKED**：环境中未发现凭据（`AWS_*`/`S3_*`/`CLOUDFLARE_*`/`OSS_*` 环境变量为空） | 只读发布账号 + 桶策略（用户/BUILD） |
| **T3** | 替代 forge（GitLab / Gitee / Codeberg / 自建 Gitea） | §7.2 #1（公开仓库 + 分支保护 + CI P0–P2）+ issue 入口 | **BLOCKED**：站点可达（`gitlab.com` 301 / `gitee.com` 200 / `codeberg.org` 200），**无账号/token** | 账号 + PAT + CI 配额（用户/PM） |

### 3.2 明确否决的渠道（沿用 W6 §10.3，不放宽）

| 渠道 | 否决理由（逐条对应不变量） |
|---|---|
| Gist / 公共粘贴板 | 无目录级清单约束、无 5 分钟撤稿、无法保证同字节（I2/I3/I4） |
| 网盘 / IM / 邮件附件 | 链接不可控、可被二次转存；撤回只撤回「我的链接」，无法撤回已扩散副本（I1/I4） |
| 只发「契约 schema 压缩包」 | 无 `RELEASE.md`、无 SBOM/NOTICE、无清单指纹 → 无法做 QG7 对账（I2a/I5/I6） |
| 先占位、次日再搬 | 产生两处对外事实，首处不可撤（I1） |
| `latest` 二进制别名 | 可变别名使同一 URL 字节漂移，破坏清单与复验（A2/I2） |

> 替代路径不是「随便找个地方放文件」，而是**一个满足 I1–I4 的受控 origin**。T0 已具备全部校验能力，缺的只是「公共可访问」这一项载体能力。

### 3.3 本机 origin 演练结论（可行）

> 证据：`evidence/2027-01-01-alt-origin-drill.log`（2027-01-01 10:56:56–10:56:59，本机回环，未联网）。

| 步骤 | 结果 |
|---|---|
| 包内基线 | `SHA256SUMS` = `0774b934…3989e20`；包内 `sha256sum -c` 12/12 OK |
| 派生 `index.json` | 12 条文件记录；`manifest.sha256` 与 `SHA256SUMS` 实测一致 |
| 从 origin 下载 | 13 次 GET（清单 + 12 文件）全部 HTTP 200，字节数逐一匹配 |
| 下载物校验 | 第二轮 `sha256sum -c` 12/12 OK（日志合计 24 OK = 包内 12 + 下载 12，0 FAILED） |
| 撤稿 | 移出 web 根 + 墓碑：origin 侧 **0.025 s**；二进制 **HTTP 404**；`RETRACTED.md` **HTTP 200**；归档 14 文件 |

> 环境备注：`18081` 端口被沙箱出网 sidecar 占用（返回 407），演练改用 `19099`；本机 HTTP 访问需绕过代理环境变量。该备注只影响演练，不影响公网 origin 设计。

---

## 4. 下载页规格（替代 GitHub Release 页面）

### 4.1 URL 布局（origin 根下）

| 路径 | 类型 | 状态码/行为 | 内容要求 |
|---|---|---|---|
| `/xfast/` | 索引页 | 200 | 当前状态横幅（`NOT RELEASED` / `HOLD` / `PUBLISHED` / `RETRACTED`）+ 最新可下载版本链接 + 一句话能力口径 |
| `/xfast/v0.8.0-alpha.0/` | 版本页 | 200（未撤稿）/ 墓碑（已撤稿） | §4.2 九个区块 |
| `/xfast/v0.8.0-alpha.0/SHA256SUMS` | 清单 | 200，`text/plain` | 12 条，唯一权威 |
| `/xfast/v0.8.0-alpha.0/<资产名>` | 资产 | 200，`application/octet-stream` | 与清单逐字节一致 |
| `/xfast/v0.8.0-alpha.0/index.json` | 元数据 | 200，`application/json` | 由清单派生（§4.4） |
| `/xfast/v0.8.0-alpha.0/RETRACTED.md` | 墓碑 | 撤稿后 200；否则 404 | 撤稿原因、时刻、受影响文件哈希（§8） |
| `/xfast/v0.8.0-alpha.0/RETRACTED.json` | 墓碑（机器可读） | 同上 | `reason_code` / `at` / `files[]` / `next` |
| `/xfast/latest` | 重定向 | 302 → 最新**已发布**版本页 | **只允许 HTML 重定向，禁止拷贝二进制**（A2） |

> 撤稿后版本目录**不得整体删除**：保留 `RETRACTED.*` 作为审计痕迹；资产本体移入冷归档（不在 web 根）。

### 4.2 版本页必含九个区块

| # | 区块 | 必含内容 | 判据 |
|---|---|---|---|
| V1 | 状态横幅 | `NOT RELEASED / HOLD` 或 `PUBLISHED` 或 `RETRACTED`，逐字 | 与 `index.json.status` 一致 |
| V2 | 能力横幅 | 「本版不是 beta，也不是可用的性能分析器」+ `capacity: contract-preview` | 与二进制 `--version` 逐字一致 |
| V3 | 范围表 | §7.2 八项逐条状态（是/部分/否 + 原因） | 与 `RELEASE.md` 范围表逐行一致（QG7） |
| V4 | 平台表 | 仅 Linux x86_64；Windows/macOS 未构建未上架 | 不得出现「三平台」 |
| V5 | 文件表 | 每文件：名称、字节、SHA-256 前 16 位 | 数值由清单注入；与清单一致 |
| V6 | 校验命令 | `sha256sum -c SHA256SUMS`；并给出**清单指纹**（64 位） | 指纹与公告一致 |
| V7 | 已知缺口 | 9 条缺口（规则 0/12、无 `.xfd`、无 apply/verify、平台、PSF 占位等） | 与 `RELEASE.md` 已知缺口表一致 |
| V8 | 合规 | Apache-2.0 自有代码；5 份 MIT 全文 + PSF 占位；SBOM；校验脚本命令 | 与 `THIRD-PARTY-NOTICES.md` 一致 |
| V9 | 溯源与反馈 | origin 全名、发布日期时刻、执行人、批准记录（W6）、反馈入口（或明示「暂无」） | 不得写 GitHub Release / GitHub 组织 URL |

### 4.3 HTTP 头要求

| 头 | 值 | 目的 |
|---|---|---|
| `Content-Type` | 清单 `text/plain; charset=utf-8`；JSON `application/json`；二进制 `application/octet-stream` | 防浏览器改写/预览 |
| `Cache-Control` | 版本目录 `public, max-age=31536000, immutable`；索引页 `no-cache` | 不可变 + 索引可即时更新 |
| `ETag` / `Last-Modified` | 必须存在且稳定 | 复验可对照 |
| `Accept-Ranges` | `bytes` | 断点续传（大资产可用性） |
| `X-Content-Type-Options` | `nosniff` | 防类型嗅探 |
| 认证 | **公开读，无 Cookie/无 Basic** | I3 可复验（干净机直接下载） |

### 4.4 `index.json` 规格（机器可读，派生而非权威）

| 字段 | 类型 | 约束 |
|---|---|---|
| `schema` | string | 固定 `xfast-origin-index/1` |
| `version` / `tag` | string | `0.8.0-alpha.0` / `v0.8.0-alpha.0`（与资产名、`--version` 一致） |
| `status` | enum | `held` / `published` / `retracted` / `superseded` |
| `capacity` | string | 固定 `contract-preview` |
| `platforms` | array | `["linux-x86_64"]`（只列实发） |
| `published_at` | string/null | ISO 8601 +08:00；`held` 时为 `null` |
| `manifest` | object | `{name, bytes, sha256}`——**必须**与 `SHA256SUMS` 实测一致 |
| `page` | object | `{name, sha256}`——`index.html` 的哈希（页面被替换即可发现） |
| `files` | array | 每项 `{name, bytes, sha256}`，集合 ≡ 清单条目集合 |
| `capability` | object | 见 §10.2（规则数、`analyze` 状态与退出码、模型、平台） |
| `mirrors` | array | 只读镜像 base URL；无则空数组 |

---

## 5. 资产命名

> **产品资产命名不在本文重定义**：唯一权威仍是 `spec/release-assets.md` §1（N1–N6）。本文只补**载体层**命名（N7–N12），避免"脚本与文档各写一套"。

### 5.1 沿用（N1–N6 摘要）

| # | 规则 |
|---|---|
| N1 | 资产名中的版本号去前导 `v`，与 `xfast --version` 一致 |
| N2 | `slim` 字面出现在文件名中（`standard` 同理，本版无） |
| N3 | 平台串固定 `windows-x86_64` / `linux-x86_64` / `macos-arm64` |
| N4 | 可执行产物除 `.exe` 外不加扩展名 |
| N5 | `SHA256SUMS` 只列将要上线的文件，不含自身 |
| N6 | `.zip` 内为未 UPX 的 exe，store（`-0`）打包（本版无 Windows，故不适用） |

### 5.2 新增载体层规则

| # | 规则 | 理由 |
|---|---|---|
| N7 | URL 路径用 `v` 前缀（`/xfast/v0.8.0-alpha.0/`），资产名不带 `v` | 路径可读性与 N1 不冲突 |
| N8 | 禁止 `latest` 二进制/别名文件；`/xfast/latest` 只做 302 到版本页 | 可变别名破坏不可变目录 |
| N9 | 上传必须**字节等同**（不重压缩、不重打包、不改名） | 任何重编码都会改变哈希与公告数值 |
| N10 | 版本目录已存在即拒绝写入；字节不同只能新版本 | A2 不可变 |
| N11 | `index.json` / `index.html` 属站点元数据，**不进** `SHA256SUMS`；必须由清单派生并可反查 | 避免清单自我引用；页面篡改可被 `page.sha256` 发现 |
| N12 | 未签名就**不得**出现 `.sig` / `.bundle` / `.pem` 等签名副产品 | 无签名却放签名文件 = 误导（QG7） |

### 5.3 本版实际资产（HOLD 包，13 文件）

| 类别 | 文件名 | 字节 |
|---|---|---:|
| 可执行（slim，Linux x86_64，UPX） | `xfast-slim-v0.8.0-alpha.0-linux-x86_64` | 161,220 |
| SBOM（CycloneDX 1.5） | `xfast-slim-v0.8.0-alpha.0-sbom.cdx.json` | 14,305 |
| 清单（唯一权威） | `SHA256SUMS` | 1,080 |
| 第三方声明 | `THIRD-PARTY-NOTICES.md` | 3,984 |
| 发布说明 | `RELEASE.md` | 12,839 |
| 快速自检 | `README.md` | 4,151 |
| 自有代码许可 | `LICENSE`（Apache-2.0） | 11,358 |
| 许可全文（6 份） | `licenses/MIT-ADDY-2025.txt`、`MIT-ADDY-2026.txt`、`MIT-PAUL-HUDSON.txt`、`MIT-SETH-HOBSON.txt`、`MIT-VERCEL.txt`、`PSF-2.0.txt` | 6,204（合计） |

**禁止出现的命名**：含 `beta` 的资产名（现存 `dist/` 的 3 件 `beta.0` 旧资产禁止改名上线）、`xfast-alpha.zip` 之类临时名、`final` / `new` / `latest` 二进制、任何未实发平台的占位文件。

---

## 6. `SHA256SUMS` / SBOM / NOTICE

### 6.1 清单（唯一权威）

| 项 | 规则 |
|---|---|
| 内容 | 12 条（`LICENSE`、6 份 `licenses/*`、`README.md`、`RELEASE.md`、`THIRD-PARTY-NOTICES.md`、二进制、SBOM），**不含自身** |
| 顺序 | 固定为现有顺序，**不得重排**（重排会改变清单自身哈希，使已公布指纹失效） |
| 生成 | 只允许 `tools/release/assemble.sh` 生成（确定性）；人工 `sha256sum >` 仅限演练 |
| 自身指纹 | `0774b934ef8487c37fb2889e0040682ce14c32898de8f332e9ca961f13989e20`（1,080 B）——**必须外置公布**（I2a） |
| 校验 | `cd <包根> && sha256sum -c SHA256SUMS`（期望 12 行 OK） |
| 变更 | 任一文件改动 → 全量重算 + 重新上传 + 重新公告；**不得**只改一行 |

### 6.2 SBOM

| 项 | 值 / 规则 |
|---|---|
| 格式 | CycloneDX **1.5** JSON，`bomFormat == "CycloneDX"` |
| 现状 | 14,305 B，**8 components**，`c41bb037…fcdae8e` |
| 边界 | 仅物料清单，**不是**签名/证明；替代 GitHub 后也不做 attestation（无签名能力） |
| 一致性 | 随二进制重生成；SBOM 被清单覆盖；QG6/G5 校验 `bomFormat` 与 `specVersion` |

### 6.3 NOTICE 与许可全文

| 项 | 值 / 规则 |
|---|---|
| 声明数 | **恒为 6**（5 份 MIT 全文 + 1 份 PSF 占位）；删 PSF 会使 `xfast licenses` 只剩 5 段（QG6 判红） |
| 现状 | `THIRD-PARTY-NOTICES.md` 3,984 B / `6f72153b…1ed4e1`；`licenses/` 6 份 6,204 B |
| 机械校验 | `bash tools/release/check_licenses.sh --dir licenses --notices THIRD-PARTY-NOTICES.md`（期望 exit 0；删 PSF 负例 exit 1） |
| 内嵌一致 | 二进制 `xfast licenses` 输出 8,420 B，5 份 MIT 正文与 `licenses/*.txt` 逐字一致 |
| 载体映射 | 上述文件全部在 `SHA256SUMS` 内 → 随包原子发布，不允许"页面有、包内无" |

### 6.4 G5 资产门（替代路径版）

```bash
# 1) 现有资产门（注意 F-04：--allow-missing 只认内部键名，不认 "windows" 别名）
bash tools/release/check_assets.sh --dist dist-hold --version 0.8.0-alpha.0 \
  --allow-missing windows_exe,windows_zip,macos

# 2) 清单全量
cd dist-hold && sha256sum -c SHA256SUMS

# 3) 新增：origin 侧复验（替代路径的核心门，见附录 A）
bash tools/release/verify_origin.sh --base https://<origin>/xfast/v0.8.0-alpha.0 \
  --expect-manifest 0774b934ef8487c37fb2889e0040682ce14c32898de8f332e9ca961f13989e20
```

> `verify_origin.sh` 尚未落地（BUILD，见 §13.4）；在它之前，附录 A 的手工命令即判据，不允许"脚本没写就不验"。

---

## 7. 发布执行（替代 `gh release create`）

### 7.1 时限（对齐 §7.3，不后移）

| 标记 | 动作 | 时限 | 说明 |
|---|---|---|---|
| P0 | 预检（指纹、包内校验、许可、体积） | 发布前 30 min | 任一失败 → 不进入 P1 |
| P1 | 冻结清单 + 记录清单指纹 | 5 min | 指纹写入发布记录与公告草稿 |
| P2 | 上传到 origin 不可变目录 | 10 min | 禁止覆盖已有目录 |
| P3 | **从 origin 下载复验**（发布门） | 10 min | 不过 → 撤下，不公告 |
| P4 | 生成并上线版本页/索引 | 5 min | 页面数值由清单注入 |
| P5 | 对外公告（模板 A） | 发布后 15 min | 含 origin、清单指纹、校验命令 |
| P6 | **30 分钟独立复验** | 发布后 ≤30 min | 干净目录/容器；日志落盘 |
| P7 | 发布记录归档 | 当日 | `evidence/<date>-alt-publish.md` |

### 7.2 步骤

| 步 | 动作 | 命令 / 操作 | 通过判据 | 失败动作 |
|---|---|---|---|---|
| P0 | 预检 | `sha256sum spec/yaml-v1.schema.json …`；`check_licenses.sh`；`check_assets.sh` | 指纹一致；许可 exit 0；资产门无缺项 | 停发，报 W6 |
| P1 | 冻结 | `sha256sum dist-hold/SHA256SUMS`，记录 64 位指纹 | 指纹 = 公告草稿值 | 不一致 → 重算并说明 |
| P2 | 上传 | `rsync -a --chmod=D755,F644 dist-hold/ <host>:/srv/www/xfast/v0.8.0-alpha.0/`（或对象存储 `cp`） | 目标目录先前不存在 | 已存在 → 中止（A2） |
| P3 | origin 复验 | 附录 A 全量下载 + `sha256sum -c` | 12/12 OK；字节数一致；清单指纹一致 | 立即移出 web 根，不公告 |
| P4 | 页面 | 由 `SHA256SUMS` 生成 `index.json`/`index.html`，上传 | `page.sha256` 可验证；`status` 正确 | 页面不发布（资产可暂挂，但不得宣传） |
| P5 | 公告 | 填模板 A（§9） | 10 项事实齐全；禁用词扫描通过 | 公告不发 = 未发布 |
| P6 | 独立复验 | 干净目录 `curl` 全量下载 + 校验 | 12/12 OK；`--version` 逐字匹配 | 触发撤稿（§8 R-A） |
| P7 | 归档 | 写发布记录 + 证据路径 + 清单指纹 | 记录可复算 | 记录缺失 = 发布未闭环 |

### 7.3 「同日、同源」判定

| 情形 | 允许？ | 处理 |
|---|---|---|
| 同日、同一 origin、同一版本、字节一致 | 允许 | 正常发布 |
| 同日、同一版本、字节不同 | 不允许 | 视为新发布单元 → 升版本（`alpha.1`）并走完整流程 |
| 同日、两个 origin 同时对外 | 不允许 | 只允许一个 primary；镜像必须同字节且标注为镜像 |
| 跨日（跨 00:00） | ⚠️ | 需 W6 书面批准，并在公告写明实际发布时刻（不得回填） |

---

## 8. 回滚 / 撤稿

### 8.1 状态机

```text
HELD ──发布(P0–P5)──> PUBLISHED ──撤稿(R0–R7)──> RETRACTED ──修复并升版──> PUBLISHED(新版本)
  │                        │
  └── 不发布，保持 HELD     └── 版本被新版本取代 ──> SUPERSEDED（资产保留，页面指向新版）
```

### 8.2 触发分级（沿用 `release-retraction.md`，不新增级别）

| 级别 | 触发 | 公告强度 | 资产处理 | 版本处理 |
|---|---|---|---|---|
| R-A 包不可用 | 下载失败/校验和不符/附件缺失 | 「撤回，请勿使用」 | 移出 web 根，冷归档 | 修复后可复用同版本（字节一致）否则升版 |
| R-B 崩溃/数据风险 | 运行崩溃、疑似破坏文件 | 最强：立即撤 + 删除本地副本 | 同上 | 升版 |
| R-C 宣称不实 | 页面/`RELEASE.md` 与 §7.2 不一致、夸大能力 | 撤回 + 更正说明 | 同上 | 文档修正后可重发，`SHA256SUMS` 重算 |
| R-D 合规缺失 | NOTICE/全文/清单缺失 | 撤回 + 补齐后重发 | 同上 | 补齐后重发 |
| R-E 安全软件误报 | 大面积误报 | 先说明 + 提供未压缩包 | 默认不撤 | 视扩散面由 W6 定 |

### 8.3 撤稿执行（目标：公开文件 404 ≤ 5 min，墓碑 ≤ 10 min，公告 ≤ 30 min）

| 步 | 时刻 | 动作 | 命令/操作 | 期望 |
|---|---|---|---|---|
| R0 | T+0 | ARCH 决定并记录触发级别与理由 | 写发布记录 | 级别 + 理由落盘 |
| R1 | T+0~2 min | 止血：公开读失效 | `mv /srv/www/xfast/v0.8.0-alpha.0 /srv/xfast-archive/v0.8.0-alpha.0`（或 ACL deny / 对象存储改私有） | 资产 URL 立即 404/403 |
| R2 | T+0~2 min | CDN 缓存清除（若用 T2） | `purge /xfast/v0.8.0-alpha.0/*` | 边缘节点 404 |
| R3 | T+2~5 min | 墓碑页 | 上传 `RETRACTED.md` + `RETRACTED.json`（原因、时刻、受影响文件哈希、`next`） | 版本页显示撤回；资产 404；墓碑 200 |
| R4 | T+5~10 min | 索引降级 | `/xfast/` 横幅改 `RETRACTED`；`/xfast/latest` 302 到墓碑页 | 索引不再指向资产 |
| R5 | T+10~30 min | 公告（模板 B） | 含受影响文件哈希与处置建议 | 对外可核对 |
| R6 | 当日 | 冷归档保留 12 个月 | `/srv/xfast-archive/…` + 原清单 | 可审计复算 |
| R7 | 24 h 内 | 复盘 + 必要时 CR | 写复盘，流程变更走 CR | 不静默改流程 |

### 8.4 GitHub 动作 → 替代动作映射（撤稿）

| 原动作 | 替代动作 | 等价性 |
|---|---|---|
| `gh release edit --draft` | 移出 web 根 / ACL 拒绝 | 公开下载立即失效 |
| `gh release view`（确认不可下载） | `curl -I <资产>` 期望 404/403 | 可脚本断言 |
| `gh release delete` | **不删除**：冷归档 + 墓碑 | 更可审计（GitHub 删除无痕迹） |
| README 撤回横幅 | 索引页横幅 + 版本页墓碑 | 同效 |
| 置顶 issue | 公告页 +（若 T3 可用）置顶 issue | 反馈入口弱化，须在公告写明 |

### 8.5 撤稿验收（判据）

| 指标 | 目标 | 测量方式 |
|---|---|---|
| 决定 → 公开资产不可下载 | ≤ 5 min | 记录 T0/T1 时刻 + `curl` 状态码 |
| 决定 → 墓碑可访问 | ≤ 10 min | `RETRACTED.md` HTTP 200 |
| 决定 → 公告可读 | ≤ 30 min | 公告 URL/截图时刻 |
| 归档完整性 | 14/14 文件（13 包文件 + `index.json`） | `find` 计数 + `sha256sum -c` |
| 无静默删除 | 墓碑保留 ≥ 30 天 | 页面巡检记录 |

> 实测参考：origin 侧动作（移出 + 墓碑）**0.025 s**；5 分钟预算实际消耗在 CDN 清除与公告出稿，而不是文件操作。

---

## 9. 公告

### 9.1 三套模板（沿用现有文件，改造点为「去 GitHub 化」）

| 模板 | 现有文件 | 必改点 | owner |
|---|---|---|---|
| A 正常发布 | `docs/announcements/release-normal.md` | 标题「GitHub Release 正文」→「发布页正文」；新增 origin URL、清单指纹、`index.json` 哈希；删除一切 GitHub 仓库/Release 链接 | PM |
| B 撤稿 | `docs/announcements/release-retraction.md` | 替换 `gh` 命令为 §8.3 操作；新增受影响文件哈希表与墓碑 URL；保留 5 分钟口径 | PM |
| C 降级/不发 | `docs/announcements/release-alpha-degraded.md`、`2027-01-01-not-released.md` | 状态字段增加「无下载源」；写明「非 GitHub 也不可用」的具体原因 | PM |

### 9.2 公告必含 10 项事实（缺一不发）

| # | 事实 | 来源 |
|---|---|---|
| 1 | 版本与 tag（`0.8.0-alpha.0` / `v0.8.0-alpha.0`） | `--version` + 目录名 |
| 2 | origin base URL（完整路径） | 发布记录 |
| 3 | 发布时刻（ISO 8601 +08:00，非计划值） | 发布记录 |
| 4 | 能力逐字口径（`capacity: contract-preview`；0/12；`analyze` exit 5；仅 Linux） | §10 |
| 5 | `SHA256SUMS` 指纹（64 位）+ 字节数 | P1 |
| 6 | 每文件字节与 SHA-256 前 16 位 | 清单 |
| 7 | 校验命令（Linux，可复制） | 附录 A |
| 8 | 已知缺口摘要（至少：无规则引擎、无模型、无 apply/verify、仅 Linux、未签名） | `RELEASE.md` |
| 9 | 合规：Apache-2.0 + 5 MIT 全文 + PSF 占位 + SBOM | `THIRD-PARTY-NOTICES.md` |
| 10 | 反馈入口（或明示「暂无」） | 用户/PM |

### 9.3 禁用词（自动扫描，命中即判 QG7 不通过）

`beta`（作为本版能力）、`12 条规则已实现/可判定`、`三平台`、`已交付`、`生产可用`、`GitHub Release`、`已签名`、`已公证`、`无问题`、`全绿`。

> 允许出现 `beta` 的唯一场景：说明「本版不是 beta」或引用文件名 `beta0-rules`（清单文件名，非版本号）。

### 9.4 反馈入口的临时方案

| 选项 | 状态 | 说明 |
|---|---|---|
| 替代 forge issue（T3） | 不可用（无账号） | 恢复后作为唯一官方入口 |
| 发布页 + 邮件别名（如 `release@<domain>`） | 不可用（无域名邮箱） | 需用户提供 |
| 明示「暂无反馈入口」 | 可用 | 公告必须写「请勿通过非官方渠道反馈/转发」 |

---

## 10. 能力标注

### 10.1 逐字口径（不得改写）

| 位置 | 逐字内容 |
|---|---|
| 二进制输出 | `xfast 0.8.0-alpha.0 (capacity: contract-preview)` |
| 页面标题 | `Xfast v0.8.0-alpha.0 — contract + skeleton preview（Linux 预览）` |
| 首段 | 「本版不是 beta，也不是可用的性能分析器」 |
| 能力句 | 「契约与骨架可验证；规则集 12 条、无 apply/verify——12 条为已冻结清单，本预览版未接线（0 条可判定）；仅 Linux」 |

### 10.2 机器可读能力块（`index.json.capability`）

| 字段 | 值 | 断言 |
|---|---|---|
| `stage` | `alpha` | 与版本号 `alpha.0` 一致 |
| `capacity` | `contract-preview` | 与 `--version` 括号内逐字一致 |
| `rules_frozen` | `12` | 与 `spec/beta0-rules.md` 条数一致 |
| `rules_executable` | `0` | 必须有 `RELEASE.md` 同值声明 |
| `analyze` | `unavailable` | 与 `analyze` 退出码 5 一致 |
| `analyze_exit` | `5` | 与运行时实测一致 |
| `model` | `null` | 与「0 个 `.xfd`」一致 |
| `apply` / `verify` | `false` / `false` | 与设计（后置 beta.2）一致 |
| `platforms` | `["linux-x86_64"]` | 与实发文件一致；不得含未构建平台 |

### 10.3 三方一致性断言（发布门新增，属载体层校验）

```bash
# 1) 二进制自述
./xfast-slim-v0.8.0-alpha.0-linux-x86_64 --version | grep -Fx 'xfast 0.8.0-alpha.0 (capacity: contract-preview)'
# 2) 包内文档声明
grep -q '0 条接线' RELEASE.md && grep -q '退出码 5' RELEASE.md
# 3) 站点元数据
python3 - <<'PY'
import json; d=json.load(open('index.json'))
c=d['capability']
assert d['version']=='0.8.0-alpha.0' and c['capacity']=='contract-preview'
assert c['rules_frozen']==12 and c['rules_executable']==0
assert c['analyze']=='unavailable' and c['analyze_exit']==5 and c['model'] is None
assert c['platforms']==['linux-x86_64']
print("capability: 3-way consistent")
PY
```

> 三方任一不一致 = 不发（不是「改文案对齐」）。这条替代了 GitHub Release 元数据与附件的天然绑定关系。

---

## 11. 原要求逐条对照：可满足 / 受环境限制

### 11.1 限制类型定义（避免把三种问题混为一谈）

| 类型 | 含义 | 能否靠本方案解决 |
|---|---|---|
| **载体** | GitHub 不可用、无 origin/域名/凭据 | 可解：靠 T1/T2/T3（需用户提供资源） |
| **环境** | 工具链/平台缺失（win/mac、`unshare -n`、签名工具） | 本方案不解决，只能声明并后置 |
| **实现** | M0 未开工、规则/模型未实现 | 本方案不解决，属产品进度 |

### 11.2 §7.2 八项

| # | 原交付项 | 类型 | 替代路径下判定 | 条件 / 说明 |
|---|---|---|---|---|
| 1 | 公开仓库 + 分支保护 + CI P0–P2 绿 | 载体 | **今日不可满足** | 需 T3（forge 账号 + PAT + runner）；静态页 + 校验和**不能**冒充仓库与 CI |
| 2 | CLI：`analyze` / `licenses` / `--version` / `--format` | 实现 | **部分** | `--version`、`licenses` 可用；`analyze` 按声明失败（exit 5）；`--format` 未实现 |
| 3 | YAML v1 契约完整 | — | **满足（文件级）** | 15/15 示例通过参考校验器；运行时不产出报告 |
| 4 | React 12 条 A 级规则 | 实现 | 不满足 | 12 条已冻结、0 条接线（0 可判定） |
| 5 | 模型 Router + Discriminator（约 1.5–2k 节点） | 实现 | 不满足 | 0 个 `.xfd`、0 nodes |
| 6 | 三平台 slim 产物 | 环境 | 不满足 | 仅 Linux x86_64；无 mingw、无 mac 主机 |
| 7 | 合规物资（内嵌 NOTICE + `licenses`） | — | **满足** | 6 份声明；5 份 MIT 全文内嵌且逐字一致；QG6 PASS |
| 8 | `SHA256SUMS` / SBOM / 未压缩 `.zip` / `RELEASE.md` | 载体 + 部分 | **部分** | 清单/SBOM/`RELEASE.md` 齐备；`.zip` 仅 Windows 备用包（本版无 Windows，不适用）；「可下载」需 T1 |

### 11.3 时间线与门禁

| 原条文 | 类型 | 替代路径下判定 | 说明 |
|---|---|---|---|
| §7.3 21:00「仓库转公开 + Release + 三产物」 | 载体 | 语义保留、动作替换 | 改为 P2–P5（上传 origin + 复验 + 页面 + 公告）；时限不变；今日无 origin → 不执行 |
| §7.3 21:30「从 Release 下载三产物…撤 Release」 | 载体 | 同上 | 改为 P6 + §8；判据「干净机、从对外源下载、全量校验」不变 |
| §7.4 降级路径「同日、同仓库」 | 载体 | 可满足（改为「同日、同发布源」） | CR-011；不放松能力/诚实判据 |
| QG1–QG7 | — | 判据零改动 | QG3 仍受平台限制；QG7 仍以 `RELEASE.md` 为准（页面与包内一致即可，不因载体改判据） |

### 11.4 总账

| 分类 | 条目 | 数量 |
|---|---|---|
| **可满足（含文件级）** | §7.2 #3、#7 | 2 |
| **条件可满足（需外部资源）** | §7.2 #1（T3）、#8 的「可下载」（T1）、§7.3 发布/复验动作（T1） | 3 |
| **受环境限制** | §7.2 #6（win/mac）、反馈入口（issue） | 2 |
| **受实现限制** | §7.2 #2（部分）、#4、#5 | 3 |

> 合计覆盖 §7.2 八项（#1 同时受「载体今日不可用」影响，已计入条件可满足），另含 §7.3 两个动作与 1 个反馈入口。**没有一项被静默放弃**：不可满足项均写明限制类型与解除条件。

---

## 12. 环境限制清单（实测于 2027-01-01）

| # | 能力 | 实测 | 影响 | 解除条件（owner） |
|---|---|---|---|---|
| E-1 | GitHub 写权限 | `createRepository` 被拒 / `POST /user/repos` 403 / 组织 404（`evidence/2027-01-01-repo-create-403.log`） | GitHub 载体不可用 | 有 `createRepository` 的凭据（用户） |
| E-2 | 替代 forge 账号 | `gitlab.com` 301 / `gitee.com` 200 / `codeberg.org` 200；环境变量中无任何 forge token | T3 不可用 → §7.2 #1 与 issue 入口缺失 | 账号 + PAT + CI 配额（用户/PM） |
| E-3 | 自有域名 | `xfast.tools`、`dl.xfast.tools` TLS 握手中断（curl 35 / 000） | T1 公网 origin 不可用 | DNS + 证书 + 主机（用户/BUILD） |
| E-4 | 对象存储/CDN | 环境变量中无 `AWS_*`/`S3_*`/`CLOUDFLARE_*`/`OSS_*` 凭据 | T2 不可用 | 只读发布账号（用户/BUILD） |
| E-5 | 公共可访问入口 | 无（本机回环可用；预览通道非公网 origin） | 无法形成「可下载 + 可复验」发布对象 | T1 或 T2 就绪 |
| E-6 | 签名工具 | 仅 `openssl`；无 `cosign`/`minisign`/`age`/密钥 | 只能明示「未签名」（G-6 未关闭） | 签名方案 + 密钥托管（ARCH/BUILD，beta.1） |
| E-7 | Windows/macOS 工具链 | 无 mingw 链接器、无 mac 主机 | §7.2 #6 不满足 | runner 或主机（BUILD） |
| E-8 | 离线门载体 | `unshare -n` 被禁止；`unshare -rn` 可用 | QG4 仅按 HOLD 包口径 PASS，CI 正例待 runner | 具备 CAP_SYS_ADMIN 的 runner（CI） |
| E-9 | 沙箱回环端口/代理 | `18081` 被出网 sidecar 占用（407）；回环 HTTP 需绕过代理变量 | 仅影响演练脚本，不影响公网设计 | 演练改用非保留端口（已记录） |

---

## 13. 变更控制：CR-011（不改 v1.0 签字页）

### 13.1 变更内容

| 项 | 内容 |
|---|---|
| CR | **CR-011**（已追加至 `design/cr-log.md` §1） |
| 等级 | **S（语义性）**：载体/传输层变更，产品语义与判据不变 |
| 对象 | §7.2 第 1/8 项、§7.3 21:00/21:30、§7.4 降级路径的「同日、同仓库」措辞、§7.0.4 的 GitHub 依赖 |
| 变更 | ①发布载体由「GitHub 仓库 + Release」改为「自持静态 origin（主）+ 只读镜像 + 冷归档」；②「同日、同仓库」改为「**同日、同发布源**」；③新增载体层要求：不可变路径、`index.json`、墓碑 `RETRACTED.*`、清单指纹外置（I2a）；④代码面如需公开仓库/分支保护/CI，由替代 forge 承担（T3，独立于分发面） |
| 理由 | 用户要求不依赖 GitHub 的替代发布路径，且保持原要求（判据不放宽、能力不虚标） |
| 审批 | 用户 / PM + 架构师（按 §7.0.5「§7.2 必交付项增删」口径） |
| 状态 | **草案**（本文件签发后待批准）；`cr-log.md` 记 `草案` |
| 影响 | QG1–QG7 判据零改动；C-1–C-4 契约零改动；v1.0 签字页与指纹零改动；HOLD 包字节零改动 |

### 13.2 明确未改的东西（自检可查）

| 对象 | 期望 | 实测 |
|---|---|---|
| 设计 v1.0 签字页 | `329b92474c5e38c63fe9f250f10f3d55c31989b4abcaa79b38d9ddb3226cf1da` | 一致 |
| 签字补充单 | `937b30e012ee11eb1d9af976fb51beedf1d529225b51dac763c5699b1b554ee8` | 一致 |
| QG 规格 | `e815059f8e96e063ec0c29bd9f90122693ae6aafcf4b19a29895d6896d82ac4b` | 一致 |
| 四契约 | C-1/C-2/C-3/C-4 | 零改动（见冻结卡） |
| HOLD 包 | 13 文件、清单 12 条 | 零改动（本文不触碰 `dist-hold/`） |

### 13.3 记录位置

- `design/cr-log.md` §1 追加 CR-011（本文提交时完成）。
- 本文（`design/alt-release-plan-2027-01-01.md`）为 CR-011 的**方案正文**。
- 批准后**不**回写设计文档正文；如需落基线，按 §7.0.5 走「修订行 + 范围表版本号」，届时另开 E/S 级 CR。

### 13.4 批准后的落地动作（本次不做）

| # | 动作 | owner | 前置 | 备注 |
|---|---|---|---|---|
| L1 | `spec/release-assets.md` 增补 §10「载体与命名（N7–N12）」 | BUILD | CR-011 批准 | 保持 N1–N6 为唯一产品命名定义 |
| L2 | 公告模板 A/B/C 去 GitHub 化 | PM | L1 | 数值从清单注入 |
| L3 | `T-22` 撤稿脚本增加 origin 步骤与计时 | 测试 + BUILD | L1 | 复用 §8.3 |
| L4 | `tools/release/verify_origin.sh` 落地 | BUILD | L1 | 附录 A 命令固化为脚本 |
| L5 | 包内 `RELEASE.md` / `README.md` 的「仓库地址」段改为 origin 口径 | BUILD | T1 就绪 | **改后必须重算 `SHA256SUMS` 并重新公告**（指纹会变） |
| L6 | 反馈入口（forge issue 或邮件别名） | 用户/PM | T3 或域名邮箱 | 无入口须在公告明示「暂无」 |
| L7 | 首次真实 origin 发布演练（含撤稿） | BUILD + 测试 | T1 就绪 | 替代 T-22 的 GitHub 版本 |

---

## 14. 验收清单与自检

### 14.1 本方案自身验收

| # | 检查 | 结果 |
|---|---|---|
| V1 | 是否覆盖用户要求的 6 项（替代托管/下载页、资产命名、清单/SBOM/NOTICE、回滚、公告、能力标注） | 是：§3–§4 / §5 / §6 / §8 / §9 / §10 |
| V2 | 是否明确「哪些原要求可满足、哪些受环境限制」 | 是：§11（并区分载体/环境/实现三类） |
| V3 | 是否保持原要求（不降判据） | 是：§1.2 九条不变量；QG 零改动 |
| V4 | 是否改 v1.0 签字页 | 否（未改）；登记 CR-011（§13） |
| V5 | 是否把 GitHub 重新引入为必需 | 否（非必需）；仅列为可选镜像 |
| V6 | 是否保留「同日、可复验、5 分钟可撤」 | 是：I1/I3/I4；§7.3/§8 有时限与测量方式 |
| V7 | 数值是否可复算 | 是：清单指纹、二进制哈希、许可校验命令均在文中 |
| V8 | 是否新增未经验证的能力声明 | 无：未签名、无公网 origin、无 forge 均明示 BLOCKED |
| V9 | 是否伪造实测 | 无：演练仅本机回环，日志 `evidence/2027-01-01-alt-origin-drill.log` 可查 |
| V10 | 是否有 owner 与截止 | 是：§12/§13.4 逐项 |

### 14.2 发布前必须全绿的判据（替代路径版 go/no-go）

| # | 判据 | 证据 |
|---|---|---|
| G-a | T1 origin 可用（HTTPS、公开读、头符合 §4.3） | `curl -I` 日志 |
| G-b | `SHA256SUMS` 12/12 且指纹 = 公告值 | P1/P3 日志 |
| G-c | 页面九区块齐全、数值与清单一致 | 页面快照 + 脚本 diff |
| G-d | 能力三方一致（§10.3） | 三条命令输出 |
| G-e | 合规校验 exit 0（含负例 exit 1） | `check_licenses.sh` 日志 |
| G-f | 30 分钟独立下载复验 12/12 | P6 日志 |
| G-g | 公告 10 项事实齐全、禁用词零命中 | 扫描日志 |
| G-h | 撤稿路径已演练（墓碑 + 5 分钟计时） | §8 演练记录 |
| G-i | W6 书面 go + PM 公告批准 | 签发记录 |

> 任一不绿 → **不发**；不允许用「先发后补」「页面写小字」替代。

---

## 附录 A：可复制命令

```bash
# A1. 包内基线（任意时刻可复算）
cd /home/user/xfast/dist-hold
sha256sum -c SHA256SUMS                       # 期望 12 行 OK
sha256sum SHA256SUMS                          # 期望 0774b934…3989e20

# A2. 从 origin 全量下载并校验（发布门 P3 / 复验 P6）
BASE=https://<origin>/xfast/v0.8.0-alpha.0
WORK=$(mktemp -d) && cd "$WORK"
curl -fsS -O "$BASE/SHA256SUMS"
awk '{print $2}' SHA256SUMS | while read -r f; do
  mkdir -p "$(dirname "$f")"; curl -fsS -o "$f" "$BASE/$f"
done
sha256sum -c SHA256SUMS                       # 期望 12 行 OK
sha256sum SHA256SUMS                          # 必须等于公告中的清单指纹

# A3. 由清单派生 index.json（不手抄）
python3 - <<'PY'
import hashlib, json, pathlib
root = pathlib.Path('.')
files = [{"name": n, "bytes": (root/n).stat().st_size,
          "sha256": h} for h, n in
         (line.split("  ", 1) for line in (root/"SHA256SUMS").read_text().splitlines())]
meta = {"schema": "xfast-origin-index/1", "version": "0.8.0-alpha.0",
        "tag": "v0.8.0-alpha.0", "status": "held",
        "capacity": "contract-preview", "platforms": ["linux-x86_64"],
        "published_at": None,
        "manifest": {"name": "SHA256SUMS", "bytes": (root/"SHA256SUMS").stat().st_size,
                     "sha256": hashlib.sha256((root/"SHA256SUMS").read_bytes()).hexdigest()},
        "files": files,
        "capability": {"stage": "alpha", "capacity": "contract-preview",
                       "rules_frozen": 12, "rules_executable": 0,
                       "analyze": "unavailable", "analyze_exit": 5,
                       "model": None, "apply": False, "verify": False,
                       "platforms": ["linux-x86_64"]},
        "mirrors": []}
pathlib.Path("index.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
print("manifest:", meta["manifest"]["sha256"])
PY

# A4. 头检查（§4.3）
curl -sSI "$BASE/SHA256SUMS" | grep -Ei 'HTTP/|content-type|cache-control|etag|accept-ranges|nosniff'

# A5. 撤稿（§8.3 R1/R3）
mv /srv/www/xfast/v0.8.0-alpha.0 /srv/xfast-archive/v0.8.0-alpha.0
mkdir -p /srv/www/xfast/v0.8.0-alpha.0
printf '# RETRACTED\n\nversion: 0.8.0-alpha.0\nreason: <R-A..R-E> + 事实\nat: %s\n' \
  "$(date -Iseconds)" > /srv/www/xfast/v0.8.0-alpha.0/RETRACTED.md
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/xfast-slim-v0.8.0-alpha.0-linux-x86_64"  # 期望 404
curl -sS -o /dev/null -w '%{http_code}\n' "$BASE/RETRACTED.md"                            # 期望 200
```

---

## 附录 B：`index.json` 样例（`held` 态，取自演练）

```json
{
  "schema": "xfast-origin-index/1",
  "version": "0.8.0-alpha.0",
  "tag": "v0.8.0-alpha.0",
  "status": "held",
  "capacity": "contract-preview",
  "platforms": ["linux-x86_64"],
  "published_at": null,
  "manifest": {
    "name": "SHA256SUMS",
    "bytes": 1080,
    "sha256": "0774b934ef8487c37fb2889e0040682ce14c32898de8f332e9ca961f13989e20"
  },
  "files": [
    {
      "name": "xfast-slim-v0.8.0-alpha.0-linux-x86_64",
      "bytes": 161220,
      "sha256": "ecb355175f9b64c8fbca0a3ce07b19af111047d50feb18b4aacf1727e888205e"
    },
    {
      "name": "xfast-slim-v0.8.0-alpha.0-sbom.cdx.json",
      "bytes": 14305,
      "sha256": "c41bb03721a2ad6b4d8443c3691a29f72611c2488d8f65112e1deafb0fcdae8e"
    }
  ],
  "capability": {
    "stage": "alpha",
    "capacity": "contract-preview",
    "rules_frozen": 12,
    "rules_executable": 0,
    "analyze": "unavailable",
    "analyze_exit": 5,
    "model": null,
    "apply": false,
    "verify": false,
    "platforms": ["linux-x86_64"]
  },
  "mirrors": []
}
```

> 注：`files` 实际为 **12 项**（此处只展示 2 项）；`page` 字段在页面生成后补入。

---

## 附录 C：包内清单快照（2027-01-01，`dist-hold/`）

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| `LICENSE` | 11,358 | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |
| `licenses/MIT-ADDY-2025.txt` | 1,068 | `6f202f8bd568cd730dbb2b0d1f8e243bc74c2fa1f64dbce9b2c7ea08bd5c9fd7` |
| `licenses/MIT-ADDY-2026.txt` | 1,068 | `c122223ac43e86421958e18623979942c21b642951e2e3736dcb63eff13587c3` |
| `licenses/MIT-PAUL-HUDSON.txt` | 1,068 | `b9b479e6df9f27cbc8e7abe91f771b396f3f0fa114d070c7c0b02c820c6b74dc` |
| `licenses/MIT-SETH-HOBSON.txt` | 1,067 | `25ee5b10745b5772693ec03702d85b7eadfd2feed5acbd677a267d1a600f6aaa` |
| `licenses/MIT-VERCEL.txt` | 1,069 | `779258e329008bdb9330e6c1daad644ff867f164d11c4cc4404350479f3e92ee` |
| `licenses/PSF-2.0.txt` | 864 | `a18529817bf398e0b151f69efb3d078d3fa56178fadf1800dc9a1f436074f567` |
| `README.md` | 4,151 | `405e81526a74c9951121f6d0ceb10287dc6d19722819f647b393b0b1bd254b8c` |
| `RELEASE.md` | 12,839 | `cdd72b9c21a6224f24ae1cbe7998c8e0bb40d6a86ae4188afd8b84cf88379bf7` |
| `THIRD-PARTY-NOTICES.md` | 3,984 | `6f72153b4b8e25bae44cdf98bf5898afc8a8d96ceae49792abba8ab4671ed4e1` |
| `xfast-slim-v0.8.0-alpha.0-linux-x86_64` | 161,220 | `ecb355175f9b64c8fbca0a3ce07b19af111047d50feb18b4aacf1727e888205e` |
| `xfast-slim-v0.8.0-alpha.0-sbom.cdx.json` | 14,305 | `c41bb03721a2ad6b4d8443c3691a29f72611c2488d8f65112e1deafb0fcdae8e` |
| `SHA256SUMS`（自身，未列入） | 1,080 | `0774b934ef8487c37fb2889e0040682ce14c32898de8f332e9ca961f13989e20` |

---

## 附录 D：状态与原因码

| 状态 | 页面行为 | 资产 | `index.json.status` |
|---|---|---|---|
| `HELD` | 显示 `NOT RELEASED / HOLD`，提供校验方法但无下载 | 无（或 403） | `held` |
| `PUBLISHED` | 完整九区块，资产可下载 | 200 | `published` |
| `RETRACTED` | 墓碑横幅 + 原因 + 受影响文件哈希 | 404/403 | `retracted` |
| `SUPERSEDED` | 横幅「已被 `vX` 取代」+ 保留历史资产 | 200（历史） | `superseded` |

| 原因码 | 含义 | 是否必须升版 |
|---|---|---|
| R-A | 包不可用/校验和不符 | 字节变更则升版 |
| R-B | 崩溃/数据风险 | 升版 |
| R-C | 宣称不实 | 文档修正可同版重发，须重算清单 |
| R-D | 合规缺失 | 补齐可同版重发 |
| R-E | 安全软件误报 | 默认不撤，W6 定 |

---

## 附录 E：本次实测与证据

| 证据 | 路径 | 结论 |
|---|---|---|
| 替代 origin 演练 | `evidence/2027-01-01-alt-origin-drill.log` | 12/12 校验（包内 + 下载两轮，24 OK / 0 FAILED）；撤稿 origin 侧 0.025 s；二进制 404；墓碑 200 |
| GitHub 建仓 403 | `evidence/2027-01-01-repo-create-403.log` | `createRepository` 被拒；REST 403；组织 404 |
| W6 终局判定 | `evidence/2027-01-01-W6-decision.md` | 今日 `NOT RELEASED`；禁止 Gist/网盘替代 |
| 发布报告 | `evidence/2027-01-01-release-report.md` | HOLD 包 13 文件、清单 12/12、QG 记法 |
| 网络/凭据探测 | 本文 §12 E-1…E-9 | forge 可达但无凭据；自有域名 TLS 不可用；无签名工具 |

> 自检声明：本文**未执行任何对外发布**、**未修改**设计 v1.0 / 签字单 / QG 规格 / 四契约 / HOLD 包；唯一写入为 `design/cr-log.md` 的 CR-011 登记、本文件与演练日志。
