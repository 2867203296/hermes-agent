# KiCad 国内下载与安装

## 下载源

**清华镜像（推荐）**：
```
https://mirrors.tuna.tsinghua.edu.cn/kicad/windows/stable/kicad-10.0.4-x86_64.exe
```

速度约 0.5MB/s（取决于宽带），比 GitHub 直连快 10 倍以上。

## 避坑

1. **不要用 GitHub 直连**：国内速度 ~0.037MB/s，922MB 需要 7 小时
2. **不要走代理**：清华镜像是国内服务器，代理反而绕路
3. **不要用 ghfast.top**：需要代理支持，代理挂了直接失败
4. **不用 Python urllib.urlretrieve 大文件**：容易在 98%+ 卡住不动

## 断点续传方案

如果下载中断，用 curl 续传：

```bash
curl -C - -L -o "D:/sofeware/cache/kicad-10.0.4-x86_64.exe" \
  "https://mirrors.tuna.tsinghua.edu.cn/kicad/windows/stable/kicad-10.0.4-x86_64.exe"
```

`-C -` 自动检测已下载部分继续，比重新下载快得多。

## 验证

```bash
stat "D:/sofeware/cache/kicad-10.0.4-x86_64.exe"
# 预期: Size: 966785896 (921MB)
```

## 安装

双击 exe 安装，默认路径即可。安装后 `pcbnew` Python 模块自动可用。

## 验证安装

**关键**：`pcbnew` 是 KiCad 内置模块，必须用 KiCad 自带的 Python，不能用系统 Python！

找到 KiCad Python 路径：
```bash
# Windows 默认路径，版本号可能有差异
ls "/c/Program Files/KiCad/10.0/bin/python.exe"
# 或
ls "/c/Program Files/KiCad/"*/bin/python.exe
```

验证：
```bash
"/c/Program Files/KiCad/10.0/bin/python.exe" -c "import pcbnew; print(pcbnew.Version())"
```

## MCP Server 配置关键

**config.yaml 的 command 必须指向 KiCad 自带的 Python，不能用系统 Python！**

```yaml
mcp_servers:
  kicad:
    command: "C:/Program Files/KiCad/10.0/bin/python.exe"  # KiCad 自带 Python
    args:
      - D:/Hermes/kicad-mcp-bridge/server.py
    timeout: 60
    connect_timeout: 30
```

如果用系统 Python（如 `D:/sofeware/python/...`），会报 `ModuleNotFoundError: No module named 'pcbnew'`，MCP server 静默启动失败，gateway 里看不到 kicad。这是最常见的配置错误。
