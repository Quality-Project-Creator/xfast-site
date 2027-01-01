# 公告模板 A：正常发布（`v0.8.0-beta.0` · slim）

| 项 | 值 |
|---|---|
| 模板 ID | `ANN-NORMAL` v1.0 |
| 使用时机 | 21:00 前 §7.4 七门全绿（QG3 允许矩阵发布例外），ARCH 已于 20:30 G6 签发 go |
| 版本号 | `0.8.0-beta.0`（标题、资产名、`--version` 三处必须一致） |
| 撰稿 | 产品经理；终审 架构师；执行 构建发布 |
| 依据 | §7.2、§7.4、§6.4、§7.6（Q4/Q9/Q11） |
| 最迟出稿 | 20:00（先用占位值填好，G6 后只替换版本号与证据链接） |

---

## 1. 对外措辞 · GitHub Release 正文（可直接粘贴）

```markdown
# Xfast v0.8.0-beta.0 — contract + skeleton preview (React ruleset, 12 rules)

Xfast 是一个**离线、单文件、可判定**的性能工程工具箱：把 7 份性能专家文档编译成可执行的判定规则，
用约 2k 节点的决策森林在 2C4G 的机器上做「扫描 → 定位 → 建议」，**全程不联网、不调用任何 LLM**。

这是 beta 系列的第一个公开切片。它**不是**完整产品，而是一次**范围公开、可复现**的能力交付：
契约完整、规则可判定、三平台可运行。请先读下方的「本版范围」再下载。

## 本版范围（Scope）

| # | 能力 | 本版状态 |
|---|---|---|
| 1 | 公开仓库 + 分支保护 + CI P0–P2 | ✅ 已生效 |
| 2 | CLI：`analyze` / `licenses` / `--version` / `--format {yaml,json}` | ✅ 退出码 0–4 有测试 |
| 3 | YAML v1 契约（键序固定、逐字节确定） | ✅ 同输入两次运行逐字节相同 |
| 4 | 规则集：React / Next.js **12 条** A 级规则（`async-*` 6、`bundle-*` 4、`rerender-*` 2） | ✅ 每条含 predicates / span / impact / 语料出处 |
| 5 | 模型：Router + React Discriminator（约 2k 节点） | ✅ `.xfd` 可加载，`decision_path` 可输出 |
| 6 | 三平台产物（**仅 slim**）：win-x64 / linux-x64 / mac-arm64 | ✅ <矩阵发布时逐平台改为「已交付」或「本版不上架，原因：…」> |
| 7 | 合规：内嵌 NOTICE + `xfast licenses` | ✅ 5 份 MIT 全文 |
| 8 | 发布物资：SHA256SUMS / SBOM / 未压缩 zip / RELEASE.md | ✅ 齐备 |

## 明确不在本版（Not in this release）

- **没有自动改写**：不提供 `apply` / `verify` / ledger；只输出只读报告与 patch **建议**（写入能力计划在 beta.2）。
- **只有 React / Next.js 一个栈**：`web` / `react-native` / `swiftui` / `python` 四栈在 beta.1。
- **只有 12 条规则**，不是完整规则库；完整 A 级规则集在 beta.1。
- **只有 slim 变体**（≤ 8 MB，不含 Python 度量代理）；standard 变体在 beta.2。
- **无联网能力、无遥测**：不上报任何数据（`xfast feedback export` 仅在显式调用时生成待发送文件）。

## 已知缺口（Known gaps）

| # | 缺口 | 影响 | 应对 |
|---|---|---|---|
| 1 | **macOS 产物仅 ad-hoc 签名，未做 Developer ID 签名、未公证** | 首次运行会被 Gatekeeper 拦截 | 按下方「macOS 首次运行」两步操作；请自行校验 `SHA256SUMS` |
| 2 | 同时提供 UPX 压缩包与**未压缩 zip** | UPX 可能触发杀软误报 | 误报时改用未压缩 zip |
| 3 | 无 Linux aarch64、无 macOS x86_64 产物 | 这两类机器本版不可用 | 后续版本评估 |

## 安装与校验

```bash
# 1) 校验完整性（三平台通用）
sha256sum -c SHA256SUMS            # macOS: shasum -a 256 -c SHA256SUMS

# 2) 跑一次只读分析（零副作用）
./xfast analyze .
./xfast --version                  # 输出含 capacity: contract-preview
```

### macOS 首次运行（重要）

```bash
# Gatekeeper 拦截时，去隔离属性（或 Finder 里右键 → Open）
xattr -d com.apple.quarantine ./xfast
# 校验 ad-hoc 签名存在（只证明二进制未被截断，不代表开发者身份）
codesign -dv ./xfast 2>&1 | head -3
```

## 合规

自有代码 Apache-2.0。内置语料为 5 份 MIT 文档，版权与许可全文随二进制分发：`xfast licenses --format text`。
本变体不含 CPython，PSF 声明段保留占位说明（standard 变体起生效）。

## 反馈

本版定位是「契约与管线可验证」。请优先反馈：YAML 契约是否好消费、12 条规则的判定是否符合预期、
macOS 首次运行是否顺畅。已知缺口已在上面列出，相关 issue 会被合并跟踪。
```

---

## 2. 对外措辞 · 一句话版（邮件 / 社群 / 内部通报）

> Xfast v0.8.0-beta.0 已发布：离线单文件、React 12 条规则的只读性能判定，三平台 slim 版（≤ 8 MB）。
> 本版不含自动改写、只支持 React 单栈、macOS 未签名需去隔离——范围与缺口见 Release 说明。

---

## 3. 对外措辞 · README 顶部 scope 横幅（防 RD6「被当成全能力发布」）

```markdown
> **v0.8.0-beta.0 · contract + skeleton preview**
> 只读静态判定（无 apply/verify）· React/Next.js 单栈 12 条规则 · 仅 slim 变体 · macOS 未签名（需去隔离）
> 完整能力路线：beta.1（5 栈 + 106 条）→ beta.2（apply/verify + standard 变体）→ v0.8.0
```

---

## 4. 技术说明（面向技术评审者，可贴进 Release 或独立文档）

| 项 | 内容 |
|---|---|
| 语料基线 | performance-experts 1.0.3，锁定上游 commit（见 `spec/corpus-manifest.yaml`） |
| 规则集 | `spec/beta0-rules.md`：12 条（async 6 / bundle 4 / rerender 2），每条含所需事实键 |
| 事实键 | `spec/facts-v0.md`（与规则一一对应） |
| 契约 | `spec/yaml-v1.schema.json`、`spec/rule-ir.schema.json`、`spec/xfd-header.md`、`spec/agent-protocol.md` |
| 输出 | YAML v1：键序固定、纯 ASCII 键名、英文文案、`findings` 按 `(file,line,rule_id)` 排序 |
| 退出码 | 0 无超阈值问题 / 1 有超阈值问题 / 2 用法错误 / 3 路径或解析错误 / 4 内部错误 |
| 离线 | Linux 下 `unshare -n` 跑通全流程（QG4） |
| 体积 | slim ≤ 8 MB（QG5）；UPX 仅 Win/Linux，macOS 用 strip + LTO |
| 确定性 | 同输入两次运行 YAML 逐字节相同（QG1） |
| 复现 | `<CI run 链接>`；三平台冒烟日志 `<链接>` |

---

## 5. owner 与签字

| 动作 | owner | 时间 | 签字 |
|---|---|---|---|
| 公告正文出稿 | PM | 20:00 前（占位）/ 20:35（终稿） | |
| 范围逐条核对（QG7） | PM + QA | 20:30 | |
| go/no-go 签发 | ARCH（唯一） | 20:30 | |
| Release 发布 + 资产上传 | BUILD | 21:00 | |
| 30 分钟下载复验 | BUILD + QA | 21:00–21:30 | |
| 公告对外发布（Release 正文替换） | BUILD 执行 / PM 确认 | 21:00 | |

---

## 6. 发布后 30 分钟动作

1. 从 Release 下载三平台产物 + 未压缩 zip，逐项 `sha256sum -c`。
2. 分别跑 `xfast analyze fixtures/react-mini` 与 `--version`；mac 另跑 `codesign --verify`。
3. 任何一项失败 → 5 分钟内撤回 Release，改用 `release-retraction.md`，并同步 §7.3「21:30 复验」记录。
4. 21:30 复验通过 → 在交接单 5.2 的「复验 21:30」行填 `通过` 并附证据链接。

---

## 7. 禁用表述自查（发布前由 PM 逐条划掉）

- [ ] 未出现「AI / 大模型 / 智能优化」
- [ ] 未出现「5 栈 / 全语言」
- [ ] 未出现「自动修复 / 自动改写 / apply」
- [ ] 未出现「完整 beta / 生产可用」
- [ ] 未暗示 standard 变体可用
- [ ] 未承诺 macOS 已签名 / 已公证
