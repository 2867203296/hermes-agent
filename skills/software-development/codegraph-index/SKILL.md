---
name: codegraph-index
description: "增量代码索引：预建代码库结构图谱，自动同步变更，Agent 用索引代替反复探索文件系统。借鉴 colbymchenry/codegraph（★55k）的预索引模式。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
triggers:
  - "codebase"
  - "index"
  - "codegraph"
  - "project map"
  - "代码索引"
  - "项目结构"
  - "repo structure"
  - "what files"
  - "find in project"
  - "search codebase"
---

# CodeGraph Index — 增量代码索引

核心思想：**Agent 不需要反复探索文件系统——建一次索引，后续增量更新，查索引代替反复调工具。**

## 为什么需要这个

传统方式（浪费 token）：
```
Agent: ls dir/
Agent: search_files *.py
Agent: read_file a.py  # 看看里面有什么
Agent: read_file b.py  # 再看看
Agent: search_files "def foo"  # 找函数
```

索引方式（省 token）：
```
Agent: 查索引 → 知道 a.py 有 foo() 函数 → 直接 read_file a.py 第 45 行
```

**省 60-80% 的文件探索 token。**

---

## Phase 1: 首次建索引

### 执行命令

```bash
# 在项目根目录执行
cd /path/to/project

# 生成索引文件
python3 << 'PYEOF'
import json, os, ast
from pathlib import Path
from datetime import datetime

INDEX_FILE = ".hermes/codegraph.json"
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", ".cache", "dist", "build", ".next", ".tox", ".eggs", "*.egg-info"}

def should_skip(path_parts):
    for part in path_parts:
        if part in SKIP_DIRS or part.startswith("."):
            return True
    return False

def extract_python_symbols(filepath):
    """提取 Python 文件的类、函数、导入"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            tree = ast.parse(f.read())
        symbols = {"classes": [], "functions": [], "imports": []}
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                symbols["classes"].append(node.name)
            elif isinstance(node, ast.FunctionDef):
                symbols["functions"].append(node.name)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    symbols["imports"].append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                symbols["imports"].append(f"from {node.module}")
        return symbols
    except:
        return None

def build_index(root="."):
    root = Path(root).resolve()
    index = {
        "project_root": str(root),
        "updated_at": datetime.now().isoformat(),
        "total_files": 0,
        "languages": {},
        "tree": {},
        "symbols": {}
    }
    
    for filepath in root.rglob("*"):
        if filepath.is_file() and not should_skip(filepath.parts):
            rel_path = str(filepath.relative_to(root))
            ext = filepath.suffix
            
            # 统计
            index["total_files"] += 1
            lang = ext.lstrip(".") if ext else "unknown"
            index["languages"][lang] = index["languages"].get(lang, 0) + 1
            
            # 文件树
            parts = rel_path.replace("\\", "/").split("/")
            current = index["tree"]
            for part in parts[:-1]:
                if part not in current:
                    current[part] = {}
                current = current[part]
            current[parts[-1]] = {
                "size": filepath.stat().st_size,
                "mtime": datetime.fromtimestamp(filepath.stat().st_mtime).isoformat()
            }
            
            # 提取符号（仅 Python）
            if ext == ".py":
                symbols = extract_python_symbols(str(filepath))
                if symbols:
                    index["symbols"][rel_path] = symbols
    
    # 写入索引文件
    os.makedirs(root / ".hermes", exist_ok=True)
    with open(root / INDEX_FILE, 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=2, ensure_ascii=False)
    
    print(f"CodeGraph 索引完成：{index['total_files']} 个文件，{len(index['symbols'])} 个 Python 文件已解析符号")
    print(f"语言分布：{index['languages']}")
    print(f"索引文件：{root / INDEX_FILE}")

build_index()
PYEOF
```

### 产出物

`.hermes/codegraph.json`：
```json
{
  "project_root": "/path/to/project",
  "updated_at": "2026-06-28T19:00:00",
  "total_files": 42,
  "languages": {"py": 30, "yaml": 5, "md": 7},
  "tree": {
    "src": {
      "auth": {
        "login.py": {"size": 2048, "mtime": "..."},
        "middleware.py": {"size": 1024, "mtime": "..."}
      }
    }
  },
  "symbols": {
    "src/auth/login.py": {
      "classes": ["LoginHandler"],
      "functions": ["authenticate", "create_session"],
      "imports": ["hashlib", "jwt", "from models.user"]
    }
  }
}
```

---

## Phase 2: 增量更新

不用每次都重建整个索引。代码改了才更新。

### 方式 A：基于 git diff（推荐）

```bash
# 检查自上次索引以来哪些文件变了
LAST_INDEX=$(python3 -c "import json; print(json.load(open('.hermes/codegraph.json'))['updated_at'])")
git diff --name-only --diff-filter=ACMR $(git log --before="$LAST_INDEX" -1 --format=%H) HEAD 2>/dev/null | head -50
```

如果输出为空 → 索引是新的，直接用。
如果输出有文件 → 只更新这些文件的条目。

### 方式 B：基于 mtime（无 git 时）

```bash
# 找出比索引新的文件
python3 << 'PYEOF'
import json, os
from pathlib import Path
from datetime import datetime

INDEX_FILE = ".hermes/codegraph.json"
with open(INDEX_FILE) as f:
    index = json.load(f)

last_update = datetime.fromisoformat(index["updated_at"])
changed_files = []

root = Path(index["project_root"])
for rel_path, info in index.get("symbols", {}).items():
    filepath = root / rel_path
    if filepath.exists():
        mtime = datetime.fromtimestamp(filepath.stat().st_mtime)
        if mtime > last_update:
            changed_files.append(rel_path)

if changed_files:
    print(f"{len(changed_files)} 个文件已变更，需要增量更新")
    for f in changed_files:
        print(f"  {f}")
else:
    print("索引是最新的")
PYEOF
```

### 增量更新操作

```bash
# 只重建变更文件的条目
python3 << 'PYEOF'
import json, ast, os
from pathlib import Path
from datetime import datetime

INDEX_FILE = ".hermes/codegraph.json"
CHANGED_FILES = ["src/auth/login.py", "src/models/user.py"]  # 从上面获取

with open(INDEX_FILE) as f:
    index = json.load(f)

root = Path(index["project_root"])

for rel_path in CHANGED_FILES:
    filepath = root / rel_path
    if filepath.exists() and filepath.suffix == ".py":
        try:
            with open(filepath) as f:
                tree = ast.parse(f.read())
            symbols = {"classes": [], "functions": [], "imports": []}
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    symbols["classes"].append(node.name)
                elif isinstance(node, ast.FunctionDef):
                    symbols["functions"].append(node.name)
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        symbols["imports"].append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    symbols["imports"].append(f"from {node.module}")
            index["symbols"][rel_path] = symbols
            index["tree"][rel_path]["size"] = filepath.stat().st_size
            index["tree"][rel_path]["mtime"] = datetime.fromtimestamp(filepath.stat().st_mtime).isoformat()
        except:
            pass  # 非 Python 或解析失败，跳过
    elif not filepath.exists():
        # 文件已删除
        index["symbols"].pop(rel_path, None)
        index["tree"].pop(rel_path, None)

index["updated_at"] = datetime.now().isoformat()
with open(INDEX_FILE, 'w') as f:
    json.dump(index, f, indent=2, ensure_ascii=False)

print(f"增量更新完成，{len(CHANGED_FILES)} 个文件")
PYEOF
```

---

## Phase 3: 查索引（替代反复探索）

### 查文件结构

不用 `ls` / `search_files`，直接读索引：

```bash
# 查看 src/ 下所有文件
python3 -c "
import json
idx = json.load(open('.hermes/codegraph.json'))
tree = idx['tree']
# 找 src/ 下的文件
def find_in_tree(tree, prefix, path=''):
    results = []
    for name, val in tree.items():
        full = f'{path}/{name}' if path else name
        if full.startswith(prefix):
            if isinstance(val, dict) and 'size' in val:
                results.append(full)
            elif isinstance(val, dict):
                results.extend(find_in_tree(val, prefix, full))
    return results

for f in find_in_tree(tree, 'src'):
    print(f)
"

# 查某个函数在哪个文件
python3 -c "
import json
idx = json.load(open('.hermes/codegraph.json'))
target = 'authenticate'
for filepath, syms in idx['symbols'].items():
    if target in syms['functions'] or target in syms['classes']:
        print(f'{target} → {filepath}')
"
```

### 查项目语言分布

```bash
python3 -c "import json; idx=json.load(open('.hermes/codegraph.json')); print(idx['languages'])"
```

---

## Phase 4: 融入 Agent 工作流

### 会话启动时自动检查

每个会话开始，Agent 应该：

1. **检查索引是否存在**：
```bash
test -f .hermes/codegraph.json && echo "索引已存在" || echo "需要建索引"
```

2. **如果不存在 → 建索引**（Phase 1）
3. **如果存在 → 检查是否过期**（Phase 2 增量更新）
4. **用索引做初始探索**（Phase 3），而不是反复调 `search_files` / `ls`

### 典型使用场景

```
用户："在项目里找到所有处理认证的代码"

Agent 传统方式：
  search_files("auth") → 返回一堆文件名 → read_file 逐个看 → 判断是否相关

Agent 索引方式：
  查 codegraph.json → symbols 里有 authenticate → 定位到 src/auth/login.py → 直接 read_file 目标文件
```

---

## 与 repomap 的关系

| | repomap | codegraph-index |
|---|---|---|
| 定位 | 生成 LLM 可读的代码地图文本 | 生成结构化机器索引 |
| 更新 | 每次手动生成 | 增量自动更新 |
| 用途 | 注入 prompt 做上下文 | Agent 工具调用时快速查询 |
| 配合 | codegraph-index 建好 → repomap 直接读取索引生成地图 |

**最佳实践**：codegraph-index 做索引层，repomap 读取索引生成人类可读的地图文本。

---

## 注意事项

1. **索引文件不提交到 git**：`.hermes/codegraph.json` 应在 `.gitignore` 中
2. **首次建索引可能较慢**：大项目（>1000 文件）首次建索引需要 10-30 秒，之后增量更新秒级
3. **只索引源码**：排除 `node_modules`、`venv`、`dist` 等依赖/构建目录
4. **符号提取仅支持 Python**：未来可扩展到 TypeScript/Go/Rust

## 参考来源

- colbymchenry/codegraph（★55k）：Pre-indexed code knowledge graph 概念
- Hermes repomap 技能：代码地图生成
