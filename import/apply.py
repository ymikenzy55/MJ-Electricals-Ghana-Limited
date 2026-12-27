"""Upload chosen photos, replace the flat products with grouped ones, set stock to 50."""
import sys, os, json, time, hashlib, httpx
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, r"D:\MJ Electricals\POS\backend")
IMP = r"D:\MJ Electricals\import"
os.chdir(IMP)

env = {}
for line in open(r"D:\MJ Electricals\POS\backend\.env", encoding="utf8"):
    if "=" in line and not line.startswith("#"):
        k, v = line.strip().split("=", 1); env[k] = v
CLOUD, KEY, SECRET = env["CLOUDINARY_CLOUD_NAME"], env["CLOUDINARY_API_KEY"], env["CLOUDINARY_API_SECRET"]

fams = json.load(open("families.json", encoding="utf8"))
web = json.load(open("final_web.json"))
gen = json.load(open("urls.json"))
weburls = json.load(open("web_urls.json")) if os.path.exists("web_urls.json") else {}

# ---- pick images per family --------------------------------------------------
def pick(f):
    paths = []
    for sid in f["src_ids"]:
        for p in web.get(str(sid), {}).get("paths", []):
            if p not in paths: paths.append(p)
        if len(paths) >= 2: break
    return paths[:2]

need = sorted({p for f in fams for p in pick(f)})
def up(path):
    if path in weburls: return
    pid = "w-" + os.path.basename(path)[:-4]
    ts = str(int(time.time()))
    params = {"folder": "mj-products", "overwrite": "true", "public_id": pid, "timestamp": ts}
    sig = hashlib.sha1(("&".join(f"{k}={params[k]}" for k in sorted(params)) + SECRET).encode()).hexdigest()
    for attempt in range(4):
        try:
            with open(path, "rb") as fh:
                r = httpx.post(f"https://api.cloudinary.com/v1_1/{CLOUD}/image/upload", data={**params, "api_key": KEY, "signature": sig},
                               files={"file": (pid + ".jpg", fh, "image/jpeg")}, timeout=90)
            if r.status_code == 200:
                weburls[path] = r.json()["secure_url"].replace("/upload/", "/upload/f_auto,q_auto/"); return
        except Exception:
            pass
        time.sleep(2 * (attempt + 1))
    print("upload failed", path)

print("uploading", len(need), "photos", flush=True)
with ThreadPoolExecutor(8) as ex:
    for n, _ in enumerate(ex.map(up, need)):
        if n % 200 == 0:
            json.dump(weburls, open("web_urls.json", "w")); print(n, flush=True)
json.dump(weburls, open("web_urls.json", "w"))

# ---- POS API ---------------------------------------------------------------------
os.chdir(r"D:\MJ Electricals\POS\backend")
from app.core.security import create_access_token
B = "http://127.0.0.1:8000/api/v1"
c = httpx.Client(timeout=120, headers={"Authorization": "Bearer " + create_access_token("1")})
os.chdir(IMP)

old = list(json.load(open("created.json")).values())
if os.path.exists("deleted_old.flag") is False and old:
    dele = arch = 0
    for i in range(0, len(old), 200):
        r = c.post(B + "/products/bulk-delete", json={"ids": old[i:i + 200]}); r.raise_for_status()
        dele += r.json()["deleted"]; arch += r.json()["archived"]
    print("old products deleted", dele, "archived", arch, flush=True)
    open("deleted_old.flag", "w").write("1")

cats = {x["name"]: x["id"] for x in c.get(B + "/categories").json()}
brands = {x["name"]: x["id"] for x in c.get(B + "/brands").json()}
progress = json.load(open("created2.json")) if os.path.exists("created2.json") else {}
ok = fail = 0
for idx, f in enumerate(fams):
    key = str(idx)
    if key in progress: continue
    paths = pick(f)
    imgs = [weburls[p] for p in paths if p in weburls]
    if not imgs:  # fall back to the generated card so the product is never image-less
        first = f["src_ids"][0]
        imgs = [u for u in (gen.get(f"{first}-1.jpg"),) if u]
    attrs_summary = {}
    for v in f["variants"]:
        for k, val in v["attrs"].items():
            if k != "Code": attrs_summary.setdefault(k, [])
            if k != "Code" and val not in attrs_summary[k]: attrs_summary[k].append(val)
    desc = f"{f['type'].title()} from MJ Electricals Ghana Limited, Kumasi."
    if len(f["variants"]) > 1 and attrs_summary:
        desc += " Choose your " + ", ".join(k.lower() for k in list(attrs_summary)[:4]) + " below."
    if f["brand"] and f["brand"] not in f["name"]:
        desc = f"{f['brand']} " + desc
    body = {
        "name": f["name"], "category_id": cats.get(f["group"]), "brand_id": brands.get(f["brand"]) if f["brand"] else None,
        "description": desc[:1000], "image_url": imgs[0] if imgs else None,
        "extra_images": [{"url": u, "label": "More views"} for u in imgs[1:2]],
        "is_published_to_website": any(v["price"] > 0 for v in f["variants"]),
        "variants": [{"variant_name": v["variant_name"][:250], "sku": v["sku"], "barcode": v["barcode"], "unit": "pcs",
                      "cost_price": v["cost"], "selling_price": v["price"], "reorder_level": 5, "attributes": v["attrs"]} for v in f["variants"]],
        "initial_stock": 50, "stock_branch_id": 2,
    }
    r = c.post(B + "/products", json=body)
    if r.status_code == 409:  # duplicate barcode: retry without barcodes
        for v in body["variants"]: v["barcode"] = None
        r = c.post(B + "/products", json=body)
    if r.status_code == 201:
        progress[key] = r.json()["id"]; ok += 1
    else:
        fail += 1; print("FAIL", idx, f["name"], r.status_code, r.text[:160])
    if (ok + fail) % 100 == 0:
        json.dump(progress, open("created2.json", "w")); print("created", ok, "failed", fail, flush=True)
json.dump(progress, open("created2.json", "w"))
print("created", ok, "failed", fail)

r = c.post(B + "/inventory/bulk-set", json={"quantity": 50, "reason": "Opening stock set to 50 for every product"})
print("stock", r.status_code, r.text[:200])
