# Reference catalog

Plant: CEMEX Brooksville South, 28.582 N, -82.431 W.

## Calibration (read this first)

All positions in `plant_layout.json` were measured on **v2.jpg** (Google Earth near-top-down, 8192x3904), using its 2000 px-wide overview `sat/v2_tiles/v2_tiles/00_overview.jpg` as the pixel space ("ov px"). Gridded crops used for picking are in `notes/grid/`.

| Item | Value | How it was derived |
|---|---|---|
| Scale | **0.33 m / ov px** | v1 has a 100 m scale bar = 284.5 px (0.3515 m/px). Stack to transfer-tower distance = 852 px in v1 = 299.5 m; same pair is 909 px in v2-overview → 0.3295 m/px. Cross-checked against R2 ruler (same pair ≈ 307 m). |
| Rotation | **v2 screen-up = heading 63° (ENE)** | R3 ruler laid along the long storage hall reads 339.5 m @ 250.98°; hall axis in v2 runs at screen bearing 188° → offset 63°. Independent check: R2 ruler along the long N-S conveyor reads 248.11°; that conveyor runs at screen bearing 186.5° in v2 → 249.5°. Shadows in v2 fall toward heading ≈ 24° (sun from SSW, early afternoon) — consistent, rules out a 180° flip. |
| Screen → world | x = 0.33·(0.454·dx − 0.891·dy), y = 0.33·(−0.891·dx − 0.454·dy) | dx, dy = ov px offset from origin, screen y down. |
| Origin | ov px (690, 490) = Line 1 kiln inlet | |
| v2 compass in words | screen right = SSE (153°), screen down = WSW (243°), screen left = NNW (333°) | So Cement Plant Rd (bottom of v2) runs SE–NW along the plant's SW side. |

Caveat: the Google Earth 3D mesh is not a true orthophoto. Tall objects lean a few tens of metres in v2 (the stack renders as a cylinder lying sideways). Positions are taken at bases/footprints where visible, otherwise at roof outlines. Expect ±5–10 m on tall units.

v1 and R1/R2/R3 have a **different rotation** from v2 (v1 screen-up ≈ 49°, R2 ≈ 66°, R1 ≈ 81°). Don't transfer pixel coordinates between them directly.

## sat/ (Google Earth)

| File | View | Units visible / notes |
|---|---|---|
| v1.jpg | Top-down, screen-up ≈ 49° | Whole core plant. Has the **100 m scale bar** (bottom right) and north arrow (points up-left). Long hall, stack, both towers, silos, bulk terminal, canal, substation, red-rim reservoir (top right), quarry edge (right). |
| R1.png | Top-down screenshot, GE ruler | Ruler 486.2 m @ 158.87°, from west conveyor area to bulk terminal. Wider context: road, south quarry lake, quarry benches NE, coal shed fully in frame. |
| R2.png | Top-down screenshot, GE ruler | Ruler 246.8 m @ 248.11° along the long N-S conveyor and past it. Same framing as R3. Shows coal shed position relative to transfer tower. Slightly oblique. |
| R3.png | Top-down screenshot, GE ruler | Ruler 339.5 m @ 70.98° along the long storage hall (= hall length + axis). |
| v2.jpg (+tiles) | Top-down, screen-up = 63° | **Master layout image.** Everything in the JSON is picked here. |
| v3.jpg (+tiles) | Oblique from WSW, looking ENE | Hall (front left), stack, both towers, coal shed, conveyor bridge on piers behind coal yard, silos, bulk terminal, road. Rail hopper cars + "Admixtures Plant" on far horizon. Red-rim reservoir. |
| v4.jpg (+tiles) | Low oblique from SW, closer | Best height/massing view: both preheater towers, white raw-mill box, finish-mill building with vertical ribs, twin slender silos, big silo group, substation, bulk terminal. Pier bridge behind. Rail cars far. |
| v5.jpg (+tiles) | Oblique from SSE, looking NNW | Silos in front, bulk terminal, towers, coal shed (open-sided, dark pile) with pier bridge to the right, long hall + stack behind, road on left, quarry benches top-left. |
| v6.jpg (+tiles) | Oblique from ESE, looking WNW | Silo group in front, towers (one with **rust-coloured riser**, read as tallest), long hall behind, quarry lakes far left, coal shed bottom right. |
| v7.jpg (+tiles) | Oblique from NE, looking SW | Coal conveyors and A-frame shed (front), rail trestle (left), towers, stack (front right of hall), admin + round tank, parking, road, south lakes top right. |

## refs/ (Google Maps user photos)

| File | Viewpoint | What it shows |
|---|---|---|
| cemex_brooksville_01 | From a silo top, looking toward coal yard | Concrete silo with stair tower (foreground), inclined truss conveyors, tall grey transfer tower beside **black coal pile**, **elevated conveyor bridge on concrete piers**, quarry processing + slender silo in distance, rail cars. |
| _02 | Ground, from coal yard edge | Inclined truss conveyors rising into the plant, preheater tower frame (left), concrete silos (centre), **stack** (right), long low ESP/baghouse building. |
| _03 | Night, ground | Tower lit, silos, long inclined conveyors, open shed (foreground). Good silhouette of tower vs silos. |
| _04 | Drone at top of the dust collector | **Twin-cone dust collector on teal/blue steel frame**, quarry + rail cars + slender silo behind. |
| _05 | Ground, from the south (main entrance) | Long low ESP with hoppers (left), duct bridge, white raw-mill box, preheater tower, **finish-mill hall with vertical ribs** (right). |
| _06 | Ground, inside plant | Silos, pipe racks, conveyor galleries between buildings. |
| _07 | Drone over quarry | White limestone benches, crushers, screens, stockpiles, conveyors, white dome shed; plant + long hall on horizon; lakes right. |
| _08 | Drone at **vertical roller mill** top | VRM separator with Y-ducts, silo, long hall roof, **stack** right; turquoise quarry lakes behind. |
| _09 | Ground, from coal yard | Long open shed (front), preheater tower with riser, silos right. |
| _10 | Ground, by rail siding | Rail hopper cars (left), tower with teal steel, silos, **stack** right, long shed. |
| _11 | Ground, under a tower | Steel frame base, yellow guardrails, conveyor gallery overhead, long clad building. |
| _12 | From a building roof | Stack, second tower, long hall, quarry on horizon. |
| _13 | Ground, coal yard | **A-frame coal shed with red trusses** over black coal pile, tripper gallery on ridge, conveyors with trestles, **stack** behind. |
| _14 | From a silo roof | Silo tops, tower structure with dust collector, conveyor galleries. |
| _15 | Drone looking NE | Silo group, bulk building, canal, quarry lakes, pine scrub. |
| _16 | Ground, substation | **Substation** transformers and gantries, twin tall silos with rusty tops, finish-mill building, conveyor. |
| _17 | From silo top (like 01) | Inclined truss conveyor, transfer tower, coal pile, **pier bridge**, quarry processing in distance. |
| _18 | Panorama from ENE of coal yard | Open shed (left), tower, inclined conveyors, stack, **A-frame coal shed** (right). |
| _19 | — | Duplicate of _18. |
| gta6_balsero_frame | Game frame | Mood reference only (light, haze, colour). Not used for layout. |

## Close-ups (sat/closeups/c1–c15, 8192×3904 Google Earth 3D obliques, tiled 3×3 with tools/image_tiler.py)

| # | What it shows | Feeds |
|---|---|---|
| c1 | Substation (H-frame gantries, ~6 transformers, switchgear house), clarifier (round open tank), pink concrete silo against the mill hall, pipe rack, steel truck-loadout bin on legs with ring stiffeners next to the big silos, small office with CEMEX sign | substation detail, pipe_rack_mill, labels |
| c2 | Warehouse with blue/white/red stripe (the "bulk_terminal" footprint) plus truck yard: mixer trucks, dump trucks, loaders, ~25 cars; canal edge | life.vehicles, label "Warehouse & truck yard" |
| c3 | Canal outfall structure and two settling ponds; quarry stockpiles east of the canal | terrain (future) |
| c4 | Cement silos with trucks loading underneath, super-sacks; long truss conveyor on lattice trestle towers crossing the canal; coal-mill building with large ducts | life.vehicles, conveyor trestles |
| c5 | Coal-mill / kiln-filter box with ~2.5 m ducts on bents; hooded belt (semicircular covers) along the coal yard; transfer tower; rail with hopper cars | ducts, hooded conveyors |
| c6 | Pulse-jet bag filters with pyramid-hopper rows next to the towers; hooded belts; open-sided additive shed with tan material | bag filters |
| c7 | **Rail viaduct**: steel truss deck carrying a track on 5 concrete piers into the coal yard; small coal shed; rusty rail loadout bin on legs; rail loop with hopper cars | conv_bridge_ene → subtype rail_viaduct |
| c8 | Raw-mill side: large ducts from the tower, bag filter, closed shed, hooded quarry belts converging on the screening/transfer tower | ducts, bag filter |
| c9, c10 | Hooded belts into the long A-frame hall; transfer/screening tower with 4 belts; loader; reclaim area | conveyor subtype hooded |
| c11 | Main stack (concrete, 2 galleries), main baghouse with hopper row, main parking (~150 cars), fire-water tank, offices | stack galleries, baghouse, tank |
| c12 | Baghouse roof with rust-coloured pulse headers; two ~3.4 m ducts converge at its inlet; small steel stack; mill hall with roof monitors; admin building with palms | ducts, mill_stack, roof monitors |
| c13 | Tower bases: tall raw-meal silos (concrete and rust-coloured) between the towers, downcomer ducts | blending silos, downcomers |
| c14 | Cement mill hall (vertical-rib cladding, 2–4 roof monitors, separator penthouse), white process box, steel stack | roof monitors |
| c15 | Mill hall east end: pink silo, twin grey silos, pipe rack, clarifier, substation along Cement Plant Rd | pipe rack, substation |
