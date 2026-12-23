// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: a click on the car in the 3D view. Finds the part under the pointer, draws a box around it and can hide it.
// Hiding is for looking only; what is in the build is the page's business.
import * as THREE from 'three';

// a node of the car that is a part by itself: {key, asset?, corner?, own?, bone?, mesh?}
//   asset: a piece hung on the car; mesh/bone: a panel of the car's own body ("<mesh>@<bone>" in the files)
function partOf(o, root) {
  let panel = null;
  for (let p = o; p && p !== root; p = p.parent) {
    const u = p.userData;
    if (u.mmAsset) return {asset: u.mmAsset, corner: u.mmRim || '', rim: u.mmRimWord, lent: u.mmHq?.grp || ''};
    const wheel = /^wheel_[lr][fr]_stock_(rim|tyre)$/.exec(p.name);
    if (wheel) return {key: 'stock_' + wheel[1], bone: wheel[1]};
    if (p.name.includes('@')) panel = p;                 // the outermost: a mesh of several materials is a group of meshes
  }
  if (panel) { const [mesh, bone] = panel.name.split('@'); return {key: panel.name, mesh, bone}; }
  let n = o;
  while (n.parent && n.parent !== root && !n.name) n = n.parent;
  return {key: n.name || n.uuid, bone: n.name || ''};
}

export class Picker {
  // canvasHost: where the clicks land. car(): {root, scene, camera, canvas, render} or null. facts(part): what the data says of a part
  constructor(canvasHost, car, facts, on) {
    this.car = car; this.facts = facts; this.on = on;
    this.hidden = new Map();         // key -> name, until another car is opened
    let down = null;
    canvasHost.addEventListener('pointerdown', e => { down = e.button === 0 && e.isPrimary ? {x: e.clientX, y: e.clientY} : null; if (!down) this.clear(); }, true);
    canvasHost.addEventListener('pointerup', e => {
      const still = down && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5; down = null;
      if (still) this.click(e.clientX, e.clientY); else this.clear();       // a drag turns the car and picks nothing
    }, true);
  }
  id(o, root) { const p = partOf(o, root), f = this.facts(p); return {...p, ...f, key: f.word ? `${f.cat}:${f.word}:${f.from || ''}` : p.key || p.asset}; }

  click(x, y) {
    const c = this.car(), hit = c && this.under(c, x, y);
    this.clear(false);
    if (!hit) { this.on(null); return; }
    const part = this.id(hit, c.root);
    this.mark(c, part.key);
    this.on({...part, x, y});
  }
  under({root, camera, canvas}, x, y) {
    const r = canvas.getBoundingClientRect(), ray = new THREE.Raycaster(), box = new THREE.Box3(), at = new THREE.Vector3(), near = [];
    if (!r.width || !r.height) return null;
    ray.setFromCamera(new THREE.Vector2((x - r.left) / r.width * 2 - 1, 1 - (y - r.top) / r.height * 2), camera);
    root.updateMatrixWorld(true);
    // shown meshes only, nearest box first: testing every triangle of a car takes seconds
    root.traverseVisible(o => {
      if (!o.isMesh || !o.geometry) return;
      if (o.isSkinnedMesh) { o.skeleton.update(); o.computeBoundingBox(); }
      else if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
      box.copy(o.isSkinnedMesh ? o.boundingBox : o.geometry.boundingBox).applyMatrix4(o.matrixWorld);
      const p = box.containsPoint(ray.ray.origin) ? ray.ray.origin : ray.ray.intersectBox(box, at);
      if (p) near.push({o, d: p.distanceTo(ray.ray.origin)});
    });
    let best = null;
    for (const {o, d} of near.sort((a, b) => a.d - b.d)) {
      if (best && d > best.distance) break;
      const h = ray.intersectObject(o, false)[0];
      if (h && (!best || h.distance < best.distance)) best = h;
    }
    return best?.object || null;
  }
  each(root, key, fn) { const list = []; root.traverse(o => { if (o.isMesh && this.id(o, root).key === key) list.push(o); }); list.forEach(fn); }

  mark(c, key) {
    const box = new THREE.Box3(), one = new THREE.Box3();
    this.each(c.root, key, o => { if (o.isSkinnedMesh) o.computeBoundingBox(); if (!one.setFromObject(o).isEmpty()) box.union(one); });
    if (box.isEmpty()) return;
    this.box = new THREE.Box3Helper(box.expandByScalar(0.01), 0xffb020);
    this.box.material.depthTest = false; this.box.renderOrder = 999;
    this.scene = c.scene; c.scene.add(this.box); c.render();
  }
  clear(tell = true) {
    if (this.box) { this.scene.remove(this.box); this.box.geometry.dispose(); this.box.material.dispose(); this.box = null; this.car()?.render(); }
    if (tell) this.on(null);
  }

  hide(key) { this.hidden.set(key, true); this.apply(); this.clear(); }
  // after every change of the car: what the user hid stays hidden. Meshes are hidden one by one, so the viewer's own
  // showing and hiding of whole nodes is left alone
  apply() {
    const c = this.car(); if (!c) return;
    c.root.traverse(o => { if (o.isMesh && !o.userData.cbHidden && this.hidden.has(this.id(o, c.root).key)) { o.userData.cbHidden = {was: o.visible}; o.visible = false; } });
    c.render();
  }
  showAll() {
    this.hidden.clear();
    const c = this.car(); if (!c) return;
    c.root.traverse(o => { if (o.userData.cbHidden) { o.visible = o.userData.cbHidden.was; delete o.userData.cbHidden; } });
    c.render();
  }
  reset() { this.hidden.clear(); this.clear(); }
}
