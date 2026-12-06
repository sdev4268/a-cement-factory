"""Terrain: ground grid (with holes for lakes/pits), quarry benches, lakes, roads, canal,
paved areas, plant dust pad, pine-scrub scatter. All WORLD coordinates."""
import math
import bpy
from mathutils import Vector
from .core import MB, rng, material


def _rect(c, dims, rot):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    l, w = dims[0] / 2, dims[1] / 2
    return [(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) for x, y in ((-l, -w), (l, -w), (l, w), (-l, w))]


def _in_rect(p, c, dims, rot, pad=0.0):
    a = math.radians(-rot)
    dx, dy = p[0] - c[0], p[1] - c[1]
    x, y = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return abs(x) <= dims[0] / 2 + pad and abs(y) <= dims[1] / 2 + pad


def _in_ellipse(p, c, radii, rot, pad=0.0):
    a = math.radians(-rot)
    dx, dy = p[0] - c[0], p[1] - c[1]
    x, y = dx * math.cos(a) - dy * math.sin(a), dx * math.sin(a) + dy * math.cos(a)
    return (x / (radii[0] + pad)) ** 2 + (y / (radii[1] + pad)) ** 2 <= 1.0


def _dist_poly(p, path):
    best = 1e9
    for a, b in zip(path, path[1:]):
        ax, ay, bx, by = *a, *b
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy + 1e-9)))
        best = min(best, math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy))
    return best


def _hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _in_poly(p, poly):
    x, y, inside = p[0], p[1], False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi:
            inside = not inside
        j = i
    return inside


def _strip(m, path, width, z, mat):
    """Flat ribbon along a polyline."""
    pts, faces = [], []
    for i, p in enumerate(path):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, len(path) - 1)]
        d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        n = Vector((-d.y, d.x, 0)) * (width / 2)
        pts += [(p[0] - n.x, p[1] - n.y, z), (p[0] + n.x, p[1] + n.y, z)]
        if i:
            k = 2 * i
            faces.append((k - 2, k - 1, k + 1, k))
    m.poly(pts, faces, mat)


def _loft(m, loops, mat, cap_last=True):
    """Connect equal-length closed loops [(x,y,z),...] with quads; cap the last."""
    o = len(m.v)
    n = len(loops[0])
    pts = [p for loop in loops for p in loop]
    faces = []
    for k in range(len(loops) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    if cap_last:
        faces.append(tuple((len(loops) - 1) * n + i for i in range(n)))
    m.poly(pts, faces, mat)


def _ellipse_loop(c, radii, rot, z, pad=0.0, seg=48):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    out = []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        x, y = (radii[0] + pad) * math.cos(t), (radii[1] + pad) * math.sin(t)
        out.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, z))
    return out


def _lumpy(mb, c, rx, rz, mat, r, seg=9, rings=6, jit=0.28):
    """Irregular foliage clump: squashed sphere with random radial jitter."""
    pts, faces = [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg):
            ph = 2 * math.pi * j / seg + (0.3 * i)
            k = 1 + r.uniform(-jit, jit) if 0 < i < rings else 1
            pts.append((c[0] + rx * k * math.sin(th) * math.cos(ph), c[1] + rx * k * math.sin(th) * math.sin(ph),
                        c[2] + rz * k * math.cos(th)))
    for i in range(rings):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    mb.poly(pts, faces, mat)


def _tree_proto(kind, r):
    mb = MB()
    if kind == "pine":          # slash/longleaf pine: tall clear trunk, open crown at the top
        h = r.uniform(14, 20)
        mb.cyl((0, 0, 0), (r.uniform(-.4, .4), r.uniform(-.4, .4), h), 0.28, "trunk", r1=0.12, seg=6)
        for _ in range(r.randint(5, 8)):
            a, d = r.uniform(0, 6.28), r.uniform(0.5, 2.6)
            z = h * r.uniform(0.66, 0.97)
            c = (d * math.cos(a), d * math.sin(a), z)
            mb.beam((0, 0, z - 1.0), c, 0.15, "trunk")
            _lumpy(mb, c, r.uniform(1.4, 2.4), r.uniform(0.8, 1.3), "tree_pine", r)
    elif kind == "oak":         # live oak: short trunk, broad spreading crown
        h = r.uniform(6, 9)
        mb.cyl((0, 0, 0), (0, 0, h * 0.45), 0.45, "trunk", r1=0.32, seg=7)
        for _ in range(r.randint(7, 11)):
            a, d = r.uniform(0, 6.28), r.uniform(0, 4.5)
            c = (d * math.cos(a), d * math.sin(a), h * r.uniform(0.55, 0.95))
            mb.beam((0, 0, h * 0.4), c, 0.25, "trunk")
            _lumpy(mb, c, r.uniform(2.2, 3.6), r.uniform(1.4, 2.2), "tree_oak", r)
    else:                       # saw palmetto / scrub clump
        for _ in range(r.randint(4, 7)):
            a, d = r.uniform(0, 6.28), r.uniform(0, 1.8)
            _lumpy(mb, (d * math.cos(a), d * math.sin(a), r.uniform(0.6, 1.2)), r.uniform(1.0, 1.8),
                   r.uniform(0.5, 0.9), "tree_oak", r, seg=7, rings=4, jit=0.4)
    return mb


def build_terrain(T, units, coll, cell=10.0, tree_count=5500):
    x0, y0, x1, y1 = T["ground_extent_m"]
    lakes, pits = T.get("lakes", []), T.get("quarry_pits", [])

    # ---------------- plant dust pad: hull of the process core + separate pads for outliers
    # driven by T["pad"]: margin_m, hull_exclude (ids kept out of the hull), skip (no pad at all)
    P = T.get("pad", {})
    margin = P.get("margin_m", 18)
    excl, skip = set(P.get("hull_exclude", [])), set(P.get("skip", []))
    core, unit_pads = [], []
    for u in units:
        if u["id"] in skip or u["type"] == "rail":
            continue
        if u["type"] == "conveyor" or "p0_m" in u:
            if u["type"] == "kiln":
                core += [tuple(u["p0_m"][:2]), tuple(u["p1_m"][:2])]
            continue
        if u["id"] in excl:
            d = [u["dims_m"][0] + 2 * P.get("unit_margin_m", 8), u["dims_m"][1] + 2 * P.get("unit_margin_m", 8)]
            if u["type"] in ("silo", "stack"):
                d = [d[0], d[0]]
            unit_pads.append(_rect(u["position_m"], d, u["rotation_deg"]))
            continue
        core += _rect(u["position_m"], u["dims_m"], u["rotation_deg"])
    hull = _hull(core)
    cx = sum(p[0] for p in hull) / len(hull)
    cy = sum(p[1] for p in hull) / len(hull)
    pad_hull = []
    for p in hull:
        d = Vector((p[0] - cx, p[1] - cy, 0))
        q = Vector((p[0], p[1], 0)) + d.normalized() * margin
        pad_hull.append((q.x, q.y))

    # ---------------- ground grid
    m = MB()
    nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
    vid = {}
    def V(i, j):
        if (i, j) not in vid:
            vid[(i, j)] = len(m.v)
            m.v.append((x0 + i * cell, y0 + j * cell, 0.0))
        return vid[(i, j)]
    gi, si = m._mi("grass"), m._mi("ground")
    for i in range(nx):
        for j in range(ny):
            c = (x0 + (i + 0.5) * cell, y0 + (j + 0.5) * cell)
            if any(_in_ellipse(c, lk["center_m"], lk["radii_m"], lk["rotation_deg"], pad=cell * 0.75) for lk in lakes):
                continue
            if any(_in_rect(c, q["center_m"], q["dims_m"], q["rotation_deg"], pad=cell * 0.75) for q in pits):
                continue
            m.f.append((V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)))
            n = math.sin(c[0] * 0.011) + math.sin(c[1] * 0.013 + 1.7) + 0.6 * math.sin((c[0] + c[1]) * 0.03)
            m.fm.append(si if n > 1.1 else gi)

    # outer skirt so the horizon never shows the grid edge
    S = 4000
    m.poly([(x0 - S, y0 - S, -0.05), (x1 + S, y0 - S, -0.05), (x1 + S, y1 + S, -0.05), (x0 - S, y1 + S, -0.05),
            (x0, y0, -0.05), (x1, y0, -0.05), (x1, y1, -0.05), (x0, y1, -0.05)],
           [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], "grass")

    # ---------------- plant pad, paved areas, roads, canal
    pad_pts = [(p[0], p[1], 0.03) for p in pad_hull]
    m.poly(pad_pts, [tuple(range(len(pad_pts)))], "dust")
    for up in unit_pads:
        m.poly([(p[0], p[1], 0.025) for p in up], [(0, 1, 2, 3)], "dust")
    for gp in T.get("grass_pockets", []):
        pts = gp["poly_m"]
        m.poly([(p[0], p[1], 0.045) for p in pts], [tuple(range(len(pts)))], "grass")
    for pa in T.get("paved_areas", []):
        r = _rect(pa["center_m"], pa["dims_m"], pa["rotation_deg"])
        mat = {"coal": "coal", "limestone_dust": "dust"}.get(pa.get("material"), "asphalt")
        m.poly([(p[0], p[1], 0.06) for p in r], [(0, 1, 2, 3)], mat)
        if pa.get("material") == "coal":
            rr = rng(pa["id"])
            for _ in range(4):
                px = pa["center_m"][0] + rr.uniform(-pa["dims_m"][0] / 3, pa["dims_m"][0] / 3)
                py = pa["center_m"][1] + rr.uniform(-pa["dims_m"][1] / 3, pa["dims_m"][1] / 3)
                m.vcyl(px, py, 0, rr.uniform(5, 9), rr.uniform(9, 15), "coal", r1=0.8, seg=16)
    for rd in T.get("roads", []):
        _strip(m, rd["path_m"], rd["width_m"] + 6, 0.04, "dust")
        _strip(m, rd["path_m"], rd["width_m"], 0.08, "asphalt")
    for wc in T.get("water_channels", []):
        _strip(m, wc["path_m"], wc["width_m"] + 8, 0.035, "ground")
        _strip(m, wc["path_m"], wc["width_m"], 0.07, "water")

    # ---------------- lakes: limestone bank ring + water surface
    for lk in lakes:
        c, rad, rot = lk["center_m"], lk["radii_m"], lk["rotation_deg"]
        _loft(m, [_ellipse_loop(c, rad, rot, 0.05, pad=cell * 1.8),
                  _ellipse_loop(c, rad, rot, 0.0, pad=4),
                  _ellipse_loop(c, rad, rot, -4.0, pad=0)], "limestone", cap_last=False)
        _loft(m, [_ellipse_loop(c, rad, rot, -2.5, pad=1)], "water", cap_last=True)

    # ---------------- quarry pits: terraced benches
    for q in pits:
        d0 = q["dims_m"]
        nb = max(2, int(q.get("depth_m", 12) / 4))
        loops = []
        def rl(extra, z):
            return [(p[0], p[1], z) for p in _rect(q["center_m"], [d0[0] + extra, d0[1] + extra], q["rotation_deg"])]
        loops.append(rl(cell * 3.0, 0.05))
        for k in range(nb + 1):
            inset = -k * min(d0) * 0.12
            loops.append(rl(inset, -4.0 * k + (0 if k == 0 else 0)))
            if k < nb:
                loops.append(rl(inset, -4.0 * (k + 1)))
        _loft(m, loops, "limestone", cap_last=True)
        cc = q["center_m"]
        m.vcyl(cc[0], cc[1], -4.0 * nb - 0.5, -4.0 * nb + 0.1, min(d0) * 0.15, "water", seg=24)

    ground = m.to_object("terrain_ground", coll)

    # ---------------- tree scatter: Florida species, several variants each, linked duplicates
    tcoll = bpy.data.collections.new("trees")
    coll.children.link(tcoll)
    protos = {"pine": [], "oak": [], "shrub": []}
    for kind in protos:
        for v in range(3):
            mb = _tree_proto(kind, rng(f"{kind}{v}"))
            ob = mb.to_object(f"tree_proto_{kind}{v}", tcoll)
            protos[kind].append(ob.data)
            bpy.data.objects.remove(ob)
    r = rng("trees")
    roads = [rd["path_m"] for rd in T.get("roads", [])]
    canals = [wc["path_m"] for wc in T.get("water_channels", [])]
    big_pad = []
    for p in hull:
        d = Vector((p[0] - cx, p[1] - cy, 0))
        q = Vector((p[0], p[1], 0)) + d.normalized() * (margin + 20)
        big_pad.append((q.x, q.y))
    placed = 0
    clusters = [(r.uniform(x0, x1), r.uniform(y0, y1)) for _ in range(140)]
    tries = 0
    while placed < tree_count and tries < tree_count * 12:
        tries += 1
        cxk, cyk = clusters[r.randrange(len(clusters))]
        p = (cxk + r.gauss(0, 70), cyk + r.gauss(0, 70))
        if not (x0 + 10 < p[0] < x1 - 10 and y0 + 10 < p[1] < y1 - 10):
            continue
        if _in_poly(p, big_pad):
            continue
        if any(_in_poly(p, up) for up in unit_pads):
            continue
        if any(_dist_poly(p, rd) < 22 for rd in roads) or any(_dist_poly(p, cn) < 12 for cn in canals):
            continue
        if any(_in_ellipse(p, lk["center_m"], lk["radii_m"], lk["rotation_deg"], pad=cell * 2) for lk in lakes):
            continue
        if any(_in_rect(p, q["center_m"], q["dims_m"], q["rotation_deg"], pad=cell * 3.5) for q in pits):
            continue
        if any(_in_rect(p, pa["center_m"], pa["dims_m"], pa["rotation_deg"], pad=5) for pa in T.get("paved_areas", [])):
            continue
        k = r.random()
        kind = "pine" if k < 0.45 else "oak" if k < 0.78 else "shrub"
        data = protos[kind][r.randrange(3)]
        ob = bpy.data.objects.new("tree", data)
        s = r.uniform(0.7, 1.3)
        ob.location = (p[0], p[1], 0)
        ob.scale = (s, s, s * r.uniform(0.85, 1.2))
        ob.rotation_euler = (0, 0, r.uniform(0, 6.283))
        tcoll.objects.link(ob)
        placed += 1
    return ground, placed
