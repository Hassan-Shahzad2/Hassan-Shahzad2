"""Draws every image used in README.md.   pip install fonttools brotli && python scripts/build_assets.py

Colours and type match hassanshahzad.site. Logos: simple-icons (CC0). Fonts: Unbounded, Plus Jakarta Sans (OFL).
"""
import base64, io, json, math, random
from pathlib import Path
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT, HERE = ROOT / "assets", ROOT / "scripts"
STAR = "#ffffff"
DAY = dict(NAVY="#0f2340", BLUE="#2f7fe0", DEEP="#1b5fb0", SOFT="#2f4a6d", WIRE="#8fc1f2", WHITE="#ffffff", SHADE="#1b5fb0", PALE="#c4dff8", GRID="#b5d7f7", MIST="#ffffff", GLINT="#8fd0ff",
           RAMP=["#9ccdfb", "#68b1f7", "#2f7fe0", "#1d5cb0", "#0f2340"], SKY=["#f3f9ff", "#cfe7fe", "#9dcdfb", "#97e4fb", "#6fb2f3"], SUFFIX="")
NIGHT = dict(NAVY="#f2f8ff", BLUE="#62b0ff", DEEP="#a5d3ff", SOFT="#c3d8f2", WIRE="#4877b5", WHITE="#274b85", SHADE="#040b1d", PALE="#3a5c92", GRID="#27467c", MIST="#4d78b6", GLINT="#5cb8ff",
             RAMP=["#3d6db0", "#4b90de", "#62b0ff", "#a5d3ff", "#f2f8ff"], SKY=["#0b1737", "#12295a", "#1f4c90", "#2b6fae", "#2c66b0"], SUFFIX="-night")

BRIGHT = {"postgresql": "#9db9ff", "python": "#8cc4f5", "typescript": "#7dbdf7", "react": "#61dafb"}  # logos that need lifting at night

def use(theme): globals().update(theme)
use(DAY)
LOGOS = json.loads((HERE / "logos.json").read_text())
FACES = {"d": ("unbounded", 800), "b": ("jakarta", 700), "t": ("jakarta", 500)}
_fonts = {}

def face(k):
    if k not in _fonts:
        f, w = FACES[k]; _fonts[k] = instantiateVariableFont(TTFont(HERE / f"fonts/{f}.woff2"), {"wght": w})
    return _fonts[k]

def width(s, k, size):
    f = face(k); cmap, h = f.getBestCmap(), f["hmtx"]
    return sum(h[cmap[ord(c)]][0] for c in s) * size / f["head"].unitsPerEm

def embed(k, chars):
    buf = io.BytesIO(); f = face(k); f.flavor = None; f.save(buf); buf.seek(0)
    f = TTFont(buf); o = Options(); o.layout_features = ["kern"]; o.hinting = False
    s = Subsetter(o); s.populate(text="".join(sorted(chars))); s.subset(f)
    f.flavor = "woff2"; out = io.BytesIO(); f.save(out)
    return (f"@font-face{{font-family:{k};src:url(data:font/woff2;base64,{base64.b64encode(out.getvalue()).decode()})}}"
            f".{k}{{font-family:{k},'Segoe UI',Helvetica,Arial,sans-serif}}")

class Svg:
    """A sky panel with glitter; everything else is drawn on top."""
    def __init__(s, w, h, label="", css="", radius=24, top=0, glitter=26, seed=1):
        s.w, s.h, s.label, s.css, s.radius, s.top, s.body, s.used, s.defs = w, h, label, css, radius, top, [], {}, ""
        rnd = random.Random(seed)
        for _ in range(glitter):
            s.star(rnd.uniform(14, w - 14), top + rnd.uniform(14, h - 14), (z := rnd.choice([3, 4, 5, 6, 9, 13])), rnd.uniform(0, 5), rnd.uniform(2.4, 5), "#68b1f7" if z < 5 and rnd.random() < .5 else STAR)
    def add(s, x): s.body.append(x)
    def star(s, x, y, r, delay=0, dur=3.5, fill=STAR):
        q = r * .16
        s.add(f'<path class="tw" style="animation:tw {dur:.1f}s ease-in-out -{delay:.1f}s infinite" fill="{fill}" d="M{x:.0f} {y-r:.1f}Q{x+q:.1f} {y-q:.1f} {x+r:.1f} {y:.0f}Q{x+q:.1f} {y+q:.1f} {x:.0f} {y+r:.1f}Q{x-q:.1f} {y+q:.1f} {x-r:.1f} {y:.0f}Q{x-q:.1f} {y-q:.1f} {x:.0f} {y-r:.1f}"/>')
    def text(s, x, y, t, k="t", size=20, fill=None, anchor="start"):
        fill = fill or NAVY
        s.used.setdefault(k, set()).update(t)
        t = t.replace("&", "&amp;").replace("<", "&lt;")
        s.add(f'<text class="{k}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{t}</text>')
    def shine(s, w):
        """Navy lettering with a glint of light passing through it."""
        s.defs += (f'<linearGradient id="sh" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="{w*.25:.0f}"><stop offset="0" stop-color="{NAVY}"/><stop offset=".4" stop-color="{NAVY}"/><stop offset=".47" stop-color="{BLUE}"/>'
                   f'<stop offset=".5" stop-color="{GLINT}"/><stop offset=".53" stop-color="{BLUE}"/><stop offset=".6" stop-color="{NAVY}"/><stop offset="1" stop-color="{NAVY}"/>'
                   f'<animateTransform attributeName="gradientTransform" type="translate" values="{-w} 0;{w} 0;{w} 0" keyTimes="0;.55;1" dur="7s" repeatCount="indefinite"/></linearGradient>')
        return "url(#sh)"
    def save(s, name):
        css = "".join(embed(k, c) for k, c in s.used.items()) + "@keyframes tw{0%,100%{transform:scale(.25);opacity:.15}50%{transform:none;opacity:1}}.tw{transform-box:fill-box;transform-origin:center}" + s.css
        css += ".still{display:none}@media(prefers-reduced-motion:reduce){*{animation:none!important}.mv{display:none}.still{display:inline}}"
        r = f'y="{s.top}" width="{s.w}" height="{s.h}" rx="{s.radius}"'
        (OUT / name.replace('.svg', SUFFIX + '.svg')).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {s.top} {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{s.label}"><defs>'
            f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{SKY[0]}"/><stop offset=".45" stop-color="{SKY[1]}"/><stop offset="1" stop-color="{SKY[2]}"/></linearGradient>'
            f'<radialGradient id="c" cx=".82" cy=".05" r=".5"><stop offset="0" stop-color="{SKY[3]}" stop-opacity=".75"/><stop offset="1" stop-color="{SKY[3]}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="k" cx=".95" cy="1" r=".55"><stop offset="0" stop-color="{SKY[4]}" stop-opacity=".7"/><stop offset="1" stop-color="{SKY[4]}" stop-opacity="0"/></radialGradient>'
            f'{s.defs}</defs><style>{css}</style><rect {r} fill="url(#g)"/><rect {r} fill="url(#c)"/><rect {r} fill="url(#k)"/>' + "".join(s.body) + "</svg>\n")

def dots(pts, colour, r):
    return f'<path d="{"".join(f"M{x:.1f} {y:.1f}h0" for x, y in pts)}" stroke="{colour}" stroke-width="{2*r:g}" stroke-linecap="round" fill="none"/>'

def mover(path, dur, begin, colour, r):
    return f'<circle class="mv" r="{r}" fill="{colour}"><animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/></circle>'

LINES = {  # simple 24x24 line icons for things without a logo
    "webhook": "M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1",
    "memory": "M4 6c0-4 16-4 16 0s-16 4-16 0v12c0 4 16 4 16 0V6M4 12c0 4 16 4 16 0",
    "switch": "M3 12h6M9 12c5 0 4-6 9-6h3M9 12c5 0 4 6 9 6h3M18 3l3 3-3 3M18 15l3 3-3 3",
    "reply": "M4 4h16v12H10l-5 4v-4H4zM9 10h6",
    "pinecone": "M12 3v18M12 3l-3 3M12 3l3 3M12 11L6 8M12 11l6-3M12 17l-7-3M12 17l7-3", "agent": "M6 9h12v9H6zM12 9V5M12 5h.01M9.5 13h.01M14.5 13h.01M3 12v3M21 12v3"}

def icon(name, x, y, size, colour=None):
    k = size / 24; at = f'transform="translate({x-size/2:.1f} {y-size/2:.1f}) scale({k:.3f})"'
    if name in LOGOS: return f'<path {at} fill="{colour or (NAVY if LOGOS[name][0] == "#0f2340" else SUFFIX and BRIGHT.get(name) or LOGOS[name][0])}" d="{LOGOS[name][1]}"/>'
    return f'<path {at} fill="none" stroke="{colour or DEEP}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="{LINES[name]}"/>'

def tile(x, y, name, size=84, round_=False):
    r = size / 2 if round_ else size * .26; box = f'x="{x-size/2}" width="{size}" height="{size}" rx="{r:.0f}"'
    return (f'<rect {box} y="{y-size/2+9}" fill="{SHADE}" opacity=".13"/><rect class="edge" {box} y="{y-size/2}" fill="{WHITE}"/>' + icon(name, x, y, size * .5))

# ---------------------------------------------------------------- hero: tools plug into the agent
CYCLE = 14
HERO_CSS = f".wire{{stroke-dasharray:1 1}}.run{{animation:run {CYCLE}s linear -7s infinite}}@keyframes run{{0%,44%{{opacity:0}}48%,92%{{opacity:1}}95%,100%{{opacity:0}}}}"

def plug(s, k, at, dx, dy, body, wire="", dash=False):
    """Item k floats free, snaps onto the canvas at `at` percent, stays, then lets go at the end of the cycle."""
    s.css += (f"@keyframes p{k}{{0%,{at}%{{transform:translate({dx}px,{dy}px) rotate({6 if k%2 else -6}deg);opacity:.5}}{at+5}%{{transform:scale(1.09);opacity:1}}{at+7}%,94%{{transform:none;opacity:1}}100%{{transform:translate({dx}px,{dy}px) rotate({6 if k%2 else -6}deg);opacity:.5}}}}"
              f".p{k}{{animation:p{k} {CYCLE}s cubic-bezier(.4,0,.2,1) -7s infinite;transform-box:fill-box;transform-origin:center}}")
    if wire:
        s.css += f"@keyframes w{k}{{0%,{at+4}%{{stroke-dashoffset:1}}{at+9}%,94%{{stroke-dashoffset:0}}97%,100%{{stroke-dashoffset:1}}}}.w{k}{{animation:w{k} {CYCLE}s ease -7s infinite}}"
        s.add(f'<path class="wire w{k}" pathLength="1" d="{wire}" fill="none" stroke="{BLUE if dash else NAVY}" stroke-width="3.5" stroke-linecap="round"/>')
    s.top_layer.append(f'<g class="p{k}">{body}</g>')

def label(s, x, y, a, b="", size=22, sub=18):
    s.text(x, y, a, "b", size, NAVY, "middle")
    if b: s.text(x, y + sub * 1.3, b, "t", sub, SOFT, "middle")

def take_label(s, *a):
    """Same as label(), but returns the markup so it can move with its tile."""
    n = len(s.body); label(s, *a); out = "".join(s.body[n:]); del s.body[n:]; return out

def agent(x, y, w, h, s, size):
    s.add(f'<rect x="{x-w/2}" y="{y-h/2+12}" width="{w}" height="{h}" rx="26" fill="{SHADE}" opacity=".15"/><rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="26" fill="{WHITE}" stroke="{BLUE}" stroke-width="4"/>'
          f'<rect class="halo" x="{x-w/2-9}" y="{y-h/2-9}" width="{w+18}" height="{h+18}" rx="34" fill="none" stroke="{BLUE}" stroke-width="3"/>' + icon("agent", x - w / 2 + 58, y, 58, BLUE))
    s.css += "@keyframes halo{0%{opacity:.7;transform:none}100%{opacity:0;transform:scale(1.09,1.2)}}.halo{animation:halo 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}"
    s.text(x - w / 2 + 102, y - 2, "AI Agent", "b", size); s.text(x - w / 2 + 102, y + size * .95, "answers from the docs", "t", round(size * .6), SOFT)

def flow(s, W, A, subs, chain, wires, pulses, lab):
    """W webhook, A agent (x,y,w,h), subs (round tool nodes), chain (nodes after the agent)."""
    size = lab["tile"]; k = 0; s.top_layer = []
    lb = lambda x, y, a, b: take_label(s, x, y + size / 2 + lab["gap"], a, b, lab["a"], lab["b"])
    plug(s, k, 4, -30, -50, tile(*W, "webhook", size) + lb(*W, "Webhook", "student asks"), wires["in"]); k += 1
    for (x, y, n, a, b), wd in zip(subs, wires["subs"]): plug(s, k, 8 + k * 4, (k - 2) * 24, 34, tile(x, y, n, size, True) + lb(x, y, a, b), wd, True); k += 1
    for (x, y, n, a, b), wd in zip(chain, wires["chain"]): plug(s, k, 8 + k * 4, 14, 30 if k in (4, 7) else -38, tile(x, y, n, size) + lb(x, y, a, b), wd); k += 1
    s.add('<g class="run">' + "".join(mover(p, d, -i * d / n, c, r) for p, d, n, c, r in pulses for i in range(n)) + "</g>" + "".join(s.top_layer))
    agent(*A, s, lab["agent"])

def sky_light(s, x, y, R):
    """A small sun by day; a crescent moon and shooting stars by night."""
    if not SUFFIX:
        s.css += "@keyframes ray{to{transform:rotate(360deg)}}.ray{animation:ray 60s linear infinite}@keyframes puff{0%,100%{transform:translateX(-10px)}50%{transform:translateX(16px)}}.puff{animation:puff 11s ease-in-out infinite}"
        s.defs += '<radialGradient id="sun"><stop offset="0" stop-color="#fff6d8"/><stop offset="1" stop-color="#ffd27a"/></radialGradient>'
        rays = "".join(dots([(math.cos(a) * R * q, math.sin(a) * R * q) for a in [math.pi * 2 * i / 16 + (k % 2) * math.pi / 16 for i in range(16)]], "#ffd27a", 4.6 - k) for k, q in enumerate((1.36, 1.62, 1.86)))
        s.add(f'<g transform="translate({x} {y})"><g class="ray">{rays}</g><circle r="{R}" fill="url(#sun)"/><g class="puff" fill="#fff"><circle cx="{-R*.75}" cy="{R*.72}" r="{R*.42}"/><circle cx="{-R*.1}" cy="{R*.5}" r="{R*.56}"/><circle cx="{R*.6}" cy="{R*.74}" r="{R*.4}"/><rect x="{-R*1.15}" y="{R*.6}" width="{R*2.13}" height="{R*.54}" rx="{R*.27}"/></g></g>')
    else:
        s.css += "@keyframes shoot{0%{transform:translate(0,0);opacity:0}2%{opacity:1}9%,100%{transform:translate(-420px,190px);opacity:0}}.shoot{animation:shoot 9s linear infinite}"
        s.defs += '<linearGradient id="tail" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        s.add(f'<g transform="translate({x} {y})"><circle r="{R*1.7}" fill="#a5d3ff" opacity=".09"/><circle r="{R*1.35}" fill="#a5d3ff" opacity=".12"/><path transform="rotate(-24)" d="M{R*.35} {-R*.94}A{R} {R} 0 1 0 {R*.35} {R*.94}A{R*.78} {R*.78} 0 1 1 {R*.35} {-R*.94}z" fill="#f4f9ff"/></g>')
        for k, (sx, sy) in enumerate([(s.w * .98, 30), (s.w * .62, 14)]):
            s.add(f'<path class="shoot" style="animation-delay:{k*4.3-1:.1f}s" d="M{sx:.0f} {sy}l110 -50" stroke="url(#tail)" stroke-width="3.5" stroke-linecap="round"/>')

def hero():
    alt = ("Muhammad Hassan Shahzad. AI Systems Developer, building agents and automations in n8n. Animation of a real workflow: a webhook feeds an AI agent, "
           "OpenAI, memory and Pinecone plug into it, then Supabase logs the chat and a switch sends the answer by Gmail or as a reply.")
    s = Svg(1200, 860, alt, HERO_CSS, 28, glitter=64, seed=5)
    fs = 1080 / width("Muhammad Hassan", "d", 1); ink = s.shine(1200)
    s.text(56, 132, "Muhammad Hassan", "d", round(fs, 1), ink); s.text(56, 132 + fs * 1.12, "Shahzad", "d", round(fs, 1), ink)
    sky_light(s, 1052, 232, 42)
    s.text(60, 302, "AI Systems Developer", "b", 38, DEEP); s.text(60 + width("AI Systems Developer", "b", 38) + 22, 302, "Agents and automations in n8n", "t", 25, SOFT)
    y = 452; ax, aw = 412, 324; b = y + 59
    subs = [(247, 678, "openai", "OpenAI", "chat model"), (412, 678, "memory", "Memory", "past messages"), (577, 678, "pinecone", "Pinecone", "searches the PDFs")]
    chain = [(692, y, "supabase", "Supabase", "logs the chat"), (872, y, "switch", "Switch", "email wanted?"), (1086, 402, "gmail", "Gmail", "sends the answer"), (1086, 598, "reply", "Reply", "back in the chat")]
    wires = {"in": f"M152 {y}H{ax-aw/2}", "subs": [f"M{ax+(i-1)*80} {b}C{ax+(i-1)*80} {b+70} {x} {b+50} {x} 636" for i, (x, *_) in enumerate(subs)],
             "chain": [f"M{ax+aw/2} {y}H650", f"M734 {y}H830", f"M914 {y}C980 {y} 980 402 1044 402", f"M914 {y}C990 {y} 970 598 1044 598"]}
    main = f"M152 {y}H914C980 {y} 980 402 1044 402"
    flow(s, (110, y), (ax, y, aw, 118), subs, chain, wires, [(main, 4.2, 5, BLUE, 7), (f"M660 {y}H914C990 {y} 970 598 1044 598", 2.6, 2, RAMP[1], 7)] + [(w, 1.5, 2, RAMP[1], 5.5) for w in wires["subs"]],
         dict(tile=84, gap=30, a=22, b=18, agent=29))
    s.add(icon("n8n", 722, 790, 62)); s.text(766, 798, "University Counselor, a workflow I built in n8n", "t", 18.5, SOFT)
    s.save("hero.svg")

    s = Svg(640, 1330, alt, HERO_CSS, 28, glitter=52, seed=8)
    fs = 556 / width("Muhammad", "d", 1); ink = s.shine(640)
    for i, w in enumerate(["Muhammad", "Hassan", "Shahzad"]): s.text(40, 116 + i * fs * 1.12, w, "d", round(fs, 1), ink)
    sky_light(s, 556, 330, 36)
    s.text(43, 402, "AI Systems Developer", "b", 41, DEEP); s.text(43, 446, "Agents and automations in n8n", "t", 29, SOFT)
    ax, y, aw = 412, 580, 366; b = y + 66
    subs = [(170, 810, "openai", "OpenAI", "model"), (340, 810, "memory", "Memory", "history"), (510, 810, "pinecone", "Pinecone", "PDFs")]
    chain = [(120, 1080, "supabase", "Supabase", "logs it"), (320, 1080, "switch", "Switch", "email?"), (520, 1080, "gmail", "Gmail", "sends it")]
    wires = {"in": f"M148 {y}H{ax-aw/2}", "subs": [f"M{ax+(i-1)*100} {b}C{ax+(i-1)*100} {b+60} {x} {b+50} {x} 762" for i, (x, *_) in enumerate(subs)],
             "chain": [f"M{ax+aw/2} {y+40}C660 {y+130} 630 960 560 965H180Q120 965 120 1032", "M168 1080H272", "M368 1080H472"]}
    flow(s, (100, y), (ax, y, aw, 132), subs, chain, wires, [(f"M148 {y}H{ax-aw/2}", 1.4, 2, BLUE, 8), (wires["chain"][0], 3.4, 4, BLUE, 8), ("M168 1080H472", 1.8, 2, BLUE, 8)] + [(w, 1.5, 2, RAMP[1], 6) for w in wires["subs"]],
         dict(tile=96, gap=36, a=27, b=23, agent=35))
    s.add(icon("n8n", 76, 1264, 66)); s.text(124, 1258, "University Counselor,", "b", 25, NAVY); s.text(124, 1290, "a workflow I built in n8n", "t", 24, SOFT)
    s.save("hero-narrow.svg")

# ---------------------------------------------------------------- Probe: one interview turn
STEPS = [("webhook", "Webhook", "answer arrives"), ("supabase", "Supabase", "gets the session"), ("pinecone", "Pinecone", "finds CV details"),
         ("openai", "OpenAI", "scores, asks next"), ("supabase", "Supabase", "saves the turn"), ("reply", "Respond", "next question")]
VOICE = "@keyframes v{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}.v{animation:v 2.2s ease-in-out infinite}"

def voice(s, x0, cy, n, gap, rows, dot):
    s.css += f".v{{transform-origin:0 {cy}px}}"
    for i in range(n):
        u = (i - (n - 1) / 2) / (n / 2); amp = (1 - u * u) ** .7 * (.4 + .6 * abs(math.sin(i * .83) * math.cos(i * .31 + .6))); m = round(amp * rows); pts = {}
        for k in range(-m, m + 1): pts.setdefault(4 - min(4, abs(k) * 5 // (rows + 1)), []).append((x0 + i * gap, cy + k * dot * 3))
        s.add(f'<g class="v" style="animation-delay:-{(i*.23)%2.2:.2f}s">' + "".join(dots(p, RAMP[b], dot) for b, p in pts.items()) + "</g>")

def probe():
    alt = "Probe, one interview turn in n8n: " + ", ".join(f"{a} {b}" for _, a, b in STEPS) + ". It repeats for every answer."
    T = 8
    def run(s, P, size, back, blen):
        go = math.dist(P[0], P[5]); tot = go + blen; line = f"M{P[0][0]} {P[0][1]}L{P[5][0]} {P[5][1]}{back}"
        s.add(f'<path d="M{P[0][0]} {P[0][1]}L{P[5][0]} {P[5][1]}" stroke="{WIRE}" stroke-width="4"/><path d="M{P[5][0]} {P[5][1]}{back}" fill="none" stroke="{BLUE}" stroke-width="4" stroke-dasharray="0 12" stroke-linecap="round"/>')
        for k in range(10): s.add(mover(line, T, -T + k * .05, [BLUE, BLUE, RAMP[1], RAMP[1], RAMP[0]][k // 2], round(11 - k * .8, 1)))
        for i, (n, *_ ) in enumerate(STEPS):
            h = go * i / 5 / tot * 100
            s.css += f"@keyframes n{i}{{0%,{max(0,h-1):.1f}%{{transform:none}}{h+1.5:.1f}%{{transform:translateY(-9px) scale(1.12)}}{h+9:.1f}%,100%{{transform:none}}}}.n{i}{{animation:n{i} {T}s ease infinite;transform-box:fill-box;transform-origin:center}}"
            s.add(f'<g class="n{i}">{tile(*P[i], n, size)}</g>')
    s = Svg(1200, 600, alt, VOICE, 28, glitter=40, seed=3)
    voice(s, 74, 150, 60, 17.8, 8, 4.6)
    P = [(110 + i * 196, 440) for i in range(6)]
    run(s, P, 84, f"C{P[5][0]} 250 {P[0][0]} 250 {P[0][0]} 440", 1160)
    s.text(600, 340, "again for every answer", "b", 23, DEEP, "middle")
    for (x, y), (_, a, b) in zip(P, STEPS): label(s, x, y + 78, a, b, 23, 19)
    s.save("probe.svg")
    s = Svg(640, 1140, alt, VOICE, 28, glitter=40, seed=4)
    voice(s, 48, 140, 32, 17.6, 7, 4.6)
    P = [(170, 330 + i * 142) for i in range(6)]
    run(s, P, 96, "C20 1040 20 330 170 330", 800)
    for (x, y), (_, a, b) in zip(P, STEPS): s.text(x + 80, y - 2, a, "b", 34); s.text(x + 80, y + 34, b, "t", 28, SOFT)
    s.save("probe-narrow.svg")

# ---------------------------------------------------------------- project art (no text, no numbers)
W, H = 740, 400  # drawing area plus a 40px margin above and below
def art(css, seed): return Svg(W, H + 80, "", css, 26, -40, 20, seed)

def resume():
    s = art("@keyframes sc{0%{transform:translateY(0);opacity:0}5%,48%{opacity:1}54%,100%{transform:translateY(290px);opacity:0}}.sc{animation:sc 6s ease-in-out infinite}"
            "@keyframes up{0%,56%,96%,100%{transform:none}66%,88%{transform:translateY(-20px) scale(1.07)}}.up{animation:up 6s cubic-bezier(.4,0,.2,1) infinite;transform-origin:370px 200px}"
            "@keyframes dim{0%,56%,96%,100%{opacity:1}66%,88%{opacity:.45}}.dim{animation:dim 6s ease infinite}@keyframes ed{0%,58%,96%,100%{stroke-opacity:0}66%,88%{stroke-opacity:1}}.ed{animation:ed 6s infinite}", 21)
    rnd = random.Random(4)
    for x, hot in [(70, 1), (486, 0), (278, 2)]:
        pick = hot == 2
        s.add(f'<g class="{"up" if pick else "dim"}"><rect x="{x}" y="70" width="184" height="284" rx="16" fill="{SHADE}" opacity=".12"/><rect class="ed" x="{x}" y="58" width="184" height="284" rx="16" fill="{WHITE}" stroke="{BLUE if pick else WHITE}" stroke-width="5"/>')
        s.add(dots([(x + 32 + i * 15, 92 + j * 15) for i in range(3) for j in range(3)], RAMP[hot + 1 if pick else hot], 5.4))
        s.add(dots([(x + 92 + i * 13, 100 + j * 20) for j in range(2) for i in range(5 - j * 2)], SOFT, 3.6))
        for row in range(9):
            n = rnd.randint(7, 11); k = rnd.randint(1, 4 + hot); st = rnd.randint(0, max(0, n - k)); y = 160 + row * 19
            s.add(dots([(x + 30 + i * 12.5, y) for i in range(n)], PALE, 4))
            if row % 3 == hot % 3 or (pick and row % 3 != 1): s.add(dots([(x + 30 + i * 12.5, y) for i in range(st, min(n, st + k))], RAMP[hot], 4))
        s.add("</g>")
    s.add(f'<g class="sc">{dots([(48 + i * 14, 52) for i in range(47)], BLUE, 4)}</g>'); s.save("art-resume.svg")

def career():
    s = art("@keyframes p{0%{stroke-width:18px}45%,100%{stroke-width:9px}}.p path{animation:p 3s linear infinite;animation-delay:inherit}", 22)
    s.add(dots([(40 + i * 20, 40 + j * 20) for i in range(34) for j in range(17)], GRID, 2.4))
    knots = [(40, 200), (230, 200), (262, 160), (292, 200), (322, 200), (346, 248), (384, 64), (424, 338), (452, 200), (500, 200), (536, 146), (574, 200), (700, 200)]; pts, carry = [], 0
    for (x1, y1), (x2, y2) in zip(knots, knots[1:]):
        L = math.hypot(x2 - x1, y2 - y1); t = carry
        while t < L: pts.append((x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L)); t += 13
        carry = t - L
    for i in range(0, len(pts), 2):
        g = pts[i:i + 2]; b = min(4, 1 + int(max(abs(y - 200) for _, y in g) / 34))
        s.add(f'<g class="p" style="animation-delay:{i/len(pts)*3-3:.2f}s">{dots(g, RAMP[b], 5)}</g>')
    s.add(mover("M" + "L".join(f"{x} {y}" for x, y in knots), 3, 0, STAR, 13)); s.add(mover("M" + "L".join(f"{x} {y}" for x, y in knots), 3, 0, BLUE, 8)); s.save("art-careerpulse.svg")

def soc():
    s = art("@keyframes sh{0%{opacity:0}4%,28%{opacity:1}33%,100%{opacity:0}}.sh{animation:sh 9s infinite both}@keyframes q{0%{r:14px;opacity:.9}100%{r:130px;opacity:0}}.q{animation:q 1.5s ease-out infinite}"
            "@keyframes dr{0%{stroke-dashoffset:140}9%,100%{stroke-dashoffset:0}}.dr{stroke-dasharray:140;animation:dr 9s ease-out infinite both}", 23)
    rnd = random.Random(11); Q = [(215, 205), (520, 130), (440, 300)]; cl = [(140, 110, 60), (250, 320, 60), (400, 180, 80), (620, 270, 60), (620, 90, 50)]; pts = []
    while len(pts) < 175:
        cx, cy, sd = rnd.choice(cl); x, y = rnd.gauss(cx, sd), rnd.gauss(cy, sd * .8)
        if 34 < x < W - 34 and 20 < y < H - 20 and all(math.dist((x, y), q) > 46 for q in Q) and all(math.dist((x, y), p) > 17 for p in pts): pts.append((x, y))
    s.add(dots([p for i, p in enumerate(pts) if i % 3], MIST, 5.5)); s.add(dots(pts[::3], RAMP[1], 5))
    for k, q in enumerate(Q):
        near = sorted(pts, key=lambda p: math.dist(p, q))[:7]; dl = f"animation-delay:{k*3-1}s"
        s.add(f'<g class="sh" style="{dl}"><circle class="q" cx="{q[0]}" cy="{q[1]}" r="60" fill="none" stroke="{BLUE}" stroke-width="3"/>' +
              "".join(f'<path class="dr" style="{dl}" d="M{q[0]} {q[1]}L{x:.1f} {y:.1f}" stroke="{BLUE}" stroke-width="3"/>' for x, y in near) + dots(near, BLUE, 8) + f'<circle cx="{q[0]}" cy="{q[1]}" r="14" fill="{NAVY}"/></g>')
    s.save("art-soc.svg")

def feedback():
    s = art("@keyframes f{0%,8%{transform:translate(var(--x),var(--y));opacity:.4}34%,74%{transform:none;opacity:1}100%{transform:translate(var(--x),var(--y));opacity:.4}}.f{animation:f 7s cubic-bezier(.6,0,.2,1) infinite}", 24)
    rnd = random.Random(3); x0, x1, y0, y1 = 200, 540, 90, 310; P = []
    def seg(a, b, col):
        n = round(math.dist(a, b) / 17); P.extend(((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), col) for i in range(n))
    for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]: seg(a, b, 3)
    seg((x0 + 12, y0 + 12), (370, 218), 2); seg((370, 218), (x1, y0), 2); seg((x0 + 12, y1 - 12), (318, 202), 1); seg((x1 - 12, y1 - 12), (422, 202), 1)
    for (x, y), c in P:
        tx, ty = rnd.uniform(40, 700), rnd.uniform(0, 400)
        s.add(f'<circle class="f" style="--x:{tx-x:.0f}px;--y:{ty-y:.0f}px;animation-delay:{(x-200)/340*.7-3.5:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="6.4" fill="{RAMP[c]}"/>')
    s.save("art-feedback.svg")

# ---------------------------------------------------------------- real websites gliding past
SITES = [("portfolio", "hassanshahzad.site"), ("probe", "Probe"), ("resume", "ResumeScreen.AI"), ("vyper", "VYPER")]

def sites():
    alt = "Screenshots of live projects: " + ", ".join(n for _, n in SITES) + "."
    for name, w, h, fw, y in (("sites.svg", 1200, 500, 560, 50), ("sites-narrow.svg", 640, 470, 520, 44)):
        fh = fw * .625; step = fw + 36; n = len(SITES)
        s = Svg(w, h, alt, f"@keyframes sl{{to{{transform:translateX({-step*n}px)}}}}.sl{{animation:sl {n*9}s linear infinite}}", 28, glitter=30, seed=6)
        s.defs += f'<clipPath id="cp"><rect width="{w}" height="{h}" rx="28"/></clipPath><clipPath id="in"><path d="M0 34H{fw}V{fh+18:.0f}a16 16 0 0 1-16 16H16a16 16 0 0 1-16-16z"/></clipPath>'
        for k, _ in SITES:
            b = base64.b64encode((HERE / f"shots/{k}.webp").read_bytes()).decode()
            s.defs += f'<g id="s-{k}"><rect y="14" width="{fw}" height="{fh+34}" rx="18" fill="{SHADE}" opacity=".16"/><rect width="{fw}" height="{fh+34}" rx="16" fill="{WHITE}"/>{dots([(20, 17), (38, 17), (56, 17)], RAMP[0], 5)}<image y="34" width="{fw}" height="{fh}" clip-path="url(#in)" href="data:image/webp;base64,{b}"/></g>'
        s.add('<g clip-path="url(#cp)"><g class="sl">')
        for i in range(n + math.ceil(w / step)):
            k, t = SITES[i % n]; x = 40 + i * step
            s.add(f'<use href="#s-{k}" x="{x}" y="{y}"/>'); s.text(x + 78, y + 23, t, "b", 15, SOFT)
        s.add("</g></g>"); s.save(name)

# ---------------------------------------------------------------- certificates, a few by name (all are on hassanshahzad.site/certifications)
CERTS = [("Google AI Professional", "Google"), ("AI Fluency for Builders", "Anthropic × CodePath"), ("Generative AI Developer", "HEC Pakistan"),
         ("Agentic AI Developer", "Pak Angels"), ("Ethics of AI", "UNESCO"), ("Intro to Data Science", "Cisco")]

def certs():
    alt = "20+ certificates, including " + ", ".join(f"{a} from {b}" for a, b in CERTS) + "."
    css = ("@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}.fl{animation:fl 5s ease-in-out infinite}"
           "@keyframes gl{0%,55%{transform:translateX(-160px) skewX(-20deg)}85%,100%{transform:translateX(460px) skewX(-20deg)}}.gl{animation:gl 6s ease-in-out infinite}")
    def card(s, k, x, y, w, h, a, b, fa, fb):
        c = f"cc{k}"; s.defs += f'<clipPath id="{c}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18"/></clipPath>'
        s.add(f'<g class="fl" style="animation-delay:{-k*.8:.1f}s"><rect x="{x}" y="{y+9}" width="{w}" height="{h}" rx="18" fill="{SHADE}" opacity=".16"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="18" fill="{WHITE}"/>'
              f'<g clip-path="url(#{c})"><rect class="gl" style="animation-delay:{k*.35-3:.2f}s" x="{x}" y="{y-10}" width="70" height="{h+20}" fill="{BLUE}" opacity=".16"/></g>'
              f'<path d="M{x+36} {y+h/2+6}l-7 24 13-7 13 7-7-24" fill="{RAMP[1]}"/><circle cx="{x+42}" cy="{y+h/2-6}" r="19" fill="{BLUE}"/>')
        s.star(x + 42, y + h / 2 - 6, 11, k * .5, 3); s.text(x + 78, y + h / 2 - 3, a, "b", fa); s.text(x + 78, y + h / 2 + fb + 6, b, "t", fb, SOFT); s.add("</g>")
    s = Svg(1200, 440, alt, css, 28, glitter=44, seed=9); ink = s.shine(560)
    s.text(48, 238, "20+", "d", 150, ink); s.text(58, 306, "certificates, each one", "b", 27); s.text(58, 342, "with a link to verify it", "b", 27)
    for k, (a, b) in enumerate(CERTS): card(s, k, 482 + k % 2 * 344, 44 + k // 2 * 122, 328, 100, a, b, 19, 17)
    s.save("certs.svg")
    s = Svg(640, 1130, alt, css, 28, glitter=40, seed=10); ink = s.shine(640)
    s.text(36, 196, "20+", "d", 170, ink); s.text(43, 262, "certificates, each one", "b", 34); s.text(43, 306, "with a link to verify it", "b", 34)
    for k, (a, b) in enumerate(CERTS): card(s, k, 40, 350 + k * 126, 560, 106, a, b, 29, 24)
    s.save("certs-narrow.svg")

# ---------------------------------------------------------------- tools in orbit around n8n
INNER = [("openai", "OpenAI"), ("pinecone", "Pinecone"), ("supabase", "Supabase"), ("gmail", "Gmail"), ("python", "Python"), ("", "Groq")]
OUTER = [("react", "React"), ("nextdotjs", "Next.js"), ("typescript", "TypeScript"), ("flask", "Flask"), ("postgresql", "PostgreSQL"), ("", "Whisper")]

TOOL_CSS = "@keyframes beat{0%,100%{stroke-width:3px}50%{stroke-width:9px}}.b{animation:beat 3s ease-in-out infinite}@keyframes spin{to{transform:rotate(360deg)}}.s{animation:spin 80s linear infinite}"
TOOL_ALT = "n8n at the centre with the tools I connect to it: " + ", ".join(n for _, n in INNER + OUTER) + "."

def hub(s, cx, cy, size):
    s.add(f'<g transform="translate({cx} {cy})"><g class="s">')
    for b in range(5):
        r = size * 3 + b * 9; m = round(2 * math.pi * r / 11)
        s.add(f'<g class="b" style="animation-delay:{b*.4-3}s">' + dots([(r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m)) for i in range(m)], RAMP[3 - b if b < 4 else 0], 2.5).replace(' stroke-width="5"', '') + "</g>")
    s.add(f'</g></g><circle cx="{cx}" cy="{cy}" r="{size*2.6}" fill="{WHITE}"/>' + icon("n8n", cx, cy, size * 3.4))

def chip_width(lg, n, size): return width(n, "b", size) + (size * 1.5 if lg else 0) + size * 1.7

def chip(s, lg, n, size):
    """White pill with logo and name, centred on 0,0."""
    ic = size * 1.5 if lg else 0; cw = chip_width(lg, n, size); ch = size * 2.2; box = f'x="{-cw/2:.0f}" width="{cw:.0f}" height="{ch:.0f}" rx="{ch/2:.0f}"'
    s.add(f'<rect {box} y="{-ch/2+5:.0f}" fill="{SHADE}" opacity=".13"/><rect {box} y="{-ch/2:.0f}" fill="{WHITE}"/>' + (icon(lg, -cw / 2 + size * 1.45, 0, size * 1.1) if lg else ""))
    s.text(round(ic / 2, 1), round(size * .35, 1), n, "b", size, NAVY, "middle")

def orbit(name, w, h, rings, size):
    s = Svg(w, h, TOOL_ALT, TOOL_CSS, 28, glitter=44, seed=12); cx, cy = w / 2, h / 2; hub(s, cx, cy, size)
    for (rx, ry, dur, d), items in zip(rings, (INNER, OUTER)):
        p = f"M{cx-rx} {cy}a{rx} {ry} 0 1 {int(d>0)} {2*rx} 0a{rx} {ry} 0 1 {int(d>0)} {-2*rx} 0"
        s.add(f'<path d="{p}" fill="none" stroke="{MIST}" stroke-width="4" stroke-dasharray="0 13" stroke-linecap="round"/>')
        for i, (lg, n) in enumerate(items):
            f = i / len(items); a = 2 * math.pi * f
            s.add('<g class="mv">'); chip(s, lg, n, size); s.add(f'<animateMotion dur="{dur}s" begin="{-dur*f:.2f}s" repeatCount="indefinite" path="{p}"/></g>')
            s.add(f'<g class="still" transform="translate({cx-rx*math.cos(a):.0f} {cy-ry*math.sin(a)*d:.0f})">'); chip(s, lg, n, size); s.add("</g>")
    s.save(name)

def rows(name, w, h, size):
    s = Svg(w, h, TOOL_ALT, TOOL_CSS, 28, glitter=40, seed=12); hub(s, w / 2, 178, size + 2); every = INNER + OUTER
    s.defs += f'<clipPath id="cp"><rect width="{w}" height="{h}" rx="28"/></clipPath>'; s.add('<g clip-path="url(#cp)">')
    for r in range(3):
        items = every[r * 4:r * 4 + 4]; total = sum(chip_width(l, n, size) + 20 for l, n in items); x = 0
        a, b = (0, -total) if r % 2 == 0 else (-total, 0)
        s.css += f"@keyframes r{r}{{from{{transform:translateX({a:.0f}px)}}to{{transform:translateX({b:.0f}px)}}}}.r{r}{{animation:r{r} {18+r*3}s linear infinite}}"
        s.add(f'<g class="r{r}">')
        for lg, n in items * (1 + math.ceil(w / total)):
            cw = chip_width(lg, n, size); s.add(f'<g transform="translate({x+cw/2:.0f} {372+r*88})">'); chip(s, lg, n, size); s.add("</g>"); x += cw + 20
        s.add("</g>")
    s.add("</g>"); s.save(name)

def footer():
    for name, w, h, fs in (("footer.svg", 1200, 260, 50), ("footer-narrow.svg", 640, 340, 58)):
        s = Svg(w, h, "Got an idea? Let's build it. Email me.", "@keyframes m{to{transform:translateX(-240px)}}.m{animation:m linear infinite}", 28, glitter=36, seed=14)
        s.defs += f'<clipPath id="cp"><rect width="{w}" height="{h}" rx="28"/></clipPath>'; s.add('<g clip-path="url(#cp)">')
        for r in range(5):
            s.add(f'<g class="m" style="animation-duration:{15-r*2}s">' + dots([(x, h - 82 + r * 17 + math.sin(x / 240 * 2 * math.pi + r * .9) * 15) for x in range(-12, w + 252, 12)], [STAR, RAMP[0], RAMP[1], RAMP[2], RAMP[3]][r], 2.6 + r * .5) + "</g>")
        s.add("</g>"); ink = s.shine(w)
        if w > 700: s.text(56, 106, "Got an idea? Let's build it.", "d", fs, ink)
        else: s.text(40, 100, "Got an idea?", "d", fs, ink); s.text(40, 170, "Let's build it.", "d", fs, ink)
        s.save(name)

def button(name, text, hot=False):
    w = round(width(text, "b", 20) + 54); s = Svg(w, 52, text, radius=26, glitter=0)
    if hot: s.add(f'<rect width="{w}" height="52" rx="26" fill="{NAVY}"/>')
    s.text(w / 2, 33, text, "b", 20, WHITE if hot else NAVY, "middle"); s.save(name)

if __name__ == "__main__":
    for old in OUT.glob("*.svg"): old.unlink()
    for theme in (DAY, NIGHT):
        use(theme)
        hero(); probe(); resume(); career(); soc(); feedback(); sites(); certs(); footer()
        orbit("orbit.svg", 1200, 600, [(275, 140, 46, 1), (490, 240, 72, -1)], 23); rows("orbit-narrow.svg", 640, 624, 27)
        button("btn-portfolio.svg", "Portfolio", True); button("btn-cv.svg", "CV"); button("btn-linkedin.svg", "LinkedIn"); button("btn-email.svg", "Email me")
