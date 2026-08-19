# Office ClickToRun 修复详细记录

## 2026-06-30 郑鑫 Office 故障实例

### 环境
- Windows 10，系统于 2026-06-28 重置
- Office 本体在 D:\sofeware\Microsoft Office\，junction 到 C:\Program Files\Microsoft Office\
- ClickToRun 16.0.20131.20090，O365HomePremRetail

### 诊断结果
| 检查项 | 结果 |
|--------|------|
| WINWORD.EXE 存在 | ✅ C: D: 同 inode，junction 正常 |
| ClickToRun 服务 | ✅ RUNNING |
| C2R InstallationPath 注册表 | ✅ C:\Program Files\Microsoft Office |
| OSPP 许可证 | ❌ 完全空白 |
| LicensingStatus 注册表 | ❌ = 0（未授权） |
| Identity 注册表 | ❌ 不存在（未登录微软账号） |
| C2RClient /update user | ❌ exit code 2 |
| IntegratedOffice.exe repair=Quick | 🔄 后台运行中 |
| Integrator.exe /I | 🔄 后台运行中 |
| AppX Add-AppxPackage | ❌ 0x80073CF0 |

### 额外发现：Office Startup Maintenance 任务导致反复损坏

注册表 LicensingStatus = 0 但用户声称昨天（6/29）修好过。检查发现
C:\Windows\System32\Tasks\Microsoft\Office\Office Startup Maintenance
开机任务会重新初始化 Office 配置，冲掉修复结果。

修复后必须禁用此任务：
```bash
MSYS_NO_PATHCONV=1 schtasks /Change /TN "Microsoft\Office\Office Startup Maintenance" /Disable
```

### 命令行修复新发现

之前只试了 C2RClient（无效），本次发现两个新入口：

1. IntegratedOffice.exe — "C:\Program Files\Common Files\Microsoft Shared\ClickToRun\IntegratedOffice.exe" culture=zh-cn repair=Quick
2. Integrator.exe — "C:\Program Files\Microsoft Office\root\Integration\Integrator.exe" /I

这两个等效于 GUI 的"快速修复"，适合无法进入 GUI 的场景。
