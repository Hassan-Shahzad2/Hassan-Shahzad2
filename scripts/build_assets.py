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
DAY = dict(NAVY="#0f2340", BLUE="#2f7fe0", DEEP="#1b5fb0", SOFT="#2f4a6d", WIRE="#8fc1f2", WHITE="#ffffff", SHADE="#1b5fb0", PALE="#c4dff8", GRID="#b5d7f7", MIST="#ffffff", GLINT="#8fd0ff", INVERT="#ffffff", SHIRT="#2f7fe0", SLEEVE="#1f66bf", PANTS="#22406b", CHAIR="#6fa9e6", DESK="#ffffff", CASE="#0f2340", CUP="#ffffff", VOICE="#2f7fe0",
           RAMP=["#9ccdfb", "#68b1f7", "#2f7fe0", "#1d5cb0", "#0f2340"], SKY=["#f3f9ff", "#cfe7fe", "#9dcdfb", "#97e4fb", "#6fb2f3"], SUFFIX="")
NIGHT = dict(NAVY="#f2f8ff", BLUE="#62b0ff", DEEP="#a5d3ff", SOFT="#c3d8f2", WIRE="#4877b5", WHITE="#274b85", SHADE="#040b1d", PALE="#3a5c92", GRID="#27467c", MIST="#4d78b6", GLINT="#5cb8ff", INVERT="#0f2340", SHIRT="#e4f0ff", SLEEVE="#bcd8f7", PANTS="#7fa6dc", CHAIR="#3f6db3", DESK="#a9c9f0", CASE="#dbeaff", CUP="#e4f0ff", VOICE="#2f7fe0",
             RAMP=["#3d6db0", "#4b90de", "#62b0ff", "#a5d3ff", "#f2f8ff"], SKY=["#0b1737", "#12295a", "#1f4c90", "#2b6fae", "#2c66b0"], SUFFIX="-night")

BRIGHT = {"postgresql": "#9db9ff", "python": "#8cc4f5", "typescript": "#7dbdf7", "react": "#61dafb", "googleforms": "#c3a6ff", "googlemaps": "#86b4ff", "googlesheets": "#4fd08c"}  # logos that need lifting at night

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
        s.glitter, s.seed, s.boxes = glitter, seed, []
    def stars(s):
        """Glitter that keeps clear of every piece of text."""
        rnd = random.Random(s.seed); body, s.body = s.body, []; tries = 0
        while len(s.body) < s.glitter and tries < 4000:
            tries += 1; x, y, z = rnd.uniform(14, s.w - 14), s.top + rnd.uniform(14, s.h - 14), rnd.choice([3, 4, 5, 6, 9, 13])
            if any(a - z - 6 < x < c + z + 6 and b - z - 5 < y < d + z + 5 for a, b, c, d in s.boxes): continue
            s.star(x, y, z, rnd.uniform(0, 5), rnd.uniform(2.4, 5), "#68b1f7" if z < 5 and rnd.random() < .5 else STAR)
        s.body += body
    def add(s, x): s.body.append(x)
    def star(s, x, y, r, delay=0, dur=3.5, fill=STAR):
        q = r * .16
        s.add(f'<path class="tw" style="animation:tw {dur:.1f}s ease-in-out -{delay:.1f}s infinite" fill="{fill}" d="M{x:.0f} {y-r:.1f}Q{x+q:.1f} {y-q:.1f} {x+r:.1f} {y:.0f}Q{x+q:.1f} {y+q:.1f} {x:.0f} {y+r:.1f}Q{x-q:.1f} {y+q:.1f} {x-r:.1f} {y:.0f}Q{x-q:.1f} {y-q:.1f} {x:.0f} {y-r:.1f}"/>')
    def text(s, x, y, t, k="t", size=20, fill=None, anchor="start"):
        fill = fill or NAVY
        s.used.setdefault(k, set()).update(t)
        w = width(t, k, size); x0 = x - (w / 2 if anchor == "middle" else 0); s.boxes.append((x0, y - size * .8, x0 + w, y + size * .25))
        t = t.replace("&", "&amp;").replace("<", "&lt;")
        s.add(f'<text class="{k}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{t}</text>')
    def shine(s, w):
        """Navy lettering with a glint of light passing through it."""
        s.defs += (f'<linearGradient id="sh" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{w}" y2="{w*.25:.0f}"><stop offset="0" stop-color="{NAVY}"/><stop offset=".4" stop-color="{NAVY}"/><stop offset=".47" stop-color="{BLUE}"/>'
                   f'<stop offset=".5" stop-color="{GLINT}"/><stop offset=".53" stop-color="{BLUE}"/><stop offset=".6" stop-color="{NAVY}"/><stop offset="1" stop-color="{NAVY}"/>'
                   f'<animateTransform attributeName="gradientTransform" type="translate" values="{-w} 0;{w} 0;{w} 0" keyTimes="0;.55;1" dur="7s" repeatCount="indefinite"/></linearGradient>')
        return "url(#sh)"
    def save(s, name):
        s.stars()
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
    "pinecone": "M12 3v18M12 3l-3 3M12 3l3 3M12 11L6 8M12 11l6-3M12 17l-7-3M12 17l7-3", "file": "M14 2H6v20h12V6zM14 2v4h4M9 12h6M9 16h6", "mail": "M3 5h18v14H3zM3 6l9 7 9-7", "window": "M3 5h18v14H3zM3 9h18M6 7h.01M9 7h.01", "medal": "M12 3a5.5 5.5 0 1 0 0 11 5.5 5.5 0 0 0 0-11M8.5 13L7 21l5-3 5 3-1.5-8", "plug": "M9 3v5M15 3v5M6 8h12v3a6 6 0 0 1-12 0zM12 17v4",
    "mic": "M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3M5 11a7 7 0 0 0 14 0M12 18v3", "shield": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM9 12l2 2 4-4",
    "globe": "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18", "code": "M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16", "chip": "M7 7h10v10H7zM10 7V3M14 7V3M10 21v-4M14 21v-4M7 10H3M7 14H3M21 10h-4M21 14h-4",
    "agent": "M6 9h12v9H6zM12 9V5M12 5h.01M9.5 13h.01M14.5 13h.01M3 12v3M21 12v3"}

def icon(name, x, y, size, colour=None):
    k = size / 24; at = f'transform="translate({x-size/2:.1f} {y-size/2:.1f}) scale({k:.3f})"'
    if name in LOGOS: return f'<path {at} fill="{colour or (NAVY if LOGOS[name][0] == "#0f2340" else SUFFIX and BRIGHT.get(name) or LOGOS[name][0])}" d="{LOGOS[name][1]}"/>'
    return f'<path {at} fill="none" stroke="{colour or DEEP}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="{LINES[name]}"/>'

def tile(x, y, name, size=84, round_=False):
    r = size / 2 if round_ else size * .26; box = f'x="{x-size/2}" width="{size}" height="{size}" rx="{r:.0f}"'
    return (f'<rect {box} y="{y-size/2+9}" fill="{SHADE}" opacity=".13"/><rect class="edge" {box} y="{y-size/2}" fill="{WHITE}"/>' + icon(name, x, y, size * .5))

# ---------------------------------------------------------------- hero: real workflows build themselves, run, and hand over to the next
SLOT = 11  # seconds each workflow is on screen

# Every node: key, icon, label, note, desktop x/y, phone column/row. "card" is the wide node with text inside, "sub" a tool plugged into another node.
FLOWS = [
    dict(name="University Counselor", what="answers admission questions from official PDFs", nodes=[
        ("in", "webhook", "Webhook", "student asks", 110, 452, 0, 0), ("ai", "agent", "AI Agent", "answers from the docs", 412, 452, 1, 0, "card"),
        ("m", "openai", "OpenAI", "chat model", 247, 678, 0, 1, "sub"), ("h", "memory", "Memory", "past messages", 412, 678, 1, 1, "sub"), ("p", "pinecone", "Pinecone", "searches the PDFs", 577, 678, 2, 1, "sub"),
        ("s", "supabase", "Supabase", "logs the chat", 692, 452, 2, 0), ("q", "switch", "Switch", "email wanted?", 872, 452, 2, 2), ("g", "gmail", "Gmail", "sends details", 1076, 402, 1, 2), ("r", "reply", "Reply", "back in the chat", 1076, 598, 0, 2)],
        edges=["in ai", "m ai", "h ai", "p ai", "ai s", "s q", "q g", "q r wide", "g r narrow"]),
    dict(name="Probe", what="one turn of a voice interview", nodes=[
        ("in", "webhook", "Webhook", "answer arrives", 110, 452, 0, 0), ("s", "supabase", "Supabase", "gets the session", 272, 452, 1, 0), ("p", "pinecone", "Pinecone", "finds CV details", 434, 452, 2, 0),
        ("e", "openai", "OpenAI", "embeddings", 434, 678, None, None, "sub"), ("ai", "openai", "Evaluator", "scores, asks next", 690, 452, 2, 1, "card"), ("q", "switch", "Check", "first question?", 912, 452, 1, 1),
        ("d", "supabase", "Supabase", "saves the turn", 1076, 402, 0, 1), ("r", "reply", "Respond", "next question", 1076, 598, 0, 2)],
        edges=["in s", "s p", "e p", "p ai", "ai q", "q d", "q r", "d r"]),
    dict(name="SOC Memory", what="recognises security incidents it has seen before", nodes=[
        ("in", "webhook", "Webhook", "report dropped", 92, 452, 0, 0), ("ai", "openai", "Classifier", "names the threat", 302, 452, 1, 0, "card"), ("a", "shield", "AbuseIPDB", "checks the IP", 502, 452, 2, 0),
        ("p", "pinecone", "Pinecone", "finds old cases", 648, 452, 2, 1), ("e", "openai", "OpenAI", "embeddings", 648, 678, None, None, "sub"), ("q", "switch", "Switch", "seen before?", 792, 452, 1, 1),
        ("c", "openai", "Compare", "with old cases", 944, 384, 0, 1), ("n", "openai", "New threat", "writes a playbook", 944, 598, 1, 2), ("g", "gmail", "Gmail", "sends the alert", 1108, 490, 0, 2)],
        edges=["in ai", "ai a", "a p", "e p", "p q", "q c", "q n", "c g", "n g"]),
    dict(name="Lead Generator", what="finds businesses and writes the first email", nodes=[
        ("in", "googleforms", "Form", "who to find", 90, 452, 0, 0), ("m", "googlemaps", "Maps", "finds places", 232, 452, 1, 0), ("w", "globe", "Website", "opens each one", 374, 452, 2, 0),
        ("c", "code", "Code", "finds the email", 516, 452, 2, 1), ("s", "googlesheets", "Sheets", "saves the lead", 658, 452, 1, 1), ("ai", "agent", "AI Writer", "writes the email", 878, 452, 0, 1, "card"),
        ("o", "openai", "OpenAI", "chat model", 878, 678, None, None, "sub"), ("g", "gmail", "Gmail", "sends it", 1100, 452, 0, 2)],
        edges=["in m", "m w", "w c", "c s", "s ai", "o ai", "ai g"]),
    dict(name="Resume Screening", what="reads every CV and replies to every candidate", nodes=[
        ("in", "webhook", "Webhook", "candidate applies", 110, 452, 0, 0), ("f", "file", "PDF", "reads the CV", 282, 452, 1, 0), ("ai", "agent", "AI Screening", "scores against the job", 540, 452, 2, 0, "card"),
        ("o", "chip", "Groq", "fast LLM", 540, 678, None, None, "sub"), ("s", "supabase", "Supabase", "saves the result", 782, 452, 2, 1), ("q", "switch", "Switch", "good fit?", 930, 452, 1, 1),
        ("y", "gmail", "Gmail", "shortlisted", 1086, 402, 0, 1), ("n", "gmail", "Gmail", "not selected", 1086, 598, 1, 2)],
        edges=["in f", "f ai", "o ai", "ai s", "s q", "q y", "q n"]),
]

def hero_css(n):
    """One set of keyframes, shared by all workflows; each workflow just starts later."""
    T = SLOT * n; pc = lambda sec: f"{sec/T*100:.3f}%"; out, gone = SLOT - .75, SLOT - .1
    css = f".wf *{{animation-duration:{T}s;animation-iteration-count:infinite;animation-delay:inherit}}.nd,.ck{{transform-box:fill-box;transform-origin:center}}.wire{{stroke-dasharray:1 1}}"
    css += f"@keyframes cap{{0%{{opacity:0;transform:translateY(12px)}}{pc(.5)},{pc(out)}{{opacity:1;transform:none}}{pc(gone)},100%{{opacity:0;transform:translateY(-10px)}}}}.cap{{animation-name:cap}}"
    css += f"@keyframes run{{0%,{pc(5)}{{opacity:0}}{pc(5.3)},{pc(out-.2)}{{opacity:1}}{pc(out)},100%{{opacity:0}}}}.run{{animation-name:run}}"
    css += f"@keyframes on{{0%{{opacity:.3}}{pc(.4)},{pc(out)}{{opacity:1}}{pc(gone)},100%{{opacity:.3}}}}.on{{animation-name:on}}"
    for k in range(9):
        a = .2 + k * .48; c = 5.4 + k * .38
        css += (f"@keyframes n{k}{{0%,{pc(a)}{{opacity:0;transform:translate({(-1)**k*16}px,34px) scale(.7) rotate({(-1)**k*7}deg)}}{pc(a+.45)}{{opacity:1;transform:scale(1.1)}}{pc(a+.7)},{pc(out)}{{opacity:1;transform:none}}{pc(gone)},100%{{opacity:0;transform:translateY(-14px)}}}}.n{k}{{animation-name:n{k}}}"
                f"@keyframes w{k}{{0%,{pc(a+.4)}{{stroke-dashoffset:1;opacity:1}}{pc(a+.95)},{pc(out)}{{stroke-dashoffset:0;opacity:1}}{pc(gone)}{{stroke-dashoffset:0;opacity:0}}{pc(gone+.05)},100%{{stroke-dashoffset:1;opacity:0}}}}.w{k}{{animation-name:w{k}}}"
                f"@keyframes c{k}{{0%,{pc(c)}{{opacity:0;transform:scale(0)}}{pc(c+.25)}{{opacity:1;transform:scale(1.35)}}{pc(c+.45)},{pc(out)}{{opacity:1;transform:none}}{pc(gone)},100%{{opacity:0;transform:scale(0)}}}}.c{k}{{animation-name:c{k}}}")
    return css + "@media(prefers-reduced-motion:reduce){.wf:not(.first){display:none}}"

def captured(s, fn):
    n = len(s.body); fn(); out = "".join(s.body[n:]); del s.body[n:]; return out

def label(s, x, y, a, b="", size=22, sub=18):
    s.text(x, y, a, "b", size, NAVY, "middle")
    if b: s.text(x, y + sub * 1.3, b, "t", sub, SOFT, "middle")

SHORT = {"answers from the docs": "reads the docs", "searches the PDFs": "PDF search", "scores against the job": "scores the fit", "finds CV details": "CV search", "scores, asks next": "scores, asks", "opens each one": "opens it", "writes the email": "writes it", "with old cases": "old cases", "saves the turn": "saves it"}  # phone notes

def draw_flow(s, f, i, total, phone):
    size, la, lb, gap = (92, 27, 22, 35) if phone else (84, 22, 18, 30); box = {}
    items = [n for n in f["nodes"] if not (phone and n[6] is None)]
    for k, n in enumerate(items):
        kind = n[8] if len(n) > 8 else "tile"; x, y = ((112, 320, 528)[n[6]], 552 + n[7] * 200) if phone else n[4:6]
        w, h = (324 if n[2] != "AI Screening" else 330, 118) if kind == "card" and not phone else (size, size)
        if kind == "card" and not phone: w = {"University Counselor": 324, "Probe": 288, "SOC Memory": 270, "Lead Generator": 270, "Resume Screening": 322}[f["name"]]
        box[n[0]] = dict(x=x, y=y, w=w, h=h, k=k, kind=kind, foot=y + h / 2 if kind == "card" and not phone else y + h / 2 + gap + lb * 1.6, icon=n[1], a=n[2], b=SHORT.get(n[3], n[3]) if phone else n[3])
    def path(a, b):
        A, B = box[a], box[b]
        if A["kind"] == "sub":  # a tool plugs in from below
            off = max(-90, min(90, (A["x"] - B["x"]) * .5)) if B["kind"] == "card" and not phone else (A["x"] - B["x"]) * .12
            return f"M{B['x']+off:.0f} {B['foot']:.0f}C{B['x']+off:.0f} {B['foot']+50:.0f} {A['x']} {A['y']-A['h']/2-46:.0f} {A['x']} {A['y']-A['h']/2:.0f}"
        d = 1 if B["x"] >= A["x"] else -1; x1, x2 = A["x"] + d * A["w"] / 2, B["x"] - d * B["w"] / 2
        if A["x"] == B["x"]:  # around the outside to the row below
            e = 1 if A["x"] > s.w / 2 else -1; x1 = A["x"] + e * A["w"] / 2; far = A["x"] + e * (A["w"] / 2 + (56 if phone else 62))
            return f"M{x1:.0f} {A['y']}C{far:.0f} {A['y']} {far:.0f} {B['y']} {x1:.0f} {B['y']}"
        if A["y"] == B["y"]: return f"M{x1:.0f} {A['y']}H{x2:.0f}"
        if phone: return f"M{A['x']} {A['foot']:.0f}C{A['x']} {B['y']} {A['x']} {B['y']} {x2:.0f} {B['y']}"
        m = (x1 + x2) / 2; return f"M{x1:.0f} {A['y']}C{m:.0f} {A['y']} {m:.0f} {B['y']} {x2:.0f} {B['y']}"
    delay = i * SLOT - 9.4 - (SLOT * total if i else 0)  # opens on a finished, running workflow
    s.add(f'<g class="wf{"" if i else " first"}" style="animation-delay:{delay:.1f}s">'); runs = []
    for e in f["edges"]:
        a, b, *only = e.split()
        if a not in box or b not in box or (only and only[0] != ("narrow" if phone else "wide")): continue
        p = path(a, b); sub = box[a]["kind"] == "sub"; k = max(box[a]["k"], box[b]["k"])
        s.add(f'<path class="wire w{k}" pathLength="1" d="{p}" fill="none" stroke="{BLUE if sub else NAVY}" stroke-width="3.5" stroke-linecap="round"/>')
        runs += [mover(p, 1.5, -q * .75, BLUE if not sub else RAMP[1], (7 if phone else 6.5) if not sub else 5) for q in range(1 if not sub else 2)]
    s.add('<g class="run">' + "".join(runs) + "</g>")
    for n in box.values():
        x, y, w, h = n["x"], n["y"], n["w"], n["h"]
        if n["kind"] == "card" and not phone:
            def body():
                s.add(f'<rect x="{x-w/2}" y="{y-h/2+11}" width="{w}" height="{h}" rx="26" fill="{SHADE}" opacity=".15"/><rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="26" fill="{WHITE}" stroke="{BLUE}" stroke-width="4"/>' + icon(n["icon"], x - w / 2 + 52, y, 52))
                s.text(x - w / 2 + 92, y - 2, n["a"], "b", 28); s.text(x - w / 2 + 92, y + 26, n["b"], "t", 17.5, SOFT)
        else:
            def body():
                s.add(tile(x, y, n["icon"], size, n["kind"] == "sub") + (f'<rect x="{x-size/2}" y="{y-size/2}" width="{size}" height="{size}" rx="{size*.26:.0f}" fill="none" stroke="{BLUE}" stroke-width="4"/>' if n["kind"] == "card" else ""))
                label(s, x, y + size / 2 + gap, n["a"], n["b"], la, lb)
        s.add(f'<g class="nd n{n["k"]}">{captured(s, body)}</g>')
        cx, cy = x + w / 2 - 5, y - h / 2 + 5
        if n["kind"] != "sub": s.add(f'<g class="ck c{n["k"]}"><circle cx="{cx}" cy="{cy}" r="13" fill="#1fae6b" stroke="{WHITE}" stroke-width="3"/><path d="M{cx-5} {cy}l3.6 3.8 6.6-7" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>')
    # caption and progress, in step with the workflow
    if phone:
        cap = captured(s, lambda: (s.text(124, 1172, f["name"], "b", 30), s.text(124, 1208, f["what"], "t", 21.5, SOFT)))
    else:
        cap = captured(s, lambda: (s.text(128, 814, f["name"], "b", 25), s.text(128 + width(f["name"], "b", 25) + 16, 814, f["what"], "t", 21, SOFT)))
    px, py = (44 + i * 34, 1246) if phone else (1010 + i * 28, 806)
    s.add(f'<g class="cap">{cap}</g><circle class="on" cx="{px}" cy="{py}" r="7" fill="{BLUE}" opacity="{1 if not i else .3}"/></g>')

def tagline(s, x, y, size):
    """The n8n line sits on its own solid pill, so the background can't swallow it."""
    t = "Agents and automations in n8n"; w = width(t, "b", size) + size * 3.3; h = size * 2.1
    s.add(f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h:.0f}" rx="{h/2:.0f}" fill="{NAVY}"/>' + icon("n8n", x + size * 1.45, y + h / 2, size * 1.35))
    s.text(x + size * 2.55, round(y + h / 2 + size * .36, 1), t, "b", size, INVERT)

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
    alt = "Muhammad Hassan Shahzad, AI Systems Developer. Agents and automations in n8n. Five of my workflows take turns building themselves node by node and running: " + ", ".join(f["name"] for f in FLOWS) + "."
    for phone in (False, True):
        s = Svg(*((640, 1286) if phone else (1200, 860)), alt, hero_css(len(FLOWS)), 28, glitter=46 if phone else 56, seed=8 if phone else 5)
        ink = s.shine(s.w)
        if phone:
            fs = 556 / width("Muhammad", "d", 1)
            for i, w in enumerate(["Muhammad", "Hassan", "Shahzad"]): s.text(40, 116 + i * fs * 1.12, w, "d", round(fs, 1), ink)
            sky_light(s, 540, 306, 32); s.text(540, 384, "Night in Karachi" if SUFFIX else "Day in Karachi", "t", 21, SOFT, "middle"); s.text(43, 396, "AI Systems Developer", "b", 36, DEEP); tagline(s, 42, 420, 25)
        else:
            fs = 1080 / width("Muhammad Hassan", "d", 1)
            s.text(56, 132, "Muhammad Hassan", "d", round(fs, 1), ink); s.text(56, 132 + fs * 1.12, "Shahzad", "d", round(fs, 1), ink)
            sky_light(s, 1080, 212, 38); s.text(1080, 306, "Night in Karachi" if SUFFIX else "Day in Karachi", "t", 18, SOFT, "middle"); s.text(60, 304, "AI Systems Developer", "b", 38, DEEP); tagline(s, 60 + width("AI Systems Developer", "b", 38) + 24, 268, 23)
        s.add(icon("n8n", 82, 1180 if phone else 806, 66 if phone else 58))
        for i, f in enumerate(FLOWS): draw_flow(s, f, i, len(FLOWS), phone)
        s.save("hero-narrow.svg" if phone else "hero.svg")

# ---------------------------------------------------------------- Probe: one interview turn
STEPS = [("webhook", "Webhook", "answer arrives"), ("supabase", "Supabase", "gets the session"), ("pinecone", "Pinecone", "finds CV details"),
         ("openai", "OpenAI", "scores, asks next"), ("supabase", "Supabase", "saves the turn"), ("reply", "Respond", "next question")]
TALK = 12  # seconds: the AI asks, the candidate answers, the answer is scored

def interview(s, tx, ty, k):
    '''A candidate at a desk, interviewed by the AI on the laptop.'''
    pc = lambda sec: f"{sec/TALK*100:.2f}%"
    def during(name, a, b):  # visible only between a and b
        s.css += f"@keyframes {name}{{0%,{pc(max(0,a))}{{opacity:0;transform:translateY(8px) scale(.94)}}{pc(a+.35)},{pc(b)}{{opacity:1;transform:none}}{pc(b+.3)},100%{{opacity:0;transform:translateY(-6px)}}}}.{name}{{animation:{name} {TALK}s ease infinite -1.5s;transform-box:fill-box;transform-origin:center}}"
    during("ask", .1, 4.6); during("ans", 5, 9.4); during("ok", 9.7, 11.6)
    s.css += (f"@keyframes bar{{0%,100%{{transform:scaleY(.25)}}50%{{transform:scaleY(1)}}}}.bar{{transform-box:fill-box;transform-origin:center;animation:bar .62s ease-in-out infinite}}"
              f"@keyframes blink{{0%,93%,100%{{transform:scaleY(1)}}96%{{transform:scaleY(.08)}}}}.blink{{transform-box:fill-box;transform-origin:center;animation:blink 4.2s infinite}}"
              f"@keyframes ring{{0%{{transform:scale(1);opacity:.7}}100%{{transform:scale(1.5);opacity:0}}}}.ring{{transform-box:fill-box;transform-origin:center;animation:ring 1.7s ease-out infinite}}"
              f"@keyframes nod{{0%,{pc(1)},{pc(2.2)},{pc(4.6)}{{transform:rotate(0)}}{pc(1.6)},{pc(2.8)}{{transform:rotate(3.5deg)}}{pc(5.6)},{pc(7.4)},{pc(9)}{{transform:rotate(-3deg)}}{pc(6.5)},{pc(8.2)}{{transform:rotate(1.5deg)}}{pc(10)},100%{{transform:rotate(0)}}}}.nod{{animation:nod {TALK}s ease-in-out infinite -1.5s;transform-origin:318px 322px}}"
              f"@keyframes arm{{0%,{pc(5)}{{transform:rotate(0)}}{pc(5.7)},{pc(7.3)},{pc(8.9)}{{transform:rotate(-46deg)}}{pc(6.5)},{pc(8.1)}{{transform:rotate(-24deg)}}{pc(9.7)},100%{{transform:rotate(0)}}}}.arm{{animation:arm {TALK}s ease-in-out infinite -1.5s;transform-origin:356px 424px}}"
              f"@keyframes lips{{0%,100%{{transform:scaleY(.2)}}50%{{transform:scaleY(1)}}}}.lips{{transform-box:fill-box;transform-origin:center;animation:lips .42s ease-in-out infinite}}"
              f"@keyframes rec{{50%{{opacity:.2}}}}.rec{{animation:rec 1.4s infinite}}@keyframes br{{50%{{transform:translateY(-2.5px)}}}}.br{{animation:br 4s ease-in-out infinite}}@keyframes steam{{0%{{opacity:0;transform:translateY(6px)}}40%{{opacity:.8}}100%{{opacity:0;transform:translateY(-14px)}}}}.steam{{animation:steam 3.4s ease-out infinite}}")
    skin, skin2, hair = "#d9a27c", "#c58a64", "#141c2e"
    a = s.add; a(f'<g transform="translate({tx} {ty}) scale({k})">')
    a(f'<ellipse cx="630" cy="606" rx="470" ry="13" fill="{SHADE}" opacity=".16"/>')
    # chair
    a(f'<path d="M286 540V584M242 602L286 582L330 602" stroke="{CHAIR}" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M214 356C204 420 208 470 226 528" stroke="{CHAIR}" stroke-width="22" fill="none" stroke-linecap="round"/><rect x="220" y="520" width="150" height="24" rx="12" fill="{CHAIR}"/>')
    # legs
    a(f'<path d="M284 500H404Q424 500 422 522L414 584" stroke="{PANTS}" stroke-width="44" fill="none" stroke-linecap="butt" stroke-linejoin="round"/><path d="M394 582H438C462 582 474 592 476 604H394Z" fill="{NAVY}"/>')
    # body and head
    a(f'<g class="br"><path d="M300 316C264 326 246 356 244 400L240 508Q240 522 254 522H346Q360 522 360 508L362 398C362 352 356 328 334 316Z" fill="{SHIRT}"/>')
    a(f'<g class="nod"><path d="M298 280L298 322Q318 338 338 322L338 296Z" fill="{skin2}"/><path d="M302 316Q318 334 340 318L344 328Q320 348 296 326Z" fill="{CUP}"/>'
      f'<path d="M300 246C300 212 320 196 346 197C370 198 382 214 381 236L382 246L393 264Q395 270 384 272L383 281Q386 285 382 288Q385 294 380 298C380 310 372 315 358 314C334 312 306 300 300 246Z" fill="{skin}"/>'
      f'<path d="M296 268C278 226 294 184 336 176C366 170 392 186 386 218C372 208 356 212 346 220C344 234 338 242 330 244C326 236 314 240 316 254C317 264 324 268 326 270L320 292C306 290 300 280 296 268Z" fill="{hair}"/>'
      f'<path d="M316 254C312 242 326 238 330 248C333 258 326 270 320 266Z" fill="{skin2}"/><path d="M356 232Q366 226 377 231" stroke="{hair}" stroke-width="4.5" fill="none" stroke-linecap="round"/><ellipse class="blink" cx="369" cy="246" rx="3.6" ry="5" fill="{hair}"/>'
      f'<path d="M326 246L354 245" stroke="{hair}" stroke-width="3"/><rect x="354" y="235" width="25" height="22" rx="9" fill="none" stroke="{hair}" stroke-width="3"/>'
      f'<path d="M370 288Q376 290 382 287" stroke="#7d3f2c" stroke-width="3.2" fill="none" stroke-linecap="round"/><g class="ans"><ellipse class="lips" cx="377" cy="288" rx="7" ry="6.5" fill="#6b2f22"/></g>'
      f'</g></g>')
    # desk, plant, mug
    a(f'<path d="M470 442L458 602M1020 442L1032 602" stroke="{CHAIR}" stroke-width="13" stroke-linecap="round"/><rect x="404" y="430" width="676" height="19" rx="9.5" fill="{DESK}"/><rect x="404" y="443" width="676" height="6" rx="3" fill="{SHADE}" opacity=".18"/>')
    a(f'<path d="M1040 392C1018 372 1016 346 1026 330C1042 346 1046 368 1040 392ZM1042 392C1044 362 1058 344 1076 340C1078 362 1066 384 1042 392ZM1038 392C1020 392 1004 382 998 368C1016 364 1032 374 1038 392Z" fill="#2fae7a"/><path d="M1018 390H1064L1058 430H1024Z" fill="{CUP}"/><path d="M1018 390H1064L1062.500 400H1019.500Z" fill="{SHADE}" opacity=".14"/>')
    a(f'<path d="M506 398H540V422Q540 430 532 430H514Q506 430 506 422Z" fill="{CUP}"/><path d="M540 405Q552 405 552 413T540 421" stroke="{CUP}" stroke-width="4.500" fill="none"/><path class="steam" d="M516 390Q511 383 516 376T516 362" stroke="{STAR}" stroke-width="3" fill="none" stroke-linecap="round"/><path class="steam" style="animation-delay:-1.6s" d="M530 390Q525 383 530 376T530 362" stroke="{STAR}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    # laptop
    X, Y, W0, H0 = 590, 118, 404, 292
    a(f'<rect x="{X-10}" y="{Y-10}" width="{W0+20}" height="{H0+22}" rx="20" fill="{CASE}"/><rect x="{X}" y="{Y}" width="{W0}" height="{H0}" rx="11" fill="#0d2147"/><path d="M{X-44} 420H{X+W0+44}L{X+W0+32} 432Q{X+W0+30} 434 {X+W0+24} 434H{X-24}Q{X-30} 434 {X-32} 432Z" fill="{CASE}"/><rect x="{X+W0/2-34}" y="420" width="68" height="5" rx="2.5" fill="{SHADE}" opacity=".35"/>')
    a(f'<circle class="rec" cx="{X+22}" cy="{Y+24}" r="6.500" fill="#ff5d6c"/>'); s.text(X + 36, Y + 30, "AI interviewer", "b", 17, "#dcebff")
    cx, cy = X + 168, Y + 128  # the interviewer's face
    a(f'<g class="ask"><circle class="ring" cx="{cx}" cy="{cy}" r="68" fill="none" stroke="#5cb8ff" stroke-width="4"/><circle class="ring" style="animation-delay:-.85s" cx="{cx}" cy="{cy}" r="68" fill="none" stroke="#5cb8ff" stroke-width="4"/></g>')
    s.defs += '<radialGradient id="ai" cx=".35" cy=".28" r=".85"><stop offset="0" stop-color="#e2f3ff"/><stop offset=".5" stop-color="#7cc4ff"/><stop offset="1" stop-color="#2f7fe0"/></radialGradient>'
    a(f'<path d="M{cx} {cy-68}V{cy-84}" stroke="#7cc4ff" stroke-width="6" stroke-linecap="round"/><circle class="rec" cx="{cx}" cy="{cy-89}" r="7" fill="#bfe4ff"/><rect x="{cx-84}" y="{cy-18}" width="18" height="38" rx="9" fill="#2f7fe0"/><rect x="{cx+66}" y="{cy-18}" width="18" height="38" rx="9" fill="#2f7fe0"/><circle cx="{cx}" cy="{cy}" r="68" fill="url(#ai)"/><rect x="{cx-50}" y="{cy-34}" width="100" height="70" rx="31" fill="#0b1a3a"/>')
    for d in (-21, 21): a(f'<rect class="blink" x="{cx+d-7}" y="{cy-20}" width="14" height="21" rx="7" fill="#8fe0ff"/>')
    a(f'<path d="M{cx-13} {cy+14}Q{cx} {cy+23} {cx+13} {cy+14}" stroke="#8fe0ff" stroke-width="4" fill="none" stroke-linecap="round"/><g class="ask"><rect x="{cx-26}" y="{cy+7}" width="52" height="22" rx="8" fill="#0b1a3a"/>' + "".join(f'<rect class="bar" style="animation-delay:-{q*.13:.2f}s" x="{cx-22+q*9.5:.1f}" y="{cy+9}" width="5.5" height="17" rx="2.700" fill="#8fe0ff"/>' for q in range(5)) + "</g>")
    # candidate's own camera
    vx, vy = X + W0 - 112, Y + 50
    a(f'<rect x="{vx}" y="{vy}" width="94" height="78" rx="12" fill="#27508f"/><path d="M{vx+18} {vy+78}C{vx+18} {vy+52} {vx+76} {vy+52} {vx+76} {vy+78}Z" fill="{SHIRT}"/><circle cx="{vx+47}" cy="{vy+36}" r="17" fill="{skin}"/><path d="M{vx+29} {vy+35}C{vx+26} {vy+10} {vx+68} {vy+10} {vx+65} {vy+35}C{vx+60} {vy+25} {vx+38} {vy+28} {vx+29} {vy+35}Z" fill="{hair}"/><path d="M{vx+35} {vy+36}h9M{vx+50} {vy+36}h9M{vx+44} {vy+36}h6" stroke="{hair}" stroke-width="2.200"/>')
    s.text(vx + 47, vy + 100, "You", "t", 16, "#a9c9f0", "middle")
    a(f'<rect x="{X+16}" y="{Y+H0-66}" width="{W0-32}" height="50" rx="14" fill="#1b3a72"/>')
    for cls, txt in (("ask", "Tell me about your project."), ("ans", "Listening to the answer"), ("ok", "Answer scored. Next question")):
        a(f'<g class="{cls}">'); s.text(X + W0 / 2 + (13 if cls == "ok" else 0), Y + H0 - 34, txt, "b", 21, "#ffffff", "middle")
        if cls == "ok": a(f'<circle cx="{X+44}" cy="{Y+H0-41}" r="12" fill="#1fae6b"/><path d="M{X+39} {Y+H0-41}l3.500 3.800 6.500-7" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        a("</g>")
    # arm in front, rests on the desk and lifts while answering
    a(f'<path d="M304 356L352 424" stroke="{SLEEVE}" stroke-width="40" stroke-linecap="round"/><g class="arm"><path d="M356 424L440 420" stroke="{SLEEVE}" stroke-width="33" stroke-linecap="round"/><path d="M448 404C462 400 480 404 488 412C492 418 488 424 480 425L452 434C442 434 440 408 448 404Z" fill="{skin}"/></g>')
    # the candidate's voice
    a(f'<g class="ans"><path d="M424 250L442 232V268Z" fill="{CUP}"/><rect x="438" y="214" width="118" height="70" rx="22" fill="{CUP}"/>' + "".join(f'<rect class="bar" style="animation-delay:-{(q*.37)%.62:.2f}s;animation-duration:{.55+(q%3)*.12:.2f}s" x="{455+q*13}" y="{249-h}" width="6.500" height="{2*h}" rx="3.200" fill="{VOICE}"/>' for q, h in enumerate((9, 17, 23, 14, 21, 11, 16))) + "</g></g>")

def probe():
    alt = "A candidate at a desk is interviewed by an AI on a laptop. Behind it, one interview turn in n8n: " + ", ".join(f"{a} {b}" for _, a, b in STEPS) + ". It repeats for every answer."
    T = 9
    def run(s, P, size, back, blen):
        go = math.dist(P[0], P[5]); tot = go + blen; line = f"M{P[0][0]} {P[0][1]}L{P[5][0]} {P[5][1]}{back}"
        s.add(f'<path d="M{P[0][0]} {P[0][1]}L{P[5][0]} {P[5][1]}" stroke="{WIRE}" stroke-width="4"/><path d="M{P[5][0]} {P[5][1]}{back}" fill="none" stroke="{BLUE}" stroke-width="4" stroke-dasharray="0 12" stroke-linecap="round"/>')
        for k in range(10): s.add(mover(line, T, -T + k * .05, [BLUE, BLUE, RAMP[1], RAMP[1], RAMP[0]][k // 2], round(11 - k * .8, 1)))
        for i, (n, *_ ) in enumerate(STEPS):
            h = go * i / 5 / tot * 100
            s.css += f"@keyframes n{i}{{0%,{max(0,h-1):.1f}%{{transform:none}}{h+1.5:.1f}%{{transform:translateY(-9px) scale(1.12)}}{h+9:.1f}%,100%{{transform:none}}}}.n{i}{{animation:n{i} {T}s ease infinite;transform-box:fill-box;transform-origin:center}}"
            s.add(f'<g class="n{i}">{tile(*P[i], n, size)}</g>')
    s = Svg(1200, 960, alt, "", 28, glitter=44, seed=3)
    s.boxes.append((190, 90, 1100, 625)); interview(s, -18, -18, .985)
    P = [(110 + i * 196, 806) for i in range(6)]
    run(s, P, 84, f"C{P[5][0]} 626 {P[0][0]} 626 {P[0][0]} 806", 1150)
    s.text(600, 716, "again for every answer", "b", 23, DEEP, "middle")
    for (x, y), (_, a, b) in zip(P, STEPS): label(s, x, y + 78, a, b, 23, 19)
    s.save("probe.svg")
    s = Svg(640, 1340, alt, "", 28, glitter=40, seed=4)
    s.boxes.append((0, 60, 640, 460)); interview(s, -134, -10, .7)
    P = [(170, 540 + i * 140) for i in range(6)]
    run(s, P, 96, "C20 1240 20 540 170 540", 790)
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

def button(name, text, ic, k, hot=False):
    """GitHub can't react to the cursor inside a README, so the buttons invite a click by themselves, one after another."""
    w = round(width(text, "b", 20) + 88); ink = WHITE if hot else NAVY
    if hot and SUFFIX: ink = "#0f2340"
    s = Svg(w, 56, text, f"@keyframes sw{{0%,60%{{transform:translateX(-70px) skewX(-20deg)}}78%,100%{{transform:translateX({w+40}px) skewX(-20deg)}}}}.sw{{animation:sw 6s ease-in-out infinite {k*.45-3:.2f}s}}"
            f"@keyframes hop{{0%,60%,82%,100%{{transform:none}}67%{{transform:translateY(-4px) rotate(-9deg) scale(1.16)}}74%{{transform:translateY(1px) rotate(5deg) scale(1.03)}}}}.hop{{animation:hop 6s ease-in-out infinite {k*.45-3:.2f}s;transform-box:fill-box;transform-origin:center}}", radius=28, glitter=0)
    s.defs += f'<clipPath id="cp"><rect width="{w}" height="56" rx="28"/></clipPath>'
    if hot: s.add(f'<rect width="{w}" height="56" rx="28" fill="{NAVY}"/>')
    s.add(f'<g clip-path="url(#cp)"><rect class="sw" y="-6" width="34" height="68" fill="{BLUE if hot and SUFFIX else STAR}" opacity="{.35 if hot or SUFFIX else .75}"/></g><rect x="1" y="1" width="{w-2}" height="54" rx="27" fill="none" stroke="{BLUE}" stroke-opacity=".45" stroke-width="2"/>')
    s.add(f'<g class="hop">{icon(ic, 36, 28, 24, ink)}</g>'); s.text(58, 35, text, "b", 20, ink); s.save(name)

def heading(name, ic, move):
    """Small animated icon that sits beside a section title."""
    css = {"pulse": "50%{transform:scale(1.14)}", "tilt": "25%{transform:rotate(-10deg)}75%{transform:rotate(10deg)}", "lift": "50%{transform:translateY(-4px)}"}[move]
    s = Svg(64, 64, "", f"@keyframes mv{{0%,100%{{transform:none}}{css}}}.mvi{{animation:mv 3.2s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}", radius=18, glitter=0)
    s.add(f'<g class="mvi">{icon(ic, 32, 32, 36, None if ic == "n8n" else NAVY)}</g>'); s.star(53, 12, 6, 0, 2.6); s.star(11, 52, 4, 1.2, 3); s.save(name)

if __name__ == "__main__":
    for old in OUT.glob("*.svg"): old.unlink()
    for theme in (DAY, NIGHT):
        use(theme)
        hero(); probe(); resume(); career(); soc(); feedback(); sites(); certs(); footer()
        orbit("orbit.svg", 1200, 600, [(275, 140, 46, 1), (490, 240, 72, -1)], 23); rows("orbit-narrow.svg", 640, 624, 27)
        for k, (n, text, ic) in enumerate([("portfolio", "Portfolio", "globe"), ("cv", "CV", "file"), ("linkedin", "LinkedIn", "linkedin"), ("email", "Email me", "mail")]): button(f"btn-{n}.svg", text, ic, k, k == 0)
        for n, ic, mv in (("probe", "mic", "pulse"), ("n8n", "n8n", "pulse"), ("live", "window", "lift"), ("certs", "medal", "tilt"), ("tools", "plug", "lift")): heading(f"icon-{n}.svg", ic, mv)
