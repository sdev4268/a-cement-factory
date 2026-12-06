"""Side-by-side: reference (left) vs render (right) for every camera with a ref.

python tools/compare.py it01  -> renders/it01/compare_<cam>.jpg + renders/it01/contact_sheet.jpg
python tools/compare.py it06 --before it03  -> three panels: reference | before | now, plus compare_all.jpg
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parent.parent
it = sys.argv[1] if len(sys.argv) > 1 else "it01"
before = sys.argv[sys.argv.index("--before") + 1] if "--before" in sys.argv else None
RD = ROOT / "renders" / it
cams = {k: v for k, v in json.loads((ROOT / "cameras.json").read_text()).items() if not k.startswith("_")}
font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 26)
H = 700
pairs = []
for name, c in cams.items():
    rp = RD / f"{name}.png"
    if not rp.exists():
        continue
    ren = Image.open(rp).convert("RGB")
    ren = ren.resize((int(ren.width * H / ren.height), H))
    if c.get("ref"):
        ref = Image.open(ROOT / c["ref"]).convert("RGB")
        if c.get("ref_crop"):
            ref = ref.crop(tuple(c["ref_crop"]))
        ref = ref.resize((int(ref.width * H / ref.height), H))
        panels = [(ref, f"REFERENCE  {c['ref']}")]
        bp = ROOT / "renders" / before / f"{name}.png" if before else None
        if bp and bp.exists():
            b = Image.open(bp).convert("RGB")
            panels.append((b.resize((int(b.width * H / b.height), H)), f"BEFORE  {before}/{name}"))
        panels.append((ren, f"{'NOW' if before else 'RENDER'}  {it}/{name}"))
        out = Image.new("RGB", (sum(p.width for p, _ in panels) + 12 * (len(panels) - 1), H + 44), "white")
        d = ImageDraw.Draw(out)
        x = 0
        for im, label in panels:
            out.paste(im, (x, 44)); d.text((x + 8, 8), label, fill="black", font=font)
            x += im.width + 12
        out.save(RD / f"compare_{name}.jpg", quality=88)
        pairs.append(out)
# contact sheet of the plain obliques
obl = [Image.open(RD / f"obl_{d}.png").convert("RGB") for d in "NESW" if (RD / f"obl_{d}.png").exists()]
if obl:
    w, h = obl[0].width // 2, obl[0].height // 2
    sheet = Image.new("RGB", (w * 2 + 8, h * 2 + 8), "white")
    for i, im in enumerate(obl):
        im = im.resize((w, h))
        sheet.paste(im, ((i % 2) * (w + 8), (i // 2) * (h + 8)))
        ImageDraw.Draw(sheet).text(((i % 2) * (w + 8) + 10, (i // 2) * (h + 8) + 8),
                                   f"camera {'NESW'[i]} of plant, 45 deg", fill="white", font=font, stroke_width=2, stroke_fill="black")
    sheet.save(RD / "obliques_NESW.jpg", quality=88)
if pairs and before:   # one tall sheet with every comparison, scaled to a common width
    Wd = 2400
    rows = [p.resize((Wd, int(p.height * Wd / p.width))) for p in pairs]
    sheet = Image.new("RGB", (Wd, sum(r.height for r in rows) + 16 * (len(rows) - 1)), "white")
    y = 0
    for r_ in rows:
        sheet.paste(r_, (0, y)); y += r_.height + 16
    sheet.save(RD / "compare_all.jpg", quality=85)
print("wrote", len(pairs), "comparisons")
