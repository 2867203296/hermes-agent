---
name: vscode-project-setup
description: Ctrl+Shift+B一键编译运行看结果。VS Code项目tasks.json配置。
triggers:
  - 新建 C/C++/Java/Python 项目需要配置 VS Code
  - VS Code 按 Ctrl+Shift+B 只编译不运行
  - 用户说"直接看结果""一键运行"
  - 配置 tasks.json / launch.json
---

# VS Code 项目一键编译运行

## 核心原则

用户按 **Ctrl+Shift+B** 必须：编译 → 运行 → 终端直接显示输出，一步都不能多。

## 关键坑

1. **VS Code 用项目本地的 `.vscode/tasks.json`**，不是工作区根目录的。打开哪个目录的文件，就用哪个目录的 `.vscode/`。
2. **默认 C++ 扩展的任务只编译不运行** — 如果没有 tasks.json，VS Code 自动生成的任务只执行 g++/gcc，不执行生成的 exe。
3. 必须用 `&&` 把编译和运行串在**同一个 shell command** 里，否则 VS Code 会在不同终端里分开执行，用户看不到连续输出。
4. **${file} 变量取的是当前打开的文件路径** — 如果你在编译产物（如 `main.exe`、`Main.class`）上按 Ctrl+Shift+B，VS Code 会把这个产物路径传给构建任务，导致脚本收到不支持的文件类型。**必须打开源文件（.c/.cpp/.java/.py）再按 Ctrl+Shift+B。** 这是用户最容易犯的错误。排查：报错信息通常是 "不支持的文件类型: .class" 或 "No build task found" — 先检查用户打开的是不是源文件。

## tasks.json 模板

### C/C++ 项目（.c 用 gcc，.cpp 用 g++）

```json
{
    "version": "2.0.0",
    "tasks": [
        {
            "label": "C/C++: 编译运行",
            "type": "shell",
            "command": "D:\\sofeware\\mingw64\\bin\\g++.exe -g \"${file}\" -o \"${fileDirname}\\build\\${fileBasenameNoExtension}.exe\" && echo '--- 运行结果 ---' && \"${fileDirname}\\build\\${fileBasenameNoExtension}.exe\"",
            "group": { "kind": "build", "isDefault": true },
            "problemMatcher": ["$gcc"],
            "presentation": { "reveal": "always", "panel": "dedicated" }
        }
    ]
}
```

要点：
- `${file}` — 当前打开的文件
- `"${fileDirname}\\build\\"` — 编译产物放到 build 子目录，需要先 `mkdir -p build`
- `&& echo` — 分隔编译输出和程序输出，一眼看到结果
- `presentation.reveal: "always"` — 强制弹出终端面板
- `group.isDefault: true` — Ctrl+Shift+B 直接触发

如果项目同时有 .c 和 .cpp，用 `gcc` 处理 .c、`g++` 处理 .cpp。

### Java 项目

```json
{
    "label": "Java: 编译运行",
    "type": "shell",
    "command": "D:\\sofeware\\java\\bin\\javac.exe \"${file}\" && D:\\sofeware\\java\\bin\\java.exe -cp \"${fileDirname}\" \"${fileBasenameNoExtension}\"",
    "group": { "kind": "build", "isDefault": true },
    "presentation": { "reveal": "always", "panel": "dedicated" }
}
```

### Python 项目

```json
{
    "label": "Python: 运行",
    "type": "shell",
    "command": "D:\\sofeware\\python\\cpython-3.11-windows-x86_64-none\\python.exe \"${file}\"",
    "group": { "kind": "build", "isDefault": true },
    "presentation": { "reveal": "always", "panel": "dedicated" }
}
```

## 进阶方案：run.sh 调度器模式（推荐）

上面三种语言各自一个 tasks.json 任务，但只能一个任务设 `isDefault: true`，多语言项目需要手动选任务。更好的方案是**用一个 run.sh 脚本根据文件扩展名自动分流**，tasks.json 只需一个任务，Ctrl+Shift+B 对所有语言都 work。

原理：tasks.json 把 `${file}` 传给 run.sh，run.sh 用 `case "$ext"` 分流到对应的编译器+运行命令。

模板文件：
- `templates/dispatcher-tasks.json` — 单一构建任务，调用 run.sh
- `templates/run.sh` — 通用调度脚本，支持 .c/.cpp/.java/.py

配置步骤：
1. 把 `run.sh` 放到项目 `.vscode/` 目录
2. 把 `dispatcher-tasks.json` 内容复制到 `.vscode/tasks.json`
3. 打开任意源文件按 Ctrl+Shift+B，自动编译+运行

run.sh 的 Java 分支会自动检测 package 声明并正确设置 classpath，比简单模板更健壮。

## 环境路径（郑鑫的机器）

| 工具 | 路径 |
|------|------|
| GCC (C) | `D:\sofeware\mingw64\bin\gcc.exe` |
| G++ (C++) | `D:\sofeware\mingw64\bin\g++.exe` |
| GDB | `D:\sofeware\mingw64\bin\gdb.exe` |
| Java (JDK 21) | `D:\sofeware\java\bin\javac.exe` |
| Python 3.11 | `D:\sofeware\python\cpython-3.11-windows-x86_64-none\python.exe` |

## 模板文件

可直接复制到项目 `.vscode/` 目录：

- `templates/dispatcher-tasks.json` — **推荐** 调度器模式 tasks.json（单任务+run.sh 分流）
- `templates/run.sh` — **推荐** 通用调度脚本（支持 .c/.cpp/.java/.py，自动检测 Java package）
- `templates/cpp-tasks.json` — C/C++ 单语言项目模板
- `templates/java-tasks.json` — Java 单语言项目模板
- `templates/python-tasks.json` — Python 单语言项目模板

## 验证

配完后直接终端跑一次确认：

```bash
mkdir -p build && g++.exe -g main.cpp -o build/main.exe && ./build/main.exe
```

能在终端看到程序输出才算通。
