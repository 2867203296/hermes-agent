# Hermes fallback 链：额度耗尽自动切下一个模型

## 场景
用户有多个免费额度模型（如阿里百炼 dashscope 的 deepseek-v4-flash / v4-pro / qwen3.7-flash 等），
希望主模型额度用完（API 返回 429 限流配额耗尽）时**自动**切到下一个，无需人工干预。

## 核心机制（Hermes 原生，非脚本监控）
config.yaml 里有专门的 **Fallback Model** 段（约第 747 行），触发条件：
- **429** 限流 / 配额耗尽（正是免费额度用光时百炼返回的状态码）
- **529** 过载
- **503** 服务错误
- 连接失败

主模型失败 → 按 fallback 链顺序逐个尝试下一个 → 全失败才报错。

## 推荐做法（方案A：CLI 命令）
```bash
hermes fallback add    # 弹模型选择器，逐个把免费模型加进链
hermes fallback list   # 确认顺序
hermes fallback remove # 删某个条目
hermes fallback clear  # 清空整条链
```
把免费模型按"优先用哪个→次之→兜底"顺序加进链即可。

⚠️ **`hermes fallback add` 只能一个一个弹选择器**，无法传入模型列表批量加。

## 推荐做法（方案B：批量直接改 config.yaml）★ 已验证最省事
`fallback_providers:` 就是个普通 YAML 列表，**一次写入多个条目即可批量加**，比 CLI 逐个弹选择器快得多。
同一 provider（百炼）内多模型切换完全可行，无需配额外 provider 条目：

```bash
python -c "
s = open('D:/Hermes/config.yaml', encoding='utf-8').read()
old = '''fallback_providers:
  - provider: custom:bailian
    model: qwen3.7-max-2026-05-17
  - provider: custom:bailian
    model: qwen3.7-max-2026-06-08'''
new = '''fallback_providers:
  - provider: custom:bailian
    model: qwen3.7-flash-2026-07-15
  - provider: custom:bailian
    model: qwen3.7-max-2026-05-17
  - provider: custom:bailian
    model: qwen3.7-max-2026-06-08
  - provider: custom:bailian
    model: deepseek-v4-flash
  - provider: custom:bailian
    model: deepseek-v4-pro'''
assert old in s, 'pattern not found'
open('D:/Hermes/config.yaml','w',encoding='utf-8').write(s.replace(old,new))
"
# 改后验证（铁律）
python -c "import yaml; yaml.safe_load(open('D:/Hermes/config.yaml',encoding='utf-8')); print('YAML OK')"
hermes fallback list    # 确认链顺序
```

⚠️ 因为 config.yaml 禁止 patch/write_file 编辑，必须走 terminal + Python 脚本（见 SKILL.md 第 7 节）。
⚠️ 用 `str.replace(old, new)` 且 old 带完整上下文（含 `fallback_providers:`）保证唯一命中，避免 `find()`+切片误伤。
⚠️ 改完 `/reload` 或重启网关生效。

## 备选做法（方案C：手写 config）
解开约第 747 行注释的 `fallback_model:`，填 provider + model。
⚠️ fallback 默认面向"别的 provider"（openrouter/kimi/nous 等内置 provider）。
若要在同一 provider（百炼）内多模型切换，直接走方案B改 `fallback_providers` 列表，比方案C省事。

## 关键注意（别踩坑）
1. **触发的是请求失败，不是"额度将尽"** —— 平时用 A，A 用完跳到 B 的预期成立（429 命中），
   但服务临时过载（529/503）也会触发跳转，可能造成非预期切换。
2. **Hermes 原生不做"余额监控"** —— 若想要"余额用到 X% 才切"这种精细控制，fallback 不满足，
   需额外脚本轮询 `bl usage free` / dashscope 余额接口。fallback 只是简单的失败降级。
3. 想确认百炼某模型是否真实存在/可用：
   ```bash
   curl -s "https://dashscope.aliyuncs.com/compatible-mode/v1/models" \
     -H "Authorization: Bearer $DASHSCOPE_API_KEY" | python -c "import sys,json; [print(m['id']) for m in json.load(sys.stdin)['data']]"
   ```
4. 百炼 dashscope 兼容模式直连测试：body 用文件 `-d @t.json` 传，避免内联引号转义坑（Git Bash 下更稳）。

## 验证模型连通性（一次性探针）
POST 到 `https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions`，
body `{"model":"<id>","messages":[{"role":"user","content":"hi"}],"max_tokens":10}`，
返回 choices[0] 即成功。max_tokens 太小会 `finish_reason:length`，属正常非报错。
百炼模型列表的确切 id（v4-flash / v4-pro / qwen3.7-flash）可用上面的 models 端点确认。