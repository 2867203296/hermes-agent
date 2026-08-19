# Windows 更新时 hermes.exe 锁定修复

## 症状

```
$ hermes update
...
error: failed to remove file `...\Scripts\hermes.exe`: 拒绝访问。 (os error 5)
 Git update failed: ... non-zero exit status 2.
 Falling back to ZIP download...
 (同样的错误再次出现)
```

ZIP 代码更新成功，`uv pip install -e .` 失败。重启 Hermes 提示 "interrupted install"，自动重试仍失败。

## 根因

Windows 对正在运行的 `.exe` 文件施加排他锁——无法删除、重命名、覆盖。`uv pip install` 先卸载旧版再安装新版，卸载步骤尝试删除 `hermes.exe` 触发 "拒绝访问"。

## 影响

- 代码已更新（ZIP 提取成功）
- 依赖可能未更新（pip install 失败）
- 可编辑安装的启动器是旧版，但因代码从源码加载，功能不受影响
- 下次 update 会再次遇到此问题

## 修复：三步走

### 第一步：手动更新元数据（Hermes 运行时即可操作）

```bash
SITE=~/hermes-agent/.venv/Lib/site-packages/
OLD_VER=0.18.0
NEW_VER=0.19.0

cd "$SITE"

# 1. 重命名 dist-info 目录
mv "hermes_agent-${OLD_VER}.dist-info" "hermes_agent-${NEW_VER}.dist-info"

# 2. 更新 METADATA 版本号
sed -i "s/Version: ${OLD_VER}/Version: ${NEW_VER}/" "hermes_agent-${NEW_VER}.dist-info/METADATA"

# 3. 重命名 editable 文件
mv "__editable__.hermes_agent-${OLD_VER}.pth" "__editable__.hermes_agent-${NEW_VER}.pth"

# 4. 更新 finder 文件名和内容
OLD_US="${OLD_VER//./_}"  # 0.18.0 → 0_18_0
NEW_US="${NEW_VER//./_}"  # 0.19.0 → 0_19_0
mv "__editable___hermes_agent_${OLD_US}_finder.py" "__editable___hermes_agent_${NEW_US}_finder.py"
sed -i "s/${OLD_VER}/${NEW_VER}/g" "__editable___hermes_agent_${NEW_US}_finder.py"
sed -i "s/${OLD_US}/${NEW_US}/g" "__editable___hermes_agent_${NEW_US}_finder.py"
```

### 第二步：修正 .pth 模块名（关键陷阱！）

`.pth` 文件调用 Python 模块名，**模块名中版本号必须用下划线**（点号是包分隔符）。

❌ 错误：
```
import __editable___hermes_agent_0.19.0_finder; ...
```

✅ 正确：
```
import __editable___hermes_agent_0_19_0_finder; __editable___hermes_agent_0_19_0_finder.install()
```

用 sed 替换时注意：先替换文件名中的 `_` → `_`（不变），内容中的版本号逐一检查。

验证：
```bash
python -m pip show hermes-agent
# 应显示 Version: 0.19.0，无 SyntaxError
```

### 第三步：退出 Hermes 后完整安装

关闭 Hermes，运行：
```
D:\Hermes\fix_hermes_exe.bat
```

脚本会执行 `uv pip install -e .` 替换锁定的 hermes.exe。完成后可删除该 bat。

## 为什么可编辑安装不受 exe 版本影响

`pip install -e .` 的 hermes.exe 是小型启动器：
1. 定位 venv 的 Python 解释器
2. 调用 `hermes_cli.main:main()`

代码从源码目录 `D:\Hermes\hermes-agent\hermes_cli\` 加载。入口点不变，旧启动器能跑新代码。

## 预防

无完美方案——Windows 文件锁定是固有限制。每次大版本更新都可能遇到。保留 `fix_hermes_exe.bat` 以备下次使用。
