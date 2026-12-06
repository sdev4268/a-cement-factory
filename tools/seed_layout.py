"""One-time seed: pixel picks on v2 overview -> plant_layout.json.

After the first run, plant_layout.json is the single source of truth.
Edit the JSON for iterations; only re-run this with --force to start over.
Pixel space = sat/v2_tiles/v2_tiles/00_overview.jpg (2000 x 953). See notes/ref_catalog.md.
"""
import json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "plant_layout.json"
S = 0.33            # m per overview px
OFFSET = 63.0       # heading of v2 screen-up, deg
ORIGIN = (690, 490) # Line 1 kiln inlet, ov px


def w(px, py):
    """ov px -> world metres (+x east, +y north)."""
    dx, dy = px - ORIGIN[0], py - ORIGIN[1]
    a = math.radians(OFFSET)
    # screen right -> heading OFFSET+90, screen down -> heading OFFSET+180
    rx, ry = math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)
    dxw, dyw = math.sin(a + math.pi), math.cos(a + math.pi)
    return [round(S * (dx * rx + dy * dxw), 1), round(S * (dx * ry + dy * dyw), 1)]


def rot_screen(bearing_deg):
    """Screen bearing of an object's local +x axis -> world rotation (deg CCW from east)."""
    return round(90.0 - (bearing_deg + OFFSET), 1)


GRID = rot_screen(90.0)  # objects aligned with the v2 screen axes (plant grid) = -63


def seg_bearing(p0, p1):
    return math.degrees(math.atan2(p1[0] - p0[0], -(p1[1] - p0[1])))


units = []


def U(id, type, px, dims, h, rot=GRID, src=(), conf="med", connects=(), sub=None, note=None, **extra):
    u = {"id": id, "type": type}
    if sub:
        u["subtype"] = sub
    u.update({
        "position_m": w(*px), "dims_m": dims, "height_m": h, "rotation_deg": rot,
        "connects_to": list(connects), "source_images": list(src), "confidence": conf,
        "px_v2": list(px),
    })
    u.update(extra)
    if note:
        u["notes"] = note
    units.append(u)


def LINE(id, type, p0, z0, p1, z1, width, src=(), conf="med", connects=(), sub=None, note=None, **extra):
    a, b = w(*p0), w(*p1)
    mid = [round((a[0] + b[0]) / 2, 1), round((a[1] + b[1]) / 2, 1)]
    length = round(math.dist(a, b), 1)
    u = {"id": id, "type": type}
    if sub:
        u["subtype"] = sub
    u.update({
        "position_m": mid, "dims_m": [length, width], "height_m": max(z0, z1),
        "rotation_deg": rot_screen(seg_bearing(p0, p1)),
        "p0_m": a + [z0], "p1_m": b + [z1],
        "connects_to": list(connects), "source_images": list(src), "confidence": conf,
        "px_v2": [list(p0), list(p1)],
    })
    u.update(extra)
    if note:
        u["notes"] = note
    units.append(u)


TOP = ["v2", "v1"]

# ---------------- Kiln lines ----------------
U("preheater_2", "preheater", (645, 300), [30, 26], 115, src=TOP + ["v4", "v6", "ref_03", "ref_09", "ref_05"],
  conf="med", connects=["kiln_2", "raw_mill_2"], stages=5, strings=2, calciner=True,
  note="Line 2 (newer, taller). Twin-string cyclones + rust-coloured riser/calciner top visible in v2 and v6. Height is a typical-size estimate checked against obliques.")
LINE("kiln_2", "kiln", (700, 368), 12.0, (842, 404), 9.0, 4.2, src=TOP + ["notes/grid/z_kiln2end.jpg"],
     conf="high", connects=["cooler_2"], dia_m=4.2, tyres=3,
     note="Reddish shell with tyres clearly visible top-down. Visible length ~48 m; height of axis estimated.")
U("cooler_2", "cooler", (879, 393), [20, 25], 22, src=TOP + ["notes/grid/z_kiln2end.jpg"], conf="med",
  connects=["conv_main_ns"], note="Clad building at kiln-2 discharge end.")
U("kiln2_shelter", "building", (793, 380), [38, 12], 14, rot=rot_screen(seg_bearing((735, 362), (850, 398))),
  sub="open_shed", src=TOP, conf="low", note="Long roof alongside kiln 2; function unclear.")

U("preheater_1", "preheater", (630, 500), [26, 24], 95, src=TOP + ["v4", "v6", "ref_03", "ref_10"],
  conf="med", connects=["kiln_1", "raw_mill_1"], stages=4, strings=1, calciner=False,
  note="Line 1 (1986). Cyclones laid out in a row in v2. Shorter than Line 2 in v6/ref_03.")
LINE("kiln_1", "kiln", (690, 490), 11.0, (880, 517), 8.0, 4.0, src=TOP + ["notes/grid/z_kiln1end.jpg"],
     conf="low", connects=["cooler_1"], dia_m=4.0, tyres=3,
     note="Runs under a long gable shelter, shell not directly visible. Axis follows the shelter roof. ORIGIN = this p0.")
U("kiln1_shelter", "building", (810, 500), [63, 15], 16, rot=rot_screen(seg_bearing((715, 478), (905, 520))),
  sub="open_shed", src=TOP + ["notes/grid/z_kiln1end.jpg"], conf="med", note="Long gable roof over kiln 1.")
U("cooler_1", "cooler", (900, 522), [16, 18], 18, src=TOP, conf="low", connects=["conv_main_ns"])

U("raw_mill_2", "building", (525, 320), [14, 14], 45, sub="vertical_roller_mill", src=TOP + ["ref_08"], conf="med",
  connects=["preheater_2"], note="Round separator top with Y-ducts (matches ref_08 drone view).")
U("raw_mill_1", "building", (540, 520), [14, 14], 40, sub="vertical_roller_mill", src=TOP, conf="low",
  connects=["preheater_1"])
U("white_box", "building", (636, 617), [20, 26], 45, src=TOP + ["v4", "ref_05", "v6"], conf="med",
  sub="process_building", note="Tall plain white box south of Line 1 tower. Probably raw-mill/baghouse house.")
U("ph2_aux_bldg", "building", (663, 250), [24, 16], 25, src=TOP, conf="low")

# ---------------- Power block ----------------
U("stack", "stack", (228, 612), [13, 8], 135, rot=0, src=TOP + ["v3", "v5", "ref_02", "ref_08", "ref_10", "ref_12", "ref_13", "ref_18"],
  conf="med", connects=[], base_d=13, top_d=8,
  note="Plain concrete chimney. Footprint from v2 (top ring) adjusted toward hall edge. Height estimated: well above every tower in refs 08/12/13.")
U("power_boiler_esp", "building", (450, 642), [46, 35], 30, sub="power_plant_boiler_esp",
  src=TOP + ["ref_05", "ref_02", "v3", "v4"], conf="med", connects=["flue_duct", "substation"],
  note="Ribbed roof with rusty trusses; hoppers visible from the south (ref_05). Captive coal power block.")
LINE("flue_duct", "conveyor", (380, 620), 24.0, (240, 612), 24.0, 4.5, sub="duct", src=TOP + ["v3"],
     conf="med", connects=["stack"], note="Round duct bridge ESP -> stack, visible in v2/v3.")
U("substation", "substation", (1088, 748), [87, 35], 12, src=TOP + ["v4", "ref_16"], conf="high")

# ---------------- Storage halls / coal ----------------
_hall_top, _hall_bot = (162, 380), (19, 1399)
LINE("long_hall", "shed", _hall_top, 0, _hall_bot, 0, 42, sub="gable_hall", src=TOP + ["R3", "v3", "v5", "ref_08"],
     conf="high", connects=["conv_hall_rawmill_a", "conv_hall_rawmill_b", "conv_hall_line1"],
     ridge_height_m=24, note="Length 339.5 m and axis 251 deg from R3 ruler. Raw-material storage ('Cement Plant Warehouse' label in v5).")
units[-1]["height_m"] = 24
U("west_storage_shed", "shed", (440, 187), [39, 61], 28, sub="gable_hall", src=TOP + ["v4", "v7"], conf="med",
  note="Large gable building NNW of Line 2 tower. Additive/gypsum storage (function guessed).")
U("coal_shed", "shed", (845, -25), [75, 38], 24, rot=round(90 - 116, 1), sub="aframe",
  src=["v2", "R1", "R2", "ref_13", "ref_18", "v5", "v7"], conf="low",
  connects=["transfer_tower"], note="Red steel A-frame trusses over black coal pile, tripper gallery on ridge. Centre is off the top of v2; placed from R1/R2 offsets to the transfer tower (59-89 m, heading 1-19 deg). Long axis 116 deg from v2 roof edge + R2.")
U("transfer_tower", "building", (987, 137), [9, 13], 35, sub="transfer_tower", src=TOP + ["R2", "v3", "v4", "ref_01", "ref_17"],
  conf="high", connects=["conv_main_ns", "conv_east_gallery", "conv_ne"])
U("coal_mill_bldg", "building", (998, 344), [24, 35], 45, src=TOP + ["v4", "ref_01", "ref_17"], conf="low",
  note="Tall grey clad box next to the coal yard. Function guessed (coal mill).")
U("east_gable_bldg", "building", (1076, 346), [25, 18], 20, src=TOP, conf="low")

# ---------------- Finish mills ----------------
U("finish_mill_a", "building", (807, 640), [51, 40], 38, src=TOP + ["v4", "ref_05"], conf="med", sub="cement_mill_hall")
U("finish_mill_b", "building", (833, 750), [78, 33], 24, src=TOP + ["v4"], conf="med", sub="cement_mill_hall")
U("finish_mill_c", "building", (921, 647), [29, 32], 30, src=TOP + ["v4", "ref_16"], conf="med", sub="cement_mill_hall")

# ---------------- Silos ----------------
U("silo_s1", "silo", (1149, 418), [26, 26], 55, rot=0, src=TOP + ["v4", "v5", "v6", "ref_01", "ref_17"], conf="med",
  connects=["conv_s1_to_group"], dia_m=26, cone=False, note="Clinker silo with roof structure; fed by truss conveyor from the west.")
for i, (sid, px, d, h) in enumerate([("silo_g1", (1237, 510), 21, 50), ("silo_g2", (1300, 510), 19, 50),
                                    ("silo_g3", (1232, 567), 20, 50), ("silo_g4", (1290, 569), 18, 50)]):
    U(sid, "silo", px, [d, d], h, rot=0, src=TOP + ["v5", "v6", "ref_14", "ref_15"], conf="med", dia_m=d, cone=False,
      connects=["bulk_terminal"], note="Cement silo, 2x2 cluster.")
U("silo_s2", "silo", (1384, 459), [23, 23], 60, rot=0, src=TOP + ["v4", "v6", "ref_15"], conf="med", dia_m=23, cone=False,
  connects=["bulk_terminal"])
U("silo_s5", "silo", (1375, 611), [24, 24], 58, rot=0, src=TOP + ["v4", "v5"], conf="med", dia_m=24, cone=False,
  connects=["bulk_terminal"])
U("twin_silo_a", "silo", (1000, 591), [8.5, 8.5], 45, rot=0, src=TOP + ["v4", "ref_16", "ref_02"], conf="med", dia_m=8.5, cone=True)
U("twin_silo_b", "silo", (1027, 591), [8.5, 8.5], 45, rot=0, src=TOP + ["v4", "ref_16", "ref_02"], conf="med", dia_m=8.5, cone=True)
U("clarifier", "silo", (1154, 666), [17, 17], 4, rot=0, sub="open_tank", src=TOP + ["v5"], conf="high", dia_m=17, cone=False)
U("small_tank", "silo", (1057, 658), [7, 7], 8, rot=0, sub="tank", src=TOP, conf="med", dia_m=7, cone=False)
U("dust_collector", "dust_collector", (1330, 672), [10, 6], 32, src=["ref_04", "v2", "v5"], conf="low",
  note="Twin-cone collector on blue steel frame (ref_04). Position = lattice structure near the silo group; guess.")

# ---------------- Despatch / admin ----------------
U("bulk_terminal", "building", (1490, 561), [59, 62], 14, sub="multi_gable_hall", src=TOP + ["v3", "v5"], conf="high",
  note="'Cemex Brooksville South Cement Bulk' label. Packing/bulk loading.")
U("bulk_office", "building", (1621, 529), [13, 15], 8, src=TOP, conf="med")
U("silo_yard_shed", "building", (1379, 515), [9, 9], 6, src=TOP, conf="low")
U("clarifier_bldg", "building", (1117, 662), [8, 13], 8, src=TOP, conf="med")
U("admin_office", "building", (323, 920), [18, 7], 6, src=TOP + ["v7"], conf="med")
U("maint_shed", "building", (358, 862), [15, 7], 6, src=TOP, conf="med")
U("warehouse_s", "building", (497, 874), [12, 12], 7, src=TOP, conf="med")
U("reservoir", "silo", (1819, -50), [35, 35], 3, rot=0, sub="open_tank_red_rim", src=["v1", "v3", "v4", "v7"], conf="low",
  dia_m=35, cone=False, note="Circular pond with red rim, NE of the plant. Converted from v1 coordinates.")

# ---------------- Conveyors ----------------
CV = TOP + ["ref_02", "ref_03", "ref_18"]
LINE("conv_quarry_trestle", "conveyor", (232, -182), 6.0, (700, 6), 22.0, 3.5, src=["v2", "R2", "v3"], conf="low",
     connects=["conv_quarry_bridge"], note="Long straight incoming conveyor from the NW (R2: ~264 m total). Far end off-frame.")
LINE("conv_quarry_bridge", "conveyor", (700, 6), 22.0, (974, 116), 32.0, 3.5, sub="bridge_on_piers",
     src=["v2", "ref_01", "ref_17", "v3", "v4"], conf="low", connects=["transfer_tower"],
     note="Elevated gallery on concrete piers over the coal yard (refs 01/17).")
LINE("conv_main_ns", "conveyor", (987, 157), 32.0, (921, 594), 28.0, 3.5, src=CV + ["R2"], conf="high",
     connects=["finish_mill_c"], note="R2 ruler runs along this gallery (248 deg).")
LINE("conv_east_gallery", "conveyor", (1000, 222), 20.0, (1256, 215), 22.0, 3.0, src=TOP, conf="med",
     connects=["conv_s_feed"])
LINE("conv_s_feed", "conveyor", (1256, 230), 22.0, (1192, 480), 50.0, 3.0, src=TOP, conf="med", connects=["silo_g1"])
LINE("conv_ne", "conveyor", (1004, 122), 30.0, (1083, 306), 18.0, 2.5, src=TOP, conf="med", connects=["east_gable_bldg"])
LINE("conv_coal_to_kilns", "conveyor", (764, 262), 15.0, (956, 188), 32.0, 3.0, src=TOP + ["ref_18"], conf="med",
     connects=["transfer_tower"])
LINE("conv_s1_feed", "conveyor", (960, 420), 35.0, (1112, 428), 55.0, 4.0, src=TOP + ["ref_01", "ref_17"], conf="high",
     connects=["silo_s1"], note="Big truss gallery to the clinker silo top.")
LINE("conv_s1_to_group", "conveyor", (1153, 426), 55.0, (1200, 505), 50.0, 3.0, src=TOP, conf="med", connects=["silo_g1"])
LINE("conv_s2_feed", "conveyor", (1300, 520), 40.0, (1365, 468), 60.0, 3.0, src=TOP + ["v6"], conf="med", connects=["silo_s2"])
LINE("conv_hall_rawmill_a", "conveyor", (205, 335), 15.0, (520, 345), 25.0, 3.0, src=TOP, conf="med", connects=["raw_mill_2"])
LINE("conv_hall_rawmill_b", "conveyor", (205, 355), 12.0, (560, 385), 20.0, 3.0, src=TOP, conf="med", connects=["raw_mill_2"])
LINE("conv_hall_line1", "conveyor", (297, 394), 10.0, (564, 577), 30.0, 3.0, src=TOP, conf="med", connects=["raw_mill_1"])
LINE("conv_hall_west", "conveyor", (100, 745), 8.0, (0, 728), 8.0, 2.5, src=TOP, conf="low", note="Leaves frame to the NNW.")

# ---------------- Rail / quarry kit ----------------
LINE("rail_siding", "rail", (600, -330), 0, (1300, -60), 0, 4, src=["v3", "v4", "v7", "ref_10", "ref_04"], conf="low",
     hopper_cars=18, note="Hopper cars seen on far horizon (v3/v4) and by the plant (ref_10). Position is a guess NE of the coal yard.")
U("crusher_quarry", "building", (1990, 250), [14, 10], 15, sub="crusher", src=["ref_07", "R2", "v2"], conf="low",
  connects=["conv_quarry_trestle"], note="Representative primary crusher at the ESE quarry edge.")

# ---------------- Terrain ----------------
def poly(pts):
    return [w(*p) for p in pts]

terrain = {
    "ground_extent_m": [-900, -700, 900, 700],
    "roads": [{"id": "cement_plant_rd", "width_m": 22,
               "path_m": poly([(-200, 1240), (400, 1100), (900, 955), (1350, 805), (2000, 632), (2600, 470)]),
               "source_images": ["v2", "R1", "R2"], "confidence": "high"}],
    "water_channels": [{"id": "canal", "width_m": 12,
                        "path_m": poly([(900, 250), (1000, 265), (1150, 280), (1300, 300), (1400, 310), (1550, 330),
                                        (1660, 345), (1700, 380), (1730, 480), (1760, 560), (1790, 600), (1850, 615), (1950, 600)]),
                        "source_images": ["v2", "v1", "ref_15"], "confidence": "high"},
                       {"id": "ditch_parking", "width_m": 6,
                        "path_m": poly([(310, 805), (400, 812), (480, 830), (560, 845), (600, 850)]),
                        "source_images": ["v2"], "confidence": "high"}],
    "lakes": [{"id": "quarry_lake_s", "center_m": w(2250, 1090), "radii_m": [140, 95], "rotation_deg": GRID,
               "source_images": ["R2", "v7", "v6", "ref_08"], "confidence": "low",
               "notes": "Turquoise flooded quarry SSW across the road. Converted from R2 offsets."},
              {"id": "quarry_lake_w", "center_m": w(-500, 1400), "radii_m": [220, 120], "rotation_deg": GRID,
               "source_images": ["v6", "ref_08", "ref_15"], "confidence": "low",
               "notes": "Larger lakes seen behind the hall in v6/ref_08. Position is a rough guess."}],
    "quarry_pits": [{"id": "quarry_east", "center_m": w(1990, 380), "dims_m": [160, 120], "depth_m": 12,
                     "rotation_deg": GRID, "source_images": ["v2", "R1", "R2", "ref_07"], "confidence": "low"}],
    "paved_areas": [{"id": "main_parking", "center_m": w(460, 735), "dims_m": [100, 38], "rotation_deg": GRID,
                     "source_images": ["v2"], "confidence": "high"},
                    {"id": "coal_yard", "center_m": w(860, 90), "dims_m": [110, 80], "rotation_deg": GRID,
                     "material": "coal", "source_images": ["v2", "ref_01", "ref_13"], "confidence": "med"},
                    {"id": "process_yard", "center_m": w(800, 450), "dims_m": [260, 330], "rotation_deg": GRID,
                     "material": "limestone_dust", "source_images": ["v2"], "confidence": "med"}],
}

layout = {
    "meta": {
        "plant": "CEMEX Brooksville South Cement Plant",
        "address": "10311 Cement Plant Rd, Brooksville, FL 34601",
        "latlon_approx": [28.582, -82.431],
        "frame": "origin = Line 1 kiln inlet; +x east, +y north; z up; metres",
        "calibration": {"image": "sat/v2_tiles/v2_tiles/00_overview.jpg", "m_per_px": S,
                        "screen_up_heading_deg": OFFSET, "origin_px": list(ORIGIN)},
        "rotation_convention": "rotation_deg = local +x axis angle CCW from east. Plant grid (v2 screen axes) = %.1f deg." % GRID,
        "units_note": "dims_m = [length along local x, width along local y]; for conveyors/kilns/rail p0_m/p1_m = [x,y,z].",
    },
    "open_questions": [
        "Line 1 vs Line 2 assignment: north tower (twin-string, rust riser) taken as Line 2. Swap if you know otherwise.",
        "Exact stack height (135 m assumed) and preheater heights (115 / 95 m) are estimates, not measured.",
        "Coal A-frame shed centre is off the edge of v2; placed from R1/R2 offsets (low confidence).",
        "Rail siding, quarry lakes and crusher positions are rough (outside the detailed imagery).",
        "Kiln 1 shell is hidden under a roof; axis inferred from the shelter.",
    ],
    "units": units,
    "terrain": terrain,
}

if __name__ == "__main__":
    if OUT.exists() and "--force" not in sys.argv:
        sys.exit(f"{OUT} exists; it is the source of truth now. Use --force to re-seed.")
    OUT.write_text(json.dumps(layout, indent=2))
    print(f"wrote {OUT} with {len(units)} units")
