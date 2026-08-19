---
name: testing-master
description: 测试大师：属性测试+Hypothesis+集成测试+TDD+覆盖率.
triggers:
  - 测试 / testing / pytest
  - 属性测试 / Hypothesis
  - TDD / 测试驱动
  - 覆盖率 / coverage
---

# Testing Master

借鉴 Hypothesis (8.8k⭐) + OWASP + 业界最佳。

## 测试金字塔

```
       /\
      /E2E\      少量（关键流程）
     /------\
    /集成测试\    中等（模块交互）
   /----------\
  /  单元测试  \  大量（函数级）
 /--------------\
```

## 属性测试（Property-Based Testing）

传统测试：写具体输入 → 检查具体输出
属性测试：描述"什么属性永远成立" → 框架自动生成输入

```python
from hypothesis import given, strategies as st

# 传统：测试具体案例
def test_add():
    assert add(1, 2) == 3
    assert add(-1, 1) == 0

# 属性测试：描述"加法有什么属性"
@given(st.integers(), st.integers())
def test_add_commutative(a, b):
    assert add(a, b) == add(b, a)  # 交换律

@given(st.integers())
def test_add_identity(x):
    assert add(x, 0) == x  # 加0不变

@given(st.integers(), st.integers(), st.integers())
def test_add_associative(a, b, c):
    assert add(add(a, b), c) == add(a, add(b, c))  # 结合律
```

Hypothesis 会自动生成边界值：0、负数、极大值、None 等。

## pytest 进阶

```python
# fixture 作用域
@pytest.fixture(scope="function")  # 每个测试函数（默认）
@pytest.fixture(scope="class")     # 每个测试类
@pytest.fixture(scope="module")    # 每个模块
@pytest.fixture(scope="session")   # 整个测试会话

# mock
from unittest.mock import Mock, patch
@patch("module.external_api")
def test_with_mock(mock_api):
    mock_api.return_value = {"status": "ok"}
    result = my_function()  # 不会真的调外部API

# 并发测试
pytest -n auto  # 自动检测CPU核心数并行跑（需 pytest-xdist）

# 覆盖率
pytest --cov=src --cov-report=html
```

## TDD 三步循环

```
RED   → 写一个失败的测试
GREEN → 写最少代码让测试通过
REFACTOR → 重构代码，测试仍然通过
```

## 集成测试

```python
# 用真实数据库的测试
@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")  # 内存数据库
    create_tables(conn)
    yield conn
    conn.close()

def test_create_user(db):
    user = create_user(db, "郑鑫")
    assert get_user(db, user.id).name == "郑鑫"
```

## 测试反模式

```
✗ 测试实现细节而非行为
✗ 测试之间互相依赖
✗ 过度 mock（mock 了全世界但不知道真跑起来行不行）
✗ 只测 happy path
✓ 测试行为 + 边界 + 异常路径
```

## CI 集成

```yaml
- name: Test
  run: |
    pytest --cov=src --cov-report=xml --junitxml=report.xml
- name: Upload results
  uses: actions/upload-artifact@v4
  with: { name: test-results, path: report.xml }
```
