"""The opening. One drawing per layout: wide for desktop, tall for phones."""
import math, random, sys
from PySide6.QtGui import QGuiApplication
app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
import mech
from paint import *
from city import *

T = 20
N = 18            # drawings in the turn
TURN, FPS = 13 / 12, 12
LIT = TURN + N / FPS + 2 / 12   # the eyes come on
SLAM = LIT + 5 / 12

SUBS = [(5.2, 8.7, "I build back ends in Java, Python and JavaScript."),
        (9.2, 12.7, "Lately I give them minds of their own."),
        (13.2, 17.6, "Welcome to the heaven of coding.")]


def build(W, H, robot, sun, logo, sub, clouds, tall=False):
    rnd = random.Random(11)
    css, s = [], []
    add = s.append
    uid = "m" if tall else "w"
    base = H
    # ---- sky, sun, clouds
    sx, sy, sr = sun
    add(f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1d2a4d"/><stop offset=".22" stop-color="#4a3c66"/><stop offset=".43" stop-color="#a2506a"/><stop offset=".62" stop-color="#e57a5a"/><stop offset=".8" stop-color="#ffb667"/><stop offset="1" stop-color="#ffd58c"/></linearGradient>
<radialGradient id="halo" gradientUnits="userSpaceOnUse" cx="{sx}" cy="{sy}" r="{sr*2.7:g}"><stop offset=".3" stop-color="#ffd27a" stop-opacity=".85"/><stop offset=".55" stop-color="#ff9a5c" stop-opacity=".42"/><stop offset="1" stop-color="#ff8a5c" stop-opacity="0"/></radialGradient>
<linearGradient id="haze" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b85a66" stop-opacity="0"/><stop offset="1" stop-color="#b85a66" stop-opacity=".92"/></linearGradient>
<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#171226" stop-opacity="0"/><stop offset="1" stop-color="#171226" stop-opacity=".8"/></linearGradient>
<radialGradient id="eye"><stop offset="0" stop-color="#fffbe0"/><stop offset=".25" stop-color="#ffe07a" stop-opacity=".8"/><stop offset="1" stop-color="#ffb03a" stop-opacity="0"/></radialGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.5" fill="#0c0714" opacity=".08"/></pattern>
<clipPath id="face">{"".join(f'<path d="{poly(p)}"/>' for ch, x, y, w, h in logo["kana"] for p in cut(ch, x, y, w, h, .16))}</clipPath>
</defs><rect width="{W}" height="{H}" fill="url(#sky)"/>''')
    # thin high cloud, brushed on
    band = ""
    for _ in range(26):
        x, y, l = rnd.uniform(-60, W), rnd.uniform(H * .04, H * .5), rnd.uniform(90, 330); t = rnd.uniform(1.5, 6)
        band += f"M{x:.0f} {y:.0f}q{l*.3:.0f} {-t:.0f} {l:.0f} {-t*.6:.0f}q{-l*.4:.0f} {t*1.6:.0f} {-l:.0f} {t*.6:.0f}z"
    add(f'<path d="{band}" fill="#ffb59a" opacity=".2"/>')
    add(f'<rect width="{W}" height="{H}" fill="url(#halo)"/><circle cx="{sx}" cy="{sy}" r="{sr}" fill="#ffe9ad"/><circle cx="{sx}" cy="{sy}" r="{sr*.93:g}" fill="#fff4cf"/>')
    for k, (dy, l, t) in enumerate(((.34, 1.25, 7), (.5, 1.5, 10), (.68, 1.2, 8), (.82, 1.0, 12))):
        y = sy + sr * dy; add(f'<path d="M{sx-sr*l:.0f} {y:.0f}q{sr*l*.6:.0f} {-t} {sr*l:.0f} {-t*.3:.0f}t{sr*l:.0f} {t*.4:.0f}q{-sr*l*.5:.0f} {t} {-sr*l:.0f} {t*.8:.0f}t{-sr*l:.0f} {-t:.0f}z" fill="#f2966a"/>')
    for k, (seeds, light, seed, cols, drift, dur) in enumerate(clouds):
        c = cumulus(W + 160, H, seeds, light, [.18, .42, .66], seed=seed)
        add(f'<g class="drift{k}">' + "".join(f'<path d="{d}" fill="{col}"/>' for d, col in zip(c, cols)) + "</g>")
        css.append(f"@keyframes drift{k}{{from{{transform:translateX(0)}}to{{transform:translateX({drift}px)}}}}.drift{k}{{animation:drift{k} {dur}s steps({dur*3}) infinite alternate}}")
    # ---- far city
    far = skyline(W, base, rnd, int(H * .13), int(H * .27), 16, 44)
    add(f'<path d="{block(far, base, rnd)}" fill="#9c4f68"/>')
    w = windows(far, base, rnd, 6, 9, 2, 3, .16); add(f'<path d="{"".join(w)}" fill="#ffcf8a" opacity=".75"/>')
    mid0 = [b for b in skyline(W, base, rnd, int(H * .06), int(H * .2), 26, 64)]
    add(f'<path d="{block(mid0, base, rnd)}" fill="#6d3a5c"/>')
    for i, d in enumerate(windows(mid0, base, rnd, 7, 11, 3, 4, .24)): add(f'<path d="{d}" fill="#ffd27a" class="win{i}"/>')
    add(f'<rect y="{H*.62:g}" width="{W}" height="{H*.38:g}" fill="url(#haze)"/>')
    # ---- the robot
    cx, cy, scale = robot
    view = dict(pitch=-14, dist=42, scale=scale, pose="guard")
    ease = lambda t: 1 - (1 - t) ** 2.2
    end = -24
    yaws = [192 + (end - 192) * ease(i / (N - 1)) for i in range(N)]
    frames, q = [], 4
    for i, y in enumerate(yaws):
        pc = mech.view(y, light=(.66, .42, .5), **view)
        keep = [p for p in pc if min(b for _, b in p[2]) + cy < H * .93]
        fills, ink = mech.flat(keep, lambda m, t, p: f"{m}{t}", K=q)
        d = "".join(f'<path class="{c}" d="{v}"/>' for c, v in fills.items()) + f'<path class="i" d="{"".join(ink.values())}"/>'
        frames.append(len(d))
        o = mech.outline(keep, q=q)
        t0, t1 = (0 if i == 0 else TURN + i / FPS), (T if i == N - 1 else TURN + (i + 1) / FPS)
        marks = ([(0, "visibility:hidden")] if t0 else []) + [(t0, "visibility:visible")] + ([(t1, "visibility:hidden")] if t1 < T else [])
        css.append(keys(f"f{i}", T, marks))
        add(f'<g class="f{i}"{"" if i == N-1 else " visibility=" + chr(34) + "hidden" + chr(34)}><g class="bot" transform="translate({cx} {cy}) scale({1/q})"><path class="o" d="{o}"/>{d}</g></g>')
    print(uid, "frames KB", [f // 1024 for f in frames])
    ex, ey = mech.project((0, 16.45, 1.15), end, pitch=-14, dist=42, scale=scale); ex += cx; ey += cy
    kx, ky = mech.project((0, 13.35, 2.3), end, pitch=-14, dist=42, scale=scale); kx += cx; ky += cy
    # eyes: a wide lens star, then a slow pulse
    r = scale * 3.0
    star = f"M{-r*2.6:g} 0L{-r*.2:g} -2.2L0 {-r*.95:g}L{r*.2:g} -2.2L{r*2.6:g} 0L{r*.2:g} 2.2L0 {r*.95:g}L{-r*.2:g} 2.2z"
    add(f'<g transform="translate({ex:.1f} {ey:.1f})"><g class="pulse"><ellipse rx="{r*.42:g}" ry="{r*.2:g}" fill="url(#eye)"/></g><g class="star" opacity="0"><circle r="{r:g}" fill="url(#eye)"/><path d="{star}" fill="#fffbe6"/></g></g>')
    add(f'<g transform="translate({kx:.1f} {ky:.1f})"><circle class="core" r="{scale*1.5:g}" fill="url(#eye)" opacity=".6"/></g>')
    css.append(keys("pulse", T, [(0, "opacity:0"), (LIT - 1 / 12, "opacity:0"), (LIT, "opacity:1"), (LIT + .5, "opacity:.9"), (7, "opacity:.6"), (9, "opacity:.9"), (11, "opacity:.6"), (13, "opacity:.9"), (15, "opacity:.6"), (T, "opacity:.9")], True))
    css.append(keys("core", T, [(0, "opacity:0"), (LIT, "opacity:0"), (LIT + .3, "opacity:.9"), (6, "opacity:.45"), (8, "opacity:.75"), (10, "opacity:.45"), (12, "opacity:.75"), (14, "opacity:.45"), (16, "opacity:.75"), (T, "opacity:.5")], True))
    css.append(keys("star", T, [(0, "opacity:0;transform:scale(.3)"), (LIT - 1 / 12, "opacity:0;transform:scale(.3)"), (LIT, "opacity:1;transform:scale(.5) rotate(-8deg)"), (LIT + .12, "opacity:1;transform:scale(1.25) rotate(0deg)"), (LIT + .55, "opacity:0;transform:scale(1.5) rotate(5deg)"), (17.9, "opacity:0;transform:scale(.3)"), (18.1, "opacity:1;transform:scale(.8)"), (18.6, "opacity:0;transform:scale(1.1)"), (T, "opacity:0;transform:scale(.3)")], True))
    # ---- haze and near city in front of the legs
    add(f'<rect y="{H*.6:g}" width="{W}" height="{H*.4:g}" fill="url(#haze)" opacity=".8"/>')
    near = skyline(W, base, rnd, int(H * .02), int(H * .15), 34, 92)
    add(f'<g class="near"><path d="{block(near, base, rnd)}" fill="#33203f"/>')
    for i, d in enumerate(windows(near, base, rnd, 9, 13, 4, 6, .34)): add(f'<path d="{d}" fill="#ffc861" class="win{i}"/>')
    # a sign on a roof
    gx, gy = (W * .055, H * .77) if not tall else (W * .05, H * .83)
    sign, sw = letters("サーバー", "Yu Gothic UI", 25, 700, at=(0, 0))
    add(f'<g transform="translate({gx:.0f} {gy:.0f})"><path d="M-8 -28h{sw+16:.0f}v38h-{sw+16:.0f}zM6 10h4v60h-4zM{sw-10:.0f} 10h4v60h-4z" fill="#1c1228"/><path class="neon" d="{sign}" fill="#ff7a5c"/></g></g>')
    css.append("@keyframes near{from{transform:translateX(0)}to{transform:translateX(-14px)}}.near{animation:near 20s steps(40) infinite alternate}")
    for i, (d, a) in enumerate(((7, 2.1), (9, 5.3), (11, 3.2), (13, 8.4))): css.append(f"@keyframes win{i}{{0%{{opacity:1}}{a*7}%{{opacity:.25}}{a*7+14}%{{opacity:1}}}}.win{i}{{animation:win{i} {d}s step-end infinite}}")
    css.append("@keyframes neon{0%{opacity:1}43%{opacity:.35}44.5%{opacity:1}47%{opacity:.35}48%{opacity:1}}.neon{animation:neon 6s step-end infinite}")
    # power poles and wires
    ps = 1.05 if not tall else 1.0
    p1, t1 = pole(W * (.36 if not tall else .2), H * (.70 if not tall else .74), H * .34, ps)
    p0 = [(x - W * .62, y - 70) for x, y in t1]; p2 = [(x + W * 1.0, y - 96) for x, y in t1]
    add(f'<path d="{p1}" fill="#150e20"/><path d="{wires(p0, t1, 46)}{wires(t1, p2, 92)}" fill="none" stroke="#150e20" stroke-width="1.7"/>')
    add(f'<rect y="{H*.72:g}" width="{W}" height="{H*.28:g}" fill="url(#dusk)"/>')
    # ---- crows leave the wires when the eyes come on
    bx, by = t1[2][0] + 70, t1[2][1] + 30
    wing = ("M0 0C-6 -9 -13 -11 -22 -8C-15 -6 -9 -2 -5 3C-2 5 3 5 6 3C10 -2 16 -6 23 -8C13 -11 6 -9 0 0z", "M0 0C-7 2 -14 8 -18 15C-12 11 -7 8 -4 5C-1 6 3 6 5 5C8 8 13 11 19 15C15 8 8 2 0 0z")
    for i in range(9):
        dx, dy, z = rnd.uniform(-.9, .55), rnd.uniform(-.95, -.55), rnd.uniform(.55, 1.15); d0 = LIT + i * .07
        x0, y0 = bx + i * 17 - 60, by + 14 + (i % 3) * 5
        far_ = W * .75
        css.append(keys(f"crow{i}", T, [(0, f"opacity:0;transform:translate({x0:.0f}px,{y0:.0f}px) scale({z:.2f})"), (d0 - 1 / 12, f"opacity:0;transform:translate({x0:.0f}px,{y0:.0f}px) scale({z:.2f})"), (d0, f"opacity:1;transform:translate({x0:.0f}px,{y0:.0f}px) scale({z:.2f})"), (d0 + 1.1, f"opacity:1;transform:translate({x0+dx*far_*.35:.0f}px,{y0+dy*far_*.28:.0f}px) scale({z*.85:.2f})"), (d0 + 3.6, f"opacity:1;transform:translate({x0+dx*far_*1.3:.0f}px,{y0+dy*far_*.8:.0f}px) scale({z*.4:.2f})"), (d0 + 3.7, "opacity:0"), (T, "opacity:0")], True))
        add(f'<g class="crow{i}" opacity="0"><path class="up" d="{wing[0]}" fill="#150e20"/><path class="down" d="{wing[1]}" fill="#150e20" visibility="hidden"/></g>')
    css.append("@keyframes up{0%{visibility:visible}50%{visibility:hidden}}@keyframes down{0%{visibility:hidden}50%{visibility:visible}}.up{animation:up .33333s step-end infinite}.down{animation:down .33333s step-end infinite}")
    # embers in the light
    for i in range(16):
        x, y, d = rnd.uniform(0, W), rnd.uniform(H * .45, H * .98), rnd.choice((63, 84, 98))
        css.append(f".em{i}{{animation:em {d/12:.4f}s steps(3) -{rnd.randrange(0, 108)/12:.4f}s infinite}}")
        add(f'<g transform="translate({x:.0f} {y:.0f})"><circle class="em{i}" r="{rnd.uniform(1.1, 2.6):.1f}" fill="#ffe9b0" opacity="0"/></g>')
    css.append(f"@keyframes em{{0%{{opacity:0;transform:translate(0,0)}}14.2857%{{opacity:.9;transform:translate({W*.01:.0f}px,-{H*.06:.0f}px)}}71.4286%{{opacity:.7;transform:translate({W*.05:.0f}px,-{H*.3:.0f}px)}}100%{{opacity:0;transform:translate({W*.07:.0f}px,-{H*.42:.0f}px)}}}}")
    # ---- impact: speed lines from the head, one drawing at a time
    for k in range(3):
        d = ""
        for i in range(70):
            a = (i + rnd.random()) / 70 * math.tau; th = rnd.uniform(.004, .016); r0 = W * rnd.uniform(.2, .42)
            d += f"M{ex+math.cos(a)*r0:.0f} {ey+math.sin(a)*r0:.0f}L{ex+math.cos(a-th)*W*1.2:.0f} {ey+math.sin(a-th)*W*1.2:.0f}L{ex+math.cos(a+th)*W*1.2:.0f} {ey+math.sin(a+th)*W*1.2:.0f}z"
        css.append(keys(f"sp{k}", T, [(0, "visibility:hidden")] + [x for j in range(2) for x in ((LIT + (k + 3 * j) * .084, "visibility:visible"), (LIT + (k + 1 + 3 * j) * .084, "visibility:hidden"))]))
        add(f'<path class="sp{k}" visibility="hidden" d="{d}" fill="#fff3cf" opacity=".85"/>')
    # ---- the name
    css.append(keys("shake", T, [(0, "transform:none"), (SLAM + .1, "transform:translate(-7px,5px)"), (SLAM + .184, "transform:translate(6px,-4px)"), (SLAM + .268, "transform:translate(-4px,-2px)"), (SLAM + .352, "transform:translate(2px,2px)"), (SLAM + .436, "transform:none")]))
    add('<g class="shake">')
    dx, dy = logo["deep"]
    for i, (ch, x, y, w, h) in enumerate(logo["kana"]):
        ps_ = [same(p) for p in cut(ch, x, y, w, h, .16)]; a, b = x + w / 2, y + h / 2
        wall = "".join(swept(p, dx, dy) + poly([(u + dx, v + dy) for u, v in p]) for p in ps_); face = "".join(poly(p) for p in ps_)
        t0 = SLAM + i * .125
        css.append(f".kana{i}{{transform-origin:{a:.0f}px {b:.0f}px}}" + keys(f"kana{i}", T, [(0, "opacity:0;transform:scale(2.6)"), (t0 - .17, "opacity:0;transform:scale(2.6) rotate(-5deg)"), (t0 - .084, "opacity:1;transform:scale(1.55) rotate(-2deg)"), (t0, "opacity:1;transform:scale(.95)"), (t0 + .084, "opacity:1;transform:scale(1.02)"), (t0 + .168, "opacity:1;transform:none")]))
        add(f'<g class="kana{i}"><path d="{wall}{face}" fill="#150b1a" stroke="#150b1a" stroke-width="{logo["ink"]}" stroke-linejoin="round"/><path d="{wall}" fill="#a3162a" stroke="#a3162a"/><path d="{face}" fill="#fff6dd"/></g>')
    # lower half of the face turns amber, as on a painted metal title
    ks = logo["kana"]; y0, h0 = ks[0][2], ks[0][4]; x0, x1 = ks[0][1] - 20, ks[-1][1] + ks[-1][3] + 60
    css.append(keys("late", T, [(0, "opacity:0"), (SLAM + .42, "opacity:1")]))
    add(f'<g class="late"><g clip-path="url(#face)"><path d="M{x0} {y0+h0*.56:.0f}L{x1} {y0+h0*.50:.0f}V{y0+h0*1.2:.0f}H{x0}z" fill="#ffb94d"/><path d="M{x0} {y0+h0*.56:.0f}L{x1} {y0+h0*.50:.0f}v{h0*.045:.0f}L{x0} {y0+h0*.605:.0f}z" fill="#7a1230"/><g class="shine"><path d="M{x0-160} {y0-20}h46l-60 {h0+60:.0f}h-46z" fill="#fff"/></g></g></g>')
    css.append(keys("shine", T, [(0, "transform:translateX(0)"), (SLAM + .5, "transform:translateX(0)"), (SLAM + 1.3, f"transform:translateX({x1-x0+340:.0f}px)"), (12, f"transform:translateX({x1-x0+340:.0f}px)"), (12.01, "transform:translateX(0)"), (12.8, f"transform:translateX({x1-x0+340:.0f}px)"), (T, f"transform:translateX({x1-x0+340:.0f}px)")], True))
    lx, ly, lw, lh, gap = logo["latin"]
    css.append(keys("roman", T, [(0, "opacity:0"), (SLAM + .55, "opacity:1")]))
    x = lx; plate = ""
    for i, ch in enumerate("LOUAI"):
        ps_ = cut(ch, x, ly, lw, lh, .16); d = "".join(poly(p) for p in ps_)
        t0 = SLAM + .55 + i * .084
        css.append(keys(f"l{i}", T, [(0, "opacity:0;transform:translateX(26px)"), (t0, "opacity:1;transform:translateX(10px)"), (t0 + .084, "opacity:1;transform:translateX(-3px)"), (t0 + .168, "opacity:1;transform:none")]))
        add(f'<g class="l{i}"><path fill-rule="evenodd" d="{d}" fill="#fff6dd" stroke="#150b1a" stroke-width="{logo["ink"]*.75:g}" stroke-linejoin="round" paint-order="stroke"/></g>')
        x += (lw if ch != "I" else lw * .3) * (.86 if ch == "L" else 1) + gap
    add("</g>")
    # ---- subtitles, as on a third-generation tape
    X, Y, px, wide = sub
    for i, (a, b, text) in enumerate(SUBS):
        rows = [text]
        if tall and len(text) > 34:
            m = min((abs(j - len(text) / 2), j) for j, c in enumerate(text) if c == " ")[1]; rows = [text[:m], text[m + 1:]]
        d = "".join(letters(r, "Arial", px, 700, True, (X, Y - (len(rows) - 1 - j) * px * 1.18), "c", width=wide)[0] for j, r in enumerate(rows))
        css.append(keys(f"s{i}", T, [(0, "visibility:hidden"), (a, "visibility:visible"), (b, "visibility:hidden")]))
        add(f'<path class="s{i}"{"" if i == 2 else " visibility=" + chr(34) + "hidden" + chr(34)} d="{d}" fill="#ffe84a" stroke="#0b0710" stroke-width="{px*.2:.1f}" stroke-linejoin="round" paint-order="stroke"/>')
    # ---- the tape itself
    add(f'<rect width="{W}" height="{H}" fill="url(#scan)"/>')
    tears = "".join(f"M{rnd.uniform(-40, W*.9):.0f} {rnd.uniform(0, 34):.1f}h{rnd.uniform(20, 190):.0f}v{rnd.uniform(1, 3):.1f}h-{rnd.uniform(20, 190):.0f}z" for _ in range(46))
    css.append(keys("tear", T, [(0, f"opacity:.9;transform:translateY({H*.55:.0f}px)"), (.12, f"opacity:.8;transform:translateY({H*.8:.0f}px)"), (.24, f"opacity:.6;transform:translateY({H*.93:.0f}px)"), (.5, "opacity:0"), (T - .6, f"opacity:.9;transform:translateY({H*.9:.0f}px)"), (T - .48, f"opacity:.9;transform:translateY({H*.62:.0f}px)"), (T - .36, f"opacity:1;transform:translateY({H*.35:.0f}px)"), (T - .24, f"opacity:1;transform:translateY({H*.1:.0f}px)"), (T - .12, f"opacity:1;transform:translateY({H*.3:.0f}px)")]))
    add(f'<g class="tear" opacity="0"><rect y="6" width="{W}" height="26" fill="#f3e9ff" opacity=".28"/><path d="{tears}" fill="#fff"/></g>')
    css.append(keys("black", T, [(0, "opacity:1"), (.12, "opacity:.75"), (.3, "opacity:.5"), (.5, "opacity:.25"), (.7, "opacity:0"), (T - .24, "opacity:.45"), (T - .12, "opacity:1")]))
    add(f'<rect class="black" width="{W}" height="{H}" fill="#0b0710" opacity="0"/>')
    paint = mech.css({"d": ("#57485a", "#332a3c", "#1d1729"), "r": ("#e8452f", "#a81f2c", "#5d1232"), "b": ("#ffeec4", "#d0a98a", "#7c5a6c"), "g": ("#a5939a", "#655867", "#3a3148"), "k": ("#332a38", "#1f1929", "#130f1c"), "e": ("#fff6c8", "#ffd65a", "#ffa733")}, ink="#150b1a", width=1.15 * q, q=q)
    paint = paint.replace("path{", ".bot path{").replace(".i{", ".bot .i{") + f".bot .o{{fill:none;stroke:#150b1a;stroke-width:{4.4*q:g}}}"
    title = "LOUAI: a giant red robot turns to face you over a city at dusk"
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{title}"><title>{title}</title><style>{paint}{"".join(css)}</style>{"".join(s)}</svg>'


WARM = ("#8d4c6a", "#c9685f", "#f5a46c", "#ffe0a4"); DEEP = ("#6b4069", "#a25568", "#dd7c62", "#ffc27e")
wide = dict(W=1200, H=720, robot=(846, 432, 35), sun=(850, 285, 208),
    logo=dict(kana=[("ル", 62, 214, 150, 186), ("ア", 226, 214, 150, 186), ("イ", 388, 214, 132, 186)], deep=(11, 14), ink=11, latin=(60, 440, 72, 52, 22)),
    sub=(600, 676, 35, 1100),
    clouds=[([(250, 500, 130), (120, 520, 130), (390, 560, 110), (300, 360, 105), (190, 400, 100), (520, 610, 90), (30, 560, 90)], (.8, -.35, .45), 4, WARM, -60, 40),
            ([(1150, 470, 120), (1270, 420, 130), (1060, 560, 90), (1240, 560, 120)], (-.8, -.3, .45), 9, WARM, -44, 40),
            ([(60, 640, 90), (200, 660, 80), (420, 680, 84), (640, 690, 70), (900, 690, 74), (1120, 670, 86), (1290, 660, 90)], (.2, -.75, .5), 6, DEEP, -110, 40)])
tall = dict(W=800, H=940, robot=(470, 480, 35), sun=(474, 320, 205), tall=True,
    logo=dict(kana=[("ル", 46, 640, 190, 150), ("ア", 262, 640, 200, 150), ("イ", 484, 640, 176, 150)], deep=(10, 13), ink=12, latin=(0, 0, 0, 0, 0)),
    sub=(400, 908, 45, 740),
    clouds=[([(70, 560, 120), (170, 620, 110), (20, 440, 100), (120, 470, 80)], (.8, -.35, .45), 4, WARM, -50, 40),
            ([(790, 520, 120), (900, 470, 130), (700, 620, 90)], (-.8, -.3, .45), 9, WARM, -40, 40),
            ([(40, 800, 90), (220, 820, 80), (420, 830, 84), (640, 820, 80), (860, 810, 90)], (.2, -.75, .5), 6, DEEP, -90, 40)])

if __name__ == "__main__":
    from pathlib import Path
    out = Path("../assets"); out.mkdir(exist_ok=True)
    for name, c in (("opening", wide), ("opening-phone", tall)):
        if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
        s = build(**c); (out / f"{name}.svg").write_text(s, encoding="utf-8"); (out / f"{name}-still.svg").write_text(still(s), encoding="utf-8"); print(name, len(s) // 1024, "KB")
