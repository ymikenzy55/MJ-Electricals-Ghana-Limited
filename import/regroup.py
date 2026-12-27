"""Turn the flat item list into products with options (variants + attributes)."""
import json, re, os
from collections import OrderedDict

os.chdir(r"D:\MJ Electricals\import")
items = json.load(open("products.json"))

COLOUR = {"RED": "Red", "BLACK": "Black", "BLUE": "Blue", "BROWN": "Brown", "WHITE": "White", "GOLDEN": "Gold", "GOLD": "Gold",
          "GD": "Gold", "SILVER": "Silver", "SN": "Satin nickel", "BRONZE": "Bronze", "GREEN": "Green", "YELLOW": "Yellow",
          "BK": "Black", "WH": "White", "GY": "Grey", "GREY": "Grey", "AMBER": "Amber", "PINK": "Pink", "ORANGE": "Orange",
          "EARTH": "Green/Yellow (earth)", "CREAM": "Cream", "COFFE": "Coffee", "COFFEE": "Coffee", "CLEAR": "Clear"}
FINISH = {"CHROME": "Chrome", "ANTIQUE": "Antique", "WOODEN": "Wooden", "L/W": "L/W", "D/W": "D/W"}
LIGHT = {"WW": "Warm white", "DAY": "Daylight", "CW": "Cool white", "RGB": "RGB"}
SHAPES = re.compile(r"^(G|F|A|ST|C|T|AG)\d{2,3}$")
LYSHAPE = re.compile(r"^(?:LY|LED)-?([A-Z]{1,2}\d{2,3})$")
BASES = {"E27", "E14", "B22", "GU10", "GU5.3"}
ORDER = ["Series", "Shape", "Base", "Cores", "Size", "Wattage", "Rating", "Ways", "Phase", "Gangs", "Colour temperature",
         "Light colour", "Colour", "Finish", "Feature", "Code"]

def kelvin(t):
    n = int(t[:-1])
    if n == 65000: n = 6500
    return f"{n}K"

def ordered(a):
    return OrderedDict(sorted(a.items(), key=lambda kv: ORDER.index(kv[0]) if kv[0] in ORDER else 99))

def parse(item):
    a, core = OrderedDict(), []
    up = item.upper()
    for raw in re.split(r"\s+", item):
        T = raw.upper().strip("(),")
        if not T: continue
        if re.fullmatch(r"\d+(?:\.\d+)?W", T) and "PHASE" not in up: a["Wattage"] = T
        elif re.fullmatch(r"\d{4,5}K", T): a["Colour temperature"] = kelvin(T)
        elif T in BASES: a["Base"] = T
        elif re.fullmatch(r"\d+(?:\.\d+)?MM", T): a["Size"] = T[:-2] + " mm"
        elif re.fullmatch(r"\d+A", T): a["Rating"] = T
        elif SHAPES.match(T): a["Shape"] = T
        elif LYSHAPE.match(T): a["Shape"] = LYSHAPE.match(T).group(1)
        elif T in COLOUR: a["Colour"] = COLOUR[T]
        elif T in FINISH: a["Finish"] = FINISH[T]
        elif T in LIGHT: a["Light colour"] = LIGHT[T]
        else: core.append(raw)
    return a, " ".join(core).strip()

def title(s): return s.title() if s.isupper() else s

fam = OrderedDict()
def add(key, name, o, attrs):
    f = fam.setdefault(key, {"name": name, "group": o["group"], "brand": o["brand"], "icon": o["icon"], "members": []})
    f["members"].append((o, attrs))

for o in items:
    item, up = o["item"], o["item"].upper()
    full = f"{o['type']} {item}".upper()
    attrs, core = parse(item)
    typ = o["type"].upper()

    if o["group"] == "Cables" and "CABLE" in up and "FLEXIBLE" not in up:
        attrs.pop("Rating", None)
        if "SUN KABLO" in up: add("cable-sun", "Sun Kablo Single Core Cable", o, attrs)
        elif "MAX" in up: add("cable-max", "Max Single Core Cable", o, attrs)
        else: add("cable-plain", "Single Core Cable", o, attrs)
        continue
    if "FLEXIBLE" in up:
        m = re.search(r"(\d)C\s*X\s*([\d.]+)MM", up) or re.search(r"(\d)X([\d.]+)", up)
        a2 = OrderedDict()
        if m: a2["Cores"] = f"{m.group(1)} core"; a2["Size"] = f"{m.group(2)} mm"
        a2["Colour"] = "White"
        add("cable-flex", "White Flexible Cable", o, a2); continue
    if "MAIN SWITCH" in full or "PHASE SELECTOR" in full:
        brand = next((b for b in ("HAVELLS", "POWERTEC", "MJ", "MEM SHIELD", "REO", "ETN", "CRABTRESS") if b in full), None)
        pw = "Phase Selector" if "PHASE SELECTOR" in full else "Main Switch"
        a2 = OrderedDict()
        wm = re.search(r"(\d+)\s*(?:WAY|W)\b", up)
        if wm: a2["Ways"] = f"{wm.group(1)} way"
        if pw == "Main Switch" and "PHASE" in up: a2["Phase"] = "3 phase" if re.search(r"\b3\s*PHASE", up) else "Single phase"
        nm = (("Mem Shield" if brand == "MEM SHIELD" else brand if brand in ("MJ", "ETN") else brand.title()) + " " if brand else "") + pw
        add(f"ms-{brand}-{pw}", nm, o, a2); continue
    if "MCCB" in full:
        rt = re.search(r"(\d+)A", up)
        add("mccb", "Havells MCCB TP with Enclosure", o, OrderedDict([("Rating", rt.group(1) + "A")]) if rt else OrderedDict()); continue
    if "CHANGE OVER" in full or "ONLOAD" in full:
        brand = next((b for b in ("HAVELLS", "BRISTOL") if b in full), None)
        kind = "On/Off Load" if "OFFLOAD" in full else "On Load"
        rt = re.search(r"(\d+)A", up)
        add(f"co-{brand}-{kind}", f"{brand.title() + ' ' if brand else ''}{kind} Changeover Switch", o,
            OrderedDict([("Rating", rt.group(1) + "A")]) if rt else OrderedDict()); continue
    if typ in ("BULB", "LED BULB") and not re.search(r"MOSQUITO|SOLAR|MR 16|HALOGEN|GIXING|SPOTLIGHT|COLOURED|HOLDER", up) and ("Wattage" in attrs or "Base" in attrs):
        attrs.pop("Rating", None)
        if up.startswith("3U"): add("bulb-3u", "3U Energy Saving Bulb", o, attrs)
        else: add("bulb", "LED Bulb", o, attrs)
        continue
    if typ in ("SWITCH", "SOCKET", "BLACK SWITCH", "BLACK SOCKET", "COVER", "COOKER SOCKET") or re.match(r"^(T38|M7|B9)\b", up):
        series = next((x for x in ("B9", "M7", "T38") if re.search(r"\b" + x + r"\b", up)), None)
        black = "BLACK" in typ or re.search(r"\bBK\b", up)
        kind = "Socket" if "SOCKET" in full else ("Cover Plate" if typ == "COVER" else "Switch")
        a2 = OrderedDict()
        g = re.search(r"(\d)\s*GANG", up); w = re.search(r"(\d)\s*WAY", up); r_ = re.search(r"(\d+)\s*A\b", up)
        if g: a2["Gangs"] = g.group(1) + " gang"
        if w: a2["Ways"] = w.group(1) + " way"
        if r_: a2["Rating"] = r_.group(1) + "A"
        rest = re.sub(r"\b(B9|M7|T38|BK|SOCKET|SWITCH|COVER|BLACK)\b|\d+\s*(GANG|WAY|A)\b", " ", up)
        rest = re.sub(r"[^A-Z0-9+* ]", " ", rest); rest = re.sub(r"\s+", " ", rest).strip()
        if rest: a2["Feature"] = rest.capitalize()
        nm = f"{'Black ' if black else ''}{series + ' ' if series else ''}{kind}".strip()
        add(f"sw-{nm}", nm, o, a2); continue
    if core and len(core) >= 4 and any(c.isdigit() for c in core) and attrs:
        add(("model", o["group"], core.upper()), f"{title(o['type'])} {core}", o, attrs)
    else:
        add(("single", o["id"]), o["name"], o, attrs)

out = []
for key, f in fam.items():
    members = f["members"]
    labels = set(); variants = []
    for o, attrs in members:
        attrs = ordered(attrs)
        label = " · ".join(attrs.values()) or "Standard"
        if label in labels:
            attrs["Code"] = o["item"]; label = " · ".join(attrs.values())
        labels.add(label)
        variants.append({"variant_name": label, "sku": o["sku"], "barcode": o["barcode"], "attrs": dict(attrs),
                         "price": o["price"], "cost": o["cost"], "qty": o["qty"], "src": o["id"]})
    if len(variants) == 1 and isinstance(key, tuple) and key[0] == "model":
        f["name"] = members[0][0]["name"]
    out.append({"name": f["name"][:200], "group": f["group"], "brand": f["brand"], "icon": f["icon"], "variants": variants,
                "src_ids": [m[0]["id"] for m in members], "type": members[0][0]["type"], "items": [m[0]["item"] for m in members]})
json.dump(out, open("families.json", "w"), indent=1)
multi = [f for f in out if len(f["variants"]) > 1]
print(len(items), "items ->", len(out), "products;", len(multi), "with options,", sum(len(f["variants"]) for f in out), "variants")
