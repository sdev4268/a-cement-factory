"""Assemble the CEMEX Brooksville South plant from plant_layout.json.

    blender -b -P build_plant.py -- [--iter it01] [--render all|name,name] [--no-render] [--export]

Builds the scene, saves out/cemex_brooksville.blend, renders cameras.json presets to renders/<iter>/,
and with --export writes out/cemex_brooksville.glb.
"""
import sys, json, math, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import bpy
from mathutils import Vector, Euler
from generators.core import material
from generators import units as G
from generators.terrain import build_terrain
from generators.life import build_life
from generators import detail as D

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default

ITER = arg("--iter", "it01")
RENDER = None if "--no-render" in argv else arg("--render", "all")
EXPORT = "--export" in argv
LOOK = arg("--look", "preview")          # preview (EEVEE, glTF-safe) | hero (Cycles, weathered, haze, plumes)
QUICK = "--quick" in argv                # hero test: 50% res, 32 samples
SUN = [float(v) for v in arg("--sun", "232,24").split(",")]   # hero sun azimuth, elevation

L = json.loads((ROOT / "plant_layout.json").read_text())
CAMS = {k: v for k, v in json.loads((ROOT / "cameras.json").read_text()).items() if not k.startswith("_")}


# ------------------------------------------------------------------ scene reset
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def build_units(sc):
    plant = bpy.data.collections.new("plant")
    sc.collection.children.link(plant)
    sub = {}
    def coll(t):
        if t not in sub:
            sub[t] = bpy.data.collections.new(t)
            plant.children.link(sub[t])
        return sub[t]

    for u in L["units"]:
        t, uid = u["type"], u["id"]
        x, y = u["position_m"]
        l, w = u["dims_m"]
        h = u["height_m"]
        rot = u["rotation_deg"]
        st = u.get("subtype")
        world = False
        if t == "preheater":
            mb = G.make_preheater(u.get("stages", 5), h, l, w, u.get("strings", 1), u.get("calciner", False), seed=uid)
        elif t == "kiln":
            mb, world = G.make_kiln(u["p0_m"], u["p1_m"], u.get("dia_m", 4.2), u.get("tyres", 3)), True
        elif t == "cooler":
            mb = G.make_cooler(l, w, h, seed=uid)
        elif t == "silo":
            mb = G.make_silo(u.get("dia_m", l), h, u.get("cone", False), st, seed=uid)
        elif t == "stack":
            mb = G.make_stack(h, u.get("base_d", l), u.get("top_d", w))
            if u.get("galleries"):
                D.stack_galleries(mb, h, u.get("base_d", l), u.get("top_d", w), u["galleries"])
        elif t == "bag_filter":
            mb = D.make_bag_filter(l, w, h, hoppers=u.get("hoppers"))
        elif t == "fan":
            mb = D.make_fan(l, w, h)
        elif t == "elevator":
            mb = D.make_elevator(l, w, h)
        elif t == "shed":
            if st == "aframe":
                mb = G.make_aframe_shed(l, w, h)
            else:
                mb = G.make_gable_hall(l, w, h)
        elif t == "conveyor":
            if st == "hooded":
                mb = D.MB(); D.hooded_conveyor(mb, u["p0_m"], u["p1_m"], belt=u.get("belt_m", 1.2))
            elif st == "rail_viaduct":
                mb = D.MB(); D.rail_viaduct(mb, u["p0_m"], u["p1_m"])
            else:
                mb = G.make_conveyor(u["p0_m"], u["p1_m"], w, st)
            world = True
        elif t == "building":
            mb = G.make_building(l, w, h, st, seed=uid)
            if u.get("roof_monitors"):
                D.roof_monitors(mb, l, w, h, u["roof_monitors"])
        elif t == "dust_collector":
            mb = G.make_dust_collector(l, w, h)
        elif t == "substation":
            mb = G.make_substation(l, w, h, seed=uid)
        elif t == "rail":
            mb, world = G.make_rail(u["p0_m"], u["p1_m"], u.get("hopper_cars", 18)), True
        else:
            print("!! unknown type", t, uid)
            continue
        ob = mb.to_object(uid, coll(t)) if world else mb.to_object(uid, coll(t), loc=(x, y, 0), rot_deg=rot)
        ob["unit_type"] = t
        ob["confidence"] = u["confidence"]
    if L.get("routes"):
        ob = D.build_routes(L["routes"]).to_object("routes_ducts_pipes", coll("routes"))
        ob["unit_type"] = "routes"
    return plant


# ------------------------------------------------------------------ lighting / world
def setup_world(sc):
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    try:
        sky.sky_type = "MULTIPLE_SCATTERING"
        sky.sun_elevation = math.radians(55)
        sky.sun_rotation = math.radians(90 - 204)   # sun azimuth 204 (SSW): shadows fall NNE like v2
        sky.sun_disc = False
        nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 0.13
    except Exception as e:
        print("sky fallback:", e)
        bg.inputs["Color"].default_value = (0.55, 0.68, 0.85, 1)
        bg.inputs["Strength"].default_value = 0.8
    sun_d = bpy.data.lights.new("sun", "SUN")
    sun_d.energy = 3.4
    sun_d.color = (1.0, 0.93, 0.84)   # warm low-latitude afternoon sun
    sun_d.angle = math.radians(1.5)
    sun = bpy.data.objects.new("sun", sun_d)
    sc.collection.objects.link(sun)
    az, el = math.radians(204), math.radians(55)
    to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
    sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()

    r = sc.render
    r.engine = "BLENDER_EEVEE"
    ee = sc.eevee
    for attr, val in (("taa_render_samples", 24), ("use_shadows", True), ("shadow_ray_count", 2),
                      ("use_raytracing", False), ("fast_gi_method", "GLOBAL_ILLUMINATION")):
        try:
            setattr(ee, attr, val)
        except Exception:
            pass
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
        sc.view_settings.exposure = -0.35
    except Exception:
        pass
    r.film_transparent = False
    # no world volume: EEVEE treats it as infinite fog and renders black at plant scale


# ------------------------------------------------------------------ cameras
def make_camera(sc, name, c):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new("cam_" + name, cd)
    sc.collection.objects.link(cam)
    cd.clip_start, cd.clip_end = 1.0, 6000
    if c.get("kind") == "ortho_top":
        cal = L["meta"]["calibration"]
        s, off, o = cal["m_per_px"], math.radians(cal["screen_up_heading_deg"]), cal["origin_px"]
        W, H = c["res"]
        dx, dy = W / 2 - o[0], H / 2 - o[1]
        rx, ry = math.sin(off + math.pi / 2), math.cos(off + math.pi / 2)
        ddx, ddy = math.sin(off + math.pi), math.cos(off + math.pi)
        cx, cy = s * (dx * rx + dy * ddx), s * (dx * ry + dy * ddy)
        cd.type = "ORTHO"
        cd.ortho_scale = W * s
        cam.location = (cx, cy, 800)
        cam.rotation_euler = (0, 0, -off)    # screen-up -> heading of v2 screen-up
        return cam
    cd.lens = c.get("lens", 35)
    cd.sensor_width = 36
    hd, p = math.radians(c["look_heading"]), math.radians(c["pitch"])
    fwd = Vector((math.sin(hd) * math.cos(p), math.cos(hd) * math.cos(p), -math.sin(p)))
    if c.get("kind") == "from_point":
        cam.location = Vector(c["location"])
    else:
        cam.location = Vector(c["target"]) - fwd * c["dist"]
    cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
    if c["res"][1] > c["res"][0]:
        cd.sensor_fit = "VERTICAL"
        cd.sensor_height = 36
    return cam


def render_all(sc, names):
    out = ROOT / "renders" / ITER
    out.mkdir(parents=True, exist_ok=True)
    for n in names:
        c = CAMS[n]
        cam = bpy.data.objects.get("cam_" + n) or make_camera(sc, n, c)
        sc.camera = cam
        sc.render.resolution_x, sc.render.resolution_y = c["res"]
        sc.render.resolution_percentage = 50 if QUICK else 100
        if QUICK and sc.render.engine == "CYCLES":
            sc.cycles.samples = 32
        sc.render.filepath = str(out / f"{n}.png")
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"rendered {n} in {time.time() - t:.1f}s")


if __name__ == "__main__":
    t0 = time.time()
    sc = reset()
    build_units(sc)
    tcoll = bpy.data.collections.new("terrain")
    sc.collection.children.link(tcoll)
    _, ntrees = build_terrain(L["terrain"], L["units"], tcoll)
    lcoll = bpy.data.collections.new("life")
    sc.collection.children.link(lcoll)
    ncar, nppl, nplm = build_life(L.get("life", {}), L["units"], L["terrain"], lcoll, with_plumes=(LOOK == "hero"))
    print(f"life: {ncar} parked cars, {nppl} people, {nplm} plumes")
    setup_world(sc)
    if LOOK == "hero":
        from generators.look import setup_hero
        setup_hero(sc, ROOT, sun_az=SUN[0], sun_el=SUN[1],
                   plumes=[o for o in lcoll.objects if o.name.startswith("plume_")])
    print(f"built {len(L['units'])} units + terrain ({ntrees} trees) in {time.time() - t0:.1f}s")
    (ROOT / "out").mkdir(exist_ok=True)
    # keep this look's cameras in the saved .blend so it opens on the same views as the renders
    look_cams = [k for k, v in CAMS.items() if v.get("hero", False) == (LOOK == "hero")]
    for k in look_cams:
        make_camera(sc, k, CAMS[k])
    first = "hero_golden" if LOOK == "hero" else (look_cams[0] if look_cams else None)
    if first and bpy.data.objects.get("cam_" + first):
        sc.camera = bpy.data.objects["cam_" + first]
        sc.render.resolution_x, sc.render.resolution_y = CAMS[first]["res"]
        sc.render.resolution_percentage = 100
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "out" / ("cemex_brooksville_hero.blend" if LOOK == "hero" else "cemex_brooksville.blend")))
    if RENDER:
        if RENDER == "all":
            names = [k for k, v in CAMS.items() if v.get("hero", False) == (LOOK == "hero")]
        else:
            names = RENDER.split(",")
        render_all(sc, names)
    if EXPORT and LOOK != "hero":
        bpy.ops.export_scene.gltf(filepath=str(ROOT / "out" / "cemex_brooksville.glb"), export_format="GLB",
                                  use_selection=False, export_apply=True, export_cameras=False, export_lights=False)
        print("exported glb")
    print(f"done in {time.time() - t0:.1f}s")
