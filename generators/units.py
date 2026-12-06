"""Parametric generators, one per unit type. All return an MB in LOCAL coordinates
(origin at footprint centre, ground z=0, local +x = length) unless noted as WORLD."""
import math
from mathutils import Vector
from .core import MB, rng


# ------------------------------------------------------------------ preheater
def make_preheater(stages=5, height=110.0, width=30.0, depth=26.0, strings=1, calciner=False, seed="ph"):
    """Multi-stage cyclone preheater: steel lattice tower, stacked cyclones per string,
    riser ducts, optional calciner, exhaust downcomer running down the side."""
    m = MB()
    r = rng(seed)
    frame_h = height * 0.86
    levels = stages + 2
    xs, ys, zs = m.frame_lattice(width, depth, frame_h, 4, 3, levels, "steel", col=0.9, beam=0.55, brace=0.35)
    # floor grating on alternate levels + partial cladding bands
    for k, z in enumerate(zs[1:], 1):
        m.box((0, 0, z + 0.2), (width - 1, depth - 1, 0.25), "steel_dark")
        if k % 3 == 1:
            m.box((0, -depth / 2 - 0.2, z - 3.0), (width, 0.25, 4.5), "cladding")
    # lower concrete core (kiln inlet / smoke chamber)
    m.box((width * 0.25, 0, 7), (width * 0.45, depth * 0.6, 14), "concrete")

    # cyclones: per string a column of stages, alternating x position
    n = strings
    dcy = min(depth / (n + 0.6), width * 0.42)
    lev = [zs[1 + k] for k in range(stages)]   # stage k sits on level k
    for s in range(n):
        y = -depth / 2 + depth * (s + 0.5) / n
        prev = None
        for k in range(stages):
            top = k == stages - 1
            z = lev[k] + 2
            xs_here = [-width * 0.18, width * 0.18] if top else [(-1) ** k * width * 0.2]
            dk = dcy * (0.72 if top else 0.95)
            for x in xs_here:
                body = dk * 1.1
                m.vcyl(x, y, z, z + body, dk / 2, "steel_light", seg=20)
                m.cone_down(x, y, z, z - dk * 1.3, dk / 2, "steel_light", seg=20, r_tip=dk * 0.12)
                m.vcyl(x, y, z + body, z + body + dk * 0.35, dk * 0.22, "steel_light", seg=12)
                if prev is not None:
                    px, pz = prev
                    m.cyl((px, y, pz), (x, y, z + body * 0.85), dk * 0.17, "steel_light", seg=12)
            prev = (xs_here[0], z + dk * 1.1 + dk * 0.35)
        # riser from kiln inlet up to stage-2 level
        m.cyl((width * 0.3, y, 14), (width * 0.3, y, lev[1] + 2), dcy * 0.22, "steel_light", seg=14)
    # calciner: tall vessel on the +x face, rust coloured top (matches rust riser seen in v2/v6)
    if calciner:
        cx = width / 2 + 3.0
        top = height * 0.62
        m.vcyl(cx, 0, 12, top * 0.85, dcy * 0.45, "steel_light", seg=20)
        m.vcyl(cx, 0, top * 0.85, top, dcy * 0.45, "rust", seg=20)
        m.cyl((cx, 0, top), (width * 0.18, 0, lev[-2] + 3), dcy * 0.25, "rust", seg=14)
        m.frame_lattice(7, 7, top * 0.8, 2, 2, 6, "steel", col=0.6, beam=0.35, brace=0.25, x0=cx, y0=0)
    # exhaust downcomer from top cyclones down the -x side, then out to the raw mill / fan
    top_z = lev[-1] + dcy * 1.6
    dx = -width / 2 - 2.5
    m.cyl((-width * 0.18, 0, top_z), (dx, 0, top_z), dcy * 0.25, "steel_light", seg=14)
    m.cyl((dx, 0, top_z), (dx, 0, 9), dcy * 0.25, "steel_light", seg=14)
    m.cyl((dx, 0, 9), (dx - 14, 0, 9), dcy * 0.25, "steel_light", seg=14)
    # top roof house + mast
    m.box((0, 0, frame_h + 3), (width * 0.5, depth * 0.5, 6), "cladding")
    m.box((0, 0, frame_h + 6.3), (width * 0.52, depth * 0.52, 0.5), "roof")
    m.beam((width * 0.2, depth * 0.2, frame_h + 6), (width * 0.2, depth * 0.2, height), 0.3, "steel")
    # stair / lift tower on -y face
    m.frame_lattice(5, 5, frame_h, 2, 2, int(frame_h / 6), "steel", col=0.4, beam=0.3, brace=0.18,
                    x0=-width / 2 + 4, y0=-depth / 2 - 3)
    m.box((-width / 2 + 4, -depth / 2 - 3, frame_h + 1.5), (5.4, 5.4, 3), "cladding")
    return m


# ------------------------------------------------------------------ kiln (WORLD)
def make_kiln(p0, p1, dia=4.2, tyres=3, slope_deg=None):
    """Rotary kiln between inlet p0 and outlet p1 (x,y,z of shell axis). slope_deg overrides p1 z."""
    p0, p1 = Vector(p0), Vector(p1)
    if slope_deg is not None:
        flat = math.hypot(p1.x - p0.x, p1.y - p0.y)
        p1.z = p0.z - flat * math.tan(math.radians(slope_deg))
    m = MB()
    r = dia / 2
    m.cyl(p0, p1, r, "kiln_shell", seg=28)
    L = (p1 - p0).length
    u = (p1 - p0).normalized()
    side = Vector((-u.y, u.x, 0)).normalized()
    fr = [0.18, 0.55, 0.88][:tyres] if tyres <= 3 else [0.1 + 0.8 * i / (tyres - 1) for i in range(tyres)]
    for f in fr:
        c = p0 + u * (L * f)
        m.cyl(c - u * 0.5, c + u * 0.5, r * 1.12, "steel_dark", seg=28)
        # concrete pier with roller station
        m.box((c.x, c.y, (c.z - r) / 2), (dia + 2.5, dia + 2.5, max(c.z - r, 0.5)), "concrete", rz=math.degrees(math.atan2(u.y, u.x)))
        for s in (-1, 1):
            q = c + side * (s * r * 0.75)
            m.box((q.x, q.y, c.z - r * 0.9), (1.6, 1.2, 1.2), "steel_dark")
    g = p0 + u * (L * 0.45)
    m.cyl(g - u * 0.4, g + u * 0.4, r * 1.25, "steel_dark", seg=28)          # girth gear
    m.box((g.x + side.x * (r + 1.5), g.y + side.y * (r + 1.5), g.z - r + 1.5), (3, 3, 3), "steel")  # drive
    # firing hood at outlet, inlet seal at p0
    m.cyl(p1 - u * 0.3, p1 + u * 3.0, r * 1.35, "steel_light", seg=20)
    m.cyl(p0 - u * 2.0, p0 + u * 0.4, r * 1.3, "steel", seg=20)
    return m


# ------------------------------------------------------------------ cooler
def make_cooler(l=20, w=25, h=22, seed="cl"):
    m = MB()
    m.box((0, 0, h * 0.35), (l, w, h * 0.7), "cladding")
    m.box((0, 0, h * 0.7 + 0.25), (l + 0.6, w + 0.6, 0.5), "roof")
    m.box((-l * 0.15, 0, h * 0.85), (l * 0.5, w * 0.5, h * 0.3), "cladding")   # upper bay
    m.vcyl(l * 0.3, w * 0.3, h * 0.7, h + 6, 1.2, "steel")                      # exhaust stack
    m.box((l * 0.35, -w * 0.3, h * 0.7 + 2.5), (5, 4, 5), "steel_light")        # cooler fan/filter
    for i in range(4):                                                          # fan housings at grade
        m.box((-l / 2 - 1.5, -w / 2 + w * (i + 0.5) / 4, 2), (3, 3, 4), "steel")
    return m


# ------------------------------------------------------------------ silo
def make_silo(dia=20, h=50, cone=False, subtype=None, seed="silo"):
    m = MB()
    r = dia / 2
    if subtype in ("open_tank", "tank", "open_tank_red_rim"):
        rim = "red_truss" if subtype == "open_tank_red_rim" else "concrete"
        if subtype == "tank":
            m.vcyl(0, 0, 0, h, r, "steel_light", seg=28)
            return m
        m.vcyl(0, 0, 0, h, r, rim, seg=40, caps=False)
        m.vcyl(0, 0, 0, h, r - 0.5, rim, seg=40, caps=False)
        m.ring(0, 0, h - 0.3, r - 0.5, 0.5, rim, seg=40)
        m.vcyl(0, 0, 0, h - 0.6, r - 0.5, "water", seg=40)
        if subtype == "open_tank":
            m.beam((-r, 0, h + 0.5), (r, 0, h + 0.5), 0.8, "steel")   # clarifier bridge
        return m
    shell = "concrete_warm" if dia < 10 else "concrete"
    seg = 40 if dia > 12 else 24
    m.vcyl(0, 0, 0, h, r, shell, seg=seg)
    # weathering band near the top and a darker base
    m.vcyl(0, 0, h - 2.5, h, r + 0.05, "concrete_dark", seg=seg, caps=False)
    m.vcyl(0, 0, 0, 3, r + 0.05, "concrete_dark", seg=seg, caps=False)
    if cone:
        m.vcyl(0, 0, h, h + r * 0.45, r, "rust", r1=r * 0.25, seg=seg)
        m.vcyl(0, 0, h + r * 0.45, h + r * 0.45 + 2.5, r * 0.25, "steel", seg=12)
    else:
        m.ring(0, 0, h, r - 0.3, 0.3, "steel", seg=seg)                   # parapet/handrail line
        m.box((0, r * 0.1, h + 2.5), (dia * 0.35, dia * 0.28, 5), "cladding")  # roof house
        m.box((r * 0.45, -r * 0.35, h + 1.8), (2.2, 2.2, 3.6), "steel_light")  # bin vent filter
    # stair tower hugging the shell (big silos only)
    if dia > 15:
        a = math.radians(rng(seed).uniform(0, 360))
        x, y = (r + 2.2) * math.cos(a), (r + 2.2) * math.sin(a)
        m.frame_lattice(3.6, 3.6, h, 2, 2, int(h / 5), "steel", col=0.3, beam=0.22, brace=0.14, x0=x, y0=y)
        m.box((x, y, h + 1.5), (3.8, 3.8, 3), "cladding")
    # loading tunnel / base house
    m.box((r * 0.8, 0, 3), (dia * 0.4, dia * 0.3, 6), "concrete_dark")
    return m


# ------------------------------------------------------------------ stack
def make_stack(h=135, base_d=13, top_d=8):
    m = MB()
    m.vcyl(0, 0, 0, h * 0.96, base_d / 2, "concrete", r1=top_d / 2 + (base_d - top_d) / 2 * 0.04, seg=32)
    m.vcyl(0, 0, h * 0.96, h, top_d / 2 + 0.05, "soot", seg=32, caps=False)
    m.vcyl(0, 0, h - 0.5, h - 0.2, top_d / 2 - 0.3, "soot", seg=32)
    for f in (0.55, 0.92):
        rr = base_d / 2 - (base_d - top_d) / 2 * f
        m.ring(0, 0, h * f, rr, 1.4, "steel", seg=32)
    m.box((base_d / 2 + 1, 0, 3), (3, 5, 6), "concrete_dark")   # breeching/access house
    return m


# ------------------------------------------------------------------ sheds / halls
def make_aframe_shed(l=75, w=38, h=24, pile=True):
    """Red steel A-frame trusses over a coal pile, partial roof, tripper gallery on the ridge."""
    m = MB()
    n = max(2, int(l / 6))
    for i in range(n + 1):
        x = -l / 2 + l * i / n
        for s in (-1, 1):
            m.beam((x, s * w / 2, 0), (x, 0, h), 0.9, "red_truss", h=1.4)
            m.beam((x, s * w * 0.3, h * 0.4), (x, s * w * 0.05, h * 0.9), 0.35, "red_truss")
        m.beam((x, -w * 0.2, h * 0.6), (x, w * 0.2, h * 0.6), 0.5, "red_truss")
    for s in (-1, 1):
        for f in (0.2, 0.5, 0.8):
            y, z = s * w / 2 * (1 - f), h * f
            m.beam((-l / 2, y, z), (l / 2, y, z), 0.4, "red_truss")
    # roof sheeting on the upper part of each slope
    for s in (-1, 1):
        a = (s * w / 2 * 0.80, h * 0.20)
        pts = [(-l / 2, a[0], a[1]), (l / 2, a[0], a[1]), (l / 2, s * 0.6, h), (-l / 2, s * 0.6, h)]
        m.poly(pts + [(p[0], p[1] + s * 0.15, p[2] + 0.15) for p in pts],
               [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], "roof")
    # tripper gallery on the ridge
    m.box((0, 0, h + 1.8), (l + 6, 3.5, 3.4), "cladding")
    m.box((0, 0, h + 3.6), (l + 6.4, 4.0, 0.3), "roof")
    if pile:
        m.prism_tri((-l * 0.47, 0), (l * 0.47, 0), w * 0.55, h * 0.72, "coal")
        for s in (-1, 1):
            tip = (s * l * 0.58, 0, 0)
            e = s * l * 0.47
            m.poly([(e, -w * 0.55, 0), (e, w * 0.55, 0), (e, 0, h * 0.72), tip],
                   [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], "coal")
    return m


def make_gable_hall(l=60, w=40, h=25, eave_frac=0.6, wall="cladding", n_bays=1):
    """Closed gable-roofed hall; n_bays>1 gives a multi-gable roof across the width."""
    m = MB()
    eave = h * eave_frac
    m.box((0, 0, 2), (l, w, 4), "concrete")
    m.box((0, 0, 4 + (eave - 4) / 2), (l, w, eave - 4), wall)
    bw = w / n_bays
    for b in range(n_bays):
        yc = -w / 2 + bw * (b + 0.5)
        m.prism_tri((-l / 2 - 0.6, yc), (l / 2 + 0.6, yc), bw / 2 + 0.4, h - eave, "roof", z0=eave)
    return m


def make_building(l=20, w=15, h=12, subtype=None, seed="b"):
    r = rng(seed)
    m = MB()
    st = subtype or "plain"
    if st == "open_shed":
        n = max(2, int(l / 7))
        for i in range(n + 1):
            for s in (-1, 1):
                m.box((-l / 2 + l * i / n, s * (w / 2 - 0.3), (h - 1) / 2), (0.6, 0.6, h - 1), "steel")
        m.prism_tri((-l / 2, 0), (l / 2, 0), w / 2 + 1, 2.0, "roof", z0=h - 1)
        return m
    if st == "vertical_roller_mill":
        d = l * 0.8
        m.box((0, 0, 3), (l + 4, w + 4, 6), "concrete")
        m.vcyl(0, 0, 6, h * 0.45, d / 2, "steel_light", seg=28)
        m.vcyl(0, 0, h * 0.45, h * 0.62, d / 2, "steel_light", r1=d * 0.32, seg=28)
        m.vcyl(0, 0, h * 0.62, h * 0.72, d * 0.32, "steel_light", seg=24)
        for k in range(4):                        # four separator outlets merging into a Y
            a = math.pi / 4 + k * math.pi / 2
            p = (d * 0.25 * math.cos(a), d * 0.25 * math.sin(a), h * 0.72)
            m.cyl(p, (d * 0.1 * math.cos(a), d * 0.1 * math.sin(a), h * 0.88), d * 0.07, "steel_light", seg=12)
        m.vcyl(0, 0, h * 0.86, h, d * 0.14, "steel_light", seg=16)
        m.frame_lattice(l + 2, w + 2, h * 0.7, 3, 3, 5, "steel", col=0.5, beam=0.35, brace=0.2)
        m.box((l / 2 + 4, 0, 2.5), (5, 4, 5), "steel_dark")   # mill drive
        return m
    if st == "transfer_tower":
        m.frame_lattice(l, w, h * 0.55, 2, 2, 4, "steel", col=0.6, beam=0.4, brace=0.25)
        m.box((0, 0, h * 0.55 + h * 0.225), (l, w, h * 0.45), "cladding")
        m.box((0, 0, h + 0.25), (l + 0.6, w + 0.6, 0.5), "roof")
        return m
    if st == "crusher":
        m.box((0, 0, h * 0.3), (l, w, h * 0.6), "concrete")
        m.vcyl(0, 0, h * 0.6, h, w * 0.4, "steel_dark", r1=w * 0.55, seg=4)
        m.box((l * 0.6, 0, h * 0.4), (l * 0.4, w * 0.5, 2), "steel")
        return m
    if st == "power_plant_boiler_esp":
        # ESP casing raised on legs with hopper rows below; boiler block at one end
        esp_l = l * 0.6
        x0 = -l / 2 + esp_l / 2
        m.box((x0, 0, 9 + (h - 9) * 0.45), (esp_l, w, (h - 9) * 0.9), "cladding")
        m.box((x0, 0, h - 0.5), (esp_l + 0.5, w + 0.5, 1.0), "roof")
        nh, nw = 4, 3
        for i in range(nh):
            for j in range(nw):
                hx = x0 - esp_l / 2 + esp_l * (i + 0.5) / nh
                hy = -w / 2 + w * (j + 0.5) / nw
                m.cyl((hx, hy, 3.5), (hx, hy, 9), 0.6, "steel", r1=min(esp_l / nh, w / nw) * 0.6, seg=4)
                m.box((hx, hy, 1.75), (0.5, 0.5, 3.5), "steel")
        for xx in (-1, 1):
            for yy in (-1, 1):
                m.box((x0 + xx * esp_l / 2, yy * w / 2, 4.5), (0.8, 0.8, 9), "steel")
        bx = l / 2 - (l - esp_l) / 2
        m.box((bx, 0, h * 0.6), (l - esp_l, w * 0.8, h * 1.2), "cladding")      # boiler house
        m.box((bx, 0, h * 1.2 + 0.3), (l - esp_l + 0.5, w * 0.8 + 0.5, 0.6), "roof")
        for i in range(5):                                                       # rusty roof trusses (v2)
            m.beam((x0 - esp_l / 2, -w / 2 + w * (i + 0.5) / 5, h + 0.6), (x0 + esp_l / 2, -w / 2 + w * (i + 0.5) / 5, h + 0.6), 0.4, "rust")
        return m
    if st == "cement_mill_hall":
        m.box((0, 0, h / 2), (l, w, h), "cladding")
        m.box((0, 0, h + 0.4), (l + 0.6, w + 0.6, 0.8), "concrete")
        n = max(2, int(l / 7))
        for i in range(n + 1):                    # vertical ribs (ref_05, v4)
            x = -l / 2 + l * i / n
            for s in (-1, 1):
                m.box((x, s * (w / 2 + 0.35), h / 2), (0.9, 0.7, h), "concrete")
        for i in range(max(1, int(w / 12))):      # skylight strips (v2 top-down)
            y = -w / 2 + w * (i + 0.5) / max(1, int(w / 12))
            m.box((0, y, h + 1.0), (l * 0.75, 2.2, 0.8), "glass")
        m.box((-l / 2 - 0.1, 0, 4), (0.4, 8, 8), "steel_dark")    # roller door
        return m
    if st == "multi_gable_hall":
        return make_gable_hall(l, w, h, eave_frac=0.65, n_bays=max(2, int(w / 15)))
    if st == "gable_hall":
        return make_gable_hall(l, w, h)
    # plain / process_building / anything else: clad box, parapet, roof kit
    wall = "concrete" if st == "process_building" else "cladding"
    m.box((0, 0, h / 2), (l, w, h), wall)
    m.box((0, 0, h + 0.3), (l + 0.4, w + 0.4, 0.6), "concrete_dark" if wall == "concrete" else "roof")
    for _ in range(int(1 + l * w / 300)):
        sx, sy = r.uniform(2, 5), r.uniform(2, 4)
        m.box((r.uniform(-l / 2 + sx, l / 2 - sx), r.uniform(-w / 2 + sy, w / 2 - sy), h + 0.6 + 1.2), (sx, sy, 2.4), "steel_light")
    if h > 20:                                      # external stair tower
        m.frame_lattice(4, 4, h, 2, 2, int(h / 5), "steel", col=0.3, beam=0.22, brace=0.14, x0=l / 2 + 2.2, y0=w / 2 - 3)
    return m


# ------------------------------------------------------------------ conveyor (WORLD)
def make_conveyor(p0, p1, width=3.0, subtype=None, bent_spacing=24.0):
    """Truss conveyor gallery with A-bent supports; 'bridge_on_piers' uses concrete piers; 'duct' = round duct."""
    p0, p1 = Vector(p0), Vector(p1)
    m = MB()
    L = (p1 - p0).length
    u = (p1 - p0).normalized()
    side = Vector((-u.y, u.x, 0))
    side = side.normalized() if side.length > 1e-3 else Vector((1, 0, 0))
    if subtype == "duct":
        m.cyl(p0, p1, width / 2, "steel_light", seg=20)
        for i in range(1, max(2, int(L / 15))):
            c = p0 + (p1 - p0) * (i / max(2, int(L / 15)))
            m.box((c.x, c.y, (c.z - width / 2) / 2), (0.8, width + 1, c.z - width / 2), "steel")
        return m
    m.truss_gallery(p0, p1, width, "steel")
    n = max(1, int(L / bent_spacing))
    for i in range(1, n + 1):
        f = i / (n + 1) if n > 1 else 0.5
        c = p0 + (p1 - p0) * f
        if c.z < 3:
            continue
        if subtype == "bridge_on_piers":
            m.box((c.x, c.y, c.z / 2), (3.0, width + 2.5, c.z), "concrete")
            m.box((c.x, c.y, c.z - 0.6), (4.0, width + 3.5, 1.2), "concrete")
        else:
            spread = width / 2 + c.z * 0.12
            for s in (-1, 1):
                foot = c + side * (s * spread)
                m.beam((foot.x, foot.y, 0), (c.x + side.x * s * width / 2, c.y + side.y * s * width / 2, c.z), 0.45, "steel")
            for k in range(1, int(c.z / 6) + 1):
                z = c.z * k / (int(c.z / 6) + 1)
                sp = width / 2 + (c.z - z) * 0.12
                m.beam((c.x - side.x * sp, c.y - side.y * sp, z), (c.x + side.x * sp, c.y + side.y * sp, z), 0.25, "steel")
    return m


# ------------------------------------------------------------------ dust collector
def make_dust_collector(l=10, w=6, h=32):
    """Twin-cone dust collector on a blue steel frame (ref_04)."""
    m = MB()
    plat = h * 0.5
    m.frame_lattice(l, w, plat, 3, 2, 4, "blue_frame", col=0.7, beam=0.45, brace=0.35)
    m.box((0, 0, plat + 0.2), (l + 2, w + 2, 0.4), "blue_frame")
    for s in (-1, 1):
        x = s * l * 0.24
        r = min(l * 0.22, w * 0.42)
        m.vcyl(x, 0, plat, h * 0.88, r, "steel_light", seg=24)
        m.cone_down(x, 0, plat, plat - r * 2.2, r, "steel_light", seg=24, r_tip=0.4)
        m.vcyl(x, 0, h * 0.88, h * 0.92, r * 1.05, "steel", seg=24)
        m.box((x, r * 0.9, h * 0.6), (1.2, 0.6, 1.6), "red_truss")    # access doors seen in ref_04
    m.cyl((-l * 0.24, 0, h * 0.95), (l * 0.24, 0, h * 0.95), 0.9, "steel_light", seg=12)
    m.vcyl(0, 0, h * 0.95, h, 0.9, "steel_light", seg=12)
    return m


# ------------------------------------------------------------------ substation
def make_substation(l=87, w=35, h=12, seed="sub"):
    m = MB()
    m.box((0, 0, 0.1), (l, w, 0.2), "gravel")
    nb = max(2, int(l / 12))
    for i in range(nb + 1):                       # gantry bents
        x = -l / 2 + 3 + (l - 6) * i / nb
        for s in (-1, 1):
            m.frame_lattice(1.2, 1.2, h, 2, 2, int(h / 3), "steel", col=0.18, beam=0.14, brace=0.1, x0=x, y0=s * w * 0.3)
        m.beam((x, -w * 0.3, h), (x, w * 0.3, h), 0.5, "steel", h=1.0)
    for row in (-1, 1):                           # busbars
        for k in range(3):
            y = row * w * 0.1 + (k - 1) * 1.5
            m.beam((-l / 2 + 3, y, h * 0.75), (l / 2 - 3, y, h * 0.75), 0.12, "steel_light")
    for i in range(4):                            # transformers with radiator fins
        x = -l / 2 + l * (i + 0.6) / 4.4
        m.box((x, -w * 0.38, 2.5), (6, 4, 5), "steel_dark")
        m.box((x, -w * 0.38 - 2.6, 2.5), (5, 1.2, 4), "steel")
        for k in range(3):
            m.vcyl(x - 1.5 + 1.5 * k, -w * 0.38 + 1, 5, 7.5, 0.25, "steel_light", seg=8)
    m.box((l / 2 - 6, w / 2 - 4, 2), (10, 6, 4), "concrete")   # control house
    for i in range(int(2 * (l + w) / 5)):         # fence posts
        t = i * 5
        if t < l:
            p = (-l / 2 + t, -w / 2)
        elif t < l + w:
            p = (l / 2, -w / 2 + t - l)
        elif t < 2 * l + w:
            p = (l / 2 - (t - l - w), w / 2)
        else:
            p = (-l / 2, w / 2 - (t - 2 * l - w))
        m.box((p[0], p[1], 1.1), (0.12, 0.12, 2.2), "steel")
    return m


# ------------------------------------------------------------------ rail (WORLD)
def make_rail(p0, p1, cars=18, gauge=1.435):
    p0, p1 = Vector((p0[0], p0[1], 0)), Vector((p1[0], p1[1], 0))
    m = MB()
    L = (p1 - p0).length
    u = (p1 - p0).normalized()
    side = Vector((-u.y, u.x, 0))
    rz = math.degrees(math.atan2(u.y, u.x))
    mid = (p0 + p1) / 2
    m.box((mid.x, mid.y, 0.25), (L, 4.5, 0.5), "gravel", rz=rz)
    for s in (-1, 1):
        a, b = p0 + side * (s * gauge / 2), p1 + side * (s * gauge / 2)
        m.beam((a.x, a.y, 0.65), (b.x, b.y, 0.65), 0.15, "steel_dark", h=0.2)
    for i in range(int(L / 2.5)):
        c = p0 + u * (i * 2.5 + 1)
        m.box((c.x, c.y, 0.55), (0.3, 2.6, 0.15), "trunk", rz=rz)
    carlen, gap = 17.0, 1.2
    nc = min(cars, int(L / (carlen + gap)))
    for i in range(nc):
        c = p0 + u * ((carlen + gap) * i + carlen / 2 + 2)
        m.box((c.x, c.y, 1.2), (carlen - 1, 2.6, 0.8), "steel_dark", rz=rz)            # trucks/frame
        m.box((c.x, c.y, 3.4), (carlen, 3.1, 2.8), "concrete_warm", rz=rz)             # body
        for k in (-1, 0, 1):
            q = c + u * (k * carlen * 0.3)
            m.cyl((q.x, q.y, 2.0), (q.x, q.y, 0.9), 2.2, "concrete_warm", r1=0.5, seg=4)  # hopper bays
    return m
