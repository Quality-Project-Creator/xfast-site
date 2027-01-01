# T-13 依赖方向检查表（3 条硬规则的机检方法）

| 项 | 值 |
|---|---|
| 任务 | T-13 依赖方向检查表（任务板 D3） |
| 负责人 | 架构师 + Rust 核心（联署） |
| 截止 | 2026-12-28 22:00（GMT+8） |
| 交付时刻 | 2026-12-27 15:35（预制，早于截止） |
| 状态 | **规格完成；联署待 Rust 核心（12-28 22:00），接线在 M0 08:00 后首个小时** |
| 验收对照 | 每条规则有"如何检查 / 违反时如何失败"；**不依赖人工 review** —— 见 §2 与 §3 |
| 基线 | 设计文档 §3.1 三条硬规则（第 199–203 行）、§3.2 crate 表 |

---

## 1. 规则定义（与基线逐字对齐）

| ID | 基线原文（§3.1） | 机检判据（本表定义） |
|---|---|---|
| **DR-1** | "`xfast-model` 不依赖任何 IO crate —— 保证可单元测试、可在 32 位/受限环境编译、无隐藏分配。" | (a) `xfast-model` 的 **normal + build** 依赖中，workspace 外 crate 数 = **0**，workspace 内仅允许 `xfast-facts`；(b) `xfast-model/src/**`（除 `src/tests/`）不得出现文件/网络/进程/环境/时钟/随机 API |
| **DR-2** | "Adapter 不依赖 `xfast-core` —— 只实现 trait，由 core 注入上下文，杜绝适配器之间互相调用。" | 对每个 `xfast-adapter-*`：依赖集合 ∩ {`xfast-core`} = ∅，且 ∩ {其它 `xfast-adapter-*`} = ∅；workspace 内只允许 `xfast-facts` 与 `xfast-api`（CR-002） |
| **DR-3** | "`xfast-output` 不依赖 `xfast-model` —— 渲染层只认 `Finding`/`Report` 结构体，保证 YAML 契约不被模型内部结构污染。" | `xfast-output` 依赖集合 ∩ {`xfast-model`, `xfast-corpus`, `xfast-core`, `xfast-facts`, `xfast-adapter-*`} = ∅；workspace 内只允许 `xfast-api` |

**三条规则的共同性质**：判据都是"依赖边集合与禁止集合的交集为空"，输入是 `cargo metadata` 的确定性 JSON 与源码文本，**不含任何"请评审确认"环节**。

---

## 2. 如何检查（可直接复制，两条实现路径）

### 2.1 路径 A：`cargo metadata` + `jq`（无新代码，M0 当天即可用）

```bash
cd <repo>
cargo metadata --no-deps --format-version 1 --locked > /tmp/meta.json

# DR-1(a)：xfast-model 不得有外部依赖（normal + build）
jq -e '[.packages[] | select(.name=="xfast-model") | .dependencies[]
        | select((.kind // "normal") != "dev")
        | select(.name | startswith("xfast-") | not)] | length == 0' /tmp/meta.json

# DR-1(a)：xfast-model 的 workspace 内依赖只能是 xfast-facts
jq -e '[.packages[] | select(.name=="xfast-model") | .dependencies[]
        | select((.kind // "normal") != "dev")
        | select(.name != "xfast-facts")] | length == 0' /tmp/meta.json

# DR-2：adapter 不得依赖 core，也不得互相依赖
jq -e '[.packages[] | select(.name | startswith("xfast-adapter-")) as $p
        | $p.dependencies[]
        | select(.kind != "dev")
        | select(.name == "xfast-core"
                 or ((.name | startswith("xfast-adapter-")) and .name != $p.name))]
       | length == 0' /tmp/meta.json

# DR-3：output 不得依赖 model/corpus/core/facts/adapter
jq -e '[.packages[] | select(.name=="xfast-output") | .dependencies[]
        | select(.kind != "dev")
        | select(.name == "xfast-model" or .name == "xfast-corpus"
                 or .name == "xfast-core"  or .name == "xfast-facts"
                 or (.name | startswith("xfast-adapter-")))]
       | length == 0' /tmp/meta.json
```

> `--no-deps` 只展开 workspace 成员的**声明依赖**（含 `path` 指向的成员），足以判定上述三条规则；跨 crate 的传递外部依赖由 P0 的 `cargo-deny`/`cargo tree` 兜底（见 §2.3）。

### 2.2 路径 B：`cargo xtask dep-check`（权威实现，进 P0）

```rust
// xfast-xtask/src/dep_check.rs —— 规格级实现（M0 08:00 后由 W1 落库，签名不得变更）
use std::process::Command;

#[derive(Debug)]
struct Violation { rule: &'static str, from: String, to: String, kind: String }

fn metadata() -> serde_json::Value {
    let out = Command::new("cargo")
        .args(["metadata", "--no-deps", "--format-version", "1", "--locked"])
        .output().expect("cargo metadata 失败");
    assert!(out.status.success(), "cargo metadata 非零退出：契约检查不成立即视为失败");
    serde_json::from_slice(&out.stdout).expect("metadata JSON 解析失败")
}

fn main() -> std::process::ExitCode {
    let meta = metadata();
    let pkgs = meta["packages"].as_array().expect("packages 缺失");
    let mut v = Vec::new();

    for p in pkgs {
        let name = p["name"].as_str().unwrap();
        for d in p["dependencies"].as_array().unwrap() {
            let dep = d["name"].as_str().unwrap();
            let kind = d["kind"].as_str().unwrap_or("normal");
            if kind == "dev" { continue; }              // dev-dependencies 规则见 §4
            let internal = dep.starts_with("xfast-");

            if name == "xfast-model" {
                if !internal || dep != "xfast-facts" {
                    v.push(Violation{rule:"DR-1", from:name.into(), to:dep.into(), kind:kind.into()});
                }
            }
            if name.starts_with("xfast-adapter-") {
                let sibling = dep.starts_with("xfast-adapter-") && dep != name;
                let banned = dep == "xfast-core" || sibling
                    || (internal && dep != "xfast-facts" && dep != "xfast-api");
                if banned { v.push(Violation{rule:"DR-2", from:name.into(), to:dep.into(), kind:kind.into()}); }
            }
            if name == "xfast-output" {
                let banned = matches!(dep, "xfast-model"|"xfast-corpus"|"xfast-core"|"xfast-facts")
                    || dep.starts_with("xfast-adapter-");
                if banned { v.push(Violation{rule:"DR-3", from:name.into(), to:dep.into(), kind:kind.into()}); }
            }
        }
    }

    // DR-1(b)：源码级 API 禁令（xfast-model/src 除 src/tests/ 外）
    let rg = Command::new("rg")
        .args(["-n", "--glob", "!src/tests/**", "--glob", "!**/tests/**",
               "-e", r"std::(fs|io|net|process|env|thread)|SystemTime|File::|TcpStream|UdpSocket|Command::new",
               "xfast-model/src"])
        .output().expect("rg 不可用：依赖检查不得静默跳过");
    if rg.status.code() == Some(0) {
        for line in String::from_utf8_lossy(&rg.stdout).lines() {
            eprintln!("DR-1 VIOLATION(source): {line}");
        }
        v.push(Violation{rule:"DR-1", from:"xfast-model/src".into(), to:"io-api".into(), kind:"source".into()});
    } else if rg.status.code() != Some(1) {
        eprintln!("dep-check: rg 执行异常（退出码 {:?}），视为检查失败", rg.status.code());
        return std::process::ExitCode::from(2);
    }

    if v.is_empty() { println!("dep-check: 0 violations"); return std::process::ExitCode::SUCCESS; }
    for x in &v {
        let (ref_, fix) = match x.rule {
            "DR-1" => ("design §3.1-1（xfast-model 不得依赖 IO crate）", "把 IO 下沉到 xfast-core；确实需要则提 CR（架构师 + Rust 核心）"),
            "DR-2" => ("design §3.1-2（Adapter 不依赖 xfast-core，禁止互相调用）", "通过 xfast-api 的 trait 注入上下文；删除该依赖"),
            _      => ("design §3.1-3（xfast-output 不依赖 xfast-model）", "只经由 xfast-api 的 Finding/Report DTO 取值"),
        };
        eprintln!("{} VIOLATION: edge {} -> {} ({})\n  rule: {}\n  fix: {}", x.rule, x.from, x.to, x.kind, ref_, fix);
    }
    eprintln!("dep-check: {} violation(s) —— P0 阻塞，PR 不可合", v.len());
    std::process::ExitCode::from(1)
}
```

**退出码冻结**：`0` = 无违规；`1` = 有违规；`2` = 检查本身无法执行（`cargo metadata` 失败、`rg` 缺失等）。**`2` 必须视为失败**，禁止"工具坏了就算过"。

### 2.3 兜底层（传递依赖，防"间接引入 IO"）

```bash
cargo tree -e normal -p xfast-model --offline \
  | grep -E ' (tokio|mio|reqwest|hyper|walkdir|ignore|memmap2|tempfile|notify|libc|windows-sys|nix) ' \
  && { echo "DR-1 VIOLATION(transitive): xfast-model 传递依赖出现 IO/OS crate"; exit 1; } || echo "DR-1 transitive: ok"
```

> 仅在 P0 有 Cargo 缓存（`~/.cargo`）时可用；无缓存环境（首日冷启动）以路径 A/B 为准，`cargo tree` 在 12:00 后补跑一次。

---

## 3. 违反时如何失败

| 触发 | 失败点 | 用户可见结果 | 阻断强度 |
|---|---|---|---|
| DR-1/2/3 直接边违规 | P0 静态阶段 `cargo xtask dep-check` 退出 1 | PR check "P0 static" 红；stderr 打印 `DR-x VIOLATION: edge A -> B` + 基线条款 + 修法 | **不可合**（`main` 保护要求 P0–P4 绿 + 1 reviewer） |
| DR-1(b) 源码出现 `std::fs` 等 | 同上 | `DR-1 VIOLATION(source): xfast-model/src/lib.rs:42:...` | 不可合 |
| 检查工具无法执行 | 退出 2 | `dep-check: rg 不可用：依赖检查不得静默跳过` | 不可合（失败即红，不留"跳过"绿） |
| 传递依赖出现 IO crate | §2.3 兜底步骤 | `DR-1 VIOLATION(transitive)` | 不可合 |
| 修改允许名单 | 见 §4.3 | CODEOWNERS 强制架构师 + 核心 review | 不可合（未联署） |

**失败信息的强制三种成分**：规则 ID、违规边（from → to）、基线条款 + 修法。禁止只输出"检查失败"。

**不允许的逃逸方式**（评审时直接驳回）：把违规依赖挪进 `dev-dependencies` 绕 DR-1；用 `[patch]`/`[replace]` 改变来源；把 adapter 逻辑塞进 `xfast-core` 反向实现"调用"；在 CI 上对该 step 加 `continue-on-error`。

---

## 4. 边界规定（避免规则不可执行）

### 4.1 `dev-dependencies` 的判定

| crate | dev-deps 策略 | 理由 |
|---|---|---|
| `xfast-model` | **同样禁止外部 IO crate**；单元测试必须是纯内存（内联 `#[cfg(test)]` 或 `src/tests/`） | 基线要求"保证可单元测试"；若测试依赖文件系统，就等于模型不可在受限环境验证。需要真实文件输入的测试放 `xfast-core/tests/`（集成层） |
| `xfast-adapter-*` | 允许（parser 测试需要 fixture 读取），但必须 ⊆ 已登记允许名单 | 解析器测试必须能吃真实源码文件 |
| `xfast-output` | 允许 `insta` 类断言库 | golden 比对需要 |
| `xfast-core` | 不限（编排层本就允许 IO） | — |

### 4.2 允许名单（闭合集，新增需 CR）

| crate | 允许的外部依赖 |
|---|---|
| `xfast-model` | 无 |
| `xfast-facts` | 无（若确需 `bitflags`/`smallvec` 须登记） |
| `xfast-api`（CR-002） | `serde`（derive 可选） |
| `xfast-corpus` | `serde`, `serde_json`, 规则编译相关（登记制） |
| `xfast-adapter-react` | `swc_ecma_parser` 或 `oxc_parser`（**M0 08:00 由 W3 二选一并登记**）、`serde` |
| `xfast-output` | `serde`, YAML 序列化库（登记制；不得用会改变键序的实现） |
| `xfast-patch` / `xfast-verify` | 登记制（`similar`, `tempfile` 等） |

> 允许名单落地为 `spec/dep-rules.allowlist.toml`（M0 落库），由 CODEOWNERS 保护；**修改该文件视同契约变更**（架构师 + Rust 核心联署）。

### 4.3 反向依赖的正确形态（为什么不能"让 adapter 依赖 core"）

core → adapter 是**允许且必需**的（core 静态注册并驱动 adapter）。adapter → core 才是禁止的。两者只能单向存在，判定上等价于"`xfast-core` 的入边来自 adapter = 违规"。

---

## 5. 与其他基线条款的冲突裁定（CR-002）

### 5.1 发现的缺口

§3.3 的 `Adapter` trait 需要 `RepoIndex`、`SourceFile`、`FactSink`、`PatchCtx`、`PatchSpec`、`Fs`、`VerifyPlan`、`MetricSample` 八种类型；§3.1 硬规则 3 又要求 `xfast-output` 只认 `Finding`/`Report`。**基线未指定这两个"接口箱"的宿主 crate**，导致：

- trait 若定义在 `xfast-core` → adapter 必须 `use xfast_core::Adapter` → **直接违反 DR-2**（硬规则 2 失效）；
- `Finding`/`Report` 若定义在 `xfast-core` → `xfast-output` 必须依赖 core → 与硬规则 3 的意图（渲染层不接触模型内部结构）冲突，并形成 core ↔ output 的循环风险。

### 5.2 候选与取舍

| 方案 | 优点 | 缺点 | 结论 |
|---|---|---|---|
| A：新增 `xfast-api`（仅类型：trait + DTO，无逻辑、无 IO） | 两条硬规则同时成立；adapter 与 output 各自只依赖接口箱；循环依赖结构上不可能 | crate 表 +1 行（§3.2 需修订） | ✅ 采用（CR-002） |
| B：把 trait 与 DTO 塞进 `xfast-facts` | 不新增 crate | facts 将依赖 patch/verify 的 DTO 类型，形成"事实层←补丁层"的新反向耦合；facts 被所有 crate 依赖，任何 DTO 改动触发全量重编译 | ❌ |
| C：允许 adapter 依赖 `xfast-core` | 零改动 | 直接违反冻结基线硬规则 2；适配器可互相调用，跨栈污染（§1.3 冲突四的 Router 隔离失效） | ❌ |

### 5.3 联署前的过渡口径（不阻塞 M0 08:00）

1. 允许名单按 §4.2 执行，`xfast-api` 先视为**已存在但未落库**：W1 在 08:00–08:30 建 crate 骨架（仅 `Cargo.toml` + `lib.rs` 空 DTO），08:30 后 DR-2/DR-3 检查按最终口径启用。
2. 过渡期（08:00–08:30）检查不得跳过：以 §4.2 的名单跑一次"预期失败"确认检查本身工作（见 §6 变异测试 M-4）。
3. **禁止**以方案 C 作为过渡（那会让 DR-2 从第一天失效）。

---

## 6. 检查有效性自证（变异测试，防止"永远绿"）

| ID | 注入的违规 | 期望输出（片段） | 期望退出码 |
|---|---|---|---|
| M-1 | `xfast-model/Cargo.toml` 加 `tokio = "1"` | `DR-1 VIOLATION: edge xfast-model -> tokio (normal)` | 1 |
| M-2 | `xfast-adapter-react/Cargo.toml` 加 `xfast-core = { path = "../xfast-core" }` | `DR-2 VIOLATION: edge xfast-adapter-react -> xfast-core (normal)` | 1 |
| M-3 | `xfast-output/Cargo.toml` 加 `xfast-model = { path = "../xfast-model" }` | `DR-3 VIOLATION: edge xfast-output -> xfast-model (normal)` | 1 |
| M-4 | 合法依赖图（对照组） | `dep-check: 0 violations` | 0 |
| M-5 | `xfast-model/src/lib.rs` 加 `std::fs::read("x")` | `DR-1 VIOLATION(source): xfast-model/src/lib.rs:1:...` | 1 |

执行方式：在临时副本（`/tmp/depcheck-mut/`）逐条注入，跑 `cargo xtask dep-check`，**5 条全部符合期望**才算检查接线完成。M-1…M-5 同时作为 T-14 P0 阶段的负例集（构建发布执行，测试复核）。

---

## 7. 接线与责任

| 项 | 内容 |
|---|---|
| CI 位置 | P0 静态阶段新增一个 step：`cargo xtask dep-check`（在 `clippy` 之后、`cargo-deny` 之前） |
| 门禁关系 | **不新增 QG 门**；不改变 QG1–QG7 判据。P0 本就是"必须绿"的既有门禁，本检查只是把 §3.1 的三条规则变成 P0 的一部分 |
| 触发 | 每 push（P0 既有触发） |
| 本地预跑 | `cargo xtask dep-check`（< 1 s，无需编译） |
| 责任 | Rust 核心：实现与允许名单维护；架构师：规则解释与 CR 裁定；构建发布：P0 接线；测试：M-1…M-5 纳入 P0 负例 |
| 联署 | Rust 核心（12-28 22:00 前确认 §2 判据可实现、§4.2 名单可落地、CR-002 方案 A） |

---

## 8. 交付自检

| 检查 | 结果 |
|---|---|
| 每条规则有"如何检查" | ✅ §2.1 命令 + §2.2 实现 + §2.3 兜底 |
| 每条规则有"违反时如何失败" | ✅ §3（退出码、阻断强度、失败信息成分） |
| 不依赖人工 review | ✅ 判据为集合交集 + 文本扫描；工具异常按失败处理 |
| 检查本身有效 | ✅ §6 五条变异测试（含对照组） |
| 与基线一致 | ✅ 三条规则逐字对应 §3.1；CR-002 只补"接口箱宿主"，不改规则 |
| 是否放宽任何门禁 | ❌ 未放宽；未新增 QG |

---

## 9. 联署记录（CR-002 / T-13）

| 项 | 结论 | 条件 | 联署人 | 时间（GMT+8） |
|---|---|---|---|---|
| CR-002 `xfast-api` 接口箱（方案 A） | **有条件同意（已联署）** | ① 仅类型与 trait，无逻辑/IO/全局状态；② 不依赖 `xfast-core`/`xfast-model`/`xfast-output`/adapter；③ 依赖白名单 `serde`/`thiserror`（可选），沿用 DR-1 禁入清单；④ 三条硬规则编号/判据/退出码不变，仅扩充允许的内部依赖集合；⑤ `spec/dep-rules.allowlist.toml` 受 CODEOWNERS 保护，修改视同契约变更 | Rust 核心 | 2026-12-27 15:22 |
| T-13 依赖方向检查表 v1.0 | **同意** | §2 判据可实现、§4.2 允许名单可落地、§6 变异测试可证伪；无附加条件 | Rust 核心 | 2026-12-27 15:22 |

> 联署含义：CR-002 条件已写入本文件；任何放宽（删检查项/扩豁免/平台过滤）仍需架构师 + Rust 核心 CR。架构师在 T-26 K-1 复核关闭。
