"""Draws every image used in README.md.   pip install fonttools brotli && python scripts/build_assets.py"""
import base64, io, math, random
from pathlib import Path
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
BG, LIFT, LINE, INK, SOFT = "#07262d", "#0d343c", "#1f4d55", "#fff6e6", "#a9c4c3"
RAMP = ["#b84354", "#da4d3e", "#f27d38", "#fbb24c", "#ffe7a6"]  # dim -> bright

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
        css += ".still{display:none}@media(prefers-reduced-motion:reduce){*{animation:none!important}.mv{display:none}.still{display:inline}}"
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {s.top} {s.w} {s.h}" width="{s.w}" height="{s.h}" role="img" aria-label="{s.label}">'
            f'<style>{css}</style><rect y="{s.top}" width="{s.w}" height="{s.h}" rx="{s.radius}" fill="{s.bg}"/>' + "".join(s.body) + "</svg>\n")

def dots(pts, colour, r):
    """Many dots as one path: zero-length strokes with round caps."""
    d = "".join(f"M{x:.1f} {y:.1f}h0" for x, y in pts)
    return f'<path d="{d}" stroke="{colour}" stroke-width="{2*r:g}" stroke-linecap="round" fill="none"/>'

def mover(path, dur, begin, colour, r):
    return (f'<circle class="mv" r="{r}" fill="{colour}"><animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/></circle>')

ICONS = {  # 24x24 line icons
    "hook": "M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1",
    "file": "M14 2H6v20h12V6zM14 2v4h4M9 12h6M9 16h6", "mic": "M12 2a3 3 0 0 0-3 3v6a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3M5 11a7 7 0 0 0 14 0M12 18v4",
    "mail": "M3 5h18v14H3zM3 6l9 7 9-7", "data": "M4 6c0-4 16-4 16 0s-16 4-16 0v12c0 4 16 4 16 0V6M4 12c0 4 16 4 16 0",
    "rank": "M5 20v-6M12 20V4M19 20v-10", "vec": "M5 5h.01M19 6h.01M12 12h.01M6 19h.01M18 18h.01M5 5l7 7 7-6M6 19l6-7 6 6",
    "ask": "M4 4h16v12H10l-5 4v-4H4zM9 10h6", "text": "M4 6h16M4 11h16M4 16h10", "score": "M4 12l5 5L20 6"}

def node(s, x, y, icon, size=72, cls="", style="", colour=None):
    k = size / 24 * .5; c = colour or RAMP[3]
    s.add(f'<g class="{cls}" style="{style}"><rect x="{x-size/2}" y="{y-size/2}" width="{size}" height="{size}" rx="{size*.24:.0f}" fill="{LIFT}" stroke="{c}" stroke-width="3"/>'
          f'<path transform="translate({x-12*k:.1f} {y-12*k:.1f}) scale({k:.2f})" d="{ICONS[icon]}" fill="none" stroke="{INK}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></g>')

# ---------------------------------------------------------------- hero: messy input -> agent -> finished work
HERO_CSS = ("@keyframes beat{0%,100%{stroke-width:var(--a)}50%{stroke-width:var(--b)}}.b{animation:beat 3s ease-in-out infinite}"
            "@keyframes spin{to{transform:rotate(360deg)}}.s{animation:spin 90s linear infinite}"
            "@keyframes glow{0%,55%,100%{stroke:#1f4d55}20%{stroke:#ffe7a6}}.o rect{animation:glow 3s ease-in-out infinite}")

def orb(s, cx, cy, R, hole, step):
    """Sunflower spiral of dots; each radius band swells in turn, so waves roll outward."""
    bands = {}; n = 0; g = math.pi * (3 - math.sqrt(5))
    while (rad := step * math.sqrt(n)) < R:
        if rad > hole: bands.setdefault(int((rad - hole) / (R - hole) * 14), []).append((rad * math.cos(n * g), rad * math.sin(n * g)))
        n += 1
    s.add(f'<g transform="translate({cx} {cy})"><g class="s">')
    for b, pts in bands.items():
        d = "".join(f"M{x:.1f} {y:.1f}h0" for x, y in pts)
        s.add(f'<path class="b" style="--a:{step*.42:.1f}px;--b:{step*1.25:.1f}px;animation-delay:{b*.21-3:.2f}s" d="{d}" stroke="{RAMP[min(4, b*5//14)]}" stroke-width="{step*.8:.1f}" stroke-linecap="round" fill="none"/>')
    s.add("</g></g>")

def bez(a, b, vert=False):
    (x1, y1), (x2, y2) = a, b
    if vert: m = (y1 + y2) / 2; return f"M{x1:.0f} {y1:.0f}C{x1:.0f} {m:.0f} {x2:.0f} {m:.0f} {x2:.0f} {y2:.0f}"
    m = (x1 + x2) / 2; return f"M{x1:.0f} {y1:.0f}C{m:.0f} {y1:.0f} {m:.0f} {y2:.0f} {x2:.0f} {y2:.0f}"

def pipes(s, ins, outs, c, R, vert, amt):
    rnd = random.Random(7); cx, cy = c
    for a in ins:
        e = (cx + (a[0] - cx) * .12, cy - R) if vert else (cx - R, cy + (a[1] - cy) * .12)
        s.add(f'<path d="{bez(a, e, vert)}" fill="none" stroke="{LINE}" stroke-width="2.5"/>')
        for i in range(amt):  # every scrap takes its own wobbly route
            j = lambda k: rnd.uniform(-k, k)
            p = bez((a[0] + j(26), a[1] + j(6)) if vert else (a[0] + j(6), a[1] + j(26)), (e[0] + j(40), e[1] + 14) if vert else (e[0] + 14, e[1] + j(40)), vert)
            s.add(mover(p, round(rnd.uniform(2.6, 4.6), 2), -rnd.uniform(0, 5), rnd.choice(RAMP[:3]), round(rnd.uniform(2.5, 5.5), 1)))
    for a in outs:
        e = (cx + (a[0] - cx) * .12, cy + R) if vert else (cx + R, cy + (a[1] - cy) * .12); p = bez(e, a, vert)
        s.add(f'<path d="{p}" fill="none" stroke="{LINE}" stroke-width="2.5"/>')
        for i in range(6): s.add(mover(p, 3, -i * .5, RAMP[4], 5))

IN, DONE = [("hook", "Webhook"), ("file", "PDF resume"), ("mic", "Voice answer")], [("mail", "Email sent"), ("data", "Record saved"), ("rank", "Shortlist ranked")]

def hero():
    alt = "Muhammad Hassan Shahzad, AI and Automation Engineer. I build AI agents with n8n. Animation: webhooks, resumes and voice answers stream into an agent and come out as emails, saved records and ranked shortlists."
    s = Svg(1200, 790, alt, HERO_CSS)
    fs = 830 / width("Muhammad Hassan", "d", 1)
    s.text(56, 132, "Muhammad Hassan", "d", round(fs, 1)); s.text(56, 132 + fs * .96, "Shahzad", "d", round(fs, 1))
    s.text(60, 286, "I build AI agents with n8n", "b", 36, RAMP[3])
    c, R, ys = (600, 548), 178, [410, 548, 686]
    pipes(s, [(150, y) for y in ys], [(1050, y) for y in ys], c, R, False, 11); orb(s, *c, R, 58, 10.4)
    s.text(600, 559, "agent", "b", 32, INK, "middle")
    for y, (i, t) in zip(ys, IN): node(s, 110, y, i, 74, colour=RAMP[1]); s.text(110, y + 62, t, "t", 21, SOFT, "middle")
    for k, (y, (i, t)) in enumerate(zip(ys, DONE)): node(s, 1090, y, i, 74, "o", f"--d:{k}"); s.text(1090, y + 62, t, "t", 21, SOFT, "middle")
    s.save("hero.svg")

    s = Svg(640, 1130, alt, HERO_CSS, 24)
    fs = 556 / width("Muhammad", "d", 1)
    for i, w in enumerate(["Muhammad", "Hassan", "Shahzad"]): s.text(40, 118 + i * 92, w, "d", round(fs, 1))
    s.text(43, 364, "I build AI agents with n8n", "b", 40, RAMP[3])
    c, R, xs = (320, 750), 165, [115, 320, 525]
    pipes(s, [(x, 470) for x in xs], [(x, 1010) for x in xs], c, R, True, 9); orb(s, *c, R, 56, 10.4)
    s.text(320, 761, "agent", "b", 34, INK, "middle")
    for x, (i, _) in zip(xs, IN): node(s, x, 460, i, 80, colour=RAMP[1])
    for x, (i, t) in zip(xs, DONE): node(s, x, 1020, i, 80, "o"); s.text(x, 1096, t, "t", 24, SOFT, "middle")
    s.save("hero-narrow.svg")

# ---------------------------------------------------------------- Probe: one interview, start to finish
STEPS = [("file", "CV", "uploaded"), ("vec", "Split and", "embedded"), ("ask", "Agent asks", "from the CV"), ("mic", "Candidate", "answers aloud"),
         ("text", "Speech", "to text"), ("score", "Answer", "scored"), ("mail", "Report", "emailed")]
VOICE = "@keyframes v{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}.v{animation:v 1.9s ease-in-out infinite}"

def voice(s, x0, cy, n, gap, rows, dot):
    s.css += f".v{{transform-origin:0 {cy}px}}"
    for i in range(n):
        u = (i - (n - 1) / 2) / (n / 2); amp = (1 - u * u) ** .7 * (.4 + .6 * abs(math.sin(i * .83) * math.cos(i * .31 + .6))); m = round(amp * rows); pts = {}
        for k in range(-m, m + 1): pts.setdefault(min(4, abs(k) * 5 // (rows + 1)), []).append((x0 + i * gap, cy + k * dot * 3))
        s.add(f'<g class="v" style="animation-delay:-{(i*.23)%1.9:.2f}s">' + "".join(dots(p, RAMP[b], dot) for b, p in pts.items()) + "</g>")

def probe():
    alt = "Probe, one interview from start to finish: " + ", ".join(f"{a} {b}" for _, a, b in STEPS) + ". The asking, answering, transcribing and scoring steps repeat for every question."
    T = 11
    def run(s, P, size, loop, loopLen):
        """A comet runs the line, loops through the question steps three times, then finishes."""
        seg = [math.dist(P[i], P[i + 1]) for i in range(6)]
        s.add(f'<path d="M{P[0][0]} {P[0][1]}L{P[6][0]} {P[6][1]}" stroke="{LINE}" stroke-width="3"/><path d="M{P[5][0]} {P[5][1]}{loop}" fill="none" stroke="{RAMP[1]}" stroke-width="3" stroke-dasharray="1 11" stroke-linecap="round"/>')
        line = f"M{P[0][0]} {P[0][1]}L{P[5][0]} {P[5][1]}" + (loop + f"L{P[5][0]} {P[5][1]}") * 2 + f"L{P[6][0]} {P[6][1]}"
        order, d, hits = [0, 1, 2, 3, 4, 5, 2, 3, 4, 5, 2, 3, 4, 5, 6], 0, {}
        prev = None
        for i in order:
            if prev is not None: d += loopLen if i < prev else seg[prev]
            hits.setdefault(i, []).append(d); prev = i
        for k in range(9): s.add(mover(line, T, -T + k * .06, RAMP[4 - k // 2], round(9 - k * .75, 1)))
        for i, (icon, *_ ) in enumerate(STEPS):
            kf = "".join(f"{max(0, h/d*100-.8):.1f}%{{stroke:{LINE}}}{min(99.9, h/d*100+.6):.1f}%{{stroke:{RAMP[4]};fill:#7a3a30}}{min(100, h/d*100+7):.1f}%{{stroke:{LINE};fill:{LIFT}}}" for h in hits[i])
            s.css += f"@keyframes n{i}{{{kf}}}.n{i} rect{{animation:n{i} {T}s linear infinite}}"
            node(s, *P[i], icon, size, f"n{i}", colour=RAMP[1])
    s = Svg(1200, 560, alt, VOICE)
    voice(s, 74, 148, 60, 17.8, 8, 4.6)
    P = [(110 + i * 163.3, 420) for i in range(7)]; P = [(round(x), y) for x, y in P]
    run(s, P, 76, f"C{P[5][0]} 270 {P[2][0]} 270 {P[2][0]} {P[2][1]}", 610)
    s.text((P[2][0] + P[5][0]) / 2, 334, "again for every question", "t", 21, SOFT, "middle")
    for (x, y), (_, a, b) in zip(P, STEPS): s.text(x, y + 72, a, "b", 21, INK, "middle"); s.text(x, y + 98, b, "t", 20, SOFT, "middle")
    s.save("probe.svg")
    s = Svg(640, 1180, alt, VOICE, 24)
    voice(s, 48, 140, 32, 17.6, 7, 4.6)
    P = [(150, 320 + i * 130) for i in range(7)]
    run(s, P, 84, f"C20 {P[5][1]} 20 {P[2][1]} {P[2][0]} {P[2][1]}", 480)
    for (x, y), (_, a, b) in zip(P, STEPS): s.text(x + 74, y - 2, a, "b", 33); s.text(x + 74, y + 32, b, "t", 29, SOFT)
    s.save("probe-narrow.svg")

# ---------------------------------------------------------------- project art (no text, no numbers)
W, H = 740, 400  # drawing area; art() adds a 40px margin above and below
def art(css): return Svg(W, H + 80, "", css, 24, -40)

def resume():  # three resumes are scanned, one is picked
    s = art("@keyframes sc{0%{transform:translateY(0);opacity:0}5%,48%{opacity:1}54%,100%{transform:translateY(290px);opacity:0}}.sc{animation:sc 6s ease-in-out infinite}"
            "@keyframes up{0%,56%,96%,100%{transform:none}66%,88%{transform:translateY(-26px) scale(1.07)}}.up{animation:up 6s cubic-bezier(.3,1.4,.5,1) infinite;transform-origin:370px 200px}"
            "@keyframes dim{0%,56%,96%,100%{opacity:1}66%,88%{opacity:.3}}.dim{animation:dim 6s ease infinite}@keyframes ed{0%,58%,96%,100%{stroke-opacity:0}66%,88%{stroke-opacity:1}}.ed{animation:ed 6s infinite}"
            "@keyframes li{0%{opacity:.15}8%,92%{opacity:1}100%{opacity:.15}}.li{animation:li 6s infinite both}")
    rnd = random.Random(4)
    for x, hot in [(70, 1), (486, 0), (278, 3)]:
        s.add(f'<g class="{"up" if hot == 3 else "dim"}"><rect class="ed" x="{x}" y="58" width="184" height="284" rx="12" fill="{LIFT}" stroke="{RAMP[3] if hot == 3 else LIFT}" stroke-width="4"/>')
        s.add(dots([(x + 32 + i * 15, 92 + j * 15) for i in range(3) for j in range(3)], RAMP[hot], 5.4))
        s.add(dots([(x + 92 + i * 13, 100 + j * 20) for j in range(2) for i in range(5 - j * 2)], SOFT, 3.6))
        for row in range(9):
            n = rnd.randint(7, 11); k = rnd.randint(1, 3 + hot); st = rnd.randint(0, max(0, n - k)); y = 160 + row * 19
            s.add(dots([(x + 30 + i * 12.5, y) for i in range(n)], LINE, 4))
            if row % 3 == hot % 3 or (hot == 3 and row % 3 != 1): s.add(f'<g class="li" style="animation-delay:{(y-50)/290*2.9:.2f}s">' + dots([(x + 30 + i * 12.5, y) for i in range(st, min(n, st + k))], RAMP[hot], 4) + "</g>")
        s.add("</g>")
    s.add(f'<g class="sc">{dots([(48 + i * 14, 52) for i in range(47)], RAMP[4], 3.6)}</g>')
    s.save("art-resume.svg")

def career():  # a heartbeat with a comet running along it
    s = art("@keyframes p{0%{opacity:1;stroke-width:17px}45%,100%{opacity:.4;stroke-width:9px}}.p path{animation:p 3s linear infinite;animation-delay:inherit}")
    s.add(dots([(40 + i * 20, 40 + j * 20) for i in range(34) for j in range(17)], LIFT, 3))
    knots = [(40, 200), (230, 200), (262, 160), (292, 200), (322, 200), (346, 248), (384, 64), (424, 338), (452, 200), (500, 200), (536, 146), (574, 200), (700, 200)]
    pts, carry = [], 0
    for (x1, y1), (x2, y2) in zip(knots, knots[1:]):
        L = math.hypot(x2 - x1, y2 - y1); t = carry
        while t < L: pts.append((x1 + (x2 - x1) * t / L, y1 + (y2 - y1) * t / L)); t += 13
        carry = t - L
    for i in range(0, len(pts), 2):
        g = pts[i:i + 2]; b = min(4, 1 + int(max(abs(y - 200) for _, y in g) / 34))
        s.add(f'<g class="p" style="animation-delay:{i/len(pts)*3-3:.2f}s">{dots(g, RAMP[b], 5)}</g>')
    s.add(mover("M" + "L".join(f"{x} {y}" for x, y in knots), 3, 0, INK, 11))
    s.save("art-careerpulse.svg")

def soc():  # each new incident finds its nearest memories
    s = art("@keyframes sh{0%{opacity:0}4%,28%{opacity:1}33%,100%{opacity:0}}.sh{animation:sh 9s infinite both}@keyframes q{0%{r:14px;opacity:.9}100%{r:130px;opacity:0}}.q{animation:q 1.5s ease-out infinite}"
            "@keyframes dr{0%{stroke-dashoffset:140}9%,100%{stroke-dashoffset:0}}.dr{stroke-dasharray:140;animation:dr 9s ease-out infinite both}")
    rnd = random.Random(11); Q = [(215, 205), (520, 130), (440, 300)]; cl = [(140, 110, 60), (250, 320, 60), (400, 180, 80), (620, 270, 60), (620, 90, 50)]; pts = []
    while len(pts) < 175:
        cx, cy, sd = rnd.choice(cl); x, y = rnd.gauss(cx, sd), rnd.gauss(cy, sd * .8)
        if 34 < x < W - 34 and 20 < y < H - 20 and all(math.dist((x, y), q) > 46 for q in Q) and all(math.dist((x, y), p) > 17 for p in pts): pts.append((x, y))
    s.add(dots([p for i, p in enumerate(pts) if i % 3], "#2f6a73", 5)); s.add(dots(pts[::3], RAMP[0], 5))
    for k, q in enumerate(Q):
        near = sorted(pts, key=lambda p: math.dist(p, q))[:7]; dl = f"animation-delay:{k*3}s"
        s.add(f'<g class="sh" style="{dl}"><circle class="q" cx="{q[0]}" cy="{q[1]}" r="60" fill="none" stroke="{RAMP[3]}" stroke-width="3"/>' +
              "".join(f'<path class="dr" style="{dl}" d="M{q[0]} {q[1]}L{x:.1f} {y:.1f}" stroke="{RAMP[3]}" stroke-width="3"/>' for x, y in near) + dots(near, RAMP[3], 8) + f'<circle cx="{q[0]}" cy="{q[1]}" r="14" fill="{RAMP[4]}"/></g>')
    s.save("art-soc.svg")

def feedback():  # scattered words assemble into a letter
    s = art("@keyframes f{0%,8%{transform:translate(var(--x),var(--y));opacity:.35}34%,74%{transform:none;opacity:1}100%{transform:translate(var(--x),var(--y));opacity:.35}}.f{animation:f 7s cubic-bezier(.6,0,.2,1) infinite}")
    rnd = random.Random(3); x0, x1, y0, y1 = 200, 540, 90, 310; P = []
    def seg(a, b, col):
        n = round(math.dist(a, b) / 17)
        P.extend(((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), col) for i in range(n))
    for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]: seg(a, b, 2)
    seg((x0 + 12, y0 + 12), (370, 218), 3); seg((370, 218), (x1, y0), 3); seg((x0 + 12, y1 - 12), (318, 202), 1); seg((x1 - 12, y1 - 12), (422, 202), 1)
    for (x, y), c in P:
        tx, ty = rnd.uniform(40, 700), rnd.uniform(0, 400)
        s.add(f'<circle class="f" style="--x:{tx-x:.0f}px;--y:{ty-y:.0f}px;animation-delay:{(x-200)/340*.7-7:.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="6.4" fill="{RAMP[c]}"/>')
    s.save("art-feedback.svg")

# ---------------------------------------------------------------- tools in orbit around n8n
INNER, OUTER = ["OpenAI", "Groq", "Pinecone", "Supabase", "Gmail API"], ["Whisper", "Next.js", "React", "TypeScript", "Python", "Flask", "PostgreSQL"]

def orbit(name, w, h, rings, size, radius):
    s = Svg(w, h, "n8n at the centre, with the tools I connect to it: " + ", ".join(INNER + OUTER) + ".", HERO_CSS, radius)
    cx, cy = w / 2, h / 2
    for (rx, ry, dur, d), names, col in zip(rings, (INNER, OUTER), (RAMP[2], RAMP[0])):
        p = f"M{cx-rx} {cy}a{rx} {ry} 0 1 {int(d>0)} {2*rx} 0a{rx} {ry} 0 1 {int(d>0)} {-2*rx} 0"
        s.add(f'<path d="{p}" fill="none" stroke="{LINE}" stroke-width="4" stroke-dasharray="0 13" stroke-linecap="round"/>')
        for i, n in enumerate(names):
            cw = width(n, "b", size) + size * 1.7; ch = size * 2.1; a = 2 * math.pi * i / len(names)
            chip = f'<rect x="{-cw/2:.0f}" y="{-ch/2:.0f}" width="{cw:.0f}" height="{ch:.0f}" rx="{ch/2:.0f}" fill="{LIFT}" stroke="{col}" stroke-width="3"/>'
            for cls, extra, pos in (("mv", f'<animateMotion dur="{dur}s" begin="{-dur*i/len(names):.2f}s" repeatCount="indefinite" path="{p}"/>', ""), ("still", "", f' transform="translate({cx-rx*math.cos(a):.0f} {cy-ry*math.sin(a):.0f})"')):
                s.add(f'<g class="{cls}"{pos}>{chip}'); s.text(0, round(size * .35, 1), n, "b", size, INK, "middle"); s.add(extra + "</g>")
    orb(s, cx, cy, size * 4.1, size * 2, 7.4); s.text(cx, cy + size * .6, "n8n", "d", round(size * 1.6), INK, "middle")
    s.save(name)

def footer():
    alt = "What should I automate for you? Email me."
    for name, w, h, fs in (("footer.svg", 1200, 230, 50), ("footer-narrow.svg", 640, 300, 50)):
        s = Svg(w, h, alt, "@keyframes m{to{transform:translateX(-240px)}}.m{animation:m linear infinite}", 24 if w < 700 else 20)
        s.add(f'<clipPath id="c"><rect width="{w}" height="{h}" rx="20"/></clipPath><g clip-path="url(#c)">')
        for r in range(5):
            s.add(f'<g class="m" style="animation-duration:{13-r*2}s">' + dots([(x, h - 74 + r * 17 + math.sin(x / 240 * 2 * math.pi + r * .9) * 15) for x in range(-12, w + 252, 12)], RAMP[r], 2.6 + r * .5) + "</g>")
        s.add("</g>")
        if w > 700: s.text(56, 94, "What should I automate for you?", "d", fs)
        else: s.text(40, 90, "What should I", "d", fs); s.text(40, 146, "automate for you?", "d", fs)
        s.save(name)

def button(name, label, hot=False):
    w = round(width(label, "b", 21) + 56)
    s = Svg(w, 52, label, radius=26, bg=RAMP[3] if hot else BG)
    s.text(w / 2, 33.5, label, "b", 21, BG if hot else INK, "middle")
    s.save(name)

if __name__ == "__main__":
    hero(); probe(); resume(); career(); soc(); feedback(); footer()
    orbit("orbit.svg", 1200, 600, [(265, 135, 38, 1), (485, 240, 64, -1)], 24, 20)
    orbit("orbit-narrow.svg", 640, 760, [(195, 175, 38, 1), (232, 318, 64, -1)], 25, 24)
    button("btn-portfolio.svg", "Portfolio", True); button("btn-linkedin.svg", "LinkedIn"); button("btn-email.svg", "Email me")
