# xfast-site

Xfast 公开站点源码：纯静态 HTML / CSS / JS，无外部依赖，可离线浏览。

- 5 个页面：首页、文档索引、下载与校验、状态 / Release、脱敏报告（另有 404 页）
- 222 份公开文档快照：`docs/`（渲染视图）与 `raw/`（脱敏原文），索引数据在 `assets/data/`
- 仓库地址与发布通道的单点配置：[`assets/site.config.js`](assets/site.config.js)

## 预览

没有构建步骤，任意静态服务器即可：

```bash
python3 -m http.server 4173 --directory .
```

然后访问：

| 页面 | 路径 |
|---|---|
| 首页 | `/index.html` |
| 文档索引 | `/docs/index.html` |
| 下载与校验 | `/downloads/index.html` |
| 状态 / Release | `/releases/index.html` |
| 脱敏报告 | `/transparency/index.html` |

也可以直接用浏览器打开 `index.html`。仓库链接由 `assets/site.config.js` + `assets/site.js` 解析，需要启用 JavaScript；未启用时地址可直接看配置文件。

## 仓库地址配置（单点）

页面 HTML 不写死 GitHub 地址，所有外链都从 `assets/site.config.js` 解析：

| 字段 | 含义 |
|---|---|
| `repos.main` | 主项目仓库 |
| `repos.site` | 站点仓库（本仓库） |
| `release.tag` | 下载区指向的 Release tag |

仓库归属变化时只改这一个文件。页面写法：`data-xf-link="repo:main"`、`repo:site`、`release:page`、`release:assets`、`release:asset`（配合 `data-asset="<资产文件名>"`）。

## 目录

| 路径 | 内容 |
|---|---|
| `index.html`、`404.html` | 首页与 404 |
| `docs/` | 文档索引与 222 份文档的渲染页 |
| `raw/` | 222 份脱敏原文（含 `raw/evidence/*.log`——它们是公开文档快照，不是运行日志） |
| `downloads/` | 下载页、r4 候选归档站内镜像、`SHA256SUMS`、ERRATA / VERIFY-MATRIX、公开文档原文包 |
| `releases/`、`transparency/` | 状态页与脱敏报告页 |
| `assets/` | `site.css`、`site.js`、`site.config.js`、`favicon.svg`、`data/*.json` |

## 构建说明

本仓库是已生成、已脱敏的静态产物；`docs/` 与 `raw/` 是冻结快照（222 份，未增删）。
生成脚本属于内部工具，不在本仓库内，因此这里没有构建命令。改动页面后请：

1. 仓库地址或 Release tag 变化时，改 `assets/site.config.js`
2. 重新做一次脱敏扫描（规则见 `transparency/index.html`）
3. 确认 5 个页面可访问、站内链接无失效

## 脱敏

公开前扫描密钥、私钥、token、个人路径、用户名、邮箱与凭据类文件名；结论见 `transparency/index.html` 与 `assets/data/scan-report.json`。

## 许可

Apache-2.0，见 [LICENSE](LICENSE)。
