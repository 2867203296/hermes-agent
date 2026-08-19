# Windows 桌面自动化 — WSL → Windows

## 核心思路

WSL 不能直接用 CDP 连 Windows 浏览器（WebSocket 连不上 localhost:9222），但可以用 PowerShell 操控 Windows 桌面：截图、鼠标、键盘。

## PowerShell 路径

```bash
/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
```

## 截图

```powershell
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$bmp = New-Object System.Drawing.Bitmap(1536, 864)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.CopyFromScreen(0, 0, 0, 0, $bmp.Size)
$bmp.Save('d:\projects\screenshots\hermes-screenshot.png')
$g.Dispose(); $bmp.Dispose()
```

分辨率：1536x864（用户 Windows 实际分辨率，非 1920x1080）。

截图后用 `vision_analyze` 读取 `/mnt/d/projects/screenshots/hermes-screenshot.png`。

## 鼠标点击

```powershell
Add-Type -AssemblyName System.Windows.Forms
Add-Type -MemberDefinition '[DllImport("user32.dll")] public static extern void mouse_event(int dwFlags, int dx, int dy, int dwData, int dwExtraInfo);' -Name M -Namespace W32
[System.Windows.Forms.Cursor]::Position = New-Object System.Drawing.Point(X, Y)
Start-Sleep -Milliseconds 300
[W32.M]::mouse_event(0x0002, 0, 0, 0, 0)  # 按下
Start-Sleep -Milliseconds 100
[W32.M]::mouse_event(0x0004, 0, 0, 0, 0)  # 释放
```

## 键盘输入

```powershell
Add-Type -MemberDefinition '[DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, int dwFlags, int dwExtraInfo);' -Name KB -Namespace W32

# 组合键（Ctrl+L）
[W32.KB]::keybd_event(0x11, 0, 0, 0)  # Ctrl down
[W32.KB]::keybd_event(0x4C, 0, 0, 0)  # L down
Start-Sleep -Milliseconds 50
[W32.KB]::keybd_event(0x4C, 0, 2, 0)  # L up
[W32.KB]::keybd_event(0x11, 0, 2, 0)  # Ctrl up

# SendKeys（更简单）
[System.Windows.Forms.SendKeys]::SendWait('text{ENTER}')
```

常用键码：Ctrl=0x11, Alt=0x12, Tab=0x09, Enter=0x0D, Win=0x5B, L=0x4C, D=0x44

## 典型工作流

1. 截图 → vision_analyze 看屏幕
2. 定位目标坐标 → PowerShell 点击
3. 等待 2-3 秒 → 再截图验证
4. 循环直到目标达成

## 注意事项

- PowerShell 终端窗口可能遮挡浏览器——先用 Win+D 最小化所有窗口
- 截图前等待足够时间让页面加载
- 坐标需要根据 vision_analyze 的描述反复调整
- 闲鱼网页版 goofish.com 没有发布入口，只能手机 App 发布
