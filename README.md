# 方向 27｜Desk27 铬面桌面组件与壁纸套装

在线：https://wulinjun007.github.io/sidebiz-27-chrome-desk-widgets/

首页采用暗色 Apple Keynote × [appleslides.com](https://appleslides.com) bento 版式：纯黑舞台、系统字体大标题、真实 Canvas 渲染图、按需动效（无持续动画，尊重 `prefers-reduced-motion`）。包装只参考公开设计规范，页面仍是零依赖的原生 HTML / CSS / JS。

## 页面结构

- `#themes` 四个主题：银铬 / 冰青 / 品红像素 / 石墨夜，点卡片直接切换预览器主题
- `#tool` 预览器：11 项参数（与 `LivelyProperties.json` 同一份描述）、番茄钟、6 种分辨率导出 PNG、导出 Lively 配置
- `#resolutions` 六种分辨率：按对应比例真实重排渲染（含 21:9 与竖屏）
- `#perf` 低占用：t2 主线程耗时对比与按内容刷新频率
- `#templates` 三个可下载模板：`templates/web-widget`、`templates/uebersicht`、`templates/scriptable`
- `#plan` 定价建议、7 天验证、标题草稿与 30 秒录屏结构
- `#s3` 18 个 GitHub 仓库调研：Top 3 实测、筛选、评分构成条与展开详情
- `#research` 研究笔记：专家 4 问、需求、买家、MVP、第一性原理、100×、20 风险、20 模型、AI 四档、去 AI 味 5 轮、包装参考
- `#verify` 验证结果（`main` 最后一节）

## 文件

- 样式：`styles.css`；预览器：`app.js` + `lib/desk-core.js`（无依赖）；页面动效：`site.js`
- 媒体图：`media/*.jpg`，全部由 `lib/desk-core.js` 真实渲染，不是 AI 图；重新生成：
  `cd trials && npm i && node render_media.mjs`
- 页面与报告生成：`python3 _gen_site.py`（文字在 `_content.py`、`_repos.py`，数据在 `trials/*.json`、`samples/`）
- 报告：`report.md`；去 AI 味记录：`iterations/ROUND_LOG.md`
- 测试：`cd trials && npm i && node t1_core.mjs … node t6_page.mjs`；线上验证 `node t6_page.mjs https://wulinjun007.github.io/sidebiz-27-chrome-desk-widgets/`

全部图形由代码绘制，无第三方 IP；价格是建议值；没有销售数据。
