"""Resumable download script with retry, for Windows dev tools.
Usage: python download.py <URL> <DEST_PATH>
Requires proxy at 127.0.0.1:7897 (Clash Verge).
Run via full Python path: D:/sofeware/python/.../python.exe D:/sofeware/cache/download.py URL DEST
"""
import urllib.request, os, sys, time

proxy = "http://127.0.0.1:7897"
proxy_handler = urllib.request.ProxyHandler({"http": proxy, "https": proxy})
opener = urllib.request.build_opener(proxy_handler)

url = sys.argv[1]
dest = sys.argv[2]
os.makedirs(os.path.dirname(dest), exist_ok=True)

existing = 0
if os.path.exists(dest):
    existing = os.path.getsize(dest)
    print(f"Resuming from {existing/1024/1024:.1f} MB")

max_retries = 3
for attempt in range(max_retries):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        if existing:
            req.add_header("Range", f"bytes={existing}-")
        with opener.open(req, timeout=30) as r:
            total = int(r.headers.get("Content-Length", 0)) + existing
            mode = 'ab' if existing else 'wb'
            with open(dest, mode) as f:
                while True:
                    chunk = r.read(65536)
                    if not chunk:
                        break
                    f.write(chunk)
                    existing += len(chunk)
                    if total:
                        pct = existing * 100 // total
                        print(f"\r  {existing/1024/1024:.1f}/{total/1024/1024:.1f} MB ({pct}%)", end="")
            print()
        actual = os.path.getsize(dest)
        print(f"Done: {actual/1024/1024:.1f} MB")
        break
    except Exception as e:
        print(f"\nAttempt {attempt+1} failed: {e}")
        if attempt < max_retries - 1:
            print("Retrying in 5s...")
            time.sleep(5)
        else:
            print("All retries exhausted")
            sys.exit(1)
