# 彩排 runbook —— 构建发布（W4）分册（支持 T-19）

| 项 | 值 |
|---|---|
| 归属 | T-19 彩排 runbook 由**架构师 + 构建发布**联合负责；**本文是构建发布提交的分册草案 v0.1**，覆盖 07:30→21:30 中 W4 负责的每一步，待架构师合并进主 runbook（`spec/dress-rehearsal.md` 正式版，12-30 08:00） |
| 依据 | 设计 §7.3（逐时门禁）、§7.4（QG1–QG7）、§6.1（P0–P6）、§7.2（必交付） |
| 与主 runbook 的关系 | 架构师的 `spec/dress-rehearsal.md` v0.2 已含 R-01…R-58 全步骤（含 W4 的 gh/UPX/体积命令）。本分册只补它尚未覆盖的**可执行断言脚本**（`preflight.sh`/`measure_all.sh`/`check_assets.sh`/`publish_drill.sh`）与失败分支去向，合并时以主 runbook 编号为准，不另立编号 |
| 不覆盖 | W1 契约/输出、W2 语料/模型、W3 适配/CLI、W5 测试/门禁内部步骤、W6 决策/文档 —— 由各流提交，架构师合并 |
| 前置 | T-14/T-15/T-18 已交付（本文所引脚本均已实测可跑）；T-20/T-22 的凭据阻塞见各自记录 |

**读法**：每步四要素——执行人 / 命令 / 期望输出 / 失败分支（去哪、谁决定）。失败分支只允许指向设计里存在的路径，不自创。

---

## 1. 步骤总览（W4 视角）

| 时刻 | 门 | W4 动作 | 期望 | 失败分支 |
|---|---|---|---|---|
| 07:30 | 预检 | `tools/preflight/preflight.sh` | `PREFLIGHT: PASS` | 缺项→立即上报 W6（§7.3 表首行） |
| 08:00 | M0 开工 | 仓库/分支保护已就绪（T-20 结论） | 保护校验 PASS | 无仓库→改个人仓库（PM 同意）或降 alpha |
| 10:00 | G0 契约冻结 | 把 4 份 schema 的 hash 记进构建锁文件 | 4 个 hash 落盘 | 契约未冻→P2 不接主线（W1 负责） |
| 12:00 | G1 冒烟 | 平台冒烟脚本跑通 `analyze` | 合法 YAML（可 0 findings） | 起不来→砍规则条数（W6 裁决） |
| 14:00 | G2 规则/模型冻结 | `P3` 跑通 + `.xfd` 可加载 | 12 条命中 6 fixture | 降到 8 条；仍不达标→alpha |
| 16:30 | G3 三平台出包 | `ci.yml` p5 矩阵出三产物 | 三平台各有文件 | 单平台失败→该平台不上架（QG3 矩阵发布，W6 批准） |
| 18:00 | G4 打包冻结 | `measure_all.sh` + `upx --test` + 离线门 + golden 6 | 体积/启动/UPX 全 PASS | 见 `spec/budget-assertions.md` §5 D1/D2 |
| 19:30 | G5 合规物资 | `check_assets.sh` | `G5 asset gate: PASS` | 缺一项即不发（§7.3） |
| 20:30 | G6 go/no-go | 汇总七门证据交给 W6 | 七门全绿 | 任一硬门红→`v0.8.0-alpha.0` |
| 21:00 | 发布 | `publish_drill.sh` 的正向流程 | Release 公开、7 资产可下载 | 失败→5 分钟内撤回（T-22） |
| 21:30 | 复验 | 干净机下载三产物 + `measure_all.sh` 复测 | 与 18:00 读数一致 | 不一致或坏包→撤 Release（T-22 §5 E3） |

## 2. 逐步细则

### 2.1 07:30 预检

```bash
bash tools/preflight/preflight.sh | tee evidence/preflight-0730.log
echo "exit=$?"
```

- 期望：末行 `PREFLIGHT: PASS`，退出码 0；日志含 `upx-pin-download PASS`、`org-access PASS`、`runner-quota PASS`。
- 失败分支：
  - 退出码 3（UNVERIFIED，如无凭据/无 runner）→ **立刻**上报 W6，按 `spec/preflight-checklist.md` §2 的降级表决策；**不许**“先开工后补”。
  - 退出码 1（FAIL，如 UPX 校验和不匹配）→ 停止，安全事件（供应链），上报 W6 并冻结发布。

### 2.2 08:00 开工门（W4 侧）

```bash
GH_TOKEN=… bash tools/release/verify_branch_protection.sh xfast-tools/xfast main
```

- 期望：7 项全 PASS，末行 `T-20: 分支保护 PASS`。
- 失败分支：保护未生效 ⇒ 当日 PR 无法受控 ⇒ 上报 W6；按 §7.4 只能发 `alpha.0`（§7.2 必交付第 1 项不可缺）。

### 2.3 10:00 G0 契约冻结（W4 配合）

```bash
sha256sum spec/yaml-v1.schema.json spec/rule-ir.schema.json spec/xfd-header.md spec/agent-protocol.md \
  | tee spec/contracts.lock
```

- 期望：4 行 hash，提交到仓库；此后 P2 的比较对象固定。
- 失败分支：某份契约 10:00 未冻 ⇒ P2 只能跑“自比”，golden 意义打折 ⇒ 由架构师当场裁决（§7.3 G0 行）。

### 2.4 12:00 G1 冒烟

```bash
./target/release/xfast analyze tests/fixtures/react-mini > /tmp/g1.yaml; echo "exit=$?"
python3 tools/ci/stdout_purity.py /tmp/g1.yaml
```

- 期望：退出码 0 或 1（有 findings 时 1 合法），YAML 合法、stdout 纯净。
- 失败分支：起不来 ⇒ 砍规则条数（不改契约），W6 决策。

### 2.5 14:00 G2 规则与模型冻结

```bash
gh workflow run CI --ref main            # 触发 p3-model
gh run watch
```

- 期望：`P3 model regression` 绿；`.xfd` 能被 `analyze` 加载（日志中 `model: {id: …}`）。
- 失败分支：12 条未全命中 ⇒ 降到 8 条（架构师+模型，写 `beta0-rules.md` 版本号）；仍不达标 ⇒ alpha（§7.3 G2）。

### 2.6 16:30 G3 三平台出包

```bash
gh workflow run CI --ref main
gh run download -n xfast-slim-linux-x86_64 -n xfast-slim-windows-x86_64.exe -n xfast-slim-macos-arm64 -D out/
ls -l out/
```

- 期望：三个目录各有 1 个可执行文件，非空。
- 失败分支：单平台失败 ⇒ 该平台不上架，其余照发（QG3 矩阵发布），**须 W6 批准**，RELEASE 显式标注缺哪个平台。

### 2.7 18:00 G4 打包冻结（本分册最重的一步）

```bash
# 1) 体积/启动读数（三平台产物都在本地时）
bash tools/release/measure_all.sh --dist out --runs 7 | tee evidence/g4-budget.log

# 2) UPX 完整性（Win/Linux）
upx --test out/xfast-slim-*-windows*.exe out/xfast-slim-*-linux*
# 期望: Tested 1 file. / 0 ok, 0 error

# 3) 离线门（QG4）
sudo unshare -n -- ./out/xfast-slim-v0.8.0-beta.0-linux-x86_64 analyze tests/fixtures/react-mini >/dev/null
# 期望: 退出 0；无网络也能跑

# 4) golden 6 例（QG1）
XFAST_BIN=./out/xfast-slim-v0.8.0-beta.0-linux-x86_64 bash tools/ci/golden_all.sh
```

- 期望：`QG5 size gate: PASS`、`QG5 coldstart gate: PASS`、`upx --test` 退出 0、`QG4` 全通、`P2 contract gate: PASS (6 cases)`。
- 失败分支（唯一路径，见 `spec/budget-assertions.md` §5）：
  - 体积超限 → D1 砍模型/规则子集 → 仍超限 → D2 关 UPX 换 strip + 出未压缩 zip（**W6 批准**）；
  - 冷启动超限 → 先比对未 UPX 产物判断是否解压开销 → D2；
  - 离线门失败 → **不发**（离线是核心承诺）；
  - 都不行 → 20:30 前改发 alpha.0。

### 2.8 19:30 G5 合规物资

```bash
cp RELEASE.md out/            # 由 RELEASE.template.md 填空生成
bash tools/release/check_assets.sh --dist out --version 0.8.0-beta.0
```

- 期望：`G5 asset gate: PASS`（含 SHA256SUMS 覆盖、SBOM 合法、NOTICE 5 个 commit、RELEASE 三个关键词）。
- 失败分支：缺一项即不发（§7.3）；NOTICE 缺 MIT 全文属合规硬门（QG6），不可用“README 里写了”替代。

### 2.9 20:30 G6 go/no-go（W4 交证据）

交给 W6 的证据清单（缺一不可）：

- [ ] `evidence/preflight-0730.log`（PASS）
- [ ] `verify_branch_protection.sh` 输出（PASS）
- [ ] `evidence/ci-negatives.log`（6/6 OK，P4 必须非 ENV-BLOCKED）
- [ ] `evidence/g4-budget.log`（体积 + 启动 + UPX）
- [ ] `check_assets.sh` 输出（G5 PASS）
- [ ] `P2 contract gate: PASS (6 cases)` 与确定性门输出
- [ ] QG6 `xfast licenses` 输出截图（5 份 MIT + commit）

### 2.10 21:00 发布 / 21:30 复验

```bash
GH_TOKEN=… bash tools/release/publish_drill.sh v0.8.0-beta.0 out
# 期望：A1 ≤ 600 s；随后 30 分钟内下载复验
```

- 复验（干净机）：
  ```bash
  curl -LO https://github.com/xfast-tools/xfast/releases/download/v0.8.0-beta.0/SHA256SUMS
  sha256sum -c SHA256SUMS
  ./xfast-slim-v0.8.0-beta.0-linux-x86_64 analyze ../fixtures/react-mini | head -3
  ```
- 期望：校验和全 OK，首行 `schema_version: 1`。
- 失败分支：坏包/校验和不符 ⇒ 立即撤 Release（≤5 分钟），走 T-22 §5 E3；公告用 T-27 撤稿模板。

## 3. 与其它流的接口（W4 需要的输入）

| 需要什么 | 来自 | 时点 | 缺了会怎样 |
|---|---|---|---|
| 4 份 schema 冻结 | W1 | 10:00 | P2 无法判定“契约没被改” |
| `rule-src` 12 条 + `.xfd` | W2 | 14:00 | P3 无对象，G2 无法判 |
| `tests/fixtures/*/expected.yaml`（6 例） | W5 | 18:00 前 | `golden_all.sh` 只能自比，QG1 证据不成立 |
| `xfast licenses` 输出 | W1/W2 | 19:30 | QG6 红 |
| `RELEASE.md` 填好 | W6 | 19:30 | G5 红 |
| go/no-go 签发 | W6 | 20:30 | 不得发布（Q12） |

## 4. 本分册的已知缺口（交给架构师合并时注意）

1. `unshare -n` 与三平台 runner 在本地无法验证（见 T-24），彩排日必须在真实 runner 上跑一次 §2.7 第 3 步；
2. T-20/T-22 的凭据阻塞会让 08:00 与 21:00 两步无法彩排，需在 12-30 前解决，否则 D5 的“全链路”只剩“出包 + 资产门”；
3. `measure_all.sh` 对跨平台产物只测体积、不测冷启动（本机不能执行），彩排时要分别在三平台 runner 上取冷启动读数，否则 18:00 只有 1/3 的启动证据。
