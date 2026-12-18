"""Projects as a shelf of video tapes. Each has a small screen that shows what it does."""
import math, random, sys
from PySide6.QtGui import QGuiApplication
app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
from paint import *
INK, CREAM, AMBER, RED, TEAL, PLUM, ORANGE = "#17101f", "#fff2d0", "#ffb94d", "#d8352f", "#3f9d91", "#7a3a62", "#ec6a3f"
F = "Bahnschrift SemiBold Condensed"

def ani(name, dur, marks, ease="step-end", extra=""):
    return f"@keyframes {name}{{" + "".join(f"{k:g}%{{{v}}}" for k, v in marks) + f"}}.{name}{{animation:{name} {dur}s {ease} infinite;{extra}}}"

# Every little film is 200 x 130.
def agentico():
    c = ani("a", 5, [(0, "transform:translate(22px,96px)"), (14, "transform:translate(22px,96px)"), (34, "transform:translate(118px,62px)"), (42, "transform:translate(118px,62px)"), (46, "transform:translate(118px,62px) scale(.82)"), (50, "transform:translate(118px,62px)"), (80, "transform:translate(118px,62px)"), (100, "transform:translate(22px,96px)")], "steps(8)")
    c += ani("p", 5, [(0, f"fill:{AMBER}"), (46, f"fill:{TEAL}"), (86, f"fill:{AMBER}")]) + ani("w", 5, [(0, "visibility:hidden"), (48, "visibility:visible"), (86, "visibility:hidden")])
    s = f'<path d="M40 22h122v84h-122z" fill="#2b2038" stroke="{CREAM}" stroke-width="2.5"/><path d="M40 22h122v13h-122z" fill="{CREAM}"/><path d="M52 47h54M52 57h40" stroke="{CREAM}" stroke-width="3" opacity=".55"/><rect class="p" x="100" y="68" width="48" height="22" fill="{TEAL}"/><path class="w" d="M117 79l5 6 10-12" fill="none" stroke="{CREAM}" stroke-width="3.5"/>'
    return c, s + f'<g class="a" style="transform:translate(118px,62px)"><path d="M0 0L34 13L19 19L13 34z" fill="#f03ba6" stroke="{CREAM}" stroke-width="2.5" stroke-linejoin="round"/></g>'

def graph():
    pts = [(28, 65), (82, 30), (82, 100), (140, 65), (176, 65)]
    e = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]
    s = "".join(f'<path d="M{pts[a][0]} {pts[a][1]}L{pts[b][0]} {pts[b][1]}" stroke="{CREAM}" stroke-width="2.5" opacity=".7"/>' for a, b in e)
    s += f'<path d="M140 65C140 4 60 -6 28 65" fill="none" stroke="{AMBER}" stroke-width="2.5" stroke-dasharray="5 4"/>'
    way = [0, 1, 3, 0, 2, 3, 4]; c = ani("g", 4.2, [(i / 7 * 100, f"transform:translate({pts[n][0]}px,{pts[n][1]}px)") for i, n in enumerate(way)] + [(100, f"transform:translate({pts[4][0]}px,{pts[4][1]}px)")], "steps(4)")
    for n, (x, y) in enumerate(pts):
        hit = [i for i, k in enumerate(way) if k == n]; m = [(0, "fill:#2b2038")] if 0 not in hit else []
        for i in hit: m += [(i / 7 * 100, f"fill:{RED}"), ((i + .8) / 7 * 100, "fill:#2b2038")]
        c += ani(f"n{n}", 4.2, sorted(m, key=lambda t: t[0])); s += f'<circle class="n{n}" cx="{x}" cy="{y}" r="13" fill="{RED if n == 3 else "#2b2038"}" stroke="{CREAM}" stroke-width="2.5"/>'
    return c, s + f'<g class="g" style="transform:translate(140px,65px)"><circle r="6" fill="{AMBER}"/></g>'

def mcp():
    c = ani("m", 3, [(0, "transform:translateX(0);opacity:1"), (40, "transform:translateX(88px);opacity:1"), (48, "transform:translateX(88px);opacity:0"), (100, "transform:translateX(88px);opacity:0")], "steps(7)") + ani("r", 3, [(0, "transform:translateX(0);opacity:0"), (50, "transform:translateX(0);opacity:1"), (92, "transform:translateX(-88px);opacity:1"), (100, "transform:translateX(-88px);opacity:0")], "steps(7)")
    c += "".join(ani(f"l{i}", 1.5 + i * .4, [(0, f"fill:{TEAL}"), (55, "fill:#2b2038")]) for i in range(3))
    s = f'<path d="M12 40h44v50h-44zM22 102h24M34 90v12" fill="#2b2038" stroke="{CREAM}" stroke-width="2.5"/><path d="M22 54h24M22 64h16" stroke="{AMBER}" stroke-width="3"/><path d="M144 22h44v86h-44zM144 50.5h44M144 79.5h44" fill="#2b2038" stroke="{CREAM}" stroke-width="2.5"/>'
    s += "".join(f'<rect class="l{i}" x="152" y="{33+i*29}" width="9" height="7" fill="{TEAL}"/><path d="M168 {36.5+i*29}h13" stroke="{CREAM}" stroke-width="2.5" opacity=".6"/>' for i in range(3))
    return c, s + f'<path d="M56 56h88M56 76h88" stroke="{CREAM}" stroke-width="1.5" stroke-dasharray="3 5" opacity=".6"/><g class="m"><path d="M50 50h14v12h-14z" fill="{AMBER}"/></g><g class="r"><path d="M138 70h14v12h-14z" fill="{RED}"/></g>'

def royale():
    rnd = random.Random(3); c = ani("z", 5, [(0, "transform:scale(1.25)"), (80, "transform:scale(.34)"), (94, "transform:scale(.34)"), (100, "transform:scale(1.25)")], "steps(10)", "transform-origin:104px 66px")
    s = f'<g opacity=".35" stroke="{CREAM}">' + "".join(f'<path d="M0 {y}h200"/>' for y in range(13, 130, 21)) + "".join(f'<path d="M{x} 0v130"/>' for x in range(16, 200, 21)) + "</g>"
    s += f'<g class="z" style="transform:scale(.7)"><circle cx="104" cy="66" r="62" fill="{RED}" fill-opacity=".28" stroke="{RED}" stroke-width="5"/></g>'
    for i in range(13):
        a, d = rnd.uniform(0, 6.28), rnd.uniform(6, 62) if i else 0
        x, y = 104 + math.cos(a) * d * 1.25, 66 + math.sin(a) * d * .92; out = max(6, (1.25 - d / 62) / .91 * 80)
        if d > 22: c += ani(f"p{i}", 5, [(0, "opacity:1"), (out, "opacity:.12")])
        s += f'<path class="p{i}" d="M{x:.0f} {y-6:.0f}l6 6-6 6-6-6z" fill="{AMBER if i % 3 else CREAM}"/>'
    return c, s

def petri():
    P = [(34, 66), (166, 30), (166, 102)]; s = f'<g stroke="{CREAM}" stroke-width="2.5" fill="none"><path d="M54 66h36M102 62L148 38M102 70L148 94M166 50v32" opacity=".75"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="19" fill="#2b2038"/>' for x, y in P) + f'</g><rect class="b" x="90" y="40" width="11" height="52" fill="{AMBER}"/>'
    c = ani("b", 3.6, [(0, f"fill:{AMBER}"), (33, f"fill:{RED}"), (45, f"fill:{AMBER}")])
    for i, (x, y) in enumerate(((-6, -5), (7, 0), (-4, 8))):
        c += ani(f"t{i}", 3.6, [(0, f"transform:translate({34+x}px,{66+y}px)"), (10 + i * 3, f"transform:translate({34+x}px,{66+y}px)"), (33 + i * 3, "transform:translate(95px,66px)"), (56 + i * 3, f"transform:translate({166+x}px,{(30 if i < 2 else 102)+y}px)"), (90, f"transform:translate({166+x}px,{(30 if i < 2 else 102)+y}px)"), (100, f"transform:translate({34+x}px,{66+y}px)")], "steps(5)")
        s += f'<g class="t{i}" style="transform:translate({34+x}px,{66+y}px)"><circle r="5" fill="{AMBER}"/></g>'
    return c, s

def school():
    rnd = random.Random(8); c, s = "", f'<path d="M22 16v92h160" fill="none" stroke="{CREAM}" stroke-width="2.5"/>'
    for i in range(6):
        k = [rnd.uniform(.3, 1) for _ in range(4)]; x = 34 + i * 24
        c += ani(f"h{i}", 4, [(0, f"transform:scaleY({k[0]:.2f})"), (25, f"transform:scaleY({k[1]:.2f})"), (50, f"transform:scaleY({k[2]:.2f})"), (75, f"transform:scaleY({k[3]:.2f})"), (100, f"transform:scaleY({k[0]:.2f})")], "steps(4)", f"transform-origin:{x}px 107px")
        s += f'<rect class="h{i}" x="{x}" y="22" width="16" height="85" fill="{(AMBER, RED, TEAL)[i % 3]}" style="transform:scaleY({k[0]:.2f});transform-origin:{x}px 107px"/>'
    return c, s

TAPES = [
    ("agentico", "Agentico", "エージェント", "Tell your Windows PC what to do. An arrow of its own does it on screen.", "Python", RED, CREAM, agentico),
    ("langgraph", "LangGraph tutorial", "ラングラフ", "Small agents built from nodes, edges, loops and RAG.", "Python", AMBER, INK, graph),
    ("mcp", "MCP server", "サーバー", "A short tutorial on giving a language model its own tools.", "Python", TEAL, CREAM, mcp),
    ("battle-royale", "Design pattern battle royale", "バトル", "Nine design patterns put to work in one small battle game.", "Java", PLUM, CREAM, royale),
    ("petri", "Petri net explorer", "ペトリネット", "Builds and draws the marking graph of a Petri net.", "Java", ORANGE, INK, petri),
    ("school", "School REST API", "スクール", "A light school app. Vue.js in front, Express.js and MongoDB behind.", "Vue.js", CREAM, INK, school),
]

def wrap(text, font, px, room):
    rows = [""]
    for w in text.split():
        if rows[-1] and letters(rows[-1] + " " + w, font, px)[1] > room: rows.append("")
        rows[-1] = (rows[-1] + " " + w).strip()
    return rows

def build(tape, tall):
    key, title, kana, text, lang, col, on, film = tape
    W, H = (800, 292) if tall else (1200, 178); css, pic = film(); s = []
    body = H - 12
    ridge = lambda x: "".join(f"M{x+i*5} 20v{body-40}" for i in range(4))
    s.append(f'<rect width="{W}" height="{body}" rx="7" fill="#0d0912"/><rect x="1.5" y="1.5" width="{W-3}" height="{body-3}" rx="6" fill="{INK}" stroke="#3d3049" stroke-width="2"/><path d="{ridge(9)}{ridge(W-24)}" stroke="#3d3049" stroke-width="2"/>')
    x0, x1, y0, y1 = 36, W - 36, 13, body - 13
    side = 74 if tall else 58
    s.append(f'<path d="M{x0} {y0}h{x1-x0}v{y1-y0}h-{x1-x0}z" fill="{col}"/><path d="M{x0} {y0}h{side}v{y1-y0}h-{side}z" fill="#0d0912" opacity=".82"/>')
    # stripes, as on every tape of the time
    k = on if on != CREAM else CREAM
    sw = 260 if tall else 236; fx = x1 - sw
    if not tall: s.append(f'<path d="M{fx-70} {y1}L{fx-20} {y0}h14L{fx-56} {y1}zM{fx-46} {y1}L{fx+4} {y0}h8L{fx-38} {y1}z" fill="{k}" opacity=".28"/>')
    # kana, written down the spine
    n = len(kana); px = min(30 if tall else 24, (y1 - y0 - 12) / n * .98); step = px * 1.04
    ky = (y0 + y1) / 2 - step * n / 2 + px * .86; cx = x0 + side / 2; out = ""
    for i, ch in enumerate(kana):
        if ch == "ー":
            out += f"M{cx-px*.07:.1f} {ky+i*step-px*.78:.1f}h{px*.13:.1f}v{px*.76:.1f}h-{px*.13:.1f}z"
        else:
            small = ch in "ェッ"; out += letters(ch, "Yu Gothic UI", px, 700, at=(cx + (px * .1 if small else 0), ky + i * step - (px * .1 if small else 0)), align="c")[0]
    s.append(f'<path d="{out}" fill="{col if col != PLUM else "#e59ac0"}"/>')
    tx = x0 + side + (24 if tall else 28); room = fx - (22 if tall else 92) - tx
    if tall:
        B = "Bahnschrift SemiCondensed"; rows = wrap(title, F, 47, room); y = y0 + 48
        for r in rows: s.append(f'<path d="{letters(r, F, 47, at=(tx, y))[0]}" fill="{on}"/>'); y += 44
        y -= 2
        for r in wrap(text, B, 31, room): s.append(f'<path d="{letters(r, B, 31, 400, at=(tx, y))[0]}" fill="{on}"/>'); y += 34
        assert y - 34 < y1 - 34, (title, y, y1)
        s.append(f'<path d="{letters(lang, F, 28, at=(tx, y1 - 13))[0]}" fill="{on}" opacity=".85"/>')
    else:
        d, w = letters(title, F, 52, at=(tx, y0 + 60)); s.append(f'<path d="{d}" fill="{on}"/>')
        s.append(f'<path d="{letters(lang, F, 25, at=(tx + w + 20, y0 + 60))[0]}" fill="{on}" opacity=".8"/>')
        s.append(f'<path d="{letters(text, "Bahnschrift SemiCondensed", 27, 400, at=(tx, y0 + 108), width=room)[0]}" fill="{on}"/>')
    # the screen
    fh = y1 - y0; z = min((sw - 24) / 200, (fh - 16) / 130); ox = fx + (sw - 200 * z) / 2 - 2; oy = y0 + (fh - 130 * z) / 2
    s.append(f'<path d="M{fx-4} {y0}h{sw+4}v{fh}h-{sw+4}z" fill="#0d0912"/><clipPath id="c"><rect width="200" height="130" rx="10"/></clipPath><g transform="translate({ox:.1f} {oy:.1f}) scale({z:.3f})"><g clip-path="url(#c)"><rect width="200" height="130" fill="#1f1530"/>{pic}<g class="roll"><path d="M0 -20h200v16h-200z" fill="#fff" opacity=".07"/></g></g><rect width="200" height="130" rx="10" fill="none" stroke="#4b3a58" stroke-width="3"/></g>')
    css += "@keyframes roll{to{transform:translateY(170px)}}.roll{animation:roll 4.5s steps(36) infinite}@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    alt = f"{title} ({lang}). {text}"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{alt}"><title>{alt}</title><style>{css}</style>{"".join(s)}</svg>'

if __name__ == "__main__":
    from pathlib import Path
    for t in TAPES:
        for tall in (0, 1):
            n, s = f"tape-{t[0]}{'-phone' if tall else ''}", build(t, tall)
            (Path("../assets") / f"{n}.svg").write_text(s, encoding="utf-8"); (Path("../assets") / f"{n}-still.svg").write_text(still(s), encoding="utf-8")
