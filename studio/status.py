"""Skills as a cockpit status screen: every part of the machine is one field."""
import math, random, sys
from PySide6.QtGui import QGuiApplication
app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
import mech
from paint import *

GROUPS = [  # part, what it is called, field, tools, a point on the part to track
    ("H", "Head", "Agentic AI", ["LangChain", "LangGraph"], (0, 16.6, 0.6)),
    ("S", "Sword", "Languages", ["Java", "Python", "JavaScript"], (2.4, 17.2, -3.35)),
    ("C", "Core", "Back end", ["Spring Boot", "FastAPI", "Express.js"], (0, 13.35, 2.0)),
    ("A", "Armour", "Front end", ["Vue.js", "HTML", "CSS"], (4.5, 14.4, 0)),
    ("L", "Legs", "Platform", ["Linux", "Bash scripting"], (1.8, 5.0, 0)),
    ("B", "Back unit", "Architecture", ["System design", "Networking"], (0, 13.6, -2.4)),
]
STEP, T, N, REV = 2.5, 18, 24, 4.0
INK, GLASS, AMBER, CREAM, RED, TEAL = "#120b1b", "#1b1226", "#ffb94d", "#fff2d0", "#ff5a3c", "#7fd6c2"
IDLE = {0: "#3a2740", 1: "#281a31", 2: "#1b1224"}
LIVE = {0: "#ff6a45", 1: "#d33a35", 2: "#7d1a35"}


def build(W, H, robot, blocks, head, size, tall=False):
    rnd = random.Random(5); css, s = [], []; add = s.append
    cx, cy, scale = robot; title_px, tool_px, part_px, gap = size
    add(f'''<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="{cx}" cy="{cy}" r="{H*.62:g}"><stop offset="0" stop-color="#4a2740"/><stop offset=".55" stop-color="#26162f"/><stop offset="1" stop-color="{INK}"/></radialGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M0 .5h40M.5 0v40" stroke="#ff9a5c" stroke-opacity=".09"/></pattern>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.5" fill="#0c0714" opacity=".1"/></pattern></defs>
<rect width="{W}" height="{H}" fill="{INK}"/><rect width="{W}" height="{H}" fill="url(#g)"/><rect width="{W}" height="{H}" fill="url(#grid)"/>''')
    # ---- turntable
    fy = mech.project((0, 0, 0), 0, scale=scale)[1] + cy
    R = scale * 8.2
    tick = "".join(f"M{math.cos(a)*R*.93:.1f} {math.sin(a)*R*.93*.15:.1f}L{math.cos(a)*R:.1f} {math.sin(a)*R*.15:.1f}" for a in (i / 72 * math.tau for i in range(72)))
    add(f'<g transform="translate({cx} {fy:.0f})" fill="none" stroke="{AMBER}"><ellipse rx="{R:.0f}" ry="{R*.15:.0f}" stroke-opacity=".8" stroke-width="1.5"/><ellipse rx="{R*.62:.0f}" ry="{R*.62*.15:.0f}" stroke-opacity=".35"/><path d="{tick}" stroke-opacity=".55"/></g>')
    add(f'<g class="sweep"><path d="M{cx-R:.0f} 0h{2*R:.0f}" stroke="{TEAL}" stroke-width="2" opacity=".7"/><path d="M{cx-R:.0f} -26h{2*R:.0f}v26h-{2*R:.0f}z" fill="{TEAL}" opacity=".07"/></g>')
    css.append(f"@keyframes sweep{{from{{transform:translateY({cy-scale*10.5:.0f}px)}}to{{transform:translateY({fy:.0f}px)}}}}.sweep{{animation:sweep 5s steps(30) infinite}}")
    # ---- the machine, a full turn: one dark version, and one lit version of each part laid over it
    q, dark, lit = 3, "", {g[0]: "" for g in GROUPS}
    for i in range(N):
        pc = mech.view(-24 + i * 360 / N, pitch=8, dist=70, scale=scale, light=(-.5, .6, .6))
        fills, ink = mech.flat(pc, lambda m, t, p: f"{p}{t}", K=q)
        a, b = i / N * REV, (i + 1) / N * REV
        css.append(keys(f"f{i}", REV, ([(0, "visibility:hidden")] if i else []) + [(a, "visibility:visible")] + ([(b, "visibility:hidden")] if i < N - 1 else [])))
        hide = "" if i == 0 else ' visibility="hidden"'
        dark += f'<g class="f{i}"{hide}>' + "".join(f'<path class="t{t}" d="{"".join(v for c, v in fills.items() if c[1] == str(t))}"/>' for t in range(3)) + f'<path class="ik" d="{"".join(ink.values())}"/></g>'
        for p in lit:
            lit[p] += f'<g class="f{i}"{hide}>' + "".join(f'<path class="u{t}" d="{fills[f"{p}{t}"]}"/>' for t in range(3) if f"{p}{t}" in fills) + (f'<path class="uk" d="{ink[p]}"/>' if p in ink else "") + "</g>"
    css.append("".join(f".t{t}{{fill:{IDLE[t]}}}.u{t}{{fill:{LIVE[t]};stroke:{LIVE[t]};stroke-width:{q*.5:g}}}" for t in range(3)) + f".ik,.uk{{fill:none;stroke:#d98a45;stroke-width:{q*.9:g};stroke-linejoin:round;stroke-linecap:round}}.uk{{stroke:{CREAM}}}")
    add(f'<g transform="translate({cx} {cy}) scale({1/q:.5f})">{dark}')
    for k, (p, *_) in enumerate(GROUPS):
        a, b = k * STEP, (k + 1) * STEP
        css.append(keys(f"on{p}", T, [(0, "opacity:0")] * (a > 0) + [(a, "opacity:1"), (b, "opacity:0"), (6 * STEP, "opacity:1"), (6 * STEP + .25, "opacity:0"), (6 * STEP + .5, "opacity:1")]))
        add(f'<g class="on{p}"{"" if p in "AC" else " opacity=" + chr(34) + "0" + chr(34)}>{lit[p]}</g>')
    add("</g>")
    print("turn KB", (len(dark) + sum(map(len, lit.values()))) // 1024)
    # ---- brackets that follow the part as it turns
    for k, (p, name, field, tools, at) in enumerate(GROUPS):
        pos = [mech.project(at, -24 + i * 360 / N, scale=scale) for i in range(N)]
        css.append(f"@keyframes at{k}{{" + "".join(f"{i/N*100:.3f}%{{transform:translate({cx+x:.0f}px,{cy+y:.0f}px)}}" for i, (x, y) in enumerate(pos)) + f"}}.at{k}{{animation:at{k} {REV}s step-end infinite}}")
        css.append(keys(f"tr{k}", T, ([(0, "visibility:hidden")] if k else []) + [(k * STEP, "visibility:visible"), ((k + 1) * STEP, "visibility:hidden")]))
        u, v = 38, 12
        add(f'<g class="tr{k}" visibility="hidden"><g class="at{k}"><g class="lock"><path d="M{-u} {-u+v}V{-u}H{-u+v}M{u-v} {-u}H{u}V{-u+v}M{u} {u-v}V{u}H{u-v}M{-u+v} {u}H{-u}V{u-v}" fill="none" stroke="{TEAL}" stroke-width="3"/></g></g></g>')
    css.append(keys("lock", STEP, [(0, "transform:scale(1.9);opacity:.2"), (3 / 12, "transform:scale(.92);opacity:1"), (4 / 12, "transform:scale(1);opacity:1")], True))
    # ---- words
    hx, hy, hpx = head
    a1, w1 = letters("機体状態", "Yu Gothic UI", hpx, 700, at=(hx, hy)); a2, w2 = letters("Systems check", "Bahnschrift SemiBold Condensed", hpx, at=(hx + w1 + 18, hy))
    add(f'<path d="{a1}" fill="{RED}"/><path d="{a2}" fill="{CREAM}"/>')
    go1, gw = letters("All systems go", "Bahnschrift SemiBold Condensed", hpx, at=(W - hx, hy), align="r")
    chk, cw = letters("Checking", "Bahnschrift SemiBold Condensed", hpx, at=(W - hx - 46, hy), align="r")
    css.append(keys("go", T, [(0, "visibility:hidden"), (6 * STEP, "visibility:visible"), (6 * STEP + .25, "visibility:hidden"), (6 * STEP + .5, "visibility:visible")]))
    css.append(keys("chk", T, [(0, "visibility:visible"), (6 * STEP, "visibility:hidden")]))
    add(f'<path class="go" d="{go1}" fill="{TEAL}"/><g class="chk" visibility="hidden"><path d="{chk}" fill="{AMBER}"/>' + "".join(f'<rect class="dot{i}" x="{W-hx-36+i*13}" y="{hy-8}" width="7" height="7" fill="{AMBER}"/>' for i in range(3)) + "</g>")
    for i in range(3): css.append(f"@keyframes dot{i}{{0%{{opacity:.15}}{25*(i+1)}%{{opacity:1}}}}.dot{i}{{animation:dot{i} 1s step-end infinite}}")
    for k, ((p, name, field, tools, at), (x, y, side, wide)) in enumerate(zip(GROUPS, blocks)):
        al = side; a, b = k * STEP, (k + 1) * STEP; X = x if al == "l" else x + wide
        css.append(keys(f"b{k}", T, ([(0, "opacity:.68")] if k else []) + [(a, "opacity:1"), (b, "opacity:.68"), (6 * STEP, "opacity:1")]))
        n1, nw = letters(name, "Bahnschrift SemiBold Condensed", part_px, at=(X, y), align=al)
        n2, fw = letters(field, "Bahnschrift SemiBold Condensed", title_px, at=(X, y + title_px * 1.02), align=al)
        ly = y + title_px * 1.02 + title_px * .34
        t = "".join(letters(u, "Bahnschrift SemiCondensed", tool_px, 400, at=(X, ly + gap * .92 + i * gap), align=al)[0] for i, u in enumerate(tools))
        add(f'<g class="b{k}"><path d="{n1}" fill="{AMBER}"/><path d="{n2}" fill="{CREAM}"/><path d="{t}" fill="{CREAM}" opacity=".88"/><path d="M{x} {ly:.0f}h{wide}" stroke="{AMBER}" stroke-opacity=".4" stroke-width="1.5"/></g>')
        # the line that is drawn while the part is checked
        dash = wide + (0 if tall else 400)
        if tall: path = f"M{x} {ly:.0f}h{wide}"
        else:
            tx = cx + (-1 if al == "l" else 1) * scale * (3.1 if p in "HL" else 5.6); ty = cy + mech.project((0, at[1], 0), 0, scale=scale)[1]
            path = f"M{x if al == 'l' else x+wide} {ly:.0f}H{(x+wide+16) if al == 'l' else x-16}L{tx:.0f} {ty:.0f}"
        css.append(f".ln{k}{{stroke-dasharray:{dash}}}" + keys(f"ln{k}", T, [(0, f"stroke-dashoffset:{dash};visibility:hidden"), (a, f"stroke-dashoffset:{dash};visibility:visible"), (a + .45, "stroke-dashoffset:0;visibility:visible"), (b, "stroke-dashoffset:0;visibility:hidden")], True))
        add(f'<path class="ln{k}" visibility="hidden" d="{path}" fill="none" stroke="{TEAL}" stroke-width="3"/>')
        # lamp
        lx = x + wide - 15 if al == "l" else x + 15; lyy = y - part_px * .32
        css.append(keys(f"lamp{k}", T, [(0, "fill:#47304a"), (a + .5, f"fill:{TEAL}")]))
        add(f'<rect class="lamp{k}" x="{lx-15:.0f}" y="{lyy-6:.0f}" width="30" height="12" fill="{TEAL}"/>')
    add(f'<rect width="{W}" height="{H}" fill="url(#scan)"/><rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" fill="none" stroke="#5a3350" stroke-width="3"/>')
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    title = "Systems check. " + ". ".join(f"{n}: {f} ({', '.join(t)})" for _, n, f, t, _ in GROUPS)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}"><title>{title}</title><style>{"".join(css)}</style>{"".join(s)}</svg>'


wide = dict(W=1200, H=790, robot=(600, 446, 29.5), head=(48, 70, 34), size=(52, 29, 25, 38),
    blocks=[(48, 146, "l", 250), (902, 146, "r", 250), (48, 376, "l", 250), (902, 376, "r", 250), (48, 606, "l", 250), (902, 606, "r", 250)])
tall = dict(W=800, H=1510, robot=(400, 400, 27.5), head=(40, 66, 42), size=(60, 38, 32, 48), tall=True,
    blocks=[(40, 740, "l", 335), (425, 740, "l", 335), (40, 1016, "l", 335), (425, 1016, "l", 335), (40, 1292, "l", 335), (425, 1292, "l", 335)])

if __name__ == "__main__":
    from pathlib import Path
    for name, c in (("skills", wide), ("skills-phone", tall)):
        if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
        s = build(**c); (Path("../assets") / f"{name}.svg").write_text(s, encoding="utf-8"); (Path("../assets") / f"{name}-still.svg").write_text(still(s), encoding="utf-8"); print(name, len(s) // 1024, "KB")
