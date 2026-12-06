// Content for the "How cement is made" drawer and the equipment pop-ups.
// Plant-specific numbers come from notes/engineering_basis.md (estimates, not CEMEX data).
// Chemistry uses cement chemist notation: C = CaO, S = SiO2, A = Al2O3, F = Fe2O3, H = H2O, Ŝ = SO3.

export const SITE = {
  title: "A Cement Factory",
  tagline: "A real cement plant I found in GTA VI",
  plant: "Modelled on CEMEX Brooksville South, Florida",
  author: "Dev Sharma · ChemE Simplified",
  repo: "https://github.com/sdev4268/a-cement-factory",
  linkedin: "https://www.linkedin.com/in/sdevcheme",
  email: "chemesimplified@gmail.com",
};

// POI categories: one per process area, in process order. Icons are drawn in app.js (ICONS).
export const CATS = [
  { id: "raw",      name: "Quarry & raw materials", steps: [1, 2, 3], color: "#4fc3f7", icon: "pick" },
  { id: "rawmill",  name: "Raw grinding",           steps: [4],       color: "#ffca28", icon: "mill" },
  { id: "pyro",     name: "Kiln lines",             steps: [5, 6, 7], color: "#ff7043", icon: "flame" },
  { id: "fuel",     name: "Coal & firing",          steps: [9],       color: "#bcaaa4", icon: "coal" },
  { id: "cement",   name: "Clinker & cement mills", steps: [8, 10],   color: "#ce93d8", icon: "ball" },
  { id: "dispatch", name: "Silos & dispatch",       steps: [11, 12],  color: "#81c784", icon: "truck" },
  { id: "air",      name: "Stacks, dust & utilities", steps: [13, 14], color: "#cfd8dc", icon: "stack" },
];

// Equipment pop-up text. Units without an entry fall back to their process step's description.
// k = key facts [label, value]; values are model estimates unless stated.
export const EQUIP = {
  crusher_quarry: { d: "Breaks blasted limestone (up to ~1 m lumps) down to under ~100 mm, so it can ride a belt conveyor.", k: [["Feed", "Run-of-quarry limestone"], ["Product", "< ~100 mm"], ["Type", "Impact / hammer crusher (typical)"]] },
  conv_quarry_trestle: { d: "Hooded overland belt carrying crushed limestone from the quarry to the plant on a steel trestle.", k: [["Belt", "~1.2 m wide"], ["Duty", "~1,200 t/h (est.)"]] },
  conv_quarry_upper: { d: "Upper run of the quarry belt, climbing toward the transfer tower.", k: [["Belt", "~1.2 m"], ["Speed", "~3 m/s"]] },
  transfer_tower: { d: "Where belts meet. Chutes and diverter gates split the limestone between the storage hall and the cement mills (limestone filler).", k: [["Role", "Belt junction"]] },
  long_hall: { d: "Pre-blending hall. A stacker lays limestone down in thin layers along the pile; a reclaimer cuts across all the layers at once, so the feed that leaves is chemically even.", k: [["Why", "Evens out quarry variation"], ["Method", "Chevron stacking, bridge reclaimer"]] },
  west_storage_shed: { d: "Covered store for corrective materials: clay or sand (silica, alumina), iron ore or mill scale (iron), and gypsum for the cement mills.", k: [["Holds", "Correctives + gypsum"]] },
  raw_mill_1: { d: "Vertical roller mill. Rollers press the raw mix against a rotating table; hot kiln gas sweeps the fines up through a separator. It grinds and dries in one step.", k: [["Product", "Raw meal, ~90 µm (R90 ~12–15%)"], ["Drying gas", "Kiln exhaust, ~320 °C"]] },
  raw_mill_2: { d: "Line 2 vertical roller mill, larger, feeding the taller precalciner tower.", k: [["Product", "Raw meal ~90 µm"], ["Line", "~2,500 t/d clinker (est.)"]] },
  raw_meal_silo_1: { d: "Homogenising silo. Raw meal is aerated and drawn from several outlets at once, which evens out chemistry before the kiln.", k: [["Why", "Stable kiln feed = stable clinker"]] },
  raw_meal_silo_2: { d: "Raw meal / blending silo for Line 2.", k: [["Role", "Storage + homogenising"]] },
  raw_mill_bf_2: { d: "Bag filter that cleans the raw mill's gas and recovers the meal it carries.", k: [["Type", "Pulse-jet fabric filter"]] },
  kiln_feed_elev_1: { d: "Bucket elevator lifting raw meal to the top cyclone of tower 1.", k: [["Lift", "Full tower height"]] },
  kiln_feed_elev_2: { d: "Bucket elevator lifting raw meal to the top of tower 2.", k: [["Lift", "Full tower height"]] },
  preheater_1: { d: "Four-stage cyclone preheater. Cold meal enters at the top and drops through cyclones against rising hot kiln gas. Each cyclone heats the meal, then separates it from the gas.", k: [["Stages", "4 (no calciner)"], ["Gas", "~1,000 °C in → ~340 °C out"], ["Meal", "~50 °C in → ~800 °C to kiln"]] },
  preheater_2: { d: "Taller tower with a precalciner: a second burner in a riser vessel where ~90% of the limestone is calcined (CaCO₃ → CaO + CO₂) before the kiln.", k: [["Calcination", "~90% before kiln"], ["Calciner", "~880–900 °C"], ["Fuel split", "~60% calciner / 40% kiln"]] },
  kiln_1: { d: "Rotary kiln, inclined ~3–4%, turning at ~3 rpm. Material creeps downhill toward the flame, reaching ~1,450 °C. Partial melting forms the clinker minerals.", k: [["Burning zone", "~1,450 °C material"], ["Flame", "~2,000 °C"], ["Residence", "~20–30 min"]] },
  kiln_2: { d: "Line 2 kiln. With a precalciner it can be shorter for its output. Most of the calcination has already happened in the tower.", k: [["Output", "~2,500 t/d (est.)"], ["Speed", "~3–4 rpm"]] },
  pa_fan_1: { d: "Primary air fan for the main burner. It drives the coal flame's momentum and shape.", k: [["Share", "~8–12% of combustion air"]] },
  pa_fan_2: { d: "Primary air fan, Line 2 burner.", k: [] },
  cooler_1: { d: "Grate cooler. Fans blow ambient air up through the hot clinker bed. The hottest air goes straight back to the kiln as secondary air, recovering heat.", k: [["Clinker", "~1,400 °C → ~100 °C"], ["Heat recovery", "~70%+"]] },
  cooler_2: { d: "Line 2 grate cooler. Besides secondary air to the kiln, it supplies tertiary air to the calciner through a refractory-lined duct.", k: [["Tertiary air", "~900 °C to calciner"]] },
  cooler_bf_1: { d: "Filter cleaning the cooler's excess (vent) air before it leaves the cooler stack.", k: [] },
  cooler_bf_2: { d: "Cooler vent-air filter, Line 2.", k: [] },
  cooler_fan_1: { d: "Exhaust fan pulling cooler vent air through its filter.", k: [] },
  cooler_fan_2: { d: "Exhaust fan, Line 2 cooler.", k: [] },
  cooler_stack_1: { d: "Short stack for cleaned cooler vent air. This is mostly hot air, with very little combustion gas.", k: [] },
  cooler_stack_2: { d: "Cooler vent stack, Line 2.", k: [] },
  silo_s1: { d: "Clinker silo. It decouples the kilns, which run 24/7, from the cement mills, which follow demand and electricity tariffs.", k: [["Stores", "Cooled clinker"]] },
  rail_siding: { d: "Rail spur where coal cars are unloaded into the coal yard.", k: [["Fuel", "Bituminous coal / petcoke (typical)"]] },
  conv_bridge_ene: { d: "Elevated rail viaduct over the coal yard. Cars dump through the trestle.", k: [] },
  coal_shed: { d: "A-frame coal storage shed. It keeps fuel dry and limits dust.", k: [["Why covered", "Moisture + dust + self-heating"]] },
  coal_mill_bldg: { d: "Coal mill. It grinds and dries coal to a fine powder (~10–15% on 90 µm) using hot gas, in an inerted circuit because coal dust is explosive.", k: [["Burner feed", "~8 t/h to kiln (est.)"], ["Hazard", "Dust explosion: inerting, vents"]] },
  finish_mill_a: { d: "Cement mill. A ball mill (a steel drum part-filled with steel balls) grinds clinker with ~5% gypsum and some limestone to a powder finer than flour.", k: [["Fineness", "~3,800–4,500 cm²/g Blaine"], ["Gypsum", "~5%: controls setting"]] },
  finish_mill_b: { d: "Cement mill hall B: ball mills with high-efficiency separators.", k: [["Energy", "~30–40 kWh/t cement"]] },
  finish_mill_c: { d: "Cement mill C.", k: [] },
  silo_g1: { d: "Cement silo group. Different cement types (e.g. Type I/II, Type IL) are kept apart.", k: [] },
  silo_g3: { d: "Concrete cement silos, fed by air slides and bucket elevators from the mills.", k: [["Loading", "Trucks drive under the silos"]] },
  silo_s2: { d: "Cement silo.", k: [] }, silo_s5: { d: "Cement silo.", k: [] },
  twin_silo_a: { d: "Twin cement silos over a truck loading lane.", k: [] },
  bulk_terminal: { d: "Warehouse and bulk truck yard. Pneumatic tankers load here; bagged cement is stored inside.", k: [] },
  bulk_office: { d: "Weighbridge and dispatch office. Every truck is weighed empty and full.", k: [] },
  power_boiler_esp: { d: "Main pulse-jet baghouse. It filters kiln and raw-mill exhaust through thousands of fabric bags before the stack.", k: [["Dust out", "typically < 10 mg/Nm³"], ["Gas", "~290,000 Nm³/h (est.)"]] },
  flue_duct: { d: "Duct carrying cleaned gas from the baghouse to the ID fan and stack.", k: [["Diameter", "~3.6 m (est.)"]] },
  id_fan_main: { d: "Induced-draft fan. It pulls the whole kiln system under slight vacuum, from the kiln hood to the stack. It's the plant's biggest single motor.", k: [["Role", "Draft for kiln + raw mill"]] },
  stack: { d: "115 m concrete chimney. The white plume is mostly condensing water vapour; the CO₂ is invisible.", k: [["Height", "~115 m (est. from photos)"], ["Plume", "Water vapour + CO₂ + N₂"]] },
  mill_stack: { d: "Steel vent stack for mill dedusting air.", k: [["Height", "~48 m"]] },
  substation: { d: "Electrical substation. A cement plant uses ~100–110 kWh per tonne of cement, most of it for grinding.", k: [] },
  dust_collector: { d: "Twin-cone cyclone dust collector, recovering coarse dust at a transfer point.", k: [] },
  fire_water_tank: { d: "Fire-water storage for the plant's hydrant and sprinkler network.", k: [] },
};

// Drawer chapters. `units` = equipment chips (click -> fly in 3D). `view` = thumbnail camera.
// `img` = Cycles render. `cam` = [x, y, z target (plant m), bearing, pitch, distance] for the live 3D thumbnail + fly-to.
export const CHAPTERS = [
  {
    id: "intro", title: "What is cement?", kicker: "Start here",
    img: "assets/img/hero_golden.jpg",
    html: `
<p><b>Portland cement</b> is a grey powder that reacts with water and hardens into stone. Mixed with sand, gravel and water, it becomes concrete, the most used material on Earth after water.</p>
<p>The heart of cement is <b>clinker</b>: marble-sized nodules made by heating limestone and clay to about <b>1,450 °C</b>. Ground with a little gypsum, clinker becomes cement.</p>
<div class="callout"><b>The whole plant in one line:</b> quarry limestone → crush → blend → grind to raw meal → preheat and calcine → burn in the kiln → cool → grind with gypsum → store → ship.</div>
<p>This plant has two kiln lines. Line 1 is older, with a 4-stage preheater. Line 2 is newer and taller, with a precalciner. Together they make roughly <b>1.5 Mt of cement a year</b>.</p>
<p class="muted">Use the flow diagram below. Each box flies the 3D model to that equipment.</p>`,
    flow: true,
  },
  {
    id: "quarry", cam: [265, -346, 8, 320, 24, 230], title: "Quarry, crushing & conveying", kicker: "Steps 1–2", steps: [1, 2],
    units: ["crusher_quarry", "conv_quarry_trestle", "conv_quarry_upper", "transfer_tower"],
    html: `
<p>Florida sits on a thick shelf of marine limestone. That is why cement plants cluster around Brooksville. The rock is drilled, blasted from benches and hauled to the <b>primary crusher</b>.</p>
<p>Crushed stone (&lt; ~100 mm) rides a long hooded <b>overland belt</b> on a steel trestle to the <b>transfer tower</b>. There, chutes send it either to pre-blending storage or straight to the cement mills as limestone filler.</p>
<div class="facts"><div><b>~1.55 t</b><span>raw material per t of clinker</span></div><div><b>~80%</b><span>of the raw mix is limestone</span></div><div><b>~1,200 t/h</b><span>quarry belt (est.)</span></div></div>`,
  },
  {
    id: "blend", cam: [-207, 116, 10, 160, 28, 340], title: "Pre-blending & raw mix design", kicker: "Step 3", steps: [3],
    units: ["long_hall", "west_storage_shed"],
    html: `
<p>Quarry rock varies from bench to bench. In the <b>pre-blending hall</b> a stacker lays it down in dozens of thin layers. A reclaimer then slices across all of them at once, so the feed that comes out has even chemistry.</p>
<p>Limestone alone is mostly CaO. The kiln also needs silica, alumina and iron oxide, which come from <b>correctives</b>: clay or sand, and iron ore or mill scale.</p>
<table class="tbl"><tr><th>Oxide</th><th>Raw meal (ignited)</th><th>Comes from</th></tr>
<tr><td>CaO</td><td>~65%</td><td>Limestone</td></tr><tr><td>SiO₂</td><td>~21%</td><td>Clay, sand</td></tr>
<tr><td>Al₂O₃</td><td>~5%</td><td>Clay, shale</td></tr><tr><td>Fe₂O₃</td><td>~3%</td><td>Iron ore, mill scale</td></tr></table>
<p class="muted">Chemists steer the mix with three ratios: <b>lime saturation factor</b> (LSF ≈ 0.92–0.98), <b>silica modulus</b> (SM ≈ 2.3–2.7) and <b>alumina modulus</b> (AM ≈ 1.3–1.8).</p>`,
  },
  {
    id: "rawmill", cam: [-3, 57, 28, 243, 20, 210], title: "Raw grinding", kicker: "Step 4", steps: [4],
    units: ["raw_mill_1", "raw_mill_2", "raw_meal_silo_1", "raw_meal_silo_2", "raw_mill_bf_2", "kiln_feed_elev_2"],
    html: `
<p>The blend is ground in <b>vertical roller mills</b>. Heavy rollers crush it on a spinning table, and hot exhaust gas from the kiln dries it at the same time. A separator returns coarse particles. Fines leave as <b>raw meal</b>, about as fine as flour (~90 µm).</p>
<p>Grinding raw meal finely matters: limestone and quartz grains must be small enough to react completely in the kiln. Coarse quartz leaves unreacted free lime in the clinker.</p>
<p>Raw meal is stored in <b>homogenising silos</b>, then lifted by bucket elevator to the top of the preheater tower.</p>`,
  },
  {
    id: "preheater", cam: [19, 29, 55, 315, 14, 300], title: "Preheater & calciner", kicker: "Step 5", steps: [5],
    units: ["preheater_1", "preheater_2", "kiln_feed_elev_1", "kiln_feed_elev_2"],
    html: `
<p>The towers are <b>cyclone preheaters</b>. Meal enters at the top and falls through 4–5 cyclone stages while hot kiln gas rises the other way. Gas cools from ~1,000 °C to ~330 °C, and meal heats to ~850 °C. It's a counter-current heat exchanger made of gravity and swirl.</p>
<p>Line 2 adds a <b>precalciner</b>: a second burner where most of the limestone breaks down before the kiln:</p>
<div class="rx">CaCO₃ <span>→</span> CaO + CO₂ <em>ΔH ≈ +178 kJ/mol · 800–900 °C</em></div>
<div class="rx">MgCO₃ <span>→</span> MgO + CO₂ <em>~600–700 °C</em></div>
<div class="rx">Al₂Si₂O₅(OH)₄ <span>→</span> Al₂O₃·2SiO₂ + 2H₂O <em>clay dehydroxylation, 450–600 °C</em></div>
<p>Calcination is the most energy-hungry step, and it releases <b>about 60% of a cement plant's CO₂</b>. That CO₂ comes from the rock itself, not from fuel.</p>`,
    chart: "temps",
  },
  {
    id: "kiln", cam: [28, -22, 9, 251, 17, 230], title: "Clinkering in the rotary kiln", kicker: "Step 6", steps: [6],
    units: ["kiln_1", "kiln_2", "pa_fan_1", "pa_fan_2"],
    html: `
<p>The <b>rotary kiln</b> is a steel tube lined with refractory brick, tilted ~3–4% and turning at ~3 rpm. Material tumbles downhill toward a coal flame at the lower end. That's the kilns turning in the 3D model.</p>
<p>As it heats up, the oxides combine into the four <b>clinker minerals</b>:</p>
<div class="rx">2CaO + SiO₂ <span>→</span> Ca₂SiO₄ <em>belite, C₂S · 900–1,200 °C</em></div>
<div class="rx">3CaO + Al₂O₃ <span>→</span> Ca₃Al₂O₆ <em>aluminate, C₃A</em></div>
<div class="rx">4CaO + Al₂O₃ + Fe₂O₃ <span>→</span> Ca₄Al₂Fe₂O₁₀ <em>ferrite, C₄AF</em></div>
<div class="rx">Ca₂SiO₄ + CaO <span>→</span> Ca₃SiO₅ <em>alite, C₃S · 1,250–1,450 °C, in the melt</em></div>
<p>At ~1,300 °C about 20–25% of the charge melts (aluminate and ferrite). Lime and belite dissolve in this liquid and crystallise as <b>alite</b>, the mineral that gives cement its early strength. The liquid also balls the material up into clinker nodules.</p>
<table class="tbl"><tr><th>Phase</th><th>Notation</th><th>Clinker %</th><th>Gives</th></tr>
<tr><td>Alite</td><td>C₃S</td><td>50–70</td><td>Early strength</td></tr><tr><td>Belite</td><td>C₂S</td><td>15–30</td><td>Late strength</td></tr>
<tr><td>Aluminate</td><td>C₃A</td><td>5–10</td><td>Fast reaction, heat</td></tr><tr><td>Ferrite</td><td>C₄AF</td><td>5–15</td><td>Grey colour, flux</td></tr></table>`,
  },
  {
    id: "cooler", cam: [40, -54, 10, 290, 26, 210], title: "Clinker cooling", kicker: "Step 7", steps: [7],
    units: ["cooler_1", "cooler_2", "cooler_bf_1", "cooler_fan_1", "cooler_stack_1", "cooler_stack_2"],
    html: `
<p>Red-hot clinker drops onto a <b>grate cooler</b>. Fans blow air up through the bed. The hottest air (~1,000 °C) returns to the kiln as <b>secondary air</b> and, on Line 2, to the calciner as <b>tertiary air</b>. That recovered heat is a large part of a modern kiln's efficiency.</p>
<p>Cooling has to be <b>fast</b>. Slow cooling lets alite decompose back to belite and free lime, and grows large periclase (MgO) crystals that can cause expansion later. Quenching locks in the reactive minerals.</p>
<p>Leftover cooler air is filtered and released through the short cooler stacks.</p>`,
  },
  {
    id: "coal", cam: [170, 10, 10, 270, 25, 270], title: "Coal handling & firing", kicker: "Step 9", steps: [9],
    units: ["rail_siding", "conv_bridge_ene", "coal_shed", "coal_mill_bldg"],
    html: `
<p>Coal (and often petroleum coke) arrives by rail, is dumped from the viaduct and stored under the A-frame shed. The <b>coal mill</b> dries and grinds it to a fine powder, which is blown pneumatically into the kiln burner and the calciner.</p>
<div class="rx">C + O₂ <span>→</span> CO₂ <em>ΔH ≈ −394 kJ/mol</em></div>
<div class="rx">S + O₂ <span>→</span> SO₂ <span class="then">→</span> captured by CaO as CaSO₄ in the kiln</div>
<p>A precalciner kiln needs about <b>3.0–3.4 GJ of heat per tonne of clinker</b>. The coal ash isn't waste: it melts into the clinker and counts as part of the raw mix.</p>
<p class="muted">Coal dust can explode, so coal mills run inerted (low oxygen) and have explosion vents and CO monitoring.</p>`,
  },
  {
    id: "cementmill", cam: [-10, -105, 15, 20, 26, 280], title: "Clinker storage & cement grinding", kicker: "Steps 8 & 10", steps: [8, 10],
    units: ["silo_s1", "finish_mill_a", "finish_mill_b", "finish_mill_c"],
    html: `
<p>Clinker goes to the <b>clinker silo</b>, then to the <b>cement mills</b>: ball mills, rotating drums part-filled with steel balls. Clinker is ground with about <b>5% gypsum</b> and some limestone into cement, finer than flour.</p>
<p><b>Why gypsum?</b> Without it, the aluminate (C₃A) reacts with water almost instantly and concrete stiffens in minutes (a "flash set"). Sulfate makes it form ettringite instead, which coats the aluminate and slows it down:</p>
<div class="rx">C₃A + 3CŜH₂ + 26H <span>→</span> C₆AŜ₃H₃₂ <em>ettringite</em></div>
<p class="muted">The mill gets hot (~110 °C), partly dehydrating gypsum to hemihydrate (CaSO₄·½H₂O). Too much can cause "false set". Mill temperature is controlled with water spray.</p>
<div class="facts"><div><b>~35 kWh/t</b><span>to grind cement</span></div><div><b>~4,000 cm²/g</b><span>Blaine fineness</span></div><div><b>5–15%</b><span>limestone in Type IL</span></div></div>`,
  },
  {
    id: "dispatch", cam: [75, -200, 15, 40, 25, 260], title: "Cement storage & dispatch", kicker: "Steps 11–12", steps: [11, 12],
    units: ["silo_g3", "silo_s2", "twin_silo_a", "bulk_terminal", "bulk_office"],
    html: `
<p>Cement is moved by <b>air slides</b> (inclined fabric-bottom troughs where aerated powder flows like a liquid) and bucket elevators into <b>concrete silos</b>, one product per silo.</p>
<p>Bulk tankers drive under the silos and load through telescopic spouts. The weighbridge checks every truck in and out. Most of this plant's cement leaves by road to Florida's ready-mix and precast plants. The tankers in the 3D model loop through this yard.</p>`,
  },
  {
    id: "emissions", cam: [-95, 85, 45, 63, 14, 340], title: "Stacks, emissions & the white plume", kicker: "Steps 13–14", steps: [13, 14],
    units: ["power_boiler_esp", "id_fan_main", "flue_duct", "stack", "mill_stack", "dust_collector", "substation"],
    html: `
<p>Kiln and raw-mill exhaust passes through the <b>main baghouse</b>, where thousands of fabric filter bags catch the dust. The <b>ID fan</b> then pushes it up the <b>115 m stack</b>. The same ID fan keeps the whole kiln under slight suction.</p>
<p><b>The white plume you see (in GTA too) is mostly water vapour</b> condensing in cooler air. The CO₂ is invisible.</p>
<div class="facts"><div><b>~0.52 t</b><span>CO₂ / t clinker from CaCO₃ (process)</span></div><div><b>~0.30 t</b><span>CO₂ / t clinker from fuel</span></div><div><b>~8%</b><span>of global CO₂ comes from cement</span></div></div>
<p>NOₓ from the hot flame is reduced by injecting ammonia or urea where the gas is ~900 °C (SNCR):</p>
<div class="rx">4NO + 4NH₃ + O₂ <span>→</span> 4N₂ + 6H₂O</div>
<p>Sulfur in the fuel is mostly captured by the alkaline meal. Dust from transfer points and silo tops goes to small bag filters and cyclone collectors around the site.</p>`,
  },
  {
    id: "hydration", title: "After the plant: why concrete hardens", kicker: "Chemistry",
    html: `
<p>Add water and the clinker minerals <b>hydrate</b>. Their main product is calcium silicate hydrate, <b>C-S-H</b>, a nano-crystalline gel that glues sand and stone together:</p>
<div class="rx">2C₃S + 6H <span>→</span> C₃S₂H₃ + 3CH <em>hours to weeks: early strength + heat</em></div>
<div class="rx">2C₂S + 4H <span>→</span> C₃S₂H₃ + CH <em>weeks to years: late strength</em></div>
<p>CH is portlandite, Ca(OH)₂. It keeps concrete at pH ~12.5, which protects the steel rebar from rust.</p>
<p class="muted">In the long run, concrete slowly re-absorbs some CO₂ (carbonation): CH + CO₂ → CaCO₃ + H₂O. The limestone comes back as limestone.</p>`,
  },
];

// Process flow diagram boxes for the intro chapter (click -> chapter + 3D fly)
export const FLOWBOX = [
  ["Quarry", "quarry", "crusher_quarry"], ["Pre-blend", "blend", "long_hall"], ["Raw mill", "rawmill", "raw_mill_2"],
  ["Preheater", "preheater", "preheater_2"], ["Kiln", "kiln", "kiln_2"], ["Cooler", "cooler", "cooler_2"],
  ["Cement mill", "cementmill", "finish_mill_b"], ["Silos", "dispatch", "silo_g3"], ["Trucks", "dispatch", "bulk_terminal"],
];
export const FLOWSIDE = [["Coal mill", "coal", "coal_mill_bldg", 4], ["Baghouse + stack", "emissions", "stack", 3, true], ["Gypsum", "blend", "west_storage_shed", 6]];

// Temperature profile through a precalciner kiln system (typical values)
export const TEMPS = {
  x: ["Cyclone 1", "Cyclone 2", "Cyclone 3", "Cyclone 4", "Calciner", "Kiln inlet", "Mid kiln", "Burning zone", "Cooler", "Clinker out"],
  gas: [330, 520, 680, 820, 900, 1100, 1400, 1950, 1000, null],
  material: [60, 450, 640, 760, 870, 900, 1150, 1450, 1250, 100],
};

export const STORY = `
<p>I was watching a GTA VI gameplay stream and spotted columns and emission plumes on the skyline. I paused to work out where I was.</p>
<p>GTA VI's map is based on Florida, and I was in the <b>Balsero</b> region. There's an industrial park there, similar to a few real industrial sites in Florida. The plant I was looking at reminded me most of the <b>CEMEX Brooksville South cement plant</b>.</p>
<p>I opened it in Google Earth Pro and realised it could be understood, and built. I gave Claude satellite views of the site, real-life photos people had posted online (shout-out to my dude <b>Don Dyer</b>), and some basic information about the plant. Claude came up with a working 3D model of the whole cement plant.</p>
<p>I ran it in Blender, improved the visibility, shadows and sky, and tuned it as close as I could to what I saw in the gameplay. Then I baked the Cycles lighting into this web viewer so you can fly around it yourself.</p>
<p>It's crazy how far satellite images alone get you with models like this. <b>What if we had an entire engineering-docs suite?</b> That's next time. Stay tuned.</p>`;

export const METHOD = [
  ["Satellite + photos", "Google Earth Pro views and public photos, used as reference only (not included)"],
  ["Layout JSON", "Every unit placed, sized and tagged with a confidence level in plant_layout.json"],
  ["Procedural Blender", "Python generators build all 78 units. No downloaded 3D assets"],
  ["Cycles look", "CC0 textures + HDRI sky, AgX, hero renders"],
  ["Light bake", "Cycles lighting baked to lightmaps, so the web view matches the renders"],
  ["Web viewer", "three.js, free camera, process guide. You're here"],
];
