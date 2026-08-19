# Windows 开发工具安装

## 核心原则

1. **优先 ZIP，不用 MSI**：MSI 自定义安装路径（INSTALLDIR）在静默模式下不可靠。ZIP 直接解压到目标目录，0 风险。**下载前告知用户格式选择，不要替用户做决定。**
2. **winget 仅用于发现**：`winget search` 找包名很准，但下载不走系统代理，国内基本不可用。
3. **Python + 代理直连下载**：唯一可靠的大文件下载方式。脚本支持断点续传 + 3 次重试。
4. **下载完立即清理残留**：切换方案后主动删掉无用文件（如 MSI），不要等用户催。
5. **下载中主动上报百分比**：用户问"好了吗"说明等太久了，主动报进度。

## 用户交互铁律

- 下载前先说格式（ZIP/MSI）和大小，让用户知道你选的什么
- 切换方案时主动说"把之前没用的删掉"并立即执行
- 下载失败不说"重新下"，说"上次没下完整，续传继续"
- 下载完成立即汇报进度百分比
- **用户说"好的好的"就是不耐烦，快速收尾**

## 失败路径快速诊断
- 下载完成立即汇报进度百分比

## 下载脚本

使用 `scripts/download.py`（断点续传 + 3次重试 + 代理）：

```bash
/d/sofeware/python/cpython-3.11-windows-x86_64-none/python.exe \
  "D:/sofeware/cache/download.py" \
  "https://下载URL" \
  "D:/sofeware/cache/文件名.zip"
```

### 关键 Pitfall

- **git-bash 下 `python` 指向 WindowsApps stub**，必须用完整绝对路径
- **terminal 后台传 `/d/...` 路径**会被 MSYS 转为 `D:\d\...`（路径重复），用 `"D:/..."` 格式 + 引号
- **`execute_code` 有 5 分钟超时**，大文件用 terminal 后台 + notify_on_complete
- **curl 在 git-bash 下 `-o /d/...` 写文件必失败**，用 Python urllib

## 2026-07-19 安装实录

### MinGW-w64 (GCC 16.1.0) ✅

- 安装路径：`D:\sofeware\mingw64`
- winget 包：`BrechtSanders.WinLibs.POSIX.MSVCRT`
- 下载 URL：`https://github.com/brechtsanders/winlibs_mingw/releases/download/16.1.0posix-14.0.0-msvcrt-r3/winlibs-x86_64-posix-seh-gcc-16.1.0-mingw-w64msvcrt-14.0.0-r3.zip` (260.8 MB)
- 验证：`gcc --version` → `16.1.0`, `g++ --version` → `16.1.0`

### JDK 21 (Temurin) ✅

- 安装路径：`D:\sofeware\java`
- 下载 URL：`https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.11+10/OpenJDK21U-jdk_x64_windows_hotspot_21.0.11_10.zip` (195.6 MB)
- ❌ MSI 静默安装到自定义路径失败（msiexec INSTALLDIR 不生效）
- 验证：`java -version` → `21.0.11`, `javac -version` → `21.0.11`

## ZIP 解压（去掉顶层目录）

```python
import zipfile, os
z = zipfile.ZipFile(r'D:\sofeware\cache\archive.zip')
top = z.namelist()[0].split('/')[0] + '/'
for f in z.namelist():
    if f == top: continue
    rel = f[len(top):]
    if not rel: continue
    dest = os.path.join(r'D:\sofeware\target', rel)
    if f.endswith('/'):
        os.makedirs(dest, exist_ok=True)
    else:
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with z.open(f) as src, open(dest, 'wb') as dst:
            dst.write(src.read())
```

## 环境变量配置

```powershell
[Environment]::SetEnvironmentVariable('Path', 
    [Environment]::GetEnvironmentVariable('Path', 'User') + 
    ';D:\sofeware\mingw64\bin;D:\sofeware\java\bin', 'User')
```

## winget 可用包速查

| 工具 | winget ID | 备注 |
|------|-----------|------|
| MinGW POSIX+MSVCRT | `BrechtSanders.WinLibs.POSIX.MSVCRT` | 最兼容，已安装 |
| MinGW POSIX+UCRT | `BrechtSanders.WinLibs.POSIX.UCRT` | Win10+ |
| JDK 21 | `EclipseAdoptium.Temurin.21.JDK` | ZIP 版手动下 |
