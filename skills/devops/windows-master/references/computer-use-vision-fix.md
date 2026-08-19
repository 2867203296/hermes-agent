# computer_use 视觉模型修复

## 问题

所有 `computer_use(action="capture", mode="som"|"vision")` 截图均返回：

```
The vision API rejected the image.
Error code: 400 - unknown variant `image_url`, expected `text`
```

## 根因

Hermes 的 `auxiliary.vision` 配置指向了不支持图像的模型（如 deepseek-chat）。
该模型只接受 `text` 消息类型，不识别 `image_url` 格式，导致所有截图分析失败。

## 修复方案 A：阿里云百炼（推荐，本机已配置）

### 1. 安装百炼 CLI

```bash
# 要求 Node.js >= 22.12.0
npm install -g bailian-cli
npx skills add modelstudioai/cli --all -g
```

### 2. 配置 API Key

```bash
# 注意：阿里云国内直连，不要走代理！
unset https_proxy http_proxy HTTPS_PROXY HTTP_PROXY
bl auth login --api-key <你的API_Key>
```

获取 API Key：https://bailian.console.aliyun.com

### 3. 修改 Hermes config.yaml

在 `D:\Hermes\config.yaml` 中添加 bailian provider，并修改 auxiliary.vision：

```yaml
providers:
  bailian:
    base_url: https://dashscope.aliyuncs.com/compatible-mode/v1
    api_key: sk-xxxx
  deepseek:
    base_url: https://api.deepseek.com

auxiliary:
  vision:
    provider: bailian
    model: qwen3-vl-plus  # 最新视觉模型，思考/非思考双模式，视觉coding+空间感知
    base_url: ''
    api_key: ''
```

修改后重启 Hermes。

### 4. 验证

```python
import urllib.request, json
url = 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions'
headers = {
    'Content-Type': 'application/json',
    'Authorization': 'Bearer sk-xxxx'
}
data = {'model': 'qwen-vl-max', 'messages': [{'role': 'user', 'content': '回复：好'}]}
req = urllib.request.Request(url, data=json.dumps(data).encode(), headers=headers)
with urllib.request.urlopen(req, timeout=15) as resp:
    print(json.loads(resp.read())['choices'][0]['message']['content'])
```

注意：百炼 API 走国内直连，**不要走代理**，否则会返回 "fetch failed"。

### .env 环境变量方案（可选）

也可以用环境变量方式，不改 config.yaml：
```bash
export BAILIAN_API_KEY=sk-xxxx
```
然后在 config.yaml 中 `api_key: ''`，Hermes 会从环境变量读取。

## 修复方案 B：其他视觉模型

```yaml
auxiliary:
  vision:
    provider: openai       # 或 anthropic
    model: gpt-4o          # 或 claude-sonnet-4 等
    base_url: ''           # 第三方代理时填写
    api_key: ''
```

## 备选方案：盲操模式

如果短期无法配置视觉模型，用 `mode="ax"`（只读无障碍树，不需截图）：

```
computer_use(action="capture", mode="ax", app="screen")
```

这会返回可交互元素列表及坐标，但看不到实际画面。桌面图标在 AX 树中不显示，需依赖用户手动启动应用。

## 配置历史

- 2026-07-04：本机配置为 bailian + qwen3-vl-plus（从 qwen-vl-max 升级），API Key 末尾 133b
- 之前：deepseek-chat（不支持图像，导致所有截图 400）
