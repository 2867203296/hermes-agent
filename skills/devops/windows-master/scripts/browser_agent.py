"""
Hermes 浏览器自动化 — Playwright + Edge 无头模式
用法:
  python browser_agent.py "搜索词"               # 百度搜索
  python browser_agent.py --url https://xxx.com  # 访问网页取内容
  python browser_agent.py --screenshot https://xxx.com  # 截图
"""
import sys
import json
import os
import urllib.parse


def main():
    from playwright.sync_api import sync_playwright

    args = sys.argv[1:]
    screenshot_mode = "--screenshot" in args

    if "--url" in args:
        idx = args.index("--url")
        url = args[idx + 1] if idx + 1 < len(args) else ""
    elif "--screenshot" in args and len(args) > 1:
        url = args[-1] if not args[-1].startswith("--") else "https://www.baidu.com"
    else:
        query = " ".join(a for a in args if not a.startswith("--"))
        if query:
            url = "https://www.baidu.com/s?wd=" + urllib.parse.quote(query)
        else:
            url = "https://www.baidu.com"

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                       "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0"
        )
        page = context.new_page()
        page.set_default_timeout(15000)

        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(2000)
            title = page.title()

            if screenshot_mode:
                out = "D:/Hermes/browser_screenshot.png"
                page.screenshot(path=out, full_page=True)
                print(json.dumps({
                    "success": True, "title": title, "url": url,
                    "screenshot": "D:/Hermes/browser_screenshot.png"
                }, ensure_ascii=False))
            else:
                try:
                    body = page.inner_text("body")
                except Exception:
                    body = page.content()[:3000]

                if "baidu.com/s?" in url:
                    results = []
                    for el in page.query_selector_all(".result, .c-container")[:5]:
                        try:
                            t = el.query_selector("h3 a, .t a")
                            title_text = t.inner_text().strip() if t else ""
                            d = el.query_selector(".c-abstract, .c-span-last")
                            desc = d.inner_text().strip()[:300] if d else ""
                            if title_text:
                                results.append({"title": title_text, "snippet": desc})
                        except Exception:
                            continue
                    print(json.dumps({
                        "success": True, "title": title,
                        "results": results,
                        "text": body[:1000]
                    }, ensure_ascii=False))
                else:
                    print(json.dumps({
                        "success": True, "title": title, "url": url,
                        "text": body[:3000]
                    }, ensure_ascii=False))

        except Exception as e:
            print(json.dumps({"success": False, "error": str(e)}, ensure_ascii=False))
        finally:
            browser.close()


if __name__ == "__main__":
    main()
