# VS Build Tools 安装验证

## 背景

VS Build Tools 只装命令行编译器（不含 IDE），装完没有图形界面，需手动验证。

## 验证流程

### 1. 用 vswhere 定位安装

```bash
"/c/Program Files (x86)/Microsoft Visual Studio/Installer/vswhere.exe" -latest -property installationPath
```

或直接找：`D:\Program Files (x86)\Microsoft Visual Studio\Build_Tools\`

### 2. 确认 vcvars64.bat 存在

```
<install>\VC\Auxiliary\Build\vcvars64.bat
```

### 3. 用 Python 子进程测试 cl.exe（推荐）

vswhere 输出为空不代表没装好，可能只是注册延迟。最终验证要直接跑 cl.exe。

Git Bash 里无法用 `call`（cmd 内置），`cmd /c` 嵌套引号容易出问题。用 Python subprocess + `shell=True` 最可靠：

```python
import subprocess

vcvars = r"D:\Program Files (x86)\Microsoft Visual Studio\Build_Tools\VC\Auxiliary\Build\vcvars64.bat"
result = subprocess.run(
    f'cmd /c "call "{vcvars}" && cl"',
    capture_output=True, timeout=30,
    encoding="gbk", errors="replace",
    shell=True
)
# 看是否输出 "Microsoft (R) C/C++ Optimizing Compiler"
```

### 4. 预期输出

```
Microsoft (R) C/C++ Optimizing Compiler Version 19.51.36248 for x64
版权所有(C) Microsoft Corporation。保留所有权利。
```

出现这行即验证通过。

## Pitfall

- vcvars64.bat 输出是 GBK 编码，subprocess 必须指定 `encoding="gbk"`
- `cmd /c "call "path" && cl"` 的引号嵌套很脆弱，`shell=True` 让 cmd 自己处理引号
- 不能直接搜 cl.exe 的 PATH——只有跑了 vcvars 之后 cl 才在 PATH 里
