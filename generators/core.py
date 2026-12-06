"""Mesh builder + materials shared by all generators (Blender bpy)."""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix

# ---------------------------------------------------------------- materials
# name: (base colour sRGB 0-1, roughness, metallic)
PALETTE = {
    "concrete":      ((0.62, 0.61, 0.58), 0.85, 0.0),
    "concrete_dark": ((0.45, 0.44, 0.42), 0.9, 0.0),
    "concrete_warm": ((0.70, 0.62, 0.56), 0.85, 0.0),   # pinkish-rust weathered silos (ref_16)
    "steel":         ((0.55, 0.57, 0.58), 0.55, 0.8),
    "steel_dark":    ((0.30, 0.31, 0.32), 0.6, 0.8),
    "steel_light":   ((0.68, 0.69, 0.68), 0.5, 0.5),    # insulated cyclones / ducts
    "cladding":      ((0.66, 0.67, 0.66), 0.5, 0.3),
    "roof":          ((0.55, 0.58, 0.60), 0.45, 0.6),
    "red_truss":     ((0.55, 0.16, 0.10), 0.6, 0.4),
    "blue_frame":    ((0.10, 0.42, 0.50), 0.55, 0.4),
    "coal":          ((0.04, 0.04, 0.04), 0.95, 0.0),
    "limestone":     ((0.84, 0.82, 0.76), 0.95, 0.0),
    "kiln_shell":    ((0.62, 0.38, 0.30), 0.7, 0.5),
    "rust":          ((0.50, 0.27, 0.15), 0.8, 0.3),
    "soot":          ((0.12, 0.12, 0.12), 0.9, 0.0),
    "belt":          ((0.08, 0.08, 0.08), 0.9, 0.0),
    "glass":         ((0.20, 0.27, 0.32), 0.15, 0.2),
    "yellow":        ((0.85, 0.65, 0.05), 0.6, 0.2),
    "ground":        ((0.58, 0.54, 0.42), 1.0, 0.0),
    "grass":         ((0.30, 0.34, 0.19), 1.0, 0.0),
    "dust":          ((0.70, 0.68, 0.63), 1.0, 0.0),
    "asphalt":       ((0.62, 0.62, 0.60), 0.9, 0.0),     # Florida concrete road, sun-bleached
    "water":         ((0.18, 0.60, 0.62), 0.05, 0.0),
    "tree_pine":     ((0.14, 0.24, 0.12), 1.0, 0.0),
    "tree_oak":      ((0.20, 0.30, 0.14), 1.0, 0.0),
    "trunk":         ((0.25, 0.18, 0.12), 1.0, 0.0),
    "gravel":        ((0.58, 0.57, 0.55), 1.0, 0.0),
    # vehicles + people (generators/life.py)
    "car_white":     ((0.86, 0.86, 0.85), 0.35, 0.1),
    "car_black":     ((0.03, 0.03, 0.035), 0.3, 0.2),
    "car_grey":      ((0.32, 0.33, 0.35), 0.35, 0.5),
    "car_silver":    ((0.62, 0.63, 0.64), 0.3, 0.6),
    "car_red":       ((0.55, 0.05, 0.04), 0.35, 0.1),
    "car_blue":      ((0.07, 0.16, 0.38), 0.35, 0.2),
    "car_green":     ((0.10, 0.22, 0.14), 0.35, 0.1),
    "car_tan":       ((0.62, 0.55, 0.42), 0.4, 0.1),
    "tanker":        ((0.78, 0.79, 0.80), 0.3, 0.7),
    "tyre":          ((0.03, 0.03, 0.03), 0.9, 0.0),
    "jeans":         ((0.12, 0.16, 0.26), 0.9, 0.0),
    "skin":          ((0.62, 0.45, 0.35), 0.6, 0.0),
    "hardhat":       ((0.92, 0.92, 0.90), 0.4, 0.0),
    "hivis_orange":  ((1.00, 0.42, 0.05), 0.6, 0.0),
    "hivis_yellow":  ((0.85, 0.95, 0.10), 0.6, 0.0),
    "steam":         ((0.95, 0.95, 0.95), 1.0, 0.0),   # volume in hero look
}


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    col, rough, metal = PALETTE[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    lin = tuple(srgb_to_lin(c) for c in col) + (1.0,)
    bsdf.inputs["Base Color"].default_value = lin
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    m.diffuse_color = lin  # viewport / solid
    if name == "water":
        bsdf.inputs["Coat Weight"].default_value = 0.3 if "Coat Weight" in bsdf.inputs else 0
    return m


# ---------------------------------------------------------------- builder
def _basis(d):
    """Orthonormal (u along d, v, w) for an arbitrary direction."""
    u = d.normalized()
    ref = Vector((0, 0, 1)) if abs(u.z) < 0.95 else Vector((1, 0, 0))
    v = ref.cross(u).normalized()
    w = u.cross(v).normalized()
    return u, v, w


class MB:
    """Accumulates geometry with per-face material names; emits one object."""

    def __init__(self):
        self.v, self.f, self.fm = [], [], []
        self.mats = []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def _add(self, verts, faces, mat):
        o = len(self.v)
        self.v.extend(tuple(p) for p in verts)
        mi = self._mi(mat)
        for fc in faces:
            self.f.append(tuple(i + o for i in fc))
            self.fm.append(mi)

    # -- primitives ----------------------------------------------------------
    def box(self, c, size, mat, rz=0.0):
        """Axis box centred at c (x,y,z), size (sx,sy,sz), optional rotation about z (deg)."""
        sx, sy, sz = (s / 2 for s in size)
        ca, sa = math.cos(math.radians(rz)), math.sin(math.radians(rz))
        pts = []
        for z in (-sz, sz):
            for x, y in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
                pts.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + z))
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self._add(pts, faces, mat)

    def box_z(self, x0, y0, x1, y1, z0, z1, mat):
        self.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), mat)

    def beam(self, p0, p1, t, mat, h=None):
        """Square/rect member between two points."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-4:
            return
        u, v, w = _basis(d)
        a, b = t / 2, (h if h else t) / 2
        pts = []
        for p in (p0, p1):
            for sv, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                pts.append(p + v * (sv * a) + w * (sw * b))
        faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        self._add(pts, faces, mat)

    def cyl(self, p0, p1, r0, mat, r1=None, seg=16, caps=True):
        """Cylinder/frustum between two points."""
        r1 = r0 if r1 is None else r1
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length < 1e-4:
            return
        u, v, w = _basis(d)
        pts = []
        for p, r in ((p0, r0), (p1, r1)):
            for i in range(seg):
                a = 2 * math.pi * i / seg
                pts.append(p + (v * math.cos(a) + w * math.sin(a)) * r)
        faces = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
        if caps:
            if r0 > 1e-3:
                faces.append(tuple(reversed(range(seg))))
            if r1 > 1e-3:
                faces.append(tuple(range(seg, 2 * seg)))
        self._add(pts, faces, mat)

    def vcyl(self, x, y, z0, z1, r, mat, r1=None, seg=24, caps=True):
        self.cyl((x, y, z0), (x, y, z1), r, mat, r1=r1, seg=seg, caps=caps)

    def cone_down(self, x, y, z_top, z_tip, r, mat, seg=16, r_tip=0.3):
        self.cyl((x, y, z_tip), (x, y, z_top), r_tip, mat, r1=r, seg=seg)

    def ring(self, x, y, z, r, t, mat, seg=32):
        """Flat annular walkway at height z."""
        pts = []
        for rr, zz in ((r, z), (r + t, z), (r, z + 0.3), (r + t, z + 0.3)):
            for i in range(seg):
                a = 2 * math.pi * i / seg
                pts.append((x + rr * math.cos(a), y + rr * math.sin(a), zz))
        faces = []
        for i in range(seg):
            j = (i + 1) % seg
            faces.append((i, j, seg + j, seg + i))                      # bottom
            faces.append((2 * seg + i, 3 * seg + i, 3 * seg + j, 2 * seg + j))  # top
            faces.append((seg + i, seg + j, 3 * seg + j, 3 * seg + i))  # outer
        self._add(pts, faces, mat)

    def poly(self, pts, faces, mat):
        self._add(pts, faces, mat)

    def prism_tri(self, p0, p1, half_w, h, mat, z0=0.0):
        """Triangular prism (gable / pile) along p0->p1 on the ground plane."""
        p0, p1 = Vector((p0[0], p0[1], z0)), Vector((p1[0], p1[1], z0))
        d = (p1 - p0)
        u = d.normalized()
        v = Vector((-u.y, u.x, 0))
        pts = []
        for p in (p0, p1):
            pts += [p - v * half_w, p + v * half_w, p + Vector((0, 0, h))]
        faces = [(0, 2, 1), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]
        self._add(pts, faces, mat)

    # -- composite helpers ---------------------------------------------------
    def frame_lattice(self, l, w, h, nx, ny, levels, mat, col=0.6, beam=0.45, brace=0.3, x0=0, y0=0, z0=0):
        """Open steel frame: columns on an nx*ny grid, perimeter + cross beams at each level, X bracing on faces."""
        xs = [x0 - l / 2 + l * i / (nx - 1) for i in range(nx)]
        ys = [y0 - w / 2 + w * j / (ny - 1) for j in range(ny)]
        zs = [z0] + [z0 + h * k / levels for k in range(1, levels + 1)]
        for x in xs:
            for y in ys:
                self.box((x, y, z0 + h / 2), (col, col, h), mat)
        for z in zs[1:]:
            for x in xs:
                self.beam((x, ys[0], z), (x, ys[-1], z), beam, mat)
            for y in ys:
                self.beam((xs[0], y, z), (xs[-1], y, z), beam, mat)
        for k in range(levels):
            za, zb = zs[k], zs[k + 1]
            for i in range(nx - 1):
                if (i + k) % 2 == 0:
                    for y in (ys[0], ys[-1]):
                        self.beam((xs[i], y, za), (xs[i + 1], y, zb), brace, mat)
                        self.beam((xs[i + 1], y, za), (xs[i], y, zb), brace, mat)
            for j in range(ny - 1):
                if (j + k) % 2 == 1:
                    for x in (xs[0], xs[-1]):
                        self.beam((x, ys[j], za), (x, ys[j + 1], zb), brace, mat)
                        self.beam((x, ys[j + 1], za), (x, ys[j], zb), brace, mat)
        return xs, ys, zs

    def truss_gallery(self, p0, p1, width, mat, roof_mat="roof", h=2.6, panel=3.5):
        """Covered truss conveyor gallery between two 3D points (p = bottom-chord centreline)."""
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        L = d.length
        u = d.normalized()
        side = Vector((-u.y, u.x, 0))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        up = u.cross(side).normalized()
        if up.z < 0:
            up = -up
        n = max(1, int(L / panel))
        for s in (-1, 1):
            o = side * (s * width / 2)
            self.beam(p0 + o, p1 + o, 0.35, mat)
            self.beam(p0 + o + up * h, p1 + o + up * h, 0.35, mat)
            for i in range(n + 1):
                a = p0 + u * (L * i / n) + o
                self.beam(a, a + up * h, 0.22, mat)
                if i < n:
                    b = p0 + u * (L * (i + 1) / n) + o
                    if i % 2 == 0:
                        self.beam(a, b + up * h, 0.18, mat)
                    else:
                        self.beam(a + up * h, b, 0.18, mat)
        # roof sheet + walkway floor + belt
        c0, c1 = p0 + up * (h + 0.25), p1 + up * (h + 0.25)
        self._sheet(c0, c1, side, width + 0.6, roof_mat)
        self._sheet(p0 + up * 0.1, p1 + up * 0.1, side, width, "steel_dark")
        self._sheet(p0 + up * 0.9 + side * (width * 0.15), p1 + up * 0.9 + side * (width * 0.15), side, width * 0.45, "belt")

    def _sheet(self, a, b, side, w, mat, t=0.12):
        pts = [a - side * (w / 2), a + side * (w / 2), b + side * (w / 2), b - side * (w / 2)]
        up = Vector((0, 0, t))
        pts += [p + up for p in pts]
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self._add(pts, faces, mat)

    # -- emit ----------------------------------------------------------------
    def to_object(self, name, collection, loc=(0, 0, 0), rot_deg=0.0):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(material(m))
        if self.fm:
            me.polygons.foreach_set("material_index", self.fm)
        me.validate(clean_customdata=False)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(me)
        bm.free()
        me.update()
        ob = bpy.data.objects.new(name, me)
        ob.location = loc
        ob.rotation_euler = (0, 0, math.radians(rot_deg))
        collection.objects.link(ob)
        return ob


def rng(seed_text):
    """Deterministic small RNG per unit id."""
    import random
    return random.Random(sum(ord(c) * (i + 1) for i, c in enumerate(seed_text)))
