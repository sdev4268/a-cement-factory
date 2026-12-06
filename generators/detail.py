"""Process-engineering detail: routed ducts and pipes, pipe racks, bag filters, fans, bucket elevators,
roof monitors, hooded conveyors, rail viaduct. Sizes come from notes/engineering_basis.md.

Route features are WORLD coordinates (plant_layout.json -> "routes"). Unit generators are local.
"""
import math
from mathutils import Vector
from .core import MB


# ------------------------------------------------------------------ routed ducts / pipes (WORLD)
def _bend_pts(a, b, c, rb, n=6):
    """Replace corner b with a quadratic arc of radius ~rb between segments a-b and b-c."""
    ab, cb = (a - b), (c - b)
    la, lc = ab.length, cb.length
    if la < 1e-3 or lc < 1e-3:
        return [b]
    t = min(rb, la * 0.45, lc * 0.45)
    p0, p2 = b + ab.normalized() * t, b + cb.normalized() * t
    return [p0 * (1 - s) ** 2 + b * 2 * s * (1 - s) + p2 * s * s for s in (i / n for i in range(n + 1))]


def route_polyline(pts, rb):
    P = [Vector(p) for p in pts]
    if len(P) < 3:
        return P
    out = [P[0]]
    for i in range(1, len(P) - 1):
        out += _bend_pts(P[i - 1], P[i], P[i + 1], rb)
    out.append(P[-1])
    return out


def duct(mb, pts, dia, mat="steel_light", rings=True, supports=True, seg=18):
    r = dia / 2
    P = route_polyline(pts, rb=dia * 1.5)
    for a, b in zip(P, P[1:]):
        mb.cyl(a, b, r, mat, seg=seg, caps=False)
    for p in P[1:-1]:                                   # fill elbow gaps
        mb.cyl(p - Vector((0, 0, 0.001)), p + Vector((0, 0, 0.001)), r * 1.01, mat, seg=seg, caps=False)
    for end in (P[0], P[-1]):
        mb.vcyl(end.x, end.y, end.z - 0.01, end.z + 0.01, r, mat, seg=seg)
    if rings:                                           # stiffener / expansion rings every ~6 m
        for a, b in zip(P, P[1:]):
            L = (b - a).length
            for k in range(1, int(L / 6)):
                c = a + (b - a) * (k / int(L / 6))
                d = (b - a).normalized() * 0.18
                mb.cyl(c - d, c + d, r * 1.07, "steel", seg=seg)
    if supports:                                        # steel bents under near-horizontal runs
        for a, b in zip(P, P[1:]):
            v = b - a
            L = math.hypot(v.x, v.y)
            if L < 4 or abs(v.z) > L * 0.6:
                continue
            side = Vector((-v.y, v.x, 0)).normalized()
            for k in range(1, int(L / 12) + 1):
                c = a + v * (k / (int(L / 12) + 1))
                zb = c.z - r - 0.3
                if zb < 2.5:
                    continue
                for s in (-1, 1):
                    f = c + side * (s * (r + 0.6))
                    mb.box((f.x, f.y, zb / 2), (0.5, 0.5, zb), "steel")
                mb.beam(c + side * -(r + 0.9) - Vector((0, 0, r + 0.3)), c + side * (r + 0.9) - Vector((0, 0, r + 0.3)), 0.5, "steel")


def pipe(mb, pts, dia, mat="steel"):
    P = route_polyline(pts, rb=max(0.5, dia * 3))
    for a, b in zip(P, P[1:]):
        mb.cyl(a, b, dia / 2, mat, seg=8, caps=False)


def pipe_rack(mb, pts, height=6.0, width=4.0, pipes=(0.6, 0.3, 0.2, 0.15), tray=True, spacing=6.0):
    P = [Vector((p[0], p[1], 0)) for p in pts]
    for a, b in zip(P, P[1:]):
        v = b - a
        L = v.length
        u = v.normalized()
        side = Vector((-u.y, u.x, 0))
        n = max(1, int(L / spacing))
        for k in range(n + 1):
            c = a + v * (k / n)
            for s in (-1, 1):
                f = c + side * (s * width / 2)
                mb.box((f.x, f.y, (height + 2.2) / 2), (0.35, 0.35, height + 2.2), "steel")
            for z in (height, height + 2.2):
                mb.beam((c - side * (width / 2)).to_tuple()[:2] + (z,), (c + side * (width / 2)).to_tuple()[:2] + (z,), 0.3, "steel")
        for s in (-1, 1):
            for z in (height, height + 2.2):
                mb.beam((a.x + side.x * s * width / 2, a.y + side.y * s * width / 2, z),
                        (b.x + side.x * s * width / 2, b.y + side.y * s * width / 2, z), 0.22, "steel")
        x = -width / 2 + 0.4
        for d in pipes:                                 # pipes on tier 1
            o = side * (x + d / 2)
            mb.cyl(Vector((a.x, a.y, height + 0.15 + d / 2)) + o, Vector((b.x, b.y, height + 0.15 + d / 2)) + o,
                   d / 2, "steel_light" if d > 0.4 else "steel", seg=10, caps=False)
            x += d + 0.35
        if tray:                                        # cable tray on tier 2
            o = side * (width / 2 - 0.6)
            mb.beam(Vector((a.x, a.y, height + 2.4)) + o, Vector((b.x, b.y, height + 2.4)) + o, 0.6, "steel_light", h=0.15)


def build_routes(routes):
    mb = MB()
    for rt in routes:
        k = rt["kind"]
        if k == "duct":
            duct(mb, rt["pts_m"], rt["dia_m"], rt.get("mat", "steel_light"), supports=rt.get("supports", True))
        elif k == "pipe":
            pipe(mb, rt["pts_m"], rt["dia_m"], rt.get("mat", "steel"))
        elif k == "pipe_rack":
            pipe_rack(mb, rt["pts_m"], rt.get("height_m", 6), rt.get("width_m", 4), rt.get("pipes", (0.6, 0.3, 0.2, 0.15)))
    return mb


# ------------------------------------------------------------------ local unit generators
def make_bag_filter(l=22, w=12, h=22, hoppers=None, headers=True, inlet=True):
    """Pulse-jet baghouse: casing on a steel frame, row(s) of pyramid hoppers, roof pulse headers, stair."""
    m = MB()
    zh = h * 0.38                       # hopper top
    m.box((0, 0, zh + (h - zh) / 2), (l, w, h - zh), "cladding")
    m.box((0, 0, h + 0.15), (l + 0.6, w + 0.6, 0.3), "roof")
    nx = hoppers or max(2, int(l / 5))
    ny = 2 if w > 9 else 1
    hl, hw = l / nx, w / ny
    for i in range(nx):
        for j in range(ny):
            x, y = -l / 2 + hl * (i + .5), -w / 2 + hw * (j + .5)
            m.cyl((x, y, zh - min(hl, hw) * 0.9), (x, y, zh), 0.35, "steel", r1=min(hl, hw) * 0.7, seg=4)
            m.vcyl(x, y, 1.0, zh - min(hl, hw) * 0.9, 0.18, "steel", seg=6)      # rotary valve / discharge
    m.beam((-l / 2, -w / 2 - 0.4, 1.2), (l / 2, -w / 2 - 0.4, 1.2), 0.5, "steel_dark", h=0.5)   # dust screw
    for x in (-l / 2, l / 2):
        for y in (-w / 2, w / 2):
            m.box((x, y, zh / 2), (0.6, 0.6, zh), "steel")
    if headers:                                          # rust-coloured pulse headers (c12 roof)
        for j in range(int(w / 2.2)):
            y = -w / 2 + 1.1 + j * 2.2
            m.beam((-l / 2 + 1, y, h + 0.6), (l / 2 - 1, y, h + 0.6), 0.35, "rust")
        for i in range(int(l / 6)):
            m.box((-l / 2 + 3 + i * 6, 0, h + 1.2), (1.2, w * 0.9, 0.5), "rust")
    if inlet:
        m.box((-l / 2 - 1.5, 0, zh + (h - zh) * 0.5), (3, w * 0.7, (h - zh) * 0.7), "steel_light")
    m.frame_lattice(3.5, 3.5, h, 2, 2, int(h / 4), "steel", col=0.25, beam=0.2, brace=0.12, x0=l / 2 + 2, y0=w / 2 - 2)
    return m


def make_fan(l=7, w=4, h=7):
    """Centrifugal fan: scroll casing (horizontal axis), motor, outlet stub, concrete plinth."""
    m = MB()
    m.box((0, 0, 0.4), (l + 1, w + 1, 0.8), "concrete")
    r = h * 0.42
    m.cyl((-w * 0.25, -w / 2, 0.8 + r), (-w * 0.25, w / 2, 0.8 + r), r, "steel_light", seg=20)
    m.box((-w * 0.25 + r * 0.5, 0, 0.8 + r * 1.6), (r, w * 0.9, r * 1.2), "steel_light")         # outlet
    m.box((l * 0.32, 0, 1.6), (l * 0.3, w * 0.5, 1.6), "blue_frame")                             # motor
    m.cyl((l * 0.05, 0, 1.6), (l * 0.17, 0, 1.6), 0.25, "steel_dark", seg=8)
    return m


def make_elevator(l=2.6, w=1.6, h=100):
    """Bucket elevator casing with head house and platforms."""
    m = MB()
    m.box((0, 0, h / 2), (l, w, h), "steel_light")
    m.box((0, 0, h + 2), (l + 2.5, w + 2.5, 4), "cladding")
    for z in range(12, int(h), 12):
        m.box((0, w / 2 + 0.8, z), (l + 1.5, 1.6, 0.2), "steel")
    return m


def roof_monitors(m, l, w, h, n=2):
    """Long ridge ventilators on mill halls (c12, c14)."""
    for i in range(n):
        y = -w / 2 + w * (i + 1) / (n + 1)
        m.box((0, y, h + 1.3), (l * 0.78, 3.2, 1.8), "roof")
        m.box((0, y, h + 0.7), (l * 0.8, 3.8, 0.4), "steel")
        for s in (-1, 1):
            m.box((0, y + s * 1.7, h + 1.3), (l * 0.76, 0.1, 1.4), "glass")


def hooded_conveyor(m, p0, p1, belt=1.2, bent_spacing=18.0):
    """Open stringer conveyor with semicircular corrugated hoods and a side walkway (c5, c9, c10)."""
    p0, p1 = Vector(p0), Vector(p1)
    v = p1 - p0
    L = v.length
    u = v.normalized()
    side = Vector((-u.y, u.x, 0)).normalized() if math.hypot(u.x, u.y) > 1e-3 else Vector((1, 0, 0))
    w = belt + 0.8
    for s in (-1, 1):                                  # stringers
        m.beam(p0 + side * (s * w / 2), p1 + side * (s * w / 2), 0.3, "steel", h=0.6)
    m.beam(p0 + side * (w / 2 + 0.6) - Vector((0, 0, 0.2)), p1 + side * (w / 2 + 0.6) - Vector((0, 0, 0.2)), 1.0, "steel", h=0.08)
    m.beam(p0 + side * (w / 2 + 1.1) + Vector((0, 0, 0.8)), p1 + side * (w / 2 + 1.1) + Vector((0, 0, 0.8)), 0.06, "yellow")
    nh = int(L / 1.6)
    for k in range(nh):                                 # hood segments, small gaps read as corrugation
        a = p0 + v * (k / nh) + Vector((0, 0, 0.3))
        b = p0 + v * ((k + 0.86) / nh) + Vector((0, 0, 0.3))
        _half_cyl(m, a, b, side, w / 2 + 0.05)
    n = max(1, int(L / bent_spacing))
    for i in range(n + 1):
        c = p0 + v * (i / n)
        if c.z < 2:
            continue
        for s in (-1, 1):
            f = c + side * (s * (w / 2 + 0.3))
            m.box((f.x, f.y, c.z / 2), (0.35, 0.35, c.z), "steel")
        for z in range(4, int(c.z), 5):
            m.beam((c.x - side.x * (w / 2 + .3), c.y - side.y * (w / 2 + .3), z),
                   (c.x + side.x * (w / 2 + .3), c.y + side.y * (w / 2 + .3), z), 0.18, "steel")


def _half_cyl(m, a, b, side, r, seg=8):
    pts, faces = [], []
    for p in (a, b):
        for i in range(seg + 1):
            t = math.pi * i / seg
            q = p + side * (r * math.cos(t)) + Vector((0, 0, r * math.sin(t)))
            pts.append(tuple(q))
    for i in range(seg):
        faces.append((i, i + 1, seg + 2 + i, seg + 1 + i))
    m.poly(pts, faces, "roof")


def rail_viaduct(m, p0, p1, pier_spacing=22.0):
    """Steel truss deck carrying a track on concrete piers (c7)."""
    p0, p1 = Vector(p0), Vector(p1)
    v = p1 - p0
    u = v.normalized()
    side = Vector((-u.y, u.x, 0)).normalized()
    for s in (-1, 1):
        for z in (0, 3.0):
            m.beam(p0 + side * (s * 2.4) + Vector((0, 0, z - 3)), p1 + side * (s * 2.4) + Vector((0, 0, z - 3)), 0.4, "steel_dark")
    L = v.length
    n = int(L / 4)
    for k in range(n + 1):                              # Warren web + cross ties
        a = p0 + v * (k / n)
        for s in (-1, 1):
            o = side * (s * 2.4)
            nxt = p0 + v * (min(n, k + 1) / n)
            m.beam(a + o - Vector((0, 0, 3)), nxt + o, 0.22, "steel_dark")
        m.beam(a - side * 2.4, a + side * 2.4, 0.25, "trunk")
    for s in (-1, 1):                                   # rails
        m.beam(p0 + side * (s * 0.72) + Vector((0, 0, 0.2)), p1 + side * (s * 0.72) + Vector((0, 0, 0.2)), 0.08, "steel")
    np_ = max(1, int(L / pier_spacing))
    for i in range(np_ + 1):
        c = p0 + v * (i / np_)
        zt = c.z - 3.2
        if zt < 1:
            continue
        m.box((c.x, c.y, zt / 2), (2.2, 5.5, zt), "concrete")
        m.box((c.x, c.y, zt - 0.5), (3.0, 6.5, 1.0), "concrete")


def stack_galleries(m, h, base_d, top_d, fracs=(0.35, 0.95)):
    """Extra platform galleries and a caged ladder on the main stack (c11, c13)."""
    for f in fracs:
        rr = base_d / 2 - (base_d - top_d) / 2 * f
        m.ring(0, 0, h * f, rr, 1.6, "steel", seg=32)
        for k in range(16):
            a = 2 * math.pi * k / 16
            m.box(((rr + 1.5) * math.cos(a), (rr + 1.5) * math.sin(a), h * f + 0.6), (0.08, 0.08, 1.1), "steel")
    m.box((base_d / 2 + 0.3, 0, h * 0.5), (0.5, 0.8, h * 0.95), "steel")
