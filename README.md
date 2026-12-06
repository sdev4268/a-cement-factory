# A Cement Factory

### A real cement plant I found in GTA VI

**An interactive 3D cement plant you can fly around, and a guide to how cement is made.**
It's modelled on the CEMEX Brooksville South plant in Florida and built entirely from satellite images and public photos, with Claude.

**▶ Live site: https://sdev4268.github.io/a-cement-factory/**

Made by **Dev Sharma · ChemE Simplified**. [LinkedIn](https://www.linkedin.com/in/sdevcheme) · [chemesimplified@gmail.com](mailto:chemesimplified@gmail.com)

| What I saw in GTA VI (Balsero) | What the model became (Blender Cycles) |
|---|---|
| ![GTA VI gameplay frame](viewer/assets/img/gta6_frame.jpg) | ![Cycles render](viewer/assets/img/hero_golden.jpg) |

## The story

I was watching a GTA VI gameplay stream and spotted columns and emission plumes on the skyline. I paused to work out where I was.

GTA VI's map is based on Florida, and I was in the **Balsero** region. There's an industrial park there, similar to a few real industrial sites in Florida. The plant I was looking at reminded me most of the **CEMEX Brooksville South cement plant**.

I opened it in Google Earth Pro and realised it could be understood, and built. I gave Claude satellite views of the site, real-life photos people had posted online (shout-out to my dude **Don Dyer**), and some basic information about the plant. Claude came up with a working 3D model of the whole cement plant.

I ran it in Blender, improved the visibility, shadows and sky, and tuned it as close as I could to what I saw in the gameplay. Then I baked the Cycles lighting into this web viewer so you can fly around it yourself.

It's crazy how far satellite images alone get you with models like this. **What if we had an entire engineering-docs suite?** That's next time. Stay tuned.

## What's in the viewer

- **Free camera** in three modes:
  - **Orbit:** zoom to cursor, pan the ground with WASD, and double-click to move the pivot.
  - **Fly:** WASD + mouse look, Shift to sprint.
  - **Map:** top-down, like a game map.
- **61 equipment markers** in 7 process categories. Each has an info card with key facts, a search box, show/hide per category, and an "explored" counter.
- **"How cement is made" drawer** (the tab on the right):
  - 12 chapters from the quarry to the stack.
  - A clickable flow diagram.
  - Every reaction: calcination, clinker phases, combustion, SNCR and hydration.
  - A kiln temperature chart.
  - Every equipment chip flies the 3D camera to that equipment.
  - Each chapter's thumbnail is rendered live from the model.
- **Minimap and compass** (heading-up; click it to travel), coordinates, and shareable links (`#poi=kiln_2`, `#cam=…`, `#gta`).
- **Realtime lighting** by default. **Baked lighting** (Cycles light in lightmaps) is a toggle under Layers.
- **GTA VI look** (on by default): red/white stack, palms, brighter plumes, warmer grade. Turn it off in Layers to see the plant as modelled. The real chimney is plain concrete.
- Material-flow animation for the 7 streams, rotating kilns, traffic, tankers and workers.

Keys: `1` `2` `3` modes · `I` icons · `H` menu · `G` guide · `?` help.

## How the model was made

```
satellite views + photos  ->  plant_layout.json  ->  Blender generators  ->  Cycles renders
  (reference only)            (78 units, sized,      (procedural Python,     (hero shots)
                               confidence-tagged)     no downloaded models)        |
                                                                                    v
                                         web viewer  <-  glTF + baked lightmaps  <-  light bake
```

| Path | What it is |
|---|---|
| `plant_layout.json` | Source of truth: every unit's position, size, height and rotation, the source images it came from, and a confidence level |
| `process_flow.json` | The 14 process steps, material streams and labels used by the viewer |
| `notes/` | Engineering basis (duct sizing, flows), reference catalogue, process flow notes |
| `generators/` | Procedural Blender builders: units, terrain, details, plant life and the render look |
| `build_plant.py` | Headless build, render and glTF export |
| `tools/bake_lightmaps.py` | Bakes Cycles lighting into the viewer's lightmaps and exports the baked glb |
| `tools/sync_site.py` | Copies the data and model into `viewer/`, so that folder deploys on its own |
| `viewer/` | The website (three.js, no build step) |
| `CHANGELOG.md` | Every iteration, with what changed and why |

### Run the viewer locally

```
cd viewer
python -m http.server 8770
```
Open http://localhost:8770 . three.js and fonts load from CDNs, so the first load needs internet.

### Rebuild the model (Blender 5.x)

1. Download the CC0 sets from [Poly Haven](https://polyhaven.com) into `textures/` (2k JPG; diffuse, normal-GL and roughness maps):
   - `cracked_concrete_wall`, `gravelly_sand`, `sparse_grass`, `asphalt_02`, `rusty_metal_02`, `corrugated_iron_02`, `aerial_rocks_02`
   - the 4k EXR HDRI `kloofendal_48d_partly_cloudy_puresky` into `textures/hdri/`
2. Run these commands in order:
```
blender -b --factory-startup -P build_plant.py -- --iter hero --look hero --no-render --export
blender -b out/cemex_brooksville_hero.blend -P tools/bake_lightmaps.py -- --res 2048 --samples 128
python tools/sync_site.py
```

### Deploy

Push to `main`. `.github/workflows/pages.yml` publishes `viewer/` to GitHub Pages. One-time setup: Settings → Pages → Source: **GitHub Actions**.

## Credits

- **Claude** (Anthropic): read the satellite images and photos, built the plant layout, the procedural Blender generators, the light bake, the website and the process guide.
- **Don Dyer** and other Google Maps / Street View contributors: the real-life photos of the plant that made the details possible.
- **Google Earth Pro** and **Google Maps Street View**: satellite and street-level imagery, used for reference only and not included in this repo.
- **CarryisLive**: the GTA VI stream where I spotted the plant.
- **Rockstar Games**: GTA VI (frame © Rockstar, shown for commentary).
- **[jeanropke's GTA VI interactive map](https://jeanropke.github.io/GTAVIMap/)**: inspiration for the map-style interface.
- **[Poly Haven](https://polyhaven.com)**: CC0 textures and the HDRI sky.
- **Blender** Cycles and **three.js**.

## Accuracy

This is a fan and education project, **not affiliated with CEMEX or Rockstar Games**.

- **The model:** it interprets public imagery. Dimensions and equipment are estimates, each tagged with a confidence level in `plant_layout.json`, and are not plant data.
- **Process figures** (temperatures, ratios, energy use) are typical industry values.

## Contact

**Dev Sharma · ChemE Simplified**. [LinkedIn](https://www.linkedin.com/in/sdevcheme) · [chemesimplified@gmail.com](mailto:chemesimplified@gmail.com)

Code: MIT (see `LICENSE`).
