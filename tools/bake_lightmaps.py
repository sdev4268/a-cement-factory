"""Bake Cycles lighting into lightmaps for the web viewer.

Run on the saved hero scene (same sun, sky and materials as the hero renders):
  blender -b out/cemex_brooksville_hero.blend --factory-startup -P tools/bake_lightmaps.py -- [--res 4096] [--tres 4096] [--samples 256]

What it bakes: DIFFUSE lighting without albedo (direct sun + sky + bounce), i.e. the factor Cycles multiplies
surface colour by. The viewer shows   colour x lightmap   on unlit materials, so soft shadows, sky occlusion
and bounce light look like Cycles while the camera moves freely.

  plant   : every static plant mesh -> one shared atlas (smart UV, packed by area)
  terrain : terrain_ground -> top-down planar UV over a WINDOW around the plant; the viewer fades to a
            constant beyond it
  skipped : trees (5,500 instances), vehicles/people, kilns (they rotate), haze, plumes

Outputs
  out/cemex_brooksville_baked.glb       glb with the lightmap UVs (TEXCOORD_0), simple materials, extras.lm
  viewer/assets/lm_plant.jpg, lm_terrain.jpg   8-bit sRGB-encoded  lighting / K
  viewer/assets/lightmaps.json          K, terrain window, fallback value
"""
import json
import math
import sys
import time
from pathlib import Path

import bpy
sys.stdout.reconfigure(line_buffering=True)   # progress lines survive a crash
import numpy as np

ROOT = Path(bpy.data.filepath).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from generators.core import PALETTE, srgb_to_lin  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(name, default):
    return type(default)(argv[argv.index(name) + 1]) if name in argv else default


RES, TRES, SAMPLES = arg("--res", 2048), arg("--tres", 2048), arg("--samples", 128)
NBIN = arg("--bins", 4)                   # plant atlases: a 4096 bake needs > 4 GB host RAM here, 4 x 2048 does not
FORCE_CPU = "--cpu" in argv              # when another app holds the 4 GB of VRAM
K = 10.0                                 # encode scale: stored = (lighting / K) ** (1/2.2)
WIN_C, WIN_HALF = (40.0, -60.0), 900.0   # terrain lightmap window (world m)
SKIP_COLL = {"trees", "life"}
SKIP_OBJ = {"kiln_1", "kiln_2", "haze"}

sc = bpy.context.scene
t0 = time.time()

# ---------------------------------------------------------------- pick targets
for o in sc.objects:                     # no volumes in the bake: haze box and plumes
    if o.name == "haze" or o.name.startswith("plume_"):
        o.hide_render = True
meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
terrain = [o for o in meshes if o.name == "terrain_ground"]
plant = [o for o in meshes if o not in terrain and o.name not in SKIP_OBJ
         and o.users_collection[0].name not in SKIP_COLL]
for o in plant + terrain:
    if o.data.users > 1:
        o.data = o.data.copy()
print(f"bake targets: {len(plant)} plant objects, {len(terrain)} terrain")


def only_select(objs):
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object and bpy.context.object.mode != "OBJECT" else None
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]


# ---------------------------------------------------------------- UVs
for o in plant + terrain:
    me = o.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="lm")

# bakes light a face from the side its normal points to (renders flip back faces; bakes do not)
import bmesh
for o in terrain:
    bm = bmesh.new(); bm.from_mesh(o.data)
    flip = [f for f in bm.faces if (o.matrix_world.to_3x3() @ f.normal).z < 0]
    bmesh.ops.reverse_faces(bm, faces=flip)
    bm.to_mesh(o.data); bm.free()
    print(f"terrain: flipped {len(flip)} downward faces")
# Orient every plant face by visibility, not topology: the generators wind some primitives inward and many
# parts are open/disconnected, so normals_make_consistent cannot fix them. A face whose front sees no sky in
# 9 rays while its back does is pointing into solid geometry -> flip it.
from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get()
def _dirs(n):
    t = n.orthogonal().normalized(); b = n.cross(t)
    out = [n]
    for k in range(8):
        a = k * math.pi / 4
        out.append((n * math.cos(math.radians(55)) + (t * math.cos(a) + b * math.sin(a)) * math.sin(math.radians(55))).normalized())
    return out
def _escape(c, n):
    return sum(1 for d in _dirs(n) if not sc.ray_cast(dg, c + n * 0.02, d, distance=3000)[0])
tf = time.time(); nflip = 0
for o in plant:
    mw = o.matrix_world; n3 = mw.to_3x3().inverted().transposed()
    flip = []
    for poly in o.data.polygons:
        if poly.area < 1e-6:
            continue
        c = mw @ poly.center; nn = (n3 @ poly.normal).normalized()
        front = _escape(c, nn)
        if front == 0 and _escape(c, -nn) > 0:
            flip.append(poly.index)
    if flip:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in flip])
        bm.to_mesh(o.data); bm.free(); o.data.update()
        nflip += len(flip)
print(f"orient: flipped {nflip} inward faces by sky visibility ({time.time() - tf:.0f}s)")
# chop every plant mesh into <=CHUNK m pieces (split at the cuts): one 500 m gallery face as a single UV island
# would force the whole atlas to 500 m scale and leave it ~3% used
CHUNK = 80.0
ncut = 0
for o in plant:
    bm = bmesh.new(); bm.from_mesh(o.data)
    cut_edges = set()
    for ax in range(3):
        lo = min(v.co[ax] for v in bm.verts); hi = max(v.co[ax] for v in bm.verts)
        c = math.floor(lo / CHUNK) * CHUNK + CHUNK
        while c < hi:
            co = [0.0, 0.0, 0.0]; co[ax] = c
            no = [0.0, 0.0, 0.0]; no[ax] = 1.0
            res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
            cut_edges.update(e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge))
            c += CHUNK
    cut_edges = [e for e in cut_edges if e.is_valid]
    if cut_edges:
        bmesh.ops.split_edges(bm, edges=cut_edges)
        ncut += 1
    bm.to_mesh(o.data); bm.free()
print(f"chunked {ncut} plant meshes at {CHUNK:.0f} m")
# split the plant into NBIN atlases of similar surface area (greedy, biggest first)
def surf(o):
    return sum(p.area for p in o.data.polygons) * max(o.matrix_world.to_scale()) ** 2
bins = [[] for _ in range(NBIN)]
load = [0.0] * NBIN
for o in sorted(plant, key=surf, reverse=True):
    i = load.index(min(load))
    bins[i].append(o); load[i] += surf(o)
bins = [b for b in bins if b]
for i, b in enumerate(bins):
    only_select(b)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=1.5 / RES, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    area = 0.0
    for o in b:
        uvd = o.data.uv_layers["lm"].data
        for poly in o.data.polygons:
            pts = [uvd[j].uv for j in poly.loop_indices]
            area += abs(sum(pts[j].x * pts[j - 1].y - pts[j - 1].x * pts[j].y for j in range(len(pts)))) / 2
    texel = math.sqrt(load[i] / (area * RES * RES)) if area else 0
    print(f"plant{i}: {len(b)} objects, {load[i]:.0f} m2, UV coverage {area:.2f}, ~{texel:.2f} m/texel")
if "--uv-only" in argv:
    raise SystemExit

x0, y0, S = WIN_C[0] - WIN_HALF, WIN_C[1] - WIN_HALF, 2 * WIN_HALF
for o in terrain:
    mw, me = o.matrix_world, o.data
    uv = me.uv_layers["lm"].data
    for lp in me.loops:
        p = mw @ me.vertices[lp.vertex_index].co
        uv[lp.index].uv = ((p.x - x0) / S, (p.y - y0) / S)

# ---------------------------------------------------------------- bake
r = sc.render
r.engine = "CYCLES"
try:
    if FORCE_CPU:
        raise RuntimeError("--cpu given")
                                         # GPU: CUDA only (OptiX crashes on the GTX 1650)
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "CUDA"
    sc.cycles.device = "GPU" if any(d.type == "CUDA" for d in prefs.devices) else "CPU"
except Exception as e:
    sc.cycles.device = "CPU"
    print("gpu setup:", e)
print("bake device:", sc.cycles.device)
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = False
r.bake.use_pass_direct = True
r.bake.use_pass_indirect = True
r.bake.use_pass_color = False
r.bake.margin = 6
r.bake.margin_type = "EXTEND"


# the DIFFUSE bake scales light by (1 - metallic): roofs, cladding and steel would bake black.
# We want lighting only, so bake everything as a non-metal, non-transmissive surface.
for m in bpy.data.materials:
    if not m.node_tree:
        continue
    for nd in m.node_tree.nodes:
        if nd.type == "BSDF_PRINCIPLED":
            for key, val in (("Metallic", 0.0), ("Transmission Weight", 0.0)):
                sock = nd.inputs.get(key)
                if sock:
                    for ln in list(sock.links):
                        m.node_tree.links.remove(ln)
                    sock.default_value = val


def bake_into(objs, name, res):
    img = bpy.data.images.new(name, res, res, alpha=False, float_buffer=True)
    mats = {s.material for o in objs for s in o.material_slots if s.material}
    added = []
    for m in mats:
        nt = m.node_tree
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img
        nt.nodes.active = n
        added.append((m, n))
    only_select(objs)
    t = time.time()
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=6, use_clear=True)
    print(f"baked {name} {res}px x {SAMPLES} spp in {time.time() - t:.0f}s")
    for m, n in added:
        m.node_tree.nodes.remove(n)
    px = np.empty(res * res * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(res, res, 4)[..., :3]


def save_jpg(lin, path):
    enc = np.clip(lin / K, 0, 1) ** (1 / 2.2)
    h, w = enc.shape[:2]
    out = bpy.data.images.new(path.stem, w, h, alpha=False)
    out.colorspace_settings.name = "Non-Color"
    rgba = np.concatenate([enc, np.ones((h, w, 1), np.float32)], axis=2)
    out.pixels.foreach_set(rgba.ravel())
    out.filepath_raw = str(path)
    out.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    out.save()


def make_proxy(objs):
    """Blender bakes each selected object in its own pass over the whole image (77 x 16.7 Mpx, single core).
    Bake one joined copy instead: same UVs, same atlas, originals hidden so nothing is doubled."""
    dup = []
    for o in objs:
        d = o.copy()
        d.data = o.data.copy()
        sc.collection.objects.link(d)
        dup.append(d)
    only_select(dup)
    bpy.ops.object.join()
    proxy = bpy.context.view_layer.objects.active
    proxy.name = "bake_proxy"
    for o in objs:
        o.hide_render = True
    return proxy


def dark_faces(objs, lp, res, thr=0.03):
    """Faces whose lightmap is ~black see no sky at all: their normal points into the geometry
    (normals_make_consistent cannot orient open meshes). Returns {object: [face indices]}."""
    out = {}
    for o in objs:
        uvd = o.data.uv_layers["lm"].data
        idx = []
        for p in o.data.polygons:
            n = p.loop_total
            u = sum(uvd[j].uv.x for j in p.loop_indices) / n
            v = sum(uvd[j].uv.y for j in p.loop_indices) / n
            x, y = min(res - 1, max(0, int(u * res))), min(res - 1, max(0, int(v * res)))
            if lp[y, x].mean() < thr:
                idx.append(p.index)
        if idx:
            out[o] = idx
    return out


def flip_faces(found):
    for o, idx in found.items():
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in idx])
        bm.to_mesh(o.data); bm.free()


assets = ROOT / "viewer" / "assets"
assets.mkdir(parents=True, exist_ok=True)
lp_means = []
for i, b in enumerate(bins):
    for o in plant:                       # every plant object visible for occlusion except this bin's originals
        o.hide_render = False
    proxy = make_proxy(b)
    lp = bake_into([proxy], f"lm_plant{i}", RES)
    nd = sum(len(v) for v in dark_faces(b, lp, RES).values())
    print(f"plant{i}: {nd} of {sum(len(o.data.polygons) for o in b)} faces black (enclosed: box bottoms, buried faces)")
    save_jpg(lp, assets / f"lm_plant{i}.jpg")
    lp_means.append(float(lp.mean()))
    bpy.data.objects.remove(proxy, do_unlink=True)
    del lp
for o in plant:
    o.hide_render = False
lt = bake_into(terrain, "lm_terrain", TRES)
save_jpg(lt, assets / "lm_terrain.jpg")
ring = np.concatenate([lt[:TRES // 30].reshape(-1, 3), lt[-TRES // 30:].reshape(-1, 3),
                       lt[:, :TRES // 30].reshape(-1, 3), lt[:, -TRES // 30:].reshape(-1, 3)])
fallback = np.median(ring, axis=0).tolist()
meta = {"K": K, "window": {"x0": x0, "y0": y0, "size": S}, "terrain_fallback_linear": fallback,
        "res": {"plant": RES, "terrain": TRES}, "samples": SAMPLES,
        "plant_means": lp_means, "plant_atlases": len(bins), "terrain_mean": float(lt.mean())}
(assets / "lightmaps.json").write_text(json.dumps(meta, indent=1))
print("meta", meta)

# ---------------------------------------------------------------- export glb (simple materials, no image nodes)
for m in bpy.data.materials:
    if m.name not in PALETTE or not m.node_tree:
        continue
    col, rough, metal = PALETTE[m.name]
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = tuple(srgb_to_lin(c) for c in col) + (1.0,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    nt.links.new(b.outputs[0], out.inputs["Surface"])
for i, b in enumerate(bins):
    for o in b:
        o["lm"] = f"plant{i}"
for o in terrain:
    o["lm"] = "terrain"
for o in list(sc.objects):
    if o.name == "haze" or o.name.startswith("plume_") or o.type in {"CAMERA", "LIGHT"}:
        bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.export_scene.gltf(filepath=str(ROOT / "out" / "cemex_brooksville_baked.glb"), export_format="GLB",
                          use_selection=False, export_apply=True, export_cameras=False, export_lights=False,
                          export_extras=True, export_texcoords=True, export_normals=True)
print(f"exported baked glb; total {time.time() - t0:.0f}s")
