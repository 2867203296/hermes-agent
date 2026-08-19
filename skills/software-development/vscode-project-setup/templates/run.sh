#!/usr/bin/env bash
# 通用"编译并运行"调度脚本 —— 由 .vscode/tasks.json 的默认构建任务调用
# 用法: bash run.sh <源文件绝对路径>   （Windows 或 POSIX 路径均可）

export PATH="/usr/bin:$PATH"

f="$(cygpath -u "$1")" || { echo "无法解析路径: $1"; exit 1; }
d="$(dirname "$f")"
base="${f%.*}"
ext="${f##*.}"

case "$ext" in
  c|C)
    /d/sofeware/mingw64/bin/gcc.exe -g -Wall "$f" -o "$base.exe" && "$base.exe"
    ;;
  cpp|cc|cxx|CPP|CC|CXX)
    /d/sofeware/mingw64/bin/g++.exe -g -Wall "$f" -o "$base.exe" && "$base.exe"
    ;;
  java)
    cls="$(basename "$base")"
    pkg="$(sed -n 's/^[[:space:]]*package[[:space:]]\+\([^;]*\);.*/\1/p' "$f" | head -1)"
    bd="$d/build"
    mkdir -p "$bd"
    /d/sofeware/java/bin/javac.exe -encoding UTF-8 -d "$bd" "$f" && /d/sofeware/java/bin/java.exe -cp "$bd" "${pkg:+$pkg.}$cls"
    ;;
  py|pyw)
    "/d/sofeware/python/cpython-3.11.15-windows-x86_64-none/python.exe" "$f"
    ;;
  *)
    echo "不支持的文件类型: .$ext（当前支持 .c .cpp .cc .cxx .java .py）"
    echo "提示: 确认你打开的是源文件而非编译产物（.class/.exe）"
    exit 1
    ;;
esac
