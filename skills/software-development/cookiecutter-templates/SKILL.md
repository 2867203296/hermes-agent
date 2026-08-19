---
name: cookiecutter-templates
description: 项目脚手架：Cookiecutter模板、项目生成器、最佳实践内置.
triggers:
  - 脚手架 / 模板
  - 项目生成 / cookiecutter
  - 快速开始 / 初始化
---

# 项目脚手架

## Cookiecutter

```bash
pip install cookiecutter

# 用别人的模板
cookiecutter https://github.com/tiangolo/full-stack-fastapi-template

# 用自己的模板
cookiecutter /path/to/my-template
```

## 创建模板

```
my-template/
├── cookiecutter.json        # 模板配置
└── {{cookiecutter.project_slug}}/
    ├── README.md
    ├── pyproject.toml
    ├── src/
    │   └── {{cookiecutter.package_name}}/
    │       └── __init__.py
    └── tests/
        └── __init__.py
```

```json
// cookiecutter.json
{
    "project_name": "My Project",
    "project_slug": "{{ cookiecutter.project_name.lower().replace(' ', '_') }}",
    "package_name": "{{ cookiecutter.project_slug.replace('-', '_') }}",
    "author": "郑鑫",
    "python_version": "3.11",
    "use_fastapi": true
}
```

```markdown
# {{cookiecutter.project_name}}

作者：{{cookiecutter.author}}
Python：{{cookiecutter.python_version}}

{% if cookiecutter.use_fastapi %}
## FastAPI 项目
...
{% endif %}
```

## 你的脚手架资产

```
卖这些：
1. FastAPI 项目脚手架（Python API 标准模板）
2. AI Agent 脚手架（LangChain + MCP 模板）
3. 嵌入式 C 项目脚手架（CMake + 测试）
4. KiCad 项目模板（STM32 最小系统）

每个脚手架 = 写一次卖 N 次 = ¥99-299/份
结合 workflow-productization 技能 → 直接变现
```

## 好脚手架的标准

```
1. 3 步跑起来（clone → install → run）
2. 测试能跑通
3. 有 README（含快速开始）
4. 配置清晰（环境变量/配置文件）
5. 开发/生产环境分离
6. 错误处理已配好
7. CI/CD 已配好
```
