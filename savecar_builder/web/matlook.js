// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: real surfaces on tyres, brake discs and the cabin, for three.js r170. The surfaces are scans of ambientCG (CC0) in materials/,
// put together in Blender; this file only lays them on the car, over what carlook.js gave each material.
// The files' own UVs belong to their relief pictures, so a scan is laid from three sides by the place on the part. Picked colours stay.
import * as THREE from 'three';

const SIZE = { rubber: .22, leather: .30, carpet: .25, disc: 0 };      // metres a picture covers; the disc's covers the whole disc
const kindOf = (o, mat) => { const n = o.name || '', part = n.split('@')[1] || n;
  return /^tyre/i.test(mat) ? 'rubber' : /^brakedisc/i.test(n) ? 'disc' : !/^(other|interior)$/.test(mat) ? '' : /carpet|floor_?mat/i.test(part) ? 'carpet' : /^(cmn_)?seat|headrest/i.test(part) ? 'leather' : ''; };

const HEAD = 'uniform sampler2D uScan, uScanC; uniform vec3 uScanM, uScanA; uniform float uScanS;\n';
const SIDES = `
  { vec3 fn = abs(normalize(cross(dFdx(vCarP), dFdy(vCarP)))), w = pow(fn, vec3(4.0)); w /= w.x + w.y + w.z; vec3 q = vCarP * uScanS;
    vec3 a = texture2D(uScan, q.zy).rgb, b = texture2D(uScan, q.xz).rgb, c = texture2D(uScan, q.xy).rgb; vec2 na = a.rg * 2.0 - 1.0, nb = b.rg * 2.0 - 1.0, nc = c.rg * 2.0 - 1.0;
    vec3 t = vec3(0.0, na.y, na.x) * w.x + vec3(nb.x, 0.0, nb.y) * w.y + vec3(nc.x, nc.y, 0.0) * w.z; normal = normalize(normal + (carUp(normal, 0) * t.x + carUp(normal, 1) * t.y + carUp(normal, 2) * t.z) * RELIEF);
    float r = dot(vec3(a.b, b.b, c.b), w); ROUGH COLOUR }`;
const DISC = `
  { vec3 p = vCarP - uScanM; vec2 u = uScanA.x > 0.5 ? p.zy : uScanA.y > 0.5 ? p.xz : p.xy; vec4 k = texture2D(uScan, u * uScanS + 0.5); vec3 c = texture2D(uScanC, u * uScanS + 0.5).rgb; vec2 t = k.rg * 2.0 - 1.0;
    vec3 x = carUp(normal, uScanA.x > 0.5 ? 2 : 0), y = carUp(normal, uScanA.y > 0.5 ? 2 : 1); float rr = length(u * uScanS) * 2.0, hi = max(max(diffuseColor.r, diffuseColor.g), diffuseColor.b), grey = 1.0 - smoothstep(0.03, 0.08, hi - min(min(diffuseColor.r, diffuseColor.g), diffuseColor.b));
    normal = normalize(normal + (x * t.x + y * t.y) * 0.8); diffuseColor.rgb = mix(diffuseColor.rgb, c * 1.9, grey); roughnessFactor = clamp(k.b + 0.06, 0.12, 1.0); metalnessFactor = rr > 0.61 ? 1.0 : 0.7; }`;
const UP = 'vec3 carUp(vec3 n, int i) { vec3 g = carGrow(n, i == 0 ? vCarP.x : i == 1 ? vCarP.y : vCarP.z); return g; }      // an axis of the part, along the surface\n';
const CODE = {
  rubber: SIDES.replace('RELIEF', '0.9').replace('ROUGH', 'roughnessFactor = clamp(r + 0.12, 0.0, 1.0);')
    .replace('COLOUR', 'float hi = max(max(diffuseColor.r, diffuseColor.g), diffuseColor.b); vec3 k = (texture2D(uScanC, q.zy).rgb * w.x + texture2D(uScanC, q.xz).rgb * w.y + texture2D(uScanC, q.xy).rgb * w.z) * 1.5; diffuseColor.rgb = mix(k, diffuseColor.rgb, smoothstep(0.05, 0.10, hi));'),      // a white or coloured wall stays
  leather: SIDES.replace('RELIEF', '0.8').replace('ROUGH', 'roughnessFactor = clamp(r + 0.10, 0.0, 1.0);').replace('COLOUR', ''),
  carpet: SIDES.replace('RELIEF', '1.2').replace('ROUGH', 'roughnessFactor = r;').replace('COLOUR', ''),
  disc: DISC };

function patch(m, kind, U) {
  m.userData.matLook = kind;
  const before = m.onBeforeCompile, k0 = Object.hasOwn(m, 'customProgramCacheKey') ? m.customProgramCacheKey.bind(m) : () => before.toString();
  m.onBeforeCompile = (s, r) => {
    before.call(m, s, r); if (!s.fragmentShader.includes('carGrow')) return; Object.assign(s.uniforms, U);
    s.fragmentShader = s.fragmentShader.replace('void main() {', HEAD + UP + 'void main() {').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + CODE[kind]);
  };
  m.customProgramCacheKey = () => k0() + '|scan-' + kind; m.needsUpdate = true;
}

export class MatLook {
  constructor(onChange) { this.onChange = onChange; this.tex = new Map(); }
  load(name, colour) {
    if (!this.tex.has(name)) { const t = new THREE.TextureLoader().load(`/web/materials/${name}.webp`, () => this.onChange?.()); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (colour) t.colorSpace = THREE.SRGBColorSpace; this.tex.set(name, t); }
    return this.tex.get(name);
  }
  // every time the car or its build changed, after CarLook.fit
  fit(root) {
    const n = this.info = {};
    root.traverse((o) => { if (!o.isMesh || o.geometry?.attributes.rimAt) return;
      for (const m of [].concat(o.material)) {
        if (!m?.isMeshStandardMaterial || m.transparent || !m.userData.carLook) continue;
        const kind = m.userData.matLook || kindOf(o, m.name); if (!kind) continue; n[kind] = (n[kind] || 0) + 1; if (m.userData.matLook) continue;
        o.geometry.boundingBox || o.geometry.computeBoundingBox(); const box = o.geometry.boundingBox, s = box.getSize(new THREE.Vector3()).toArray(), thin = s.indexOf(Math.min(...s));      // the axle: the way a disc is thinnest
        patch(m, kind, { uScan: { value: this.load(kind) }, uScanC: { value: kind === 'disc' || kind === 'rubber' ? this.load(kind + '_c', true) : null }, uScanM: { value: box.getCenter(new THREE.Vector3()) },
          uScanA: { value: new THREE.Vector3().setComponent(thin, 1) }, uScanS: { value: 1 / (SIZE[kind] || Math.max(...s)) } });
      } });
  }
  dispose() { for (const t of this.tex.values()) t.dispose(); this.tex.clear(); }
}
