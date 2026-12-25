// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: the three backdrops behind a car in the 3D view, for three.js r170 as Save Garage has it.
//   light : black, nothing but the car, its reflections and its contact shadow
//   medium: small home garage, baked light, matt floor
//   high  : tuning workshop, baked light, mirror floor, glow around the lamps
// A room is built round the point under the car: place() says where that is and how large the car is. All sizes and
// places below are the room's own, in metres, with that point at 0.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// room files sit in backdrops/ next to this module; Save Garage's own meshopt decoder unpacks them
const FILES = new URL('./backdrops/', import.meta.url);
const DECODER = '/sg/vendor/meshoptimizer/meshopt_decoder_reference.js';
async function get(name, tell) {
  const res = await fetch(new URL(name, FILES));
  if (!res.ok) throw new Error(`${name}: ${res.status}`);
  if (!tell || !res.body) return res.arrayBuffer();
  const reader = res.body.getReader(), parts = [];
  for (let n = 0; ;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); n += value.length; tell(n); }
  return new Blob(parts).arrayBuffer();
}
async function loadRoom(file, tell) {
  const [{ MeshoptDecoder }, glb, lm, meta] = await Promise.all([import(DECODER), get(file + '.glb', tell), get(file + '_lm.webp'), get(file + '.json')]);
  const [gltf, bmp] = await Promise.all([
    new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(glb, ''),
    createImageBitmap(new Blob([lm], { type: 'image/webp' }), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }),
  ]);
  return { gltf, lm: new THREE.Texture(bmp), meta: JSON.parse(new TextDecoder().decode(meta)) };
}

export const ROOMS = {
  medium: { file: 'garage', half: [3.4, 4.2], height: 2.8, ceil: 2.1, box: [[-3.4, 0, -4.2], [3.4, 2.52, 4.2]], gain: 1, probe: 256, env: 1 },
  high: { file: 'workshop', half: [9.5, 8.5], height: 5.4, ceil: 3.05, box: [[-9.5, 0, -8.5], [9.5, 3.62, 8.5]], gain: 1, probe: 512, env: .55, mirror: true, bloom: true },
};

// How the lamps look to the eye. The light they give (bake, reflections in the paint) stays the same: only their own
// brightness on screen and the glow around them change, so that a ceiling full of lamps never washes out what is behind it.
const LIGHT = { lamp: 1.7, picture: 3, floor: 8, glow: .022 };

// ---- shader pieces ---------------------------------------------------------------------------------------------------
// The room is captured once, from the car. Seen from any other point its reflection has to be bent to the walls,
// or the lamps would slide over the bonnet as if they were infinitely far away.
const BOX = /* glsl */`
uniform vec3 uBoxMin, uBoxMax, uProbe; uniform vec4 uPlace;      // where the room stands, and how much larger it is than drawn
vec3 bdWorld() { return (cameraPosition + (vec4(-vViewPosition, 0.0) * viewMatrix).xyz - uPlace.xyz) / uPlace.w; }
vec3 bdBox(vec3 d) {
  vec3 p = bdWorld();
  if (any(lessThan(p, uBoxMin - 0.2)) || any(greaterThan(p, uBoxMax + 0.2))) return d;
  vec3 t = max((uBoxMax - p) / d, (uBoxMin - p) / d);
  return p + d * max(min(min(t.x, t.y), t.z), 0.0) - uProbe;
}`;
const boxed = (src) => src.replace('#include <envmap_physical_pars_fragment>',
  BOX + "\n" + THREE.ShaderChunk.envmap_physical_pars_fragment.replace('reflectVec = inverseTransformDirection( reflectVec, viewMatrix );',
    'reflectVec = normalize(bdBox(inverseTransformDirection( reflectVec, viewMatrix )));'));

function chain(m, key, fn) {               // keeps whatever onBeforeCompile the material already has
  const before = m.onBeforeCompile, k0 = Object.hasOwn(m, 'customProgramCacheKey') ? m.customProgramCacheKey.bind(m) : () => before.toString();
  m.onBeforeCompile = (s, r) => { before.call(m, s, r); fn(s); };
  m.customProgramCacheKey = () => k0() + key;
  m.needsUpdate = true;
}

export class Backdrops {
  constructor(renderer, scene, { load = loadRoom, onChange = () => {}, onProgress = () => {} } = {}) {
    Object.assign(this, { renderer, scene, load, onChange, onProgress });
    this.u = { uBoxMin: { value: new THREE.Vector3() }, uBoxMax: { value: new THREE.Vector3() }, uProbe: { value: new THREE.Vector3(0, 1, 0) },
      uPlace: { value: new THREE.Vector4(0, 0, 0, 1) }, uShadowSize: { value: new THREE.Vector2(3.6, 6.4) }, uShadow: { value: null }, uShadowOn: { value: 0 }, uMirror: { value: null }, uMirrorM: { value: new THREE.Matrix4() }, uMirrorOn: { value: 0 }, uMirrorSize: { value: new THREE.Vector2(1, 1) } };
    this.kind = null; this.job = 0; this.rooms = new Map(); this.car = null; this.glow = null;
    this.pm = new THREE.PMREMGenerator(renderer);
  }

  // ---- the car: reflections bent to the room, less light from a floor that the car itself covers
  setCar(car) {
    this.car = car;
    car.traverse((o) => { if (o.isMesh) for (const m of [].concat(o.material)) if (m.isMeshStandardMaterial && !m.customProgramCacheKey().includes('|bdcar')) {
      chain(m, '|bdcar', (s) => {
        Object.assign(s.uniforms, this.u);
        s.fragmentShader = boxed(s.fragmentShader).replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
#if defined(USE_ENVMAP) && defined(RE_IndirectDiffuse)
  { vec3 wn = inverseTransformDirection(geometryNormal, viewMatrix); float low = 1.0 - smoothstep(0.02, 0.75, bdWorld().y);
    float occ = 1.0 - low * smoothstep(0.35, -0.7, wn.y) * 0.93; iblIrradiance *= occ;
    vec3 rd = inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix); radiance *= 1.0 - low * smoothstep(0.0, -0.6, rd.y) * 0.75; }
#endif`);
      });
    } });
  }

  // where the room goes: under the car, and larger for a car it has no room for. size: the car's, in metres
  place(x, y, z, size) {
    this.size = size; this.at = [x, y, z];
    const R = this.now?.R, k = R ? Math.max(1, size.x / (2 * R.half[0] - 2.6), size.z / (2 * R.half[1] - 1.8), size.y / (R.height - .4)) : 1;
    this.u.uPlace.value.set(x, y, z, k);
    for (const o of [this.now?.root, this.dark]) if (o) { o.position.set(x, y, z); o.scale.setScalar(k); o.updateMatrixWorld(true); }
    if (this.car) this.shadow();
  }

  // the car's shadow on the ground: its outline from below, by height, blurred twice (once per car, not per frame)
  shadow(size = 512, h = 0.62) {
    const [x, y, z] = this.at, w = this.size.x + 1.6, l = this.size.z + 1.6;
    const r = this.renderer, opt = { type: THREE.HalfFloatType, depthBuffer: true, minFilter: THREE.LinearFilter };
    const a = new THREE.WebGLRenderTarget(size, size, opt), b = new THREE.WebGLRenderTarget(size, size, opt);
    const cam = new THREE.OrthographicCamera(-w / 2, w / 2, l / 2, -l / 2, 0, h);
    cam.position.set(x, y, z); cam.up.set(0, 0, 1); cam.lookAt(x, y + 1, z); cam.updateMatrixWorld();
    const depth = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: 'varying float z;\n#include <skinning_pars_vertex>\nvoid main(){\n#include <begin_vertex>\n#include <skinbase_vertex>\n#include <skinning_vertex>\nvec4 p = projectionMatrix * modelViewMatrix * vec4(transformed,1.0); z = p.z*.5+.5; gl_Position = p; }',
      fragmentShader: 'varying float z; void main(){ float k = clamp(1.0 - z, 0.0, 1.0); gl_FragColor = vec4(k*k*.75 + .25*k, pow(k, 6.0), 0.0, 1.0); }' });
    const sc = new THREE.Scene(), par = this.car.parent, vis = [];
    sc.add(this.car); this.car.traverse((o) => { if (o.visible && ((o.isMesh && [].concat(o.material)[0].transparent) || o.isLine)) { vis.push(o); o.visible = false; } });
    const old = r.getRenderTarget(), cc = r.getClearColor(new THREE.Color()), ca = r.getClearAlpha();
    sc.overrideMaterial = depth; r.setClearColor(0, 1); r.setRenderTarget(a); r.clear(); r.render(sc, cam);
    par?.add(this.car); vis.forEach((o) => { o.visible = true; });
    const blur = new THREE.ShaderMaterial({ uniforms: { t: { value: null }, d: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `uniform sampler2D t; uniform vec2 d; varying vec2 v; void main(){ vec2 s = vec2(0.0), w = vec2(0.0);
        for (int i = -14; i <= 14; i++) { float x = float(i) / 14.0; vec2 g = exp(-x * x * vec2(4.0, 4.0)); s.x += texture2D(t, v + d * x).r * g.x; s.y += texture2D(t, v + d * x * .22).g * g.y; w += g; }
        gl_FragColor = vec4(s / w, 0.0, 1.0); }` });
    const q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), blur), qs = new THREE.Scene(), qc = new THREE.Camera(); q.frustumCulled = false; qs.add(q);
    for (const [k, src, dst] of [[1, a, b], [0, b, a], [.55, a, b], [-.55, b, a]]) {
      blur.uniforms.t.value = src.texture; const m = .34;
      blur.uniforms.d.value.set(k > 0 ? Math.abs(k || 1) * m / w : 0, k > 0 ? 0 : (Math.abs(k) || 1) * m / l); r.setRenderTarget(dst); r.render(qs, qc);
    }
    r.setRenderTarget(old); r.setClearColor(cc, ca); b.dispose(); depth.dispose(); blur.dispose(); q.geometry.dispose();
    this.shadowRT?.dispose(); this.shadowRT = a; this.u.uShadow.value = a.texture; this.u.uShadowOn.value = 1; this.u.uShadowSize.value.set(w, l).divideScalar(this.u.uPlace.value.w);
  }

  // ---- room materials: all light comes from the bake; the environment only reflects
  roomMaterial(m, { lm, vc, floor, mirror, gain, lit }) {
    m = m.clone();
    if (lm) { m.lightMap = lm.tex; m.lightMapIntensity = Math.PI * lm.scale * gain; }
    m.envMapIntensity = 1;
    const vcs = (vc || 0) * Math.PI * gain;
    chain(m, `bdroom${lm ? 'L' : ''}${vc ? 'V' + vcs.toFixed(3) : ''}${floor ? 'F' : ''}${mirror ? 'M' : ''}${lit ? 'S' : ''}`, (s) => {
      Object.assign(s.uniforms, this.u);
      s.fragmentShader = boxed(s.fragmentShader).replace('#include <color_fragment>', '').replace('#include <common>', `#include <common>
uniform sampler2D uShadow, uMirror; uniform vec2 uShadowSize; uniform float uShadowOn, uMirrorOn; uniform mat4 uMirrorM; uniform vec2 uMirrorSize;`)
        .replace('#include <lights_fragment_maps>', `
#if defined(RE_IndirectDiffuse)
  irradiance = vec3(0.0);
  ${lm ? 'irradiance += texture2D(lightMap, vLightMapUv).rgb * lightMapIntensity;' : ''}
  ${vc ? `irradiance += vColor.rgb * vColor.rgb * ${vcs.toFixed(5)};` : ''}
  vec3 bdP = bdWorld();
  ${lit ? `if (all(greaterThan(bdP, vec3(${lit[0].map((v) => v.toFixed(3))}))) && all(lessThan(bdP, vec3(${lit[1].map((v) => v.toFixed(3))})))) irradiance += vec3(${lit[2].toFixed(3)});   // small lettering with its own light` : ''}
  float bdLit = dot(irradiance, vec3(0.333));
  ${floor ? `vec2 bdS = vec2(0.0);
  if (uShadowOn > 0.5) { vec2 q = 0.5 + bdP.xz / uShadowSize; if (all(greaterThan(q, vec2(0.0))) && all(lessThan(q, vec2(1.0)))) bdS = texture2D(uShadow, q).rg; }
  float bdOcc = (1.0 - min(bdS.x * 1.5, 0.94)) * (1.0 - bdS.y * 0.9); irradiance *= bdOcc;` : ''}
#endif
#if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)
  { vec3 env = getIBLRadiance(geometryViewDir, geometryNormal, material.roughness);
    float so = clamp(bdLit * ${(1.35 / gain).toFixed(3)}, 0.10, 1.0);      // corners the baked light does not reach reflect little
    env *= so;
    ${mirror ? `if (uMirrorOn > 0.5) {
      vec4 c = uMirrorM * vec4(bdP * uPlace.w + uPlace.xyz, 1.0); vec2 w = c.xy / c.w; vec3 wn = inverseTransformDirection(geometryNormal, viewMatrix); w += wn.xz * 0.05;
      float rg = material.roughness, lod = clamp(rg * 9.0 + 0.5, 0.0, 6.0), px = exp2(lod) / uMirrorSize.y; vec4 acc = vec4(0.0); float a0 = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) * 6.283;
      for (int i = 0; i < 14; i++) { float a = a0 + float(i) * 2.39996; float r = sqrt((float(i) + 0.7) / 14.0) * 1.15; vec3 q = textureLod(uMirror, w + vec2(cos(a), sin(a) * 1.6) * r * px, lod).rgb; float k = 1.0 / (1.0 + max(q.r, max(q.g, q.b)) * 0.5); acc += vec4(q * k, k); }     // bright lamps weigh less: no sparkle
      env = acc.rgb / acc.a;
    }` : ''}
    ${floor ? 'env *= 1.0 - min(bdS.x * 0.75, 0.6);' : ''}
    radiance += env; }
#endif`)
        .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n  reflectedLight.directDiffuse = vec3(0.0); reflectedLight.directSpecular = vec3(0.0);');
    });
    return m;
  }

  async room(kind) {
    if (this.rooms.has(kind)) return this.rooms.get(kind);
    const R = ROOMS[kind], { gltf, lm, meta } = await this.load(R.file, this.onProgress);
    lm.colorSpace = THREE.SRGBColorSpace; lm.flipY = false; lm.channel = 1; lm.generateMipmaps = false; lm.minFilter = THREE.LinearFilter; lm.needsUpdate = true;
    const root = gltf.scene, groups = {}, cache = new Map(), gain = meta.gain * R.gain, out = { root, groups, R, meta, floors: [], lamps: [], tris: 0 };
    root.updateMatrixWorld(true);
    const list = []; root.traverse((o) => { if (o.isMesh) list.push(o); });
    for (const o of list) {
      const src = o.name.includes('~') ? o.name : o.parent.name, [g0, mname] = src.split('~'), v = g0.endsWith('_v'), g = v ? g0.slice(0, -2) : g0;
      (groups[g] ||= []).push(o); const floor = g === 'floor'; const key = src;
      const name = (mname || '').replace(/\.\d+$/, ''), em = meta.emit[name];
      if (!cache.has(key)) {
        if (em) {
          const c = new THREE.Color(...meta.col[name]), k = em * gain, map = o.material.emissiveMap;
          const lamp = new THREE.MeshBasicMaterial({ color: map ? new THREE.Color(k, k, k) : c.multiplyScalar(k), map, side: THREE.DoubleSide });
          out.lamps.push({ m: lamp, full: lamp.color.clone(), top: Math.max(lamp.color.r, lamp.color.g, lamp.color.b), map: !!map }); cache.set(key, lamp);
        } else {
          const m = this.roomMaterial(o.material, { lm: v ? null : { tex: lm, scale: meta.lm }, vc: v ? meta.vc : 0, floor, mirror: floor && R.mirror, gain, lit: meta.lit?.[src] });
          if (meta.tint?.[src]) m.color.multiplyScalar(meta.tint[src]); m.side = v ? THREE.DoubleSide : THREE.FrontSide; m.vertexColors = v; for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = floor ? 8 : 4;
          cache.set(key, m);
        }
      }
      o.material = cache.get(key); o.matrixAutoUpdate = false; if (floor && !v) out.floors.push(o);
      out.tris += (o.geometry.index?.count || o.geometry.attributes.position.count) / 3;
    }
    this.rooms.set(kind, out); return out;
  }

  probe(root, size) {
    const r = this.renderer, rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const cam = new THREE.CubeCamera(0.05, 60, rt), sc = new THREE.Scene(), par = root.parent; cam.position.set(0, 1, 0); const at = this.u.uPlace.value.clone(); this.u.uPlace.value.set(0, 0, 0, 1); root.position.setScalar(0); root.scale.setScalar(1); sc.add(root, cam); sc.environment = this.envTex || null;
    const on = this.u.uMirrorOn.value; this.u.uMirrorOn.value = 0; cam.update(r, sc); this.u.uMirrorOn.value = on;
    const env = this.pm.fromCubemap(rt.texture); if (par) par.add(root); else sc.remove(root); this.u.uPlace.value.copy(at); rt.dispose(); return env;
  }

  studio() {               // for the black backdrop: soft boxes that nobody sees but the paint
    const s = new THREE.Scene(), put = (w, h, x, y, z, k, c = 0xffffff) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, .6, 0); s.add(m); };
    s.background = new THREE.Color(0x050608);
    for (const x of [-1.5, 0, 1.5]) put(.55, 7, x, 4.2, 0, 7);
    put(.5, 5, -5.2, 1.7, .5, 3.2, 0xdfe9ff); put(5, .45, 0, 2.2, -6.2, 3.4); put(.4, 5, 5.4, 1.5, -.5, 2.6, 0xffe2cc); put(5, .4, 0, 2.3, 6.4, 2.4, 0xcfe0ff);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ color: 0x08090b })); fl.rotation.x = -Math.PI / 2; s.add(fl);
    const t = this.pm.fromScene(s, 0.012); s.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); return t;
  }
  disc() {                 // a breath of light on the black floor, with the car's shadow in it
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: this.u, vertexShader: 'varying vec3 w; void main(){ w = vec3(position.x, 0.0, -position.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: `uniform sampler2D uShadow; uniform vec2 uShadowSize; varying vec3 w; void main(){ float d = length(w.xz * vec2(1.0, .72)); float l = pow(max(1.0 - d / 4.2, 0.0), 2.0) * .085; vec2 q = .5 + w.xz / uShadowSize;
        if (all(greaterThan(q, vec2(0.0))) && all(lessThan(q, vec2(1.0)))) { vec2 s = texture2D(uShadow, q).rg; l *= (1.0 - min(s.x * 1.5, .97)) * (1.0 - s.y); } gl_FragColor = vec4(vec3(.86,.92,1.0) * l, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    const o = new THREE.Mesh(new THREE.CircleGeometry(6.2, 48), m); o.rotation.x = -Math.PI / 2; o.renderOrder = -1; return o;
  }

  async set(kind) {
    const job = ++this.job; let room = null;
    if (kind !== 'light') { room = await this.room(kind); if (job !== this.job || !this.pm) return false; }
    if (this.now) this.scene.remove(this.now.root);
    if (this.dark) this.dark.visible = false;
    this.kind = kind; this.now = room; const u = this.u, old = this.envs ||= {};       // render targets: their textures light the scene
    if (!room) {
      u.uBoxMin.value.setScalar(1e3); u.uBoxMax.value.setScalar(1e3 + 1);       // no walls: reflections as from afar
      this.scene.environment = (old.light ||= this.studio()).texture; this.scene.background = new THREE.Color(0x000000); this.scene.environmentIntensity = 1;
      if (!this.dark) { this.dark = this.disc(); this.scene.add(this.dark); } this.dark.visible = true; u.uMirrorOn.value = 0;
    } else {
      const b = room.R.box; u.uBoxMin.value.fromArray(b[0]); u.uBoxMax.value.fromArray(b[1]);
      this.scene.add(room.root); for (const l of Object.values(room.groups)) l.forEach((o) => { o.visible = true; });
      if (!old[kind]) { this.lampsAs(room, 'full'); this.envTex = null; const a = this.probe(room.root, 128); this.envTex = a.texture; old[kind] = this.probe(room.root, room.R.probe); this.envTex = null; a.dispose(); }   // twice: steel shows a lit room
      this.scene.environment = old[kind].texture; this.scene.environmentIntensity = room.R.env; this.scene.background = new THREE.Color(0x030304);
    }
    if (this.size) this.place(...this.at, this.size);
    for (const k of [...this.rooms.keys()]) if (k !== kind) this.drop(k);        // one room in memory at a time
    if (!room?.R.mirror) { this.mrt?.dispose(); this.mrt = null; u.uMirror.value = null; }
    if (!room?.R.bloom) { this.glow?.dispose(); this.glow = null; }
    this.onChange(); return true;
  }
  drop(kind) {
    const room = this.rooms.get(kind), all = new Set(); if (!room) return;
    room.root.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const m of [].concat(o.material)) { all.add(m); for (const v of Object.values(m)) if (v?.isTexture) all.add(v); } } });
    all.forEach((x) => x.dispose()); this.rooms.delete(kind); this.envs?.[kind]?.dispose(); if (this.envs) delete this.envs[kind];
  }
  dispose() {
    this.job++; this.now = null; for (const k of [...this.rooms.keys()]) this.drop(k);
    Object.values(this.envs || {}).forEach((t) => t.dispose()); this.dark?.geometry.dispose(); this.dark?.material.dispose();
    this.shadowRT?.dispose(); this.mrt?.dispose(); this.glow?.dispose(); this.pm?.dispose(); this.pm = null; this.car = null;
  }

  // lamps as they are ('full', for the reflections), as the floor shows them, or as the eye sees them
  lampsAs(room, how) {
    for (const { m, full, top, map } of room.lamps) { const max = how === 'full' ? Infinity : how === 'floor' ? LIGHT.floor : map ? LIGHT.picture : LIGHT.lamp; m.color.copy(full).multiplyScalar(Math.min(1, max / top)); }
  }

  // walls between the camera and the car are left out, as in Save Garage's own rooms
  cull(cam) {
    if (!this.now) return; const { groups, R } = this.now, at = this.u.uPlace.value, p = cam.position.clone().sub(at).divideScalar(at.w), [x, z] = R.half, m = 0.25;
    const hide = { wR: p.x > x - m, wL: p.x < -x + m, wB: p.z > z - m, wF: p.z < -z + m, ceil: p.y > R.ceil };   // Blender -y is three +z
    for (const g in groups) { const v = !hide[g]; groups[g].forEach((o) => { o.visible = v; }); }
  }

  mirror(cam, w, h) {
    const room = this.now; if (!room?.R.mirror) { this.u.uMirrorOn.value = 0; return; }
    const r = this.renderer, k = Math.min(.6, Math.sqrt(1.4e6 / (w * h))), W = Math.max(2, Math.round(w * k)), H = Math.max(2, Math.round(h * k)), y0 = this.u.uPlace.value.y;
    if (!this.mrt || this.mrt.width !== W || this.mrt.height !== H) { this.mrt?.dispose(); this.mrt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 2, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.u.uMirror.value = this.mrt.texture; this.u.uMirrorSize.value.set(W, H); }
    const v = this.vcam ||= new THREE.PerspectiveCamera(); v.copy(cam, false); v.position.set(cam.position.x, 2 * y0 - cam.position.y, cam.position.z);
    const d = new THREE.Vector3(); cam.getWorldDirection(d); d.y *= -1; v.up.set(0, 1, 0); v.lookAt(d.add(v.position)); v.updateMatrixWorld(); v.matrixWorldInverse.copy(v.matrixWorld).invert(); v.projectionMatrix.copy(cam.projectionMatrix);
    // the picture is flipped top to bottom by the mirror; sample it through the mirrored camera itself
    this.u.uMirrorM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    const pl = new THREE.Plane(new THREE.Vector3(0, 1, 0), -y0).applyMatrix4(v.matrixWorldInverse), c = new THREE.Vector4(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant), e = v.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(c.x) + e[8]) / e[0], (Math.sign(c.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]);
    c.multiplyScalar(2 / c.dot(q)); e[2] = c.x; e[6] = c.y; e[10] = c.z + 1; e[14] = c.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    const fl = room.groups.floor, old = r.getRenderTarget(); const top = room.groups.ceil || [], tv = top[0]?.visible; top.forEach((o) => { o.visible = true; }); fl.forEach((o) => { o.visible = false; }); this.u.uMirrorOn.value = 0; r.setRenderTarget(this.mrt); r.clear(); r.render(this.scene, v); r.setRenderTarget(old); fl.forEach((o) => { o.visible = true; }); top.forEach((o) => { o.visible = tv; }); this.u.uMirrorOn.value = 1;
  }

  // before a picture. The workshop is drawn here, through a float buffer so that its lamps can glow: -> what it cost;
  // the others are left to the viewer: -> null
  render(cam, most = 4.2e6) {
    const r = this.renderer, room = this.now; this.cull(cam);
    if (!room?.R.bloom) { if (room) this.lampsAs(room, 'eye'); return null; }
    const s = r.getDrawingBufferSize(new THREE.Vector2()), k = Math.min(1, Math.sqrt(most / (s.x * s.y))), auto = r.info.autoReset;
    r.info.autoReset = false; r.info.reset();
    try {
      this.lampsAs(room, 'floor'); this.mirror(cam, s.x, s.y); this.lampsAs(room, 'eye');
      const g = this.glow ||= new Glow(r); g.out.uniforms.k.value = LIGHT.glow; g.render(this.scene, cam, Math.round(s.x * k), Math.round(s.y * k));
      return { calls: r.info.render.calls, triangles: r.info.render.triangles };
    } finally { r.info.autoReset = auto; r.setRenderTarget(null); }          // the screen again, also after an error
  }
}

class Glow {
  constructor(r) {
    this.r = r; this.cam = new THREE.Camera(); this.sc = new THREE.Scene(); this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.sc.add(this.q);
    const vs = 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }', mk = (fs, u, o = {}) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: 'varying vec2 v; uniform sampler2D t; uniform vec2 p;' + fs, uniforms: { t: { value: null }, p: { value: new THREE.Vector2() }, ...u }, depthTest: false, depthWrite: false, ...o });
    this.down = mk('uniform float f; void main(){ vec3 c = vec3(0.0); for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) { vec3 s = min(texture2D(t, v + vec2(x, y) * p).rgb, vec3(8.0)); if (f > .5) { float l = max(s.r, max(s.g, s.b)); s *= smoothstep(0.95, 1.6, l); } c += s * (x == 0 ? 2.0 : 1.0) * (y == 0 ? 2.0 : 1.0); } gl_FragColor = vec4(c / 16.0, 1.0); }', { f: { value: 0 } });
    this.up = mk('void main(){ vec3 c = vec3(0.0); for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) c += texture2D(t, v + vec2(x, y) * p).rgb * (x == 0 ? 2.0 : 1.0) * (y == 0 ? 2.0 : 1.0); gl_FragColor = vec4(c / 16.0, 1.0); }', {}, { blending: THREE.AdditiveBlending, transparent: true });
    this.out = mk(`uniform sampler2D b; uniform float k; void main(){ vec3 c = texture2D(t, v).rgb + texture2D(b, v).rgb * k; vec2 q = v - .5; c *= 1.0 - dot(q, q) * .42; gl_FragColor = vec4(c, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      gl_FragColor.rgb += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - .5) / 255.0; }`, { b: { value: null }, k: { value: .085 } }, { blending: THREE.NoBlending });
  }
  dispose() { this.a?.dispose(); this.m?.forEach((x) => x.dispose()); for (const m of [this.down, this.up, this.out]) m.dispose(); this.q.geometry.dispose(); }
  size(w, h) {
    if (this.w === w && this.h === h) return; this.w = w; this.h = h; this.a?.dispose(); this.m?.forEach((x) => x.dispose()); const o = { type: THREE.HalfFloatType, depthBuffer: false };
    this.a = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, samples: 4 }); this.m = []; for (let i = 0, x = w, y = h; i < 6; i++) { x = Math.max(2, x >> 1); y = Math.max(2, y >> 1); this.m.push(new THREE.WebGLRenderTarget(x, y, o)); }
  }
  pass(mat, src, dst) { mat.uniforms.t.value = src.texture; mat.uniforms.p.value.set(1 / src.width, 1 / src.height); this.q.material = mat; this.r.setRenderTarget(dst); const ac = this.r.autoClear; this.r.autoClear = false; this.r.render(this.sc, this.cam); this.r.autoClear = ac; }
  render(scene, cam, w, h) {
    this.size(w, h); const r = this.r; r.setRenderTarget(this.a); r.clear(); r.render(scene, cam);
    this.m.forEach((d, i) => { this.down.uniforms.f.value = i === 0 ? 1 : 0; this.pass(this.down, i ? this.m[i - 1] : this.a, d); });
    for (let i = this.m.length - 1; i > 0; i--) this.pass(this.up, this.m[i], this.m[i - 1]);
    this.out.uniforms.b.value = this.m[0].texture; this.pass(this.out, this.a, null);
  }
}
