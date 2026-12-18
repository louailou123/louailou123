import math, random
from paint import letters

def skyline(W, base, rnd, lo, hi, wmin, wmax, roofs=True):
    """Buildings from left to right: (x, y, width)."""
    out, x = [], -rnd.randint(0, 30)
    while x < W:
        w = rnd.randint(wmin, wmax); out.append((x, base - rnd.randint(lo, hi), w)); x += w + rnd.choice((0, 0, 3, 8))
    return out

def block(b, base, rnd, gear=True):
    s = ""
    for x, y, w in b:
        s += f"M{x} {base}V{y}h{w}V{base}z"
        if not gear: continue
        k = rnd.random()
        if k < .3 and w > 26:  # water tank
            t = x + rnd.randint(4, w - 20); s += f"M{t} {y}v-5h3v5zM{t+11} {y}v-5h3v5zM{t-1} {y-5}v-11l8-4l8 4v11z"
        elif k < .55:  # aerial
            t = x + rnd.randint(4, w - 6); h = rnd.randint(14, 40); s += f"M{t} {y}v-{h}h1.6v{h}zM{t-5} {y-h+4}h11v1.4h-11zM{t-3} {y-h+9}h8v1.4h-8z"
        elif k < .8: 
            t = rnd.randint(8, max(9, w // 2)); s += f"M{x+4} {y}v-{rnd.randint(5,11)}h{t}v12z"
    return s

def windows(b, base, rnd, dx=7, dy=10, w=3, h=4.5, share=.3):
    on = []
    for x, y, bw in b:
        if rnd.random() < .12: continue
        for j in range(int((base - y - 12) // dy)):
            if rnd.random() < .25: continue
            for i in range(int((bw - 8) // dx)):
                if rnd.random() < share: on.append((x + 5 + i * dx, y + 8 + j * dy))
    rnd.shuffle(on)
    return ["".join(f"M{a:g} {c:g}h{w}v{h}h-{w}z" for a, c in on[k::4]) for k in range(4)]

def pole(x, y, h, s=1.0):
    """A Japanese power pole: cross arms, insulators, a transformer. Returns (path, wire points)."""
    p = f"M{x-4*s} {y+h}L{x-2.6*s} {y}h{5.2*s}L{x+4*s} {y+h}z"
    tips = []
    for k, (dy, half) in enumerate(((14, 40), (34, 34), (60, 22))):
        dy *= s; half *= s
        p += f"M{x-half} {y+dy}h{2*half}v{4*s}h{-2*half}z"
        for t in (-1, -.45, .45, 1) if k < 2 else (-1, 1):
            a = x + t * (half - 3 * s); p += f"M{a-1.6*s} {y+dy}v{-8*s}h{3.2*s}v{8*s}z"
            tips.append((a, y + dy - 8 * s))
    p += f"M{x+7*s} {y+78*s}h{17*s}v{32*s}h{-17*s}zM{x+10*s} {y+74*s}h{3*s}v{5*s}h{-3*s}zM{x+18*s} {y+74*s}h{3*s}v{5*s}h{-3*s}zM{x} {y+84*s}h{8*s}v{3*s}h{-8*s}z"
    for j in range(5): p += f"M{x-8*s} {y+(120+j*16)*s}h{16*s}v{1.8*s}h{-16*s}z"
    return p, tips

def wires(a, b, sag):
    return "".join(f"M{x0:g} {y0:g}Q{(x0+x1)/2:g} {(y0+y1)/2+sag*(1+i%3*.12):g} {x1:g} {y1:g}" for i, ((x0, y0), (x1, y1)) in enumerate(zip(a, b)))
