// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: the pointer on the car in the 3D view. Finds the part under it, lights it up (while pointing, and after a click) and can hide it.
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
  // on(part | null): clicked; point(part | null): the mouse rests on it
  constructor(canvasHost, car, facts, on, point = () => {}) {
    this.car = car; this.facts = facts; this.on = on; this.point = point; this.over = ''; this.timer = 0; this.fade = 0;
    this.hidden = new Map();         // key -> name, until another car is opened
    let down = null;
    canvasHost.addEventListener('pointerdown', e => { down = e.button === 0 && e.isPrimary ? {x: e.clientX, y: e.clientY} : null; this.leave(); if (!down) this.clear(); }, true);
    // looked up once the mouse rests for a moment: on a fine model one look costs some milliseconds
    canvasHost.addEventListener('pointermove', e => {
      clearTimeout(this.timer);
      if (e.pointerType !== 'mouse' || e.buttons || this.held) return this.leave();
      this.timer = setTimeout(() => this.hover(e.clientX, e.clientY), 45);
    });
    canvasHost.addEventListener('pointerleave', () => this.leave());
    canvasHost.addEventListener('wheel', () => this.leave(), {passive: true});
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
  hover(x, y) {
    const c = this.car();
    if (!c || c.moving) return this.leave();
    const hit = this.under(c, x, y), part = hit && this.id(hit, c.root);
    if (!part) return this.leave();
    if (part.key !== this.over) { this.over = part.key; this.light(c, this.meshes(c.root, p => p.key === part.key), 0.26, false); }
    this.point({...part, x, y});
  }
  leave() { clearTimeout(this.timer); if (!this.over) return; this.over = ''; this.dark(); this.point(null); }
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
  meshes(root, wanted) { const list = []; root.traverseVisible(o => { if (o.isMesh && wanted(this.id(o, root))) list.push(o); }); return list; }

  // the shapes of a part once more, in one plain colour over it. Their geometry is the car's own and is not given back here
  // through: seen through what covers it, for a part that is wholly inside the car
  light(c, list, opacity, through) {
    this.dark(false);
    if (!list.length) return;
    const m = new THREE.MeshBasicMaterial({color: 0xff7a3d, transparent: true, opacity, depthTest: !through, depthWrite: false, toneMapped: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
    const g = this.lit = new THREE.Group();
    g.name = 'savecar_light';
    for (const o of list) {
      const x = o.isSkinnedMesh ? new THREE.SkinnedMesh(o.geometry, m) : new THREE.Mesh(o.geometry, m);
      x.matrixAutoUpdate = false; x.matrix.copy(o.matrixWorld); x.frustumCulled = false; x.renderOrder = 999; x.castShadow = x.receiveShadow = false;
      if (o.morphTargetInfluences) x.morphTargetInfluences = o.morphTargetInfluences;
      if (o.isSkinnedMesh) x.bind(o.skeleton, o.bindMatrix);
      g.add(x);
    }
    this.scene = c.scene; c.scene.add(g); c.render();
  }
  dark(draw = true) {
    clearTimeout(this.fade);
    if (!this.lit) return;
    this.scene.remove(this.lit); this.lit.children[0]?.material.dispose(); this.lit = null; this.held = false;
    if (draw) this.car()?.render();
  }
  // a part the page names: its meshes are lit for a moment -> their boxes, those that touch put together (a rim on each wheel
  // stays four), nearest to the camera first
  show(wanted) {
    const c = this.car(); if (!c) return [];
    c.root.updateMatrixWorld(true);
    const list = this.meshes(c.root, wanted), out = [];
    for (const o of list) {
      if (o.isSkinnedMesh) { o.skeleton.update(); o.computeBoundingBox(); }
      let b = new THREE.Box3().setFromObject(o); if (b.isEmpty()) continue;
      for (let i = out.length; i--;) if (out[i].clone().expandByScalar(0.06).intersectsBox(b)) { b = b.union(out[i]); out.splice(i, 1); i = out.length; }
      out.push(b);
    }
    this.leave(); this.clear(false);
    this.light(c, list, 0.34, this.covered(c, list));
    this.fade = setTimeout(() => this.dark(), 1500);
    return out.sort((a, b) => a.distanceToPoint(c.camera.position) - b.distanceToPoint(c.camera.position));
  }

  mark(c, key) { this.light(c, this.meshes(c.root, p => p.key === key), 0.36, false); this.held = true; }
  // whether other parts hide all of it from where the camera is; glass hides nothing
  covered(c, list) {
    const solid = [], own = new Set(list), p = new THREE.Vector3(), ray = new THREE.Raycaster(), eye = c.camera.position;
    c.root.traverseVisible(o => { if (o.isMesh && (own.has(o) || ![].concat(o.material)[0].transparent)) solid.push(o); });
    for (let i = 0; i < 16; i++) {
      const o = list[i % list.length]; if (!o) return false;
      o.getVertexPosition(Math.floor((i + 0.5) / 16 * o.geometry.attributes.position.count), p).applyMatrix4(o.matrixWorld);
      ray.set(eye, p.sub(eye).normalize());
      if (own.has(ray.intersectObjects(solid, false)[0]?.object)) return false;
    }
    return true;
  }
  clear(tell = true) { this.over = ''; this.dark(); if (tell) { this.point(null); this.on(null); } }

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
