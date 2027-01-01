# T-21 出包链路演练记录

| 项 | 值 |
|---|---|
| 任务 | T-21 出包链路演练（构建发布） |
| 计划时点 | 2026-12-30 14:00（GMT+8） |
| 本次执行 | **2026-12-27 15:09–15:20（提前预演）** |
| 状态 | **部分完成**：Linux 链路端到端通过（含 UPX + 体积/启动读数 + 资产组装）；Windows/macOS 因外部依赖缺失未产出 |
| 阻塞点 | ① Windows：本沙箱无 mingw-w64、无 root、无 windows runner ⇒ 无法产出 PE；② macOS：无 macOS 主机/runner ⇒ 无法执行 `codesign`；③ 二者共用根因：无 GitHub 凭据 ⇒ 无 runner 配额 |
| 依据 | 设计 §4.3（三平台与 UPX/签名）、§6.1 P5、§7.2 必交付第 6 项、§7.4 QG3 |
| 证据 | `evidence/T21-upx-and-size.log`、`evidence/T21-coldstart.log`、`evidence/T15-asset-gate.log`、`evidence/T21-windows-crossbuild.log` |

---

## 1. 验收标准与达成度

| # | 判定项（任务板原文） | 结果 | 说明 |
|---|---|---|---|
| A1 | 三平台均产出文件 | **未达成** | 仅 Linux 产出；Windows/macOS 阻塞（见 §4） |
| A2 | UPX 测试通过 | **达成（Linux）** | `upx --test` 退出 0，`compressed data` 校验 OK |
| A3 | 体积读数可写进断言 | **达成** | `size_assert.py` 输出 4 行；读数已落盘并能被 `check_assets.sh` 复用 |
| A4 | mac 产物 `codesign --verify` 通过 | **未执行** | 需 macOS runner；命令与期望输出已在 §3 固化 |
| A5 | 冷启动读数可写进断言 | **达成（方法）** | `coldstart.py` 7 次取中位，附 min/max/p90 |

**T-21 不能签“完成”**：A1/A4 未达成。当前结论是“Linux 出包链路可信，跨平台链路待 runner”。

## 2. Linux 链路实测（真实输出，可复算）

环境：Debian 13 (trixie) x86_64 容器；`rustc 1.96.0`；`UPX 5.0.2`；产物为**演练占位程序**（`tools/drill`，非产品代码）。

```text
$ tools/release/build_drill.sh linux evidence/artifacts
built: evidence/artifacts/xfast (416824 bytes)

$ ./xfast --version
xfast 0.8.0-beta.0 (capacity: contract-preview)

$ upx --best --lzma -q xfast
    416824 ->    175036   41.99%   linux/amd64   xfast

$ upx --test xfast
testing xfast [OK]
Tested 1 file.

$ ./xfast --version          # UPX 后仍可执行
xfast 0.8.0-beta.0 (capacity: contract-preview)
```

读数表（写入断言的值）：

| 指标 | 值 | 阈值 | 判定 |
|---|---|---|---|
| 体积（UPX 前） | 416,824 B | — | 记录 |
| 体积（UPX 后） | 175,036 B（0.18 MB / 0.17 MiB） | ≤ 8 MB | PASS |
| 压缩比 | 41.99% | — | 记录（与 §4.1 “UPX 可再压 50–60%” 方向一致） |
| 冷启动中位（`analyze`，7 次） | 11.5 ms | ≤ 250 ms | PASS（**占位程序，不代表真实产物**） |
| drop_caches 权限 | 0/7（沙箱无 sudo） | 需要 | 记入偏差，CI 上 `--drop-caches` 生效 |

> ⚠️ 该读数只证明“测量方法可用”。真实 slim 产物 4–7 MB，UPX 自解压开销随体积上升（§4.1 估计约 100 ms），必须在 01-01 18:00 用正式产物重测。

## 3. macOS 段：命令与期望输出（待 runner 执行）

```bash
# 构建后（不 UPX；strip -x 保留链接器的 ad-hoc 签名）
strip -x target/aarch64-apple-darwin/release/xfast

# 签名存在性（QG3 的一部分）
codesign --verify --strict --verbose=2 target/aarch64-apple-darwin/release/xfast
# 期望: …/xfast: valid on disk
#       …/xfast: satisfies its Designated Requirement

codesign -dv target/aarch64-apple-darwin/release/xfast 2>&1 | head -3
# 期望含: Signature=adhoc / TeamIdentifier=not set

# 反向验证“UPX 会毁签名”——不得在 mac 上执行 UPX；若有人执行，验证会失败：
#   upx xfast && codesign --verify …  → 期望失败（这正是 §4.3 禁止 mac UPX 的原因）
```

判定：`codesign --verify` 退出 0 且输出 `valid on disk`；任一不满足 ⇒ **该平台不上架**（QG3 矩阵发布），RELEASE 显式标注。

## 4. Windows / macOS 阻塞证据

**Windows 交叉构建尝试**（`evidence/T21-windows-crossbuild.log`）：

```text
$ RUSTFLAGS="-C linker=rust-lld -C link-self-contained=yes" \
    cargo build --release --target x86_64-pc-windows-gnu
lld: error: unable to find library -lmingwex
lld: error: unable to find library -lmingw32
lld: error: unable to find library -lmsvcrt
lld: error: unable to find library -luser32
lld: error: unable to find library -lkernel32
error: could not compile `xfast-drill` (bin "xfast")
```

- 缺的是 mingw-w64 导入库（`rust-mingw` 组件对 `windows-gnu` 不可用，已实测）。
- 沙箱 uid=1000 无 root，`apt-get install mingw-w64` 也不可用（无包索引）。
- 即便装上，PE 的 `upx --test`、Authenticode 占位、QG3 冒烟仍需 Windows 环境。
  ⇒ 结论：**Windows 产物只能由 `windows-2022` runner 产出**（`ci.yml` P5 矩阵已就位）。

**macOS**：无 `codesign`、无 macOS 主机、无法产生 Mach-O（无 Apple SDK）⇒ 必须 `macos-14` runner。

## 5. 资产组装与 G5 门（同一链路的下游）

```text
$ tools/release/assemble.sh --dist /tmp/dist --version 0.8.0-beta.0 \
    --linux evidence/artifacts/xfast --notices THIRD-PARTY-NOTICES.md --sbom auto --allow-partial
asset: xfast-slim-v0.8.0-beta.0-linux-x86_64 (175036 bytes)
asset: xfast-slim-v0.8.0-beta.0-sbom.cdx.json
asset: THIRD-PARTY-NOTICES.md
asset: SHA256SUMS (3 entries)

$ tools/release/check_assets.sh --dist /tmp/dist --version 0.8.0-beta.0
G5 asset gate: missing xfast-slim-v0.8.0-beta.0-windows-x86_64.exe
G5 asset gate: missing xfast-slim-v0.8.0-beta.0-windows-x86_64.zip
G5 asset gate: missing xfast-slim-v0.8.0-beta.0-macos-arm64
G5 asset gate: missing licenses/
G5 asset gate: missing RELEASE.md
G5 asset gate: FAIL
```

判定：**G5 门有牙齿**——缺三平台产物时确实判红（不是“打印警告后继续”）。加上
`--allow-missing windows_exe,windows_zip,macos,licenses,release` 后同一目录 PASS，说明门禁不是“永远红”。

## 6. 复跑指令

```bash
# Linux（本机可跑）
tools/release/build_drill.sh linux evidence/artifacts
UPX 后：upx --best --lzma evidence/artifacts/xfast && upx --test evidence/artifacts/xfast
tools/release/measure_all.sh --dist /tmp/dist --runs 7

# 三平台（需 runner，由 CI 触发）
gh workflow run CI --ref main          # p5-package 矩阵产出三平台 artifacts
```

## 7. 给 T-19 彩排的输入（14:00 一步）

| 步 | 命令 | 期望 | 失败分支 |
|---|---|---|---|
| 出包 | `gh workflow run CI` → 等 `p5-package` 三平台 | 三个 artifact 均有文件 | 单平台红 ⇒ 走 QG3 矩阵发布预案，记录到 T-23 |
| UPX | runner 日志中 `upx --test` | `Tested 1 file.` 且退出 0 | UPX 失败 ⇒ 该平台不上架；同时按 Q11 出未压缩 zip |
| 体积 | `size_assert.py` 输出 | `QG5 size gate: PASS` | 超限 ⇒ `spec/budget-assertions.md` §5 D1/D2 |
| 签名 | mac 步骤 | `valid on disk` | 失败 ⇒ mac 不上架（矩阵发布），RELEASE 标注 |
