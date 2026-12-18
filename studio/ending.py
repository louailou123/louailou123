"""The closing scene: the view from a night train."""
import math, random, sys
from PySide6.QtGui import QGuiApplication
app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
import mech
from paint import *
from city import *

def build(W, H, kana, latin, robot):
    rnd = random.Random(21); css, s = [], []; add = s.append
    add(f'''<defs><linearGradient id="n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#10162f"/><stop offset=".45" stop-color="#332a55"/><stop offset=".78" stop-color="#8d4562"/><stop offset="1" stop-color="#e07a58"/></linearGradient><radialGradient id="e"><stop offset="0" stop-color="#fff3c0"/><stop offset=".3" stop-color="#ffc04a" stop-opacity=".8"/><stop offset="1" stop-color="#ff9a3a" stop-opacity="0"/></radialGradient><clipPath id="f"><rect width="{W}" height="{H}"/></clipPath></defs><g clip-path="url(#f)"><rect width="{W}" height="{H}" fill="url(#n)"/>''')
    for k in range(3):
        d = "".join(f"M{rnd.uniform(0, W):.0f} {rnd.uniform(0, H*.55)**1.0:.0f}h{z}v{z}h-{z}z" for z in (rnd.choice((1.4, 1.8, 2.6)) for _ in range(30)))
        add(f'<path class="st{k}" d="{d}" fill="#ffeecb"/>'); css.append(f"@keyframes st{k}{{0%{{opacity:.9}}{30+k*18}%{{opacity:.35}}{45+k*18}%{{opacity:.9}}}}.st{k}{{animation:st{k} {3+k}s step-end infinite}}")
    cx, cy, sc = robot
    add(f'<circle cx="{cx+sc*1.5:.0f}" cy="{cy-sc*5:.0f}" r="{sc*13:.0f}" fill="#ffb56b" opacity=".12"/><circle cx="{cx+sc*1.5:.0f}" cy="{cy-sc*5:.0f}" r="{sc*9.4:.0f}" fill="#f7cf94"/><circle cx="{cx+sc*1.5:.0f}" cy="{cy-sc*5:.0f}" r="{sc*8.8:.0f}" fill="#ffe6ad"/>')
    css.append(keys("fall", 9, [(0, "opacity:0;transform:translate(0,0)"), (2.9, "opacity:0;transform:translate(0,0)"), (3, "opacity:1;transform:translate(0,0)"), (3.7, "opacity:0;transform:translate(-260px,96px)"), (9, "opacity:0;transform:translate(-260px,96px)")], True))
    add(f'<g class="fall" opacity="0"><path d="M{W*.62:.0f} {H*.1:.0f}l90 -33.2l-88 35.4z" fill="#fff6dc"/></g>')
    # hills, the machine, the city: each slides at its own speed
    hill = f"M0 {H}" + "".join(f"L{x} {H*.74 - H*.09*math.sin(x/W*math.tau) - H*.045*math.sin(x/W*math.tau*3+1):.0f}" for x in range(0, W + 1, 25)) + f"V{H}z"
    def slide(name, art, dur, span, n=2):
        css.append(f"@keyframes {name}{{to{{transform:translateX(-{span}px)}}}}.{name}{{animation:{name} {dur}s steps({int(dur*12)}) infinite}}")
        add(f'<g class="{name}">' + "".join(f'<g transform="translate({i*span} 0)">{art}</g>' for i in range(n)) + "</g>")
    slide("hl", f'<path d="{hill}" fill="#5b3358"/>', 90, W)
    cx, cy, sc = robot
    pc = mech.view(-30, pitch=-4, dist=60, scale=sc, pose="stand"); ex, ey = mech.project((0, 16.45, 1.1), -30, pitch=-4, dist=60, scale=sc)
    add(f'<path d="{mech.outline(pc, 2, (cx, cy))}" transform="scale(.5)" fill="#261630"/><ellipse class="eye" cx="{cx+ex:.1f}" cy="{cy+ey:.1f}" rx="{sc*2.2:.0f}" ry="{sc*.9:.0f}" fill="url(#e)"/>')
    css.append("@keyframes eye{0%{opacity:1}62%{opacity:.25}64%{opacity:1}66%{opacity:.25}68%{opacity:1}}.eye{animation:eye 5s step-end infinite}")
    far = [b for b in skyline(W, H, rnd, int(H * .08), int(H * .24), 18, 52) if b[0] >= 0 and b[0] + b[2] <= W]
    win = windows(far, H, rnd, 6, 9, 2.4, 3.4, .42)
    slide("ct", f'<path d="{block(far, H, rnd)}" fill="#2e1b38"/><path d="{"".join(win)}" fill="#ffc861"/>', 46, W)
    near = [b for b in skyline(W, H, rnd, int(H * .02), int(H * .11), 50, 120) if b[0] >= 0 and b[0] + b[2] <= W]
    slide("nr", f'<path d="{block(near, H, rnd)}" fill="#170e20"/><path d="{"".join(windows(near, H, rnd, 10, 12, 4, 5, .3))}" fill="#ffd98a"/>', 16, W)
    span = 720; p, tips = pole(span / 2, H * .2, H, 1.2)
    slide("pl", f'<path d="{p}" fill="#0c0713"/><path d="{wires(tips, [(x + span, y) for x, y in tips], 40)}" fill="none" stroke="#0c0713" stroke-width="2"/>', 3.5, span, 4)
    # words
    X, Y, px = kana
    d, w = letters("つづく", "Yu Gothic UI", px, 700, at=(X, Y), align="r", track=px * .04)
    add(f'<path d="{d}" fill="#fff6dd" stroke="#0c0713" stroke-width="{px*.17:.0f}" stroke-linejoin="round" paint-order="stroke"/><path d="{d}" fill="#fff6dd" stroke="#fff6dd" stroke-width="{px*.035:.1f}"/>')
    d, _ = letters("To be continued", "Bahnschrift SemiBold Condensed", latin, at=(X, Y + latin * 1.35), align="r")
    add(f'<path d="{d}" fill="#ffb94d" stroke="#0c0713" stroke-width="{latin*.2:.0f}" stroke-linejoin="round" paint-order="stroke"/></g>')
    css.append("@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    t = "To be continued: the robot stands watch over a city at night, seen from a passing train"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{t}"><title>{t}</title><style>{"".join(css)}</style>{"".join(s)}</svg>'

if __name__ == "__main__":
    from pathlib import Path
    for n, c in (("ending", dict(W=1200, H=360, kana=(1150, 216, 92), latin=38, robot=(440, 208, 13))), ("ending-phone", dict(W=800, H=440, kana=(760, 280, 104), latin=48, robot=(230, 262, 16)))):
        t = build(**c); (Path("../assets") / f"{n}.svg").write_text(t, encoding="utf-8"); (Path("../assets") / f"{n}-still.svg").write_text(still(t), encoding="utf-8"); print(n, len(t) // 1024, "KB")
