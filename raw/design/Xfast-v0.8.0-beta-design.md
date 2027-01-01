# Xfast v0.8.0-beta 总体设计

| 项 | 值 |
|---|---|
| 文档版本 | **v1.0（已签字版）** |
| 修订 | v0.1.1：Q1 收敛 D5/§5.5/§5.8<br>v0.1.2：Q2 重写 §7（beta 与 M0 同日）<br>v0.1.3：Q3–Q12 收敛 §4.2/§4.3/§6.4/§8.2<br>**v1.0：C1 签字确认，§7.0 展开为可执行任务清单（28 项），本文档作为 M0 开工门输入冻结** |
| 状态 | **Signed — 已签字冻结**（2026-12-27）。变更需走 CR（见 §7.0.5） |
| 作者 | 架构师 |
| 日期 | 2026-12-27 |
| 目标版本 | Xfast v0.8.0-beta |
| 开发启动门 | 2027-01-01 08:00（GMT+8） |
| 输入语料 | performance-experts 1.0.3（7 个 Skill，137 个文件） |
| 约束 | 只做设计，不写实现代码 |

---

## 0. 决策摘要（TL;DR）

在展开之前，先把需要拍板的 9 个架构决定放在最前面。每条都给了取舍理由，详细论证见后文对应章节。

| # | 决策 | 结论 | 核心理由 | 章节 |
|---|---|---|---|---|
| D1 | 运行时语言构成 | **主进程 100% Rust**；Python 仅以「度量代理」独立子进程形式存在，**自带 CPython 运行时（Nuitka `--standalone`）**，可整体降级 | 单文件 + 离线 + 无依赖 + 三平台，与"让用户装 Python"冲突，因此把运行时替用户打包；主进程不嵌 Python 解释器，避免 GIL 与崩溃连带 | 4.2 |
| D2 | 语言扩展机制 | **外部进程适配器协议**（stdio + NDJSON），与 Python 代理同构 | 避免 wasm/动态库带来的体积与 ABI 风险；新增语言不改主程序 | 3.4 |
| D3 | 模型形态 | **三层决策森林（Router / Discriminator / Policy），约 1.8 万节点，2 MB 级** | 纯判定，无分词、无嵌入、无 GPU；单次推理 < 1 µs，满足中低端机 | 5 |
| D4 | 「自研模型」的诚实定位 | **专家树 + 统计校准**，不是"从零训练出的大模型" | 标注样本量不足，纯归纳会过拟合；专家先验保底，归纳只校准阈值 | 5.6 |
| D5 | 「按文章内容自动优化程序」 | **两段式**：构建期把 **ZIP 内文档**（7 个 `SKILL.md` + `references/`）编译成模型；运行期模型驱动代码优化。运行时不摄取任何外部文章 | 「文章」已确认为 ZIP 内文档（见 §8.2 Q1），语料是**封闭集合**，可在构建期做人工可介入的高质量抽取；运行时摄取外部文章既无规则来源也无法验证 | 5.8 |
| D6 | UPX 范围 | **仅 Windows PE + Linux ELF**；macOS 保留 ad-hoc 签名，`strip` + 链接期裁剪，不 UPX | UPX 破坏 Mach-O 签名，且 arm64 上未签名二进制无法执行；Q4 已确认不做 Developer ID 签名与公证 | 4.3 |
| D7 | 输出协议 | **YAML v1，单语言英文，键序固定，逐字节确定** | 可 golden 测试、可机器消费；中文只允许出现在路径等用户数据 | 4.5 |
| D8 | 许可证 | 自有代码 Apache-2.0；**内置 MIT 语料与 PSF（CPython）都必须随二进制分发声明** | 把他人 Skill 文本与 CPython 运行时嵌入二进制属再分发，MIT/PSF 均要求保留版权与许可 | 6.4 |
| D9 | 分发变体 | **standard（含 pyagent）/ slim（不含）双变体**；`beta.0` 只发 slim | 内嵌 CPython 让标准版逼近体积上限，且 AV 误报风险集中在它身上；双变体让用户按需选择，也让受限环境有退路 | 4.2 |

一句话定位：

> Xfast 是一个**离线、单文件、可判定**的性能工程工具箱。它把 7 份性能专家知识编译成可执行的判定与改写能力，用一个 2 MB 的决策森林在 2 核 4 GB 的机器上做"测量 → 定位 → 修复 → 复测 → 留痕"的闭环，全程不联网、不调用 LLM。

首发口径（Q2 已确认）：**2027-01-01 当天发布 `v0.8.0-beta.0`**，与 M0 开发启动同日，因此首发是"契约 + 单栈 + 三平台骨架"的垂直切片，完整能力按 beta.1 / beta.2 递进（范围与门禁见 §7）。

---

## 1. 附件盘点：工具、规则与覆盖语言

### 1.1 资产清单

`performance-experts-1.0.3` 是一个 MiniMax 插件包（`.minimax-plugin/plugin.json`，`schemaVersion: 1`），声明 7 个 Skill、无 MCP Server、无 App。实际内容：

| # | Skill | 上游来源 | 覆盖技术域 | 规则载体形态 | 数量 | 上游 commit |
|---|---|---|---|---|---|---|
| 1 | `performance-optimization` | addyosmani/agent-skills | 前后端通用方法论 + 后端 DB/API | 散文 + 症状决策树 + 反模式表 + 复测台账 | 59 条 checklist、8 类反模式、6 条 rationalization | `7676817c` |
| 2 | `performance` | addyosmani/web-quality-skills | Web：加载路径、图片、字体、缓存、运行时 | 散文 + 代码块 + 预算表 | ~45 条建议、6 项预算 | `95d6e255` |
| 3 | `core-web-vitals` | addyosmani/web-quality-skills | Web CWV：LCP / INP / CLS | 3 段 markdown checklist + 指标表 | 22 条 checklist、3 张阈值表 | `95d6e255` |
| 4 | `vercel-react-best-practices` | vercel-labs/agent-skills | React 19 / Next.js | `rules/*.md` + frontmatter | **70 条**（65 条含 Incorrect/Correct 成对代码） | `7c180d90` |
| 5 | `vercel-react-native-skills` | vercel-labs/agent-skills | React Native / Expo | 同上 | **36 条**（35 条含成对代码） | `7c180d90` |
| 6 | `swiftui-pro` | twostraws/SwiftUI-Agent-Skill | SwiftUI / Swift 6.2 | 9 个 reference 的 bullet 规则 | **110 条** bullet（另含 1 个 before/after 示例） | `be297ff8` |
| 7 | `python-performance-optimization` | wshobson/agents | Python 3.11+ | 20 个 Pattern + 10 条最佳实践 | ~30 条 | `c4b82b0a` |

覆盖面：**Web（HTML/CSS/JS）**、**React / Next.js**、**React Native / Expo**、**SwiftUI / Swift**、**Python**，外加一层跨语言的**性能工程方法论**（含 TypeScript/Node 后端与数据库：N+1、分页、索引、连接池、缓存头）。

未覆盖（v0.8 明确排除）：Go、Java/Kotlin、C#、C/C++、Rust 自身、PHP、Ruby；也无移动端原生 Android 与 Flutter。

### 1.2 关键发现：语料的可编译性是不均匀的

这是整个设计的起点——**7 个 Skill 不是一个同质的规则库**，其结构化程度差了两个数量级。直接把它们塞进提示词是"集成"，而编译成决策树需要分层处理：

| 等级 | 定义 | 语料 | 适合的落地方式 |
|---|---|---|---|
| **A：结构化可编译** | 有 frontmatter（`title` / `impact` / `impactDescription` / `tags`）+ `Incorrect`/`Correct` 成对代码 + 明确的违规形态 | React 70 条、React Native 36 条（合计 106 条，其中 100 条有代码对） | 直接编译为「AST 事实谓词 + 补丁模板」 |
| **B：判据明确但需语义/配置判断** | 有明确"应该/不应该"和判据，但缺少可执行样例，或需要项目级上下文 | SwiftUI 110 条 bullet、CWV 22 条 checklist、Python 20 个 Pattern、Web 预算 6 项 | 编译为「事实谓词 + advisory 建议」，不自动改写 |
| **C：策略/部署型** | 需要真实运行时、真实用户数据或基础设施配置才能判定 | TTFB<800ms、CDN、HTTP/2、Cache-Control、CrUX、RUM、Slow query log | 只做**导入式**判定（用户提供 Lighthouse/py-spy/trace 产物）或纯 advisory |

按此分级，v0.8 的规则预算大约是：**A 级 100 条（可自动改写候选约 40 条）、B 级约 160 条、C 级约 80 条**。

frontmatter 的 `impact` 分布（可作为模型先验）：

| Skill | CRITICAL | HIGH | MEDIUM-HIGH | MEDIUM | LOW-MEDIUM | LOW |
|---|---|---|---|---|---|---|
| React | 8 | 13 | 3 | 23 | 11 | 12 |
| React Native | 4 | 14 | — | 12 | 1 | 5 |

### 1.3 跨 Skill 重复与冲突（必须在模型里显式裁决）

7 份语料来自 4 个独立作者，**不是自洽的规则集**。已识别的实质冲突：

| 冲突 | A 方 | B 方 | 裁决策略 |
|---|---|---|---|
| 初始 JS 预算 | `performance`：< 300 KB | `performance-optimization`：< 200 KB | 取**更严**者作为 gate，同时输出两个来源；YAML 中 `budget.declared_by` 列出全部出处 |
| memo 化倾向 | `core-web-vitals`：`React.memo` 包住昂贵组件 | `performance-optimization` 红旗："`React.memo` 和 `useMemo` 到处用，和不用一样糟"；`rerender-simple-expression-in-memo` 禁止对原始值用 memo | 仅当 `react.component.render_cost=high` **且** props 引用稳定时才建议；Policy 层加权，冲突双方都写进 `suppressed` |
| LCP 图加载策略 | `performance`：`loading="lazy"` | `core-web-vitals`/`performance-optimization`：LCP 元素必须 `eager` + `fetchpriority=high` | 以事实 `web.is_lcp_candidate` 分流，优先 CWV 语义 |
| 列表虚拟化阈值 | Web：列表 > 100 项才虚拟化 | RN：**任何**列表都用虚拟化（ScrollView.map 一律违规） | 平台隔离，由 Router 保证不同栈不交叉触发 |
| 度量优先级 | 三份 Web 语料都要求"先测量" | 本地离线无法取 RUM/CrUX | 明确 `measurement: degraded` 语义，见 4.5 与 5.8 |

设计结论：**Rule IR 必须带 `conflicts` 与 `precedence` 字段，且输出必须显式列出被抑制的建议**（`suppressed[]` + `reason`）。这既是可解释性要求，也是让"分歧"变成产品特性而不是 bug 的地方——传统静态分析工具做不到这一点。

### 1.4 被低估的价值：语料自带"方法论骨架"

`performance-optimization` 里有两块内容比任何单条规则都重要，它们是模型 Policy 层的直接来源：

1. **症状决策树**（"What is slow?" 那一节）：首次加载 / 交互卡顿 / 导航后 / 后端 API 四棵子树，逐层分流到具体测量手段。这是人工写好的决策树，可直接编译为 Router 层骨架。
2. **复测与台账纪律**（Step 4 + `Common Rationalizations`）："中性即回退"、"一次只改一处"、"要跑赢噪声而不是均值"、"回退也要记账"。这决定了 Xfast 的 `apply → verify → ledger` 必须是**产品级一等公民**，而不是可选步骤。

> 这条纪律是 Xfast 区别于"AI 优化建议器"的核心：我们可以**拒绝**一个没有跑赢噪声的改动，并把拒绝记录下来。LLM 做不到这一点，因为它没有基线。

---

## 2. 产品范围与 v0.8 功能边界

### 2.1 用户与场景

目标用户：没有性能预算、没有 APM、机器是中低端笔记本的独立开发者与小团队。他们的痛点不是"不知道要优化"，而是"不知道该先优化哪里、改完到底有没有变好"。

四个动词构成产品骨架：

```
xfast analyze   → 扫描 + 判定，输出 YAML 报告（只读，零副作用）
xfast plan      → 生成有序的改动计划（含预期收益、风险、复测方法）
xfast apply     → 按模板改写代码（默认 dry-run，需 --write 才落盘，可逆）
xfast verify    → 复测 + 噪声判断 + 台账记账（keep / revert）
```

### 2.2 In / Out（v0.8.0-beta）

> 本节是 **v0.8.0-beta 系列**的总范围。2027-01-01 首发的 `beta.0` 只交付其中一部分，当日范围、后置项与门禁见 §7.2 与 §7.4。

**In（承诺交付）**

| 能力 | 说明 |
|---|---|
| 5 个语言栈的静态判定 | `web`、`react`(含 Next.js)、`react-native`(含 Expo)、`swiftui`、`python` |
| 规则库锁定 | 锁定 performance-experts 1.0.3 的上游 commit（见 1.1），随二进制分发 |
| 单文件离线运行 | 无网络、**用户侧零依赖**（不需要预装 Python/pip/环境变量） |
| Python 度量代理 | Nuitka `--standalone`，**自带 libpython + 标准库**，独立子进程 + NDJSON；不可用时降级为静态（Q3） |
| YAML v1 单语言英文输出 | 逐字节确定，可 golden 测试 |
| 三平台产物 | Windows x86_64、Linux x86_64、macOS arm64（**仅 ad-hoc 签名、不公证**，Q4） |
| 双分发变体 | `standard`（含 pyagent，≤ 28 MB）/ `slim`（≤ 8 MB）；beta.0 仅发 slim（D9） |
| 决策森林推理 | 三层、~1.8 万节点、2 MB 级、无 LLM |
| 模板化自动改写 | 仅 A 级规则中约 40 条，全部为确定性 AST/文本模板；**默认 dry-run**，`--write` 才落盘且必须配 `--revert-on-fail`（Q7） |
| 复测与台账 | 噪声判断 + keep/revert 结论 + `.xfast/ledger.yaml` |
| 外部测量导入 | `--lighthouse <json>`、`--profile <py-spy/cProfile json>`，把 C 级能力变成"导入即可用" |
| 文章规则抽取（构建期） | `xfast-modelgen corpus build`：以 ZIP 内 7 个 `SKILL.md` + `references/` 为唯一语料源，产出 Rule IR 草案 → 人工 review → 重编译模型（见 5.5、5.8） |
| 许可合规 | `xfast licenses` + 随包 NOTICE：**5 份 MIT + PSF（CPython）** 共 6 份声明 |

**Out（明确不做，避免范围蔓延）**

| 不做 | 原因 |
|---|---|
| 任何 LLM / 神经网络推理 / 在线 API | 违背离线与低端机约束；也是产品差异点 |
| 真实浏览器采集（Lighthouse/CrUX/RUM） | 需要 Chrome 与网络；改为"导入产物" |
| 自由文本理解（用自然语言描述的需求 → 改代码） | 无 LLM 前提下不可靠，v0.8 不承诺 |
| 运行时摄取外部文章/博客作为规则源 | 「文章」= ZIP 内文档（Q1 已确认）；外部语料无版本锁定、无法验证，v0.8 不做 |
| 自动 git 提交 / PR | 写操作边界只到工作区文件 |
| Go/Java/Kotlin/C#/Rust 适配 | 附件未覆盖，无规则来源 |
| IDE 插件、LSP、守护进程、Web UI | v0.9+ 议题 |
| 遥测（默认） | 离线承诺；仅在用户显式 `xfast feedback export` 时生成待上传文件（Q5 结论：opt-in 手工文件，默认关闭，无自动上报） |
| macOS Developer ID 签名与公证 | Q4 已确认不做；接受 Gatekeeper 首次运行拦截，文档提供 `xattr -d` / 右键打开方案 |
| Linux aarch64 / macOS x86_64 产物 | v0.8 首发矩阵缩减为 win-x64、linux-x64、mac-arm64（Q11） |

### 2.3 验收标准（beta 门禁，可量化）

> 这是 **beta 系列终态**（即 `v0.8.0` 之前的最后一个 beta）的门禁。2027-01-01 首发 `beta.0` 只跑 §7.4 的七道当日门禁：契约、规则（12 条）、三平台产物、离线、体积、合规、诚实。

| 维度 | 指标 | 目标 |
|---|---|---|
| 规则质量 | A 级规则在 fixture 语料上的 recall / precision | ≥ 0.90 / ≥ 0.95 |
| 确定性 | 同输入两次运行 YAML | 逐字节相同 |
| 性能 | 1 万文件仓库 `analyze`（2C4G，SATA SSD） | ≤ 60 s，峰值 RSS ≤ 180 MB |
| 启动 | 冷启动到首行输出（含 UPX 解压） | Win/Linux ≤ 250 ms，macOS ≤ 150 ms |
| 改写安全 | `apply` 后通过全部 gate 的比例 / 误改率 | ≥ 60% / ≤ 2% |
| 体积 | 单产物（standard / slim） | ≤ 28 MB / ≤ 8 MB（内嵌 CPython 的代价，见 4.2） |
| 兼容 | Debug/Release 产物在 win-x64 / linux-x64 / mac-arm64 离线机 | 全部通过冒烟（mac 需按 §4.3 去隔离属性） |
| CI | 3 OS 矩阵全绿（ubuntu-22.04、windows-2022、macos-14） | 必须 |

---

## 3. 总体架构

### 3.1 分层

```
┌───────────────────────────────────────────────────────────────┐
│  xfast-cli          参数 / 退出码 / 进度(stderr) / 颜色(stderr) │
├───────────────────────────────────────────────────────────────┤
│  xfast-core         编排：scan → facts → model → findings      │
│                     → policy → patch → verify → render         │
├──────────────┬────────────────┬───────────────┬───────────────┤
│ xfast-facts  │  xfast-model   │ xfast-corpus  │ xfast-output  │
│ 事实模型/    │  决策森林推理   │ Rule IR /     │ YAML v1 渲染  │
│ 命名空间     │  (纯计算,无IO)  │ 冲突裁决      │ 确定性排序    │
├──────────────┴────────────────┴───────────────┴───────────────┤
│  Adapters（进程内静态注册）                                     │
│  adapter-web │ adapter-react │ adapter-rn │ adapter-swift     │
│  adapter-python ──(stdio NDJSON)──► xfast-pyagent (Nuitka)     │
├───────────────────────────────────────────────────────────────┤
│  xfast-patch（可逆改写 + 事务）  xfast-verify（复测/噪声/台账）  │
├───────────────────────────────────────────────────────────────┤
│  内嵌资源：model.xfd · rules.xfc · notices · pyagent blob       │
└───────────────────────────────────────────────────────────────┘
```

依赖方向是单向的，且有三条硬规则（CI 用 `cargo-deny`/自定义 xtask 检查）：

1. `xfast-model` 不依赖任何 IO crate —— 保证可单元测试、可在 32 位/受限环境编译、无隐藏分配。
2. Adapter 不依赖 `xfast-core` —— 只实现 trait，由 core 注入上下文，杜绝适配器之间互相调用。
3. `xfast-output` 不依赖 `xfast-model` —— 渲染层只认 `Finding`/`Report` 结构体，保证 YAML 契约不被模型内部结构污染。

### 3.2 Crate 划分

| Crate | 职责 | 是否进发行包 |
|---|---|---|
| `xfast-cli` | 二进制入口、子命令、退出码 | ✅ |
| `xfast-core` | 编排、并行调度、能力降级决策 | ✅ |
| `xfast-facts` | Fact 定义（名字空间 + 类型 + span）、Bitset/F32 双数组存储 | ✅ |
| `xfast-model` | `.xfd` 加载、遍历、trace | ✅ |
| `xfast-corpus` | Rule IR 加载、`conflicts` 裁决、预算合并 | ✅ |
| `xfast-adapter-{web,react,rn,swift,python}` | 事实抽取 + 补丁模板 | ✅ |
| `xfast-patch` | 事务性改写、revert 日志、AST 等价校验 | ✅ |
| `xfast-verify` | 复测编排、噪声判定、ledger | ✅ |
| `xfast-output` | YAML v1 序列化 | ✅ |
| `xfast-xtask` | CI 任务（体积/确定性/离线/license） | ❌ |
| `xfast-modelgen` | 训练 + 编译（CART 归纳、`.xfd` 输出、回归基线） | ❌ **绝不能进发行包** |
| `pyagent/`（Nuitka 源） | Python 度量代理 | ✅ 作为 blob |

### 3.3 适配层契约

```rust
// 接口契约（设计稿，非实现）
pub trait Adapter: Send + Sync {
    fn id(&self) -> &'static str;                    // "react" / "python" / ...
    fn probe(&self, repo: &RepoIndex) -> u8;         // 0..=100 栈归属置信度（Router 输入之一）
    fn extract(&self, file: &SourceFile, out: &mut FactSink) -> ExtractStats;
    fn rule_scope(&self) -> &'static [RuleId];       // 本适配器可触发的规则子集
    fn plan_patch(&self, hit: &Hit, ctx: &PatchCtx) -> Option<PatchSpec>;
    fn apply_patch(&self, spec: &PatchSpec, fs: &mut Fs) -> Result<AppliedPatch>;
    fn measure(&self, plan: &VerifyPlan) -> Result<MetricSample>; // 可选，默认 NotImplemented
}
```

`Fact` 的统一形态：

```yaml
key: react.list.scrollview_map          # <domain>.<subject>.<predicate>，全小写，点分层
kind: bool                              # bool | int | ratio | enum
value: true
span: { file: src/Feed.tsx, line: 12, column: 7 }
confidence: 1.0                         # AST 确定=1.0；启发式<1.0
```

### 3.4 扩展机制（ADR-004）

候选与取舍：

| 方案 | 优点 | 缺点 | 结论 |
|---|---|---|---|
| 动态库 `cdylib` + `libloading` | 零拷贝、同进程 | ABI 脆弱、崩溃带崩主程序、三平台签名与加载策略各异、无法跨语言 | ❌ |
| WASM 组件（wasmtime） | 沙箱、可移植 | 运行时 ~8 MB，直接吃掉 40% 体积预算；编译期工具链重 | ❌ v0.8 |
| **外部进程 + stdio NDJSON** | 语言无关、崩溃隔离、无 ABI 耦合、可直接复用 pyagent 协议 | 启动开销（~10-30 ms/次）、需定义协议 | ✅ **采用** |

因此 v0.8 的"插件"是**进程内静态注册的官方适配器 + 统一的外部进程协议**。新增语言（例如 v0.9 的 Go）只需发布一个 `xfast-adapter-go` 可执行文件，主程序不需要改动，也不需要重新编译。这条决定同时解决了 Python/Nuitka 的嵌入问题（4.2）。

### 3.5 一次 `analyze` 的数据流

```
1. scan        目录遍历，跳过 .git/node_modules/build，按扩展名分桶           ~O(files)
2. route       Router 树判定栈归属（repo 级事实），得出 stack 集合与置信度
3. extract     各 adapter 并行抽取事实（线程数 = min(cores, 4)，保护低端机）
4. normalize   FactSink 合并去重，冲突事实按 confidence×优先级裁决
5. infer       Discriminator 逐文件/逐单元推理 → Hit{rule, confidence, span}
6. policy      Policy 树排序：impact × confidence × 修复成本 × 风险 → 有序 Findings
7. budgets     预算合并与超标判定（多来源取严，记录 declared_by）
8. render      YAML v1（确定性排序；被抑制项进 suppressed[]）
（可选）
9. plan/apply  补丁生成 → 事务落盘 → AST 等价校验
10. verify     复测 → 噪声判定 → keep/revert → 写 ledger
```

并行度必须与核数解耦：低端机上 `min(cores,4)`，且合并阶段严格排序，保证**并行不影响输出字节**。

---

## 4. 离线单文件打包与统一 YAML 协议

### 4.1 单文件里到底装了什么

| 段 | 内容 | 量级 | 可压缩性 |
|---|---|---|---|
| Rust 代码 | 主程序 + 5 个 adapter + 推理引擎 | 4–6 MB（strip 后） | UPX 可再压 50–60% |
| `model.xfd` | 决策森林二进制（5.3 定义，全量 18k 节点） | ~2.1 MB（beta.0 约 0.3 MB） | 适中（结构数组，熵低） |
| `rules.xfc` | Rule IR 编译产物（文案 + 模板 ID + 冲突图） | ~0.6 MB | 高 |
| `notices` | 5 份 MIT 声明 + **PSF（CPython）许可** + 全文 | ~60 KB | 高 |
| `pyagent` blob | **Nuitka `--standalone` 产物，含 libpython + 标准库**（按平台，可选 feature） | **12–18 MB**（Nuitka 自身已压缩） | 低（已含解释器与 stdlib） |
| fixture 摘要 | 模型自检用的极小基线（可选） | < 50 KB | — |

关键取舍：**`model.xfd` 与 UPX 相互冲突**。UPX 压缩整镜像会破坏"mmap 零拷贝读模型"的假设，模型必须先整体解压进内存，代价是启动时多 ~80–150 ms 与约 2 MB 常驻。v0.8 的处理：

- 默认（Win/Linux）：整体 UPX，启动时一次性解压 `model.xfd` 到 `Box<[u8]>`，接受 ~100 ms 冷启动；
- 若实测冷启动 > 250 ms，降级方案为**分块惰性解压**（模型按 64 KB 块压缩，首次访问某块才解压），代价是代码复杂度上升，列入 beta.1 的调优项而非初始设计。

按此合成，两类产物的量级：

| 变体 | 组成 | 预期体积 | 预算 |
|---|---|---|---|
| `slim` | Rust + model + rules + notices（无 pyagent） | 4–7 MB（UPX 后） | ≤ 8 MB |
| `standard` | slim + pyagent blob | 18–26 MB | ≤ 28 MB |

### 4.2 Python / Nuitka 方案（Q3 已确认）

**先澄清一个容易被误解的前提：用 Nuitka 不等于去掉 Python 运行时。**

Nuitka 是 Python 源码到 C 的 AOT 编译器，它把 `.py` 编译成机器码，但**仍然需要 CPython 运行时**才能工作：`libpython`（Windows 上是 `python3xx.dll`，Linux 是 `libpython3.11.so`，macOS 是 `Python.framework`）+ 标准库（`.pyc`/zip，含 `importlib`、`json`、`cProfile`、`tracemalloc`、`ast` 等被引用的模块）。Nuitka 的 `--standalone` 只是把这些东西**自动收集到一起**，`--onefile` 再把整个目录压成单文件、运行时自解包。

所以"内置 Python"的代价是结构性的，不是实现方式的选择题：

| 事实 | 含义 |
|---|---|
| 每个平台都要带一份 libpython（约 3–5 MB） | 三平台各打包一次，不能共用 |
| 标准库是硬依赖（约 4–6 MB，压缩后） | `cProfile`/`tracemalloc`/`ast` 都来自 stdlib |
| 编译后的冻结模块（约 5–8 MB） | 我们自己的 pyagent 逻辑 + 被拉入的依赖 |
| 合计 | **单平台 blob 12–18 MB**，是整个产物里最大的一块 |

**与"用户无需依赖即可安装"的关系**：用户侧确实零依赖——不需要装 Python、不需要 pip、不需要配置环境变量；这份运行时由我们打包、随二进制分发。代价由我们承担：体积与杀软误报。

候选方案（结论在 Q3 之后更新）：

| 方案 | 形态 | 启动成本 | 风险 | 结论 |
|---|---|---|---|---|
| B1 | `nuitka --onefile` 独立可执行，作为外层第二进程 | 每次 8–15 s 自解包 | 双层临时解包、AV 误报最高、体验不可接受 | ❌ |
| B2 | `nuitka --module` 编为 `cdylib`，Rust 经 FFI 同进程调用 | < 5 ms | GIL 与主线程模型冲突；Python 崩溃 = 主进程崩溃；无法隔离内存泄漏 | ❌ |
| **B3** | **`nuitka --standalone`（内置 libpython + stdlib）+ 单 blob 内嵌 + 按内容哈希缓存解包 + 子进程 NDJSON** | 首次 ~0.8–1.5 s，之后 ~30 ms | 体积 12–18 MB、AV 扫描、首次解包权限 | ✅ **采用（Q3 结论）** |
| B4 | 不带运行时，仅 `tree-sitter-python` 静态分析 | 0 | 无法真实测量（cProfile/tracemalloc 不可用） | ✅ **保留为 slim 变体与降级路径** |

B3 的落地细节：

1. 构建期把 `pyagent` standalone 目录打成单 blob，记录 `sha256`；运行时解包到 `~/.cache/xfast/rt/<sha256>/`（Windows 为 `%LOCALAPPDATA%\Xfast\rt\`，macOS 为 `~/Library/Application Support/Xfast/rt/`）。
2. 校验和解包用**同目录临时文件 + 原子 rename**，避免半成品被并发进程读到；目录权限 `0700`；解包后校验可执行入口存在且可执行，否则直接降级。
3. 通信协议（与 3.4 统一）：

```json
{"v":1,"id":"r1","cmd":"profile","target":"app.py","budget_ms":5000,"collect":["cProfile","tracemalloc"]}
{"v":1,"id":"r1","ok":true,"data":{"wall_ms":1830,"top":[{"func":"parse_rows","cum_ms":1120,"ncalls":1}],"peak_mem_kb":41230}}
```

4. 超时与资源上限：默认 `budget_ms=5000`、`RLIMIT_AS=2 GiB`（Linux/macOS）、Job Object 内存上限（Windows），超限即杀并降级。
5. **失败即降级，不崩溃**：pyagent 不可用（缺失/被杀软删除/解包被拒/架构不符）时，`analyze` 继续以静态模式运行，YAML 中标记：

```yaml
capabilities:
  analysis: full
  measurement: degraded        # full | degraded | unavailable
  degraded_reason: pyagent_unavailable
```

这条"能力降级"语义必须在协议里显式存在。它让产品在受限环境下仍然可用，也让测试有可断言的契约。

6. **成本记账（Q3 已确认接受）**：

| 成本 | 量化 | 缓解 |
|---|---|---|
| 体积 | standard 变体 +12–18 MB，整体 18–26 MB（预算 ≤ 28 MB） | 双变体（D9）；slim ≤ 8 MB 保持"轻量"选项 |
| 首次启动 | 首次解包 0.8–1.5 s（一次性，按哈希缓存） | 预热命令 `xfast selfcheck`；后续调用 ~30 ms |
| 杀软误报 | 内嵌解释器 + 自解包是 AV 启发式高发特征，standard 变体风险显著高于 slim | Authenticode 签名；同时发未压缩 `.zip`；默认可用 slim；R1/R13 跟踪 |
| 许可 | 再分发 CPython 需随包提供 PSF License | `notices` 增加 PSF 全文，`xfast licenses` 输出 6 份声明 |
| 平台差异 | 三平台各一份 blob，产物不能通用 | CI 矩阵分平台构建，禁止跨平台复用 blob |

7. 变体与版本线的对应：`beta.0`/`beta.1` **只发 slim**（不含 pyagent），`beta.2` 起同时发 standard。这样"内嵌运行时"的体积与 AV 代价不会压在首发上。

### 4.3 UPX 与三平台约束

| 平台 | 目标 | 主二进制 | pyagent | 签名 | UPX |
|---|---|---|---|---|---|
| Windows x86_64 | `xfast.exe` | MSVC，静态 CRT（`+crt-static`） | standalone（含 `python3xx.dll` + stdlib） | Authenticode（如有证书；Q4 只管 macOS，Windows 可后补） | ✅ `upx --best --lzma`，要求 `upx --test` 通过 |
| Linux x86_64 | `xfast` | `x86_64-unknown-linux-musl` 静态 | standalone（含 `libpython` + stdlib） | 无 | ✅ 同上 |
| macOS arm64 | `xfast` | 系统 SDK，`-C link-arg=-Wl,-dead_strip` | standalone + **ad-hoc 签名** | **仅 ad-hoc（链接器自动），不做 Developer ID，不公证**（Q4） | ❌ **不支持**（会破坏签名） |

**macOS 签名策略（Q4 已确认：不做签名与公证）**，需要区分三件常被混为一谈的事：

| 概念 | 是否做 | 说明 |
|---|---|---|
| ad-hoc 签名（`codesign -s -`，无需证书） | **必须做** | Apple Silicon 上**未签名二进制根本不能执行**（内核直接 `killed: 9`）。Rust 链接器会自动附加 ad-hoc 签名，构建流程必须确保后续步骤（`strip`、重打包）不破坏它 |
| Developer ID 签名（$99/年） | **不做** | 无证书，用户首次运行会看到 Gatekeeper 拦截 |
| 公证（notarization） | **不做** | 与签名绑定，无签名即无公证 |

因此 macOS 用户的首次运行路径必须在文档里写死（RELEASE/README 都要有）：

```bash
# 1) 首次运行被拦时，右键 → Open，或在终端里去掉隔离属性
xattr -d com.apple.quarantine ./xfast
# 2) 校验 ad-hoc 签名存在（不是验证开发者身份）
codesign -dv ./xfast 2>&1 | head -3
```

不 UPX macOS 的原因也随之更硬：UPX 重写 Mach-O 会**摧毁 ad-hoc 签名**，导致产物在 arm64 上直接无法启动——这已不是"公证被拒"的风险，而是"跑不起来"。macOS 改用 `strip` + LTO + `opt-level="z"`，体积损失约 30–40%，记录为已知差异。

额外平台坑（每条都要在 CI 或发布检查表里落实）：

- **Windows**：单文件内嵌 blob 被 AV 启发式扫描（"自解压 + 可执行 + 内嵌解释器"是典型恶意特征，standard 变体尤甚）；缓解 = Authenticode 签名 + 白名单提交 + 默认提供 slim 变体。
- **macOS**：无 Developer ID 意味着从缓存目录解包出的 pyagent 无法通过 Gatekeeper 的身份校验；缓解 = 构建期对 pyagent 做 **ad-hoc 签名**（`codesign -s - --force --deep`），解包后校验 `codesign --verify` 失败即降级；slim 变体在 macOS 上是默认推荐。
- **Linux musl**：`getaddrinfo`/locale 缺失不影响（本就无网络）；需显式处理 `$HOME` 不存在（容器场景）→ 回退 `/tmp/xfast-<uid>` 并记录 warning 到 stderr（不进 YAML stdout，保持管道纯净）。
- 三平台统一 `XDG`/`LOCALAPPDATA`/`~/Library` 路径抽象，禁止在代码里硬编码 `/tmp`。

### 4.4 终端与协议纯净性

- **stdout 只有 YAML**，一个 document，`---` 至多一次。
- **进度、警告、颜色只走 stderr**；`--color` 只影响 stderr。
- 无 TTY（CI）时自动关闭进度与颜色。
- `--format json` 作为逃生口（同 schema，`serde_json` 输出），保证"YAML 解析器不称手"的用户也能消费。

### 4.5 YAML v1 协议

**稳定性规则（写进 schema 测试）：**

1. 键名 `snake_case`、纯 ASCII；枚举值小写；**所有文案字段为英文**。
2. 顶层键序固定：`schema_version → tool → run → environment → capabilities → findings → budgets → metrics → verdict → summary → suppressed`。
3. `findings[]` 排序键：`(file, line, rule_id)` 升序；`suppressed[]` 同理。
4. 默认不输出时间戳/主机名/绝对路径（`run.id` 由输入哈希派生）；`--include-env` 才输出 `environment`。
5. 未识别的键必须被忽略（向前兼容）；破坏性变更才递增 `schema_version`。
6. 单条 `message` ≤ 200 字符，避免终端噪声。

**示例（`xfast analyze` 的最小完整输出）：**

```yaml
schema_version: 1
tool:
  name: xfast
  version: 0.8.0-beta
  corpus: performance-experts@1.0.3
run:
  id: sha256:6b1f...c9
  mode: analyze
  target: .
  stacks: [react, web]
  offline: true
  model: { id: xfd-core-0.8.0, nodes: 18422, checksum: sha256:9d20... }
capabilities:
  analysis: full
  measurement: degraded
  degraded_reason: no_runtime_metrics_imported
findings:
  - id: F-001
    rule: react.async.parallel
    severity: high
    impact_source: vercel-react-best-practices#async-parallel#CRITICAL
    confidence: 0.93
    location: { file: src/app/page.tsx, line: 42, column: 5 }
    evidence:
      fact: js.await.sequence_independent
      detail: "3 sequential awaits on independent promises"
    decision_path: [n0, n12, n441, n4411]
    recommendation: "Replace with Promise.all(); expect 2 fewer round trips."
    patch: { id: P-001, kind: rewrite, template: ts.await.join_to_promise_all, safe: true }
  - id: F-002
    rule: rn.list.scrollview_map
    severity: critical
    impact_source: vercel-react-native-skills#list-performance-virtualize#HIGH
    confidence: 1.0
    location: { file: app/Feed.tsx, line: 12, column: 7 }
    evidence: { fact: rn.list.scrollview_map, detail: "ScrollView with mapped children" }
    decision_path: [n0, n3, n77, n7702]
    recommendation: "Use FlashList/LegendList; only visible rows will mount."
    patch: { id: P-002, kind: rewrite, template: rn.scrollview_to_flashlist, safe: true }
budgets:
  - metric: js.initial_gzip_kb
    limit: 200
    declared_by: [performance-optimization, performance]
    observed: 268
    status: exceed
metrics: {}
verdict:
  keep: []
  revert: []
  ledger: .xfast/ledger.yaml
summary:
  findings: 2
  by_severity: { critical: 1, high: 1 }
  estimated_total_gain: "medium"
suppressed:
  - rule: react.rerender.memo
    location: { file: src/app/page.tsx, line: 88 }
    reason: conflict_with_react.rerender.memo_overuse
    overruled_by: react.rerender.simple_expression_in_memo
```

`decision_path` 是决策树可解释性的直接体现：任何一条 finding 都能回溯到具体节点序列，评审时可以逐节点对账。

### 4.6 退出码

| 码 | 含义 |
|---|---|
| 0 | 成功，无超过阈值的问题 |
| 1 | 成功，存在 ≥ `--fail-on` 阈值的问题（CI 用） |
| 2 | 用法错误 |
| 3 | 目标路径/解析错误 |
| 4 | 内部错误（含模型校验失败） |
| 5 | 关键能力不可用且未被允许降级 |

---

## 5. 非 LLM 决策树模型

这是项目的重点，也是设计上最容易含糊的部分。下面把它拆成"为什么 / 长什么样 / 怎么跑得快 / 怎么来的 / 怎么用来自动优化"。

### 5.1 为什么是决策树，而不是"小而美的 LLM"

| 维度 | 决策森林（本设计） | 小参数 LLM（7B 量化） |
|---|---|---|
| 依赖体积 | 2.1 MB（内含于 12 MB 单文件） | ≥ 4 GB 权重 |
| 运行内存 | < 60 MB | ≥ 5 GB |
| 中低端机可行性 | 2 核 4 GB 流畅 | 不可行 |
| 单次推理 | < 1 µs | 秒级（CPU） |
| 确定性 | 逐字节可复现 | 不可复现（采样/浮点） |
| 可解释性 | 完整决策路径 | 无法审计 |
| 幻觉风险 | 结构上不存在 | 存在 |
| 离线 | 天然 | 需打包权重 |

结论：在"离线 + 单文件 + 中低端机 + 可审计"这组约束下，LLM 是被约束排除的，而不是被偏好排除的。这个论证要写进对外文档，因为它把"不用 LLM"从"妥协"变成"设计"。

### 5.2 三层结构

"庞大的决策树"如果不分层，会变成一棵无法维护的巨树。按职责切成三层，每层独立训练、独立版本：

```
                    ┌──────────────────────────────┐
RepoIndex ─────────►│ L1 Router  (depth ≤ 6, ~2k) │
                    │ 栈归属 / 构建系统 / 规模分档  │
                    └──────────────┬───────────────┘
                                   │ stack + 置信度
        ┌──────────────────────────┼───────────────────────────┐
        ▼                          ▼                           ▼
┌───────────────┐         ┌───────────────┐          ┌───────────────┐
│ L2 Discrim.   │         │ L2 Discrim.   │   ...    │ L2 Discrim.   │
│ react (~3k)   │         │ web (~3k)     │          │ python (~3k)  │
│ 事实 → 违规    │         │ 事实 → 违规    │          │ 事实 → 违规    │
└───────┬───────┘         └───────┬───────┘          └───────┬───────┘
        └──────────────────────────┼───────────────────────────┘
                                   │ Hit{rule, conf, span}
                    ┌──────────────▼───────────────┐
                    │ L3 Policy (depth ≤ 6, ~1.5k) │
                    │ 排序 / 可改性 / 预期收益分级  │
                    └──────────────────────────────┘
```

- **L1 Router**：输入仓库级事实（清单文件、扩展名分布、依赖名与版本、文件量、目录形态），输出栈标签与置信度。它同时承担"跨栈不交叉触发"的职责（解决 1.3 的列表虚拟化冲突）。
- **L2 Discriminator**：每栈一棵，输入文件级 AST 事实 + 项目级事实，输出命中规则与置信度。这是节点数的主体（5 × ~3k）。
- **L3 Policy**：输入命中集合 + 测量数据 + 风险 + 历史台账，输出优先级、是否允许自动改写、预期收益档位。它编码了 1.4 的方法论（先测量、一次一改、中性即回退）。

总计约 **1.8 万节点**。"庞大"体现在**规则覆盖与决策路径组合**上（100 条可判定规则 × 每栈事实空间的组合），而不是单棵树的深度——深度受控正是低延迟的来源。

### 5.3 特征体系（Fact taxonomy）

按命名空间组织，v0.8 规划 ~300 个候选事实，beta 实装 ~180：

| 命名空间 | 数量 | 示例 |
|---|---|---|
| `repo.*` | 30 | `repo.stack.react`、`repo.build.next`、`repo.size.bucket`、`repo.has_tests` |
| `web.*` | 55 | `web.img.missing_dimensions`、`web.is_lcp_candidate`、`web.script.blocking`、`web.font.woff2` |
| `react.*` | 60 | `react.component.render_cost`、`react.hook.deps.primitive`、`react.list.scrollview_map` |
| `rn.*` | 45 | `rn.list.virtualized`、`rn.anim.layout_property`、`rn.image.expo_image` |
| `swift.*` | 50 | `swift.api.deprecated.foreground_color`、`swift.view.anyview`、`swift.lazy.stack` |
| `py.*` | 40 | `py.loop.index_lookup`、`py.str.concat_in_loop`、`py.io.batch` |
| `perf.*` | 15 | `perf.lcp_ms`、`perf.inp_p75_ms`、`perf.cpu_hot_ratio`（仅导入时出现） |
| `hist.*` | 8 | `hist.rule.rejected_before`、`hist.patch.failed_before`（来自 ledger） |

存储用**双数组**：布尔事实进 `u64` 位图（~3 个字即覆盖 180 个事实），数值事实进 `f32` 数组。一次节点判定的成本是"一次位测试"或"一次浮点比较"，没有字符串、没有哈希、没有堆分配。

### 5.4 推理引擎

```rust
// 设计稿：扁平节点数组，16 字节/节点，无指针、无分配
#[repr(C)]
struct Node {
    op: u8,        // 0=leaf 1=bit_test 2=f32_lt 3=enum_eq 4=hist_guard
    _pad: u8,
    fact: u16,     // 事实/阈值索引
    rhs: f32,      // 比较右值（bit_test 时复用为期望位）
    yes: u32,      // 子节点下标
    no: u32,
}
```

- 遍历用显式栈/循环，深度 ≤ 12，**不递归**（避免深栈与缓存抖动）。
- 节点数组按 BFS 顺序排布，热路径局部性好；叶节点负载（规则 ID、文案键、模板 ID）放在独立数组，按需索引。
- 每次推理产出 `Trace { path: SmallVec<[u32; 16]> }`，写入 finding 的 `decision_path`。
- 目标成本：单次 < 1 µs；500 个文件 × 5 树仍 < 5 ms，**模型不是瓶颈，解析才是**。

### 5.5 规则 → 模型编译流水线

语料源已确认（§8.2 Q1）：**只有 ZIP 内的 7 个 `SKILL.md` 与 `references/` 目录下的文档**，不含源码、不含外部技术文章。这带来一个关键性质——语料是**封闭集合**（版本锁定的 137 个文件），因此抽取器可以按文档结构定制，并允许人工介入补全，而不必追求通用 markdown 理解。这条流水线**只在构建期运行**，不进发行包。

```
performance-experts 1.0.3（ZIP，锁定 commit）
  skills/*/SKILL.md + skills/*/references/*.md        ← 唯一语料源
   │  ① 抽取：按 4 类稳定结构分别解析
   │     a) frontmatter + 成对代码块（React 70 / RN 36）
   │     b) checklist 条目（CWV 22 / Web 59）
   │     c) 散文 bullet 与 "Pattern N" 小节（SwiftUI 110 / Python 20）
   │     d) 症状决策树（performance-optimization "Where to Start Measuring"）
   ▼
rule-src/*.rule.yaml      人类可读、可 review、进 git
   │  ② 规范化：事实谓词、补丁模板 ID、impact 权重、冲突边、版本区间
   ▼
rules.xfc                 编译产物（schema 校验 + 冲突图求解）
   │  ③ 归纳：CART 在 fixture 标注集上校准阈值与叶权重
   ▼
model.xfd                 运行产物（header: 语料 commit / 节点数 / 数据集哈希 / 校验和）
```

四个抽取通道的落地方式不同，不能按同一套逻辑硬套：

| 通道 | 覆盖语料 | 结构 | 抽取方式 | 自动化程度 |
|---|---|---|---|---|
| a 结构化规则 | React 70、RN 36 | frontmatter + 成对代码块 | 解析器直接产出 `predicates` 骨架 | 高（~90%） |
| b 清单规则 | `performance-optimization` 59、CWV 22 | `- [ ]` 条目 | 条目 → 单一事实谓词 + advisory 文案 | 中（~70%） |
| c 散文规则 | SwiftUI 110、Python 20 Pattern、`performance` 45 | bullet / 小节 | 抽取器只产出**候选**，人工确认谓词与模板 | 低（~40%） |
| d 方法论树 | `performance-optimization` 症状决策树 | 树状 ASCII 分支 | 直接转译为 L1 Router 骨架节点 | 高（结构已存在） |

通道 d 值得单独强调：这份语料里本来就有一棵人工写好的诊断树（"What is slow? → 首屏 / 交互 / 导航后 / 后端"），它与 L1 Router 的职责完全重合。**先把它整棵搬进模型骨架，再用规则谓词填充**，比从零归纳一棵 Router 树可靠得多，也让 5.6 的"专家先验"有了具体来源。

③ 是唯一带统计的环节。`rule-src/*.rule.yaml` 是团队真正的资产（而不是 `.md`）：语料更新时只需重新抽取 + diff review，模型自动重编译；语料 commit 会写进 `model.xfd` header，`xfast model verify` 可核对"模型确实来自这份 ZIP"。

### 5.6 训练：诚实的能力定位（D4）

必须写清楚，否则后期会被质疑"你们训练了什么"：

- **数据量现实**：每条 A 级规则能构造 5–20 个正例、20–50 个负例（注入反模式的 fixture 仓库），单栈标注量在数百到两千级。这个量级**不足以从零归纳出一棵好树**，只够校准阈值与叶权重。
- **因此采用"专家先验 + 统计校准"**：
  1. 人工按 5.2 的三层结构写出骨架树（节点谓词来自 Rule IR，权重来自 `impact`）；Router 层骨架**直接搬运 §5.5 通道 d 的症状决策树**，不手写；
  2. 在 fixture 集上做 CART 归纳，只允许在骨架叶附近**分裂/剪枝/调阈值**，并加单调约束（`impact` 高 ⇒ 优先级不得更低）；
  3. 叶节点准确率用 Wilson 下界，低于阈值的叶与兄弟合并（防止过拟合到 fixture）；
  4. 全流程固定随机种子、固定特征顺序、数据集哈希写入模型头 —— `xfast model verify` 可复现。
- **可对外表述**："Xfast 的判定模型是一棵由专家规则编译、在标注语料上校准的决策森林"；更进一步，**模型的全部知识来源就是随包分发的 7 份性能文档**，任何人下载二进制即可核对语料 commit 与规则清单——这句话比"训练出来的 AI"更经得起追问。
- **数据回流（Q5 已确认：opt-in 手工文件，默认关闭）**：默认无遥测、无自动上报。用户可 `xfast feedback export` 生成一个离线文件（含 finding + 是否采纳 + 复测 delta），由用户自行决定是否交给团队；文件格式与内容在文档中公开，用户可先审后交。这既守住离线承诺，又给了模型持续变好的路径。

### 5.7 低端机性能预算

基线机定义（写进 CI 与验收）：**2 核 / 4 GB / SATA SSD / Windows 10 22H2**，无 AVX-512，不假设任何加速指令集。

| 环节 | 预算 | 保障手段 |
|---|---|---|
| 冷启动（含 UPX 解压） | ≤ 250 ms | 模型一次性解压；不做启动期 IO 扫描；懒加载 adapter |
| 模型加载 + 校验 | ≤ 80 ms | 单块解压 + CRC32C；避免逐节点反序列化 |
| 事实抽取 | 主导成本 | 线程数 `min(cores,4)`；跳过 `node_modules`/`.git`；大文件截断（> 2 MB 只做浅扫） |
| 模型推理 | ≤ 5 ms / 500 文件 | 扁平数组 + 位图事实 |
| 峰值 RSS | ≤ 180 MB | 流式文件处理，不整树驻留 AST；每文件处理完即释放 |
| 1 万文件仓库 | ≤ 60 s | 上述综合；超时即输出部分结果并标记 `truncated: true` |

额外的低端机保护：`--max-threads`、`--max-file-size`、`--budget-ms` 三个开关，让用户在老旧机器上主动降级而不是被卡死。

### 5.8 「根据文章内容自动优化程序」的实现路径

Q1 已确认（§8.2）：「文章」= **ZIP 内的文档**（7 个 `SKILL.md` 与 `references/`），既不是被优化程序的源码，也不是外部技术文章。因此这句话必须拆成**两个阶段**来落地，而不是两种并列读法：

```
构建期（离线，只在团队机器上跑，产物是 model.xfd）
  ZIP 文档：SKILL.md ×7 + references/*.md
      └─► 抽取 ─► Rule IR ─► 冲突裁决 ─► 校准 ─► model.xfd
                                                    │
                                                    │ 随二进制内嵌分发
                                                    ▼
运行期（用户机器，单文件离线，唯一输入是用户代码）
  用户程序 ─► AST 事实 ─► L2 判定 ─► L3 策略 ─► 模板改写 ─► 四道闸门 ─► keep / revert
```

**"文章"是知识的来源，"程序"是被作用的对象**：文档只在构建期被读取，用户代码只在运行期被读取，两条流水线不交叉。这条边界消除了一个原本很危险的歧义——用户不会误以为"把博客丢给 Xfast 就能生成优化规则"，团队也不必为通用文档理解负责。模型的全部知识**都可追溯到那份 ZIP**（`model.xfd` header 记录语料 commit），这是可审计性的基础。

**运行期：代码即输入**

```
源码 → AST 事实 → L2 判定 → L3 策略 → 模板改写 → 四道闸门 → keep / revert
```

四道闸门（缺一不可，直接继承 1.4 的方法论）：

| 闸门 | 判据 | 失败处理 |
|---|---|---|
| G1 结构等价 | AST diff 只包含白名单变更（无新增/删除副作用语句） | 拒绝改写，降级为 advisory |
| G2 测试通过 | 若 `repo.has_tests`，跑既有测试命令（由 `repo.*` 事实推导） | revert |
| G3 跑赢噪声 | 复测 delta 超出运行间方差（默认 ±5% 或 3 次采样区间） | revert（"中性即回退"） |
| G4 台账 | 无论 keep/revert 都写 `.xfast/ledger.yaml` | — |

只有 40 条高置信模板允许走到 G2；其余 A 级规则输出 `patch.safe: false` 或直接无 patch。**宁可少改，不可误改**。

写入策略（Q7 已确认）：`apply` **默认 dry-run**，只输出 patch 与 `patch.safe`；落盘必须显式 `--write`，且 `--write` 必须同时给 `--revert-on-fail`，否则直接拒绝（退出码 2）。回退依据是 `.xfast/ledger.yaml` 里的 patch 记录，保证任何一次落盘都可逆。

**构建期：文档即输入**

```
ZIP: SKILL.md ×7 + references/*.md（137 文件，commit 锁定）
   → 分通道抽取（5.5 表：结构化 / 清单 / 散文 / 方法论树）
   → Rule IR 草案 → schema 校验 → 冲突图求解 → 人工 review
   → rule-src/*.rule.yaml → 重编译 model.xfd
```

因为语料是封闭集合，抽取器可以**针对这 7 份文档定制**，而不是写一个通用 markdown 理解器：

| 做法 | 说明 |
|---|---|
| 按文件白名单抽取 | 只处理 `skills/*/SKILL.md` 与 `skills/*/references/*.md`；新增文件必须显式登记，避免语料悄然膨胀 |
| 结构优先 | 有 frontmatter / 成对代码块 / checklist / 标题树的先走确定性通道（a、b、d），散文 bullet 才落人工 |
| 人工兜底 | 散文型条目（SwiftUI 110 条、Web 策略条）由规则工程师补 `predicates`，抽取器只产出候选与定位 |
| 抽取覆盖率纳入门禁 | 每条语料必须落到 `rule-src/*.rule.yaml` 或 `advisory/*.yaml`，不允许"漏掉且无人知道"；CI 用清单核对计数（70/36/110/22/59/20） |
| 版本绑定 | `model.xfd` header 写 `corpus: performance-experts@1.0.3#<commit>`；`xfast model verify` 校验语料哈希与模型一致 |

**明确不做**（已写入 §2.2 Out）：运行期读取外部文章、把博客转成规则、用新文档在用户机器上重训模型。v0.8 的语料唯一来源就是这份 ZIP；语料升级走发版，不走进程内热更新——这既守住离线与可复现，也让"模型为什么这么判断"永远有单一下载即可核对的答案。

### 5.9 模型版本与兼容

- 模型与规则库**同版本号绑死**（`xfd-core-0.8.0` + `performance-experts@1.0.3`），YAML `run.model` 记录 id/nodes/checksum。
- 语料更新策略（Q8 已确认）：**锁 commit**，按**季度**合并上游变更；规则/模型变更走**独立 release note**（用户关心"模型变聪明了没有"），不混在功能版本里。
- 模型头含 `schema`、`min_tool_version` 与 `corpus`（`performance-experts@1.0.3#<commit>`）；主程序拒绝加载不可识别的模型（退出码 4），`xfast model verify` 核对"模型确实编译自这份 ZIP 语料"。
- 模型不进 `target/`，由 `xfast-modelgen` 生成后作为受版本控制的 artifact 存放（Git LFS 或 release asset），CI 校验"源码规则 → 重编译 → 与提交的 `.xfd` 一致"，防止有人绕过 review 直接改二进制。

---

## 6. 三平台 CI/CD 与 GitHub 发布

### 6.1 流水线

| 阶段 | 触发 | 内容 | 门禁 |
|---|---|---|---|
| P0 静态 | 每 push | `fmt --check`、`clippy -D warnings`、`cargo-deny`（license/advisory） | 必须绿 |
| P1 单测 | 每 push | 单元/集成测试（3 OS） | 必须绿 |
| P2 契约 | 每 PR | golden YAML 逐字节比对、schema 校验、确定性（连跑两次 diff） | 必须绿 |
| P3 模型回归 | 每 PR（改 `rule-src/` 或 `modelgen`） | fixture 上 precision/recall/误改率，任何指标下降 > 1% 即失败 | 必须绿 |
| P4 离线 | 每 PR（Linux） | `unshare -n` 下跑全量 analyze；Windows 用防火墙规则阻断 | 必须绿 |
| P5 打包 | 每 PR（main） | 三平台 build + strip + UPX(win/linux) + `upx --test` + 体积预算 | 必须绿 |
| P6 发布 | tag `v*` | 产物 + SBOM + sha256 + NOTICE + Release Notes | 人工 approve |

P6 在 2027-01-01 当天拆成两步：**P6a 打包冻结**（16:30–18:00）与 **P6b 转公开 + 发 Release**（21:00，需 §7.4 七门全绿）。**macOS 全程无公证**（Q4 不是当日权宜，而是 v0.8 的既定点）：只保留链接器自动的 ad-hoc 签名，发布物附去隔离说明；Windows/Linux 仍按 §4.3 施加 UPX 并 `upx --test`。

**耗时预算**：P0–P4 ≤ 12 min（缓存 `sccache`/`Swatinem/rust-cache`），P5 ≤ 10 min，总 ≤ 22 min。矩阵：`ubuntu-22.04`、`windows-2022`、`macos-14`（arm64）+ `macos-13`（x86_64 交叉或原生）。

### 6.2 golden 与回归怎么防止"改坏了却全绿"

- **golden YAML**：`tests/fixtures/<case>/input/` + `expected.yaml`，共 24 个 fixture（每栈 4–6 个，含 1 个"反例集"确保不误报）。`--deterministic` 固定 `run.id`。
- **模型回归阈值**：每栈记录 `recall / precision / false_patch_rate / suppression_count` 四个数，写进 `tests/model-baseline.json`；PR 只允许提升或持平（±1% 容差）。
- **体积预算**：`xfast-xtask size` 断言 standard ≤ 28 MB、slim ≤ 8 MB，超限直接失败（内嵌 CPython 的代价已在 §4.2 记账）。
- **确定性**：同一输入连续两次 `analyze`，`diff` 必须为空；并行度改成 1 或 8 也不得改变输出。

### 6.3 分支与版本

- `main` 保护：需 P0–P4 绿 + 1 名 reviewer。
- 分支：`feat/*`、`fix/*`、`rule/*`（仅改 `rule-src/`，触发 P3）、`design/*`（本阶段文档）。
- 版本：`0.8.0-beta.N`，预发布 tag；`0.8.0` 正式版在 beta 反馈闭环后发布。
- 变更记录：`CHANGELOG.md` 由 conventional commits 生成；规则变更单独一节（用户关心"模型变聪明了没有"）。

### 6.4 发布物与合规（D8）

每次 tag 发布（Q6 已确认：组织 `xfast-tools`、仓库 `xfast`、自有代码 Apache-2.0）：

| 资产 | 说明 |
|---|---|
| `xfast-vX-windows-x86_64.exe` | UPX 后的 PE（standard 变体，含 pyagent） |
| `xfast-vX-windows-x86_64.zip` | **未压缩备用包**（AV 误报时的退路，Q11） |
| `xfast-vX-linux-x86_64` | UPX 后的 ELF（musl 静态） |
| `xfast-vX-macos-arm64` | 未 UPX、**仅 ad-hoc 签名**（Q4），附去隔离说明 |
| `xfast-slim-vX-{windows,linux,macos}` | 无 pyagent 变体（beta.0/beta.1 的唯一形态） |
| `xfast-vX-sbom.cdx.json` | CycloneDX SBOM |
| `SHA256SUMS` | 校验和 |
| `THIRD-PARTY-NOTICES.md` + `licenses/` | **MIT + PSF 再分发合规**，同时内嵌进二进制，`xfast licenses` 可打印 |

许可证策略：

- 自有代码 **Apache-2.0**（专利授权，适合被集成）。
- 内置的 5 份 MIT 语料：保留原始版权声明与许可全文，**随二进制一起分发**（MIT 的唯一实质义务）。`xfast licenses --format text` 打印，Release 页面同时提供。
- **内置 CPython（Q3）触发 PSF 义务**：`licenses/PSF-2.0.txt` 与 CPython 的 `LICENSE` 摘要必须随包分发，且 `xfast licenses` 输出 6 份声明（5 MIT + 1 PSF）。这条在 standard 变体上是硬门（QG6），slim 变体因不含 CPython 可省略 PSF 段但保留占位说明。
- 不做"改名换姓"的署名剥离；README 明确列出上游项目与 commit（沿用附件 `THIRD-PARTY-NOTICES.md` 的格式）。
- CI 中 `cargo-deny` 检查 Rust 依赖许可白名单（Apache-2.0/MIT/BSD/ISC/Unicode-3.0/PSF-2.0），出现 GPL 类即失败。
- macOS 分发说明必须进 README 与 RELEASE（Q4）：首次运行被 Gatekeeper 拦截属**预期行为**，给 `xattr -d com.apple.quarantine ./xfast` 与"右键 → Open"两条路径，并声明"未签名、未公证，请自行校验 `SHA256SUMS`"。

---

## 7. 时间线与发布计划（v0.8.0-beta：2027-01-01 当天发布）

Q2 已确认（§8.2）：**v0.8.0-beta 的发布日期就是 2027-01-01，与 M0 开发启动同一天**。这意味着原本 16 周的 M1–M5 被压缩进 **0 天**，计划必须重写，而不是"压缩工期"。

### 7.0 开工前：12-27 → 12-31（设计收尾，不写代码）

#### 7.0.1 签字记录

本文档 v1.0 已于 **2026-12-27** 完成六方签字，作为 **M0 开工门（2027-01-01 08:00 GMT+8）的输入基线**冻结。C1（设计签字）由此关闭。

| 角色 | 签字范围 | 状态 | 日期 | 备注 |
|---|---|---|---|---|
| 用户（项目决策人） | 全文档；Q1–Q12 决策；§7.2 当日范围 | **已签** | 2026-12-27 | 明确按 2027-01-01 08:00 开工 |
| 产品经理 | §2 范围/边界/验收；§7.2 范围表 | **已签** | 2026-12-27 | 对"beta.0 只发 slim、无 apply"负责对外口径 |
| 架构师 | 全文；ADR-001…012；§3/§4/§7 门禁 | **已签** | 2026-12-27 | go/no-go 唯一签发人（Q12） |
| Rust 核心 | §3.1–3.3 模块与契约；§4.5 YAML v1；§4.6 退出码 | **已签** | 2026-12-27 | 契约变更需其联署 |
| 模型 | §5 模型与语料流水线；§7.2 规则子集（12 条） | **已签** | 2026-12-27 | 语料 manifest 与覆盖表 owner |
| 构建发布 | §4.1–4.3 打包；§6 CI/发布；§7.3 时刻表 | **已签** | 2026-12-27 | 彩排与预检 owner |
| 测试 | §2.3 验收；§6.2 golden/回归；§7.4 质量门 | **已签** | 2026-12-27 | QG1–QG7 断言 owner |

**签字即承诺的范围**：§7.2 的八项必交付 + §7.4 的七道门禁 + §7.6 的 Q9–Q12 结论。**签字不覆盖**：beta.1/beta.2 的排期与内容（见 §7.7）。

#### 7.0.2 里程碑与任务总览

| 里程碑 | 日期 | 主题 | 任务 |
|---|---|---|---|
| D0 | 12-27 | 设计基线冻结与范围对齐 | T-01…T-03 |
| D1 | 12-27 → 12-28 | 语料清点、规则骨架、12 条规则选定 | T-04…T-06、T-06b |
| D2 | 12-28 | 四份契约冻结 | T-07…T-11 |
| D3 | 12-28 | ADR 与模块边界定稿 | T-12…T-13 |
| D4 | 12-29 | CI、发布物资、fixture、门禁规格 | T-14…T-18 |
| D5 | 12-30 | **发布日彩排**（全链路演练，用占位产物） | T-19…T-23 |
| D6 | 12-31 | 环境就绪、值班、开工门确认 | T-24…T-27 |

#### 7.0.3 可执行任务清单

> 时间均为 **GMT+8**。负责人为角色，不写人名（排班在 T-25 落名）。所有产出物进仓库 `docs/`、`spec/`、`rule-src/`、`tests/fixtures/` 等**非 `src/` 路径**，不违反开工门纪律。

**D0 — 设计基线（12-27）**

| ID | 任务 | 目标 | 负责人 | 截止 | 产出物 | 验收标准 |
|---|---|---|---|---|---|---|
| T-01 | 设计文档冻结 | 把 v1.0 作为唯一设计基线，后续只走 CR | 架构师 | 12-27 22:00 | 本文件（Signed 状态）+ 冻结声明 | 文档头部为 v1.0/Signed；§8.2 待确认区为空；ADR-001…012 齐全 |
| T-02 | 范围表对齐会 | 六方对 §7.2 八项、§7.4 七门、Q9–Q12 逐条确认 | 产品经理 | 12-27 23:00 | 范围确认纪要 + 六方回执 | 六方全部书面回执；对"只发 slim / 无 apply / mac 未签名"无异议 |
| T-03 | 语料 manifest | 对 ZIP 137 个文件建立可复算基线 | 模型 | 12-27 23:00 | `spec/corpus-manifest.yaml`（路径 + sha256 + 分类计数） | 计数与 §1.1 一致（70/36/110/22/59/20）；在第二台机器复算一致 |

**D1 — 语料与规则骨架（12-27 → 12-28）**

| ID | 任务 | 目标 | 负责人 | 截止 | 产出物 | 验收标准 |
|---|---|---|---|---|---|---|
| T-04 | 四通道抽取样例 | 证明"ZIP 文档 → Rule IR"可行（最大技术不确定性） | 模型 | 12-28 12:00 | `rule-src/samples/` 9 条（a/b/c/d 各 2–3）+ `advisory/samples/` 3 条 | 9 条均含 `id/source/impact/predicates`，通过 Rule IR schema；c 通道样例标注"人工确认"痕迹 |
| T-05 | 覆盖登记表 | 让"漏掉哪条语料"变成可查数字 | 模型 + 测试 | 12-28 18:00 | `spec/coverage.csv`（语料 → rule-src / advisory / rejected + 原因） | 计数闭合：所有条目都有归属；rejected 必有原因；与 T-03 manifest 对得上 |
| T-06 | React 12 条规则选定 | 锁定 beta.0 可判定规则集 | 模型 + Rust 核心 | 12-28 18:00 | `spec/beta0-rules.md`（12 条 + 每条 AST 判定结论） | 分布为 async 6 / bundle 4 / rerender 2；"可自动判定" ≥ 10 条；每条标注所需事实键 |
| T-06b | 事实键冻结 | 把 12 条规则的 `predicates` 事实名固定，避免实现期改名 | Rust 核心 | 12-28 20:00 | `spec/facts-v0.md`（事实名 + 类型 + 抽取来源） | 与 T-06 一一对应；无重名、无 `TODO` 类型 |

**D2 — 契约冻结（12-28，20:00 前全部完成，之后只增字段不改语义）**

| ID | 任务 | 目标 | 负责人 | 截止 | 产出物 | 验收标准 |
|---|---|---|---|---|---|---|
| T-07 | YAML v1 契约 | 固定对外输出，支撑 golden 测试 | Rust 核心 | 12-28 20:00 | `spec/yaml-v1.schema.json` + `examples/{valid,invalid}/*.yaml` | valid 全通过、invalid 全被拒；键序与 §4.5 一致；文案字段英文 |
| T-08 | Rule IR 契约 | 固定规则中间表示 | 模型 | 12-28 20:00 | `spec/rule-ir.schema.json` + 9 条样例校验通过记录 | T-04 的 9 条全部通过；`conflicts` 字段可表达 §1.3 五组冲突 |
| T-09 | `.xfd` 头契约 | 让模型可校验、可追溯语料 | 模型 + 架构师 | 12-28 20:00 | `spec/xfd-header.md` | 能表达 `corpus/nodes/checksum/min_tool_version`；含拒绝加载的判据 |
| T-10 | NDJSON 协议 v1 | 固定 Python 代理与未来外部适配器协议 | 架构师 + Rust 核心 | 12-28 20:00 | `spec/agent-protocol.md` + 请求/响应样例各 2 组 | 覆盖 `budget/timeout/error/degraded` 四类消息；字段与 §4.2 一致 |
| T-11 | 契约评审与冻结公告 | 把"冻结"变成可引用的时点 | 架构师 | 12-29 10:00 | 冻结记录（4 份契约 + 变更规则） | 四份均标注 frozen 版本号；CR 流程在 §7.0.5 可查 |

**D3 — ADR 与模块边界（12-28）**

| ID | 任务 | 目标 | 负责人 | 截止 | 产出物 | 验收标准 |
|---|---|---|---|---|---|---|
| T-12 | ADR 校对 | 保证每条 ADR 可独立决策 | 架构师 | 12-28 22:00 | 附录 A 修订（ADR-001…012） | 每条含"决策 / 被否方案 / 否因"；无 TBD；被否方案不少于 1 个 |
| T-13 | 依赖方向检查表 | 让 §3.1 的三条硬规则可机器判定 | 架构师 + Rust 核心 | 12-28 22:00 | `spec/dep-rules.md`（3 条规则的判定方法） | 每条有"如何检查 / 违反时如何失败"；不依赖人工 review |

**D4 — CI、发布物资、门禁（12-29）**

| ID | 任务 | 目标 | 负责人 | 截止 | 产出物 | 验收标准 |
|---|---|---|---|---|---|---|
| T-14 | CI 阶段与负例规格 | 保证每个阶段都"能被证伪" | 构建发布 + 测试 | 12-29 18:00 | `spec/ci-stages.md`（P0–P5 + 每阶段 1 个故意失败用例） | 6 个阶段各有 1 个负例；负例的期望失败信息写明 |
| T-15 | 发布物资与模板 | 让 21:00 只需填内容不需设计 | 构建发布 | 12-29 18:00 | `spec/release-assets.md` + `RELEASE.template.md` | 覆盖 §6.4 的 7 类资产 + slim 命名；含 macOS 去隔离段与 SHA256 说明 |
| T-16 | 6 个 fixture 规格 | 给"12 条规则"一个可测的靶子 | 测试 | 12-29 18:00 | `tests/fixtures/spec/*.md`（输入形态 + 期望 findings + 判据） | 12 条规则全覆盖；含 1 个"零 findings"反例；每个 fixture ≤ 10 文件 |
| T-17 | QG1–QG7 门禁规格 | 把质量门变成可执行命令 | 测试 + 架构师 | 12-29 20:00 | `spec/quality-gates.md`（门 / 命令 / 判据 / 失败动作） | 7 门均有可直接复制的命令；失败动作与 §7.4 一致 |
| T-18 | 体积与启动断言规格 | 让 8 MB / 28 MB 与冷启动可测 | 构建发布 | 12-29 20:00 | `spec/budget-assertions.md` | 给出 UPX 后体积测量法与冷启动测法（≥5 次取中位）；含超限时的降级路径 |

**D5 — 发布日彩排（12-30，全链路，用占位产物，不写业务代码）**

| ID | 任务 | 目标 | 负责人 | 截止 | 产出物 | 验收标准 |
|---|---|---|---|---|---|---|
| T-19 | 彩排 runbook | 把 §7.3 时刻表变成可照着念的脚本 | 架构师 + 构建发布 | 12-30 08:00 | `spec/dress-rehearsal.md`（每步：执行人/命令/期望输出/失败分支） | 覆盖 07:30 预检 → 21:30 复验的每一步；每步都有失败分支去向 |
| T-20 | 建仓与分支保护演练 | 验证"仓库能开、保护能生效" | 构建发布 | 12-30 10:00 | 演练记录 + 分支保护截图 | 主分支受保护；PR 必须过 P0–P2（用占位 workflow 制造一次红） |
| T-21 | 出包链路演练 | 验证三平台能出文件、UPX 能跑、体积可测 | 构建发布 | 12-30 14:00 | 三平台占位产物 + `upx --test` 输出 + 体积读数 | 三平台均产出文件；UPX 测试通过；体积读数可写进断言；mac 产物 `codesign --verify` 通过 |
| T-22 | 发布与撤稿演练 | 验证"发得出、也撤得回" | 构建发布 + 产品经理 | 12-30 17:00 | Release 草稿 + 撤回记录 + 用时记录 | 草稿 → 公开 → 撤回全流程 ≤ 10 分钟；撤回后仓库状态干净 |
| T-23 | 彩排复盘 | 把问题变成 D6 可执行项 | 架构师 | 12-30 19:00 | `spec/dress-rehearsal-findings.md`（问题 / owner / 截止 / 影响门禁） | 每个问题有 owner 与截止；对 §7.3 时刻表的修改建议逐条列出 |

**D6 — 就绪与交接（12-31）**

| ID | 任务 | 目标 | 负责人 | 截止 | 产出物 | 验收标准 |
|---|---|---|---|---|---|---|
| T-24 | 预检项核验 | 让 07:30 不发现新问题 | 构建发布 | 12-31 12:00 | 预检 checklist 全绿证据（runner 配额 / UPX pin 版本 / 组织权限 / 镜像可达） | 每项有截图或命令输出；无"待确认" |
| T-25 | 值班表与交接单 | 让每个人知道 08:00 的第一个动作 | 产品经理 | 12-31 15:00 | 两班值班表（08:00–15:00 / 14:00–22:00）+ 交接 checklist | ≥5 人到岗；每班有明确 owner 对应 W1–W6；交接单含"当前门禁状态"字段 |
| T-26 | 开工门确认 | 正式放行 M0 | 架构师 + 产品经理 | 12-31 18:00 | M0 开工确认（签字）+ C1–C4 全绿清单 | C1（已签）C2（Q10）C3/C4（Q12）四项全绿；§7.2 范围表锁定；无 Q13+ |
| T-27 | 发布/降级/撤稿公告预案 | 让 21:00 的坏消息也有稿子 | 产品经理 | 12-31 18:00 | 三套公告模板（正常发布 / 降级 alpha / 撤稿） | 每套含对外措辞、技术说明、owner；降级模板明确"12 条规则、无 apply"表述 |

#### 7.0.4 依赖与协调项

**关键路径（串行链，任一延迟直接压缩当天窗口）**

```
T-03 ─► T-04 ─► T-05 ─┐
T-06 ─► T-06b ────────┼─► T-08 ─► T-11 ─► T-16 ─► T-17 ─► T-19 ─► T-22 ─► T-26
T-07 ─────────────────┼─► T-11
T-09/T-10 ────────────┘
```

| 依赖 | 说明 | 风险与对策 |
|---|---|---|
| T-03 → T-05 | 覆盖表必须能对回 manifest 计数 | 若计数不一致，先修 manifest 再继续，不允许"大概对" |
| T-06/T-06b → T-16 | fixture 依赖 12 条规则与事实键 | 规则集一旦变更需重做 fixture，故 T-06 冻结后不得再改条数 |
| T-07~T-10 → T-11 | 四份契约齐了才能冻结 | 任一份延迟，T-11 顺延并占用 D3 时间 |
| T-14~T-18 → T-19 | runbook 依赖 CI/门禁/断言规格 | 规格未定则彩排只能演"建仓+出包"，覆盖不到门禁 |
| T-15 → T-22 | 撤稿演练需要真实发布模板 | 模板缺失会导致 17:00 演练无法判定"发布物是否齐" |
| T-24 ← Q10 环境准备 | 预检依赖仓库/CI/权限已就绪 | 若 12-31 12:00 未全绿，须在 T-26 前升级给架构师 |

**跨角色接口（一次性交接，交接后各自并行）**

| 交接 | 从 → 到 | 内容 | 时点 |
|---|---|---|---|
| 规则集与事实键 | 模型 → Rust 核心 | `beta0-rules.md` + `facts-v0.md` | 12-28 20:00 |
| YAML 契约 | Rust 核心 → 测试 | schema + 正反例 | 12-28 20:00 |
| 门禁命令 | 测试 → 构建发布 | `quality-gates.md` | 12-29 20:00 |
| 彩排问题单 | 架构师 → 全员 | `dress-rehearsal-findings.md` | 12-30 19:00 |

**外部依赖（非团队可控）**

| 依赖 | owner | 状态 | 若缺失 |
|---|---|---|---|
| GitHub 组织 `xfast-tools` 与仓库创建权限 | 构建发布 | 待 T-20 验证 | 改用个人仓库起步，后续转移（需 PM 同意） |
| UPX pinned 版本可下载 | 构建发布 | 待 T-24 验证 | 关 UPX 换 strip，按 Q11 出未压缩包并记录 |
| runner 配额（Linux/Windows/macOS） | 构建发布 | 待 T-24 验证 | 降级为"双平台 + mac 本地构建" |
| Apple 账号 | — | **不需要**（Q4） | — |

#### 7.0.5 变更控制（CR）

文档已签字冻结，任何变更按以下规则处理，避免"当天才发现范围被悄悄改过"：

| 变更类型 | 审批 | 记录位置 |
|---|---|---|
| 契约字段增删（T-07~T-10 之后） | 架构师 + Rust 核心联署 | 契约文件头 `changelog` |
| §7.2 必交付项增删 | 用户 / 产品经理 + 架构师 | 本文档修订行 + 范围表版本号 |
| 规则集条数变化（12 → 8） | 架构师 + 模型 | `spec/beta0-rules.md` 版本号 |
| 门禁判据放宽 | **不允许**（仅允许降级到 `alpha.0`） | — |
| 开工时间变更 | 用户 | 本文档 §7.0.1 |

> 开工门之前**不写 `src/` 代码**（环境准备按 Q10 已批准）。这是纪律：单文件 + UPX + Nuitka + 决策树相互耦合，且现在只剩 13 小时实现窗口，任何返工都直接等于发布失败。

### 7.1 结论前置：这个日期意味着什么

| 维度 | 原计划（16 周） | `beta.0` 实际（13 小时） | 压缩 |
|---|---|---|---|
| 开发窗口 | 01-01 → 04-25 | 01-01 08:00 → 21:00 | ≈ 1:80 |
| 语言栈 | 5 栈全量 | **1 栈**（React/Next） | 1:5 |
| 规则条数 | 106 条 A 级 + 清单类 | **12 条 A 级** | ≈ 1:9 |
| 模型规模 | 18k 节点 + CART 校准 | **约 2k 节点**、仅阈值校准 | ≈ 1:9 |
| 自动改写 | 40 条模板 + 四道闸门 | **无**（只输出 patch 建议） | 0 |
| 打包 | 三平台 + UPX + 公证 + SBOM | 三平台 + UPX（Win/Linux）+ SBOM，**无公证** | 部分 |

**判定（先说结论，再给依据）：**

| 发布口径 | 可行性 | 说明 |
|---|---|---|
| 完整 v0.8 能力（5 栈 / 18k 节点 / apply+verify / pyagent / 公证） | **不可行** | 不是"赶一赶"的问题：单是 5 个 adapter 的事实抽取就要跨 5 套语法，与"当天从零仓库出包"相差一个数量级 |
| **Day-1 垂直切片（本方案）**：契约 + 单栈规则 + 小模型 + 三平台骨架 | **有条件可行** | 条件是 §7.6 的 4 项拍板与 §7.5 的 4 个前置条件同时满足 |
| 若前置条件不满足 | 降级为 `v0.8.0-alpha.0` | 同日发布、同一仓库，只承诺"契约可运行"，不承诺"beta" |

架构立场：**日期可以守，能力不能假装**。1 月 1 日必须交出一个真实可运行、契约完整、范围诚实公开的产物；把 12 条规则包装成"v0.8 全能力 beta"是唯一不可接受的结果。

### 7.2 发布口径：Day-1 垂直切片（`v0.8.0-beta.0`）

**必交付（21:00 前，缺一即不发）**

> 唯一例外：第 6 项的三平台若某平台产物失败，可按 §7.4 QG3 转为"矩阵发布"——失败平台不上架、RELEASE 显式标注，须 W6 批准。其余七项无例外。

| # | 交付项 | 判据 |
|---|---|---|
| 1 | 公开仓库 + 分支保护 + CI P0–P2 绿 | 主分支受保护，PR 必须过 P0/P1/P2 |
| 2 | `xfast` CLI：`analyze` / `licenses` / `--version` / `--format yaml\|json` | 退出码 0/1/2/3/4 全部有测试 |
| 3 | YAML v1 契约完整 | schema 校验通过 + 同输入两次运行逐字节相同 |
| 4 | 语料子集：**React 12 条 A 级规则**（`async-*` 6、`bundle-*` 4、`rerender-*` 2） | 每条有 `predicates` + `span` + `impact` + 语料出处 |
| 5 | 模型：Router + React Discriminator，**约 1.5–2k 节点** | `.xfd` v1 可加载，header 含语料 commit，`decision_path` 可输出 |
| 6 | 三平台产物（**slim 变体**）：Windows x86_64（UPX）、Linux x86_64（musl + UPX）、macOS arm64（ad-hoc 签名、未 UPX） | 各自在干净机上跑通 `analyze` 冒烟；mac 需按 §4.3 去掉隔离属性后能跑 |
| 7 | 合规物资：内嵌 NOTICE + `xfast licenses` | 输出 5 份 MIT 全文与上游 commit（slim 不含 CPython，PSF 段保留占位说明） |
| 8 | 发布物资：`SHA256SUMS`、SBOM、**未压缩 `.zip` 备用包**、`RELEASE.md`（含范围表、已知缺口、macOS 去隔离指引） | RELEASE 与本节逐条一致；Q11 三项不完美显式标注 |

**后置（进 beta.1 / beta.2，不砍）**

| 后置项 | 去哪 | 依赖 |
|---|---|---|
| `web` / `react-native` / `swiftui` / `python` 四栈适配 | beta.1 | — |
| 全量规则（106 条 A 级 + 110 SwiftUI bullet + 清单类）+ 18k 节点模型 + CART 校准 | beta.1 | 语料抽取覆盖表 |
| golden 24 例（首日只跑 6 例） | beta.1 | — |
| `apply` / `verify` / ledger / 四道闸门 | beta.2 | 契约稳定 |
| pyagent（Nuitka `--standalone` + 内置 CPython）与 standard 变体 | beta.2 | Q3 已定，待预研体积数据 |
| macOS Developer ID 签名 + 公证 | **不做（Q4）** | 已确认放弃；长期保留 ad-hoc + 文档指引 |
| Windows Authenticode | beta.1 | 证书采购 |
| 低端机实测基准 | beta.1 | — |

**当天砍掉（v0.8 内不再承诺或另立版本）**

| 砍掉项 | 原因 |
|---|---|
| 真实机低端机性能认证（仅保留 CI 内性能冒烟） | 元旦当天无法协调真机与长稳测试 |
| 首日多引擎 AV 验证 | 需要数天观察期，改为发布后跟进（R1） |
| 首日 `--format table`、彩色报告等非契约输出模式 | 非契约项，不影响"可判定"这一核心价值 |
| 12-31 之前任何 `src/` 代码 | 违反 M0 开工门纪律（环境准备另议，见 Q10） |

### 7.3 当天节奏：6 条并行工作流 + 逐时门禁

白天从零建仓，因此必须按"接口先冻、实现并行、打包兜底"组织，且**只允许 6 条流**，多了就是协调灾难。

| 流 | 负责角色 | 08:00–10:00 | 10:00–14:00 | 14:00–18:00 | 18:00–21:00 |
|---|---|---|---|---|---|
| W1 契约与输出 | 核心 | 4 份 schema + YAML 骨架 | `output` 渲染 + 确定性 | 排序/转义/退出码 | 冻结，只修 bug |
| W2 语料与模型 | 模型 | 12 条规则抽取 | `rule-src` → `.xfc` | Router+Discriminator 编译 | 模型冻结 |
| W3 适配与 CLI | 核心 | CLI 骨架 + 目录遍历 | React 事实抽取 | 12 条规则接线 | 只修 bug |
| W4 打包与 CI | 构建发布 | CI 骨架（P0–P2） | 三平台 build 出包 | UPX + 体积门 | 发布物资 |
| W5 测试与门禁 | 测试 | fixture 6 例 | golden 自动比对 | 离线/体积/合规门 | 回归确认 |
| W6 决策与文档 | 架构师 + TPM | 范围表冻结 | README/RELEASE 起草 | 已知缺口清单 | go/no-go |

逐时门禁（GMT+8，每个门都是硬门）：

| 时刻 | 门 | 判据 | 失败动作 |
|---|---|---|---|
| 07:30 | 预检 | runner 配额、签名/证书、GitHub 组织权限、镜像可达 | 缺项立即上报 W6，评估降级 |
| 08:00 | M0 开工 | 仓库建立、分支保护、§7.2 范围表全员确认 | 不启动 |
| 10:00 | **G0 契约冻结** | 4 份 schema 提交；此后**只增字段不改语义** | 冲突由架构师当场裁决，不辩论 |
| 12:00 | G1 冒烟 | `analyze` 能输出合法 YAML（即便 0 findings） | 缩到 skill 派发，砍规则条数 |
| 14:00 | **G2 规则与模型冻结** | 12 条命中 fixture；`.xfd` 可加载 | 降到 8 条，仍不达标转 alpha |
| 16:30 | G3 三平台出包 | 三平台可执行、能跑冒烟 | 失败平台单独不上架（矩阵化发布） |
| 18:00 | **G4 打包冻结** | UPX 通过 + 体积门 + 离线门 + golden 6 例 | 先砍模型/规则子集（不砍契约）；仍超标则关 UPX 换 strip + 出未压缩 zip（须 W6 批准） |
| 19:30 | G5 合规物资 | NOTICE/SBOM/SHA256/RELEASE 齐备 | 缺一项即不发 |
| 20:30 | **G6 go/no-go** | 七道质量门全绿（§7.4） | 改发 `v0.8.0-alpha.0` |
| 21:00 | 发布 | 仓库转公开 + Release + 三产物 | 30 分钟内做下载复验 |
| 21:30 | 发布后复验 | 从 Release 下载三产物，干净机跑通 | 撤 Release（5 分钟内可撤） |

### 7.4 当日质量门禁（不因赶工而降级）

| 门 | 判据 | 不通过 |
|---|---|---|
| QG1 契约 | schema 校验通过；同输入两次运行逐字节相同 | 不发 |
| QG2 规则 | 12 条规则在 6 个 fixture 上 recall ≥ 0.90 / precision ≥ 0.95（样本小，允许逐条人工复核） | 降条数；再不行转 alpha |
| QG3 产物 | 三平台各自跑通 `analyze fixtures/react-mini` | 该平台不上架，其余照发 |
| QG4 离线 | Linux `unshare -n` 下跑通全流程 | 不发（离线是核心承诺） |
| QG5 体积 | **beta.0 只发 slim：≤ 8 MB**（standard 的 28 MB 门禁从 beta.2 起生效） | 砍模型/规则子集，不砍契约 |
| QG6 合规 | `xfast licenses` 输出 5 份 MIT 全文 + NOTICE 内嵌（beta.0 无 CPython，PSF 段注明"standard 变体起生效"） | 不发 |
| QG7 诚实 | `RELEASE.md` 范围表与 §7.2 逐条一致，缺口显式列出 | 不发 |

**唯一降级路径**（QG3 的"矩阵发布"除外）：21:00 前任一硬门失败且无法在 30 分钟内修复 → 发 `v0.8.0-alpha.0`（同日、同仓库），Release 标题写 "contract + skeleton preview"，明确"规则集 12 条、无 apply/verify"。**允许不达标能力，不允许不诚实标注。**

### 7.5 可行性评估与当日特有风险

**判定：有条件可行**。四个前置条件 C1–C4 **已全部关闭**（C1 于 2026-12-27 签字，C2 由 Q10、C3/C4 由 Q12 关闭），当前风险转为**执行风险**：D0–D6 的 28 项任务（§7.0.3）是否按期完成，尤其 T-11 契约冻结与 T-19 彩排。

| # | 前置条件 | 现状 | 缺了会怎样 |
|---|---|---|---|
| C1 | 设计 v1.0 在 12-31 前签字（D0–D6 完成） | **已满足（2026-12-27 六方签字，见 §7.0.1）** | — |
| C2 | 允许 12-31 前完成**非 `src/`** 环境准备（建私有仓库、CI 空跑、runner 配额、组织权限） | **已满足（Q10 批准）** | — |
| C3 | ≥ 5 人当天并行（W1–W5），架构师 + TPM 专职协调 | **已满足（Q12）** | — |
| C4 | 20:30 有唯一 go/no-go 决策人 | **已满足（Q12：架构师为唯一签发人，TPM 副署并负责升级）** | — |

当日特有风险（叠加于 §8.1）：

| # | 风险 | 影响 | 缓解 |
|---|---|---|---|
| RD1 | CI 从零引导（冷缓存、macOS runner 排队、UPX 版本） | 高 | 预检 07:30 拉镜像；UPX pin 版本；macOS 提前占队列 |
| RD2 | 5 人首日改同一仓库，冲突频繁 | 高 | 目录 ownership（W1 `output/`、W2 `model/`、W3 `adapter/react/`）；10:00 后禁改契约；只走 PR |
| RD3 | macOS 无签名/无公证，用户首次运行被拦 | 中高（必然发生，但可控） | Q4 已确认为既定策略：产物仅 ad-hoc 签名；README/RELEASE 固化 `xattr -d` 与右键打开；QG3 增加 `codesign --verify` |
| RD4 | UPX 首日引发 AV 误报，用户装不上 | 中高 | 同时发未压缩 `.zip` 作为备用下载；RELEASE 说明 |
| RD5 | 元旦人力与长时值守 | 中 | 分两班（08:00–15:00 / 14:00–22:00），交接走 checklist |
| RD6 | 公开仓库首日被当成"全能力发布" | 中高 | README 顶部 scope 表 + `--version` 打印 `capacity: contract-preview` |
| RD7 | 12 条规则 + 2k 节点的"模型"被质疑名不副实 | 中 | 明确 beta.0 只验契约与管线，不宣称模型能力；模型能力在 beta.1 交付 |

### 7.6 已拍板的当日取舍（Q9–Q12 结论）

| # | 取舍 | 结论 | 对 Day-1 的影响 |
|---|---|---|---|
| Q9 | 日期 vs 范围 | **接受垂直切片 `beta.0`**（守日期、缩范围） | 12 条 React 规则 + 2k 节点 + 仅输出 patch 建议；其余进 beta.1/beta.2 |
| Q10 | 12-31 前非 `src/` 环境准备 | **允许** | 建仓、分支保护、CI 空跑、runner 配额、组织权限可在开工前就绪 → 当天 13 小时全部用于实现与出包 |
| Q11 | 首发不完美清单 | **接受**：macOS 未签名、双产物（UPX + 未压缩 zip）、无 Linux aarch64 | 发布清单强制包含 `*.zip` 备用包与 macOS 去隔离说明；矩阵缩为 win-x64 / linux-x64 / mac-arm64 |
| Q12 | 人力与签发权 | **≥5 人待命；架构师为唯一 go/no-go 签发人**，TPM 副署并负责升级 | 20:30 G6 由架构师一人拍板，不采取"投票" |

补充约束（由 Q3/Q4 传导到当日）：

| 传导项 | 当日影响 |
|---|---|
| Q3（内置 CPython） | `beta.0` **不含 pyagent**，只发 slim（≤ 8 MB）；体积与 AV 风险不压在首发 |
| Q4（不签名不公证） | macOS 产物仅 ad-hoc 签名；发布物资必须含去隔离说明；`codesign --verify` 作为 QG3 的一部分 |
| Q6（组织/仓库/许可） | 公开地址固定为 `github.com/xfast-tools/xfast`；许可证 Apache-2.0；notices 需含 5 MIT |
| Q7（dry-run 默认） | `beta.0` 不实现 `apply`，只输出 `patch.safe` 建议，天然符合该策略 |
| Q8（季度合并语料） | `beta.0` 锁定 performance-experts 1.0.3 commit，不在当天更新语料 |

### 7.7 01-01 之后的版本线

```
2027-01-01  v0.8.0-beta.0  slim：契约 + React 12 条 + 2k 节点 + 三平台骨架   ← 本方案
      ↓
     beta.1   5 栈静态全量 + 106 条 A 级 + 18k 节点 + golden 24（仍 slim）
      ↓
     beta.2   apply / verify / ledger / 四道闸门 + pyagent（首次发 standard 变体）
      ↓
     v0.8.0   §2.3 全部验收指标达标，正式版
```

beta.1 之后的具体日期**不在本次确认范围内**（Q2 只锁定 beta 发布日期）。建议在 beta.0 发布后 1 周内，依据首周 issue 与语料覆盖进度重新排期，避免再次出现"日期先行、范围补丁"。

---

## 8. 风险与待确认

### 8.1 风险登记

| # | 风险 | 影响 | 概率 | 缓解 |
|---|---|---|---|---|
| R1 | UPX + 内嵌解释器被 AV 误报 | 高（用户装不上） | 高（Q3 后上升） | Authenticode 签名；**每版同时发未压缩 `.zip`**；默认引导用户用 slim；发布后跟踪 VirusTotal 多引擎结果 |
| R2 | macOS 无签名导致 Gatekeeper 拦截、arm64 无法执行 | 高 | **必然发生（Q4 已确认不做签名）** | 保留链接器 ad-hoc 签名（否则 arm64 直接 `killed: 9`）；README/RELEASE 固化 `xattr -d` 与右键打开两条路径；`codesign --verify` 进 QG3；文档声明自行核对 SHA256SUMS |
| R3 | 40–60% 的语料是散文，无法自动判定，用户预期落差 | 中 | 高 | YAML 里显式 `severity` + `advisory` 标记；文档写清"A 级 100 条可判定"；不夸大覆盖率 |
| R4 | 决策树在 fixture 上过拟合，真实仓库 precision 崩 | 高 | 中 | 专家先验保底；Wilson 下界剪枝；真实仓库 dogfooding 集；保留"保守模式"（只报 CRITICAL/HIGH） |
| R5 | 自动改写破坏语义（如删掉有副作用的 await） | 高 | 中 | G1 AST 白名单 + G2 测试 + 模板化（禁止自由生成）；`--write` 默认关闭 |
| R6 | 样本量不足导致"模型"叙事被质疑 | 中 | 高 | 对外表述为"专家规则编译 + 统计校准"（§5.6）；用可解释的决策路径证明价值 |
| R7 | 三平台 CI 不稳定（尤其 Windows 上的 UPX 与 AV 扫描） | 中 | 中 | 固定 runner 镜像版本；UPX 用 pinned release；失败重试上限 1 次 |
| R8 | 规则与需求错位（例如 Next.js 版本差异导致规则失效） | 中 | 中 | 规则带 `applies_to` 版本区间；模型事实含 `repo.build.next_version`；不匹配则不触发 |
| R9 | 许可证/再分发被忽略 | 中 | 低 | §6.4 落地；`xfast licenses`；CI 检查 NOTICE 存在性 |
| R10 | 开工门被"赶进度"提前突破 | 中 | 中 | 评审签字制；设计 v1.0 未签则 M0 不启动 |
| R11 | 单日交付范围失控（越做越想要，"反正再改一下就能有"） | 高 | 高 | §7.2 范围表在 08:00 全员确认；10:00 后任何新增需求一律进 beta.1 清单；20:30 go/no-go 只认门禁不认情面 |
| R12 | 公开仓库首日质量事故（崩溃/坏包/误导性宣称） | 高 | 中 | 发布前 30 分钟下载复验；`RELEASE.md` 范围表；5 分钟内可撤 Release；README 顶部写 scope |
| R13 | 内嵌 CPython 运行时（Q3）带来的体积与杀软误报 | 高 | 高 | 双变体（默认 slim 可用）；未压缩 zip 备用包；Authenticode；把"内嵌解释器"写进 README 的已知特征说明，降低用户误判为病毒的概率 |
| R14 | 许可证合规遗漏（Q3 新增 PSF 义务） | 中 | 中 | `notices` 增 PSF 全文；QG6 断言 6 份声明齐全；`cargo-deny` 白名单含 PSF-2.0 |

### 8.2 待确认问题（需产品 / 上级 Agent 回复）

**已确认**

| # | 问题 | 结论（用户确认） | 对设计的影响 |
|---|---|---|---|
| Q1 | "根据文章内容自动优化程序"里的"文章"指什么？ | **指 ZIP 内的文档**——`performance-experts-1.0.3.zip` 中的 7 个 `SKILL.md` 与 `references/` 文档；**不是**被优化程序的源码，**也不是**外部技术文章（2026-12-27 确认） | 语料为封闭集合，抽取器按这 7 份文档定制（5.5 四通道）；文章只在**构建期**进入模型，运行期不摄取任何外部文档；`model.xfd` header 绑定语料 commit；§2.2 Out 增补"运行时摄取外部文章" |
| Q2 | v0.8.0-beta 的**发布日期** | **2027-01-01，与 M0 开发启动同一天**（2026-12-27 确认） | 原 16 周 M1–M5 压缩为 0 天：§7 整章重写为"当天发布节奏"；发布口径降为 **Day-1 垂直切片 `beta.0`**（React 12 条 + 2k 节点 + 三平台骨架），其余进 beta.1/beta.2；新增当日七道门禁、降级到 `alpha.0` 的唯一路径 |
| Q3 | Python 运行时是否必须内置？ | **内置，且采用 Nuitka `--standalone`**：因为 Nuitka 编译产物仍依赖 libpython + 标准库，要满足"用户无需依赖即可安装"，必须由我们把 CPython 运行时一起打包；形态为独立子进程 + NDJSON，可降级 | §4.2 重写（含"用 Nuitka ≠ 去掉运行时"的澄清与成本记账）；体积预算 standard ≤ 28 MB、slim ≤ 8 MB；新增 D9 双变体、R13/R14；`beta.0/beta.1` 仅发 slim，`beta.2` 起发 standard；notices 增加 PSF |
| Q4 | macOS 是否接受签名与公证？ | **不做 Developer ID 签名、不做公证**；只保留链接器自动的 ad-hoc 签名（arm64 上无签名无法执行） | §4.3 新增签名三层区分表与用户侧去隔离说明；§6.4 发布物资固化 `xattr -d` 指引；风险 R2 概率升为"必然"，缓解改为文档 + ad-hoc 校验；取消 Apple 账号与 $99 成本 |
| Q5 | 是否允许 opt-in 数据回流？ | **采用我的建议**：`xfast feedback export` 生成离线文件，默认关闭、无自动上报、格式公开可先审后交（用户授权架构师判断） | §5.6 数据回流段落改写；§2.2 Out 明确"默认无遥测"，仅是显式导出 |
| Q6 | GitHub 组织/仓库/许可证 | **`github.com/xfast-tools/xfast`**，自有代码 **Apache-2.0**，内置语料保留 MIT 声明 | §6.4 资产表与许可策略落定 |
| Q7 | `apply` 是否直接改代码 | **默认 dry-run 只输出 patch；`--write` 才落盘，且必须同时给 `--revert-on-fail`，否则拒绝（退出码 2）** | §2.2 In、§5.8 四道闸门后新增写入策略段；beta.0 不实现 `apply`，只输出建议 |
| Q8 | 语料更新节奏 | **锁 commit，按季度合并上游；规则/模型变更走独立 release note** | §5.9 增补；§7.6 传导确认"beta.0 当天不更新语料" |
| Q9 | 日期 vs 范围 | **接受垂直切片 `beta.0`** | §7.1/§7.2 生效；若 C1 未满足则退 `alpha.0` |
| Q10 | 12-31 前非 `src/` 环境准备 | **允许**（建仓、分支保护、CI 空跑、runner 配额、组织权限） | §7.5 C2 已满足；§7.0 D6 环境就绪合法化 |
| Q11 | 首发不完美清单 | **接受**：macOS 未签名、双产物（UPX + 未压缩 zip）、无 Linux aarch64 | §6.4 资产清单、§7.2 必交付、§7.5 RD3/RD4 生效 |
| Q12 | 人力与签发权 | **≥5 人待命；架构师为唯一 go/no-go 签发人**，TPM 副署并负责升级 | §7.3 W6 角色、§7.5 C4 落定 |

**待确认**

无。Q1–Q12 全部关闭；新出现的问题按 Q13 起编号登记。

### 8.3 建议的下一步

1. **立即（本阶段）**：把 §1 的盘点落成 `rule-src/` 的 9 条样例规则（§5.5 四通道各取 2–3 条），验证"ZIP 文档 → Rule IR"这条路真的走得通——这是整个项目最大的技术不确定性，越早证伪越好。
2. **抽取覆盖率清单**：按语料逐文件登记（70/36/110/22/59/20），明确每条进入 `rule-src/` 还是 `advisory/`；这张表就是 5.8 的 CI 门禁依据。
3. **契约先行**：把 4 份 schema（Rule IR / `.xfd` 头 / YAML v1 / NDJSON）写成带正反例的文档，任何实现讨论都以它为准——这也是当天 G0 门（10:00 冻结）的输入。
4. **Nuitka 打包预研（Q3 落地）**：在 beta.2 之前，先量一次三平台 `--standalone` 产物的真实体积（是否落在 12–18 MB）、首次解包耗时、以及 AV 误报样本；这份数据决定 standard 变体是否真能守住 28 MB。
5. **12-31 前完成环境准备**（Q10 已批准）：私有仓库、分支保护、CI 空跑负例、runner 配额、组织权限。**不含任何 `src/` 代码**，不破坏 M0 开工门纪律。
6. **演练一次"发布日"**：用 12-30 的空仓库按 §7.3 的时刻表走一遍不写代码的流程彩排（建仓→出包→复验），提前暴露 CI 与权限问题。
7. **准备 macOS 用户指引**（Q4 落地）：`xattr -d com.apple.quarantine`、右键打开、`codesign --verify` 三条命令要进 README 与 RELEASE 模板。
8. **拿基线**：在三台真实低端机（2C4G）上测一次"纯文件扫描"的下限耗时，校准 §5.7 的预算（beta.0 用不到，但 beta.1 需要）。

---

## 附录 A：ADR 清单（v0.8 设计期）

| ADR | 标题 | 决策 | 被否方案 |
|---|---|---|---|
| ADR-001 | 运行时语言边界 | 主进程纯 Rust；Python 以独立子进程 + 内置 CPython（Nuitka standalone）形式提供，可降级 | 进程内嵌解释器（GIL/崩溃连带）、onefile 外壳（每次 8–15 s 自解包） |
| ADR-002 | 决策树分层 | Router / Discriminator / Policy 三层 | 单棵巨树（不可维护）、纯规则引擎（无优先级学习） |
| ADR-003 | 模型交付形式 | 预编译 `.xfd` 内嵌，CI 校验可复现 | 运行时解析 YAML 规则（慢、体积大） |
| ADR-004 | 插件机制 | 外部进程 + NDJSON | cdylib（ABI 脆弱）、wasm（体积超预算） |
| ADR-005 | UPX 范围 | Windows/Linux，macOS 例外 | 全平台 UPX（破坏签名） |
| ADR-006 | 输出协议 | YAML v1，确定性、单语言英文 | JSON 默认（可读性差）、多语言输出（破坏"统一单语言"要求） |
| ADR-007 | 自动改写边界 | 模板化 + 四道闸门，默认 dry-run | 自由生成改写（不可验证） |
| ADR-008 | 训练策略 | 专家先验 + CART 校准 | 端到端学习（样本不足） |
| ADR-009 | 语料边界（Q1 结论） | 唯一语料源 = ZIP 内 7 份 `SKILL.md` + `references/`；构建期抽取，运行期不摄取外部文档 | 运行时摄取外部文章（无版本锁定、不可验证）、通用 markdown 理解 |
| ADR-010 | Python 运行时形态（Q3 结论） | Nuitka `--standalone`，内置 libpython + 标准库，单 blob + 哈希解包 + 子进程；接受 12–18 MB/平台与 AV 风险 | 不带运行时（无法真实测量）、`--onefile` 外壳（启动过慢）、`cdylib`（ABI/GIL） |
| ADR-011 | macOS 分发策略（Q4 结论） | 只保留 ad-hoc 签名，不做 Developer ID、不公证；UPX 禁用；文档固化去隔离步骤 | Developer ID + 公证（需 $99/年账号）、全平台 UPX（摧毁 ad-hoc 签名导致 arm64 不可执行） |
| ADR-012 | 写入策略（Q7 结论） | `apply` 默认 dry-run；`--write` 必须配 `--revert-on-fail`，否则拒绝执行 | 默认落盘（不可逆风险）、只出 patch 不支持写入（失去闭环价值） |

## 附录 B：Rule IR 字段（草案）

```yaml
id: react.async.parallel
version: 1.0.0
source:
  skill: vercel-react-best-practices
  file: rules/async-parallel.md
  upstream_commit: 7c180d9044c9ae2b442b567aad4e42a28dd5ed62
applies_to: { stack: [react, next], min_version: null }
impact: CRITICAL            # CRITICAL|HIGH|MEDIUM|LOW
impact_weight: 0.9
predicates:                 # 全部为真才触发
  - fact: js.await.sequence_independent
  - fact: js.async.call_count >= 2
guards:                     # 任一为真则不触发
  - fact: js.await.has_dependency
payload:
  title: "Promise.all() for Independent Operations"
  message_key: react.async.parallel.msg
  patch_template: ts.await.join_to_promise_all   # null 表示仅建议
  patch_safe: true
verify:
  metric: js.sequential_await_depth
  direction: decrease
  min_delta: 1
conflicts:
  - id: react.rerender.memo
    policy: prefer_higher_impact
```

## 附录 C：术语

| 术语 | 含义 |
|---|---|
| Fact | 从源码/仓库抽取出的一条可判定事实（布尔/数值/枚举） |
| Hit | 模型判定"某规则在某位置被违反"的结果 |
| Rule IR | 规则的结构化中间表示（`rule-src/*.rule.yaml`） |
| `.xfc` | Rule IR 的编译产物 |
| `.xfd` | Xfast Decision forest 二进制模型 |
| Router / Discriminator / Policy | 决策森林的三层（栈归属 / 违规判定 / 优先级策略） |
| Gate（G1–G4） | 自动改写的四道安全闸门 |
| Ledger | `.xfast/ledger.yaml`，记录每次尝试（含被回退的） |
| Capability degradation | 运行环境受限时的显式降级声明（如 `measurement: degraded`） |
| ad-hoc 签名 | 无需证书的本地代码签名（`codesign -s -`）；Apple Silicon 上二进制必须有签名（哪怕 ad-hoc）才能执行，但它不代表开发者身份，也无法通过公证 |
| slim / standard | 两个分发变体：slim 不含 pyagent（≤ 8 MB）；standard 内嵌 CPython（≤ 28 MB） |

---

*本文档为设计阶段起点（v0.1），评审通过后升为 v1.0 作为 M0 开工门的输入。设计阶段不产出实现代码。*
