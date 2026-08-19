# cua-driver Windows 桌面操控限制

## UWP 应用无法后台启动

### 问题

cua-driver 在 Windows 后台模式下**无法启动 UWP/Store 应用**（如汽水音乐、腾讯视频等）。

### 症状

- `computer_use(action="click")` 点击任务栏 UWP 图标 → 无反应
- `computer_use(action="double_click")` 同样无效
- Win 键 + 搜索 + Enter 无法触发 UWP 应用启动
- PowerShell `Start-Process` 对 `.lnk` 快捷方式无效果
- `list_apps` 中不出现 UWP 应用进程
- 应用始终不启动，屏幕截图保持桌面原样

### 根因

UWP 应用通过 `ApplicationFrameHost.exe` 托管运行，与普通 Win32 进程模型不同。cua-driver 的 UIA Invoke 对固定在任务栏的 UWP 图标无法正确触发启动流程。

### 解决方案

**让用户手动启动 UWP 应用**，启动后 cua-driver 可以正常捕获和操作其窗口。

操作流程：
1. 告诉用户手动点击打开应用
2. 用户确认打开后，用 `computer_use(action="capture", app="应用名")` 捕获窗口
3. 后续点击、输入等操作正常

## Windows 11 小组件面板 (Widgets Board)

### 问题

Windows 11 桌面左侧可能出现「小组件」面板，其中图标显示为 `ListItem` 元素（回收站、此电脑、Edge、QQ、微信、汽水音乐等）。**这些不是传统任务栏——它们属于 Widgets Board**。

### 症状

- `click` 或 `double_click` 面板中的 ListItem → 无反应
- 元素位置在 `bounds: [0, ~, 94, ~]`，紧贴屏幕左边缘
- `app="desktop"` 捕获显示这些 ListItem

### 解决

这些图标无法通过 cua-driver 启动。绕过方案：
1. 用 `terminal` 搜索 `.lnk` 快捷方式：`find "/c/Users/.../Start Menu" -name "*xxx*"`
2. 用 `cmd //c start "" "路径.lnk"` 或 PowerShell `Start-Process` 启动
3. 如果仍无效，请用户手动点击

## 桌面/任务栏图标需要双击

Windows 桌面快捷方式和任务栏图标通常需要**双击**才能启动。使用 `action="double_click"` 而非 `click`。

## 测试环境

- Windows 10/11 (Build 26200)
- cua-driver 0.7.0
- 测试应用：汽水音乐 (UWP)、Edge、QQ
