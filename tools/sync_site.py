"""Copy everything the web viewer needs into viewer/ so that folder deploys on its own (GitHub Pages).

    python tools/sync_site.py

Copies plant_layout.json + process_flow.json -> viewer/data/, and the baked glb -> viewer/assets/model/.
Run it after build_plant.py / tools/bake_lightmaps.py.
"""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "viewer"
(V / "data").mkdir(exist_ok=True)
(V / "assets" / "model").mkdir(parents=True, exist_ok=True)

for n in ("plant_layout.json", "process_flow.json"):
    shutil.copy2(ROOT / n, V / "data" / n)
for src, dst in (("out/cemex_brooksville_baked.glb", "assets/model/plant_baked.glb"),
                 ("out/cemex_brooksville.glb", "assets/model/plant.glb")):
    if (ROOT / src).exists():
        shutil.copy2(ROOT / src, V / dst)
        print(f"{src} -> viewer/{dst} ({(V / dst).stat().st_size / 1e6:.1f} MB)")
print("synced viewer/data")
