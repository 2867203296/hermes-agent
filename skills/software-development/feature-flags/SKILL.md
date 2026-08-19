---
name: feature-flags
description: 功能开关：灰度发布、A/B测试、Kill Switch、配置热更新.
triggers:
  - 功能开关 / 灰度发布
  - A/B 测试 / 金丝雀
  - Kill Switch
---

# 功能开关（Feature Flags）

## 为什么需要

```
不用开关：
新功能上线 → 全量用户 → 出Bug → 紧急回滚 → 30分钟

用开关：
新功能上线 → 5%用户 → 出Bug → 关开关 → 5秒
```

## 实现

```python
# 简单开关（配置文件）
class FeatureFlags:
    def __init__(self):
        self._flags = {
            "new_ui": False,
            "ai_search": True,
            "beta_feature": False,
        }

    def is_enabled(self, flag):
        return self._flags.get(flag, False)

    def toggle(self, flag, value):
        self._flags[flag] = value

# 按用户灰度
def is_enabled_for_user(feature, user_id):
    if feature == "new_ui" and int(user_id) % 100 < 10:
        return True  # 10% 用户看到
    return False

# 按比例灰度
import hashlib
def is_in_rollout(feature, user_id, percentage=10):
    h = hashlib.md5(f"{feature}:{user_id}".encode()).hexdigest()
    return int(h[:8], 16) % 100 < percentage
```

## 四种开关类型

```
发布开关：新功能上线时用，稳定后删除
实验开关：A/B 测试用，测完删除
运维开关：紧急关功能（Kill Switch），长期保留
权限开关：按用户等级开放，长期保留
```

## 最佳实践

```
1. 开关有生命周期（稳定后删除，不堆积）
2. 开关有负责人（谁加的，什么时候删）
3. 开关可监控（哪些用户看到了）
4. 默认安全（新开关默认关）
5. 不要嵌套开关（A开关里判断B开关 → 测试爆炸）
```

## Kill Switch

```
每个关键功能加一个 Kill Switch：
- 出问题秒级关闭
- 不影响其他功能
- 运维可控（不依赖开发）

例子：
if feature_flags.is_enabled("payment_gateway_v2"):
    process_v2()
else:
    process_v1()  # 回退到旧版
```
