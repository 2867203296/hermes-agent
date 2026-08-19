# WPS Office 数据迁移记录

## 安装信息

- 安装路径：D:\sofeware\WPS Office\12.1.0.26895
- 版本：12.1.0.26895（个人版）
- 架构：x86

## 用户数据目录

| 目录 | 原始路径 | 迁移到 | 大小 |
|------|----------|--------|------|
| office6 | %APPDATA%\Kingsoft\office6 | D:\sofeware\cache\WPS\office6 | ~435MB |
| WPS Cloud Files | %LOCALAPPDATA%\Kingsoft\WPS Cloud Files | D:\sofeware\cache\WPS\WPS_Cloud_Files_Local | 少量 |

### office6 子目录（增长来源）

- backup/ — 自动备份（空）
- cache/ — 运行时缓存（~1MB）
- log/ — 日志（最大 171MB，主要增长源）
- kfpccomb/ — 金山组件数据（~5MB）
- OfficeSpace/ — 协作空间
- wpsdrive/ — WPS 云盘本地数据

### 进程

- wps.exe — 主程序（多实例）
- wpscloudsvr.exe — 云服务后台

## 注册表

- 主键：HKCU\SOFTWARE\Kingsoft\Office\6.0
- Common 键含 InstallRoot、Version 等基础信息
- 子模块：wps、et（表格）、wpp（演示）、pdf、ofd、wpscloudsvr
