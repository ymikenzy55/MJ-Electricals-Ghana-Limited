import os, json, time, hashlib, httpx, sys
from concurrent.futures import ThreadPoolExecutor

env = {}
for line in open(r"D:\MJ Electricals\POS\backend\.env", encoding="utf8"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1); env[k] = v
CLOUD, KEY, SECRET = env["CLOUDINARY_CLOUD_NAME"], env["CLOUDINARY_API_KEY"], env["CLOUDINARY_API_SECRET"]
URL = f"https://api.cloudinary.com/v1_1/{CLOUD}/image/upload"
MAP = "urls.json"
urls = json.load(open(MAP)) if os.path.exists(MAP) else {}

def up(name):
    if name in urls: return
    pid = name[:-4]
    ts = str(int(time.time()))
    params = {"folder": "mj-products", "overwrite": "true", "public_id": pid, "timestamp": ts}
    to_sign = "&".join(f"{k}={params[k]}" for k in sorted(params)) + SECRET
    sig = hashlib.sha1(to_sign.encode()).hexdigest()
    for attempt in range(4):
        try:
            with open(os.path.join("img", name), "rb") as f:
                r = httpx.post(URL, data={**params, "api_key": KEY, "signature": sig}, files={"file": (name, f, "image/jpeg")}, timeout=90)
            if r.status_code == 200:
                u = r.json()["secure_url"]
                urls[name] = u.replace("/upload/", "/upload/f_auto,q_auto/")
                return
            err = r.text[:200]
        except Exception as e:
            err = str(e)
        time.sleep(2 * (attempt + 1))
    print("FAILED", name, err)

names = sorted(os.listdir("img"))
if len(sys.argv) > 1: names = names[: int(sys.argv[1])]
done = 0
with ThreadPoolExecutor(8) as ex:
    for _ in ex.map(up, names):
        done += 1
        if done % 200 == 0:
            json.dump(urls, open(MAP, "w")); print(done, flush=True)
json.dump(urls, open(MAP, "w"))
print("uploaded", len(urls), "of", len(names))
