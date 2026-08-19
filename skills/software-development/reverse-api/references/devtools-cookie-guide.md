# DevTools Cookie 抓取 — 中文版 Edge 速查

## 一句话路径

F12 → 顶部标签栏 `>>` 展开 → **应用程序** → 左侧 Cookies → 点域名 → 右侧找 sessionid → 复制"值"列

## 常见翻车点

| 用户卡在哪 | 原因 | 解法 |
|-----------|------|------|
| 进了"源代码"标签 | 中文叫"源代码"（Sources），不是我们要的 | 退出，找 `>>` 展开菜单 |
| 左边只有"本地存储"没 Cookies | 还没展开 Cookie 树 | 点 Cookie 左边的三角箭头 |
| 右边表格里找不到 sessionid | 登录过期或选的域名不对 | 确认已登录，域名选 `jimeng.jianying.com` |
| 复制了 Name 列而不是 Value 列 | 表头前三列：Name / Value / Domain | 复制第二列 Value，不是第一列 Name |

## 其他服务 cookie 名

不同服务可能用不同名字存 token，常见的：
- `sessionid` — 即梦、豆包
- `token` / `access_token` — 部分自建系统
- `refresh_token` — 需配合 access_token 使用
