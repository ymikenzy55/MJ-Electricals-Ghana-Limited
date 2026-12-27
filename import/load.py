import sys, json, os, httpx
sys.path.insert(0, r"D:\MJ Electricals\POS\backend")
os.chdir(r"D:\MJ Electricals\POS\backend")
from app.core.security import create_access_token

B = "http://127.0.0.1:8000/api/v1"
H = {"Authorization": "Bearer " + create_access_token("1")}
c = httpx.Client(timeout=60, headers=H)
IMP = r"D:\MJ Electricals\import"
prods = json.load(open(os.path.join(IMP, "products.json")))
urls = json.load(open(os.path.join(IMP, "urls.json")))
progress_path = os.path.join(IMP, "created.json")
created = json.load(open(progress_path)) if os.path.exists(progress_path) else {}
STOCK_BRANCH = 2  # Kumasi Central

assert c.get(B + "/categories").status_code == 200, "cannot reach POS API"
cats = {x["name"]: x["id"] for x in c.get(B + "/categories").json()}
for g in sorted({p["group"] for p in prods}):
    if g not in cats:
        r = c.post(B + "/categories", json={"name": g}); r.raise_for_status(); cats[g] = r.json()["id"]
brands = {x["name"]: x["id"] for x in c.get(B + "/brands").json()}
for b in sorted({p["brand"] for p in prods if p["brand"]}):
    if b not in brands:
        r = c.post(B + "/brands", json={"name": b}); r.raise_for_status(); brands[b] = r.json()["id"]

ok = skipped = failed = 0
for i, p in enumerate(prods):
    key = str(p["id"])
    if key in created: skipped += 1; continue
    i1, i2 = urls.get(f"{p['id']}-1.jpg"), urls.get(f"{p['id']}-2.jpg")
    if not (i1 and i2):
        print("missing images", key); failed += 1; continue
    specs = ", ".join(p["specs"])
    desc = f"{p['type']} model {p['item']}." + (f" {specs}." if specs else "") + " Supplied by MJ Electricals Ghana Limited, Kumasi."
    body = {
        "name": p["name"], "category_id": cats[p["group"]], "brand_id": brands.get(p["brand"]) if p["brand"] else None,
        "description": desc[:1000], "image_url": i1, "extra_images": [{"url": i2, "label": "Details"}],
        "is_published_to_website": p["price"] > 0 and p["qty"] > 0,
        "variants": [{"variant_name": "Standard", "sku": p["sku"], "barcode": p["barcode"], "unit": "pcs",
                      "cost_price": p["cost"], "selling_price": p["price"], "reorder_level": 2}],
        "initial_stock": p["qty"] if p["qty"] > 0 else None, "stock_branch_id": STOCK_BRANCH,
    }
    r = c.post(B + "/products", json=body)
    if r.status_code == 201:
        created[key] = r.json()["id"]; ok += 1
    elif r.status_code == 409 and p["barcode"]:
        body["variants"][0]["barcode"] = None
        r = c.post(B + "/products", json=body)
        if r.status_code == 201: created[key] = r.json()["id"]; ok += 1
        else: failed += 1; print("FAIL", key, r.status_code, r.text[:150])
    else:
        failed += 1; print("FAIL", key, r.status_code, r.text[:150])
    if (ok + failed) % 100 == 0:
        json.dump(created, open(progress_path, "w")); print(ok, failed, flush=True)
json.dump(created, open(progress_path, "w"))
print("created", ok, "skipped", skipped, "failed", failed)
