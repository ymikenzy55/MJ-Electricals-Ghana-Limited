import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from concurrent.futures import ProcessPoolExecutor

W = 1800  # supersampled canvas, saved at 900
OUT = "img"
FB = r"C:\Windows\Fonts\segoeuib.ttf"
FR = r"C:\Windows\Fonts\segoeui.ttf"

PAL = {  # group -> (top, bottom, accent)
    "Ceiling & Surface Lights": ("#0B1B7A", "#1E3A8A", "#FBBF24"),
    "Pendant Lights": ("#4C1D95", "#6D28D9", "#FCD34D"),
    "LED Conduit Lights": ("#064E3B", "#047857", "#FDE68A"),
    "Wall Lights": ("#7C2D12", "#B45309", "#FEF3C7"),
    "Corner Lights": ("#831843", "#BE185D", "#FDE68A"),
    "Centre Lights & Chandeliers": ("#1E1B4B", "#3730A3", "#FCD34D"),
    "Gate Lights": ("#134E4A", "#0F766E", "#FDE68A"),
    "Table & Bedside Lamps": ("#78350F", "#B45309", "#FDE68A"),
    "Garden & Outdoor Lights": ("#14532D", "#15803D", "#FEF08A"),
    "Fans": ("#0C4A6E", "#0369A1", "#E0F2FE"),
    "Bulbs & Lamp Holders": ("#713F12", "#CA8A04", "#FFFBEB"),
    "Sockets & Switches": ("#1F2937", "#374151", "#93C5FD"),
    "Protection": ("#7F1D1D", "#B91C1C", "#FECACA"),
    "Spotlights": ("#312E81", "#4F46E5", "#FDE68A"),
    "Street & Flood Lights": ("#0F172A", "#1E293B", "#FDE047"),
    "Panel Lights": ("#155E75", "#0E7490", "#CFFAFE"),
    "Cables": ("#111827", "#374151", "#F87171"),
    "Wiring Accessories": ("#3F3F46", "#52525B", "#FDBA74"),
    "Strip Lights & Drivers": ("#581C87", "#9333EA", "#F5D0FE"),
    "Home & Other Items": ("#1E3A8A", "#2563EB", "#BFDBFE"),
    "Industrial & Stage Lights": ("#1C1917", "#44403C", "#FDE047"),
    "Lighting": ("#0B1B7A", "#1E3A8A", "#FBBF24"),
}

def font(path, size):
    return ImageFont.truetype(path, size)

def hexrgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def gradient(top, bot):
    a, b = hexrgb(top), hexrgb(bot)
    img = Image.new("RGB", (W, W))
    px = ImageDraw.Draw(img)
    for y in range(W):
        t = y / (W - 1)
        px.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
    return img

# ------------------------------- icon drawing -------------------------------
class Pen:
    def __init__(self, d, cx, cy, s, fg, acc, w):
        self.d, self.cx, self.cy, self.s, self.fg, self.acc, self.w = d, cx, cy, s, fg, acc, w
    def p(self, x, y): return (self.cx + x * self.s, self.cy + y * self.s)
    def line(self, pts, col=None, w=None):
        col = col or self.fg; w = w or self.w
        P = [self.p(*q) for q in pts]
        self.d.line(P, fill=col, width=int(w), joint="curve")
        for q in (P[0], P[-1]):
            self.d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=col)
    def rect(self, x0, y0, x1, y1, fill=None, r=0.05, outline=True):
        a, b = self.p(x0, y0), self.p(x1, y1)
        self.d.rounded_rectangle([a, b], radius=r * self.s, outline=self.fg if outline else None, width=int(self.w), fill=fill)
    def circle(self, x, y, r, fill=None, outline=True, col=None):
        c = self.p(x, y); rr = r * self.s
        self.d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=fill, outline=(col or self.fg) if outline else None, width=int(self.w))
    def poly(self, pts, fill=None, outline=True):
        P = [self.p(*q) for q in pts]
        if fill: self.d.polygon(P, fill=fill)
        if outline: self.d.line(P + [P[0]], fill=self.fg, width=int(self.w), joint="curve")
    def rays(self, x, y, r0, r1, a0, a1, n):
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1))
            self.line([(x + r0 * math.cos(a), y + r0 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], col=self.acc, w=self.w * 0.8)

def i_bulb(p):
    p.circle(0, -0.18, 0.5, fill=None); p.circle(0, -0.18, 0.5, outline=False)
    p.line([(-0.22, 0.28), (-0.25, 0.42), (0.25, 0.42), (0.22, 0.28)])
    p.rect(-0.22, 0.42, 0.22, 0.56, r=0.04); p.rect(-0.16, 0.56, 0.16, 0.7, r=0.04)
    p.line([(-0.16, 0.05), (-0.08, -0.15), (0, 0.05), (0.08, -0.15), (0.16, 0.05)], col=p.acc)
    p.rays(0, -0.18, 0.62, 0.86, 200, 340, 7)
def i_ceiling(p):
    p.rect(-0.5, -0.75, 0.5, -0.62, r=0.03)
    p.d.pieslice([*p.p(-0.62, -0.4), *p.p(0.62, 0.42)], 0, 180, outline=p.fg, width=int(p.w))
    p.line([(-0.62, 0.0), (0.62, 0.0)])
    p.rays(0, 0.05, 0.42, 0.7, 40, 140, 5)
def i_conduit(p):
    p.rect(-0.85, -0.3, 0.85, 0.1, r=0.2); p.line([(-0.6, -0.1), (0.6, -0.1)], col=p.acc)
    p.line([(-0.6, -0.3), (-0.6, -0.5)]); p.line([(0.6, -0.3), (0.6, -0.5)])
    p.rays(0, 0.12, 0.2, 0.5, 40, 140, 7)
def i_wall(p):
    p.rect(-0.75, -0.55, -0.45, 0.55, r=0.05)
    p.line([(-0.45, 0.0), (-0.2, 0.0)])
    p.d.pieslice([*p.p(-0.25, -0.5), *p.p(0.6, 0.5)], 90, 270, outline=p.fg, width=int(p.w))
    p.d.pieslice([*p.p(-0.25, -0.5), *p.p(0.6, 0.5)], 270, 90, outline=p.fg, width=int(p.w))
    p.rays(0.72, 0.0, 0.1, 0.32, -50, 50, 5)
def i_chandelier(p):
    p.line([(0, -0.85), (0, -0.35)]); p.circle(0, -0.3, 0.09, outline=True)
    p.d.arc([*p.p(-0.8, -0.35), *p.p(0.8, 0.6)], 20, 160, fill=p.fg, width=int(p.w))
    for x in (-0.66, -0.33, 0, 0.33, 0.66):
        y = 0.42 + 0.22 * (1 - abs(x) / 0.66) * 0.0
        yy = 0.18 + 0.32 * (1 - (x / 0.8) ** 2) ** 0.5 * 0.9
        p.line([(x, yy), (x, yy + 0.16)]); p.circle(x, yy + 0.3, 0.12, fill=p.acc)
def i_lamp(p):
    p.poly([(-0.42, -0.62), (0.42, -0.62), (0.62, -0.05), (-0.62, -0.05)])
    p.line([(0, -0.05), (0, 0.55)]); p.d.ellipse([*p.p(-0.4, 0.55), *p.p(0.4, 0.72)], outline=p.fg, width=int(p.w))
    p.line([(0.0, -0.4), (0.0, -0.25)], col=p.acc)
def i_pendant(p):
    p.line([(0, -0.9), (0, -0.4)])
    p.d.pieslice([*p.p(-0.62, -0.45), *p.p(0.62, 0.45)], 180, 360, outline=p.fg, width=int(p.w))
    p.line([(-0.62, 0.0), (0.62, 0.0)]); p.circle(0, 0.15, 0.12, fill=p.acc, outline=False)
    p.rays(0, 0.1, 0.3, 0.6, 50, 130, 5)
def i_flood(p):
    p.rect(-0.7, -0.4, 0.5, 0.3, r=0.06)
    for x in (-0.4, -0.1, 0.2): p.line([(x, -0.32), (x, 0.22)], w=p.w * 0.6)
    p.line([(-0.1, 0.3), (-0.1, 0.55)]); p.line([(-0.4, 0.55), (0.2, 0.55)])
    p.rays(0.6, -0.05, 0.1, 0.36, -50, 50, 5)
def i_garden(p):
    p.rect(-0.3, -0.75, 0.3, -0.25, r=0.05); p.line([(-0.3, -0.25), (0, -0.05), (0.3, -0.25)])
    p.line([(0, -0.05), (0, 0.65)]); p.line([(-0.5, 0.65), (0.5, 0.65)])
    p.line([(-0.15, -0.6), (0.15, -0.6)], col=p.acc); p.line([(-0.15, -0.45), (0.15, -0.45)], col=p.acc)
def i_gate(p):
    p.rect(-0.35, 0.0, 0.35, 0.75, r=0.03); p.line([(-0.45, 0.0), (0.45, 0.0)])
    p.rect(-0.28, -0.6, 0.28, 0.0, r=0.05); p.line([(-0.12, -0.5), (-0.12, -0.1)], col=p.acc); p.line([(0.12, -0.5), (0.12, -0.1)], col=p.acc)
    p.poly([(-0.36, -0.6), (0, -0.85), (0.36, -0.6)], outline=True)
def i_spot(p):
    p.poly([(-0.55, -0.35), (-0.05, -0.55), (0.15, -0.05), (-0.35, 0.15)])
    p.poly([(0.05, -0.0), (0.85, 0.55), (0.6, 0.75), (-0.05, 0.2)], outline=False)
    p.line([(0.15, -0.05), (0.8, 0.45)], col=p.acc); p.line([(-0.05, 0.2), (0.6, 0.7)], col=p.acc)
def i_panel(p):
    p.rect(-0.65, -0.65, 0.65, 0.65, r=0.06); p.rect(-0.5, -0.5, 0.5, 0.5, r=0.04)
    p.line([(-0.5, 0.0), (0.5, 0.0)], col=p.acc); p.line([(0, -0.5), (0, 0.5)], col=p.acc)
def i_strip(p):
    p.rect(-0.9, -0.12, 0.35, 0.12, r=0.1)
    for i in range(6): p.circle(-0.75 + i * 0.22, 0, 0.03, fill=p.acc, outline=False)
    p.line([(0.35, 0)] + [(0.55, 0)]); p.rect(0.55, -0.3, 0.9, 0.3, r=0.06)
    p.line([(0.65, -0.1), (0.8, -0.1)], col=p.acc); p.line([(0.65, 0.1), (0.8, 0.1)], col=p.acc)
def i_fan(p):
    for k in range(4):
        a = math.radians(45 + 90 * k)
        cx, cy = 0.42 * math.cos(a), 0.42 * math.sin(a)
        nx, ny = -math.sin(a), math.cos(a)
        pts = [(0.12 * math.cos(a) + 0.11 * nx, 0.12 * math.sin(a) + 0.11 * ny),
               (0.78 * math.cos(a) + 0.2 * nx, 0.78 * math.sin(a) + 0.2 * ny),
               (0.78 * math.cos(a) - 0.06 * nx, 0.78 * math.sin(a) - 0.06 * ny),
               (0.12 * math.cos(a) - 0.11 * nx, 0.12 * math.sin(a) - 0.11 * ny)]
        p.poly(pts)
    p.circle(0, 0, 0.14, fill=p.acc)
def i_socket(p):
    p.rect(-0.6, -0.6, 0.6, 0.6, r=0.14); p.circle(0, 0, 0.42, outline=True)
    p.rect(-0.26, -0.05, -0.12, 0.2, r=0.02, fill=p.acc); p.rect(0.12, -0.05, 0.26, 0.2, r=0.02, fill=p.acc)
    p.rect(-0.07, -0.3, 0.07, -0.1, r=0.02, fill=p.acc)
def i_breaker(p):
    p.rect(-0.5, -0.8, 0.5, 0.8, r=0.08); p.rect(-0.28, -0.4, 0.28, 0.4, r=0.05)
    p.rect(-0.18, -0.35, 0.18, 0.0, r=0.03, fill=p.acc)
    p.line([(-0.25, -0.62), (0.25, -0.62)]); p.line([(-0.25, 0.62), (0.25, 0.62)])
def i_cable(p):
    for i, r in enumerate((0.7, 0.5, 0.3)):
        p.d.ellipse([*p.p(-r, -r * 0.7 - 0.05), *p.p(r, r * 0.7 - 0.05)], outline=p.fg, width=int(p.w))
    p.line([(0.7, -0.05), (0.85, 0.45)], col=p.acc); p.rect(0.72, 0.45, 1.0, 0.7, r=0.04)
def i_box(p):
    p.poly([(-0.6, -0.2), (0, -0.55), (0.6, -0.2), (0.6, 0.45), (0, 0.8), (-0.6, 0.45)])
    p.line([(-0.6, -0.2), (0, 0.15), (0.6, -0.2)]); p.line([(0, 0.15), (0, 0.8)])
def i_clock(p):
    p.circle(0, 0, 0.7); p.line([(0, 0), (0, -0.4)]); p.line([(0, 0), (0.3, 0.15)], col=p.acc)
    for k in range(12):
        a = math.radians(30 * k); p.line([(0.6 * math.cos(a), 0.6 * math.sin(a)), (0.66 * math.cos(a), 0.66 * math.sin(a))], w=p.w * 0.5)

ICONS = {"bulb": i_bulb, "ceiling": i_ceiling, "conduit": i_conduit, "wall": i_wall, "chandelier": i_chandelier,
         "lamp": i_lamp, "pendant": i_pendant, "flood": i_flood, "garden": i_garden, "gate": i_gate, "spot": i_spot,
         "panel": i_panel, "strip": i_strip, "fan": i_fan, "socket": i_socket, "breaker": i_breaker, "cable": i_cable,
         "box": i_box, "clock": i_clock}

def fit(text, path, max_w, start, minimum=40):
    size = start
    while size > minimum:
        f = font(path, size)
        if f.getlength(text) <= max_w: return f
        size -= 4
    return font(path, minimum)

def wrap(text, f, max_w, lines=2):
    words, out, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= max_w: cur = t
        else:
            if cur: out.append(cur)
            cur = w
    if cur: out.append(cur)
    return out[:lines]

def make_main(o):
    top, bot, acc = PAL.get(o["group"], PAL["Lighting"])
    img = gradient(top, bot).convert("RGBA")
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow); g.ellipse([W * 0.14, W * 0.1, W * 0.86, W * 0.82], fill=(*hexrgb(acc), 70))
    img = Image.alpha_composite(img, glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(img)
    ICONS[o["icon"]](Pen(d, W / 2, W * 0.44, W * 0.34, (255, 255, 255), hexrgb(acc), 26), )
    # brand tag
    d.text((90, 84), "MJ ELECTRICALS", font=font(FB, 54), fill=(255, 255, 255, 230))
    d.text((90, 150), "GHANA LIMITED", font=font(FR, 40), fill=(255, 255, 255, 170))
    # model badge
    label = o["item"]
    f = fit(label, FB, W - 380, 150)
    bw = f.getlength(label) + 120
    d.rounded_rectangle([(W - bw) / 2, W - 380, (W + bw) / 2, W - 200], radius=90, fill=(255, 255, 255, 245))
    d.text((W / 2, W - 290), label, font=f, fill=hexrgb(top), anchor="mm")
    d.text((W / 2, W - 130), o["type"].upper(), font=font(FB, 58), fill=(255, 255, 255, 235), anchor="mm")
    return img.convert("RGB")

def make_detail(o):
    top, bot, acc = PAL.get(o["group"], PAL["Lighting"])
    img = Image.new("RGB", (W, W), "#F5F6FA")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([90, 90, W - 90, W - 90], radius=90, fill="white", outline="#DADDE6", width=6)
    # icon panel
    d.rounded_rectangle([170, 170, W - 170, 1010], radius=70, fill=hexrgb(top))
    ICONS[o["icon"]](Pen(d, W / 2, 590, W * 0.23, (255, 255, 255), hexrgb(acc), 20))
    y = 1090
    f = font(FB, 92)
    for ln in wrap(o["name"], f, W - 400, 2):
        d.text((200, y), ln, font=f, fill="#0B0E1A"); y += 112
    d.text((200, y + 10), o["type"].upper(), font=font(FB, 48), fill=hexrgb(bot)); y += 100
    x = 200
    chips = list(o["specs"]) or ["Quality assured", "Kumasi, Ghana"]
    if o.get("brand"): chips = [o["brand"]] + chips
    for c in chips[:4]:
        f2 = font(FB, 46); w = f2.getlength(c) + 80
        if x + w > W - 200: break
        d.rounded_rectangle([x, y + 30, x + w, y + 130], radius=50, fill="#EEF0F8")
        d.text((x + w / 2, y + 80), c, font=f2, fill=hexrgb(top), anchor="mm"); x += w + 24
    d.rounded_rectangle([90, W - 250, W - 90, W - 90], radius=90, fill=hexrgb(top))
    d.rectangle([90, W - 250, W - 90, W - 200], fill=hexrgb(top))
    d.text((W / 2, W - 170), "MJ Electricals Ghana Limited  ·  Kumasi", font=font(FB, 54), fill="white", anchor="mm")
    return img

def work(o):
    for n, fn in ((1, make_main), (2, make_detail)):
        path = os.path.join(OUT, f"{o['id']}-{n}.jpg")
        if os.path.exists(path): continue
        fn(o).resize((900, 900), Image.LANCZOS).save(path, "JPEG", quality=86, optimize=True)
    return o["id"]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    prods = json.load(open("products.json"))
    if len(sys.argv) > 1 and sys.argv[1] == "sample":
        seen, sample = set(), []
        for o in prods:
            if o["icon"] not in seen: seen.add(o["icon"]); sample.append(o)
        for o in sample: work(o)
        print(len(sample), "sample products")
    else:
        with ProcessPoolExecutor(6) as ex:
            for i, _ in enumerate(ex.map(work, prods, chunksize=8)):
                if i % 200 == 0: print(i, flush=True)
        print("done", len(os.listdir(OUT)))
