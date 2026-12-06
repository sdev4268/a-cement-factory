"""'Hero' look for Cycles stills: procedural weathering, optional CC0 photo textures, HDRI sky, haze.

Materials are first built simple (core.material, glTF-friendly). apply_hero() rebuilds every
material's node tree in place, so the glTF export path never sees these nodes.

Photo textures are optional: drop CC0 sets into textures/<set>/ (files containing diff / rough / nor_gl)
and an HDRI into textures/hdri/. Missing sets fall back to pure procedural.
"""
import math
from pathlib import Path
import bpy
from .core import PALETTE, srgb_to_lin

CONCRETE = {"concrete", "concrete_dark", "concrete_warm", "soot"}
METAL = {"steel", "steel_dark", "steel_light", "cladding", "roof", "red_truss", "blue_frame", "kiln_shell", "rust", "belt"}
RUSTY = {"steel", "steel_dark", "red_truss", "blue_frame", "kiln_shell", "roof", "rust"}
GROUND = {"ground", "dust", "gravel", "limestone", "coal"}
PAINT = {"car_white", "car_black", "car_grey", "car_silver", "car_red", "car_blue", "car_green", "car_tan", "tanker", "yellow"}
FOLIAGE = {"tree_pine", "tree_oak"}
TEXSET = {  # material -> (texture set folder, tile size m, strength)
    "concrete": ("concrete", 4.0, .7), "concrete_dark": ("concrete", 4.0, .7), "concrete_warm": ("concrete", 4.0, .7),
    "ground": ("gravel", 3.0, .8), "dust": ("gravel", 3.0, .8), "gravel": ("gravel", 3.0, .8),
    "grass": ("grass", 3.0, .6), "asphalt": ("asphalt", 5.0, .8), "limestone": ("rock", 8.0, .8),
    "steel": ("rust", 3.0, .45), "steel_dark": ("rust", 3.0, .45), "red_truss": ("rust", 3.0, .35),
    "blue_frame": ("rust", 3.0, .35), "kiln_shell": ("rust", 3.0, .6), "rust": ("rust", 3.0, .9),
    "roof": ("corrugated", 3.0, .7), "cladding": ("corrugated", 3.0, .7),
}


def _lin(c):
    return tuple(srgb_to_lin(x) for x in c) + (1.0,)


class NT:
    def __init__(self, m):
        m.use_nodes = True
        self.t = m.node_tree
        self.t.nodes.clear()
        self.x = 0

    def n(self, kind, **kw):
        nd = self.t.nodes.new(kind)
        nd.location = (self.x, 0)
        self.x += 40
        for k, v in kw.items():
            if k.startswith("i_"):
                key = k[2:].replace("_", " ")
                nd.inputs[key].default_value = v
            else:
                setattr(nd, k, v)
        return nd

    def l(self, a, b):
        self.t.links.new(a, b)

    def math(self, op, a, b):
        m = self.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            else:
                self.l(v, m.inputs[i])
        return m.outputs[0]

    def maprange(self, v, a, b, c, d, clamp=True):
        m = self.n("ShaderNodeMapRange", clamp=clamp)
        self.l(v, m.inputs["Value"])
        for k, val in zip(("From Min", "From Max", "To Min", "To Max"), (a, b, c, d)):
            m.inputs[k].default_value = val
        return m.outputs["Result"]

    def noise(self, vec, scale, detail=4.0, rough=0.55, out="Fac"):
        nz = self.n("ShaderNodeTexNoise", i_Scale=scale, i_Detail=detail, i_Roughness=rough)
        self.l(vec, nz.inputs["Vector"])
        return nz.outputs[out]

    def mix(self, fac, a, b, blend="MIX"):
        m = self.n("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        if isinstance(fac, (int, float)):
            m.inputs[0].default_value = fac
        else:
            self.l(fac, m.inputs[0])
        for sock, v in ((m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                self.l(v, sock)
        return m.outputs[2]

    def scale_val(self, col, val):
        hs = self.n("ShaderNodeHueSaturation")
        self.l(col, hs.inputs["Color"]) if not isinstance(col, tuple) else None
        if isinstance(col, tuple):
            hs.inputs["Color"].default_value = col
        self.l(val, hs.inputs["Value"])
        return hs.outputs[0]


def _texset(root, name):
    d = root / "textures" / name
    if not d.is_dir():
        return None
    f = {}
    for p in d.iterdir():
        s = p.name.lower()
        if "diff" in s or "albedo" in s or "color" in s:
            f["diff"] = p
        elif "rough" in s:
            f["rough"] = p
        elif "nor_gl" in s or ("normal" in s and "dx" not in s):
            f["nor"] = p
    return f if "diff" in f else None


def _img(nt, path, vec, non_color=False):
    im = bpy.data.images.load(str(path), check_existing=True)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    tx = nt.n("ShaderNodeTexImage", projection="BOX", projection_blend=0.25)
    tx.image = im
    nt.l(vec, tx.inputs["Vector"])
    return tx


_MEAN = {}


def _mean_lum(im):
    """Average luminance of an image (cached), so photo detail modulates around 1.0."""
    if im.name not in _MEAN:
        try:
            import numpy as np
            px = np.empty(im.size[0] * im.size[1] * 4, dtype=np.float32)
            im.pixels.foreach_get(px)
            p = np.power(px.reshape(-1, 4)[::7, :3], 2.2)  # pixels are sRGB-encoded; shader sees linear
            _MEAN[im.name] = float((p @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)).mean())
        except Exception:
            _MEAN[im.name] = 0.3
    return _MEAN[im.name]


def hero_material(m, root):
    name = m.name
    if name not in PALETTE:
        return
    col, rough, metal = PALETTE[name]
    nt = NT(m)
    out = nt.n("ShaderNodeOutputMaterial")
    if name == "steam":
        vol = nt.n("ShaderNodeVolumePrincipled", i_Color=(1, 1, 1, 1), i_Anisotropy=0.35)
        tc = nt.n("ShaderNodeTexCoord")
        att = nt.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="plume_density")
        n1 = nt.noise(tc.outputs["Object"], 0.035, 6, 0.6)
        dens = nt.maprange(n1, 0.38, 0.72, 0.0, 1.0)
        nt.l(nt.math("MULTIPLY", dens, att.outputs["Fac"]), vol.inputs["Density"])
        nt.l(vol.outputs[0], out.inputs["Volume"])
        return
    bsdf = nt.n("ShaderNodeBsdfPrincipled", i_Roughness=rough, i_Metallic=metal)
    tc = nt.n("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    base = _lin(col)

    if name in FOLIAGE:
        info = nt.n("ShaderNodeObjectInfo")
        hs = nt.n("ShaderNodeHueSaturation", i_Color=base)
        nt.l(nt.maprange(info.outputs["Random"], 0, 1, 0.47, 0.54), hs.inputs["Hue"])
        nt.l(nt.maprange(info.outputs["Random"], 0, 1, 0.75, 1.25), hs.inputs["Value"])
        nt.l(hs.outputs[0], bsdf.inputs["Base Color"])
        tr = nt.n("ShaderNodeBsdfTranslucent")
        nt.l(hs.outputs[0], tr.inputs["Color"])
        mx = nt.n("ShaderNodeMixShader", i_Fac=0.25)
        nt.l(bsdf.outputs[0], mx.inputs[1]); nt.l(tr.outputs[0], mx.inputs[2])
        bump = nt.n("ShaderNodeBump", i_Strength=0.6, i_Distance=0.3)
        nt.l(nt.noise(obj, 1.6, 3), bump.inputs["Height"])
        nt.l(bump.outputs[0], bsdf.inputs["Normal"])
        nt.l(mx.outputs[0], out.inputs["Surface"])
        return

    if name == "water":
        bsdf.inputs["Roughness"].default_value = 0.03
        bsdf.inputs["Base Color"].default_value = _lin((0.08, 0.38, 0.40))
        bump = nt.n("ShaderNodeBump", i_Strength=0.15, i_Distance=0.2)
        nt.l(nt.noise(obj, 0.25, 6), bump.inputs["Height"])
        nt.l(bump.outputs[0], bsdf.inputs["Normal"])
        nt.l(bsdf.outputs[0], out.inputs["Surface"])
        return

    if name == "glass":
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["Base Color"].default_value = _lin((0.05, 0.07, 0.09))
        bsdf.inputs["Coat Weight"].default_value = 1.0
        nt.l(bsdf.outputs[0], out.inputs["Surface"])
        return

    # ---- colour: large mottling x vertical rain streaks x crevice dirt
    val = nt.maprange(nt.noise(obj, 0.06, 6, 0.6), 0.3, 0.7, 0.78, 1.08)
    if name in CONCRETE | METAL:
        mp = nt.n("ShaderNodeMapping", i_Scale=(2.5, 2.5, 0.08))
        nt.l(obj, mp.inputs["Vector"])
        streak = nt.maprange(nt.noise(mp.outputs[0], 1.2, 3, 0.55), 0.45, 0.75, 1.03, 0.78)
        val = nt.math("MULTIPLY", val, streak)
    if name not in GROUND and name not in {"grass", "asphalt"}:
        ao = nt.n("ShaderNodeAmbientOcclusion", samples=8, i_Distance=1.2)
        val = nt.math("MULTIPLY", val, nt.maprange(ao.outputs["AO"], 0, 1, 0.35, 1.0))
    if name == "grass":
        c = nt.mix(nt.maprange(nt.noise(obj, 0.012, 5, 0.6), 0.5, 0.8, 0, 0.8),
                   _lin((0.16, 0.24, 0.09)), _lin((0.42, 0.40, 0.24)))
        c = nt.mix(nt.maprange(nt.noise(obj, 0.11, 3), 0.55, 0.75, 0, 0.6), c, _lin((0.36, 0.32, 0.22)))
    elif name in GROUND:
        c = nt.mix(nt.maprange(nt.noise(obj, 0.02, 5), 0.35, 0.65, 0, 1), base, _lin(tuple(x * 0.82 for x in col)))
    else:
        c = base
    c = nt.scale_val(c, val)

    # ---- dust settles on upward faces (cement plant: everything wears a pale film)
    if name in CONCRETE | METAL | PAINT:
        geo = nt.n("ShaderNodeNewGeometry")
        sep = nt.n("ShaderNodeSeparateXYZ")
        nt.l(geo.outputs["Normal"], sep.inputs[0])
        up = nt.maprange(sep.outputs["Z"], 0.55, 0.95, 0, 1)
        amt = 0.2 if name in PAINT else 0.4
        c = nt.mix(nt.math("MULTIPLY", up, nt.maprange(nt.noise(obj, 0.3, 4), 0.3, 0.7, amt * 0.5, amt)),
                   c, _lin((0.74, 0.71, 0.64)))
    # ---- rust blooms on exposed steel
    if name in RUSTY:
        rmask = nt.maprange(nt.noise(obj, 0.5, 8, 0.65), 0.6, 0.72, 0, 0.75)
        c = nt.mix(rmask, c, _lin((0.36, 0.18, 0.09)))
        bsdf.inputs["Metallic"].default_value = metal * 0.7

    # ---- optional CC0 photo texture, overlaid on the procedural colour
    normal_in = None
    ts = TEXSET.get(name)
    tex = _texset(root, ts[0]) if ts else None
    if tex:
        mp = nt.n("ShaderNodeMapping", i_Scale=(1 / ts[1],) * 3)
        nt.l(obj, mp.inputs["Vector"])
        d = _img(nt, tex["diff"], mp.outputs[0])
        bw = nt.n("ShaderNodeRGBToBW"); nt.l(d.outputs["Color"], bw.inputs[0])
        mu = _mean_lum(d.image)
        c = nt.mix(ts[2], c, nt.scale_val(c, nt.maprange(bw.outputs[0], mu - 0.3, mu + 0.3, 0.55, 1.45)), "MIX")
        # macro layer: same photo at ~7x tile, so aerial shots (texel < pixel) still get patchiness
        mp2 = nt.n("ShaderNodeMapping", i_Scale=(1 / (ts[1] * 7.3),) * 3, i_Rotation=(0, 0, 0.6))
        nt.l(obj, mp2.inputs["Vector"])
        d2 = _img(nt, tex["diff"], mp2.outputs[0])
        bw2 = nt.n("ShaderNodeRGBToBW"); nt.l(d2.outputs["Color"], bw2.inputs[0])
        k2 = 0.18 if name != "grass" else 0.12
        c = nt.scale_val(c, nt.maprange(bw2.outputs[0], mu - 0.25, mu + 0.25, 1 - k2, 1 + k2))
        if name in GROUND | {"grass", "asphalt"}:
            # take some real photo colour too (dirt patches in grass, fines in gravel)
            pc = nt.mix(0.5, d.outputs["Color"], d2.outputs["Color"])
            c = nt.mix(0.10 if name == "grass" else 0.22, c, nt.mix(0.5, pc, c, "MULTIPLY"))
        if "rough" in tex:
            rr = _img(nt, tex["rough"], mp.outputs[0], True)
            nt.l(nt.maprange(rr.outputs["Color"], 0, 1, rough - .25, min(1, rough + .1)), bsdf.inputs["Roughness"])
        if "nor" in tex:
            nn = _img(nt, tex["nor"], mp.outputs[0], True)
            nm = nt.n("ShaderNodeNormalMap", i_Strength=0.8)
            nt.l(nn.outputs["Color"], nm.inputs["Color"])
            normal_in = nm.outputs[0]
    else:
        nt.l(nt.maprange(nt.noise(obj, 0.8, 3), 0, 1, max(0, rough - .15), min(1, rough + .1)), bsdf.inputs["Roughness"])

    nt.l(c, bsdf.inputs["Base Color"])
    if name in PAINT:
        bsdf.inputs["Coat Weight"].default_value = 0.8
        bsdf.inputs["Roughness"].default_value = 0.35
        bsdf.inputs["Metallic"].default_value = 0.5 if name in {"car_silver", "car_grey", "tanker"} else 0.1

    # ---- bump + worn bevelled edges
    bev = nt.n("ShaderNodeBevel", samples=6, i_Radius=0.04)
    if normal_in is not None:
        nt.l(normal_in, bev.inputs["Normal"])
    bump = nt.n("ShaderNodeBump", i_Strength=0.12 if name not in GROUND | {"grass"} else 0.35, i_Distance=0.15)
    nt.l(nt.noise(obj, 3.0, 6), bump.inputs["Height"])
    nt.l(bev.outputs[0], bump.inputs["Normal"])
    nt.l(bump.outputs[0], bsdf.inputs["Normal"])
    nt.l(bsdf.outputs[0], out.inputs["Surface"])


def setup_hero(sc, root, sun_az=232.0, sun_el=24.0, exposure=-0.6, haze=0.00007, plumes=()):
    import addon_utils
    addon_utils.enable("cycles", default_set=True)
    for m in list(bpy.data.materials):
        hero_material(m, root)
    for ob in plumes:
        ob.visible_shadow = True

    # world: physical sky for lighting; HDRI clouds seen by camera only (if present)
    w = sc.world
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(sun_el)
    sky.sun_rotation = math.radians(90 - sun_az)
    sky.sun_disc = True
    sky.sun_size = math.radians(0.6)
    sky.air_density = 1.4
    sky.aerosol_density = 2.2
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.30
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    final = bg.outputs[0]
    hd = None
    hdir = root / "textures" / "hdri"
    if hdir.is_dir():
        hd = next((p for p in sorted(hdir.iterdir()) if p.suffix.lower() in (".exr", ".hdr")), None)
    if hd:
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(hd), check_existing=True)
        # rotate HDRI so its own sun sits at our sun azimuth (clouds lit from the right side)
        try:
            import numpy as np
            im = env.image
            wd, ht = im.size
            px = np.empty(wd * ht * 4, dtype=np.float32)
            im.pixels.foreach_get(px)
            lum = px.reshape(ht, wd, 4)[..., :3].sum(-1)
            u = (np.argmax(lum) % wd + 0.5) / wd
            th_h = (0.5 - u) * 2 * math.pi                  # Blender equirect: atan2(y,x) = (0.5-u)*2pi
            th_s = math.pi / 2 - math.radians(sun_az)       # compass az -> math angle from +x
            tco = nt.nodes.new("ShaderNodeTexCoord")
            mpn = nt.nodes.new("ShaderNodeMapping")
            mpn.inputs["Rotation"].default_value = (0, 0, th_h - th_s)
            nt.links.new(tco.outputs["Generated"], mpn.inputs["Vector"])
            nt.links.new(mpn.outputs[0], env.inputs["Vector"])
            print(f"hdri: sun at u={u:.3f}, rotated {math.degrees(th_h - th_s):.1f} deg")
        except Exception as e:
            print("hdri rotate skipped:", e)
        bg2 = nt.nodes.new("ShaderNodeBackground")
        bg2.inputs["Strength"].default_value = 1.3
        nt.links.new(env.outputs["Color"], bg2.inputs["Color"])
        lp = nt.nodes.new("ShaderNodeLightPath")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        nt.links.new(final, mx.inputs[1])
        nt.links.new(bg2.outputs[0], mx.inputs[2])
        final = mx.outputs[0]
    nt.links.new(final, out.inputs["Surface"])

    sun = bpy.data.objects.get("sun")
    if sun:
        from mathutils import Vector
        az, el = math.radians(sun_az), math.radians(sun_el)
        to_sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))
        sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
        sun.data.energy = 5.0
        sun.data.color = (1.0, 0.86, 0.70)       # low warm sun
        sun.data.angle = math.radians(0.8)

    # aerial perspective: bounded haze box (Cycles handles it; EEVEE world volume does not)
    if haze > 0:
        import bmesh
        me = bpy.data.meshes.new("haze")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bm.to_mesh(me); bm.free()
        hz = bpy.data.objects.new("haze", me)
        hz.scale = (6000, 6000, 900)
        hz.location = (0, 0, 449)
        sc.collection.objects.link(hz)
        hm = bpy.data.materials.new("haze")
        hm.use_nodes = True
        t = hm.node_tree
        t.nodes.clear()
        o = t.nodes.new("ShaderNodeOutputMaterial")
        v = t.nodes.new("ShaderNodeVolumePrincipled")
        v.inputs["Color"].default_value = (0.78, 0.84, 0.95, 1)
        v.inputs["Density"].default_value = haze
        v.inputs["Anisotropy"].default_value = 0.55
        t.links.new(v.outputs[0], o.inputs["Volume"])
        me.materials.append(hm)
        hz.visible_shadow = False

    r = sc.render
    r.engine = "CYCLES"
    cy = sc.cycles
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for t in ("CUDA",):   # OptiX crashes on the GTX 1650 (no RT cores); CUDA is stable
            try:
                prefs.compute_device_type = t
                prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == t
                    cy.device = "GPU"
                    break
            except Exception:
                continue
    except Exception as e:
        print("gpu setup:", e)
    cy.samples = 128
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.use_denoising = True
    try:
        cy.denoiser = "OPENIMAGEDENOISE"
        cy.denoising_use_gpu = False      # GPU OIDN runs out of the 1650's 4 GB next to the scene
    except Exception:
        pass
    # interactive viewport: denoised, capped samples, so orbiting in Rendered mode clears in ~1-2 s
    for k, v in (("use_preview_denoising", True), ("preview_denoiser", "OPENIMAGEDENOISE"),
                 ("preview_samples", 48), ("preview_denoising_start_sample", 1), ("preview_adaptive_threshold", 0.1),
                 ("use_preview_adaptive_sampling", True)):
        try:
            setattr(cy, k, v)
        except Exception:
            pass
    for k, v in (("max_bounces", 6), ("diffuse_bounces", 3), ("glossy_bounces", 3), ("transmission_bounces", 4),
                 ("volume_bounces", 0), ("transparent_max_bounces", 8), ("caustics_reflective", False),
                 ("caustics_refractive", False), ("sample_clamp_indirect", 8.0), ("volume_step_rate", 4.0),
                 ("volume_max_steps", 96)):
        try:
            setattr(cy, k, v)
        except Exception:
            pass
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except Exception:
        sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = exposure
