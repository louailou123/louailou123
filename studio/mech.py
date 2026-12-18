"""The robot: a 3D model built from convex blocks, drawn like painted animation cels.

A BSP tree gives the right drawing order from every side, each face gets one of three flat
tones, and only faces that can be seen are written to the picture.
"""
import itertools
import math
import random
from functools import lru_cache

import numpy as np

EPS = 1e-6


def hull(points, mat):
    """Faces of the convex hull: [(normal, [corner, ...], material)]. Few points, so brute force is fine."""
    P = np.array(points, float)
    faces, seen = [], set()
    for a, b, c in itertools.combinations(range(len(P)), 3):
        n = np.cross(P[b] - P[a], P[c] - P[a])
        l = np.linalg.norm(n)
        if l < 1e-9:
            continue
        n = n / l
        d = P @ n - P[a] @ n
        if (d > 1e-5).any():
            if (d < -1e-5).any():
                continue
            n, d = -n, -d
        key = tuple(np.round([*n, P[a] @ n], 4))
        if key in seen:
            continue
        seen.add(key)
        on = P[np.abs(d) < 1e-5]
        u = on[0] - on.mean(0)
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        rel = on - on.mean(0)
        order = np.argsort(np.arctan2(rel @ v, rel @ u))
        ring = on[order]
        keep = [i for i in range(len(ring)) if np.linalg.norm(np.cross(ring[i] - ring[i - 1], ring[(i + 1) % len(ring)] - ring[i])) > 1e-7]
        faces.append((n, ring[keep], mat))
    out = []
    for n, v, m in faces:
        nb = []
        for i in range(len(v)):
            mid = (v[i] + v[(i + 1) % len(v)]) / 2
            hit = [o for o, w, _ in faces if o is not n and abs((mid - w[0]) @ o) < 1e-4]
            nb.append(min(hit, key=lambda o: o @ n) if hit else -n)
        out.append((n, v, m, np.array(nb), ""))
    return out


def part(name, faces):
    return [(n, v, m, nb, name) for n, v, m, nb, _ in faces]


def move(faces, d):
    return [(n, v + np.array(d, float), m, nb, p) for n, v, m, nb, p in faces]


def spin(faces, R, at=(0, 0, 0)):
    at = np.array(at, float)
    return [(R @ n, (v - at) @ R.T + at, m, nb @ R.T, p) for n, v, m, nb, p in faces]


def aim(faces, at, way, roll=0):
    """Turn something that hangs straight down from `at` so that it points along `way`."""
    d = np.array(way, float)
    d /= np.linalg.norm(d)
    z = np.array([0, 0, 1.0]) if abs(d[2]) < .9 else np.array([0, 1.0, 0])
    x = np.cross(-d, z)
    x /= np.linalg.norm(x)
    z = np.cross(x, -d)
    t = math.radians(roll)
    x, z = x * math.cos(t) - z * math.sin(t), x * math.sin(t) + z * math.cos(t)
    return spin(faces, np.array([x, -d, z]).T, at)


def loft(levels, mat, bevel=0.28):
    """A block through several levels: (height, centre x, centre z, width, depth)."""
    out = []
    for lo, hi in zip(levels, levels[1:]):
        pts = []
        for y, x, z, w, d in (lo, hi):
            b = bevel * min(w, d)
            for sx, sz in itertools.product((-1, 1), repeat=2):
                pts += [(x + sx * (w / 2 - b), y, z + sz * d / 2), (x + sx * w / 2, y, z + sz * (d / 2 - b))]
        out += hull(pts, mat)
    return out


def box(x, y, z, w, h, d, mat):
    return hull([(x + a * w / 2, y + b * h / 2, z + c * d / 2) for a, b, c in itertools.product((-1, 1), repeat=3)], mat)


def turn(faces, axis, deg, at=(0, 0, 0)):
    t, (i, j) = math.radians(deg), {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    R = np.eye(3)
    R[i, i] = R[j, j] = math.cos(t)
    R[i, j], R[j, i] = -math.sin(t), math.sin(t)
    return spin(faces, R, at)


def mirror(faces):
    M = np.array([-1, 1, 1.0])
    return [(n * M, (v * M)[::-1], m, np.roll(nb[::-1], -1, 0) * M, p) for n, v, m, nb, p in faces]


def both(faces):
    return faces + mirror(faces)


@lru_cache(None)
def robot(pose='stand'):
    """About 21 units tall, feet at height 0, facing +z. Materials: d dark, r red, b bone, g grey, e glowing, k black."""
    f = []
    leg = []
    leg += hull([(1.0, 0, -1.3), (2.6, 0, -1.3), (0.9, 0, 1.2), (2.8, 0, 1.2), (1.1, 1.5, -1.1), (2.5, 1.5, -1.1), (1.2, 1.5, 0.7), (2.5, 1.5, 0.7)], "d")  # foot
    leg += hull([(0.85, 0, 1.1), (2.95, 0, 1.1), (1.25, 0, 2.9), (2.6, 0, 2.9), (1.15, 1.35, 0.8), (2.6, 1.35, 0.8), (1.45, 0.55, 2.9), (2.4, 0.55, 2.9)], "r")  # toe
    leg += loft([(1.2, 1.85, -0.1, 1.5, 1.7), (2.0, 1.85, -0.15, 2.1, 2.3), (4.2, 1.8, -0.35, 1.9, 2.2), (6.1, 1.7, -0.1, 1.35, 1.5)], "d")  # shin
    leg += hull([(1.15, 1.7, 1.0), (2.6, 1.7, 1.0), (1.2, 5.6, 0.55), (2.35, 5.6, 0.55), (1.5, 2.0, 1.75), (2.25, 2.0, 1.75), (1.5, 5.5, 1.3), (2.05, 5.5, 1.3)], "r")  # shin plate
    leg += hull([(1.15, 5.7, 0.4), (2.3, 5.7, 0.4), (1.2, 7.3, 0.5), (2.2, 7.3, 0.5), (1.45, 6.0, 1.45), (2.0, 6.0, 1.45), (1.6, 7.0, 1.25), (1.9, 7.0, 1.25)], "b")  # knee
    leg += loft([(6.0, 1.65, -0.1, 1.2, 1.4), (7.4, 1.6, 0.0, 1.75, 2.0), (9.6, 1.35, 0.0, 1.6, 1.8)], "g")  # thigh
    leg += turn(hull([(2.1, 7.5, -1.2), (2.1, 7.5, 1.2), (2.2, 10.2, -0.9), (2.2, 10.2, 0.9), (2.75, 7.7, -1.0), (2.75, 7.7, 1.0), (2.6, 10.1, -0.7), (2.6, 10.1, 0.7)], "r"), "z", 7, (2.1, 10.2, 0))  # side skirt
    leg += hull([(0.55, 8.1, 1.0), (1.85, 8.3, 1.0), (0.5, 10.1, 0.8), (1.9, 10.1, 0.8), (0.65, 8.2, 1.4), (1.75, 8.4, 1.4), (0.6, 10.0, 1.2), (1.8, 10.0, 1.2)], "d")  # front skirt
    plates = [x for x in leg if x[2] == 'r' or x[2] == 'b']
    f += both(part('A', plates) + part('L', [x for x in leg if x[2] not in 'rb']))

    n0 = len(f)
    f += loft([(8.7, 0, 0, 1.0, 1.3), (9.6, 0, 0, 2.4, 1.9), (10.5, 0, 0, 2.5, 1.9)], "g")  # hips
    f += hull([(-0.5, 8.3, 0.8), (0.5, 8.3, 0.8), (-0.75, 10.3, 0.9), (0.75, 10.3, 0.9), (-0.25, 8.5, 1.5), (0.25, 8.5, 1.5), (-0.45, 10.2, 1.5), (0.45, 10.2, 1.5)], "b")
    f += loft([(10.4, 0, 0, 1.9, 1.5), (11.8, 0, 0, 1.7, 1.4)], "k", 0.2)  # waist
    for y in (10.7, 11.15, 11.6):
        f += box(0, y, 0, 2.1, 0.2, 1.7, "g")
    f[n0:] = part('B', f[n0:])
    n0 = len(f)
    f += loft([(11.7, 0, 0.05, 2.5, 1.9), (13.6, 0, 0.1, 4.7, 3.0), (15.0, 0, -0.1, 4.1, 2.4)], "d", 0.24)  # chest
    f += hull([(-0.95, 11.9, 0.9), (0.95, 11.9, 0.9), (-1.25, 14.7, 1.0), (1.25, 14.7, 1.0), (-0.6, 12.4, 1.75), (0.6, 12.4, 1.75), (-0.85, 14.0, 2.15), (0.85, 14.0, 2.15)], "r")  # breastplate
    f += hull([(-0.42, 12.9, 1.8), (0.42, 12.9, 1.8), (-0.42, 13.75, 1.95), (0.42, 13.75, 1.95), (-0.28, 13.0, 2.25), (0.28, 13.0, 2.25), (-0.28, 13.6, 2.35), (0.28, 13.6, 2.35)], "e")  # core
    f[n0:] = part('C', f[n0:])
    side = []
    for k, y in enumerate((12.95, 13.4, 13.85, 14.3)):  # server rack slots, each with a light
        side += box(1.65, y, 1.42, 0.95, 0.3, 0.34, "g")
        side += box(1.36 + 0.2 * (k % 3), y, 1.62, 0.14, 0.14, 0.1, "e")
    f += both(part("C", side))
    side = []
    side += hull([(2.3, 13.6, -1.5), (2.3, 13.6, 1.5), (2.2, 15.5, -1.2), (2.2, 15.5, 1.2), (4.9, 12.5, -1.3), (4.9, 12.5, 1.3), (4.7, 15.3, -1.1), (4.7, 15.3, 1.1), (3.6, 16.2, -0.9), (3.6, 16.2, 0.9), (4.9, 13.0, -1.5), (4.9, 13.0, 1.5)], "r")  # shoulder
    side += hull([(4.55, 12.2, -1.0), (4.55, 12.2, 1.0), (4.6, 15.9, -0.8), (4.6, 15.9, 0.8), (5.35, 12.6, -0.7), (5.35, 12.6, 0.7), (5.2, 16.9, -0.5), (5.2, 16.9, 0.5)], "b")  # shoulder blade
    f += both(part("A", side))
    upper = loft([(10.9, 3.7, 0, 1.0, 1.1), (13.1, 3.7, 0, 1.15, 1.3)], "g")
    fore = loft([(10.35, 3.7, 0, 1.2, 1.3), (11.2, 3.7, 0, 1.3, 1.4)], "b")
    fore += loft([(7.2, 3.7, 0, 1.35, 1.6), (9.2, 3.7, 0, 1.9, 2.2), (10.7, 3.7, 0, 1.35, 1.6)], "d")
    fore += hull([(4.35, 7.0, -0.8), (4.35, 7.0, 0.8), (4.25, 10.9, -0.65), (4.25, 10.9, 0.65), (5.05, 7.6, -0.55), (5.05, 7.6, 0.55), (4.85, 11.5, -0.35), (4.85, 11.5, 0.35)], "r")
    fore += loft([(6.0, 3.7, 0, 1.2, 1.5), (7.3, 3.7, 0, 1.0, 1.2)], "k")
    fore += loft([(5.75, 3.6, 0.05, 0.9, 1.6), (6.35, 3.6, 0.05, 1.3, 1.7)], "g", 0.2)
    if pose == "guard":  # both hands on the sword, planted in front
        up = aim(upper, (3.7, 13, 0), (0.16, -1, 0.5))
        d = np.array([0.16, -1, 0.5]) / np.linalg.norm([0.16, -1, 0.5])
        elbow = np.array([3.7, 13, 0]) + d * 2.15
        low = aim(move(fore, elbow - np.array([3.7, 10.85, 0])), elbow, np.array([0.55, 10.5, 4.1]) - elbow, 35)
        arm = up + low
    else:
        arm = turn(upper + fore, "z", 6, (3.7, 13, 0))
    f += both(part("A", arm))

    n0 = len(f)
    f += loft([(14.9, 0, 0, 1.9, 1.7), (15.6, 0, 0, 1.4, 1.3)], "k")  # neck
    f += loft([(15.5, 0, 0.15, 1.1, 1.3), (16.3, 0, 0.1, 1.55, 1.8), (17.2, 0, 0.0, 1.35, 1.6), (17.6, 0, -0.1, 0.8, 1.1)], "d", 0.22)  # head
    f += hull([(-0.55, 15.45, 0.75), (0.55, 15.45, 0.75), (-0.6, 16.15, 0.8), (0.6, 16.15, 0.8), (-0.22, 15.35, 1.35), (0.22, 15.35, 1.35), (-0.3, 16.1, 1.25), (0.3, 16.1, 1.25)], "b")  # jaw
    f += hull([(-0.72, 16.3, 0.75), (0.72, 16.3, 0.75), (-0.7, 16.62, 0.75), (0.7, 16.62, 0.75), (-0.3, 16.22, 1.2), (0.3, 16.22, 1.2), (-0.35, 16.5, 1.16), (0.35, 16.5, 1.16)], "e")  # visor
    f += hull([(-0.75, 16.65, 0.8), (0.75, 16.65, 0.8), (-0.12, 16.5, 1.45), (0.12, 16.5, 1.45), (-0.1, 18.3, -0.5), (0.1, 18.3, -0.5), (-0.6, 17.3, 0.3), (0.6, 17.3, 0.3)], "r")  # brow and crest
    f += both(hull([(0.65, 16.2, -0.2), (0.65, 16.9, 0.35), (0.65, 17.0, -0.5), (0.95, 16.3, -0.2), (0.95, 16.9, 0.2), (1.35, 19.6, -1.5), (1.25, 19.5, -1.7)], "b"))  # ear blades

    f[n0:] = part('H', f[n0:])
    n0 = len(f)
    f += loft([(11.9, 0, -2.0, 2.6, 1.2), (14.9, 0, -2.0, 3.2, 1.6)], "g", 0.2)  # backpack
    f += both(loft([(10.7, 0.95, -2.3, 1.2, 1.2), (12.2, 0.95, -2.2, 0.7, 0.7)], "k"))  # thrusters
    f += both(turn(hull([(0.9, 13.4, -2.6), (1.5, 13.4, -2.6), (0.9, 14.8, -2.6), (1.5, 14.8, -2.6), (1.0, 13.6, -2.9), (1.4, 13.6, -2.9), (3.2, 18.6, -3.6), (3.3, 18.2, -3.9)], "r"), "z", -8, (1.2, 14, -2.6)))  # fins
    f[n0:] = part("B", f[n0:])
    s = hull([(-1.15, 1.5, -0.2), (1.15, 2.6, -0.2), (-1.15, 1.5, 0.2), (1.15, 2.6, 0.2), (-1.15, 16.5, -0.2), (1.15, 16.5, -0.2), (-1.15, 16.5, 0.2), (1.15, 16.5, 0.2)], "g")
    s += hull([(1.1, 2.6, -0.2), (1.1, 2.6, 0.2), (1.55, 3.0, 0), (1.1, 16.5, -0.2), (1.1, 16.5, 0.2), (1.55, 16.3, 0)], "b")
    s += box(0, 16.9, 0, 3.0, 0.7, 0.9, "r") + box(0, 18.9, 0, 0.5, 3.4, 0.5, "k") + box(0, 20.8, 0, 0.9, 0.6, 0.8, "b")
    if pose == "guard":
        s = hull([(-1.2, 7.2, -0.2), (1.1, 8.4, -0.2), (-1.2, 7.2, 0.2), (1.1, 8.4, 0.2), (-1.2, 16.5, -0.2), (1.1, 16.5, -0.2), (-1.2, 16.5, 0.2), (1.1, 16.5, 0.2)], "g") + hull([(1.05, 8.4, -0.2), (1.05, 8.4, 0.2), (1.5, 8.9, 0), (1.05, 16.5, -0.2), (1.05, 16.5, 0.2), (1.5, 16.3, 0)], "b") + s[-18:]
        s = move(s, (0, -9.2, 4.1))
    else:
        s = move(turn(s, "z", -33, (0, 13.5, 0)), (0, 0, -3.35))
    f += part("S", s)
    return f


class Node:
    __slots__ = ("n", "d", "here", "front", "back")


def split(poly, n, d):
    """A polygon is (corners, [normal across the edge, or None on a cut], normal, material, part)."""
    v, e, pn, m, p = poly
    s = v @ n - d
    if (np.abs(s) < 1e-4).all():
        return poly, None, None
    if (s > -1e-4).all():
        return None, poly, None
    if (s < 1e-4).all():
        return None, None, poly
    sides = ([], []), ([], [])
    for i in range(len(v)):
        j = (i + 1) % len(v)
        a, b = s[i], s[j]
        for k, sign in enumerate((1, -1)):
            vs, es = sides[k]
            if a * sign > -1e-4:
                vs.append(v[i])
                leaves = b * sign < -1e-4 and a * sign > 1e-4
                es.append(e[i] if (b * sign > -1e-4 or leaves) else None)
                if leaves:
                    vs.append(v[i] + (v[j] - v[i]) * (a / (a - b)))
                    es.append(None)
            elif b * sign > 1e-4:
                vs.append(v[i] + (v[j] - v[i]) * (a / (a - b)))
                es.append(e[i])
    return (None, *((np.array(vs), es, pn, m, p) if len(vs) > 2 else None for vs, es in sides))


def bsp(polys, rnd):
    if not polys:
        return None
    best = None
    for p in rnd.sample(polys, min(7, len(polys))):
        n, d = p[2], p[0][0] @ p[2]
        cut = f = 0
        for q in polys:
            s = q[0] @ n - d
            up, down = (s > 1e-4).any(), (s < -1e-4).any()
            cut += up and down
            f += up
        score = cut * 4 + abs(2 * f - len(polys))
        if best is None or score < best[0]:
            best = score, n, d
    node = Node()
    node.n, node.d, node.here = best[1], best[2], []
    front, back = [], []
    for q in polys:
        on, up, down = split(q, node.n, node.d)
        if on:
            node.here.append(on)
        if up:
            front.append(up)
        if down:
            back.append(down)
    node.front, node.back = bsp(front, rnd), bsp(back, rnd)
    return node


def order(node, eye, out):
    """Far to near, without recursion limits mattering much."""
    if node is None:
        return
    near, far = (node.front, node.back) if eye @ node.n > node.d else (node.back, node.front)
    order(far, eye, out)
    out.extend(node.here)
    order(near, eye, out)


@lru_cache(None)
def tree(pose='stand'):
    polys = [(v, list(nb), n, m, p) for n, v, m, nb, p in robot(pose)]
    return bsp(polys, random.Random(7))


def view(yaw, pitch=8, dist=70, scale=34, centre=(0, 10, 0), light=(-0.55, 0.62, 0.56), pose='stand', tones=(0.48, -0.02)):
    """Visible pieces from far to near: [(material, tone 0 light .. 2 shade, [(x, y)], [edge?])]."""
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QColor, QImage, QPainter, QPolygonF
    ya, pi = math.radians(yaw), math.radians(pitch)
    right = np.array([math.cos(ya), 0, -math.sin(ya)])
    ahead = -np.array([math.sin(ya) * math.cos(pi), math.sin(pi), math.cos(ya) * math.cos(pi)])
    up = np.cross(right, ahead)
    c = np.array(centre, float)
    eye = c - ahead * dist
    L = np.array(light, float)
    L = (right * L[0] + up * L[1] - ahead * L[2]) / np.linalg.norm(L)
    polys = []
    order(tree(pose), eye, polys)
    out = []
    for v, e, n, m, p in polys:
        if (eye - v[0]) @ n <= 1e-6:
            continue
        r = v - eye
        z = r @ ahead
        xy = [(scale * dist / zz * (q @ right), -scale * dist / zz * (q @ up)) for q, zz in zip(r, z)]
        t = n @ L
        ink = [o is not None and (o @ n < 0.93 or (eye - v[0]) @ o <= 1e-6) for o in e]
        out.append((m, 0 if t > tones[0] else 1 if t > tones[1] else 2, xy, ink, p))
    # drop what is completely covered
    W = H = 900
    img = QImage(W, H, QImage.Format.Format_RGB32)
    img.fill(0)
    q = QPainter(img)
    k = 800 / (scale * 24)
    for i, (_, _, xy, _, _) in enumerate(out):
        col = QColor((i + 1) >> 8, (i + 1) & 255, 0)
        q.setBrush(col)
        q.setPen(col)
        q.drawPolygon(QPolygonF([QPointF(W / 2 + x * k, H / 2 + y * k) for x, y in xy]))
    q.end()
    a = np.frombuffer(img.constBits(), np.uint8).reshape(H, W, 4)
    ids, n = np.unique(a[..., 2].astype(int) * 256 + a[..., 1], return_counts=True)
    shown = {int(i) - 1 for i, c in zip(ids, n) if i and c > 5}
    return [p for i, p in enumerate(out) if i in shown]


def pathdata(xy, q=10, at=(0, 0)):
    """Whole numbers, relative steps: small files."""
    pts = [(round((x + at[0]) * q), round((y + at[1]) * q)) for x, y in xy]
    s = f"M{pts[0][0]} {pts[0][1]}l"
    x, y = pts[0]
    steps = []
    for a, b in pts[1:]:
        if (a, b) != (x, y):
            steps.append(f"{a - x} {b - y}")
            x, y = a, b
    return s + " ".join(steps).replace(" -", "-") + "z"


def inkdata(xy, edges, q=10, at=(0, 0)):
    pts = [(round((x + at[0]) * q), round((y + at[1]) * q)) for x, y in xy]
    s, pen = "", None
    for i, on in enumerate(edges):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        if not on or a == b:
            continue
        if pen != a:
            s += f"M{a[0]} {a[1]}"
        s += f"l{b[0] - a[0]} {b[1] - a[1]}".replace(" -", "-")
        pen = b
    return s


def drawing(pieces, at=(0, 0), q=10, cls=lambda m, t, p: f"{m}{t}", ink=lambda p: "i"):
    """One frame as SVG paths. Neighbours in the same colour share one path."""
    out, last, buf = [], None, ""
    for m, t, xy, e, p in pieces:
        for c, d in ((cls(m, t, p), pathdata(xy, q, at)), (ink(p), inkdata(xy, e, q, at))):
            if not d:
                continue
            if c != last:
                if buf:
                    out.append(f'<path class="{last}" d="{buf}"/>')
                last, buf = c, ""
            buf += d
    out.append(f'<path class="{last}" d="{buf}"/>')
    return "".join(out)


def outline(pieces, q=10, at=(0, 0)):
    """The outer contour of everything, for the heavy ink line."""
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QPainterPath, QPolygonF
    p = QPainterPath()
    p.setFillRule(Qt.FillRule.WindingFill)
    for _, _, xy, _, _ in pieces:
        area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(xy, xy[1:] + xy[:1]))
        one = QPainterPath()
        one.addPolygon(QPolygonF([QPointF(x * 4, y * 4) for x, y in (xy if area > 0 else xy[::-1])]))
        one.closeSubpath()
        p.addPath(one)
    s = ""
    for poly in p.simplified().toSubpathPolygons():
        pts = [(a.x() / 4, a.y() / 4) for a in poly]
        area = abs(sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
        if area > 12:
            s += pathdata(pts, q, at)
    return s


PAINT = {  # light, middle, shade: shade goes cool, as on painted cels
    "d": ("#4b4655", "#2f2a3a", "#1c1828"),
    "r": ("#d8362f", "#a21d2a", "#5f1230"),
    "b": ("#f6e8c9", "#cdb493", "#7f6a73"),
    "g": ("#8b8793", "#5f5a6c", "#383347"),
    "k": ("#2c2733", "#1d1925", "#120f1b"),
    "e": ("#fff1b8", "#ffc94a", "#f59a2b"),
}


def css(paint=PAINT, ink="#140d18", width=9, q=10):
    s = "".join(f".{m}{i}{{fill:{c};stroke:{c}}}" for m, cs in paint.items() for i, c in enumerate(cs))
    return f"path{{stroke-width:{q * .8:g};stroke-linejoin:round;stroke-linecap:round}}{s}.i{{fill:none;stroke:{ink};stroke-width:{width}}}"


def project(point, yaw, pitch=8, dist=70, scale=34, centre=(0, 10, 0)):
    ya, pi = math.radians(yaw), math.radians(pitch)
    right = np.array([math.cos(ya), 0, -math.sin(ya)])
    ahead = -np.array([math.sin(ya) * math.cos(pi), math.sin(pi), math.cos(ya) * math.cos(pi)])
    up = np.cross(right, ahead)
    r = np.array(point, float) - (np.array(centre, float) - ahead * dist)
    k = scale * dist / (r @ ahead)
    return k * (r @ right), -k * (r @ up)


# ---------- one drawing as a handful of shapes ----------
def flat(pieces, label, K=4, eps=1.1):
    """Keeps only what can be seen. label(material, tone, part) names a colour.
    Returns ({label: path}, {part: ink path}) with whole numbers, K units to the pixel."""
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QColor, QImage, QPainter, QPolygonF
    from paint import contours, simpler, area
    xs = [x for p in pieces for x, _ in p[2]]; ys = [y for p in pieces for _, y in p[2]]
    ox, oy = math.floor(min(xs)) - 2, math.floor(min(ys)) - 2
    W, H = int((max(xs) - ox + 3) * K), int((max(ys) - oy + 3) * K)
    img = QImage(W, H, QImage.Format.Format_RGB32); img.fill(0)
    q = QPainter(img); q.setPen(Qt.PenStyle.NoPen)
    for i, (_, _, xy, _, _) in enumerate(pieces):
        q.setBrush(QColor((i + 1) >> 8, (i + 1) & 255, 0))
        q.drawPolygon(QPolygonF([QPointF((x - ox) * K, (y - oy) * K) for x, y in xy]))
    q.end()
    a = np.frombuffer(img.constBits(), np.uint8).reshape(H, W, 4)
    ids = a[..., 2].astype(np.int32) * 256 + a[..., 1]
    names = [label(m, t, p) for m, t, _, _, p in pieces]
    order_ = sorted(set(names)); lut = np.zeros(len(pieces) + 1, int)
    for i, n in enumerate(names):
        lut[i + 1] = order_.index(n) + 1
    lab = lut[ids]
    num = lambda l: "".join(_rel([(round(x + ox * K), round(y + oy * K)) for x, y in l]))
    fills = {}
    for k, n in enumerate(order_):
        m = lab == k + 1
        if not m.any():
            continue
        r, c = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
        sub = m[r[0]:r[-1] + 1, c[0]:c[-1] + 1].astype(float)
        d = "".join(num(simpler(l, eps)) for l in contours(sub, .5, 1, (c[0] + .5, r[0] + .5)) if area(l) > K * K * 1.5)
        if d:
            fills[n] = d
    ink, done = {}, set()
    for i, (_, _, xy, e, p) in enumerate(pieces):
        for j, on in enumerate(e):
            if not on:
                continue
            A, B = np.array(xy[j]), np.array(xy[(j + 1) % len(xy)])
            key = tuple(sorted((tuple(np.round(A, 1)), tuple(np.round(B, 1)))))
            if key in done:
                continue
            done.add(key)
            n = max(2, int(np.hypot(*(B - A)) / .8) + 1)
            t = np.linspace(0, 1, n)
            px = np.clip(((A[0] + (B[0] - A[0]) * t) - ox) * K, 3, W - 4).astype(int); py = np.clip(((A[1] + (B[1] - A[1]) * t) - oy) * K, 3, H - 4).astype(int)
            seen = np.zeros(n, bool)
            for dx, dy in ((0, 0), (2, 0), (-2, 0), (0, 2), (0, -2), (3, 3), (-3, 3), (3, -3), (-3, -3)):
                seen |= ids[py + dy, px + dx] == i + 1
            run = None
            for u in range(n + 1):
                if u < n and seen[u]:
                    run = u if run is None else run
                elif run is not None:
                    if u - 1 > run:
                        s, f = A + (B - A) * t[run], A + (B - A) * t[u - 1]
                        ink.setdefault(p, []).append(((round(s[0] * K), round(s[1] * K)), (round(f[0] * K), round(f[1] * K))))
                    run = None
    return fills, {p: _chain(s) for p, s in ink.items()}


def _rel(pts):
    yield f"M{pts[0][0]} {pts[0][1]}l"
    x, y = pts[0]
    yield " ".join(f"{a - u} {b - v}" for (u, v), (a, b) in zip(pts, pts[1:]) if (a, b) != (u, v)).replace(" -", "-") + "z"


def _chain(segs):
    """Join lines end to end so the pen lifts as rarely as possible."""
    at = {}
    for i, (a, b) in enumerate(segs):
        at.setdefault(a, []).append(i); at.setdefault(b, []).append(i)
    used, out = [False] * len(segs), ""
    for i, (a, b) in enumerate(segs):
        if used[i]:
            continue
        used[i] = True; out += f"M{a[0]} {a[1]}l{b[0]-a[0]} {b[1]-a[1]}"; pen = b
        while True:
            j = next((j for j in at.get(pen, ()) if not used[j]), None)
            if j is None:
                break
            used[j] = True; nxt = segs[j][1] if segs[j][0] == pen else segs[j][0]
            out += f" {nxt[0]-pen[0]} {nxt[1]-pen[1]}"; pen = nxt
    return out.replace(" -", "-")
