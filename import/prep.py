import pandas as pd, re, json

d = pd.read_pickle("raw.pkl")

RULES = [  # (regex on upper category, group, icon)
    (r"CONDUIT", "LED Conduit Lights", "conduit"),
    (r"CORNER", "Corner Lights", "wall"),
    (r"CEILING ROSE|PATTRESS|METAL BOX|CIRCULAR BOX|PVC PLASTIC BOX|COVER|TRUNKING|PIPES|BENDING SPRING|DOOR BELL", "Wiring Accessories", "box"),
    (r"FAN", "Fans", "fan"),
    (r"CEILING|SURFACE", "Ceiling & Surface Lights", "ceiling"),
    (r"GATE", "Gate Lights", "gate"),
    (r"WALL LIGHT|WALL IGHT|OUTSIDE WALL|HALF MOON|STAIRCASE", "Wall Lights", "wall"),
    (r"CENTER|CENTRE|CHANDELIER|HALL LIGHT", "Centre Lights & Chandeliers", "chandelier"),
    (r"BEDSIDE|BED SIDE|STUDY", "Table & Bedside Lamps", "lamp"),
    (r"PEND", "Pendant Lights", "pendant"),
    (r"STREET|STEET|FLOOD", "Street & Flood Lights", "flood"),
    (r"GARDEN|UNDERGROUND|POOL|STANDING|FLOOR|BOTTLE", "Garden & Outdoor Lights", "garden"),
    (r"SPOT", "Spotlights", "spot"),
    (r"BULB|LAMP HOLDER", "Bulbs & Lamp Holders", "bulb"),
    (r"PANEL", "Panel Lights", "panel"),
    (r"STRIP|ROBE|CONTROLLER|DRIVER", "Strip Lights & Drivers", "strip"),
    (r"FACTORY|STAGE", "Industrial & Stage Lights", "flood"),
    (r"MAIN SWITCH|CHANGE OVER|BREAKER|ARRESTOR|ARESTER|EARTH ROD", "Protection", "breaker"),
    (r"SOCKET|SWITCH", "Sockets & Switches", "socket"),
    (r"CABLE|KABLO|KABLE", "Cables", "cable"),
    (r"CLOCK|PEST|TRANSFORMER", "Home & Other Items", "clock"),
    (r"LIGHT", "Lighting", "bulb"),
]
FIX = {"PENDENT": "PENDANT", "IGHT": "LIGHT", "STEET": "STREET", "ARESTER": "ARRESTER", "CENTER": "CENTRE", "KABLE": "CABLE", "KABLO": "CABLE"}

def classify(cat):
    u = str(cat).upper().strip()
    for rx, grp, icon in RULES:
        if re.search(rx, u):
            return grp, icon
    return "Home & Other Items", "box"

def type_title(cat):
    u = str(cat).upper().strip()
    for k, v in FIX.items():
        u = re.sub(r"\b" + k + r"\b", v, u)
    return u.title().replace("Led ", "LED ").replace("Pvc", "PVC")

def brand_of(name, cat):
    u = (str(name) + " " + str(cat)).upper()
    if "SUN KABLO" in u or "SUN KABLE" in u: return "Sun Kablo"
    if "HAVELLS" in u: return "Havells"
    if "POWERTEC" in u: return "Powertec"
    return None

out, seen_bc = [], set()
for _, r in d.iterrows():
    pid = int(r["ID"])
    item = re.sub(r"\s+", " ", str(r["Item Name"]).strip())
    cat = str(r["Category"]).strip()
    grp, icon = classify(cat)
    tt = type_title(cat)
    first = tt.upper().split()[0] if tt else ""
    name = item if (first and first in item.upper()) or len(item) > 26 else f"{tt} {item}"
    name = name[:200]
    bc = str(r["Barcode"]).strip() if pd.notna(r["Barcode"]) else ""
    if bc.lower() in ("", "nan") or len(bc) > 64 or bc.upper() in seen_bc:
        bc = None
    else:
        seen_bc.add(bc.upper())
    specs = []
    for m in re.findall(r"\b\d+(?:\+\d+)?\s?W\b|\b\d{4}K\b|\bE27\b|\bB22\b|\bGU10\b|\b\d+\s?A\b|\b\d+\s?MM\b|\b\d+\s?INCH\b", item.upper()):
        specs.append(re.sub(r"\s+", "", m))
    price = float(r["rp"])
    ws = float(r["ws"])
    out.append({
        "id": pid, "name": name, "item": item, "type": tt, "group": grp, "icon": icon,
        "brand": brand_of(item, cat), "sku": f"MJ-{pid}", "barcode": bc,
        "price": price, "cost": ws if 0 < ws <= price else None, "qty": int(r["q"]), "specs": specs[:3],
    })

json.dump(out, open("products.json", "w"), indent=1)
from collections import Counter
print(len(out), Counter(o["group"] for o in out).most_common())
print(sum(1 for o in out if o["price"] == 0), "zero price;", sum(1 for o in out if o["barcode"]), "with barcode")
for o in out[:6] + out[700:704]:
    print(o["name"], "|", o["group"], "|", o["specs"], "|", o["price"], o["qty"])
