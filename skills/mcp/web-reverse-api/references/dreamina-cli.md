# dreamina CLI — 即梦官方命令行工具

## 发现

即梦（jimeng.jianying.com）提供官方 CLI 工具 `dreamina`，通过 `curl -s https://jimeng.jianying.com/cli | bash` 一键安装。

## 版本

当前版本 1.4.10 (2026-06-26)

## 下载地址

- Windows: `https://lf3-static.bytednsdoc.com/obj/eden-cn/psj_hupthlyk/ljhwZthlaukjlkulzlp/dreamina_cli_beta/dreamina_cli_windows_amd64.exe`
- macOS (Intel): `dreamina_cli_darwin_amd64`
- macOS (Apple): `dreamina_cli_darwin_arm64`
- Linux: `dreamina_cli_linux_amd64`

## 功能

- `dreamina login` — OAuth Device Flow 登录（浏览器扫码）
- `dreamina text2image --prompt="xxx"` — 文生图
- `dreamina image2image` — 图生图
- `dreamina text2video` — 文生视频 (Seedance)
- `dreamina image2video` — 图生视频
- `dreamina user_credit` — 查积分
- `dreamina query_result --submit_id=xxx` — 查异步任务结果
- `dreamina list_task` — 查历史任务
- 支持 Seedance 2.0 全系 (pro/fast/mini)
- 支持 4K 分辨率
- 一次 generate_num 1-10 张图

## 限制

- **需要 VIP 会员**：当前仅限高级或以上会员使用
- 普通用户用网页版（每日 66 积分）或逆向 API
- 安装后会在 `~/.dreamina_cli/` 生成 SKILL.md 供 AI Agent 使用
- 会自动注入 OpenClaw 规则到 TOOLS.md

## 适用场景

- VIP 用户快速批量生成
- AI Agent（Claude Code/Codex/Cursor）直接调用
- OpenClaw 工作流集成

## 与逆向 API 的关系

| 方案 | 优点 | 缺点 |
|------|------|------|
| dreamina CLI | 官方支持、功能全 | 需 VIP |
| Python 逆向 | 免费、可控 | 反爬风险、需维护 |
