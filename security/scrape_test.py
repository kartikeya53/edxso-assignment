"""Run ONLY against your own local stack. Usage: KEY=... python security/scrape_test.py"""
import os, time, collections, urllib.request as u, urllib.error
BASE = "http://localhost:8000"
def hit(path, key=None):
    try: return u.urlopen(u.Request(BASE + path, headers={"X-API-Key": key} if key else {}), timeout=5).status
    except urllib.error.HTTPError as e: return e.code
for name, path, key in [("page", "/", None), ("api with key", "/api/jobs/x", os.environ["KEY"]), ("api bad key", "/api/jobs/x", "wrong")]:
    t = time.time()
    print(name, dict(collections.Counter(hit(path, key) for _ in range(200))), f"{time.time()-t:.1f}s")
