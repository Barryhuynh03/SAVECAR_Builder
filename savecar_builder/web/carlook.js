// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: the surface of a car's body, for three.js r170. The shapes and the colours are the game's and the build's (Save Garage's
// viewer puts them on each vertex); nothing is loaded for this. Added are the things that make a painted car look like one:
//   the shade in gaps, arches, grilles, under the bumpers and in the cabin: how much of the surroundings each vertex sees, worked out once a
//   build from pictures of the car's depth from many sides (in small steps, so that the page stays quick);
//   small painted pieces (fuel door, tow cover, edges) lacquered like the panel they sit in: the files give them a plain material;
//   trim without a colour of its own as black plastic: the files hold a grey that only keeps the place (0.12 for every car);
//   a lacquer that is not a perfect mirror, and a fine grain on the plastic.
import * as THREE from 'three';

const DIRS = 56, SIZE = 1024, GREY = 0.12, METAL = /cooler|radiator|exhaust|pipe|engine|fan_|brake|calip|spacer|shaft|tank|strut|susp|damper|turbo|manifold|chassis/i;
export const sides = (n = DIRS) => Array.from({ length: n }, (_, i) => { const y = 1 - (2 * i + 1) / n, r = Math.sqrt(1 - y * y), a = i * 2.39996323; return [Math.cos(a) * r, y, Math.sin(a) * r]; });

const VERT = 'attribute vec4 carAt;\nvarying vec4 vCar;\nvarying vec3 vCarP;\n';
const FRAG = /* glsl */`
varying vec4 vCar; varying vec3 vCarP; uniform float uCarOn; uniform vec4 uCarK;      // vCar: what is shut off, without lacquer, plain trim, paint without numbers of its own. uCarK: shade, trim's darkness, waves in the lacquer, grain
float carAo = 1.0;
float carRnd(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float carNoise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(carRnd(i), carRnd(i + vec3(1,0,0)), f.x), mix(carRnd(i + vec3(0,1,0)), carRnd(i + vec3(1,1,0)), f.x), f.y), mix(mix(carRnd(i + vec3(0,0,1)), carRnd(i + vec3(1,0,1)), f.x), mix(carRnd(i + vec3(0,1,1)), carRnd(i + vec3(1,1,1)), f.x), f.y), f.z); }
vec3 carGrow(vec3 n, float v) { vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, n), r2 = cross(n, sx); float det = dot(sx, r1); return (dFdx(v) * r1 + dFdy(v) * r2) / (abs(det) < 1e-12 ? 1e-12 : det); }
vec3 carBump(vec3 n, float f, float k) {      // waves of 1 / f metres, their slope k at most; worked out at the point itself, not from its neighbours on the screen: no steps
  vec3 q = vCarP * f; float c0 = carNoise(q); vec3 g = (vec3(carNoise(q + vec3(0.35, 0, 0)), carNoise(q + vec3(0, 0.35, 0)), carNoise(q + vec3(0, 0, 0.35))) - c0) * k;
  return normalize(n - carGrow(n, vCarP.x) * g.x - carGrow(n, vCarP.y) * g.y - carGrow(n, vCarP.z) * g.z); }
`;

function patch(m, U) {
  if (m.userData.carLook) return; m.userData.carLook = true;
  const before = m.onBeforeCompile, k0 = Object.hasOwn(m, 'customProgramCacheKey') ? m.customProgramCacheKey.bind(m) : () => before.toString();
  m.onBeforeCompile = (s, r) => {
    before.call(m, s, r); Object.assign(s.uniforms, U);
    s.vertexShader = VERT + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvCar = carAt; vCarP = position;');
    // a strip thinner than a pixel: its normal is read inside of it (centroid), not at the pixel's middle, which lies beside it
    for (const k of ['vertexShader', 'fragmentShader']) { const c = `normal_pars_${k.slice(0, -6)}`; s[k] = s[k].replace(`#include <${c}>`, THREE.ShaderChunk[c].replace('varying vec3 vNormal;', 'centroid varying vec3 vNormal;')); }
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  float carTrim = uCarOn * vCar.z, carPx = max(length(dFdx(vCarP)), length(dFdy(vCarP)));
  // polished metal is smooth: the few grains of the relief picture that lie under a chrome strip become black and white dots in a mirror
  if (uCarOn > 0.5) normal = normalize(mix(normal, nonPerturbedNormal, 0.92 * smoothstep(0.16, 0.06, roughnessFactor) * smoothstep(0.7, 0.95, metalnessFactor)));
  if (uCarOn > 0.5) {
    carAo = mix(1.0, 1.0 - 0.86 * clamp(vCar.x, 0.0, 1.0), uCarK.x);      // never quite black: what is fitted deep inside must still be seen
    diffuseColor.rgb *= mix(1.0, uCarK.y, carTrim);
    if (vCar.w > 0.5) { metalnessFactor = 0.35; roughnessFactor = 0.42; }
    float gk = carTrim * uCarK.w * smoothstep(0.0012, 0.0004, carPx); if (gk > 0.01) normal = carBump(normal, 1100.0, 0.55 * gk);
    roughnessFactor = mix(roughnessFactor, clamp(roughnessFactor * (0.92 + 0.2 * carNoise(vCarP * 26.0)), 0.05, 1.0), carTrim);
  }`)
      .replace('#include <clearcoat_normal_fragment_maps>', `#include <clearcoat_normal_fragment_maps>
#ifdef USE_CLEARCOAT
  { float wk = uCarOn * uCarK.z * smoothstep(0.0022, 0.0007, carPx); if (wk > 0.01) clearcoatNormal = carBump(clearcoatNormal, 90.0, 0.008 * wk); }      // orange peel: a lacquer runs into waves of about a centimetre
#endif`)
      .replace('#include <lights_fragment_begin>', `
  if (uCarOn > 0.5) { vec3 nx = dFdx(normal), ny = dFdy(normal); material.roughness = sqrt(material.roughness * material.roughness + min(0.25 * (dot(nx, nx) + dot(ny, ny)), 0.12)); }      // a bend within a pixel mirrors a wide piece of the room, not one point of it
#ifdef USE_CLEARCOAT
  if (uCarOn > 0.5) material.clearcoat *= 1.0 - clamp(vCar.y, 0.0, 1.0);
  else if (vCar.w > 0.5) material.clearcoat = 0.0;
#endif
#include <lights_fragment_begin>`)
      .replace('#include <lights_fragment_end>', `
  if (uCarOn > 0.5) { float nv = saturate(dot(geometryNormal, geometryViewDir)), so = saturate(pow(nv + carAo, exp2(-16.0 * material.roughness - 1.0)) - 1.0 + carAo); so = min(so, 0.15 + 0.85 * smoothstep(0.0, 0.75, carAo));
    vec3 al = material.diffuseColor, mb = max(vec3(carAo), ((carAo * (2.0404 * al - 0.3324) - (4.7951 * al - 0.6417)) * carAo + (2.7552 * al + 0.6903)) * carAo);      // light thrown back and forth in a gap keeps its colour (Jimenez 2016)
#if defined(RE_IndirectDiffuse)
    irradiance *= mb;
#if defined(USE_ENVMAP)
    iblIrradiance *= mb;
#endif
#endif
#if defined(RE_IndirectSpecular)
    radiance *= so;
#ifdef USE_CLEARCOAT
    clearcoatRadiance *= so;
#endif
#endif
    float dl = mix(1.0, carAo, 0.55); reflectedLight.directDiffuse *= dl; reflectedLight.directSpecular *= dl; }
#include <lights_fragment_end>`)
      .replace('#include <opaque_fragment>', `
  if (uCarOn > 0.5) outgoingLight *= min(1.0, 1.8 / max(max(outgoingLight.r, outgoingLight.g), max(outgoingLight.b, 0.0001)));      // a lamp mirrored in a thin edge: brighter than white it would eat the smoothing of that edge, and leave dots
#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => k0() + '|car5'; m.needsUpdate = true;
}

// a plain material that can carry lacquer, in the place of the file's own: everything put on it so far comes along
function lacquered(m) {
  const p = new THREE.MeshPhysicalMaterial(); THREE.MeshStandardMaterial.prototype.copy.call(p, m);
  p.userData = m.userData; p.userData.carCoat = true; p.onBeforeCompile = m.onBeforeCompile; if (Object.hasOwn(m, 'customProgramCacheKey')) p.customProgramCacheKey = m.customProgramCacheKey;
  p.clearcoat = 1; p.clearcoatRoughness = .035; m.dispose(); return p;
}

// Data of its own for one of several meshes that share a shape: a copy that shares the buffers. The shapes left behind (old) are signed off
// with the graphics card by letGo, without their buffers, or every car looked at would leave its own there
export const usesOf = (root) => { const n = new Map(); root.traverse((o) => { if (o.geometry && !coat(o)) n.set(o.geometry, (n.get(o.geometry) || 0) + 1); }); return n; };
export function ownShape(g0, but, old) {
  const g = new THREE.BufferGeometry(); for (const [name, x] of Object.entries(g0.attributes)) if (name !== but) g.setAttribute(name, x);
  g.setIndex(g0.index); g.groups = g0.groups; g.drawRange = g0.drawRange; g.morphAttributes = g0.morphAttributes; g.morphTargetsRelative = g0.morphTargetsRelative; g.boundingBox = g0.boundingBox; g.boundingSphere = g0.boundingSphere;
  g.userData = { ...g0.userData }; delete g.userData.sgCached; if (!g0.userData.sgCached) old.add(g0); return g;
}
export function letGo(root, old) { if (!old.size) return; const n = usesOf(root); for (const g of old) if (!n.has(g)) { g.attributes = {}; g.morphAttributes = {}; g.index = null; g.dispose(); } }

const DEPTH = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'varying float d; void main(){ vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); d = p.z * 0.5 + 0.5; gl_Position = p; }',
  fragmentShader: 'varying float d; void main(){ float v = clamp(d, 0.0, 0.99999); vec3 e = fract(v * vec3(1.0, 255.0, 65025.0)); e -= vec3(e.yz / 255.0, 0.0); gl_FragColor = vec4(e, 1.0); }' });
const std = (o) => [].concat(o.material).filter((m) => m?.isMeshStandardMaterial);
const coat = (o) => o.name === 'drawn_livery';      // livery-drawn.js: a second skin on a panel, of the panel's own shape
const solid = (o) => { const M = [].concat(o.material); return M.length && !M.some((m) => !m || m.transparent || m.depthWrite === false); };

export class CarLook {
  constructor(onChange) { this.onChange = onChange; this.u = { uCarOn: { value: 1 }, uCarK: { value: new THREE.Vector4(1, .34, 1, 1) } }; this.job = 0; }

  // every time the car or its build changed. root: the car; r: the renderer
  fit(root, r, simple) {      // simple: the lightest quality, for machines that draw in software: no shade
    root.updateMatrixWorld(true);
    const all = [], seen = (o) => { for (let p = o; p && p !== root; p = p.parent) if (!p.visible) return false; return true; };
    root.traverse((o) => { if (o.isMesh && !coat(o) && !o.isLine && !o.geometry?.attributes.rimAt && o.geometry?.attributes.normal && std(o).length && solid(o) && seen(o)) all.push(o); });
    // what is painted: the colours the paint's own panels have, zone by zone
    const zoneOf = (g) => { const z = g.getAttribute('_color_24'); return z ? (z.itemSize === 4 ? (i) => Math.round(z.getW(i) * 255) : (i) => Math.round(z.getZ(i) * 255)) : () => -1; };
    const asset = (o) => { for (let p = o; p; p = p.parent) if (p.userData.mmAsset) return p.userData.mmAsset; return ''; }, OWN = new Map(), isPaint = (o) => std(o).some((m) => m.clearcoat > 0 && !m.userData.carCoat);
    const grey = (c, f, i) => Math.abs(c.getX(i) - GREY) + Math.abs(c.getY(i) - GREY) + Math.abs(c.getZ(i) - GREY) < .003 && !(f && f.getX(i) >= 0);
    const hex = (c, i) => (Math.round(c.getX(i) * 255) << 16) + (Math.round(c.getY(i) * 255) << 8) + Math.round(c.getZ(i) * 255), paints = new Map();
    for (const o of all) if (isPaint(o)) { const g = o.geometry, c = g.getAttribute('color'), f = g.getAttribute('mmFin'), z = zoneOf(g), a = asset(o); if (c) for (let i = 0; i < c.count; i++) if (!grey(c, f, i)) { const k = a + '|' + z(i) + '|' + hex(c, i); paints.set(k, (paints.get(k) || 0) + 1); } }
    // a zone that is nearly all paint: the few points of it with a plain material and no colour are pieces of the same panel (the fuel door)
    for (const [k, n] of paints) { const [a, z, h] = k.split('|'), q = a + '|' + z, old = OWN.get(q); if (!old || n > old.n) OWN.set(q, { n, h: Number(h), all: (old?.all || 0) + n }); else old.all += n; }
    let small = 0, plain = 0; const uses = usesOf(root), old = new Set();
    for (const o of all) {
      let g = o.geometry; const n = g.attributes.position.count, c = g.getAttribute('color'), f = g.getAttribute('mmFin'), z = zoneOf(g), a = asset(o), paint = isPaint(o);
      if (!g.attributes.carAt || g.userData.carOf !== o.uuid) {
        if (uses.get(g) > 1 || g.userData.sgCached) o.geometry = g = ownShape(g, 'carAt', old);
        g.userData = { ...g.userData, carOf: o.uuid }; g.setAttribute('carAt', new THREE.BufferAttribute(new Float32Array(n * 4), 4));
      }
      const at = g.attributes.carAt, d = at.array, tex = std(o).some((m) => m.map), metal = METAL.test(o.name.split('@')[1] || ''); let has = 0;
      if (/cooler|radiator/i.test(o.name) && c && !tex) { o.userData.carSeen = .55; for (let i = 0; i < n; i++) if (grey(c, f, i)) c.setXYZ(i, .40, .41, .42); c.needsUpdate = true; }      // bare aluminium, and it has to be seen: people pick it
      if (!paint && c && !tex) {
        const few = new Map(); for (let i = 0; i < n; i++) if (grey(c, f, i)) few.set(z(i), (few.get(z(i)) || 0) + 1);
        for (const [q, k] of few) { const own = OWN.get(a + '|' + q); if (!own || own.all < 1000 || own.n < own.all * .6 || own.all < k * 7) few.delete(q); else few.set(q, new THREE.Color().setRGB((own.h >> 16) / 255, ((own.h >> 8) & 255) / 255, (own.h & 255) / 255)); }
        if (few.size) { for (let i = 0; i < n; i++) { const q = few.get(z(i)); if (q && grey(c, f, i)) c.setXYZ(i, q.r, q.g, q.b); } c.needsUpdate = true; }
      }
      for (let i = 0; i < n; i++) {
        const t = c && !tex && !metal && grey(c, f, i) ? 1 : 0, p = !paint && !t && c && (paints.get(a + '|' + z(i) + '|' + hex(c, i)) || 0) >= 60 ? 1 : 0; has += p; plain += t;
        d[i * 4 + 1] = paint ? t : 1 - p; d[i * 4 + 2] = t; d[i * 4 + 3] = p && !(f && f.getX(i) >= 0) ? 1 : 0;
      }
      at.needsUpdate = true; small += has;
      if (has && !paint) o.material = Array.isArray(o.material) ? o.material.map((m) => this.coat(m)) : this.coat(o.material);
      for (const m of std(o)) patch(m, this.u);
    }
    this.dress(root); letGo(root, old);
    this.info = { meshes: all.length, points: all.reduce((s, o) => s + o.geometry.attributes.position.count, 0), painted: small, trim: plain };
    const key = all.map((o) => o.uuid).join(); if (key === this.key || simple) return; this.key = key;
    const job = ++this.job;
    this.ready = this.shade(root, r, all, job).catch((e) => { if (job === this.job) { this.key = null; console.warn('no shade on the car:', e); } return false; });      // the view was closed meanwhile, or its card lost: a car without shade is still a car
  }
  coat(m) { return !m?.isMeshStandardMaterial || m.clearcoat > 0 ? m : lacquered(m); }

  // the drawn liveries: put on after the car, they take over their panel's shape, and with it its shade
  dress(root) { root.traverse((o) => { if (o.isMesh && coat(o) && o.parent?.geometry) { o.geometry = o.parent.geometry; for (const m of std(o)) patch(m, this.u); } }); }

  // how much of what is round the car each vertex sees: 1 out in the open, 0 at the bottom of a gap. A few sides at a time
  async shade(root, r, all, job) {
    const t0 = performance.now(), box = new THREE.Box3(), back = root.matrixWorld.clone().invert(), M = new THREE.Matrix4(), v = new THREE.Vector3(), w = new THREE.Vector3();
    const N = all.reduce((s, o) => s + o.geometry.attributes.position.count, 0), P = new Float32Array(N * 3), Q = new Float32Array(N * 3), sum = new Float32Array(N), whole = new Float32Array(N); let k = 0;
    for (const o of all) { const g = o.geometry, p = g.attributes.position, q = g.attributes.normal; M.multiplyMatrices(back, o.matrixWorld); const nm = new THREE.Matrix3().getNormalMatrix(M);
      for (let i = 0; i < p.count; i++, k += 3) { o.getVertexPosition(i, v).applyMatrix4(M); box.expandByPoint(v); w.fromBufferAttribute(q, i).applyMatrix3(nm).normalize(); P[k] = v.x + w.x * .010; P[k + 1] = v.y + w.y * .010; P[k + 2] = v.z + w.z * .010; Q[k] = w.x; Q[k + 1] = w.y; Q[k + 2] = w.z; } }
    const mid = box.getCenter(new THREE.Vector3()), R = box.getSize(new THREE.Vector3()).length() / 2 + .05, cam = new THREE.OrthographicCamera(-R, R, R, -R, 0, 2 * R), rt = new THREE.WebGLRenderTarget(SIZE, SIZE, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }), px = new Uint8Array(SIZE * SIZE * 4);
    const sc = new THREE.Scene(); sc.matrixWorldAutoUpdate = false;      // stand-ins that share the car's shapes, where the car had them when this began
    for (const o of all) { const m = new THREE.Mesh(o.geometry, DEPTH); m.matrixAutoUpdate = false; m.matrixWorld.multiplyMatrices(back, o.matrixWorld); m.frustumCulled = false; sc.add(m); }
    const dirs = sides(), bias = .004 / (2 * R);
    try {
      for (let a = 0; a < dirs.length; a++) {
        if (job !== this.job) return false;
        const [dx, dy, dz] = dirs[a]; cam.position.set(mid.x + dx * R, mid.y + dy * R, mid.z + dz * R); cam.up.set(0, Math.abs(dy) > .9 ? 0 : 1, Math.abs(dy) > .9 ? 1 : 0); cam.lookAt(mid); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
        const old = r.getRenderTarget(), cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(), auto = r.autoClear;
        r.setRenderTarget(rt); r.setClearColor(0xffffff, 1); r.autoClear = true; r.render(sc, cam); r.setRenderTarget(old); r.setClearColor(cc, ca); r.autoClear = auto;
        const got = r.readRenderTargetPixelsAsync(rt, 0, 0, SIZE, SIZE, px), gl = r.getContext(); gl.bindBuffer(gl.PIXEL_PACK_BUFFER, null); await got; if (job !== this.job) return false;
        const e = M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).elements;
        for (let i = 0, j = 0; i < N; i++, j += 3) {
          const c = Q[j] * dx + Q[j + 1] * dy + Q[j + 2] * dz; if (c <= .02) continue; const x = P[j], y = P[j + 1], z = P[j + 2]; whole[i] += c;
          const X = ((e[0] * x + e[4] * y + e[8] * z + e[12]) * .5 + .5) * SIZE | 0, Y = ((e[1] * x + e[5] * y + e[9] * z + e[13]) * .5 + .5) * SIZE | 0, D = (e[2] * x + e[6] * y + e[10] * z + e[14]) * .5 + .5, q = (Y * SIZE + X) * 4;
          if (px[q] / 255 + px[q + 1] / 65025 + px[q + 2] / 16581375 > D - bias) sum[i] += c;
        }
      }
      k = 0; for (const o of all) { const at = o.geometry.attributes.carAt, d = at?.array; if (!d) { k += o.geometry.attributes.position.count; continue; } for (let i = 0; i < at.count; i++, k++) d[i * 4] = whole[k] > 0 ? Math.min(o.userData.carSeen ?? 1, 1 - Math.min(1, sum[k] / whole[k] * 1.04)) : 0; at.needsUpdate = true; }
      this.info.ms = Math.round(performance.now() - t0); this.onChange?.(); return true;
    } finally { rt.dispose(); }
  }
  dispose() { this.job++; this.key = null; }
}
