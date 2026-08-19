# Windows 开发环境检测

## 检测逻辑

按优先级搜索常见安装位置，支持：
- Python：uv 管理路径 + 系统路径
- C/C++：MinGW-w64、MSVC、Cygwin
- Java：Oracle JDK、Eclipse Temurin、Microsoft JDK

## 标准安装位置

| 工具 | 路径 | 版本 |
|------|------|------|
| Python | D:\sofeware\python\cpython-3.11-windows-x86_64-none\ | 3.11.15 |
| MinGW | D:\sofeware\mingw64\ | gcc 14.2.0 |
| JDK | D:\sofeware\java\ | Temurin 21 LTS |

## 检测脚本

保存在 `D:/Hermes/scripts/check_dev_env.py`，用法：
```bash
python D:/Hermes/scripts/check_dev_env.py
```

输出示例：
```
Python: 3.11.15 → D:\sofeware\python\...
C/C++: MinGW gcc 14.2.0 → D:\sofeware\mingw64\...
Java: Temurin 21 → D:\sofeware\java\...
```

## 下载源

MinGW-w64: winlibs GitHub Releases (ghfast.top 镜像)
JDK: Adoptium API (api.adoptium.net)
