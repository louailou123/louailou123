"""Painting tools: clouds and other shapes from height fields, letters as outlines, timelines."""
import math, random
import numpy as np


# ---------- shapes from fields ----------
def contours(f, level, cell=1.0, at=(0, 0)):
    """Closed lines where the field crosses `level` (marching squares)."""
    g = np.pad(f, 1, constant_values=-1e9 if level > -1e8 else 0)
    g = np.where(g < level - 50, level - 50, g)
    a = g >= level
    nxt = {}
    H, W = g.shape
    def e(y, x, side):  # crossing point key on an edge; h: horizontal edge, v: vertical edge
        return ("h", y, x) if side == "t" else ("h", y + 1, x) if side == "b" else ("v", y, x) if side == "l" else ("v", y, x + 1)
    table = {1: "lb", 2: "br", 3: "lr", 4: "rt", 6: "bt", 7: "lt", 8: "tl", 9: "tb", 11: "tr", 12: "rl", 13: "rb", 14: "bl", 5: "lbrt", 10: "brtl"}
    code = a[:-1, :-1] * 8 + a[:-1, 1:] * 4 + a[1:, 1:] * 2 + a[1:, :-1] * 1
    for y, x in zip(*np.nonzero((code > 0) & (code < 15))):
        t = table[int(code[y, x])]
        for i in range(0, len(t), 2):
            nxt[e(y, x, t[i])] = e(y, x, t[i + 1])
    def pt(k):
        o, y, x = k
        if o == "h":
            p, q = g[y, x], g[y, x + 1]; return (x + (level - p) / (q - p) - 1, y - 1)
        p, q = g[y, x], g[y + 1, x]; return (x - 1, y + (level - p) / (q - p) - 1)
    out = []
    while nxt:
        k, _ = next(iter(nxt.items()))
        loop = []
        while k in nxt:
            loop.append(pt(k)); k = nxt.pop(k)
        if len(loop) > 3:
            out.append([(at[0] + x * cell, at[1] + y * cell) for x, y in loop])
    return out


def simpler(p, eps):
    """Douglas-Peucker on a closed line."""
    P = np.array(p)
    if len(P) < 8:
        return P
    far = int(np.argmax(((P - P[0]) ** 2).sum(1)))
    keep = {0, far}
    stack = [(0, far), (far, len(P))]
    Q = np.vstack([P, P[:1]])
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        d = Q[b] - Q[a]; l = math.hypot(*d) or 1e-9
        r = Q[a + 1:b] - Q[a]
        dist = np.abs(d[0] * r[:, 1] - d[1] * r[:, 0]) / l
        i = int(dist.argmax())
        if dist[i] > eps:
            m = a + 1 + i; keep.add(m); stack += [(a, m), (m, b)]
    return P[sorted(keep)]


def area(p):
    p = np.array(p); q = np.roll(p, -1, 0)
    return abs((p[:, 0] * q[:, 1] - p[:, 1] * q[:, 0]).sum()) / 2


def smooth(loops, eps=0.9, small=30, q=1):
    """Loops as one path of quadratic curves through the middles of the sides."""
    s = ""
    n = lambda v: f"{v:.{q}f}".rstrip("0").rstrip(".") if q else str(round(v))
    for l in loops:
        if area(l) < small:
            continue
        p = simpler(l, eps)
        if len(p) < 3:
            continue
        m = (p + np.roll(p, -1, 0)) / 2
        s += f"M{n(m[-1][0])} {n(m[-1][1])}" + "".join(f"Q{n(a[0])} {n(a[1])} {n(b[0])} {n(b[1])}" for a, b in zip(p, m)) + "z"
    return s.replace(" -", "-")


def blur(f, r):
    k = np.exp(-np.arange(-3 * r, 3 * r + 1) ** 2 / (2 * r * r)); k /= k.sum()
    f = np.apply_along_axis(lambda m: np.convolve(np.pad(m, 3 * r, "edge"), k, "valid"), 0, f)
    return np.apply_along_axis(lambda m: np.convolve(np.pad(m, 3 * r, "edge"), k, "valid"), 1, f)


def cumulus(W, H, seeds, light, levels, seed=1, cell=3, detail=2, flat=None, form=.5, soft=2):
    """A billowing cloud lit like a solid thing. seeds: (x, y, r). Returns [outline path, tone 1 path, ...]."""
    rnd = random.Random(seed)
    roots = [(x, y, r) for x, y, r in seeds]
    puffs = [(x, y, r, 0.0, i) for i, (x, y, r) in enumerate(roots)]
    ring = puffs
    for d in range(detail):
        new = []
        for x, y, r, z, i in ring:
            if r < 14:
                continue
            for k in range(26 if d == 0 else 7):
                a = rnd.uniform(-math.pi * 1.08, math.pi * .08) if k % 3 else rnd.uniform(0, math.tau)
                q = math.sqrt(rnd.random()) * .98 if k % 2 else rnd.uniform(.8, 1.0)
                new.append((x + math.cos(a) * r * q, y + math.sin(a) * r * q, r * rnd.uniform(.28, .48), z + r * math.sqrt(max(0, 1 - q * q)) * .82, i))
        puffs += new; ring = new
    h, w = H // cell + 1, W // cell + 1
    yy, xx = np.mgrid[0:h, 0:w] * float(cell)
    top = np.full((h, w), -1e3); lit = np.zeros((h, w))
    L = np.array(light, float); L /= np.linalg.norm(L)
    for x, y, r, z, i in puffs:
        x0, x1, y0, y1 = (max(0, int((x - r) / cell)), min(w, int((x + r) / cell) + 2), max(0, int((y - r) / cell)), min(h, int((y + r) / cell) + 2))
        if x0 >= x1 or y0 >= y1:
            continue
        X, Y = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
        dx, dy = (X - x) / r, (Y - y) / r
        dz2 = 1 - dx * dx - dy * dy
        dz = np.sqrt(np.maximum(dz2, 0)); t = np.where(dz2 > 0, z + dz * r, -1e3)
        rx, ry, rr = roots[i]
        gx, gy = (X - rx) / (rr * 1.3), (Y - ry) / (rr * 1.3)
        gz = np.sqrt(np.maximum(1 - gx * gx - gy * gy, 0))
        own, whole = dx * L[0] + dy * L[1] + dz * L[2], gx * L[0] + gy * L[1] + gz * L[2]
        win = t > top[y0:y1, x0:x1]
        top[y0:y1, x0:x1][win] = t[win]
        lit[y0:y1, x0:x1][win] = (own * (1 - form) + whole * form)[win]
    solid = np.where(top > -999, 1.0, 0.0)
    if flat:
        base = flat + 5 * np.sin(xx / 47) + 3 * np.sin(xx / 19 + 1)
        solid *= yy < base
    body = blur(solid, 1)
    lit = blur(np.where(solid > 0, lit, 0.0), soft) / np.maximum(blur(solid, soft), .05)
    out = [smooth(contours(body, .5, cell), .8, 60)]
    for lv in levels:
        out.append(smooth(contours(np.where(body > .5, lit, -1), lv, cell), .9, 70))
    return out


# ---------- letters ----------
def letters(text, family, px, weight=None, italic=False, at=(0, 0), align="l", track=0, stretch=None, q=1, width=None):
    """Text as a path (no font needed by the viewer). Returns (path data, width)."""
    from PySide6.QtGui import QFont, QPainterPath, QFontMetricsF
    f = QFont(family); f.setPixelSize(200)
    if weight: f.setWeight(QFont.Weight(weight))
    f.setItalic(italic); f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    if stretch: f.setStretch(stretch)
    if track: f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, track * 200 / px)
    p = QPainterPath(); p.addText(0, 0, f, text)
    k = px / 200; w = (QFontMetricsF(f).horizontalAdvance(text)) * k - track
    if width and w > width:
        k *= width / w; w = width
    ox = at[0] - {"l": 0, "c": w / 2, "r": w}[align]
    n = lambda v: f"{v:.{q}f}".rstrip("0").rstrip(".") or "0"
    xy = lambda e: f"{n(ox + e.x * k)} {n(at[1] + e.y * k)}"
    s, i = "", 0
    T = QPainterPath.ElementType
    while i < p.elementCount():
        e = p.elementAt(i)
        if e.type == T.MoveToElement: s += ("z" if s else "") + "M" + xy(e)
        elif e.type == T.LineToElement: s += "L" + xy(e)
        else:
            s += "C" + " ".join(xy(p.elementAt(j)) for j in (i, i + 1, i + 2)); i += 2
        i += 1
    return (s + "z").replace(" -", "-") if s else "", w


# Letters cut by hand, as blades. Each is a list of polygons in a 100 x 100 box.
CUT = {
    "ル": [[(21, 12), (38, 5), (38, 50), (31, 72), (6, 99), (0, 86), (17, 66), (21, 48)], [(52, 6), (70, -2), (70, 64), (95, 40), (103, 52), (64, 96), (52, 88)]],
    "ア": [[(0, 9), (92, 4), (101, 15), (69, 52), (56, 43), (75, 22), (3, 27)], [(41, 34), (58, 31), (57, 58), (50, 76), (20, 101), (12, 88), (35, 69), (41, 55)]],
    "イ": [[(70, -3), (88, 6), (68, 36), (8, 69), (0, 55), (52, 27)], [(43, 46), (61, 35), (61, 101), (43, 92)]],
    "L": [[(0, 0), (24, 0), (24, 76), (74, 76), (66, 100), (0, 100)]],
    "O": [[(12, 0), (88, 0), (88, 88), (76, 100), (0, 100), (0, 12)], [(24, 24), (24, 76), (64, 76), (64, 24)]],
    "U": [[(0, 0), (24, 0), (24, 76), (64, 76), (64, 0), (88, 0), (88, 88), (76, 100), (0, 100)]],
    "A": [[(30, 0), (62, 0), (92, 100), (66, 100), (60, 78), (40, 78), (46, 58), (54, 58), (46, 26), (26, 100), (0, 100)]],
    "I": [[(0, 0), (24, 0), (24, 100), (0, 100)]],
}


def cut(ch, x, y, w, h, lean=0.0):
    """Polygons of a hand-cut letter placed in a box; lean pushes the top to the right."""
    return [[(x + a / 100 * w + (1 - b / 100) * h * lean, y + b / 100 * h) for a, b in p] for p in CUT[ch]]


def same(p):
    """Every polygon the same way round, so overlapping pieces never cancel out."""
    return p if sum(u[0] * v[1] - u[1] * v[0] for u, v in zip(p, p[1:] + p[:1])) > 0 else p[::-1]


def poly(p, q=1):
    n = lambda v: f"{v:.{q}f}".rstrip("0").rstrip(".") or "0"
    return "M" + "L".join(f"{n(a)} {n(b)}" for a, b in p) + "z"


def swept(p, dx, dy):
    """The side walls of an extruded letter."""
    s = ""
    for a, b in zip(p, p[1:] + p[:1]):
        quad = [a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)]
        turn = sum(u[0] * v[1] - u[1] * v[0] for u, v in zip(quad, quad[1:] + quad[:1]))
        s += poly(quad if turn > 0 else quad[::-1])
    return s


# ---------- time ----------
TICK = 12   # drawings a second. Every change lands on this clock, so one frame is painted, not five.


def keys(name, T, marks, move=False):
    """Keyframes from seconds. marks: [(second, css)]; the last state holds. move: in-between drawings."""
    g = lambda t: round(max(0, min(T, t)) * TICK)
    m = {}
    for t, c in marks:
        m[g(t)] = c
    ts = sorted(m); end = round(T * TICK); s = ""
    for a, b in zip(ts, ts[1:] + [end]):
        same = m[a] == m.get(b, m[a])
        ease = f";animation-timing-function:steps({max(1, b - a)})" if move and not same and b > a else ""
        s += f"{a / end * 100:.3f}".rstrip("0").rstrip(".") + f"%{{{m[a]}{ease}}}"
    return f"@keyframes {name}{{{s}}}.{name}{{animation:{name} {T}s step-end infinite}}"


def still(svg):
    """The same picture with every movement taken out."""
    import re
    svg = re.sub(r"@keyframes [\w-]+\{(?:[^{}]*\{[^{}]*\})*\}", "", svg)
    svg = re.sub(r"animation:[^;}]*;?", "", svg)
    svg = re.sub(r"\.[\w-]+\{\}", "", svg)
    while True:  # what is hidden in the still picture is not needed
        m = re.search(r'<(g|path)\b[^>]*(?:visibility="hidden"|(?<![-\w])opacity="0")[^>]*?(/?)>', svg)
        if not m:
            return svg
        if m[2]:
            svg = svg[:m.start()] + svg[m.end():]; continue
        depth, j = 1, m.end()
        for t in re.finditer(r"<(/?)g\b[^>]*?(/?)>", svg[m.end():]):
            depth += -1 if t[1] else 0 if t[2] else 1
            if not depth:
                j = m.end() + t.end(); break
        svg = svg[:m.start()] + svg[j:]
