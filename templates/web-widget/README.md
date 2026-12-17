# 网页组件安装说明（Desk27）

包含：index.html、desk-core.js、LivelyProperties.json。全部本地运行，不联网、不读定位。

## Windows：Lively Wallpaper（受限：作者没有 Windows，没在 Lively 本体里装过）
1. 安装 Lively Wallpaper（GitHub: lively-community/lively，或 Microsoft Store）。
2. 把这 3 个文件放进同一个文件夹。
3. Lively → 添加壁纸 → 选这个文件夹里的 index.html。
4. 右键壁纸 → Customise：应看到主题、24 小时制、专注时长等 11 个设置项（LivelyProperties.json 已通过 Lively 官方 JSON Schema 校验）。
5. 点番茄钟卡片开始 / 暂停，双击重置（需要在 Lively 里允许壁纸接收鼠标输入）。

## Mac：网址做壁纸（受限）
可以用支持“网址做壁纸”的工具打开在线版：https://wulinjun007.github.io/sidebiz-27-chrome-desk-widgets/templates/web-widget/index.html
参数写在网址后面，例如 `?theme=1&focusMin=50&todos=写周报;回邮件`。

## 浏览器
直接双击 index.html，或打开上面的在线地址。

## 刷新策略
不显示秒、番茄钟没在跑：每分钟重画一次；开着秒或番茄钟在跑：每秒一次；页面被盖住（visibilitychange）就停。

## 不在支持范围
Wallpaper Engine、改动代码后的问题。
