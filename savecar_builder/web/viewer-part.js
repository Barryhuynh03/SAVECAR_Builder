// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: one part by itself, or a whole car, in a small 3D window, so its shape can be seen before it is picked.
// Drawn by Save Garage's own viewer, like the car. The window is made once and kept.
import * as THREE from 'three';
import {buildSpec, partSpec} from './hqspec.js';

export class PartView {
  // data: model -> promise of its makeCar() data
  constructor(host, Showroom, data) { this.host = host; this.Showroom = Showroom; this.data = data; this.view = null; this.seq = 0; this.ctl = null; this.key = ''; }

  // one at a time: a slower earlier load must not land in the window after the newer one
  show(part) {
    const seq = ++this.seq;
    this.ctl?.abort();
    return this.queue = (this.queue || Promise.resolve()).catch(() => {}).then(() => seq === this.seq ? this.load(part, seq) : 'old');
  }
  async load({model, cat, word}, seq) {
    const old = () => seq !== this.seq, key = `${model}:${word}`;
    if (key === this.key) return 'shown';
    this.key = '';
    const ctl = this.ctl = new AbortController();
    let s;
    try {
      const d = await this.data(model);
      s = word ? partSpec(d, parseInt(cat, 16) >>> 0, parseInt(word, 16) >>> 0) : d.files.has(model + '.glb') ? {car: buildSpec(d, []), pieces: []} : {lack: true};
    } catch { s = {lack: true}; }
    if (old()) return 'old';
    this.host.style.background = s?.swatch || '';
    if (!s?.pieces) { this.key = ''; this.hide(); return s?.swatch ? 'colour' : s?.lack ? 'lack' : 'none'; }
    // rims and tyres: one of the wheels, seen straight from outside and standing still
    const wheel = !s.car && s.pieces.every(p => /^(rim|tyre)_/.test(p.asset || ''));
    if (wheel && s.pieces.length > 1) s = {...s, pieces: [s.pieces.find(p => p.mount === 'wheel_lf') || s.pieces[0]]};
    const v = this.viewer(), one = s.pieces.length === 1;
    v.partSmall = !s.car;
    try {
      const load = (body, pieces) => v.loadHQ({body, pieces, look: s.look}, {signal: ctl.signal});
      if (s.car) await v.loadHQ(s.car, {signal: ctl.signal});
      else if (one) await load(s.pieces[0].src, []);
      else {
        // several pieces (a pipe on each side): on the car they were made for, which is then hidden, so they stand where they belong
        try { await load({url: `mm-hq/${model}.glb`}, s.pieces.map((p, i) => ({...p, from: model, grp: String(i)}))); v.mmSolo(true); }
        catch (e) { if (e?.name === 'AbortError') throw e; await load(s.pieces[0].src, []); }
      }
      if (old()) return 'old';
      if (one) { v.vehicle.root.children[0].userData.mmAsset = s.pieces[0].asset; v.mmRelook(s.look); }
      this.host.querySelectorAll('canvas').forEach(c => { c.style.visibility = ''; });
      this.key = key;
      if (wheel) v.setSpin(false);
      v.frame(wheel ? outward(v) : null);
      return 'shown';
    } catch (e) {
      if (old() || e?.name === 'AbortError') return 'old';
      this.key = ''; this.hide();
      return 'lack';
    }
  }
  hide() { this.host.querySelectorAll('canvas').forEach(c => { c.style.visibility = 'hidden'; }); }
  close() { this.seq++; this.ctl?.abort(); this.view?.setSpin(false); this.key = ''; }

  viewer() {
    if (!this.view) {
      const v = this.view = new this.Showroom(this.host, {quality: 'simple', backdrop: null, backdropButton: false});
      v.frame = face => frameShown(v, face);
      this.host.addEventListener('sg-3d-lost', () => { this.view?.dispose(); this.view = null; this.key = ''; });
    }
    this.view.setSpin(!matchMedia('(prefers-reduced-motion:reduce)').matches);
    return this.view;
  }
}

// which way the outer side of a wheel faces: along the x axis of its own bone, as Save Garage's viewer turns it
// (viewer3d.js mmFitRims), else along that of the model
function outward(v) {
  const root = v.vehicle.root.children[0] || v.vehicle.root;
  root.updateWorldMatrix(true, true);
  let link = null;
  root.traverse(o => { if (!link && o.userData?.hash === '92d5b7f1' && o.userData?.bone_index === 0) link = o; });
  return new THREE.Vector3().setFromMatrixColumn((link || root).matrixWorld, 0).normalize();
}

// the camera on what is visible only: the hidden car around a part must not widen the picture
function frameShown(v, face = null) {
  const box = new THREE.Box3(), one = new THREE.Box3();
  v.root.updateMatrixWorld(true);
  v.root.traverseVisible(o => { if (o.isSkinnedMesh) o.skeleton.update(); if (o.isMesh && o.geometry) { one.makeEmpty(); one.expandByObject(o, true); box.union(one); } });
  if (box.isEmpty()) return;
  const c = box.getCenter(new THREE.Vector3()), r = Math.max(box.getSize(new THREE.Vector3()).length() / 2, 0.03);
  const f = THREE.MathUtils.degToRad(v.camera.fov), size = box.getSize(new THREE.Vector3());
  // seen from the front a wheel fills the window by its height; its depth only moves the camera back
  const dist = face ? size.y / 2 / Math.tan(Math.min(f, f * v.camera.aspect) / 2) * 1.12 + (Math.abs(face.x) * size.x + Math.abs(face.z) * size.z) / 2
    : r / Math.sin(Math.min(f, f * v.camera.aspect) / 2) * 0.92;
  v.controls.target.copy(c);
  v.controls.minDistance = dist * 0.2; v.controls.maxDistance = dist * 3;
  v.camera.near = Math.max(dist / 200, 0.002); v.camera.far = dist * 20; v.camera.updateProjectionMatrix();
  v.camera.position.copy(c).addScaledVector(face || new THREE.Vector3(-0.62, 0.42, -1).normalize(), dist);
  v.controls.update();
  v.home = {target: c.clone(), position: v.camera.position.clone()};
  if (v.floor) v.floor.visible = false;
  v.render();
}
