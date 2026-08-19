# cua-driver on Windows — Edge/Chrome 实操笔记

## 基本命令
```bash
hermes computer-use doctor   # 诊断
taskkill /F /IM cua-driver.exe  # 重启驱动(解决0x0截图)
```

## Edge 浏览器交互
- `list_apps` 显示 "- Microsoft Edge"，但 capture 用 `app="Edge"`
- `focus_app("Microsoft Edge")` / `focus_app("- Microsoft Edge")` 均失败
- 能 capture 窗口内容(标签栏/地址栏可见)
- **Chrome_WidgetWin_1 窗口类**：仅支持前台输入模式
  - 错误: "Background delivery is not available for target window class 'Chrome_WidgetWin_1'"
  - 这意味着 click/key/type 都需要前台模式(会抢用户焦点)
  - 这是 Chromium 安全策略，非 cua-driver bug

## 可用操作
| 操作 | Edge 窗口 | 桌面(explorer.exe) |
|------|----------|-------------------|
| capture | ✅ `app="Edge"` | ✅ `app="screen"` |
| 读 AX tree | ✅ | ✅ |
| click 任务栏 | N/A | ✅ |
| click 窗口内 | ❌ 需前台 | N/A |

## capture 故障排查
1. 0x0 截图 → `taskkill /F /IM cua-driver.exe` 重启
2. "no on-screen window" → 试不同的 app 名称(`Edge` vs `Microsoft Edge` vs `- Microsoft Edge`)
3. vision mode 失败 → 模型不支持图片(如 deepseek-v4-pro)，用 SOM 模式读 AX tree
