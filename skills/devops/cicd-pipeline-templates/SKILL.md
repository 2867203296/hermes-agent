---
name: cicd-pipeline-templates
description: CI/CD 模板：GitHub Actions Python、测试、lint、构建发布.
triggers:
  - CI/CD / 持续集成
  - GitHub Actions / workflow
  - 自动化测试 / lint
  - Docker 构建 / 部署
---

# CI/CD 流水线模板

借鉴 actions/starter-workflows (12k⭐) + sdras/awesome-actions (28k⭐)。

## GitHub Actions 标准模板

### Python 项目（最常用）
```yaml
# .github/workflows/ci.yml
name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.11", "3.12"]

    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: ${{ matrix.python-version }}
        cache: 'pip'

    - name: Install dependencies
      run: |
        pip install --upgrade pip
        pip install ruff pytest pytest-cov
        pip install -r requirements.txt

    - name: Lint with ruff
      run: ruff check .

    - name: Test with pytest
      run: pytest --cov=src --cov-report=xml

    - name: Upload coverage
      uses: codecov/codecov-action@v4
      with:
        file: ./coverage.xml
```

### 构建产物 + 发布
```yaml
# .github/workflows/release.yml
name: Release

on:
  push:
    tags: ['v*']

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v4

    - name: Set up Python
      uses: actions/setup-python@v5
      with:
        python-version: '3.11'

    - name: Build package
      run: |
        pip install build
        python -m build

    - name: Upload to GitHub Release
      uses: softprops/action-gh-release@v2
      with:
        files: dist/*
```

## 关键 Actions 速查

| Action | 用途 |
|--------|------|
| actions/checkout@v4 | 检出代码 |
| actions/setup-python@v5 | 设置 Python |
| actions/cache@v4 | 缓存依赖 |
| actions/upload-artifact@v4 | 上传构建产物 |
| softprops/action-gh-release@v2 | 发布 GitHub Release |
| peaceiris/actions-gh-pages@v3 | 部署 GitHub Pages |

## Secrets 管理

永远不在 workflow 里写密钥！用 GitHub Secrets：
- `Settings → Secrets and variables → Actions`
- 引用：`${{ secrets.MY_SECRET }}`

## 触发策略

```yaml
on:
  push:
    branches: [main]           # main 分支 push 时触发
    paths:
      - 'src/**'                # 只关注 src 变更
  pull_request:
    branches: [main]
  schedule:
    - cron: '0 8 * * 1'        # 每周一早8点
  workflow_dispatch:            # 手动触发
```

## 环境部署

```yaml
deploy:
  needs: test
  runs-on: ubuntu-latest
  environment: production       # 需要审批才能执行
  steps:
    - run: ./deploy.sh
```

## 本地测试

在提交前可以用 act 在本地跑 workflow：
```bash
# 安装 act
choco install act-cli  # Windows
brew install act        # Mac

# 本地运行
act push
act -j test            # 只跑 test job
```
