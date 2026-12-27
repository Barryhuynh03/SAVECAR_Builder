// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: the 3D view of high-quality (mm-hq) cars, drawn by Save Garage's own viewer (ui/viewer3d.js loadHQ).
// This file only decides what is asked of it and when: one load at a time, and always the last thing asked for.
import * as THREE from 'three';
import {Backdrops} from './backdrops.js';
import {Flight} from './viewer-fly.js';
import {CarLook} from './carlook.js';
import {RimLook} from './rimlook.js';
import {MatLook} from './matlook.js';
import {Motion} from './viewer-motion.js';
import {Still} from './still.js';
import {makeCar, buildSpec, buildKey, panelCat, seated, LAYER} from './hqspec.js';

const VIEWS = {front34: [-0.62, 0.28, -1], side: [-1, 0.16, 0], rear34: [0.62, 0.28, 1], top: [0, 1, -0.001]};
const getJson = async (url, optional = false) => {
  const r = await fetch(url);
  if (r.ok) return r.json();
  if (optional && r.status === 404) return null;
  throw new Error(`${url}: HTTP ${r.status}`);
};

const under = (o, re) => { for (let q = o; q; q = q.parent) if (re.test(q.name || '')) return true; return false; };
const hasGL = () => { try { return !!document.createElement('canvas').getContext('webgl2'); } catch (e) { return false; } };

// The glow of neon under a car adds light, and opacity with it. Save Garage has a room behind the car; this page's canvas is
// see-through, and the glow's whole sheet came out as a black floor. Here it adds light only.
function seeThroughNeon(v) {
  const pool = v.mmNeonPool;
  if (typeof pool !== 'function') return;
  v.mmNeonPool = (...a) => {
    const mesh = pool.apply(v, a), m = mesh?.material;
    if (m) Object.assign(m, {blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
      blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, needsUpdate: true});
    return mesh;
  };
}

export class HQView {
  // Showroom: the class of Save Garage's viewer. on: {status(text, details), state(state, extra), paint(hex), spin(on)}
  constructor(host, Showroom, on) {
    this.host = host; this.Showroom = Showroom; this.on = on;
    this.viewer = null; this.quality = on.quality?.() || 'web'; this.back = null;
    this.want = null;            // {model, picks}: what the page asked for last
    this.shown = null;           // {model, key}: what is on screen, null when it has to be made anew
    this.stage = '';             // the model that is on screen
    this.paint = null; this.spinning = false;
    this.version = 0; this.running = null; this.ctl = null;
    this.shared = null; this.cars = new Map();
    this.plain = false;          // no backdrops: this viewer or three.js is one they don't fit
    host.addEventListener('sg-spin', e => { this.spinning = !!e.detail; this.on.spin(this.spinning); });
    host.addEventListener('sg-3d-lost', () => this.lost());
  }

  // ---- what the page asks
  load(model, picks) { this.want = {model, picks}; return this.request(); }
  apply(picks) { if (!this.want) return null; this.want = {...this.want, picks}; return this.request(); }
  setPaint(paint) { this.paint = paint; return this.want ? this.request() : null; }
  sourcesChanged() { this.shared = null; this.cars.clear(); if (this.shown) this.shown.key = ''; }
  close() { this.want = null; this.version++; this.ctl?.abort(); }

  request() {
    this.version++;
    this.ctl?.abort();
    return this.running ||= this.run().finally(() => { this.running = null; });
  }
  async run() {
    let ok = false, retries = 0;
    while (this.want) {
      const v = this.version, ctl = this.ctl = new AbortController();
      try { ok = await this.draw(this.want, ctl.signal, () => v === this.version); if (ok) { this.host.style.visibility = ''; this.behind(); } }
      catch (e) {
        ok = false;
        if (v === this.version) {
          // a file two loads share stops with the first of them: asked again
          if (e?.name === 'AbortError' && retries++ < 3) { await new Promise(r => setTimeout(r, 20)); continue; }
          console.error(e);
          this.shown = null;
          if (this.stage !== this.want.model) this.host.style.visibility = 'hidden';      // the car before, not this one
          const message = e?.noGL ? 'Không mở được 3D. Hãy bật WebGL (tăng tốc phần cứng) trong trình duyệt.' : String(e?.message || e);
          this.on.status(e?.noGL ? message : `Lỗi đọc 3D ${this.want.model}: ${message}`);
          this.on.state('error', {model: this.want.model, message, noFile: !!e?.noGL});
        }
      }
      if (v === this.version) return ok;
      retries = 0;
    }
    return false;
  }

  async draw({model, picks}, signal, current) {
    const same = this.shown?.model === model;
    if (!same) { this.flight?.forget(); this.on.status(`Đang tải ${model}...`); this.on.state('loading', {model}); }
    const data = await this.data(model), donors = {};
    // the cars that lend a part; one whose files are not here only means that its part is not drawn
    await Promise.all([...new Set((picks || []).map(p => p.from).filter(Boolean))].map(async m => { donors[m] = await this.data(m).catch(() => null); }));
    if (!current()) return false;
    const spec = buildSpec(data, picks, this.paint, donors), key = buildKey(spec);
    const view = this.view();
    if (same && this.shown.key === key) view.mmRelook(spec.look);
    else {
      if (same) this.on.status(`${model} · Đang gắn ${spec.pieces.length} chi tiết 3D...`);
      await view.loadHQ(spec, {signal, keepView: same});
      this.shown = {model, key}; this.stage = model;
      if (!current()) return false;
      this.failed = this.lostPieces(spec);
      this.strays = this.findStrays();
    }
    this.now = {spec, data}; this.surface(); this.motion.attach(spec);
    this.on.paint('#' + spec.look.colours[LAYER.P]);
    this.report(model, spec);
    this.on.state('ready', {model, format: 'mm-hq', strays: this.strays || [], why: seated(data, spec, this.places(spec.look))});
    return true;
  }
  // the surface of what is on show: shade, gloss and small painted pieces; never the picked colours
  surface() { const v = this.viewer, root = v?.vehicle?.root; if (root) { this.rims.fit(root, v.renderer); this.body.fit(root, v.renderer, v.quality === 'simple'); if (v.quality !== 'simple') this.mats.fit(root); } }
  // the places of the car that take a colour: the zones that its visible shapes have (_color_24, as mmApplyLook reads it), by their names
  places(look) {
    const here = new Set(), root = this.viewer.vehicle.root;
    root.traverseVisible(o => {
      if (!o.isMesh) return;
      for (const r of Object.keys(o.userData.mmRimRegions || {})) here.add(r);
      const z = o.geometry?.getAttribute('_color_24'); if (!z) return;
      let asset = null; for (let p = o; p && !asset; p = p.parent) asset = p.userData.mmAsset || null;
      const has = o.userData.zonesHere ||= (() => { const s = new Set(); for (let i = 0; i < z.count; i++) s.add(Math.round((z.itemSize === 4 ? z.getW(i) : z.getZ(i)) * 255)); return s; })();
      const own = new Set();
      for (const [r, zs] of Object.entries(look.partZones[asset] || {})) for (const n of zs) { own.add(n); if (has.has(n)) here.add(r); }
      for (const n of has) if (!own.has(n)) { if (look.zones[n]) here.add(look.zones[n]); else if (o.name.split('@')[1] === 'roof') here.add('roof'); }
    });
    return here;
  }
  // the viewer leaves out a piece whose file it can't read: counted here from what hangs on the car
  lostPieces(spec) {
    const n = new Map();
    this.drawn = 0;              // a piece listed on a bone this car lacks is loaded but not on show: not counted
    this.viewer.vehicle.root.traverse(o => { const a = o.userData.mmAsset; if (a) { n.set(a, (n.get(a) || 0) + 1); if (o.visible) this.drawn++; } });
    const out = new Set();
    for (const p of spec.pieces) { const k = n.get(p.asset) || 0; if (k) n.set(p.asset, k - 1); else out.add(p.asset + '.glb'); }
    return [...out];
  }
  // parts that hang clear of the car, as the game would draw them: [{from, word, asset}]. The game puts a part on the
  // bone of its name with no offset, so one made for a car with that bone elsewhere lands beside this one
  findStrays() {
    const root = this.viewer.vehicle.root, body = root.children.find(o => o.userData.sgRole === 'body'), w = {};
    if (!body) return [];
    root.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(body.matrixWorld).invert();
    for (const k of ['lf', 'rf', 'lr', 'rr']) { const o = body.getObjectByName('wheel_' + k); if (o) w[k] = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld).applyMatrix4(inv); }
    if (!w.lf || !w.rf || !w.lr || !w.rr) return [];
    const mid = (w.lf.x + w.rf.x + w.lr.x + w.rr.x) / 4, half = Math.max(Math.abs(w.lf.x - w.rf.x), Math.abs(w.lr.x - w.rr.x)) / 2;
    const z = [w.lf.z, w.lr.z], lo = Math.min(...z), hi = Math.max(...z), ground = w.lf.y, out = new Map();
    const box = new THREE.Box3(), c = new THREE.Vector3();
    root.traverseVisible(o => {
      if (!o.userData.mmAsset || o.userData.mmRim || o.userData.sgRole !== 'part') return;
      o.traverse(x => { if (x.isSkinnedMesh) x.skeleton.update(); });
      if (box.setFromObject(o).isEmpty()) return;
      box.applyMatrix4(inv).getCenter(c);
      if (Math.abs(c.x - mid) < half + 0.3 && c.z > lo - 2.2 && c.z < hi + 2.2 && c.y > ground - 0.8 && c.y < ground + 2.6) return;
      const [from, word] = (o.userData.mmHq?.grp || '').split(':'), key = word || o.userData.mmAsset;
      out.set(key, {from: from || '', word: word ? (+word >>> 0).toString(16).padStart(8, '0') : '', asset: o.userData.mmAsset});
    });
    return [...out.values()];
  }
  // ---- for a click on the car (viewer-pick.js)
  scene() { const v = this.viewer; return v?.vehicle ? {root: v.vehicle.root, scene: v.scene, camera: v.camera, canvas: v.renderer.domElement, render: () => v.render(), moving: this.spinning || !!this.flight?.moving || !!this.motion?.moving} : null; }
  // the part of the build that a node of the scene stands for: {cat, word, from}, words as the page has them
  partOf(p) {
    const {spec, data} = this.now || {}, hex = n => n == null ? '' : (Number(n) >>> 0).toString(16).padStart(8, '0');
    if (!spec) return {};
    if (p.lent) { const [from, w] = p.lent.split(':'); return {from, cat: '', word: hex(w)}; }
    const rim = p.key === 'stock_rim' ? spec.rims.f : p.corner ? spec.rims[p.corner[1]] : null;
    const o = rim || spec.owners[p.asset];
    if (o) return {cat: hex(o.cat), word: hex(o.word)};
    const c = p.asset ? null : panelCat(data, p.key === 'stock_tyre' ? 'wheel_lf_stock_tyre' : p.key);
    return c == null ? {} : {cat: hex(c), word: hex(spec.on.get(c)), panel: true};
  }
  report(model, spec) {
    const missing = [...new Set([...spec.missing, ...(this.failed || [])])];
    let text = `${model} · ${this.drawn} phụ tùng 3D`;
    if (missing.length) text += ` · Thiếu ${missing.length} chi tiết 3D`;
    if (spec.unknown.length) text += ` · ${spec.unknown.length} món chưa xem được 3D`;
    this.on.status(text, [...missing.map(f => 'Thiếu file: ' + f), ...spec.unknown.map(n => 'Chưa có hình 3D: ' + n)]);
  }

  // ---- data, read once per car until the 3D sources change
  data(model) {
    if (!this.cars.has(model)) {
      const p = this.readCar(model);
      this.cars.set(model, p);
      p.catch(() => { if (this.cars.get(model) === p) this.cars.delete(model); });
      if (this.cars.size > 16) this.cars.delete(this.cars.keys().next().value);
    }
    return this.cars.get(model);
  }
  async readCar(model) {
    const shared = this.shared ||= Promise.all([getJson('/api/3d/index'), getJson('/mm-hq/game.json', true).catch(e => { console.warn(e); return null; })]);
    shared.catch(() => { if (this.shared === shared) this.shared = null; });
    const [[index, game], opts, parts] = await Promise.all([shared, getJson(`/mm-hq/${model}.opts.json`, true), getJson(`/mm-hq/${model}_parts.opts.json`, true)]);
    return makeCar({asset: model, opts, parts, index, game});
  }

  // ---- the viewer
  view() {
    if (this.viewer) return this.viewer;
    let v;
    try { v = this.viewer = new this.Showroom(this.host, {quality: this.quality, backdrop: null, backdropButton: false}); }
    catch (e) { e.noGL = !hasGL(); throw e; }
    seeThroughNeon(v);
    v.setSpin(this.spinning);
    this.flight = new Flight(v);
    this.body = new CarLook(() => v.render()); this.rims = new RimLook(); this.mats = new MatLook(() => v.render());
    this.motion = new Motion(v, this.flight, () => this.back); this.motion.held = this.motion.steer = this.on.steer?.() || 0;
    if (this.plain) return v;
    this.back = new Backdrops(v.renderer, v.scene, {onChange: () => this.viewer?.render()});
    v.drawHook = (r, scene, camera) => { this.still?.stop(); const done = this.drawBehind(camera); if (done) this.still?.kick(); return done; };
    this.still = new Still(v, (camera, target) => this.back.render(camera, this.most, target));
    // a shader that doesn't compile leaves its part of the car out of the picture
    v.renderer.debug.onShaderError = (gl, program, vs, fs) => this.noBackdrops([gl.getProgramInfoLog(program), gl.getShaderInfoLog(vs), gl.getShaderInfoLog(fs)].join('\n').trim());
    this.setBackdrop();
    return v;
  }
  // they don't work with this version of the viewer: the car is shown as Save Garage shows it
  noBackdrops(why) {
    if (this.plain) return;
    this.plain = true;
    console.warn('3D backdrops are off:', why);
    setTimeout(() => { this.dispose(); if (this.want) this.request(); });         // not in the middle of a frame
  }

  // ---- what stands behind the car: 'light' (black), 'medium' (garage) or 'high' (workshop), see backdrops.js
  setBackdrop() {
    const back = this.back, kind = this.on.backdrop?.() || 'light';
    if (!back || back.asked === kind) return;
    back.asked = kind;
    back.set(kind).catch(e => {                       // a room that can't be read: the black one needs no file
      console.warn('3D backdrop:', e);
      if (back === this.back && back.asked === kind && kind !== 'light') return back.set('light');
    }).then(() => { if (back === this.back) this.behind(); }).catch(e => console.warn('3D backdrop:', e));
  }
  // the car is on show, or changed: the room goes under it. The viewer's own contact shadow has its place and size
  // where the tyres stand. The viewer takes the lowest point of all there is, hidden pieces and those hanging clear of the car too: the floor lay
  // under it, and the car floated
  ground() {
    const car = this.viewer?.vehicle?.root, p = new THREE.Vector3(); let y = Infinity;
    if (!car) return 0;
    car.updateMatrixWorld(true);
    const low = tyres => car.traverseVisible(o => {
      if (!o.isMesh || !o.geometry?.attributes.position || !under(o, /^wheel_[lr][fmr]/) || tyres && !/tyre|tire|tread|sidewall/i.test(o.name + ' ' + [].concat(o.material)[0].name)) return;
      for (let i = 0, n = o.geometry.attributes.position.count; i < n; i++) { const h = o.getVertexPosition(i, p).applyMatrix4(o.matrixWorld).y; if (h < y) y = h; }
    });
    low(true); if (y === Infinity) low(false);
    return y;
  }
  behind() {
    const v = this.viewer, back = this.back, car = v?.vehicle?.root, blob = v?.floor?.children[0];
    const own = blob && this.ground(), off = Number.isFinite(own) && car ? own - (blob.position.y - 0.004) : 0;
    if (Math.abs(off) > 0.004) for (const o of v.floor.children) o.position.y += off;
    if (!car || !back?.kind) return;
    if (!blob?.geometry?.parameters?.width) return this.noBackdrops('no contact shadow');
    const {width, height} = blob.geometry.parameters, y = blob.position.y - 0.004;
    back.setCar(car);
    back.place(blob.position.x, y, blob.position.z, {x: width / 1.5, z: height / 1.25, y: (v.home ? v.home.target.y - y : 0.7) * 2});
    v.render();
  }
  get most() { return this.viewer.quality === 'hd' ? 6e6 : 2.1e6; }      // pixels the workshop is drawn with
  drawBehind(camera) {
    const v = this.viewer, back = this.back;
    if (!v || !back) return null;
    try {
      const car = v.vehicle?.root;
      if (car && back.car !== car) back.setCar(car);                                            // before its first picture, or every material is compiled twice
      if (!back.kind) return null;
      v.lights.visible = false;                                                                // the room lights the car
      for (const o of v.floor.children) o.visible = !!o.material.uniforms?.uSeg;                // of the viewer's floor only the glow of neon stays
      v.controls.maxPolarAngle = Math.PI / 2;                                                  // not from under the floor
      return back.render(camera, this.most);
    } catch (e) { this.noBackdrops(e); return null; }
  }
  // 'simple', 'web' or 'hd', as Save Garage's viewer has them; the smoothing is set as a view is made, so it is made anew
  setQuality(q) {
    if (q === this.quality) return;
    this.quality = q;
    if (!this.viewer) return;
    this.dispose();
    if (this.want) this.request();
  }
  // the graphics memory ran out: once more, one setting lighter
  lost() {
    const again = this.quality !== 'simple' && this.want;
    this.quality = this.quality === 'hd' ? 'web' : 'simple';
    this.on.lowered?.(this.quality);
    this.dispose();
    if (again) this.request(); else this.on.status('Trình duyệt hết bộ nhớ đồ họa. Hãy tải lại trang.');
  }
  dispose() { this.ctl?.abort(); this.still?.dispose(); this.still = null; this.motion?.dispose(); this.motion = null; for (const x of [this.rims, this.body, this.mats]) x?.dispose(); this.rims = this.body = this.mats = null; this.flight?.stop(); this.flight = null; this.back?.dispose(); this.back = null; this.viewer?.dispose(); this.viewer = null; this.shown = null; this.stage = ''; }
  setSpin(on) { this.spinning = !!on; this.viewer?.setSpin(this.spinning); }
  setCamera(name) {
    const v = this.viewer, d = VIEWS[name];
    if (!v?.home || !d) return;
    const len = v.home.position.distanceTo(v.home.target), k = len / Math.hypot(...d);
    this.flight.before = null;
    this.flight.to(v.home.target.clone(), v.home.target.clone().add({x: d[0] * k, y: d[1] * k, z: d[2] * k}));
  }
  // to a place of viewer-fly.js; a turning car stands still for it
  goTo(place) {
    if (!place) return false;
    if (this.spinning) { this.setSpin(false); this.on.spin(false); }
    this.flight.visit(place);
    return true;
  }
  // what is on screen now, as a canvas of its own. Drawn and copied in one go: the browser empties the drawing after each frame
  shot() {
    const v = this.viewer, c = v?.renderer?.domElement; if (!v?.vehicle || !c?.width) return null;
    const o = document.createElement('canvas'); o.width = c.width; o.height = c.height;
    v.draw(); o.getContext('2d').drawImage(c, 0, 0);
    return o;
  }
}
