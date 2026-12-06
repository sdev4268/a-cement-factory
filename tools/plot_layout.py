"""Top-down review plot of plant_layout.json.

Left: world frame (+x east, +y north). Right: same footprints projected back onto v2 overview.
Usage: python tools/plot_layout.py [out.png]
"""
import json, math, sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Ellipse, Patch
from matplotlib.lines import Line2D
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
L = json.loads((ROOT / "plant_layout.json").read_text())
cal = L["meta"]["calibration"]
S, OFF, O = cal["m_per_px"], math.radians(cal["screen_up_heading_deg"]), cal["origin_px"]

# world -> ov px (inverse of seed transform)
R = (math.sin(OFF + math.pi / 2), math.cos(OFF + math.pi / 2))   # world dir of screen +x
D = (math.sin(OFF + math.pi), math.cos(OFF + math.pi))           # world dir of screen +y (down)
def to_px(x, y):
    return (O[0] + (x * R[0] + y * R[1]) / S, O[1] + (x * D[0] + y * D[1]) / S)

# validated default categorical palette, fixed order (dataviz references/palette.md)
SLOT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
NEUTRAL, LINEINK, TEXT, MUTED = "#b9b9b9", "#555555", "#1f1f1f", "#6b6b6b"
STYLE = {  # type -> (fill, label)
    "preheater": (SLOT[0], "Preheater tower"), "kiln": (SLOT[1], "Rotary kiln"), "cooler": (SLOT[2], "Clinker cooler"),
    "silo": (SLOT[3], "Silo / tank"), "stack": (SLOT[7], "Stack"), "shed": (SLOT[4], "Storage shed / hall"),
    "substation": (SLOT[6], "Substation"), "dust_collector": (SLOT[5], "Dust collector"),
    "building": (NEUTRAL, "Building"), "conveyor": (LINEINK, "Conveyor / duct"), "rail": ("#8a6d3b", "Rail siding"),
}
CONF_ALPHA = {"high": 0.95, "med": 0.75, "low": 0.45}


def rect(cx, cy, l, w, rot):
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    return [(cx + dx * c - dy * s, cy + dx * s + dy * c) for dx, dy in
            [(-l / 2, -w / 2), (l / 2, -w / 2), (l / 2, w / 2), (-l / 2, w / 2)]]


def draw(ax, T, label=True, fs=6.5):
    t = L["terrain"]
    for lk in t["lakes"]:
        cx, cy = lk["center_m"]
        pts = [T(cx + lk["radii_m"][0] * math.cos(q) * math.cos(math.radians(lk["rotation_deg"])) - lk["radii_m"][1] * math.sin(q) * math.sin(math.radians(lk["rotation_deg"])),
                 cy + lk["radii_m"][0] * math.cos(q) * math.sin(math.radians(lk["rotation_deg"])) + lk["radii_m"][1] * math.sin(q) * math.cos(math.radians(lk["rotation_deg"])))
               for q in [i * math.pi / 30 for i in range(60)]]
        ax.add_patch(Polygon(pts, closed=True, fc="#7fd1cf", ec="none", alpha=0.6, zorder=1))
    for q in t["quarry_pits"]:
        ax.add_patch(Polygon([T(*p) for p in rect(*q["center_m"], *q["dims_m"], q["rotation_deg"])], fc="#efeadf", ec="#bfb6a3", lw=1, ls="--", zorder=1))
    for pa in t["paved_areas"]:
        fc = {"coal": "#3a3a3a"}.get(pa.get("material"), "#e4e4e4")
        ax.add_patch(Polygon([T(*p) for p in rect(*pa["center_m"], *pa["dims_m"], pa["rotation_deg"])], fc=fc, ec="none", alpha=0.35, zorder=1))
    for r in t["roads"]:
        xs, ys = zip(*[T(*p) for p in r["path_m"]]); ax.plot(xs, ys, color="#9a9a9a", lw=5, solid_capstyle="round", zorder=1)
    for wc in t["water_channels"]:
        xs, ys = zip(*[T(*p) for p in wc["path_m"]]); ax.plot(xs, ys, color="#4fb7c9", lw=3, solid_capstyle="round", zorder=1)

    for u in L["units"]:
        fc, _ = STYLE[u["type"]]; al = CONF_ALPHA[u["confidence"]]
        ls = "--" if u["confidence"] == "low" else "-"
        if "p0_m" in u:
            a, b = T(*u["p0_m"][:2]), T(*u["p1_m"][:2])
            if u["type"] == "shed":  # long hall as a footprint
                ax.add_patch(Polygon([T(*p) for p in rect(*u["position_m"], *u["dims_m"], u["rotation_deg"])], fc=fc, ec="white", lw=1.5, alpha=al, zorder=3))
            else:
                lw = {"kiln": 4, "rail": 2.5}.get(u["type"], 2)
                ax.plot([a[0], b[0]], [a[1], b[1]], color=fc, lw=lw, ls=ls, alpha=max(al, 0.7), solid_capstyle="round", zorder=5 if u["type"] == "kiln" else 4)
            mid = T(*u["position_m"])
        elif u["type"] in ("silo", "stack"):
            d = u.get("dia_m", u["dims_m"][0]); c = T(*u["position_m"])
            r = d / 2 if T is IDENT else d / 2 / S
            ax.add_patch(Circle(c, r, fc=fc, ec="white", lw=1.5, alpha=al, ls=ls, zorder=4)); mid = c
        else:
            ax.add_patch(Polygon([T(*p) for p in rect(*u["position_m"], *u["dims_m"], u["rotation_deg"])], fc=fc, ec="white", lw=1.5, alpha=al, ls=ls, zorder=3))
            mid = T(*u["position_m"])
        if label and u["type"] not in ("conveyor",):
            ax.annotate(u["id"], mid, fontsize=fs, color=TEXT, ha="center", va="center", zorder=8,
                        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.7))


IDENT = lambda x, y: (x, y)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(22, 11), gridspec_kw=dict(width_ratios=[1, 1.25]))
fig.patch.set_facecolor("white")

draw(a1, IDENT)
a1.plot(0, 0, marker="+", ms=14, mew=2, color=TEXT, zorder=9)
a1.annotate("origin = Line 1 kiln inlet", (0, 0), (12, -14), textcoords="offset points", fontsize=8, color=TEXT)
a1.set_aspect("equal"); a1.set_xlim(-420, 420); a1.set_ylim(-360, 330)
a1.grid(color="#ececec", lw=0.8); a1.set_axisbelow(True)
for s in a1.spines.values(): s.set_color("#cfcfcf")
a1.tick_params(colors=MUTED, labelsize=8)
a1.set_xlabel("x (m, east)", color=MUTED); a1.set_ylabel("y (m, north)", color=MUTED)
a1.set_title("Plan, world frame (north up)", loc="left", fontsize=12, color=TEXT)
a1.annotate("N", (390, 290), fontsize=12, ha="center", color=TEXT, weight="bold")
a1.annotate("", (390, 285), (390, 245), arrowprops=dict(arrowstyle="-|>", color=TEXT, lw=1.5))

Image.MAX_IMAGE_PIXELS = None
img = Image.open(ROOT / "sat" / "v2.jpg").resize((2000, 953))
a2.imshow(img, extent=(0, img.width, img.height, 0))
draw(a2, to_px, fs=6)
a2.set_xlim(0, img.width); a2.set_ylim(img.height, -120); a2.set_aspect("equal"); a2.axis("off")
a2.set_title("Same footprints over v2 (the image they were picked from)", loc="left", fontsize=12, color=TEXT)

handles = [Patch(fc=c, ec="none", label=l) for t, (c, l) in STYLE.items() if t not in ("conveyor", "rail")]
handles += [Line2D([], [], color=LINEINK, lw=2, label="Conveyor / duct"), Line2D([], [], color="#8a6d3b", lw=2.5, label="Rail siding"),
            Patch(fc="#999999", alpha=0.95, label="confidence high"), Patch(fc="#999999", alpha=0.45, ls="--", ec="#666", label="confidence low (dashed)")]
fig.legend(handles=handles, loc="lower center", ncol=7, frameon=False, fontsize=9)
fig.suptitle("CEMEX Brooksville South: plant_layout.json (iteration 0)", x=0.01, ha="left", fontsize=15, color=TEXT)
plt.tight_layout(rect=(0, 0.06, 1, 0.96))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "notes" / "layout_topdown.png"
fig.savefig(out, dpi=110)
print(out)
