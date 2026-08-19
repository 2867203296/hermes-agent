# 进程审计 + 自启项管理命令速查

## 内存占用排行

用 PowerShell（不要用 tasklist，输出难解析）：

```powershell
Get-Process | Sort-Object WorkingSet64 -Descending |
  Select-Object -First 25 Name,Id,@{N="MemMB";E={[math]::Round($_.WorkingSet64/1MB,1)}} |
  Format-Table -AutoSize
```

系统总内存：
```powershell
Get-CimInstance Win32_OperatingSystem | Select-Object TotalVisibleMemorySize,FreePhysicalMemory
# 单位 KB，除以 1048576 得 GB
```

## 自启项诊断

### 1. 注册表 Run 键

```bash
reg query "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run"
```

删除某个键：
```bash
reg delete "HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run" /v "键名" /f
```

### 2. 计划任务（登录触发）

```powershell
Get-ScheduledTask | Where-Object {
    $_.Triggers | Where-Object {
        $_.Enabled -and ($_.CimClass.CimClassName -match 'BootTrigger|LogonTrigger|StartupTrigger')
    }
} | Select-Object TaskName,TaskPath,State
```

禁用某个任务（git-bash 下要加 MSYS_NO_PATHCONV=1）：
```bash
MSYS_NO_PATHCONV=1 schtasks /Change /TN "任务名" /Disable
```

### 3. 自动启动的服务

```powershell
Get-Service | Where-Object { $_.StartType -eq 'Automatic' -and $_.Status -eq 'Running' } |
    Select-Object Name,DisplayName,StartType,Status
```

禁用服务自启：
```bash
sc config 服务名 start= demand    # 改为手动
sc config 服务名 start= disabled  # 禁用
```

### 4. 启动文件夹

```bash
ls "$APPDATA/Microsoft/Windows/Start Menu/Programs/Startup/"
ls "/c/ProgramData/Microsoft/Windows/Start Menu/Programs/Startup/"
```

## 常见可砍项

### 系统组件
- **PhoneExperienceHost（手机连接）**：不用安卓联电脑就卸载，省 ~160MB
- **Widgets（Win11 小组件）**：设置→个性化→任务栏→关闭，连带省一个 WebView2 进程 ~65MB

### 国产软件自启
- **QQLiveService（腾讯视频）**：服务设 Automatic 自启，改为 `sc config QQLiveService start= demand`
- **WPS 更新任务**：WpsUpdateTask_xxx、WpsUpdateLogonTask_xxx、WpsWakeWnsLogonTask，全禁用
- **ASUS Update Checker**：华硕驱动更新，禁用

### 浏览器
- **MicrosoftEdgeAutoLaunch**：注册表 Run 里的 Edge 开机预加载，删掉即可

## 本次会话案例（2026-07-13）

内存 Top 10（总 8GB，已用 ~5GB）：
1. MsMpEng 266MB（Defender）
2. explorer 247MB
3. msedge ×2 368MB
4. python 185MB（Hermes）
5. StartMenuExperienceHost 182MB
6. SearchHost 161MB
7. PhoneExperienceHost 160MB ← 可砍
8. msedgewebview2 ×3 370MB
9. dwm 138MB
10. TextInputHost 109MB

发现的可疑自启：
- QQLiveService：Automatic + Running（腾讯视频服务，开机自启）
- EdgeAutoLaunch：注册表 HKCU Run
- WPS ×3 计划任务：更新+唤醒
- ASUS Update Checker：计划任务

## Pitfalls

1. **git-bash 里跑 PowerShell 命令不要直接 terminal，用 execute_code**：`$_` 和 `${}` 会被 bash 转义，导致语法错误
2. **schtasks /query 在 MSYS 下输出含中文被识别为 binary**：加 `MSYS_NO_PATHCONV=1` 前缀，或直接用 PowerShell `Get-ScheduledTask`
3. **wmic 已从新版 Windows 移除**：用 PowerShell cmdlet 替代
