/*
 * Xfast 站点单点配置：仓库地址与发布通道。
 *
 * 全站 GitHub 链接都由本文件解析，页面 HTML 不写死 URL；
 * 仓库归属变化（例如主仓库落到某个 org）时，只改这里一处即可。
 *
 * 页面写法：<a data-xf-link="repo:main">…</a>
 *   repo:main        主项目仓库
 *   repo:site        站点仓库（本仓库）
 *   release:page     指定 tag 的 Release 页
 *   release:assets   全部 Release 列表
 *   release:asset    单个资产，需同时写 data-asset="<资产文件名>"
 * 可选：data-xf-text="url" 用解析出的地址替换链接文字。
 */
window.XFAST_SITE_CONFIG = {
  repos: {
    main: "https://github.com/Quality-Project-Creator/xfast",
    site: "https://github.com/Quality-Project-Creator/xfast-site"
  },
  release: {
    tag: "v0.8.0-alpha.0",
    prerelease: true
  }
};
