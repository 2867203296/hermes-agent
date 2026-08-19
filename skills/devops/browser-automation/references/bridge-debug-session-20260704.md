# Bridge 调试实录 — 2026-07-04

## 背景

v0.18.0 更新后 mcp-chrome 工具全部不可用，报 `Failed to connect to MCP server`。

## 调试过程

### 第一轮：误判为 transport 协议问题

1. 发现 gateway 未加载 chrome（gateway_list_servers 无 chrome）
2. 测试 stdio server 直接调用 → 27 工具正常返回，但 `get_windows_and_tabs` 报 `Already connected to a transport`
3. 误以为是 bridge 的 HTTP server 协议不支持，折腾了 SSE / streamableHttp 两种 transport
4. 真相：bridge HTTP server（127.0.0.1:12306）只支持**单个 StreamableHTTP transport**，Edge 扩展已占用，第二个连接（gateway 或手动 stdio 测试）必定失败

### 第二轮：正确方案——stdio 模式

1. config 恢复 stdio 格式（`command` + `args`，不是 `url`）
2. gateway 启动 `mcp-server-stdio.js` 子进程 → 内部连接 bridge → 成功
3. 直接测试通过：`echo '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_windows_and_tabs","arguments":{}}}' | node mcp-server-stdio.js`
4. 返回 Edge 窗口和标签信息 → 链路通

### 第三轮：bridge 不稳定的根因

- bridge 进程由 Edge 扩展通过原生消息协议启动
- 扩展断开（Edge 关闭 / 扩展 idle）→ bridge 退出 → 12306 端口释放
- 扩展重连时 bridge 不一定自动重启（idle 不触发）
- 表现：`/reload` 后 chrome 加载，过一会 bridge 死，工具又报错

### 正确的诊断顺序

1. `curl -s http://127.0.0.1:12306/ping` → 确认 bridge 存活
2. 如果 bridge 死了 → 确认 Edge 在跑 → 等扩展自动重启或触发扩展活动
3. 如果 bridge 活着 → 检查 config 是 stdio 模式 → `/reload`
4. 如果都不行 → 降级用 Playwright

## 关键教训

- **不要反复改 config 再 /reload**——先诊断后动手
- **bridge 的 HTTP server 只有一个 transport**——URL/SSE 模式不适用
- **bridge 不稳定时果断用 Playwright**——无头模式稳定且功能覆盖大部分场景
- **修改 config.yaml 不能用 patch/yaml.dump**——用 Python 字符串替换
