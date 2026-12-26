// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: moves the camera of the 3D view to a part or to one of the four views, and back. The user's own hand always wins:
// touching the car ends a flight, and after that the camera is not taken back to where it was.
import * as THREE from 'three';

const still = () => typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
const ease = t => t < 0.5 ? 4 * t * t * t : 1 - (2 - 2 * t) ** 3 / 2;

export class Flight {
  constructor(viewer) {
    this.v = viewer; this.raf = 0; this.before = null;
    viewer.controls.addEventListener('start', () => { this.stop(); this.before = null; });
  }
  get moving() { return !!this.raf; }
  stop() { cancelAnimationFrame(this.raf); this.raf = 0; }
  forget() { this.stop(); this.before = null; }        // another car: the old place means nothing

  to(target, position, ms = 700) {
    const {camera, controls} = this.v, t0 = controls.target.clone(), a = new THREE.Spherical().setFromVector3(camera.position.clone().sub(t0));
    const b = new THREE.Spherical().setFromVector3(position.clone().sub(target));
    const turn = Math.atan2(Math.sin(b.theta - a.theta), Math.cos(b.theta - a.theta));      // the short way round
    const out = Math.abs(turn) / Math.PI * 1.6, off = new THREE.Vector3(), s = new THREE.Spherical();
    this.stop();
    const at = k => {
      controls.target.lerpVectors(t0, target, k);
      s.set(a.radius + (b.radius - a.radius) * k + Math.sin(Math.PI * k) * out, a.phi + (b.phi - a.phi) * k, a.theta + turn * k);      // wide of the car on a long way round
      camera.position.copy(controls.target).add(off.setFromSpherical(s));
      controls.update();
      this.v.render();
    };
    if (still() || document.visibilityState === 'hidden') return at(1);
    let start = 0;
    const step = now => {
      if (!this.v.renderer) { this.raf = 0; return; }
      start ||= now;
      const k = Math.min(1, (now - start) / ms);
      this.raf = k < 1 ? requestAnimationFrame(step) : 0;
      at(ease(k));
    };
    this.raf = requestAnimationFrame(step);
  }
  // to a part or a zone, keeping where the camera was
  visit(place) {
    const {camera, controls} = this.v;
    this.before ||= {target: controls.target.clone(), position: camera.position.clone()};
    this.to(place.target, place.position);
  }
  back() { const b = this.before; this.before = null; if (b) this.to(b.target, b.position); }

  // ---- where the camera goes
  car() {
    const root = this.v.vehicle?.root;
    if (!root) return null;
    root.updateMatrixWorld(true);
    const box = new THREE.Box3(), one = new THREE.Box3(), w = {};
    root.traverseVisible(o => { if (o.isMesh && !one.setFromObject(o).isEmpty()) box.union(one); });
    for (const k of ['lf', 'rf', 'lr', 'rr']) { const o = root.getObjectByName('wheel_' + k); if (o) w[k] = new THREE.Vector3().setFromMatrixPosition(o.matrixWorld); }
    const nose = w.lf && w.lr ? Math.sign(w.lf.z - w.lr.z) || -1 : -1;      // cars stand along z, most with the nose to -z
    return {box, mid: box.getCenter(new THREE.Vector3()), size: box.getSize(new THREE.Vector3()), nose, w};
  }
  // box: the part. A part on both sides of the car is seen from the side the camera is on
  place(box, car = this.car()) {
    const c = box.getCenter(new THREE.Vector3()), r = Math.max(box.getSize(new THREE.Vector3()).length() / 2, 0.12), cam = this.v.camera.position;
    const x = (c.x - car.mid.x) / (car.size.x / 2 || 1), y = (c.y - car.mid.y) / (car.size.y / 2 || 1), z = (c.z - car.mid.z) / (car.size.z / 2 || 1);
    const sx = Math.sign(cam.x - c.x) || 1, sz = Math.sign(cam.z - c.z) || 1, dir = new THREE.Vector3();
    if (Math.abs(x) > 0.55 && Math.abs(x) > Math.abs(z) * 0.8) dir.set(Math.sign(x), 0.16, 0.35 * (Math.abs(z) > 0.25 ? Math.sign(z) : sz));      // on a side
    else if (Math.abs(z) > 0.45) dir.set(0.5 * sx, 0.24, Math.sign(z));                                                                              // front or rear
    else dir.set(0.8 * sx, 0.3, 0.7 * sz);
    if (y > 0.45) dir.y += 0.35;
    return this.look(c, dir, r);
  }
  look(target, dir, r) {
    const {camera, home, controls} = this.v, fov = THREE.MathUtils.degToRad(camera.fov), across = 2 * Math.atan(Math.tan(fov / 2) * camera.aspect);
    const all = home ? home.position.distanceTo(home.target) : 8;
    const d = THREE.MathUtils.clamp(r / Math.sin(Math.min(fov, across) / 2) * (r > 0.5 ? 1.2 : 1.5), Math.max(all * 0.3, controls.minDistance), all);
    return {target, position: target.clone().addScaledVector(dir.normalize(), d)};
  }
  // a zone of zones.js; null: nowhere to go
  zone(name) {
    const car = this.car();
    if (!car || !name || name === 'whole' && !this.v.home) return null;
    if (name === 'whole') return {target: this.v.home.target.clone(), position: this.v.home.position.clone()};
    const {mid, size, nose, w} = car, cam = this.v.camera.position, side = Math.sign(cam.x - mid.x) || 1;
    const at = (x, y, z, r) => new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(mid.x + x * size.x / 2, car.box.min.y + y * size.y, mid.z + z * nose * size.z / 2), new THREE.Vector3(r, r, r));
    if (name.startsWith('wheel')) {
      const near = Object.entries(w).filter(([k, p]) => Math.sign(p.x - mid.x) === side && (name === 'wheel' || k[1] === (name === 'wheelF' ? 'f' : 'r'))).map(x => x[1]).sort((a, b) => a.distanceTo(cam) - b.distanceTo(cam))[0];
      return this.place(near ? new THREE.Box3().setFromCenterAndSize(near.clone().setX(near.x + side * 0.1), new THREE.Vector3(0.6, 0.6, 0.6)) : at(side * 0.9, 0.25, name === 'wheelR' ? -0.6 : 0.6, 0.6), car);
    }
    return this.place({front: () => at(0, 0.4, 0.9, 1.1), hood: () => at(0, 0.6, 0.6, 1.3), rear: () => at(0, 0.45, -0.9, 1.1), top: () => at(0, 1, 0, 1.2), side: () => at(side, 0.35, 0, 1.4), inside: () => at(side * 0.6, 0.7, 0.05, 0.7)}[name](), car);
  }
}
