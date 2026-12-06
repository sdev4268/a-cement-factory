"""Signs of a working plant: parked cars, trucks, workers, steam/exhaust plumes.

All driven by plant_layout.json -> "life". All WORLD coordinates. Procedural only.
"""
import math
import bpy
from mathutils import Vector
from .core import MB, rng

# US parking-lot colour mix (approximate share)
CAR_COLOURS = [("car_white", .24), ("car_black", .20), ("car_grey", .17), ("car_silver", .14),
               ("car_red", .09), ("car_blue", .09), ("car_green", .03), ("car_tan", .04)]


def _pick(r, table):
    x, acc = r.random(), 0.0
    for k, p in table:
        acc += p
        if x <= acc:
            return k
    return table[-1][0]


def _local(x, y, ox, oy, rot):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return ox + x * c - y * s, oy + x * s + y * c


def car(mb, x, y, heading, col, kind="sedan"):
    """heading = rotation about z in degrees (car points along local +x)."""
    L, Wd, cab_l, cab_off, h_body = {"sedan": (4.7, 1.85, 2.5, -0.2, 0.75),
                                     "suv": (4.9, 1.95, 3.0, -0.3, 0.95),
                                     "pickup": (5.8, 2.0, 2.0, 0.6, 0.95)}[kind]
    P = lambda lx, ly: _local(lx, ly, x, y, heading)
    mb.box((*P(0, 0), 0.35 + h_body / 2), (L, Wd, h_body), col, heading)
    cx, cy = P(cab_off, 0)
    mb.box((cx, cy, 0.35 + h_body + 0.3), (cab_l, Wd * 0.9, 0.6), "glass", heading)
    mb.box((cx, cy, 0.35 + h_body + 0.63), (cab_l * 0.85, Wd * 0.86, 0.06), col, heading)
    for lx in (L * 0.32, -L * 0.32):
        for ly in (Wd / 2 - 0.1, -Wd / 2 + 0.1):
            a = Vector((*P(lx, ly), 0.36))
            d = Vector((-math.sin(math.radians(heading)), math.cos(math.radians(heading)), 0)) * 0.12
            mb.cyl(a - d, a + d, 0.36, "tyre", seg=10)


def tanker(mb, x, y, heading):
    """Bulk cement tractor-trailer (pneumatic twin-hopper tank)."""
    P = lambda lx, ly: _local(lx, ly, x, y, heading)
    mb.box((*P(7.2, 0), 1.9), (2.6, 2.5, 2.6), "car_white", heading)       # cab
    mb.box((*P(5.6, 0), 1.0), (1.2, 2.3, 1.0), "steel_dark", heading)
    mb.box((*P(-1.0, 0), 1.1), (12.5, 1.2, 0.3), "steel_dark", heading)    # chassis
    for lx in (2.5, -3.5):
        a, b = Vector((*P(lx + 2.6, 0), 2.6)), Vector((*P(lx - 2.6, 0), 2.6))
        mb.cyl(a, b, 1.25, "tanker", seg=14)
        mb.cyl(Vector((*P(lx, 0), 1.2)), Vector((*P(lx, 0), 2.0)), 0.35, "tanker", r1=1.1, seg=10)
    for lx in (7.6, 4.0, -5.5, -6.8):
        for ly in (1.05, -1.05):
            a = Vector((*P(lx, ly), 0.5))
            d = Vector((-math.sin(math.radians(heading)), math.cos(math.radians(heading)), 0)) * 0.2
            mb.cyl(a - d, a + d, 0.5, "tyre", seg=10)


def haul_truck(mb, x, y, heading):
    P = lambda lx, ly: _local(lx, ly, x, y, heading)
    mb.box((*P(-1.0, 0), 3.6), (7.0, 5.6, 2.4), "yellow", heading)          # dump body
    mb.box((*P(3.4, 0), 2.6), (2.4, 5.2, 2.4), "yellow", heading)
    mb.box((*P(3.6, -1.6), 4.3), (1.6, 1.6, 1.2), "glass", heading)
    for lx in (3.2, -2.6):
        for ly in (2.5, -2.5):
            a = Vector((*P(lx, ly), 1.4))
            d = Vector((-math.sin(math.radians(heading)), math.cos(math.radians(heading)), 0)) * 0.6
            mb.cyl(a - d, a + d, 1.4, "tyre", seg=12)


def mixer(mb, x, y, heading):
    """Ready-mix truck: cab + inclined drum (c2 truck yard)."""
    P = lambda lx, ly: _local(lx, ly, x, y, heading)
    mb.box((*P(3.4, 0), 1.9), (2.2, 2.5, 2.4), "car_white", heading)
    mb.box((*P(-0.8, 0), 1.0), (7.5, 1.2, 0.4), "steel_dark", heading)
    mb.cyl(Vector((*P(2.0, 0), 2.6)), Vector((*P(-3.6, 0), 3.6)), 1.15, "car_white", r1=0.7, seg=14)
    for lx in (3.4, -1.6, -3.0):
        for ly in (1.05, -1.05):
            a = Vector((*P(lx, ly), 0.5))
            d = Vector((-math.sin(math.radians(heading)), math.cos(math.radians(heading)), 0)) * 0.2
            mb.cyl(a - d, a + d, 0.5, "tyre", seg=10)


def dump_truck(mb, x, y, heading):
    P = lambda lx, ly: _local(lx, ly, x, y, heading)
    mb.box((*P(3.0, 0), 1.9), (2.2, 2.5, 2.4), "car_red", heading)
    mb.box((*P(-1.2, 0), 2.0), (5.5, 2.5, 1.6), "steel_dark", heading)
    for lx in (3.0, -1.0, -2.6):
        for ly in (1.05, -1.05):
            a = Vector((*P(lx, ly), 0.5))
            d = Vector((-math.sin(math.radians(heading)), math.cos(math.radians(heading)), 0)) * 0.2
            mb.cyl(a - d, a + d, 0.5, "tyre", seg=10)


def loader(mb, x, y, heading):
    P = lambda lx, ly: _local(lx, ly, x, y, heading)
    mb.box((*P(0, 0), 1.6), (5.0, 2.6, 1.6), "yellow", heading)
    mb.box((*P(-0.8, 0), 3.1), (1.8, 1.8, 1.4), "glass", heading)
    mb.box((*P(3.4, 0), 1.0), (1.0, 3.0, 1.2), "steel_dark", heading)      # bucket
    for lx in (1.6, -1.6):
        for ly in (1.3, -1.3):
            a = Vector((*P(lx, ly), 0.8))
            d = Vector((-math.sin(math.radians(heading)), math.cos(math.radians(heading)), 0)) * 0.3
            mb.cyl(a - d, a + d, 0.8, "tyre", seg=10)


def person(mb, x, y, heading, vest):
    """1.75 m worker: jeans, hi-vis vest, white hard hat."""
    mb.vcyl(x, y, 0.0, 0.88, 0.17, "jeans", seg=8)
    mb.vcyl(x, y, 0.88, 1.48, 0.22, vest, r1=0.2, seg=8)
    mb.vcyl(x, y, 1.48, 1.62, 0.1, "skin", seg=8)
    mb.vcyl(x, y, 1.6, 1.76, 0.14, "hardhat", r1=0.1, seg=8)


# ------------------------------------------------------------------ plumes (volumes)
def plume_mesh(mb, base, height_rise, drift_dir_deg, length, r0, r1, seed, n=26):
    """Chain of blobs rising then bending downwind. drift_dir_deg = compass bearing smoke travels toward."""
    r = rng(seed)
    b = math.radians(drift_dir_deg)
    d = Vector((math.sin(b), math.cos(b), 0))
    for i in range(n):
        t = i / (n - 1)
        rise = height_rise * (1 - (1 - t) ** 2.2)
        p = Vector(base) + d * (length * t ** 1.3) + Vector((0, 0, rise))
        p += Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.5, .5))) * (r0 + (r1 - r0) * t) * 0.35
        rad = r0 + (r1 - r0) * t ** 0.9
        _blob(mb, p, rad, "steam")


def _blob(mb, c, rad, mat, seg=10, rings=6):
    pts, faces = [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            pts.append((c[0] + rad * math.sin(th) * math.cos(ph), c[1] + rad * math.sin(th) * math.sin(ph),
                        c[2] + rad * 0.8 * math.cos(th)))
    for i in range(rings):
        for j in range(seg):
            a, b2 = i * seg + j, i * seg + (j + 1) % seg
            faces.append((a, b2, b2 + seg, a + seg))
    mb.poly(pts, faces, mat)


# ------------------------------------------------------------------ build
def build_life(LIFE, units, terrain, coll, with_plumes=True):
    U = {u["id"]: u for u in units}
    mb = MB()
    r = rng("life")
    n_cars = 0
    paved = {p["id"]: p for p in terrain.get("paved_areas", [])}
    for lot in LIFE.get("parking_lots", []):
        src = paved.get(lot.get("paved_area")) or lot
        (cx, cy), (L, D), rot = src["center_m"], src["dims_m"], src["rotation_deg"]
        occ = lot.get("occupancy", 0.8)
        stall, depth, aisle = 2.75, 5.3, 7.0
        y = -D / 2 + depth / 2 + 1.0
        facing = 1
        while y < D / 2 - depth / 2:
            x = -L / 2 + stall
            while x < L / 2 - stall:
                if r.random() < occ:
                    px, py = _local(x + r.uniform(-.15, .15), y + r.uniform(-.25, .25), cx, cy, rot)
                    kind = _pick(r, [("pickup", .35), ("suv", .35), ("sedan", .30)])
                    car(mb, px, py, rot + 90 * facing + r.uniform(-3, 3), _pick(r, CAR_COLOURS), kind)
                    n_cars += 1
                x += stall
            y += depth if facing == 1 else depth + aisle
            facing = -facing
    for v in LIFE.get("vehicles", []):
        x, y = v["position_m"]
        if v["kind"] == "car":
            car(mb, x, y, v.get("heading_deg", 0), v.get("colour", "car_white"), v.get("body", "pickup"))
        else:
            {"tanker": tanker, "haul_truck": haul_truck, "loader": loader, "mixer": mixer, "dump": dump_truck}[v["kind"]](mb, x, y, v.get("heading_deg", 0))
    n_people = 0
    for spot in LIFE.get("people", []):
        x0, y0 = spot["position_m"]
        for k in range(spot["count"]):
            a, rr = r.uniform(0, 6.283), spot.get("radius_m", 6) * math.sqrt(r.random())
            person(mb, x0 + rr * math.cos(a), y0 + rr * math.sin(a), r.uniform(0, 360),
                   "hivis_orange" if r.random() < .55 else "hivis_yellow")
            n_people += 1
    ob = mb.to_object("life_vehicles_people", coll)
    n_plumes = 0
    if with_plumes:
        for pl in LIFE.get("plumes", []):
            u = U[pl["unit"]]
            base = (*u["position_m"], u["height_m"] + pl.get("dz", 0)) if "base_m" not in pl else pl["base_m"]
            pm = MB()
            plume_mesh(pm, base, pl["rise_m"], LIFE.get("wind_toward_deg", 40), pl["length_m"], pl["r0_m"], pl["r1_m"], pl["unit"])
            o = pm.to_object("plume_" + pl["unit"], coll)
            o["plume_density"] = pl.get("density", 0.05)
            n_plumes += 1
    return n_cars, n_people, n_plumes
