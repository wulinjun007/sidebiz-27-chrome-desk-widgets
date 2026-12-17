# -*- coding: utf-8 -*-
# 评分：业务适配 40 / 本地远程协同 30 / 运行追踪恢复 20 / 维护许可 10。tag 只用五种。
REPO_SCORES = [
 ("lively-community/lively", 36, 24, 16, 8, "实测受限", "Windows 动态壁纸软件，支持网页壁纸", "LivelyProperties.json：一份 JSON 描述参数，软件自动生成设置面板，并回调 livelyPropertyListener", "采用：本站 PARAMS 与它同构，模板已过官方 schema（t2）；GPL-3.0，只兼容格式，不复制代码"),
 ("bubkoo/html-to-image", 30, 26, 14, 10, "实测通过", "把 DOM 节点拍成 PNG / SVG / JPEG", "toPng(node, {pixelRatio})：用 SVG foreignObject 把 DOM 画进 canvas", "对照：Chromium 里能保留磨砂模糊，比原生重画快；但同一布局只能等比放大，21:9 和竖屏要重新排版，所以导出仍用原生 Canvas（t5）"),
 ("felixhageloh/uebersicht", 33, 22, 14, 6, "实测受限", "macOS 桌面组件，组件是一个 .jsx 文件", "refreshFrequency + command(dispatch) + updateState：刷新频率由组件自己声明", "采用：本站 refreshInterval 按显示内容决定每秒还是每分钟；模板过 esbuild + React 渲染（t3）；最后提交 2023-12，维护分扣分"),
 ("glzr-io/zebar", 30, 20, 14, 8, "源码或文档可见", "跨平台任务栏与桌面组件，组件用网页技术写", "README 写了组件包市场（marketplace）可在 GUI 里浏览安装", "参考：二期可把套装做成 Zebar 组件包；GPL-3.0"),
 ("sindresorhus/Plash", 32, 22, 12, 2, "源码或文档可见", "把任意网址设成 Mac 桌面壁纸", "网址即壁纸：网页组件挂到 GitHub Pages，Mac 用户填网址即可加载（推断，未在 Mac 上试）", "参考：README 写明应用已不再开源（API 未返回许可证），只当交付渠道，不参考代码"),
 ("rainmeter/rainmeter", 31, 20, 12, 8, "源码或文档可见", "Windows 桌面定制工具（皮肤体系）", "皮肤 = 配置文件 + 资源，社区按皮肤分发", "参考：Windows 二期可出 Rainmeter 皮肤；GPL-2.0；README 提醒皮肤可能自行联网，说明里要写清本套装不联网"),
 ("t1m0thyj/WinDynamicDesktop", 27, 18, 14, 9, "源码或文档可见", "在 Windows 上按时间切换壁纸（移植 macOS 动态桌面）", "按日出日落切换一组图片", "参考：可出“白天银铬 / 夜晚石墨夜”两张一组；MPL-2.0"),
 ("Almamu/linux-wallpaperengine", 26, 18, 14, 7, "源码或文档可见", "在 Linux 上运行 Wallpaper Engine 壁纸", "兼容层思路：读取 Wallpaper Engine 的壁纸格式在别的系统渲染", "暂不用：首发不承诺 Wallpaper Engine；GPL-3.0"),
 ("mczachurski/wallpapper", 25, 17, 12, 10, "源码或文档可见", "命令行生成 macOS 动态壁纸（HEIC）", "一组图片 + 时间元数据 → 一个随时间变化的壁纸文件", "二期候选：把 4 个主题打成 Mac 动态壁纸；MIT；需要 macOS，本机未测"),
 ("rlxone/Equinox", 24, 16, 11, 10, "源码或文档可见", "图形界面生成 macOS 动态壁纸", "同上，图形界面版", "二期候选；MIT"),
 ("mzeryck/Weather-Cal", 28, 20, 10, 6, "源码或文档可见", "Scriptable 组件：日期、日程、天气可排版", "组件布局用一段配置描述，用户只改配置", "参考：Scriptable 模板用组件参数（widgetParameter）传倒计时和待办；最后提交 2023-01"),
 ("dersvenhesse/awesome-scriptable", 24, 16, 6, 9, "源码或文档可见", "Scriptable 脚本与组件清单", "清单收录：可作为发布后的展示渠道", "参考：CC0-1.0；只是清单"),
 ("niklasvh/html2canvas", 24, 22, 10, 5, "源码或文档可见", "用 JS 截取网页为 canvas", "按 CSS 重新绘制 DOM", "不采用：最后提交 2022-01；同类需求 html-to-image 已实测"),
 ("elkowar/eww", 22, 16, 13, 10, "源码或文档可见", "Rust 写的 Linux 桌面组件系统", "组件用自己的配置语言描述", "不采用：目标用户里 Linux 很少（推断）；MIT"),
 ("brndnmtthws/conky", 20, 16, 14, 8, "源码或文档可见", "X / Wayland 上的轻量系统监视器", "文本配置驱动的常驻面板", "不采用：同上；GPL-3.0"),
 ("jeffshee/hidamari", 20, 14, 12, 8, "源码或文档可见", "Linux 视频壁纸", "视频循环做壁纸", "不采用：首发不做视频壁纸；GPL-3.0"),
 ("sadellie/sukko", 22, 14, 10, 7, "源码或文档可见", "Android 上的 KWGT 替代品", "自己做组件编辑器", "不采用：README 写明处于实验阶段、不建议日常使用；GPL-3.0"),
 ("felixhageloh/uebersicht-widgets", 26, 16, 6, 3, "源码或文档可见", "Übersicht 社区组件目录", "README：组件放在作者自己的仓库，在这里提 issue 收录", "排除代码参考：仓库无许可证、最后提交 2020-09；收录流程可作为发布渠道"),
]
EXCLUDED_OTHER = [
 ("AumGupta/KWGT-Widgets", "连接器返回无权访问，未核验；描述写“Unlocked”，可能涉及付费预设再分发，不列入"),
 ("zidoro/pomotroid", "公开 API 返回 404（可能改名或删除），未列入"),
]
TOP3_CMDS = {
 "lively-community/lively": ["# Windows：从 Releases 或 Microsoft Store 装 Lively", "# 解压本站 templates/web-widget 到一个文件夹", "# Lively → 添加壁纸 → 选该文件夹里的 index.html", "# 右键壁纸 → Customise，应看到 11 个设置项", "cd trials && node t2_lively.mjs   # 本机已跑的替代验证"],
 "bubkoo/html-to-image": ["cd trials && npm i html-to-image playwright-core", "node t5_export.mjs"],
 "felixhageloh/uebersicht": ["# macOS：装 Übersicht（tracesof.net/uebersicht）", "cp templates/uebersicht/desk27-pomodoro.jsx ~/Library/Application\\ Support/Übersicht/widgets/", "# 点击按钮需在 Übersicht 偏好设置里设 interaction shortcut 并授予辅助功能权限", "cd trials && node t3_uebersicht.mjs   # 本机已跑的替代验证"],
}
