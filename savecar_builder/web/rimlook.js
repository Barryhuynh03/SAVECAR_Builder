// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: the surface of the car's rims, for three.js r170. The colour, gloss and metal of a rim are the build's (Save Garage's viewer
// puts them on each vertex) and stay as they are where light falls. Added are the things a flat colour lacks:
//   the shade between spokes, in lug holes and in the barrel, worked out from a picture of the rim's depths (one a wheel, drawn once a car);
//   fine turned lines on bare metal, a cast grain in the recesses, a gloss that is not the same everywhere, a little brake dust where no hand gets.
import * as THREE from 'three';
import { usesOf, ownShape, letGo } from './carlook.js';

const CORNERS = ['lf', 'rf', 'lr', 'rr'], SIZE = 768;      // the four pictures lie in one, two by two

const VERT = 'attribute vec4 rimAt;\nvarying vec4 vRim;\n';
const FRAG = /* glsl */`
varying vec4 vRim; uniform sampler2D uRimH; uniform float uRimOn; uniform vec4 uRimK;      // where on the rim: outwards, then across, in radii; w: which wheel. uRimK: shade, lines, grain, dust
float rimAo = 1.0;
float rimH(vec2 a) { vec2 c = vec2(mod(vRim.w + 0.5, 2.0) > 1.0 ? 0.5 : 0.0, vRim.w > 1.5 ? 0.5 : 0.0); return texture2D(uRimH, c + clamp(a * 0.2404 + 0.25, 0.002, 0.498)).r; }
float rimRnd(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float rimNoise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(rimRnd(i), rimRnd(i + vec3(1,0,0)), f.x), mix(rimRnd(i + vec3(0,1,0)), rimRnd(i + vec3(1,1,0)), f.x), f.y), mix(mix(rimRnd(i + vec3(0,0,1)), rimRnd(i + vec3(1,0,1)), f.x), mix(rimRnd(i + vec3(0,1,1)), rimRnd(i + vec3(1,1,1)), f.x), f.y), f.z); }
float rimShade() {      // how much of the sky in front of the wheel a point sees: in eight directions, the steepest thing that stands in the way
  float shut = 0.0;
  for (int i = 0; i < 8; i++) {
    float a = 0.7853982 * float(i) + 0.35; vec2 d = vec2(cos(a), sin(a)); float s = 0.0;
    for (int j = 0; j < 4; j++) { float r = j == 0 ? 0.018 : j == 1 ? 0.05 : j == 2 ? 0.12 : 0.26; s = max(s, (rimH(vRim.yz + d * r) - vRim.x - 0.006) / r); }
    shut += s / sqrt(1.0 + s * s);
  }
  return 1.0 - shut / 8.0;
}
// the way a value of the wheel (its radius, say) grows, as a direction over the surface
vec3 rimGrow(vec3 n, float v) { vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), r1 = cross(sy, n), r2 = cross(n, sx); float det = dot(sx, r1); return (dFdx(v) * r1 + dFdy(v) * r2) / (abs(det) < 1e-12 ? 1e-12 : det); }
vec2 rimEdge() {      // which way the face falls away close by: a cast edge is round, never a knife's
  vec2 sum = vec2(0.0); for (int i = 0; i < 8; i++) { float a = 0.7853982 * float(i); vec2 d = vec2(cos(a), sin(a)); sum += d * (clamp((vRim.x - rimH(vRim.yz + d * 0.016) - 0.004) * 60.0, 0.0, 1.0) + clamp((vRim.x - rimH(vRim.yz + d * 0.008) - 0.004) * 60.0, 0.0, 1.0)); }
  return sum * 0.125;
}
float rimLine(float x) { return rimNoise(vec3(x + 0.5, 0.5, 0.5)) - rimNoise(vec3(x - 0.5, 0.5, 0.5)); }      // the slope of a groove
`;

function patch(m, U) {
  if (m.userData.rimLook) return; m.userData.rimLook = true;
  const before = m.onBeforeCompile, k0 = Object.hasOwn(m, 'customProgramCacheKey') ? m.customProgramCacheKey.bind(m) : () => before.toString();
  m.onBeforeCompile = (s, r) => {
    before.call(m, s, r); Object.assign(s.uniforms, U);
    s.vertexShader = VERT + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRim = rimAt;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + FRAG)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  if (uRimOn > 0.5) { rimAo = mix(1.0, rimShade(), uRimK.x); rimAo = 0.40 + 0.60 * rimAo;      // light comes from behind the wheel too: a barrel keeps its colour
    float rr = length(vRim.yz), px = fwidth(rr), flat_ = abs(normalize(cross(dFdx(vRim.xyz), dFdy(vRim.xyz))).x), bare = smoothstep(0.20, 0.60, metalnessFactor) * smoothstep(0.80, 0.97, flat_);
    // slopes, not heights: grooves of a third and of a tenth of a millimetre, gone before a pixel is too large for them
    float turned = rimLine(rr * 210.0) * smoothstep(0.0040, 0.0012, px) + rimLine(rr * 640.0) * 0.7 * smoothstep(0.0013, 0.0004, px);
    vec3 up = rimGrow(normal, rr); float ul = length(up); if (ul > 1e-6) normal = normalize(normal - up / ul * turned * bare * uRimK.y);
    vec3 gy = rimGrow(normal, vRim.y), gz = rimGrow(normal, vRim.z); vec2 ed = rimEdge() * smoothstep(0.45, 0.80, flat_) * smoothstep(0.012, 0.005, px); float el = max(length(gy), length(gz)); if (el > 1e-6) normal = normalize(normal + (gy * ed.x + gz * ed.y) / el * 0.75);
    float gk = uRimK.z * smoothstep(0.22, 0.42, roughnessFactor) * smoothstep(0.0040, 0.0010, px) * smoothstep(0.78, 0.45, rimAo) * (1.0 - bare);
    if (gk > 0.001) { vec3 q = vRim.xyz * 230.0; float c0 = rimNoise(q); vec3 gr = vec3(rimNoise(q + vec3(0.6, 0, 0)), rimNoise(q + vec3(0, 0.6, 0)), rimNoise(q + vec3(0, 0, 0.6))) - c0;
      vec3 gx = rimGrow(normal, vRim.x); float gl = max(max(length(gx), length(gy)), length(gz)); if (gl > 1e-6) normal = normalize(normal - (gx * gr.x + gy * gr.y + gz * gr.z) / gl * gk); } }`)
      .replace('#include <lights_physical_fragment>', `
  float rimDeep = 1.0 - rimAo, rimCloud = rimNoise(vRim.xyz * 7.0 + 3.0) * 0.6 + rimNoise(vRim.xyz * 19.0) * 0.4;
  if (uRimOn > 0.5) diffuseColor.rgb *= 1.0 - uRimK.w * smoothstep(0.25, 0.60, rimDeep) * (0.6 + 0.8 * rimCloud);      // dust: in the recesses only
#include <lights_physical_fragment>`)
      .replace('#include <lights_fragment_begin>', `
  if (uRimOn > 0.5) { material.roughness = clamp(material.roughness * (0.84 + 0.32 * rimCloud + 0.35 * smoothstep(0.25, 0.60, rimDeep)), 0.05, 1.0);
#ifdef USE_CLEARCOAT
    material.clearcoat *= 1.0 - 0.5 * smoothstep(0.30, 0.62, rimDeep);
#endif
  }
#include <lights_fragment_begin>`)
      .replace('#include <lights_fragment_end>', `
  if (uRimOn > 0.5) { float nv = saturate(dot(geometryNormal, geometryViewDir)), so = saturate(pow(nv + rimAo, exp2(-16.0 * material.roughness - 1.0)) - 1.0 + rimAo); so = min(so, mix(1.0, rimAo, 0.85));
#if defined(RE_IndirectDiffuse)
    irradiance *= rimAo;
#if defined(USE_ENVMAP)
    iblIrradiance *= rimAo;
#endif
#endif
#if defined(RE_IndirectSpecular)
    radiance *= so;
#ifdef USE_CLEARCOAT
    clearcoatRadiance *= so;
#endif
#endif
    float dl = mix(1.0, rimAo, 0.7); reflectedLight.directDiffuse *= dl; reflectedLight.directSpecular *= dl; }
#include <lights_fragment_end>`);
  };
  m.customProgramCacheKey = () => k0() + '|rim1'; m.needsUpdate = true;
}

const DEPTH = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'attribute vec4 rimAt; varying float h; void main(){ h = rimAt.x; gl_Position = vec4(rimAt.yz / 1.04, -clamp(rimAt.x, -1.5, 1.5) / 1.6, 1.0); }', fragmentShader: 'varying float h; void main(){ gl_FragColor = vec4(h, 0.0, 0.0, 1.0); }' });

export class RimLook {
  constructor() { this.u = { uRimH: { value: null }, uRimOn: { value: 0 }, uRimK: { value: new THREE.Vector4(1, .11, .16, .18) } }; }

  // every time the car or its build changed. root: the car; r: the renderer
  fit(root, r) {
    const all = [], inv = new THREE.Matrix4(); root.updateMatrixWorld(true); const back = new THREE.Matrix4().copy(root.matrixWorld).invert();
    for (const [i, c] of CORNERS.entries()) {
      const wheel = root.getObjectByName('wheel_' + c); if (!wheel) continue; const list = [];
      wheel.traverse((o) => { if (o.userData.mmRim === c || o.name === `wheel_${c}_stock_rim`) { let on = true; for (let p = o; p && p !== root; p = p.parent) on &&= p.visible; if (on) list.push(o); } });
      for (const rim of list) {
        const mesh = []; rim.traverse((o) => { if (o.isMesh && [].concat(o.material).some((m) => m?.isMeshStandardMaterial && !m.transparent)) mesh.push(o); });
        if (mesh.length) all.push({ i, rim, mesh });
      }
    }
    const key = all.map((x) => x.i + ':' + x.mesh.map((o) => o.uuid + (o.geometry.attributes.rimAt ? '' : '!')).join()).join('|');
    for (const x of all) for (const o of x.mesh) for (const m of [].concat(o.material)) if (m?.isMeshStandardMaterial) patch(m, this.u);
    if (key === this.key && !key.includes('!')) return;
    let good = 0; const uses = usesOf(root), gone = new Set(); const scene = new THREE.Scene(), draws = [];
    for (const { i, rim, mesh } of all) {
      inv.copy(rim.matrixWorld).invert(); const box = new THREE.Box3(), v = new THREE.Vector3(), M = mesh.map((o) => new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld));
      mesh.forEach((o, k) => { o.geometry.computeBoundingBox(); box.union(o.geometry.boundingBox.clone().applyMatrix4(M[k])); });
      const s = box.getSize(new THREE.Vector3()).toArray(), mid = box.getCenter(new THREE.Vector3()), ax = s.indexOf(Math.min(...s)), [a, b] = [0, 1, 2].filter((q) => q !== ax);
      const R = Math.max(s[a], s[b]) / 2, round = R > 0 && Math.min(s[a], s[b]) / (2 * R) > .9;
      // which way its face looks: away from the middle of the car
      const n = new THREE.Vector3().setComponent(ax, 1).transformDirection(new THREE.Matrix4().multiplyMatrices(back, rim.matrixWorld)), at = v.setFromMatrixPosition(rim.matrixWorld).applyMatrix4(back), out = Math.sign(n.x * at.x) || 1, c = mid.toArray();
      mesh.forEach((o, k) => {
        const g0 = o.geometry, p = g0.attributes.position, d = new Float32Array(p.count * 4), g = uses.get(g0) > 1 || g0.userData.sgCached ? ownShape(g0, 'rimAt', gone) : g0;
        for (let j = 0; j < p.count; j++) { v.fromBufferAttribute(p, j).applyMatrix4(M[k]); const q = v.toArray(); d[j * 4] = out * (q[ax] - c[ax]) / (R || 1); d[j * 4 + 1] = (q[a] - c[a]) / (R || 1); d[j * 4 + 2] = (q[b] - c[b]) / (R || 1); d[j * 4 + 3] = i; }
        // a geometry that several wheels share gets a copy here: the same buffers, places of its own
        g.setAttribute('rimAt', new THREE.BufferAttribute(d, 4)); o.geometry = g;
        if (round) { const m = new THREE.Mesh(g, DEPTH); m.frustumCulled = false; draws.push([i, m]); }
      });
      if (round) good++;
    }
    letGo(root, gone); this.key = all.map((x) => x.i + ':' + x.mesh.map((o) => o.uuid).join()).join('|'); this.u.uRimOn.value = good && good === all.length ? 1 : 0; if (!good) return;
    const rt = this.rt ||= new THREE.WebGLRenderTarget(SIZE * 2, SIZE * 2, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
    const old = r.getRenderTarget(), cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha(), cam = new THREE.Camera(), auto = r.autoClear;
    const far = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0.9999, 1.0); }', fragmentShader: 'void main(){ gl_FragColor = vec4(-2.0, 0.0, 0.0, 1.0); }' })); far.frustumCulled = false; far.renderOrder = -1;
    r.setRenderTarget(rt); r.setClearColor(0, 0); r.clear(); r.autoClear = false;
    for (let i = 0; i < 4; i++) { scene.clear(); scene.add(far, ...draws.filter((d) => d[0] === i).map((d) => d[1])); rt.viewport.set((i % 2) * SIZE, (i >> 1) * SIZE, SIZE, SIZE); r.setRenderTarget(rt); r.render(scene, cam); }
    rt.viewport.set(0, 0, SIZE * 2, SIZE * 2); r.autoClear = auto; r.setRenderTarget(old); r.setClearColor(cc, ca); far.geometry.dispose(); far.material.dispose(); this.u.uRimH.value = rt.texture;
  }
  dispose() { this.rt?.dispose(); this.rt = null; this.key = null; this.u.uRimOn.value = 0; }
}
