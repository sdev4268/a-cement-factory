# CHANGELOG

## Iteration 0 — 2026-12-05 — survey + layout (steps 1–2)
- Copied refs/ and sat/ into the project; unzipped tile sets (nested at `sat/vN_tiles/vN_tiles/`).
- Calibrated v2 top-down: 0.33 m/px (overview space), screen-up = 63° heading, verified against R2/R3 rulers and shadow direction. Details in `notes/ref_catalog.md`.
- `tools/seed_layout.py` picked 61 units in v2 pixel space and wrote `plant_layout.json` (one-time seed; the JSON is the source of truth from here on).
- JSON edit: removed `process_yard` paved patch, shrank `coal_yard` to 80x50 m.
- `notes/process_flow.md` BFD; `notes/layout_topdown.png` review plot (`tools/plot_layout.py`).
- Open questions listed in `plant_layout.json -> open_questions`.

## Iteration 1 — steps 3–4 (generators, build, first renders)
- Added `generators/` (core MB mesh builder + PBR palette, units, terrain), `build_plant.py` (headless build, render, optional glTF export), `cameras.json`, `tools/compare.py`.
- it01: renders came out black because the EEVEE world volume acts as infinite fog at plant scale, so it was removed. The sun was lowered from 4.5 to 3.2 and the sky from 0.35 to 0.22.
- it02 tuning (generator/render code, not layout):
  - Darkened concrete, cladding, roof, dust and limestone; darker ground and grass.
  - Ground cells reduced from 20 m to 10 m and the grass/soil threshold raised, giving less checkerboard.
  - Trees increased from 1800 to 5500 in 140 clusters.
  - Quarry rim pad reduced from 3.2·cell to 3.0·cell, which at 10 m cells means 64 m becomes 30 m.
  - Added a 4 km grass skirt beyond the extent.
  - A-frame roof now spans 80% of the width.
  - Lighting: sky 0.13, warm sun at 3.4, exposure −0.35.
- JSON changes:
  - `stack.height_m` changed from 135 to 115 (the v3 stack/preheater ratio is ~0.73).
  - `conv_quarry_bridge` renamed to `conv_quarry_upper` (on trestles).
  - New `conv_bridge_ene`, an elevated gallery on concrete piers running ENE from transfer_tower (v5, v2, ref_01).
- Cameras: v3, v4, v5, v6 and v7 had their distance, pitch and heading re-tuned. drone_ref01 moved to (78, −168, 62), heading 30.

## Iteration 2 — it03 (layout review fixes)
- **No moves for mills, substation or parking.** I re-checked them on the v2 overlay (`notes/layout_topdown.png`) and they already sit on their v2 footprints. The it02 note saying they were "too far south" was wrong: the gap seen in v3 comes from perspective.
- **Plant pad is now data-driven (`terrain.pad` in JSON):**
  - It is the convex hull of the process core plus 8 m.
  - Outliers get their own pads at +8 m: coal shed, long hall, west storage shed, stack, small offices, dust collector.
  - Conveyors and rail no longer widen the pad.
  - Result: the pale ground stops at the canal and no longer covers the forest to the north and east.
  - The generator change in `terrain.py` only reads these new JSON keys.
- **New `terrain.grass_pockets` (5 polygons picked on v2):**
  - The SW parking ditch strip.
  - The lawn in front of the bulk terminal.
  - The roadside strip to the east.
  - The canal outlet.
  - The lawn east of the substation.
- **Trees** now also keep clear of the per-unit pads.
- **drone_ref01** moved onto silo_s1's roof, looking N at (104, −118, 70), heading 12, pitch 14. This puts the preheater on the left, the conveyors and the ENE pier bridge on the right, and the coal shed in the middle. The ref_01 pose is still not pinned down: its far white tower is probably off-model, on the quarry side.

## Iteration 3 — step 6 (exports + viewer)
- Exported `out/cemex_brooksville.glb` (5.9 MB, Y-up glTF; trees share three meshes) and `out/cemex_brooksville.blend` from the it03 layout.
- Added `viewer/index.html`:
  - three.js 0.170 loaded from the jsDelivr CDN, with orbit controls, a sun matching the renders (az 204°, el 55°) and soft shadows.
  - Buttons for the top, N, E, S, W and v3 views.
  - A tree toggle, and click-to-identify that shows the unit id.
- To serve it, run `python -m http.server 8770` from the project folder and open `/viewer/`. A `cemex-viewer` entry was added to `fable/.claude/launch.json`.

## Iteration 4 — process-flow overlay
- **New `process_flow.json`:**
  - 14 process steps, from the quarry to dispatch, plus utilities. Each step has a plain-language description and the unit ids it covers.
  - Display names for the equipment labels.
  - 7 material streams: limestone, raw meal, hot meal, clinker, cement, coal and gas. Their waypoints refer to units and conveyors in `plant_layout.json`.
  - Legs with no modelled conveyor are marked schematic.
- **`viewer/index.html` gains a process-flow panel:**
  - Clicking a step flies the camera to its units and highlights their labels.
  - Numbered equipment labels are anchored in 3D.
  - Particles animate along each stream. Solid tubes show real conveyors and ducts; dashed lines show schematic legs.
  - Each stream can be switched on and off, and there is a "flows through walls" toggle.

## Iteration 5 — signs of life, hero look, close-up detail
- **Plant life (`generators/life.py`, `life` section of the JSON):**
  - 191 parked cars in three lots, using a US colour and body mix.
  - Cement tankers, including some under the silos, plus haul trucks, loaders, mixers and dump trucks.
  - 34 workers in hi-vis vests.
  - Volume plumes from the main stack and both preheaters, drifting toward 40°.
- **Hero look (`generators/look.py`, `--look hero`):**
  - Cycles on CUDA (OptiX crashes on the GTX 1650).
  - Physical sky and haze, AgX Punchy view transform.
  - Procedural weathering: rain streaks, AO dirt, dust on upward faces, rust on steel.
  - CC0 photo textures and HDRI are optional and load from `textures/` when present.
  - Six hero cameras (`"hero": true`).
- **Trees:** slash pine, live oak and palmetto prototypes, with three variants each.
- **Close-up survey (c1–c15, tiled 3×3):**
  - The "conveyor bridge" is a rail viaduct.
  - The "boiler/ESP" is the main pulse-jet baghouse. No boiler is visible.
- **Engineering detail (`generators/detail.py`, `notes/engineering_basis.md`):**
  - Ducts sized from gas flows (D = √(4Q/πv)), with stiffener rings and support bents.
  - A pipe and cable rack, hooded conveyors, and roof monitors on the mill halls.
  - Stack galleries.
  - Bag filters with hopper rows, fans, and bucket elevators.
- **New units, all labelled:** 15 auxiliaries, including:
  - Raw-meal silos.
  - Kiln-feed elevators.
  - Cooler filters, fans and stacks.
  - The ID fan and the mill vent stack.
  - The fire-water tank.
- **New routes:** 12 ducts and pipes.
- **Positions and sizes are estimates:** marked `confidence: low` in the JSON.
- **Viewer:**
  - Plume sprites, road traffic and a tanker-loading loop.
  - Walking workers and the kiln spinning.
  - Route labels, and declutter for the auxiliary labels.
  - A "Plant life" toggle.
- **Claude design canvas "Cement plant PFD + reel plan":** a traditional PFD numbered 1–14 to match the viewer, plus a 13-shot reel storyboard.

## Iteration 5b — photo textures and final hero renders
- **Downloaded CC0 assets from Poly Haven** into `textures/`:
  - Concrete, gravel, grass, asphalt, rust, corrugated iron and rock sets (2k JPG).
  - A 4k EXR sky HDRI (`kloofendal_48d_partly_cloudy_puresky`).
- **Changes in `look.py`:**
  - Each photo texture is also sampled at about 7× its tile size, so aerial views get some patchiness.
  - Texture brightness is balanced around each image's average, so the textures don't shift the overall tone.
  - Ground and grass take part of the photo's colour.
  - The HDRI is turned so its sun sits at the scene's sun azimuth, and it is seen by the camera only (strength 1.3).
  - The rain streaks are softer.
- **Final renders:** `renders/hero03/` has six cameras at 1920×1080, about 160–195 s each on the GTX 1650.

## Iteration 5c — viewer look and interactive Blender view
- **Viewer (`viewer/index.html`):**
  - The 2k HDRI sky (`viewer/assets/sky_2k.hdr`) serves as both background and environment light. It is rotated so its sun matches the scene sun.
  - The sun matches the hero renders (az 232°, el 24°, warm). AgX tone mapping, exponential haze.
  - Photo textures (`viewer/assets/tex/*_diff.jpg`, 1k) are projected in world space with triplanar mapping, because the glb has no UVs. Each texture is also sampled at about 7× its tile size, balanced around its average brightness (`mean.json`). Concrete, steel and cladding also get rain streaks and grime near the ground.
  - The plumes use lumpy puff sprites in four variants, with random rotation.
- **Hero .blend:** it now saves all six hero cameras (hero_golden active). The viewport in Rendered mode is denoised with OIDN at 48 samples, so you can orbit freely.

## Iteration 6: lighting bake + "Vice Cement" website
- **Light bake (`tools/bake_lightmaps.py`):**
  - Cycles diffuse lighting (direct + indirect) is baked into 4 plant atlases plus 1 terrain lightmap, each 2048 px (about 0.2 m/texel), encoded as `(light/10)^(1/2.2)`.
  - The viewer draws baked surfaces as colour × lightmap.
  - Texels the bake leaves black come from faces the generators wind inward. The viewer shader replaces them with an analytic sun + sky estimate calibrated to the baked open-ground value.
- **The viewer is now a self-contained site** (`viewer/`, deployed by `.github/workflows/pages.yml`; data and model copied in by `tools/sync_site.py`):
  - Free camera: Orbit (zoom to cursor, WASD pan, Q/E/R/F, double-click pivot, can look up), Fly (WASD + mouse look) and Map (top-down).
  - 61 equipment markers in 7 categories, with info cards, search, show/hide and an explored counter, in the style of the GTA VI interactive map site.
  - "How cement is made" drawer:
    - 12 chapters with reactions and tables.
    - A clickable flow diagram and a kiln temperature chart.
    - Equipment chips fly the camera to that equipment.
    - Chapter thumbnails are rendered live from the model at load.
  - Heading-up minimap with compass, coordinates and lat/lon, click to travel.
  - Deep links: `#poi=`, `#cam=`, `#ch=`, `#gta`.
  - GTA VI look (default on): red/white aviation bands on the stack (the real one is plain concrete), about 150 instanced palms along Cement Plant Rd and around the offices, brighter and taller plumes, a warm grade and a vignette. The "GTA VI shot" view reproduces the gameplay framing.
  - The story panel shows the gameplay frame, method and credits.
- Repo files: `README.md`, `LICENSE` (MIT), `.gitignore`. Third-party refs, satellite imagery, renders, textures and .blend files are excluded.
- Follow-up (user review):
  - Renamed the site to **Vice Cement** ("A real cement plant I found in GTA VI").
  - Realtime lighting is the default; baked lighting is a toggle.
  - Equipment markers are now small dots: icons appear within ~260 m and names only on hover or selection.
  - The info card closes when you click away, change view or press Esc, and can be dragged by its header.
  - Added contact links (LinkedIn, email, GitHub) and a full credits list.
  - Renamed again to **A Cement Factory**; the repo moved to `sdev4268/a-cement-factory`.
