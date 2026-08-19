# Dreamina CLI 安装实录 (2026-07-04)

## 版本
- v1.4.10 (2026-06-26)
- 二进制大小: 30MB (Windows amd64)

## 安装命令
```bash
curl -fsSL https://jimeng.jianying.com/cli | bash
```
但 Windows git-bash 下 curl 直接 `-o` 写盘会报 `Failed to open file: No such file or directory`，即使目录已存在。这是 curl + MSYS 的已知兼容问题。

## Windows 安装正确姿势

**不要用 curl 直接下载**，用 Python urllib:

```python
import urllib.request
url = 'https://lf3-static.bytednsdoc.com/obj/eden-cn/psj_hupthlyk/ljhwZthlaukjlkulzlp/dreamina_cli_beta/dreamina_cli_windows_amd64.exe'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=120) as resp:
    data = resp.read()
with open('D:/Hermes/dreamina.exe', 'wb') as f:
    f.write(data)
```

**安装路径**: `D:/Hermes/dreamina.exe`（按用户要求不放 C 盘）

## 功能确认
```bash
$ dreamina.exe --help  # 正常输出
$ dreamina.exe login   # OAuth Device Flow, 需先安装
$ dreamina.exe user_credit  # 查积分余额
```

## 积分问题
- 网页端可能不主动弹出"领取每日积分"，积分是静默到账的
- 用 `dreamina.exe user_credit` 直接查余额最可靠
- 如果显示为 0，可能账号需要首次使用门槛，在网页端先生成一张图激活

## 支持的模型
- 图片: jimeng-image-5.0-lite, 4.7, 4.6, 4.5, 4.1, 4.0, 3.1, 3.0, 2.0-pro
- 视频: Seedance 2.0 Pro/Fast/Mini, Seedance 1.5 Pro
- 分辨率: 1K/2K/4K（取决于模型）
- 一次生成 1-10 张图（`generate_num` 参数）
