# Übersicht 组件安装说明（Desk27 番茄钟）

受限：作者没有 Mac，模板只在 Linux 上用 esbuild 编译、React 渲染测过（trials/t3_uebersicht.mjs）。

1. 安装 Übersicht（http://tracesof.net/uebersicht/）。
2. 菜单栏 Übersicht 图标 → Open Widgets Folder。
3. 把 desk27-pomodoro.jsx 放进去，组件会出现在桌面左上角。
4. 想点按钮：在 Übersicht 偏好设置里设置 interaction shortcut，并在系统设置里给 Übersicht 辅助功能权限（Übersicht README 原文要求）。
5. 改时长：编辑文件顶部 FOCUS_MIN / BREAK_MIN。

这个组件不执行任何 shell 命令。
