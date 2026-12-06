# Engineering basis for ducts, pipes and auxiliaries

The imagery shows where the big things are. It does not show the size of every duct, pipe or fan, so those sizes come from standard dry-process design practice, scaled to this plant. Every derived size is tagged `confidence: low/med` in `plant_layout.json` and cites this note (`source_images: ["eng_basis", "cN"]`).

## Plant basis

| Item | Value | Basis |
|---|---|---|
| Cement output | ~1.5 Mt/yr | known fact |
| Clinker factor | ~0.88 | ordinary Portland cement plus limestone filler |
| Clinker | ~1.32 Mt/yr ≈ 4,000 t/d at 330 operating days | |
| Split | Line 2 ~2,500 t/d (newer, with calciner), Line 1 ~1,500 t/d | Line 2 tower is taller and has a calciner (v4, c13) |

## Gas flows and duct sizes

Design velocities: 15–18 m/s in dust-laden gas ducts and 20–25 m/s in clean air ducts. Diameter is D = √(4Q / πv).

| Duct | Flow basis | Q actual | v | D (calc) | Modelled D |
|---|---|---|---|---|---|
| PH2 exhaust (downcomer) | 1.45 Nm³/kg clk × 104 t/h → 151,000 Nm³/h at 320 °C | ~98 m³/s | 16 | 2.8 m | **3.2 m** (closeups c12/c13 show ~1 cyclone-width ducts) |
| PH1 exhaust | 1.6 Nm³/kg × 62 t/h → 99,000 Nm³/h at 340 °C | ~67 m³/s | 16 | 2.3 m | **2.6 m** |
| Raw mill → main baghouse (both lines, after the gas is cooled to ~110 °C) | ~290,000 Nm³/h at 110 °C, plus false air | ~110 m³/s | 16 | 3.0 m | **3.4 m** (two ducts converge at the baghouse inlet, c12 r2_c2) |
| Baghouse → ID fan → main stack | same flow | ~110 m³/s | 18 | 2.8 m | **3.6 m** flue duct; stack top ID ≈ 4.5 m |
| Tertiary air duct (cooler hood → calciner, Line 2) | ~0.45 Nm³/kg × 104 t/h at 900 °C | ~56 m³/s | 25 | 1.7 m inner | **2.4 m** outside (≈ 0.3 m refractory lining) |
| Cooler vent air → cooler dedusting filter | ~1.2 Nm³/kg excess air at 250 °C | 60 m³/s (L2) / 37 m³/s (L1) | 18 | 2.0 / 1.6 m | **2.2 / 1.8 m** |
| Coal-mill hot-gas tap | ~25,000 Nm³/h at 300 °C | ~13 m³/s | 18 | 0.95 m | **1.0 m** |
| Pulverised coal to the kiln burner | dense-phase pneumatic, ~8 t/h | | | | **0.2 m** pipe |
| Pulverised coal to the calciner (L2) | ~6 t/h | | | | **0.2 m** pipe |
| Mill dedusting branches | 5–15 m³/s each | | 18 | 0.6–1.0 m | **0.8 m** |

## Solids handling

| Item | Basis | Modelled |
|---|---|---|
| Quarry overland belt | ~1,200 t/h limestone at 3 m/s | 1.2 m belt; hooded; 3.2 m wide trestle walkway (c9, c10) |
| Hall feed and reclaim belts | 600–800 t/h | 1.0 m belt, hooded |
| Clinker conveyors | pan or deep-bucket conveyor, ~120 t/h | enclosed gallery, 3.0 m |
| Kiln-feed bucket elevator, one per tower | 2.4 × 1.2 m casing, full tower height | box casing beside each tower |
| Air slides (cement and raw meal) | 0.5 m wide, 6–8° slope | not modelled individually (too small at plant scale) |
| Cement truck loadout | spout plus telescopic bellows under each silo | trucks parked under silos (c4 r2_c2) |

## Auxiliaries added from the close-ups

| Unit | Seen in | Size |
|---|---|---|
| Main pulse-jet baghouse with hopper row and roof headers | c11, c12, c13 | 46 × 35 m existing footprint, 10 hoppers, pyramid ~5 m |
| Main stack with platform galleries | c11, c13 | 115 m; galleries at ~35% and 95% of height |
| Steel vent stack by the white process box | c12 r1_c3, c14 r1_c1 | ~48 m × 3.2 m |
| Main ID fan and motor at the baghouse outlet | eng | casing ~6 × 4 × 7 m |
| Raw-meal / homogenising silos, tall, between the towers | c12 r1_c2, c13 r2_c3 | ~12–14 m dia × 50–55 m |
| Cooler dedusting bag filters and fans | eng (c6 r1_c2 shows a pyramid-hopper filter near the coolers) | 20 × 10 × 22 m |
| Raw-mill bag filter (Line 2) | c6 r1_c2, c8 r3_c1 | 22 × 12 × 22 m |
| Kiln burner and primary-air fan at each kiln hood | eng | small fan housing |
| Roof monitors (ridge vents) on the cement mill halls | c12, c14 | 2–3 per hall, ~3 m wide |
| Pipe and cable rack, mill hall → silos | c15 r2_c2 | 2-tier rack, 6 m bents, 4 pipes (0.15–0.6 m) plus a 0.6 m cable tray |
| Fire-water tank (steel, domed) | c11 r3_c2 | ~14 m dia × 11 m |
| Substation H-frame gantries and transformers | c1, c15 | 18 m gantries; 6 transformers |
| Rail viaduct (steel truss deck on concrete piers) | c7 | replaces the earlier "conveyor bridge on piers" |
| Mixer and dump trucks, loaders in the warehouse yard | c2 | |

## Not modelled, and why

- **Expansion joints, dampers, instrumentation:** below the model's detail level (under 1 m).
- **Internal refractory and cyclone dip tubes:** not visible.
- **Air slides and small chutes:** about 0.5 m, which would be noise at plant scale.
