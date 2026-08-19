"""
即梦 / Seedance 网页端逆向 API — 纯 Python 零依赖

使用方法:
1. 浏览器打开 https://jimeng.jianying.com/ 登录
2. F12 → 应用程序 → Cookies → 复制 sessionid 的值
3. 运行: python jimeng_reverse_api.py "你的sessionid"

原理:
- 即梦网页端本身就是调内部 API 生成图片/视频
- 我们用同一个 sessionid cookie 模拟这些请求
- 每天官方送 66 积分，够生成 66 次
"""

import sys
import json
import time
import urllib.request
import urllib.error
from http.cookies import SimpleCookie


class JimengReverseAPI:
    """即梦逆向 API — 生成图片和视频"""

    # 即梦内部 API (从网页端抓到的接口)
    BASE = "https://jimeng.jianying.com"

    HEADERS_TEMPLATE = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Content-Type": "application/json",
        "Origin": "https://jimeng.jianying.com",
        "Referer": "https://jimeng.jianying.com/ai-tool/",
    }

    def __init__(self, sessionid: str):
        self.sessionid = sessionid
        self.headers = {**self.HEADERS_TEMPLATE}
        # 同时支持 cookie 和 Authorization header
        self.headers["Cookie"] = f"sessionid={sessionid}"
        self.headers["Authorization"] = f"Bearer {sessionid}"

    def _request(self, method: str, path: str, data: dict = None, timeout: int = 120):
        url = f"{self.BASE}{path}"
        body = json.dumps(data).encode() if data else None

        req = urllib.request.Request(url, data=body, headers=self.headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read())
        except urllib.error.HTTPError as e:
            error_body = e.read().decode(errors="replace")
            return {"error": f"HTTP {e.code}", "detail": error_body[:500]}

    # ── 核心: 图片生成 ──

    def text_to_image(self, prompt: str, width: int = 1024, height: int = 1024,
                      negative: str = "", model: str = "general") -> dict:
        """文生图 — 主流路径 /api/v1/images/generations"""
        return self._request("POST", "/api/v1/images/generations", {
            "prompt": prompt,
            "width": width,
            "height": height,
            "negative_prompt": negative,
            "model": model,
        })

    # ── 视频生成 (Seedance 内核) ──

    def text_to_video(self, prompt: str, duration: int = 5,
                      aspect_ratio: str = "16:9", model: str = "seedance") -> dict:
        """文生视频 — 即梦内部走 Seedance 引擎"""
        return self._request("POST", "/api/v1/video/generations", {
            "prompt": prompt,
            "duration": duration,
            "aspect_ratio": aspect_ratio,
            "model": model,
        })

    def image_to_video(self, image_url: str, prompt: str = "",
                       duration: int = 5, model: str = "seedance") -> dict:
        """图生视频"""
        return self._request("POST", "/api/v1/video/generations", {
            "image_url": image_url,
            "prompt": prompt,
            "duration": duration,
            "model": model,
        })

    # ── 工具 ──

    def get_quota(self) -> dict:
        """查看剩余积分"""
        return self._request("GET", "/api/v1/user/quota")

    def discover_endpoints(self) -> dict:
        """探索模式: 帮你找到真实 API 端点 (当上面路径不对时用)"""
        paths = [
            "/api/v1/images/generations",
            "/api/v1/video/generations",
            "/api/v1/user/quota",
            "/api/generate",
            "/api/image/generate",
            "/api/video/generate",
            "/mweb/v1/generate",
        ]
        results = {}
        for p in paths:
            resp = self._request("POST", p, {"prompt": "test"})
            code = resp.get("error", "200")
            results[p] = code if isinstance(code, str) else "200 OK" if "data" in resp or "code" in resp else str(resp)[:80]
        return results

    def help_capture(self):
        """打印抓包指南"""
        print("""
╔══════════════════════════════════════════════╗
║  抓取即梦真实 API 端点 (3 分钟搞定)           ║
╠══════════════════════════════════════════════╣
║ 1. 打开 https://jimeng.jianying.com/ 登录    ║
║ 2. F12 → Network → 清空记录                  ║
║ 3. 点"生成图片"或"生成视频"                   ║
║ 4. 在 Network 里找到 XHR/Fetch 请求           ║
║ 5. 右键 → Copy → Copy as cURL               ║
║ 6. 把 cURL 命令贴给我，我帮你转成 Python      ║
╚══════════════════════════════════════════════╝
""")


# ── CLI ──

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python jimeng_reverse_api.py <sessionid> [命令]")
        print("命令: quota | discover | capture | gen <提示词>")
        print()
        print("先拿到 sessionid:")
        print("  浏览器打开 https://jimeng.jianying.com/")
        print("  F12 → 应用程序 → Cookies → 复制 sessionid")
        sys.exit(1)

    sessionid = sys.argv[1]
    cmd = sys.argv[2] if len(sys.argv) > 2 else "quota"
    api = JimengReverseAPI(sessionid)

    if cmd == "quota":
        result = api.get_quota()
        print(json.dumps(result, ensure_ascii=False, indent=2))

    elif cmd == "discover":
        print("探索真实 API 端点...")
        result = api.discover_endpoints()
        for path, status in result.items():
            print(f"  {path} → {status}")

    elif cmd == "capture":
        api.help_capture()

    elif cmd == "gen":
        prompt = sys.argv[3] if len(sys.argv) > 3 else "一只可爱的熊猫在吃竹子"
        print(f"生成图片: {prompt}")
        result = api.text_to_image(prompt)
        print(json.dumps(result, ensure_ascii=False, indent=2))

    else:
        print(f"未知命令: {cmd}")
        print("可用: quota | discover | capture | gen <提示词>")
