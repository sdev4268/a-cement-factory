# Viewer

This folder is the whole website. It's self-contained, so GitHub Pages deploys it as-is.

    cd viewer
    python -m http.server 8770

Open http://localhost:8770 (three.js and fonts load from CDNs).

| Path | Contents |
|---|---|
| `index.html`, `css/style.css` | Page shell: sidebar, guide drawer, HUD, loader |
| `js/app.js` | 3D scene, camera modes, markers, minimap, baked lighting, GTA look |
| `js/content.js` | All text: guide chapters, equipment cards, chemistry, story |
| `data/` | `plant_layout.json` + `process_flow.json`, copied by `tools/sync_site.py` |
| `assets/model/` | `plant_baked.glb` (lightmap UVs) and `plant.glb` (fallback) |
| `assets/lm_*.jpg`, `lightmaps.json` | Baked Cycles lighting (`tools/bake_lightmaps.py`) |
| `assets/tex/`, `sky_2k.hdr` | CC0 photo textures + HDRI sky |
| `assets/img/` | Hero renders + the GTA VI frame |

After rebuilding or re-baking the model, run `python tools/sync_site.py` from the project root.
