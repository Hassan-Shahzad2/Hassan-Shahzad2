"""Draws every image used in README.md.   pip install fonttools brotli && python scripts/build_assets.py

The hero is real data: scripts/data/wind_rose.csv is copied from AgentWeather
(reports/eda/tables), 26,952 hours of Lahore wind, Aug 2022 to Aug 2025.
"""
import base64, csv, io, math, random
from pathlib import Path
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
BG, LIFT, LINE, INK, SOFT = "#07262d", "#0d343c", "#1f4d55", "#fff6e6", "#a9c4c3"
RAMP = ["#b84354", "#da4d3e", "#f27d38", "#fbb24c", "#ffe7a6"]  # calm -> strong
HOURS, PER_DOT = 26952, 20

FACES = {"d": dict(wght=800, wdth=106), "b": dict(wght=700, wdth=100), "t": dict(wght=500, wdth=100)}
_fonts = {}

def face(k):
    if k not in _fonts:
        _fonts[k] = instantiateVariableFont(TTFont(ROOT / "scripts/fonts/archivo.woff2"), FACES[k])
    return _fonts[k]

def width(s, k, size):
    f = face(k); cmap, h = f.getBestCmap(), f["hmtx"]
    return sum(h[cmap[ord(c)]][0] for c in s) * size / f["head"].unitsPerEm

def embed(k, chars):
    buf = io.BytesIO(); f = face(k); f.flavor = None; f.save(buf); buf.seek(0)
    f = TTFont(buf); o = Options(); o.layout_features = ["kern"]; o.hinting = False
    s = Subsetter(o); s.populate(text="".join(sorted(chars))); s.subset(f)
    f.flavor = "woff2"; out = io.BytesIO(); f.save(out)
    b = base64.b64encode(out.getvalue()).decode()
    return f"@font-face{{font-family:{k};src:url(data:font/woff2;base64,{b})}}.{k}{{font-family:{k},Archivo,'Segoe UI',Helvetica,Arial,sans-serif}}"

class Svg:
    def __init__(s, w, h, label, css="", radius=20, top=0, bg=BG):
        s.bg = bg
        s.w, s.h, s.label, s.css, s.radius, s.top, s.body, s.used = w, h, label, css, radius, top, [], {}
    def add(s, x): s.body.append(x)
    def text(s, x, y, t, k="t", size=20, fill=INK, anchor="start"):
        s.used.setdefault(k, set()).update(t)
        t = t.replace("&", "&amp;").replace("<", "&lt;")
        s.add(f'<text class="{k}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{t}</text>')
    def save(s, name):
        css = "".join(embed(k, c) for k, c in s.used.items()) + s.css
        css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {s.top} {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{s.label}">'
            f'<style>{css}</style><rect y="{s.top}" width="{s.w}" height="{s.h}" rx="{s.radius}" fill="{s.bg}"/>' + "".join(s.body) + "</svg>\n")

def dots(pts, colour, r):
    """Many dots as one path: zero-length strokes with round caps."""
    d = "".join(f"M{x:.1f} {y:.1f}h0" for x, y in pts)
    return f'<path d="{d}" stroke="{colour}" stroke-width="{2*r:g}" stroke-linecap="round" fill="none"/>'

# ---------------------------------------------------------------- hero
def rose(svg, cx, cy, step, r):
    rows = list(csv.DictReader(open(ROOT / "scripts/data/wind_rose.csv")))
    cols = list(rows[0])[1:]; n = len(rows); wedge = 2 * math.pi / n * .86; r0 = step * 3.2
    rings = {}
    for i, row in enumerate(rows):
        speeds = [b for b, c in enumerate(cols) for _ in range(round(float(row[c]) * HOURS / PER_DOT))]
        mid, k = 2 * math.pi * i / n - math.pi / 2, 0
        while speeds:
            rad = r0 + k * step; m = max(1, int(rad * wedge / step) + (k > 0)); m = min(m, len(speeds))
            take, speeds = speeds[:m], speeds[m:]
            for j, b in enumerate(take):
                a = mid + (j - (m - 1) / 2) * min(step / rad, wedge / max(m - 1, 1))
                rings.setdefault(k, {}).setdefault(b, []).append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
            k += 1
    for k in sorted(rings):
        svg.add(f'<g class="r" style="animation-delay:{k*.055:.2f}s,{2+k*.11:.2f}s">' +
                "".join(dots(p, RAMP[b], r) for b, p in sorted(rings[k].items())) + "</g>")
    return r0 + max(rings) * step

HERO_CSS = ("@keyframes in{from{opacity:0}to{opacity:1}}@keyframes gust{0%,22%,100%{opacity:1}9%{opacity:.45}}"
            ".r{animation:in .5s ease-out both,gust 7s ease-in-out infinite}")

def key(svg, x, y, gap, size):
    for i, (c, t) in enumerate(zip(RAMP, ["0–1", "1–2", "2–4", "4–6", "6+ m/s"])):
        svg.add(f'<circle cx="{x+i*gap+7}" cy="{y-size*.35:.1f}" r="7" fill="{c}"/>')
        svg.text(x + i * gap + 21, y, t, "t", size, SOFT)

def hero():
    alt = "Muhammad Hassan Shahzad, AI and Automation Engineer, Karachi. Artwork: a wind rose of Lahore made of dots, each dot 20 hours of wind."
    s = Svg(1200, 620, alt, HERO_CSS)
    rose(s, 888, 318, 10.9, 4.1)
    s.text(888, 62, "N", "b", 20, SOFT, "middle")
    fs = 520 / width("Muhammad", "d", 1)
    for i, w in enumerate(["Muhammad", "Hassan", "Shahzad"]):
        s.text(56, 138 + i * 88, w, "d", round(fs, 1))
    s.text(60, 382, "AI & Automation Engineer", "b", 33, RAMP[3])
    s.text(60, 422, "Karachi, Pakistan", "t", 26, SOFT)
    s.text(60, 524, "Each dot is 20 hours of Lahore wind,", "t", 21, INK)
    s.text(60, 550, "from the data behind AgentWeather.", "t", 21, INK)
    key(s, 60, 584, 82, 17)
    s.save("hero.svg")

    s = Svg(640, 1010, alt, HERO_CSS, 24)
    fs = 556 / width("Muhammad", "d", 1)
    for i, w in enumerate(["Muhammad", "Hassan", "Shahzad"]):
        s.text(40, 118 + i * 92, w, "d", round(fs, 1))
    s.text(43, 362, "AI & Automation Engineer", "b", 38, RAMP[3])
    rose(s, 312, 652, 11, 4.2)
    s.text(43, 948, "Each dot is 20 hours of Lahore wind,", "t", 28, INK)
    s.text(43, 982, "from the data behind AgentWeather.", "t", 28, INK)
    s.save("hero-narrow.svg")

# ---------------------------------------------------------------- flagship
# AgentWeather docs/REPORT.md, test months (Mar 2026 onwards), chosen model vs naive
SKILL = [("Rain probability", 41), ("Rainfall", 25), ("Air quality (AQI)", 22), ("Wind speed", 22),
         ("Wind direction", 16), ("UV index", 14), ("Humidity", 9), ("Temperature", 6)]
AGENTS = [("Forecast", "next 24 hours, six metrics"), ("Alert", "checks hazards, writes warnings"),
          ("Drift", "watches the data, triggers retraining"), ("Weather report", "daily, or when a new alert fires")]
FLOW_CSS = ("@keyframes go{0%{transform:translateY(0);opacity:0}6%,94%{opacity:1}100%{transform:translateY(var(--t));opacity:0}}"
            ".go{animation:go 6s linear infinite}")

def flow(s, x, y, gap, big, small):
    t = gap * 3
    s.add(dots([(x, y + i) for i in range(0, t + 1, 12)], LINE, 2.5))
    for d in range(3):
        s.add(f'<circle class="go" style="--t:{t}px;animation-delay:-{d*2}s" cx="{x}" cy="{y}" r="5" fill="{RAMP[4]}"/>')
    for i, (a, b) in enumerate(AGENTS):
        cy = y + i * gap
        s.add(f'<circle cx="{x}" cy="{cy}" r="17" fill="{BG}" stroke="{RAMP[2]}" stroke-width="4"/><circle cx="{x}" cy="{cy}" r="7" fill="{RAMP[2]}"/>')
        s.text(x + 38, cy + 1, a, "b", big); s.text(x + 38, cy + small + 7, b, "t", small, SOFT)

def bars(s, x, y, lab, full, gap, size):
    for i, (n, v) in enumerate(SKILL):
        cy = y + i * gap; w = v / 41 * full
        s.text(x, cy + size * .35, n, "t", size, INK)
        s.add(f'<path d="M{x+lab} {cy-9}h{w-4:.1f}q4 0 4 4v10q0 4-4 4h-{w-4:.1f}z" fill="{RAMP[2]}"/>')
        s.text(round(x + lab + w + 10), cy + size * .35, f"{v}%", "b", size, INK)

def flagship():
    alt = ("AgentWeather. An hourly run of agents: Forecast, Alert, Drift, then Weather report daily or on a new alert. Error reduction against a naive forecast on held-out months: "
           + ", ".join(f"{n} {v}%" for n, v in SKILL) + ".")
    s = Svg(1200, 500, alt, FLOW_CSS)
    s.text(56, 66, "One run, every hour", "b", 27)
    flow(s, 74, 140, 95, 25, 19)
    s.add(dots([(556, y) for y in range(48, 456, 12)], LINE, 1.6))
    s.text(612, 66, "How much lower the error is than a naive forecast", "b", 22)
    s.text(612, 94, "Test months the models never trained on", "t", 18, SOFT)
    bars(s, 612, 138, 178, 285, 43, 19)
    s.save("agentweather.svg")

    s = Svg(640, 1090, alt, FLOW_CSS, 24)
    s.text(40, 72, "One run, every hour", "b", 38)
    flow(s, 60, 146, 106, 33, 27)
    s.text(40, 590, "Lower error than a naive forecast", "b", 34)
    s.text(40, 630, "Test months the models never trained on", "t", 27, SOFT)
    bars(s, 40, 690, 232, 240, 50, 27)
    s.save("agentweather-narrow.svg")

# ---------------------------------------------------------------- project art (no text, no numbers)
W, H = 740, 400  # drawing area; art() adds a 40px margin above and below

def art(css): return Svg(W, H + 80, "", css, 24, -40)

def probe():  # a voice, rising and falling
    s = art("@keyframes v{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}.v{animation:v 2.4s ease-in-out infinite;transform-origin:0 200px}")
    for i in range(37):
        x = 64 + i * 17; u = (i - 18) / 18
        amp = (1 - u * u) * (.45 + .55 * abs(math.sin(i * .83) * math.cos(i * .31 + .6))); n = round(amp * 9)
        pts = {}
        for k in range(-n, n + 1): pts.setdefault(min(4, abs(k) // 2), []).append((x, 200 + k * 16))
        s.add(f'<g class="v" style="animation-delay:-{(i*.37)%2.4:.2f}s">' + "".join(dots(p, RAMP[b], 5.4) for b, p in pts.items()) + "</g>")
    s.save("art-probe.svg")

def resume():  # resumes scanned, then sorted
    s = art("@keyframes sc{0%,100%{transform:translateY(0)}50%{transform:translateY(236px)}}.sc{animation:sc 5s ease-in-out infinite}")
    rnd = random.Random(4)
    for p, (x, hot) in enumerate([(70, 1), (278, 3), (486, 0)]):
        s.add(f'<rect x="{x}" y="58" width="184" height="284" rx="12" fill="{LIFT}"/>')
        s.add(dots([(x + 32 + i * 15, 92 + j * 15) for i in range(3) for j in range(3)], RAMP[hot], 5.4))
        s.add(dots([(x + 92 + i * 13, 100 + j * 20) for j in range(2) for i in range(5 - j * 2)], SOFT, 3.6))
        for row in range(9):
            n = rnd.randint(6, 11); k = rnd.randint(1, 3 + hot); st = rnd.randint(0, n - k) if n > k else 0
            lit = row % 3 == p % 3 or (hot == 3 and row % 2 == 0)
            y = 160 + row * 19
            s.add(dots([(x + 30 + i * 12.5, y) for i in range(n)], LINE, 4))
            if lit: s.add(dots([(x + 30 + i * 12.5, y) for i in range(st, min(n, st + k))], RAMP[hot], 4))
    s.add(f'<g class="sc">{dots([(48 + i * 14, 82) for i in range(47)], RAMP[4], 3)}</g>')
    s.save("art-resume.svg")

def career():  # a pulse
    s = art("@keyframes p{0%,60%,100%{opacity:.5}12%{opacity:1}}.p{animation:p 3.2s linear infinite}")
    s.add(dots([(40 + i * 20, 40 + j * 20) for i in range(34) for j in range(17)], LIFT, 3))
    knots = [(40, 200), (230, 200), (262, 160), (292, 200), (322, 200), (346, 248), (384, 64), (424, 338), (452, 200), (500, 200), (536, 146), (574, 200), (700, 200)]
    pts, carry = [], 0
    for (x1, y1), (x2, y2) in zip(knots, knots[1:]):
        L = math.hypot(x2 - x1, y2 - y1); t = carry
        while t < L: pts.append((x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L)); t += 13
        carry = t - L
    for i in range(0, len(pts), 3):
        g = pts[i:i + 3]; b = min(4, int(max(abs(y - 200) for _, y in g) / 30))
        s.add(f'<g class="p" style="animation-delay:{i/len(pts)*2.6-3.2:.2f}s">{dots(g, RAMP[b], 6)}</g>')
    s.save("art-careerpulse.svg")

def soc():  # a new incident finds its nearest memories
    s = art("@keyframes q{0%{r:14px;opacity:.9}100%{r:120px;opacity:0}}.q{animation:q 3.6s ease-out infinite}@keyframes n{0%,10%{opacity:.55}30%,85%{opacity:1}100%{opacity:.55}}.n{animation:n 3.6s ease-in-out infinite}")
    rnd = random.Random(11); q = (430, 205); cl = [(160, 120, 60), (210, 300, 52), (470, 180, 70), (620, 300, 50), (610, 90, 42)]; pts = []
    while len(pts) < 190:
        cx, cy, sd = rnd.choice(cl); x, y = rnd.gauss(cx, sd), rnd.gauss(cy, sd * .8)
        if 34 < x < W - 34 and 34 < y < H - 34 and math.dist((x, y), q) > 74 and all(math.dist((x, y), p) > 15 for p in pts): pts.append((x, y))
    pts.sort(key=lambda p: math.dist(p, q)); near, rest = pts[:5], pts[5:]
    s.add(dots([p for i, p in enumerate(rest) if i % 3], "#2c626b", 5)); s.add(dots(rest[::3], RAMP[0], 5))
    s.add(f'<circle class="q" cx="{q[0]}" cy="{q[1]}" r="60" fill="none" stroke="{RAMP[3]}" stroke-width="2.5"/>')
    s.add('<g class="n">' + "".join(f'<path d="M{q[0]} {q[1]}L{x:.1f} {y:.1f}" stroke="{RAMP[3]}" stroke-width="2.5"/>' for x, y in near) + dots(near, RAMP[3], 8) + "</g>")
    s.add(f'<circle cx="{q[0]}" cy="{q[1]}" r="13" fill="{RAMP[4]}"/>')
    s.save("art-soc.svg")

def button(name, label, hot=False):
    w = round(width(label, "b", 21) + 56)
    s = Svg(w, 52, label, radius=26, bg=RAMP[3] if hot else BG)
    s.text(w / 2, 33.5, label, "b", 21, BG if hot else INK, "middle")
    s.save(name)

if __name__ == "__main__":
    hero(); flagship(); probe(); resume(); career(); soc()
    button("btn-portfolio.svg", "Portfolio", True); button("btn-linkedin.svg", "LinkedIn"); button("btn-email.svg", "Email me")
