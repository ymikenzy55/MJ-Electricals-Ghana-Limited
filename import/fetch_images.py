"""Download the chosen web photos, normalise them to 900x900 white-background JPEGs."""
import json, os, hashlib, io, sys
import httpx
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

os.chdir(r"D:\MJ Electricals\import")
res = json.load(open("results.json", encoding="utf8"))
plan = json.load(open("plan.json", encoding="utf8"))
os.makedirs("web", exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
     "Accept": "image/avif,image/webp,image/*,*/*;q=0.8"}

def key(u): return hashlib.md5(u.encode()).hexdigest()[:16]

def fetch(u):
    """Returns local path or None."""
    p = os.path.join("web", key(u) + ".jpg")
    if os.path.exists(p): return p
    try:
        ref = "https://" + u.split("/")[2] + "/"
        r = httpx.get(u, headers={**H, "Referer": ref}, timeout=20, follow_redirects=True)
        if r.status_code != 200 or len(r.content) < 4000: return None
        im = Image.open(io.BytesIO(r.content))
        im.load()
        if min(im.size) < 220: return None
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA"); bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[-1]); im = bg
        else:
            im = im.convert("RGB")
        im.thumbnail((860, 860), Image.LANCZOS)
        canvas = Image.new("RGB", (900, 900), "white")
        canvas.paste(im, ((900 - im.width) // 2, (900 - im.height) // 2))
        canvas.save(p, "JPEG", quality=86, optimize=True)
        return p
    except Exception:
        return None

# Build the candidate list per product
cand = {}  # product id -> list of candidate urls (priority order), and tier
tier = {}
for qi, ids in enumerate(plan["D"].values()):
    urls = [x[0] if isinstance(x, list) else x for x in res["D"].get(str(qi), [])]
    for i in ids:
        cand[i] = urls; tier[i] = "exact"
for gi, ids in enumerate(plan["G"].values()):
    pool = res["G"].get(str(gi), [])
    n = len(pool)
    for k, i in enumerate(ids):
        if n == 0: cand[i] = []; tier[i] = "none"; continue
        order = [pool[(2 * k + j) % n] for j in range(n)]
        cand[i] = order; tier[i] = "generic"

allurls = sorted({u for v in cand.values() for u in v[:8]})
print("candidate urls", len(allurls), flush=True)
ok = {}
with ThreadPoolExecutor(24) as ex:
    for n, (u, p) in enumerate(zip(allurls, ex.map(fetch, allurls))):
        if p: ok[u] = p
        if n % 300 == 0: print(n, len(ok), flush=True)
print("downloaded", len(ok), "of", len(allurls))

final = {}
for i, urls in cand.items():
    got = []
    for u in urls:
        if u in ok and ok[u] not in got:
            got.append(ok[u])
        if len(got) == 2: break
    final[i] = {"paths": got, "tier": tier[i]}
json.dump(final, open("final_web.json", "w"))
from collections import Counter
print(Counter((v["tier"], len(v["paths"])) for v in final.values()))
