# Scriptable 组件安装说明（Desk27 倒计时）

受限：作者没有 iOS 设备，脚本只在 node 里用替身 API 跑过（trials/t4_scriptable.mjs）。

1. App Store 安装 Scriptable。
2. 新建脚本，粘贴 desk27-countdown.js 全部内容，命名 Desk27。
3. 主屏幕添加 Scriptable 小号组件 → 编辑组件 → Script 选 Desk27。
4. Parameter 填：`倒计时名称|YYYY-MM-DD|待办1;待办2;待办3`，例如 `作品集截止|2027-01-15|交付壁纸;回咨询`。
5. 在 App 里运行一次脚本：开始一个 25 分钟番茄钟，组件会用系统计时样式显示剩余时间。

iOS 会限制组件刷新频率，倒计时天数可能延迟更新；番茄钟剩余时间由系统计时显示，不受这个限制。
