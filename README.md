# A Cement Factory

**An interactive 3D cement plant and a field guide to how cement is made.**

Explore a complete dry-process cement plant in your browser: quarry to kiln to silo to truck. Click any piece of equipment to see what it does, follow the material as it moves through the plant, and read the chemistry behind each step.

**▶ Open the plant: https://sdev4268.github.io/a-cement-factory/**

![The plant at golden hour](viewer/assets/img/hero_golden.jpg)

The model is based on the CEMEX Brooksville South plant in Florida, a two-line plant producing roughly 1.5 million tonnes of cement a year.

---

## How a cement plant works

Cement starts as rock and leaves as a powder. In between, it is crushed, blended, ground, heated to about 1,450 °C, cooled and ground again. The plant does this continuously, around the clock.

| # | Step | What happens | Main equipment |
|---|---|---|---|
| 1 | Quarrying & crushing | Limestone is blasted, hauled and crushed to fist size | Primary crusher |
| 2 | Conveying | A long belt carries crushed rock from the quarry to the plant | Overland conveyor, transfer tower |
| 3 | Storage & pre-blending | Rock is stacked in long layered piles so the chemistry evens out | Blending hall, raw storage shed |
| 4 | Raw grinding | Limestone and correctives are dried and ground into a fine **raw meal** | Raw mills, raw meal silos, baghouse |
| 5 | Preheating & calcining | Raw meal falls through cyclones against hot kiln gas; most of the limestone releases its CO₂ here | Cyclone preheater towers, precalciner |
| 6 | Clinkering | The meal partly melts in the rotary kiln and forms **clinker** nodules | Rotary kilns, main burners |
| 7 | Cooling | Air quenches the clinker; the hot air goes back to the kiln as combustion air | Grate coolers, cooler fans |
| 8 | Clinker storage | Cooled clinker is stored before grinding | Clinker silo |
| 9 | Fuel preparation | Coal arrives by rail, is stored, dried and ground to feed the burners | Rail siding, coal shed, coal mill |
| 10 | Cement grinding | Clinker is ground with about 5% gypsum into finished cement | Finish mills |
| 11 | Cement storage | Different cement grades are kept in separate silos | Cement silos |
| 12 | Dispatch | Bulk tankers load under the silos and leave by road | Bulk loading terminal |
| 13 | Gas cleaning & stacks | Kiln gas is cooled, filtered and released through the main stack | Fans, ducts, filters, main stack |
| 14 | Dust collection & utilities | Every transfer point is de-dusted; water and power keep the plant running | Dust collectors, fire water tank, substation |

### The chemistry in four lines

| Where | Reaction | Temperature |
|---|---|---|
| Calciner | CaCO₃ → CaO + CO₂ | 800–900 °C |
| Kiln | 2CaO + SiO₂ → Ca₂SiO₄ (belite) | 900–1,200 °C |
| Kiln, in the melt | Ca₂SiO₄ + CaO → Ca₃SiO₅ (alite, the main strength mineral) | 1,250–1,450 °C |
| In your concrete | 2Ca₃SiO₅ + 6H₂O → C-S-H gel + 3Ca(OH)₂ | Ambient, hours to years |

The site covers every reaction in full: clay dehydroxylation, the four clinker phases, combustion, sulfur capture, NOx reduction (SNCR), and the hydration reactions that make concrete set and harden.

---

## Using the site

**Explore the plant**
- **Orbit** (key `1`): drag to rotate, scroll to zoom toward the cursor, right-drag or WASD to pan, double-click to re-centre.
- **Fly** (key `2`): drag to look, WASD to move, Shift to go faster.
- **Map** (key `3`): a top-down plan view.
- The **minimap** and **compass** in the corner show where you are; click the minimap to travel.

**Identify equipment**
- 61 marked items in 7 groups: quarry & raw materials, raw grinding, kiln lines, coal & firing, clinker & cement mills, silos & dispatch, stacks & utilities.
- Click a marker or a building to open its info card (drag the card anywhere; click away or press `Esc` to close).
- Search by name, show or hide groups, and track how many you have explored.

**Learn the process**
- Open **How cement is made** (the tab on the right, or key `G`): 12 chapters from the quarry to the stack.
- An interactive flow diagram, a kiln temperature profile, the reactions, and a live thumbnail of each area rendered from the 3D model.
- Every equipment name in the guide flies the camera to that equipment.

**Layers**
- Material flow animation for 7 streams, moving kilns and traffic, labels, trees, and an X-ray view.
- Realtime lighting by default, with an optional baked-lighting mode.
- A "GTA VI look" (striped stack, palms, warmer colour) is on by default and can be turned off to see the plant as modelled.

**Share a view**
Links open the site at a specific place: `#poi=kiln_2` (a piece of equipment), `#ch=kiln` (a guide chapter), `#cam=…` (any camera position, from **Copy link**), `#gta` (the GTA VI-style shot).

Press `?` on the site for the full list of controls.

---

## Run it locally

The site is static HTML and JavaScript with no build step.

```
cd viewer
python -m http.server 8770
```

Then open http://localhost:8770. three.js and the fonts load from CDNs, so the first load needs an internet connection. Pushing to `main` redeploys the site to GitHub Pages.

---

## Accuracy

This is an independent educational project. **It is not affiliated with CEMEX or Rockstar Games.**

- The layout, sizes and equipment are estimates made from public imagery. They are not plant data and should not be used for engineering.
- Temperatures, ratios and energy figures are typical values for modern dry-process plants.
- The red and white stack is part of the optional GTA VI look; the real stack is plain concrete.

## Credits

- **Claude** (Anthropic): plant layout, procedural 3D model, lighting bake, website and process guide.
- **Don Dyer** and other Google Maps and Street View contributors: the public photos of the plant used as visual reference.
- **Google Earth Pro** and **Google Maps Street View**: satellite and street-level imagery, used for reference only and not included in this repository.
- **Rockstar Games**: *Grand Theft Auto VI*. The gameplay frame on the site is © Rockstar Games and is shown for commentary.
- **CarryisLive**: the GTA VI stream the gameplay frame comes from.
- **[jeanropke's GTA VI interactive map](https://jeanropke.github.io/GTAVIMap/)**: inspiration for the map-style interface.
- **[Poly Haven](https://polyhaven.com)**: CC0 textures and HDRI sky.
- **[Blender](https://www.blender.org)** (Cycles) and **[three.js](https://threejs.org)**.

## Author

**Dev Sharma · ChemE Simplified**
[LinkedIn](https://www.linkedin.com/in/sdevcheme) · [chemesimplified@gmail.com](mailto:chemesimplified@gmail.com) · [GitHub](https://github.com/sdev4268)

Code is released under the MIT License (see `LICENSE`). Third-party images and the GTA VI frame are not covered by it.
