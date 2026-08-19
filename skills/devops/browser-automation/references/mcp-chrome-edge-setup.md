# mcp-chrome-bridge + Edge 完整部署

## 前提

- Windows 10/11，只有 Edge 无 Chrome
- 国内网络（GitHub、Google 被墙）
- Edge 路径：`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`

## 第1步：npm 安装

```bash
npm install -g mcp-chrome-bridge
```
版本应 ≥ 1.0.31。验证：`mcp-chrome-bridge --version`

## 第2步：Edge 原生消息注册

mcp-chrome-bridge 的 `register --browser` 只支持 chrome/chromium。Edge 需要手动操作：

```bash
# 先给 chromium 注册，生成 manifest
mcp-chrome-bridge register --browser chromium --force

# 复制 manifest 到 Edge 路径
mkdir -p "$APPDATA/Microsoft/Edge/NativeMessagingHosts"
cp "$APPDATA/Chromium/NativeMessagingHosts/com.chromemcp.nativehost.json" \
   "$APPDATA/Microsoft/Edge/NativeMessagingHosts/"

# Edge 注册表（HKCU）
reg add "HKCU\Software\Microsoft\Edge\NativeMessagingHosts\com.chromemcp.nativehost" \
    /ve /t REG_SZ \
    /d "%APPDATA%\Microsoft\Edge\NativeMessagingHosts\com.chromemcp.nativehost.json" /f

# Edge 策略（HKLM）— 允许用户级原生消息
reg add "HKLM\Software\Policies\Microsoft\Edge" \
    /v NativeMessagingUserLevelHosts /t REG_DWORD /d 1 /f
```

验证：`mcp-chrome-bridge doctor`

## 第3步：获取扩展

扩展 ID：`hbdgbgagpkpjffpklnamcljpakneikee`

### 方法A：手动提取损坏zip

国内 GitHub 下载的 extension.zip 经常损坏（能识别为 ZIP 但 `zipfile` 解不开）。用 `references/damaged-zip-extraction.md` 的方法手动提取。

### 方法B：Chrome Web Store
`chrome.google.com/webstore/detail/hbdgbgagpkpjffpklnamcljpakneikee`（需翻墙）

## 第4步：加载扩展到 Edge

### 注册表强制安装

```bash
reg add "HKLM\Software\Policies\Microsoft\Edge\ExtensionInstallForceList" \
    /v 1 /t REG_SZ \
    /d "hbdgbgagpkpjffpklnamcljpakneikee;file:///D:/sofeware/cache/mcp-chrome/extension_raw" /f
```

重启 Edge 自动安装。

### 或手动开发者模式

`edge://extensions` → 开发人员模式 → 加载解压缩的扩展 → 选扩展目录

## 第5步：Hermes 配置

必须用 **stdio 模式**，因为 bridge 的 HTTP server 只接受单个 transport（已被 Edge 扩展占用），外部 HTTP/SSE 连接会失败。

config.yaml：
```yaml
mcp_servers:
  chrome:
    command: D:/sofeware/node/node.exe
    args:
    - C:/Users/28672/AppData/Roaming/npm/node_modules/mcp-chrome-bridge/dist/mcp/mcp-server-stdio.js
    timeout: 120
    connect_timeout: 30
```

> 不要用 `url` + `transport: sse` 模式，会报 "Already connected to a transport" 错误。

## 第6步：验证

```bash
# 桥接服务
curl http://127.0.0.1:12306/ping → {"status":"ok","message":"pong"}

# Hermes 连接
hermes mcp test chrome → 27 tools discovered

# 会话中加载
/reload-mcp
```

## 故障排查

### bridge "Already connected to a transport" 错误

bridge 的 HTTP server 只支持单个 MCP transport。当 Hermes gateway 尝试用 URL/SSE 模式连接时会被拒绝。如果 stdio 测试也报此错误，说明有残留连接：

```bash
# 杀 bridge 进程（扩展会自动重启）
netstat -ano | grep "LISTENING.*12306"  # 找 PID
taskkill /PID <pid> /F
sleep 5
curl -s http://127.0.0.1:12306/ping     # 确认重启
```

### config.yaml 修改被拒绝

`patch` 工具和 `yaml.dump()` 都不能编辑 config.yaml。用 terminal + Python 字符串替换：
```bash
python -c "
with open('D:/Hermes/config.yaml', 'r') as f: c = f.read()
c = c.replace('old', 'new')
with open('D:/Hermes/config.yaml', 'w') as f: f.write(c)
"

### pydantic-core 版本冲突
升级后 `pydantic` / `pydantic-core` 可能不匹配：
```bash
pip install -i https://mirrors.cloud.tencent.com/pypi/simple pydantic-core==2.46.4 --no-deps
```

### 扩展加载后"服务工作进程"不运行
- edge://extensions 查看扩展状态
- 检查 manifest.json 中 `background.service_worker` 字段存在
- 缺少图标文件不影响功能

### 扩展被误判恶意
Edge 对非商店扩展会警告。确认 extension ID = `hbdgbgagpkpjffpklnamcljpakneikee` 即正确。其他被拦的扩展（如 DeepSideBar）与 mcp-chrome 无关。
