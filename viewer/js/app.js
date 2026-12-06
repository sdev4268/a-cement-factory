import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";
import { RGBELoader } from "three/addons/loaders/RGBELoader.js";
import { SITE, CATS, EQUIP, CHAPTERS, FLOWBOX, FLOWSIDE, TEMPS, STORY, METHOD } from "./content.js";

const $ = s => document.querySelector(s);
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const isTouch = matchMedia("(pointer: coarse)").matches;
const narrow = () => innerWidth < 820;

// ------------------------------------------------------------------ renderer, scene, camera
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.AgXToneMapping;           // same view transform as the Cycles hero renders
renderer.toneMappingExposure = 1.05;
renderer.domElement.id = "gl";
$("#stage").appendChild(renderer.domElement);
const labelR = new CSS2DRenderer();
labelR.domElement.id = "labels";
$("#stage").appendChild(labelR.domElement);

const scene = new THREE.Scene();
const FOG = { real: 0xc9d3dc, gta: 0xd9d4c4 };
scene.background = new THREE.Color(FOG.real);
scene.fog = new THREE.FogExp2(FOG.real, 0.00016);
const camera = new THREE.PerspectiveCamera(38, 1, 0.5, 14000);
const controls = new OrbitControls(camera, renderer.domElement);
Object.assign(controls, { enableDamping: true, dampingFactor: 0.08, zoomToCursor: true, screenSpacePanning: false,
  minDistance: 2, maxDistance: 7000, maxPolarAngle: Math.PI * 0.62, rotateSpeed: 0.6, panSpeed: 1.0 });

const SIDE_W = 340, DRAWER_W = 500;
function viewOffset() {
  const w = innerWidth, h = innerHeight;
  const ox = narrow() ? 0 : ((ui.drawer ? DRAWER_W : 0) - (ui.side ? SIDE_W : 0)) / 2;
  if (ox) camera.setViewOffset(w, h, ox, 0, w, h); else camera.clearViewOffset();
}
const ui = { side: !narrow(), drawer: false };
function resize() {
  renderer.setSize(innerWidth, innerHeight); labelR.setSize(innerWidth, innerHeight);
  camera.aspect = innerWidth / innerHeight; viewOffset(); camera.updateProjectionMatrix();
}
resize(); addEventListener("resize", resize);

// ------------------------------------------------------------------ light: low warm sun az 232 / el 24 + HDRI sky
const hemi = new THREE.HemisphereLight(0xdfe9f5, 0x5a5a40, 0.25); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffdcb3, 3.2);
const az = THREE.MathUtils.degToRad(232), elv = THREE.MathUtils.degToRad(24);
sun.position.set(Math.sin(az) * Math.cos(elv), Math.sin(elv), -Math.cos(az) * Math.cos(elv)).multiplyScalar(1500);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -560, right: 560, top: 460, bottom: -460, near: 10, far: 4000 });
sun.shadow.normalBias = 0.6; sun.shadow.bias = -0.0005;
scene.add(sun, sun.target);

// world metres (x east, y north, z up) -> three.js (Y up, -Z north)
const W = (x, y, z = 0) => new THREE.Vector3(x, z, -y);
const toPlant = v => [v.x, -v.z, v.y];
const HOME = W(40, -60, 20);

// ------------------------------------------------------------------ camera moves
let fly = null;
function flyTo(target, pos, ms = 1100) {
  if (mode === "fly") setMode("orbit");
  fly = { t0: performance.now(), ms, a: [controls.target.clone(), camera.position.clone()], b: [target.clone(), pos.clone()] };
}
// bearing: compass direction the camera looks (deg, 0 = north); pitch: degrees above horizontal
function viewAt(target, bearing, pitch, dist, instant = false) {
  const h = THREE.MathUtils.degToRad(bearing), p = THREE.MathUtils.degToRad(pitch);
  const pos = target.clone().add(W(-Math.sin(h) * Math.cos(p) * dist, -Math.cos(h) * Math.cos(p) * dist, Math.sin(p) * dist));
  if (instant) { controls.target.copy(target); camera.position.copy(pos); controls.update(); }
  else flyTo(target, pos);
}
function camBearing() {
  const d = camera.getWorldDirection(new THREE.Vector3());
  return Math.atan2(d.x, -d.z);   // radians, 0 = north, clockwise
}

// ------------------------------------------------------------------ photo textures (CC0, Poly Haven), world-space triplanar
const TEXSET = {
  concrete: ["concrete", 4, .7, 0, 1], concrete_dark: ["concrete", 4, .7, 0, 1], concrete_warm: ["concrete", 4, .7, 0, 1],
  ground: ["gravel", 3, .8, .22, 0], dust: ["gravel", 3, .8, .22, 0], gravel: ["gravel", 3, .8, .22, 0],
  grass: ["grass", 3, .6, .10, 0], asphalt: ["asphalt", 5, .8, .22, 0], limestone: ["rock", 8, .8, .22, 0],
  steel: ["rust", 3, .45, 0, 1], steel_dark: ["rust", 3, .45, 0, 1], red_truss: ["rust", 3, .35, 0, 1],
  blue_frame: ["rust", 3, .35, 0, 1], kiln_shell: ["rust", 3, .6, 0, 1], rust: ["rust", 3, .9, 0, 1],
  roof: ["corrugated", 3, .7, 0, 1], cladding: ["corrugated", 3, .7, 0, 1],
};
const texMean = await fetch("assets/tex/mean.json").then(r => r.json()).catch(() => ({}));
const texCache = {}, patched = new Set();
function photoMap(set) {
  if (!texCache[set]) {
    const t = new THREE.TextureLoader().load(`assets/tex/${set}_diff.jpg`);
    t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.anisotropy = renderer.capabilities.getMaxAnisotropy();
    texCache[set] = t;
  }
  return texCache[set];
}
function photoTexture(mat, lm = null) {   // lm = { fb } for baked materials (fb: open-ground light beyond the terrain window)
  const ts = TEXSET[mat.name];
  if (patched.has(mat)) return;
  patched.add(mat);
  if (!ts && !lm) return;
  const lmKey = lm ? (lm.fb ? "lmf" : "lm") : "";
  if (!ts) { mat.onBeforeCompile = sh => lmPatch(sh, lm.fb); mat.customProgramCacheKey = () => lmKey; return; }
  const [set, tile, str, col, grime] = ts;
  const uni = { uTex: { value: photoMap(set) }, uTile: { value: tile }, uStr: { value: str }, uCol: { value: col },
                uMu: { value: texMean[set] ?? 0.2 }, uK2: { value: mat.name === "grass" ? 0.12 : 0.18 }, uGrime: { value: grime } };
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, uni);
    sh.vertexShader = "varying vec3 vWP; varying vec3 vWN;\n" + sh.vertexShader.replace("#include <project_vertex>",
      "#include <project_vertex>\n vWP = (modelMatrix * vec4(transformed, 1.0)).xyz; vWN = normalize(mat3(modelMatrix) * normal);");
    sh.fragmentShader = `varying vec3 vWP; varying vec3 vWN;
uniform sampler2D uTex; uniform float uTile, uStr, uCol, uMu, uK2, uGrime;
vec3 triS(vec3 p, vec3 w) { return texture2D(uTex, p.zy).rgb * w.x + texture2D(uTex, p.xz).rgb * w.y + texture2D(uTex, p.xy).rgb * w.z; }
` + sh.fragmentShader.replace("#include <color_fragment>", `#include <color_fragment>
{
  const vec3 LW = vec3(.2126, .7152, .0722);
  vec3 w = pow(abs(normalize(vWN)), vec3(4.0)); w /= (w.x + w.y + w.z);
  vec3 c1 = triS(vWP / uTile, w);
  vec3 p2 = vWP / (uTile * 7.3); p2.xz = mat2(0.825, -0.565, 0.565, 0.825) * p2.xz;
  vec3 c2 = triS(p2, w);
  float m1 = mix(0.55, 1.45, clamp((dot(c1, LW) - (uMu - 0.3)) / 0.6, 0.0, 1.0));
  float m2 = mix(1.0 - uK2, 1.0 + uK2, clamp((dot(c2, LW) - (uMu - 0.25)) / 0.5, 0.0, 1.0));
  vec3 base = diffuseColor.rgb;
  diffuseColor.rgb = mix(base, base * m1, uStr) * m2;
  vec3 pc = 0.5 * (c1 + c2);
  diffuseColor.rgb = mix(diffuseColor.rgb, 0.5 * pc + 0.5 * pc * diffuseColor.rgb, uCol);
  if (uGrime > 0.5) {
    float side = 1.0 - w.y;
    float st = dot(texture2D(uTex, vec2((vWP.x + vWP.z) / uTile * 0.4, vWP.y / uTile * 0.0125)).rgb, LW);
    diffuseColor.rgb *= mix(1.0, mix(1.03, 0.80, clamp((st - uMu) / 0.3 + 0.5, 0.0, 1.0)), side);
    diffuseColor.rgb *= mix(mix(0.72, 1.0, smoothstep(0.0, 7.0, vWP.y)), 1.0, 1.0 - side);
  }
}`);
    if (lm) lmPatch(sh, lm.fb);
  };
  mat.customProgramCacheKey = () => "photo" + lmKey;
  mat.needsUpdate = true;
}
// Baked-light lookup, patched into MeshBasicMaterial:
//  - terrain: beyond the baked window, fade to the open-ground value
//  - plant: texels the bake left black (faces the generators wound inward, which Cycles bakes from inside)
//    get an analytic sun + sky estimate instead, calibrated to the baked open-ground value (~6 for a sunlit roof)
const SUN_DIR = sun.position.clone().normalize();
function lmPatch(sh, fb) {
  sh.uniforms.uLmFallback = { value: fb || new THREE.Vector3() };
  sh.uniforms.uSunDir = { value: SUN_DIR };
  sh.vertexShader = "varying vec3 vLmN;\n" + sh.vertexShader.replace("#include <project_vertex>",
    "#include <project_vertex>\n vLmN = normalize(mat3(modelMatrix) * normal);");
  sh.fragmentShader = "uniform vec3 uLmFallback; uniform vec3 uSunDir; varying vec3 vLmN;\n" + sh.fragmentShader.replace(
    "reflectedLight.indirectDiffuse += lightMapTexel.rgb * lightMapIntensity * RECIPROCAL_PI;",
    `vec3 lmv = lightMapTexel.rgb * lightMapIntensity;
     vec3 ln = normalize(vLmN) * (gl_FrontFacing ? 1.0 : -1.0);
     vec3 est = PI * (vec3(.85, .92, 1.0) * (1.3 + 0.4 * ln.y) + vec3(1.0, .86, .70) * 10.5 * max(dot(ln, uSunDir), 0.0));
     lmv = mix(est, lmv, smoothstep(0.08, 0.35, dot(lmv, vec3(.2126, .7152, .0722)) / PI));
     ${fb ? `vec2 lq = vLightMapUv; float le = min(min(lq.x, 1.0 - lq.x), min(lq.y, 1.0 - lq.y));
     lmv = mix(uLmFallback, lmv, smoothstep(0.0, 0.03, le) * step(0.0, le));` : ""}
     reflectedLight.indirectDiffuse += lmv * RECIPROCAL_PI;`);
}

// ------------------------------------------------------------------ baked lighting (tools/bake_lightmaps.py)
const LM = await fetch("assets/lightmaps.json").then(r => r.ok ? r.json() : null).catch(() => null);
const lmTex = {};
function lightmap(group) {
  if (!lmTex[group]) {
    const t = new THREE.TextureLoader().load(`assets/lm_${group}.jpg`);
    t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.channel = 0;
    t.anisotropy = renderer.capabilities.getMaxAnisotropy();
    lmTex[group] = t;
  }
  return lmTex[group];
}
const bakedCache = {}, bakedMeshes = [];
function bakedMaterial(src, group) {
  const key = src.name + "|" + group;
  if (!bakedCache[key]) {
    const m = new THREE.MeshBasicMaterial({ color: src.color.clone(), side: THREE.DoubleSide, lightMap: lightmap(group), lightMapIntensity: LM.K * Math.PI });
    m.name = src.name;
    if (src.name === "water") m.color.multiplyScalar(0.6);
    if (src.name === "coal") m.color.setRGB(0.045, 0.042, 0.04);   // generator albedo 0.003 reads as a hole; real coal ~0.04-0.06
    const fb = group === "terrain" ? new THREE.Vector3(...LM.terrain_fallback_linear).multiplyScalar(Math.PI) : null;
    photoTexture(m, { fb });
    bakedCache[key] = m;
  }
  return bakedCache[key];
}
const PROFILES = {
  baked:    { exposure: 0.66, sun: 28.0, env: 2.0, hemi: 0.0, bg: 1.3 },
  realtime: { exposure: 1.05, sun: 3.2, env: 0.55, hemi: 0.25, bg: 1.0 },
};
const state = { baked: false, gta: true };   // realtime by default (user preference); baked is a toggle
function applyProfile() {
  for (const o of bakedMeshes) o.material = state.baked ? o.userData.bakedMat : o.userData.rtMat;
  const P = PROFILES[state.baked && LM ? "baked" : "realtime"];
  renderer.toneMappingExposure = P.exposure * (state.gta ? 1.06 : 1); sun.intensity = P.sun;
  scene.environmentIntensity = P.env; scene.backgroundIntensity = P.bg; hemi.intensity = P.hemi;
  const f = state.baked ? "saturate(1.12) contrast(1.04)" : "";
  // GTA VI grade: punchier, warmer, hazier (matched by eye to the gameplay frame)
  renderer.domElement.style.filter = state.gta ? "saturate(1.32) contrast(1.1) brightness(1.03) sepia(0.07)" : f;
  scene.fog.color.set(state.gta ? FOG.gta : FOG.real);
  scene.fog.density = state.gta ? 0.00022 : 0.00016;
  document.body.classList.toggle("gta", state.gta);
}

new RGBELoader().load("assets/sky_2k.hdr", tex => {
  tex.mapping = THREE.EquirectangularReflectionMapping;
  const phiH = (0.595 - 0.5) * 2 * Math.PI, phiS = Math.atan2(-Math.cos(az), Math.sin(az));   // HDRI sun -> our sun azimuth
  const rot = new THREE.Euler(0, phiS - phiH, 0);
  scene.background = tex; scene.environment = tex;
  scene.backgroundRotation.copy(rot); scene.environmentRotation.copy(rot);
  applyProfile();
});

// ------------------------------------------------------------------ data
const [layout, flow] = await Promise.all([
  fetch("data/plant_layout.json").then(r => r.json()),
  fetch("data/process_flow.json").then(r => r.json()),
]);
const U = Object.fromEntries(layout.units.map(u => [u.id, u]));
const stepOf = {};
for (const s of flow.steps) for (const id of s.units) stepOf[id] = s;
const catOfStep = n => CATS.find(c => c.steps.includes(n)) || CATS[CATS.length - 1];

function unitAnchor(id, frac = 1) {
  const u = U[id];
  if (!u) return W(0, 0, 0);
  if (u.p0_m && u.type !== "shed") {
    const a = u.p0_m, b = u.p1_m;
    return W((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ((a[2] + b[2]) / 2) * frac + (frac >= 1 ? 4 : 0));
  }
  const h = u.height_m || 10;
  return W(u.position_m[0], u.position_m[1], h * frac + (frac >= 1 ? 3 : 0));
}

// ------------------------------------------------------------------ model
const trees = [], kilns = [], terrainMeshes = [];
let plantRoot = null;
const GLB = LM ? "assets/model/plant_baked.glb" : "assets/model/plant.glb";
const modelReady = new Promise((resolve, reject) => new GLTFLoader().load(GLB, gltf => {
  gltf.scene.traverse(o => {
    if (!o.isMesh) return;
    const isTree = /^tree/i.test(o.name) || /^tree/i.test(o.parent?.name || "");
    if (isTree) trees.push(o);
    o.castShadow = !isTree; o.receiveShadow = true;
    if (o.material) { o.material.side = THREE.DoubleSide; if (o.material.name === "coal") o.material.color.setRGB(0.045, 0.042, 0.04); photoTexture(o.material); }
    const grp = o.userData.lm || o.parent?.userData?.lm;
    if (grp === "terrain") terrainMeshes.push(o);
    if (LM && grp && o.geometry.attributes.uv) {
      o.userData.rtMat = o.material;
      o.userData.bakedMat = bakedMaterial(o.material, grp);
      bakedMeshes.push(o);
    }
  });
  plantRoot = gltf.scene;
  scene.add(gltf.scene);
  for (const id of ["kiln_1", "kiln_2"]) {           // rotating kilns, ~3 rpm about their own axis
    const o = gltf.scene.getObjectByName(id), u = U[id];
    if (!o || !u) continue;
    const a = W(...u.p0_m), b = W(...u.p1_m);
    kilns.push({ o, a, axis: b.clone().sub(a).normalize() });
    o.matrixAutoUpdate = false;
  }
  applyProfile();
  resolve();
}, xhr => {
  if (xhr.total) setProgress(0.15 + 0.6 * xhr.loaded / xhr.total, "Loading the plant");
}, err => { $("#loadMsg").textContent = `Could not load ${GLB}. Serve this folder over http (see README).`; console.error(err); reject(err); }));

// ------------------------------------------------------------------ loading screen
function setProgress(f, msg) {
  $("#loadBar").style.width = Math.round(f * 100) + "%";
  if (msg) $("#loadMsg").textContent = msg;
}
setProgress(0.1, "Loading the plant");

// ------------------------------------------------------------------ flows (material streams)
function waypoints(tok) {
  if (Array.isArray(tok)) return [W(...tok)];
  if (tok.startsWith("conv:")) {
    const [, id, rev] = tok.split(":"); const u = U[id];
    const pts = [W(...u.p0_m.slice(0, 2), u.p0_m[2] + 2), W(...u.p1_m.slice(0, 2), u.p1_m[2] + 2)];
    return rev ? pts.reverse() : pts;
  }
  if (tok.startsWith("kiln:")) {
    const [, id, end] = tok.split(":"); const p = U[id][end === "in" ? "p0_m" : "p1_m"];
    return [W(p[0], p[1], p[2])];
  }
  const [id, f] = tok.split("@");
  return [unitAnchor(id, f ? parseFloat(f) : 1)];
}
const flowRoot = new THREE.Group(); flowRoot.visible = false; scene.add(flowRoot);
const movers = [], xrayMats = [];
const sphere = new THREE.SphereGeometry(1, 10, 8);
const xm = m => (xrayMats.push(m), m);
for (const st of flow.streams) {
  const col = new THREE.Color(st.color);
  const group = new THREE.Group(); group.name = st.id; flowRoot.add(group); st.group = group;
  for (const p of st.paths) {
    const pts = p.pts.flatMap(waypoints);
    const schem = new Set(p.schematic_legs || []);
    const legSchem = [];
    for (let i = 0; i < p.pts.length; i++) {
      const n = waypoints(p.pts[i]).length;
      for (let k = 0; k < n - 1; k++) legSchem.push(false);
      if (i < p.pts.length - 1) legSchem.push(schem.has(i));
    }
    const segLen = []; let total = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1], L = a.distanceTo(b);
      segLen.push(L); total += L;
      if (L < 0.5) continue;
      if (legSchem[i]) {
        const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]),
          xm(new THREE.LineDashedMaterial({ color: col, dashSize: 6, gapSize: 4, transparent: true, opacity: 0.9 })));
        ln.computeLineDistances(); ln.renderOrder = 20; group.add(ln);
      } else {
        const tb = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(a, b), 1, 0.9, 6, false),
          xm(new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.55 })));
        tb.renderOrder = 20; group.add(tb);
      }
    }
    const count = Math.max(2, Math.floor(total / 16));
    const inst = new THREE.InstancedMesh(sphere, xm(new THREE.MeshBasicMaterial({ color: col })), count);
    inst.renderOrder = 21; group.add(inst);
    movers.push({ inst, pts, segLen, total, count, speed: st.id === "gas" ? 22 : 14 });
  }
}
function setXray(on) { for (const m of xrayMats) { m.depthTest = !on; m.needsUpdate = true; } }
setXray(true);
const tmpO = new THREE.Object3D();
function updateMovers(t) {
  for (const m of movers) {
    for (let k = 0; k < m.count; k++) {
      let s = ((t * m.speed) + k * m.total / m.count) % m.total, i = 0;
      while (i < m.segLen.length - 1 && s > m.segLen[i]) { s -= m.segLen[i]; i++; }
      tmpO.position.lerpVectors(m.pts[i], m.pts[i + 1], m.segLen[i] ? s / m.segLen[i] : 0);
      tmpO.scale.setScalar(1.6); tmpO.updateMatrix(); m.inst.setMatrixAt(k, tmpO.matrix);
    }
    m.inst.instanceMatrix.needsUpdate = true;
  }
}

// ------------------------------------------------------------------ plant life: plumes, traffic, workers
const LIFE = layout.life || {};
const lifeRoot = new THREE.Group(); scene.add(lifeRoot);
const windDir = (() => { const b = THREE.MathUtils.degToRad(LIFE.wind_toward_deg ?? 40); return W(Math.sin(b), Math.cos(b), 0).normalize(); })();
const puffTexs = [0, 1, 2, 3].map(seed => {
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const g = c.getContext("2d");
  let r = seed * 9301 + 49297; const rnd = () => (r = (r * 9301 + 49297) % 233280) / 233280;
  const sx = Math.sin(az) * 40, sy = -Math.sin(elv) * 40;
  for (let i = 0; i < 26; i++) {
    const a = rnd() * 6.283, d = Math.sqrt(rnd()) * 70, x = 128 + Math.cos(a) * d, y = 128 + Math.sin(a) * d, rad = 30 + rnd() * 34;
    const lit = 0.5 + 0.5 * Math.max(-1, Math.min(1, ((x - 128) * sx + (y - 128) * sy) / 4000));
    const v = Math.round(200 + 55 * lit), gr = g.createRadialGradient(x, y, 2, x, y, rad);
    gr.addColorStop(0, `rgba(${v},${v - 4},${v - 10},0.30)`); gr.addColorStop(1, `rgba(${v},${v},${v},0)`);
    g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
});
const plumes = [];
function addPlume(pl, base, n, life, op) {
  const puffs = [];
  for (let i = 0; i < n; i++) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: puffTexs[i % 4], transparent: true, depthWrite: false, opacity: op, rotation: Math.random() * 6.283 }));
    lifeRoot.add(sp); puffs.push({ sp, t0: i / n, j: new THREE.Vector3(Math.random() - .5, Math.random() - .5, Math.random() - .5) });
  }
  plumes.push({ pl, base, puffs, life, op });
}
for (const pl of (LIFE.plumes || [])) {
  const u = U[pl.unit]; if (!u) continue;
  addPlume(pl, W(u.position_m[0], u.position_m[1], u.height_m + 1), Math.round(30 + pl.length_m / 8), 14 + pl.length_m / 25, 0.6);
}
for (const id of ["cooler_stack_1", "cooler_stack_2", "mill_stack"]) {
  const u = U[id]; if (!u) continue;
  addPlume({ rise_m: 14, length_m: 50, r0_m: 1.2, r1_m: 7, density: 0.02 }, W(u.position_m[0], u.position_m[1], u.height_m + 0.5), 18, 8, 0.35);
}
function updatePlumes(t) {
  const g = state.gta ? 1 : 0;   // GTA plumes: taller, whiter, rise more before bending
  for (const P of plumes) {
    const rise = P.pl.rise_m * (1 + 0.6 * g), len = P.pl.length_m * (1 + 0.15 * g);
    for (const q of P.puffs) {
      const k = ((t / P.life) + q.t0) % 1;
      const r = P.pl.r0_m + (P.pl.r1_m - P.pl.r0_m) * k ** 0.9;
      q.sp.position.copy(P.base).addScaledVector(windDir, len * k ** (1.3 + 0.4 * g)).add(new THREE.Vector3(0, rise * (1 - (1 - k) ** 2.2), 0)).addScaledVector(q.j, r * 0.6);
      q.sp.scale.setScalar(r * 2.8);
      q.sp.material.rotation += 0.0015;
      q.sp.material.color.setScalar(state.gta ? 1.45 : 1);
      q.sp.material.opacity = (k < 0.06 ? k / 0.06 : 1) * (1 - k) ** 1.2 * (P.pl.density > 0.03 ? 0.95 : 0.7) * (1 + 0.25 * g);
    }
  }
}
const Mstd = c => new THREE.MeshStandardMaterial({ color: c, roughness: 0.5, metalness: 0.2 });
const carCols = [0xe8e8e6, 0x111114, 0x55585c, 0xa0a3a6, 0x8a1410, 0x1c2f6b, 0xd4b106];
function makeVehicle(kind) {
  const g = new THREE.Group();
  if (kind === "tanker") {
    const cab = new THREE.Mesh(new THREE.BoxGeometry(2.6, 2.6, 2.5), Mstd(0xeeeeee)); cab.position.set(7.2, 1.9, 0); g.add(cab);
    for (const x of [2.5, -3.5]) {
      const tk = new THREE.Mesh(new THREE.CylinderGeometry(1.25, 1.25, 5.2, 14), Mstd(0xc8cacc));
      tk.rotation.z = Math.PI / 2; tk.position.set(x, 2.6, 0); g.add(tk);
    }
  } else {
    const body = new THREE.Mesh(new THREE.BoxGeometry(4.8, 0.9, 1.9), Mstd(carCols[Math.floor(Math.random() * carCols.length)])); body.position.y = 0.8; g.add(body);
    const cab = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.65, 1.7), Mstd(0x1a2228)); cab.position.set(-0.2, 1.55, 0); g.add(cab);
  }
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  return g;
}
function pathOf(pts) {
  const P = pts.map(p => W(p[0], p[1], p[2] ?? 0)); const seg = []; let tot = 0;
  for (let i = 0; i < P.length - 1; i++) { const L = P[i].distanceTo(P[i + 1]); seg.push(L); tot += L; }
  return { P, seg, tot };
}
function at(path, s, out) {
  s = ((s % path.tot) + path.tot) % path.tot; let i = 0;
  while (i < path.seg.length - 1 && s > path.seg[i]) { s -= path.seg[i]; i++; }
  out.lerpVectors(path.P[i], path.P[i + 1], path.seg[i] ? s / path.seg[i] : 0);
  return path.P[i + 1].clone().sub(path.P[i]);
}
const movers2 = [];
const road = (layout.terrain.roads || [])[0];
if (road) {
  const fwd = pathOf(road.path_m), back = pathOf([...road.path_m].reverse());
  const off = (path, d) => ({ ...path, P: path.P.map((p, i) => {
    const a = path.P[Math.max(0, i - 1)], b = path.P[Math.min(path.P.length - 1, i + 1)];
    const dir = b.clone().sub(a).normalize(); return p.clone().add(new THREE.Vector3(-dir.z, 0, dir.x).multiplyScalar(d)); }) });
  const lanes = [off(fwd, 3.2), off(back, 3.2)];
  for (let i = 0; i < 14; i++) {
    const lane = lanes[i % 2], v = makeVehicle(i % 5 === 0 ? "tanker" : "car");
    lifeRoot.add(v); movers2.push({ v, path: lane, s0: Math.random() * lane.tot, speed: i % 5 === 0 ? 16 : 20 + Math.random() * 6 });
  }
}
const loadLoop = pathOf([[6.3, -241.3], [40, -225], [76, -190], [76, -164], [96, -175], [113, -199], [99, -235], [40, -258], [6.3, -241.3]]);
for (let i = 0; i < 3; i++) { const v = makeVehicle("tanker"); lifeRoot.add(v); movers2.push({ v, path: loadLoop, s0: i * loadLoop.tot / 3, speed: 4 }); }
function makeWorker() {
  const g = new THREE.Group();
  const legs = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.88, 6), Mstd(0x1f2a44)); legs.position.y = 0.44; g.add(legs);
  const vest = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.23, 0.6, 6), Mstd(Math.random() < .55 ? 0xff6a0d : 0xd8f21a)); vest.position.y = 1.18; g.add(vest);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6), Mstd(0x9e7259)); head.position.y = 1.56; g.add(head);
  const hat = new THREE.Mesh(new THREE.SphereGeometry(0.15, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2), Mstd(0xf2f2ee)); hat.position.y = 1.62; g.add(hat);
  g.scale.setScalar(1.6); return g;
}
for (const w of [[[-106, 31], [-130, 45], [-181, 43], [-160, 42], [-106, 31]], [[-90, 20], [-50, 10], [-20, 0], [10, 5], [30, 20], [-20, 0], [-90, 20]],
  [[40, 20], [60, 30], [70, 10], [56, -20], [40, 20]], [[100, -230], [120, -250], [135, -270], [100, -230]],
  [[-40, -60], [-10, -80], [0, -100], [-40, -60]], [[145, -30], [150, -10], [140, 10], [145, -30]]]) {
  const path = pathOf(w.map(p => [p[0], p[1], 0]));
  for (let k = 0; k < 3; k++) { const v = makeWorker(); lifeRoot.add(v); movers2.push({ v, path, s0: Math.random() * path.tot, speed: 1.4 + Math.random() * 0.4, walker: true }); }
}
const tmpV = new THREE.Vector3(), qK = new THREE.Quaternion(), mK = new THREE.Matrix4();
function updateLife(t) {
  updatePlumes(t);
  for (const m of movers2) {
    const dir = at(m.path, m.s0 + t * m.speed, tmpV);
    m.v.position.copy(tmpV); m.v.rotation.y = Math.atan2(-dir.z, dir.x);
    if (m.walker) m.v.position.y = Math.abs(Math.sin(t * 9 + m.s0)) * 0.08;
  }
  for (const k of kilns) {
    qK.setFromAxisAngle(k.axis, t * 0.31);
    mK.makeTranslation(k.a.x, k.a.y, k.a.z).multiply(new THREE.Matrix4().makeRotationFromQuaternion(qK)).multiply(new THREE.Matrix4().makeTranslation(-k.a.x, -k.a.y, -k.a.z));
    k.o.matrix.copy(mK); k.o.matrixWorldNeedsUpdate = true;
  }
}

// ------------------------------------------------------------------ GTA VI look: striped stack + palms
const gtaRoot = new THREE.Group(); scene.add(gtaRoot);
{ // red/white aviation bands on the 115 m stack, as on the chimney in the gameplay frame
  const u = U.stack, H = u.height_m, c = document.createElement("canvas"); c.width = 4; c.height = 256;
  const g = c.getContext("2d"), bands = 11;
  for (let i = 0; i < bands; i++) { g.fillStyle = i % 2 ? "#efece6" : "#c23b2c"; g.fillRect(0, i * 256 / bands, 4, 256 / bands + 1); }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.magFilter = THREE.NearestFilter;
  const rb = (u.base_d || 13) / 2 + 0.12, rt = (u.top_d || 8) / 2 + 0.12;
  const geo = new THREE.CylinderGeometry(rt, rb, H, 40, 1, true); geo.translate(0, H / 2, 0);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 0.85 }));
  m.position.copy(W(u.position_m[0], u.position_m[1], 0)); m.castShadow = true; m.receiveShadow = true;
  gtaRoot.add(m);
}
{ // palms along Cement Plant Rd and around the offices and gate
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const spots = [];
  if (road) {
    const P = road.path_m;
    for (let i = 0; i < P.length - 1; i++) {
      const [x0, y0] = P[i], [x1, y1] = P[i + 1], L = Math.hypot(x1 - x0, y1 - y0), nx = -(y1 - y0) / L, ny = (x1 - x0) / L;
      for (let s = 6; s < L; s += 17 + rnd() * 8) for (const side of [-1, 1]) {
        if (rnd() < 0.18) continue;
        const o = side * (11 + rnd() * 4);
        spots.push([x0 + (x1 - x0) * s / L + nx * o, y0 + (y1 - y0) * s / L + ny * o]);
      }
    }
  }
  for (const id of ["admin_office", "bulk_office", "maint_shed"]) {
    const u = U[id]; if (!u) continue;
    for (let k = 0; k < 9; k++) { const a = rnd() * 6.283, d = 22 + rnd() * 22; spots.push([u.position_m[0] + Math.cos(a) * d, u.position_m[1] + Math.sin(a) * d]); }
  }
  const clear = ([x, y]) => layout.units.every(u => { const p = u.position_m; if (!p) return true; const r = Math.max(...(u.dims_m || [10, 10])) / 2 + 6; return Math.hypot(p[0] - x, p[1] - y) > r; });
  const pts = spots.filter(clear);
  const trunkG = new THREE.CylinderGeometry(0.2, 0.34, 1, 7); trunkG.translate(0, 0.5, 0);
  const leaf = i => {   // one drooping frond
    const g = new THREE.PlaneGeometry(1.0, 5.2, 1, 8); g.translate(0, 2.6, 0); g.rotateX(-Math.PI / 2);
    const p = g.attributes.position;
    for (let k = 0; k < p.count; k++) { const z = -p.getZ(k), t = z / 5.2; p.setY(k, 0.9 * t - 2.6 * t * t); p.setX(k, p.getX(k) * (1 - t * 0.7)); }
    g.rotateY(i * Math.PI * 2 / 9 + (i % 2) * 0.2); return g;
  };
  const frondG = mergeGeos(Array.from({ length: 9 }, (_, i) => leaf(i)));
  const trunks = new THREE.InstancedMesh(trunkG, new THREE.MeshStandardMaterial({ color: 0x7a6650, roughness: 0.95 }), pts.length);
  const fronds = new THREE.InstancedMesh(frondG, new THREE.MeshStandardMaterial({ color: 0x4d6a2c, roughness: 0.8, side: THREE.DoubleSide }), pts.length);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  pts.forEach(([x, y], i) => {
    const h = 9 + rnd() * 7, lean = (rnd() - 0.5) * 0.22, yaw = rnd() * 6.283;
    e.set(lean, yaw, lean * 0.6); q.setFromEuler(e);
    const base = W(x, y, 0);
    m4.compose(base, q, new THREE.Vector3(1 + rnd() * 0.2, h, 1 + rnd() * 0.2)); trunks.setMatrixAt(i, m4);
    const top = new THREE.Vector3(0, h, 0).applyQuaternion(q).add(base);
    const s = 0.85 + rnd() * 0.35;
    m4.compose(top, new THREE.Quaternion().setFromEuler(new THREE.Euler(0, rnd() * 6.283, 0)), new THREE.Vector3(s, s, s)); fronds.setMatrixAt(i, m4);
  });
  trunks.castShadow = fronds.castShadow = true;
  gtaRoot.add(trunks, fronds);
}
function mergeGeos(list) {
  const pos = [], nor = [], idx = []; let off = 0;
  for (const g of list) {
    g.computeVertexNormals();
    pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array);
    idx.push(...g.index.array.map(i => i + off)); off += g.attributes.position.count;
  }
  const m = new THREE.BufferGeometry();
  m.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); m.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); m.setIndex(idx);
  return m;
}

// ------------------------------------------------------------------ POIs
const ICONS = {
  pick: '<path d="M3 13 9.5 6.5M8 3c3 0 5 2 5 5M8 3 13 8" />',
  mill: '<circle cx="8" cy="8" r="2.4"/><path d="M8 1.8v2M8 12.2v2M1.8 8h2M12.2 8h2M3.6 3.6l1.4 1.4M11 11l1.4 1.4M3.6 12.4 5 11M11 5l1.4-1.4"/>',
  flame: '<path d="M8 14c-2.8 0-4.4-2-4.4-4.2C3.6 7 6 5.6 6.2 2.5 8.6 4 9.6 6 9.4 7.6c.8-.4 1.3-1.2 1.4-2C12 7 12.4 8.4 12.4 9.8 12.4 12 10.8 14 8 14z"/>',
  coal: '<path d="M3 11 5 5l4-2 4 4-1 5-5 1z"/>',
  ball: '<circle cx="8" cy="8" r="5.6"/><circle cx="6" cy="7" r="1.1"/><circle cx="9.8" cy="9.4" r="1.1"/>',
  truck: '<path d="M1.8 4.5h7.4v6.3H1.8zM9.2 7h3l2 2.2v1.6h-5z"/><circle cx="4.4" cy="11.6" r="1.2"/><circle cx="11.6" cy="11.6" r="1.2"/>',
  stack: '<path d="M6 14.2 6.6 5h2.4l.6 9.2zM7.4 3.4c0-1.4 1.6-2 2.8-1.2 1.2-.8 3 .2 2.6 1.6"/>',
};
const icon = (k, sz = 14) => `<svg viewBox="0 0 16 16" width="${sz}" height="${sz}" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">${ICONS[k]}</svg>`;

const POIS = [];
for (const [id, name] of Object.entries(flow.labels || {})) {
  if (!U[id]) continue;
  const s = stepOf[id], cat = catOfStep(s?.n);
  POIS.push({ id, name, step: s, cat, pos: unitAnchor(id, 1), unit: U[id] });
}
for (const rt of (layout.routes || [])) {
  if (!rt.label) continue;
  const pts = rt.pts_m.map(p => W(p[0], p[1], p[2] ?? (rt.height_m || 6) + 2));
  const mid = pts[Math.floor((pts.length - 1) / 2)].clone().lerp(pts[Math.ceil((pts.length - 1) / 2)], 0.5).add(new THREE.Vector3(0, 3, 0));
  const s = flow.steps.find(x => x.n === rt.step);
  POIS.push({ id: rt.id, name: rt.label, step: s, cat: catOfStep(rt.step), pos: mid, route: rt });
}
const poiById = Object.fromEntries(POIS.map(p => [p.id, p]));
const explored = new Set(JSON.parse(localStorage.getItem("cf_explored") || "[]"));
const catOn = Object.fromEntries(CATS.map(c => [c.id, true]));
const poiRoot = new THREE.Group(); scene.add(poiRoot);
for (const p of POIS) {
  const e = el("div", "poi" + (p.route ? " route" : ""), `<i>${icon(p.cat.icon, 13)}</i><span>${p.name}</span>`);
  e.style.setProperty("--c", p.cat.color);
  e.onclick = ev => { ev.stopPropagation(); openPoi(p.id, true); };
  e.onpointerdown = ev => ev.stopPropagation();
  const o = new CSS2DObject(e); o.position.copy(p.pos); o.center.set(0.5, 1); poiRoot.add(o);
  p.el = e; p.obj = o;
}

// pop-up card
const card = el("div", "card"); card.onpointerdown = e => e.stopPropagation(); card.onwheel = e => e.stopPropagation();
document.body.appendChild(card);
let cardDrag = null;
card.addEventListener("pointerdown", e => {
  const h = e.target.closest(".card-h"); if (!h || e.target.closest("button")) return;
  const r = card.getBoundingClientRect();
  cardDrag = { dx: e.clientX - r.left, dy: e.clientY - r.top }; card.setPointerCapture(e.pointerId); card.classList.add("moved", "dragging");
});
card.addEventListener("pointermove", e => {
  if (!cardDrag) return;
  const x = THREE.MathUtils.clamp(e.clientX - cardDrag.dx, 0, innerWidth - 80), y = THREE.MathUtils.clamp(e.clientY - cardDrag.dy, 0, innerHeight - 40);
  card.style.left = x + "px"; card.style.top = y + "px";
});
card.addEventListener("pointerup", () => { cardDrag = null; card.classList.remove("dragging"); });
const cardObj = { set visible(v) { card.classList.toggle("show", v); } };   // fixed card at the top of the free view area
let openId = null;
const highlight = new THREE.Box3Helper(new THREE.Box3(), 0xffd54f); highlight.visible = false;
highlight.material.depthTest = false; highlight.material.transparent = true; highlight.renderOrder = 30; scene.add(highlight);
function boxOf(id) {
  const o = plantRoot?.getObjectByName(id), b = new THREE.Box3();
  if (o) b.setFromObject(o);
  if (b.isEmpty()) { const p = poiById[id]?.pos || unitAnchor(id, 0.5); b.setFromCenterAndSize(p.clone().sub(new THREE.Vector3(0, 5, 0)), new THREE.Vector3(20, 20, 20)); }
  return b;
}
function focusBox(b, minDist = 110) {
  const c = b.getCenter(new THREE.Vector3()), r = b.getSize(new THREE.Vector3()).length() / 2;
  const dist = Math.max(minDist, r * 3.0);
  const keep = THREE.MathUtils.radToDeg(camBearing());
  viewAt(c, keep, 30, dist);
}
function openPoi(id, fly = true) {
  const p = poiById[id]; if (!p) return;
  openId = id;
  if (!catOn[p.cat.id]) setCat(p.cat.id, true);
  const facts = (EQUIP[id]?.k || []).map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join("");
  const u = p.unit, dims = [];
  if (u?.height_m) dims.push(["Height", `~${Math.round(u.height_m)} m`]);
  if (u?.dims_m) dims.push(["Footprint", `~${u.dims_m.map(Math.round).join(" × ")} m`]);
  if (u?.confidence) dims.push(["Model confidence", u.confidence]);
  if (p.route) dims.push(["Sizing", `engineering estimate (${p.route.confidence || "low"})`]);
  const have = new Set((EQUIP[id]?.k || []).map(r => r[0]));
  for (let i = dims.length - 1; i >= 0; i--) if (have.has(dims[i][0])) dims.splice(i, 1);
  const chap = CHAPTERS.find(c => c.steps?.includes(p.step?.n));
  card.innerHTML = `<div class="card-h" style="--c:${p.cat.color}"><i>${icon(p.cat.icon, 15)}</i><div><small>${p.cat.name}${p.step ? ` · step ${p.step.n}` : ""}</small><b>${p.name}</b></div><button class="x" title="Close (Esc)">×</button></div>
    <div class="card-b"><p>${EQUIP[id]?.d || p.step?.what || ""}</p>
    ${facts || dims.length ? `<table>${facts}${dims.map(([a, b]) => `<tr><td>${a}</td><td>${b}</td></tr>`).join("")}</table>` : ""}
    <div class="card-a">${chap ? `<button data-ch="${chap.id}">${icon("ball", 12)} Read: ${chap.title}</button>` : ""}<button data-share>Copy link</button></div></div>`;
  card.querySelector(".x").onclick = closePoi;
  card.querySelector("[data-ch]")?.addEventListener("click", () => openDrawer(chap.id));
  card.querySelector("[data-share]").onclick = () => share(`poi=${id}`);
  cardObj.visible = true;
  POIS.forEach(q => q.el.classList.toggle("sel", q.id === id));
  const b = boxOf(id); highlight.box.copy(b).expandByScalar(1.5); highlight.material.color.set(p.cat.color); highlight.visible = true;
  if (fly) focusBox(b);
  if (!explored.has(id)) { explored.add(id); localStorage.setItem("cf_explored", JSON.stringify([...explored])); renderCats(); }
  history.replaceState(null, "", `#poi=${id}`);
}
function closePoi() {
  if (!openId) return;
  openId = null; cardObj.visible = false; highlight.visible = false;
  POIS.forEach(q => q.el.classList.remove("sel"));
  history.replaceState(null, "", location.pathname + location.search);
}

// ------------------------------------------------------------------ left sidebar
const VIEWS = [
  ["Overview", () => viewAt(HOME, 63, 36, 700)],
  ["GTA VI shot", () => gtaShot()],
  ["Kiln lines", () => viewAt(W(-5, 5, 25), 120, 22, 260)],
  ["Quarry belt", () => focusUnits(["crusher_quarry", "conv_quarry_trestle", "transfer_tower"], 200, 30)],
  ["Coal yard", () => focusUnits(["coal_shed", "rail_siding", "coal_mill_bldg"], 300, 30)],
  ["Silos & trucks", () => focusUnits(["silo_g3", "twin_silo_a", "bulk_terminal"], 20, 26)],
  ["Main stack", () => viewAt(unitAnchor("stack", 0.55), 40, 12, 330)],
  ["Top down", () => viewAt(HOME, 0, 89.9, 1500)],
];
function gtaShot() {   // ground-level, from the southwest across the flats: stack left, towers right (the gameplay framing)
  setMode("orbit");
  if (!state.gta) { $("#lGta").checked = true; LAYERS.lGta[1](true); }
  if ($("#lLabels").checked) { $("#lLabels").checked = false; poiRoot.visible = false; toast("Icons hidden for the shot · press I to show"); }
  const tgt = W(-60, 70, 40), pos = W(-560, -470, 44);
  flyTo(tgt, pos, 1600);
}
function focusUnits(ids, bearing, pitch) {
  const b = new THREE.Box3(); ids.forEach(id => b.union(boxOf(id)));
  const c = b.getCenter(new THREE.Vector3()), r = b.getSize(new THREE.Vector3()).length() / 2;
  viewAt(c, bearing, pitch, Math.max(90, r * 2.2));
}
const viewsEl = $("#views");
VIEWS.forEach(([n, f]) => { const b = el("button", "chip", n); b.onclick = () => { closePoi(); f(); if (narrow()) toggleSide(false); }; viewsEl.appendChild(b); });

function setCat(id, on) {
  catOn[id] = on;
  POIS.forEach(p => { if (p.cat.id === id) p.obj.visible = on; });
  renderCats();
}
const openCats = new Set();
function renderCats() {
  const box = $("#cats"); box.innerHTML = "";
  const tot = POIS.length, ex = POIS.filter(p => explored.has(p.id)).length;
  $("#explored").innerHTML = `<b>${ex}</b>/${tot} explored`;
  $("#exploredBar").style.width = (100 * ex / tot) + "%";
  const q = $("#search").value.trim().toLowerCase();
  for (const c of CATS) {
    const list = POIS.filter(p => p.cat === c && (!q || p.name.toLowerCase().includes(q) || p.id.includes(q)));
    if (q && !list.length) continue;
    const all = POIS.filter(p => p.cat === c), exN = all.filter(p => explored.has(p.id)).length;
    const row = el("div", "cat" + (catOn[c.id] ? "" : " off") + (openCats.has(c.id) || q ? " open" : ""));
    row.style.setProperty("--c", c.color);
    row.innerHTML = `<div class="cat-h"><i>${icon(c.icon, 15)}</i><span class="nm">${c.name}</span><span class="ct">${exN}/${all.length}</span><button class="ex" title="Show items">›</button></div>`;
    const items = el("div", "items");
    for (const p of list) {
      const it = el("div", "item" + (explored.has(p.id) ? " done" : ""), `<span class="dot"></span>${p.name}${p.step ? `<em>${p.step.n}</em>` : ""}`);
      it.onclick = () => { openPoi(p.id); if (narrow()) toggleSide(false); };
      items.appendChild(it);
    }
    row.appendChild(items);
    row.querySelector(".cat-h").onclick = e => {
      if (e.target.closest(".ex")) { openCats.has(c.id) ? openCats.delete(c.id) : openCats.add(c.id); renderCats(); return; }
      setCat(c.id, !catOn[c.id]);
    };
    box.appendChild(row);
  }
}
$("#search").oninput = renderCats;
$("#search").onkeydown = e => {
  if (e.key === "Enter") { const q = e.target.value.trim().toLowerCase(); const p = POIS.find(p => p.name.toLowerCase().includes(q) || p.id.includes(q)); if (p) openPoi(p.id); }
  e.stopPropagation();
};
$("#showAll").onclick = () => CATS.forEach(c => setCat(c.id, true));
$("#hideAll").onclick = () => CATS.forEach(c => setCat(c.id, false));
$("#resetExplored").onclick = () => { explored.clear(); localStorage.removeItem("cf_explored"); renderCats(); };
renderCats();

// streams legend
const strEl = $("#streams");
for (const st of flow.streams) {
  const r = el("label", "tog sm", `<input type="checkbox" checked><span class="sw" style="background:${st.color}"></span>${st.name}`);
  r.querySelector("input").onchange = e => st.group.visible = e.target.checked;
  strEl.appendChild(r);
}
// layer toggles
const LAYERS = {
  lGta: [state.gta, on => { state.gta = on; gtaRoot.visible = on; applyProfile(); }],
  lLabels: [true, on => poiRoot.visible = on],
  lFlow: [false, on => { flowRoot.visible = on; $("#streamsBox").classList.toggle("hide", !on); }],
  lXray: [true, on => setXray(on)],
  lTrees: [true, on => trees.forEach(t => t.visible = on)],
  lLife: [true, on => lifeRoot.visible = on],
  lBaked: [state.baked, on => { state.baked = on; applyProfile(); }],
};
for (const [id, [v, f]] of Object.entries(LAYERS)) { const i = $("#" + id); if (!i) continue; i.checked = v; i.onchange = e => f(e.target.checked); f(v); }
if (!LM) $("#lBaked").closest("label").style.display = "none";

function toggleSide(on = !ui.side) {
  ui.side = on; document.body.classList.toggle("side-open", on); viewOffset(); camera.updateProjectionMatrix();
}
$("#sideToggle").onclick = () => toggleSide();
$("#sideClose").onclick = () => toggleSide(false);
toggleSide(ui.side);

// ------------------------------------------------------------------ navigation modes: orbit / fly / map
let mode = "orbit";
const keys = new Set();
const look = { yaw: 0, pitch: 0, drag: null, speed: 30 };
function setMode(m) {
  if (m === mode) return;
  const prev = mode; mode = m; fly = null;
  document.querySelectorAll("[data-mode]").forEach(b => b.classList.toggle("on", b.dataset.mode === m));
  document.body.dataset.mode = m;
  controls.enabled = m !== "fly";
  if (m === "fly") {
    const d = camera.getWorldDirection(new THREE.Vector3());
    look.yaw = Math.atan2(-d.x, -d.z); look.pitch = Math.asin(THREE.MathUtils.clamp(d.y, -1, 1));
    if (camera.position.y > 400) { camera.position.y = 120; }
  }
  if (m === "map") {
    Object.assign(controls, { minPolarAngle: 0, maxPolarAngle: 0.0001, enableRotate: false });
    controls.mouseButtons.LEFT = THREE.MOUSE.PAN; controls.touches.ONE = THREE.TOUCH.PAN;
    const t = prev === "fly" ? groundPoint() : controls.target.clone(); t.y = 0;
    flyTo(t, t.clone().add(new THREE.Vector3(0, Math.max(500, camera.position.y), 0.01)), 900);
    mode = "map";
  } else {
    Object.assign(controls, { minPolarAngle: 0, maxPolarAngle: Math.PI * 0.62, enableRotate: true });
    controls.mouseButtons.LEFT = THREE.MOUSE.ROTATE; controls.touches.ONE = THREE.TOUCH.ROTATE;
  }
  if (m === "orbit" && prev === "fly") { controls.target.copy(groundPoint()); controls.update(); }
  $("#hint").innerHTML = HINTS[m];
}
const HINTS = {
  orbit: "<b>Drag</b> rotate · <b>Right-drag</b> / <b>WASD</b> pan · <b>Wheel</b> zoom to cursor · <b>Q/E</b> turn · <b>R/F</b> tilt · <b>Double-click</b> focus",
  fly: "<b>Drag</b> look · <b>WASD</b> move · <b>Space/E</b> up · <b>C/Q</b> down · <b>Shift</b> fast · <b>Wheel</b> speed",
  map: "<b>Drag</b> pan · <b>Wheel</b> zoom · <b>Click</b> an icon for details",
};
document.querySelectorAll("[data-mode]").forEach(b => b.onclick = () => setMode(b.dataset.mode));
document.body.dataset.mode = "orbit";
$("#hint").innerHTML = HINTS.orbit;
const ray = new THREE.Raycaster();
function groundPoint() {   // where the camera looks at the ground (or 150 m ahead)
  const d = camera.getWorldDirection(new THREE.Vector3());
  if (d.y < -0.05) { const t = -camera.position.y / d.y; if (t < 3000) return camera.position.clone().addScaledVector(d, t); }
  return camera.position.clone().addScaledVector(d, 150).setY(0);
}
const canvas = renderer.domElement;
canvas.addEventListener("pointerdown", e => {
  if (mode === "fly") { look.drag = [e.clientX, e.clientY]; canvas.setPointerCapture(e.pointerId); }
  canvas._down = [e.clientX, e.clientY];
});
canvas.addEventListener("pointermove", e => {
  if (mode !== "fly" || !look.drag) return;
  look.yaw -= (e.clientX - look.drag[0]) * 0.0032; look.pitch -= (e.clientY - look.drag[1]) * 0.0032;
  look.pitch = THREE.MathUtils.clamp(look.pitch, -1.5, 1.5); look.drag = [e.clientX, e.clientY];
});
canvas.addEventListener("pointerup", e => {
  look.drag = null;
  const d = canvas._down; if (!d || Math.hypot(e.clientX - d[0], e.clientY - d[1]) > 5) return;
  pickAt(e.clientX, e.clientY, false);
});
canvas.addEventListener("dblclick", e => pickAt(e.clientX, e.clientY, true));
canvas.addEventListener("wheel", e => { if (mode === "fly") { look.speed = THREE.MathUtils.clamp(look.speed * (e.deltaY < 0 ? 1.2 : 0.83), 2, 400); toast(`Fly speed ${Math.round(look.speed)} m/s`); } }, { passive: true });
addEventListener("keydown", e => {
  if (e.target.closest?.("input, textarea")) return;
  const k = e.key.toLowerCase();
  keys.add(k === " " ? "space" : k);
  if (k === "escape") { if (openId) closePoi(); else if (ui.drawer) closeDrawer(); }
  if (k === "1") setMode("orbit"); if (k === "2") setMode("fly"); if (k === "3") setMode("map");
  if (k === "i") { const c = $("#lLabels"); c.checked = !c.checked; poiRoot.visible = c.checked; }
  if (k === "h") toggleSide(); if (k === "g") openDrawer();
  if (k === "?") $("#help").classList.toggle("show");
  if ([" ", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k)) e.preventDefault();
});
addEventListener("keyup", e => keys.delete(e.key === " " ? "space" : e.key.toLowerCase()));
addEventListener("blur", () => keys.clear());

const _f = new THREE.Vector3(), _r = new THREE.Vector3(), _up = new THREE.Vector3(0, 1, 0), _off = new THREE.Vector3(), _sph = new THREE.Spherical();
let groundTick = 0, groundY = 0;
function keyNav(dt) {
  const fast = keys.has("shift") ? 4 : 1;
  const ax = (keys.has("d") || keys.has("arrowright") ? 1 : 0) - (keys.has("a") || keys.has("arrowleft") ? 1 : 0);
  const ay = (keys.has("w") || keys.has("arrowup") ? 1 : 0) - (keys.has("s") || keys.has("arrowdown") ? 1 : 0);
  if (mode === "fly") {
    const az2 = (keys.has("space") || keys.has("e") ? 1 : 0) - (keys.has("c") || keys.has("q") ? 1 : 0);
    _f.set(-Math.sin(look.yaw) * Math.cos(look.pitch), Math.sin(look.pitch), -Math.cos(look.yaw) * Math.cos(look.pitch));
    _r.set(Math.cos(look.yaw), 0, -Math.sin(look.yaw));
    const v = look.speed * fast * dt;
    camera.position.addScaledVector(_f, ay * v).addScaledVector(_r, ax * v).addScaledVector(_up, az2 * v);
    if (++groundTick % 6 === 0 && terrainMeshes.length) {
      ray.set(camera.position.clone().setY(camera.position.y + 500), new THREE.Vector3(0, -1, 0)); ray.far = 3000;
      const h = ray.intersectObjects(terrainMeshes, false)[0]; groundY = h ? h.point.y : 0;
    }
    camera.position.y = Math.max(camera.position.y, groundY + 1.7);
    camera.lookAt(camera.position.clone().add(_f));
    return;
  }
  const dist = camera.position.distanceTo(controls.target);
  if (ax || ay) {
    const b = camBearing(); _f.set(Math.sin(b), 0, -Math.cos(b)); _r.set(Math.cos(b), 0, Math.sin(b));
    const v = Math.max(20, dist) * 0.9 * fast * dt;
    _off.copy(_f).multiplyScalar(ay * v).addScaledVector(_r, ax * v);
    camera.position.add(_off); controls.target.add(_off);
  }
  if (mode === "orbit") {
    const turn = (keys.has("q") ? 1 : 0) - (keys.has("e") ? 1 : 0), tilt = (keys.has("r") ? 1 : 0) - (keys.has("f") ? 1 : 0);
    if (turn || tilt) {
      _off.copy(camera.position).sub(controls.target); _sph.setFromVector3(_off);
      _sph.theta += turn * 1.2 * dt; _sph.phi = THREE.MathUtils.clamp(_sph.phi - tilt * 0.9 * dt, 0.02, Math.PI * 0.62);
      camera.position.copy(controls.target).add(_off.setFromSpherical(_sph));
    }
  }
  const z = (keys.has("=") || keys.has("+") ? 1 : 0) - (keys.has("-") ? 1 : 0);
  if (z) { _off.copy(camera.position).sub(controls.target).multiplyScalar(1 - z * 1.4 * dt); camera.position.copy(controls.target).add(_off); }
}

// click / double-click picking
function ndc(x, y) { return new THREE.Vector2(x / innerWidth * 2 - 1, -y / innerHeight * 2 + 1); }
function pickAt(x, y, focus) {
  if (!plantRoot) return;
  ray.setFromCamera(ndc(x, y), camera); ray.far = Infinity;
  const hit = ray.intersectObject(plantRoot, true).find(h => h.object.visible && h.object.isMesh && !trees.includes(h.object));
  if (!hit) { if (!focus) closePoi(); return; }
  if (focus) {   // fly the orbit pivot to the clicked point
    if (mode === "fly") setMode("orbit");
    const t = hit.point, off = camera.position.clone().sub(controls.target);
    const d = Math.min(off.length(), Math.max(60, camera.position.distanceTo(t) * 0.55));
    flyTo(t, t.clone().add(off.normalize().multiplyScalar(d)), 700); return;
  }
  let o = hit.object, name = "";
  while (o) { if (o.name && !/^(Scene|tree)/i.test(o.name) && !/_\d+$/.test(o.name) && (U[o.name] || poiById[o.name])) { name = o.name; break; } o = o.parent; }
  if (name && poiById[name]) openPoi(name, false);
  else { closePoi(); if (name) toast(`${name.replace(/_/g, " ")} · ${stepOf[name] ? `step ${stepOf[name].n}: ${stepOf[name].name}` : "plant structure"}`); }
}
let toastT = 0;
function toast(msg) { const t = $("#toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove("show"), 1800); }

// ------------------------------------------------------------------ minimap + compass
const mm = { R: 760, cx: 20, cy: -40, img: null, mpp: 2.4 };   // snapshot covers +-R m around (cx, cy)
const mmC = $("#minimap"), mmG = mmC.getContext("2d");
function drawMinimap() {
  const S = mmC.width, h = S / 2, dpr = S / mmC.clientWidth;
  const f = mode === "fly" ? camera.position : controls.target, [fx, fy] = toPlant(f);
  const b = camBearing();
  mmG.clearRect(0, 0, S, S);
  mmG.save(); mmG.beginPath(); mmG.arc(h, h, h - 2 * dpr, 0, 7); mmG.clip();
  mmG.fillStyle = "#3d4a3a"; mmG.fillRect(0, 0, S, S);
  mmG.translate(h, h); mmG.rotate(-b);
  const mpp = mm.mpp * Math.max(0.5, Math.min(4, camera.position.distanceTo(controls.target) / 400)) / dpr * (mode === "fly" ? 0.5 : 1);
  const toS = (x, y) => [(x - fx) / mpp, -(y - fy) / mpp];
  if (mm.img) { const [x0, y0] = toS(mm.cx - mm.R, mm.cy + mm.R); mmG.drawImage(mm.img, x0, y0, 2 * mm.R / mpp, 2 * mm.R / mpp); }
  for (const p of POIS) {
    if (!catOn[p.cat.id] || p.route) continue;
    const [x, y] = toS(...toPlant(p.pos)); if (x * x + y * y > h * h) continue;
    mmG.fillStyle = p.cat.color; mmG.strokeStyle = "#111"; mmG.lineWidth = dpr;
    mmG.beginPath(); mmG.arc(x, y, (p.id === openId ? 5 : 3) * dpr, 0, 7); mmG.fill(); mmG.stroke();
  }
  mmG.restore();
  // player arrow (always points up: map is heading-up)
  mmG.fillStyle = "#fff"; mmG.strokeStyle = "#111"; mmG.lineWidth = 1.5 * dpr;
  mmG.beginPath(); mmG.moveTo(h, h - 9 * dpr); mmG.lineTo(h + 6 * dpr, h + 7 * dpr); mmG.lineTo(h, h + 3 * dpr); mmG.lineTo(h - 6 * dpr, h + 7 * dpr); mmG.closePath(); mmG.fill(); mmG.stroke();
  // ring + N
  mmG.strokeStyle = "rgba(255,255,255,.85)"; mmG.lineWidth = 3 * dpr; mmG.beginPath(); mmG.arc(h, h, h - 2 * dpr, 0, 7); mmG.stroke();
  const nx = h + Math.sin(-b) * (h - 12 * dpr), ny = h - Math.cos(-b) * (h - 12 * dpr);
  mmG.fillStyle = "#111"; mmG.beginPath(); mmG.arc(nx, ny, 9 * dpr, 0, 7); mmG.fill();
  mmG.fillStyle = "#fff"; mmG.font = `600 ${11 * dpr}px Oswald, sans-serif`; mmG.textAlign = "center"; mmG.textBaseline = "middle"; mmG.fillText("N", nx, ny + 0.5);
  mm.last = { fx, fy, mpp, b, h, dpr };
  const [px, py, pz] = toPlant(camera.position), deg = (THREE.MathUtils.radToDeg(b) + 360) % 360;
  const lat = 28.582 + py / 111320, lon = -82.431 + px / (111320 * Math.cos(28.582 * Math.PI / 180));
  $("#coords").innerHTML = `${"N NE E SE S SW W NW".split(" ")[Math.round(deg / 45) % 8]} ${Math.round(deg)}° · alt ${Math.round(pz)} m<br>${lat.toFixed(5)}, ${lon.toFixed(5)}`;
}
mmC.addEventListener("click", e => {
  if (!mm.last) return;
  const r = mmC.getBoundingClientRect(), { fx, fy, mpp, b, h, dpr } = mm.last;
  const sx = (e.clientX - r.left) * dpr - h, sy = (e.clientY - r.top) * dpr - h;
  const rx = sx * Math.cos(b) - sy * Math.sin(b), ry = sx * Math.sin(b) + sy * Math.cos(b);
  const x = fx + rx * mpp, y = fy - ry * mpp, t = W(x, y, 0);
  if (mode === "fly") { camera.position.copy(t).setY(Math.max(camera.position.y, 30)); return; }
  flyTo(t, camera.position.clone().sub(controls.target).add(t));
});
$("#north").onclick = () => { if (mode !== "fly") { const d = camera.position.distanceTo(controls.target), p = THREE.MathUtils.radToDeg(Math.asin(Math.min(1, (camera.position.y - controls.target.y) / d))); viewAt(controls.target.clone(), 0, p, d); } };

// offscreen snapshots (minimap + chapter thumbnails), taken behind the loading screen
function snapshot(w, h, cam, opts = {}) {
  const size = renderer.getSize(new THREE.Vector2()), pr = renderer.getPixelRatio(), fog = scene.fog;
  const vis = [flowRoot.visible, highlight.visible];
  flowRoot.visible = false; highlight.visible = false; if (opts.noFog) scene.fog = null;
  renderer.setPixelRatio(1); renderer.setSize(w, h, false);
  renderer.render(scene, cam);
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const g = c.getContext("2d");
  if (renderer.domElement.style.filter && !opts.noFilter) g.filter = renderer.domElement.style.filter;
  g.drawImage(renderer.domElement, 0, 0, w, h);
  renderer.setPixelRatio(pr); renderer.setSize(size.x, size.y); scene.fog = fog;
  [flowRoot.visible, highlight.visible] = vis;
  return c;
}
function chapterCam(ch, w, h) {
  const cam = new THREE.PerspectiveCamera(38, w / h, 1, 14000);
  let c, d, bear, p;
  if (ch.cam) { const [x, y, z, b, pt, dist] = ch.cam; c = W(x, y, z); bear = b; p = pt; d = dist; }
  else {
    const b = new THREE.Box3(); (ch.units || []).forEach(id => b.union(boxOf(id)));
    if (b.isEmpty()) b.setFromCenterAndSize(HOME, new THREE.Vector3(500, 60, 500));
    c = b.getCenter(new THREE.Vector3()); d = Math.max(110, b.getSize(new THREE.Vector3()).length() * 1.05); bear = 63; p = 30;
  }
  const hr = THREE.MathUtils.degToRad(bear), pr = THREE.MathUtils.degToRad(p);
  cam.position.copy(c).add(W(-Math.sin(hr) * Math.cos(pr) * d, -Math.cos(hr) * Math.cos(pr) * d, Math.sin(pr) * d)); cam.lookAt(c);
  return { cam, c, d, bear, pitch: p };
}

// ------------------------------------------------------------------ right drawer: how cement is made
const drawer = $("#drawer"), dBody = $("#dBody");
function buildDrawer() {
  const toc = $("#toc");
  for (const ch of CHAPTERS) {
    const t = el("button", "chip", ch.title.replace(/ &.*|:.*/, "")); t.onclick = () => scrollToCh(ch.id); toc.appendChild(t);
    const s = el("section", "ch"); s.id = "ch-" + ch.id;
    const units = (ch.units || []).filter(id => poiById[id]);
    s.innerHTML = `<div class="kick">${ch.kicker}</div><h2>${ch.title}</h2>
      ${ch.img ? `<figure><img src="${ch.img}" alt="${ch.title}" loading="lazy"><figcaption>Cycles render of the model</figcaption></figure>` : ""}
      ${ch.units ? `<figure class="thumb" data-ch="${ch.id}"><div class="ph">Rendering from the 3D model…</div><figcaption>Live from the 3D model · <b>click to fly there</b></figcaption></figure>` : ""}
      ${ch.html}
      ${ch.flow ? flowSvg() : ""}
      ${ch.chart === "temps" ? tempChart() : ""}
      ${units.length ? `<div class="eqs"><div class="lab">Equipment in the 3D model</div>${units.map(id => { const p = poiById[id]; return `<button class="eq" data-poi="${id}" style="--c:${p.cat.color}"><i>${icon(p.cat.icon, 12)}</i>${p.name}</button>`; }).join("")}</div>` : ""}`;
    dBody.appendChild(s);
  }
  const t = el("button", "chip hot", "Behind the model"); t.onclick = () => scrollToCh("story"); toc.appendChild(t);
  const s = el("section", "ch story"); s.id = "ch-story";
  s.innerHTML = `<div class="kick">The story</div><h2>${SITE.title}</h2><p class="tag">${SITE.tagline}</p>
    <figure><img src="assets/img/gta6_frame.jpg" alt="GTA VI gameplay frame near Balsero, with a striped stack and plumes" loading="lazy"><figcaption>What I saw: GTA VI gameplay, Balsero (frame from a CarryisLive stream; © Rockstar Games)</figcaption></figure>
    <button class="big" id="tryShot">▶ Try the GTA VI shot in 3D</button>
    ${STORY}
    <figure><img src="assets/img/hero_towers.jpg" alt="Cycles render of the kiln towers" loading="lazy"><figcaption>What Claude built: Cycles render of the procedural model</figcaption></figure>
    <h3>How the model was made</h3>
    <ol class="method">${METHOD.map(([a, b]) => `<li><b>${a}</b><span>${b}</span></li>`).join("")}</ol>
    <div class="gallery">${["hero_aerial", "hero_drone", "hero_coalyard", "hero_parking"].map(n => `<a href="assets/img/${n}.jpg" target="_blank"><img src="assets/img/${n}.jpg" loading="lazy" alt="${n.replace("hero_", "")} render"></a>`).join("")}</div>
    <p class="muted">The repo has the full pipeline (layout JSON, Blender generators, bake script, this viewer). <a href="${SITE.repo}" target="_blank" rel="noopener">View on GitHub →</a></p>
    <h3 id="credits">Credits</h3>
    <ul class="credits">
      <li><b>Claude</b> (Anthropic): read the satellite images and photos, built the plant layout, the procedural Blender generators, the light bake, this website and the process guide.</li>
      <li><b>Don Dyer</b> and other Google Maps / Street View contributors: the real-life photos of the plant that made the details possible.</li>
      <li><b>Google Earth Pro</b> and <b>Google Maps Street View</b>: satellite and street-level imagery (reference only, not redistributed).</li>
      <li><b>CarryisLive</b>: the GTA VI stream where I spotted the plant. <b>Rockstar Games</b>: GTA VI (frame © Rockstar, shown for commentary).</li>
      <li><b>jeanropke's GTA VI interactive map</b>: inspiration for the map-style interface.</li>
      <li><b>Poly Haven</b> (CC0 textures + HDRI sky), <b>Blender</b> Cycles, <b>three.js</b>.</li>
    </ul>
    <h3>Made by</h3>
    <p><b>${SITE.author}</b>. Process safety engineer who makes complex ideas simple.</p>
    <div class="contact big-c">
      <a href="${SITE.linkedin}" target="_blank" rel="noopener">LinkedIn</a><a href="mailto:${SITE.email}">${SITE.email}</a><a href="${SITE.repo}" target="_blank" rel="noopener">GitHub repo</a>
    </div>
    <p class="muted small">Fan and education project, not affiliated with CEMEX or Rockstar Games. The model is an interpretation from public imagery; sizes and equipment are estimates, not plant data.</p>`;
  dBody.appendChild(s);
  $("#tryShot").onclick = () => { if (narrow()) closeDrawer(); gtaShot(); };
  dBody.addEventListener("click", e => {
    const q = e.target.closest("[data-poi]"); if (q) { openPoi(q.dataset.poi); if (narrow()) closeDrawer(); return; }
    const f = e.target.closest("[data-flow]"); if (f) { scrollToCh(f.dataset.ch); openPoi(f.dataset.flow); return; }
    const th = e.target.closest(".thumb"); if (th) { const ch = CHAPTERS.find(c => c.id === th.dataset.ch); const { c, d, bear, pitch } = chapterCam(ch, 16, 9); viewAt(c, bear, pitch, d); if (narrow()) closeDrawer(); }
  });
  wireChart();
}
function scrollToCh(id, smooth = true) {
  const s = $("#ch-" + id); if (!s) return;
  dBody.scrollTo({ top: s.getBoundingClientRect().top - dBody.getBoundingClientRect().top + dBody.scrollTop - 4, behavior: smooth ? "smooth" : "instant" });
}
function openDrawer(ch) {
  const wasOpen = ui.drawer;
  ui.drawer = true; document.body.classList.add("drawer-open"); viewOffset(); camera.updateProjectionMatrix();
  if (ch) setTimeout(() => scrollToCh(ch, wasOpen), 60);
}
function closeDrawer() { ui.drawer = false; document.body.classList.remove("drawer-open"); viewOffset(); camera.updateProjectionMatrix(); }
$("#drawerTab").onclick = () => ui.drawer ? closeDrawer() : openDrawer();
$("#drawerClose").onclick = closeDrawer;
$("#openGuide").onclick = () => openDrawer();
$("#openStory").onclick = () => openDrawer("story");
$("#openCredits").onclick = () => { openDrawer("story"); setTimeout(() => $("#credits").scrollIntoView({ behavior: "smooth" }), 450); };

function flowSvg() {
  const bw = 92, bh = 34, gx = 14, cols = 3, rows = 3, W0 = cols * bw + (cols - 1) * 46, H0 = 290;
  let s = `<svg class="flow" viewBox="0 0 ${W0 + 20} ${H0}" role="img" aria-label="Process flow diagram"><defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 8 4 0 8z" fill="#c9c3d6"/></marker></defs>`;
  const pos = i => { const r = Math.floor(i / cols), c = r % 2 ? cols - 1 - i % cols : i % cols; return [10 + c * (bw + 46), 12 + r * 92]; };
  FLOWBOX.forEach(([n, ch, poi], i) => {
    const [x, y] = pos(i), p = poiById[poi], col = p?.cat.color || "#999";
    if (i < FLOWBOX.length - 1) {
      const [x2, y2] = pos(i + 1);
      if (y2 === y) { const a = x2 > x ? [x + bw, x2] : [x, x2 + bw]; s += `<line x1="${a[0] + (x2 > x ? 3 : -3)}" y1="${y + bh / 2}" x2="${a[1] + (x2 > x ? -4 : 4)}" y2="${y + bh / 2}" stroke="#c9c3d6" stroke-width="1.6" marker-end="url(#ah)"/>`; }
      else s += `<line x1="${x + bw / 2}" y1="${y + bh + 3}" x2="${x2 + bw / 2}" y2="${y2 - 4}" stroke="#c9c3d6" stroke-width="1.6" marker-end="url(#ah)"/>`;
    }
    s += `<g class="fb" data-flow="${poi}" data-ch="${ch}"><rect x="${x}" y="${y}" width="${bw}" height="${bh}" rx="6" fill="#211d2d" stroke="${col}" stroke-width="1.6"/><text x="${x + bw / 2}" y="${y + bh / 2 + 4}" text-anchor="middle">${n}</text></g>`;
  });
  FLOWSIDE.forEach(([n, ch, poi, into, out], k) => {
    const [x, y] = pos(into), p = poiById[poi], col = p?.cat.color || "#999";
    const sy = y + bh + 26 + (k === 1 ? 0 : 0), sx = x + (k === 2 ? 0 : 0);
    s += `<g class="fb side" data-flow="${poi}" data-ch="${ch}"><rect x="${sx}" y="${sy}" width="${bw}" height="26" rx="13" fill="none" stroke="${col}" stroke-dasharray="3 3" stroke-width="1.3"/><text x="${sx + bw / 2}" y="${sy + 17}" text-anchor="middle" class="sm">${n}</text></g>
          <line ${out ? `x1="${x + bw / 2}" y1="${y + bh + 2}" x2="${sx + bw / 2}" y2="${sy - 4}"` : `x1="${sx + bw / 2}" y1="${sy - 2}" x2="${x + bw / 2}" y2="${y + bh + 4}"`} stroke="${col}" stroke-width="1.2" stroke-dasharray="3 3" marker-end="url(#ah)"/>`;
  });
  return s + `</svg><p class="muted small center">Click any box to fly to it. Dashed: fuel, gas and additive side streams.</p>`;
}
function tempChart() {
  const w = 440, h = 230, L = 44, R = 64, T = 16, B = 46, n = TEMPS.x.length;
  const X = i => L + i * (w - L - R) / (n - 1), Y = v => T + (h - T - B) * (1 - v / 2000);
  const line = (arr, col, nm) => {
    const pts = arr.map((v, i) => v == null ? null : [X(i), Y(v)]).filter(Boolean);
    const last = pts[pts.length - 1];
    return `<path d="M${pts.map(p => p.join(",")).join("L")}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>` +
      pts.map(p => `<circle cx="${p[0]}" cy="${p[1]}" r="3.5" fill="${col}" stroke="#191621" stroke-width="2"/>`).join("") +
      `<text x="${last[0] + 7}" y="${last[1] + 4}" class="dl">${nm}</text>`;
  };
  let s = `<div class="chart" id="tchart"><div class="ct-h"><b>Temperature through the kiln system</b><span class="lg"><i style="background:#338ced"></i>Gas <i style="background:#e76624"></i>Material</span></div>
  <svg viewBox="0 0 ${w} ${h}" role="img" aria-label="Gas and material temperature from cyclone 1 to clinker discharge">`;
  for (const v of [0, 500, 1000, 1500, 2000]) s += `<line x1="${L}" x2="${w - R}" y1="${Y(v)}" y2="${Y(v)}" class="grid"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end" class="ax">${v}</text>`;
  s += `<text x="12" y="${T + 70}" class="ax" transform="rotate(-90 12 ${T + 70})" text-anchor="middle">°C</text>`;
  TEMPS.x.forEach((x, i) => { s += `<text x="${X(i)}" y="${h - B + 14}" class="ax" text-anchor="end" transform="rotate(-38 ${X(i)} ${h - B + 14})">${x}</text>`; });
  s += line(TEMPS.gas, "#338ced", "Gas") + line(TEMPS.material, "#e76624", "Material");
  s += `<line class="xh" x1="0" x2="0" y1="${T}" y2="${h - B}"/>`;
  TEMPS.x.forEach((x, i) => { s += `<rect class="hit" data-i="${i}" x="${X(i) - (w - L - R) / (n - 1) / 2}" y="${T}" width="${(w - L - R) / (n - 1)}" height="${h - T - B}"/>`; });
  return s + `</svg><div class="tip"></div><p class="muted small">Typical values for a 5-stage precalciner kiln. Gas and meal flow in opposite directions.</p></div>`;
}
function wireChart() {
  const c = $("#tchart"); if (!c) return;
  const tip = c.querySelector(".tip"), xh = c.querySelector(".xh");
  c.querySelectorAll(".hit").forEach(r => {
    r.onmouseenter = () => {
      const i = +r.dataset.i, x = +r.getAttribute("x") + +r.getAttribute("width") / 2;
      xh.setAttribute("x1", x); xh.setAttribute("x2", x); xh.style.opacity = 1;
      tip.innerHTML = `<b>${TEMPS.x[i]}</b><br><i style="background:#338ced"></i>Gas ${TEMPS.gas[i] ?? "–"} °C<br><i style="background:#e76624"></i>Material ${TEMPS.material[i]} °C`;
      tip.style.left = Math.min(x / 440 * c.clientWidth, c.clientWidth - 150) + "px"; tip.style.opacity = 1;
    };
  });
  c.querySelector("svg").onmouseleave = () => { tip.style.opacity = 0; xh.style.opacity = 0; };
}
buildDrawer();

// ------------------------------------------------------------------ share / deep links
function share(hash) {
  const [x, y, z] = toPlant(camera.position).map(Math.round), [tx, ty, tz] = toPlant(controls.target).map(Math.round);
  const url = location.origin + location.pathname + "#" + (hash || `cam=${x},${y},${z},${tx},${ty},${tz}`);
  navigator.clipboard?.writeText(url).then(() => toast("Link copied"), () => toast(url));
}
$("#share").onclick = () => share();
function applyHash() {
  const h = new URLSearchParams(location.hash.slice(1));
  if (h.get("poi") && poiById[h.get("poi")]) { openPoi(h.get("poi")); return true; }
  if (h.get("cam")) { const v = h.get("cam").split(",").map(Number); if (v.length === 6) { flyTo(W(v[3], v[4], v[5]), W(v[0], v[1], v[2])); return true; } }
  if (h.get("ch")) { openDrawer(h.get("ch")); }
  if (h.has("gta")) { gtaShot(); return true; }
  return false;
}

// ------------------------------------------------------------------ render loop
viewAt(HOME, 63, 36, 700, true);
const clock = new THREE.Clock();
let started = false;
renderer.setAnimationLoop(() => {
  const dt = Math.min(clock.getDelta(), 0.1), t = clock.elapsedTime;
  if (fly) {
    const k = Math.min(1, (performance.now() - fly.t0) / fly.ms), e = k < .5 ? 4 * k * k * k : 1 - (-2 * k + 2) ** 3 / 2;
    controls.target.lerpVectors(fly.a[0], fly.b[0], e);
    camera.position.lerpVectors(fly.a[1], fly.b[1], e);
    if (k >= 1) fly = null;
  }
  keyNav(dt);
  if (mode !== "fly") controls.update();
  if (mode !== "fly" && camera.position.y < 1.5) camera.position.y = 1.5;
  const showText = mode === "map";
  for (const p of POIS) {
    if (!p.obj.visible) continue;
    const d = camera.position.distanceTo(p.pos);
    p.el.classList.toggle("near", d < (p.route ? 120 : 260) || (showText && d < 900));
    p.el.classList.toggle("far", d > 1500);
  }
  if (flowRoot.visible) updateMovers(t);
  if (lifeRoot.visible) updateLife(t);
  if (highlight.visible) highlight.material.opacity = 0.55 + 0.45 * Math.sin(t * 4);
  renderer.render(scene, camera);
  labelR.render(scene, camera);
  if (started) drawMinimap();
});

// ------------------------------------------------------------------ start-up: wait for model + textures, take snapshots
await modelReady;
setProgress(0.8, "Baking the minimap");
const texReady = () => scene.environment && [...Object.values(texCache), ...Object.values(lmTex)].every(t => t.image && (t.image.complete ?? true) && (t.image.width ?? 1) > 0);
const settle = () => new Promise(r => { const tick = () => texReady() ? setTimeout(r, 250) : requestAnimationFrame(tick); tick(); });
await Promise.race([settle(), new Promise(r => setTimeout(r, 9000))]);
{
  const oc = new THREE.OrthographicCamera(-mm.R, mm.R, mm.R, -mm.R, 10, 5000);
  oc.position.copy(W(mm.cx, mm.cy, 2500)); oc.up.set(0, 0, -1); oc.lookAt(W(mm.cx, mm.cy, 0));
  const lv = lifeRoot.visible, pv = poiRoot.visible; lifeRoot.visible = false; poiRoot.visible = false;
  mm.img = snapshot(1024, 1024, oc, { noFog: true });
  lifeRoot.visible = lv; poiRoot.visible = pv;
}
setProgress(0.9, "Photographing the process steps");
for (const ch of CHAPTERS.filter(c => c.units)) {
  const { cam } = chapterCam(ch, 640, 360);
  const c = snapshot(640, 360, cam);
  const fig = dBody.querySelector(`.thumb[data-ch="${ch.id}"]`);
  const img = new Image(); img.src = c.toDataURL("image/jpeg", 0.85); img.alt = `${ch.title}: view of the 3D model`;
  fig.querySelector(".ph").replaceWith(img);
  await new Promise(r => setTimeout(r, 0));
}
setProgress(1, "Ready");
started = true;
document.body.classList.add("ready");
setTimeout(() => $("#loader").remove(), 900);
if (!applyHash()) { if (!sessionStorage.getItem("cf_seen")) { sessionStorage.setItem("cf_seen", 1); viewAt(HOME, 63, 33, 640); } }
window.__cf = { THREE, scene, camera, controls, renderer, snapshot, setMode, openPoi, gtaShot, viewAt, W, state, applyProfile };   // console debugging
