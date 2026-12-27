// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: moves a car on its own suspension. The game's models have the whole rig, only without what drives it: a wheel hangs on
// wheel_<corner>_drive, which goes up and down, and every bone X_lookat_<corner> points at X_target_<corner>: arms, uprights, dampers,
// tie rods, drive shafts, anti-roll bars. Here they do so again. A bone turns by the shortest way from where it points at rest,
// as Blender's Damped Track does. Everything is on top of how the viewer
// left the car (stance, camber, spacers), and rest() puts that back to the letter.
import * as THREE from 'three';
import {springs, ackermann, foot} from './carrig.js';

const M = () => new THREE.Matrix4(), V = () => new THREE.Vector3(), LOCK = 0.5, TRAVEL = 0.14, RATIO = 13;      // full lock in radians; how far a wheel goes up or down, in metres; turns of the steering wheel per turn of the wheels
const CORNERS = ['lf', 'rf', 'lm', 'rm', 'lr', 'rr'];
const about = (p, m) => M().makeTranslation(p).multiply(m).multiply(M().makeTranslation(-p.x, -p.y, -p.z));

export class Rig {
  constructor(root, nose, drop = 0) {
    Object.assign(this, {root, nose, kept: new Map(), body: M(), corners: []});
    const get = n => root.getObjectByName(n), all = new Map();
    root.traverse(o => { if (o.name && !o.isMesh && !all.has(o.name)) all.set(o.name, o); });
    root.updateMatrixWorld(true);
    this.up = root.parent ? root.parent.matrixWorld.clone() : M(); this.down = this.up.clone().invert();
    this.keep(root);
    const kinds = [];
    for (const k of CORNERS) {
      const w = get('wheel_' + k), size = w && this.tyre(w); if (!size) continue;
      const c = {k, w, ...size, drive: all.get(`wheel_${k}_drive`), aims: [], d: 0, front: k[1] === 'f'};
      c.roll = [w, all.get('brakedisc_' + k)].filter(Boolean).map(o => ({o: this.keep(o), sign: Math.sign(V().setFromMatrixColumn(o.matrixWorld, 0).x) * nose}));
      for (const [n, o] of all) {
        if (!n.endsWith('_' + k) || !n.includes('_lookat')) continue;
        const t = n.startsWith('axle_lookat') ? all.get(`wheel_${{l: 'r', r: 'l'}[k[0]]}${k[1]}_drive`) : all.get(n.replace('_lookat', '_target'));
        if (t) c.aims.push({o: this.keep(o), t, depth: this.depth(o), n});
      }
      if (c.k === 'lr' && all.get('swingarm_lookat') && all.get('swingarm_target') && !get('wheel_rr')) c.aims.push({o: this.keep(all.get('swingarm_lookat')), t: all.get('swingarm_target'), depth: this.depth(all.get('swingarm_lookat')), n: 'swingarm_lookat'});
      c.aims.sort((a, b) => a.depth - b.depth);
      if (c.drive) this.keep(c.drive);
      for (let p = w; p && p !== root; p = p.parent) if (/^sus|^suspension/.test(p.name)) { kinds.push(p.name); break; }
      this.corners.push(c);
    }
    for (const c of this.corners) for (const a of c.aims) { a.from = this.dir(a.o, a.t); if (!a.from) a.dead = true; }
    // a wheel on one arm alone would lean with it: the bone that carries it is held as it stood
    for (const c of this.corners) {
      const on = all.get('wheel_turn_' + c.k) || all.get('camber_' + c.k), arm = c.aims.some(a => /^link_lwr/.test(a.n)), mid = c.aims.some(a => /^link_mid/.test(a.n) && !a.dead);
      if (on && arm && !mid && c.aims.some(a => /^link_lwr/.test(a.n) && this.under(on, a.o))) c.hold = {o: this.keep(on), q: new THREE.Quaternion().setFromRotationMatrix(this.rel(on))};
      if (c.front) c.steer = this.kingpin(c, all);
      c.ground = this.foot(c);
    }
    const f = this.corners.filter(c => c.front), r = this.corners.filter(c => c.k[1] === 'r'), at = c => V().setFromMatrixPosition(this.world(c.w));
    this.four = f.length === 2 && r.length === 2; this.bike = f.length === 1 && r.length === 1;
    // a motorcycle's front wheel goes up along its forks, not straight up. so many metres back for each up
    const up1 = this.bike && all.get('forks_u'), lo1 = up1 && all.get('forks_l') || up1 && f[0].drive;
    if (lo1) { const a = V().setFromMatrixPosition(this.rel(up1)).sub(V().setFromMatrixPosition(this.rel(lo1))); if (a.y < 0) a.negate(); if (a.y > 0.5 * a.length() && a.length() > 0.05) f[0].slide = a.divideScalar(a.y); }
    if (f.length && r.length) this.wheelbase = Math.abs(at(f[0]).z - at(r[0]).z);
    this.wheelbase ||= 2.7; this.track = f.length === 2 ? Math.abs(at(f[0]).x - at(f[1]).x) : 0;
    this.springs = springs([...new Set(kinds.map(k => k.replace(/_[lr][fr]$/, '')))], drop);
    this.sprung = (this.four || this.bike) && this.corners.every(c => c.drive);
    this.middle = this.four || this.bike ? this.corners.reduce((p, c) => p.add(at(c)), V()).divideScalar(this.corners.length) : V();
    const sw = all.get('steeringwheel'), col = sw && (all.get('steer_parent') || sw.parent);
    if (sw) { const ax = V().setFromMatrixPosition(this.rel(col)).applyMatrix4(this.rel(sw).invert()); if (ax.length() > 0.02) this.hand = {o: this.keep(sw), axis: ax.normalize()}; }
  }
  get steers() { return this.corners.some(c => c.steer); }

  // ---- bones. Places are worked out by hand from the bones' own matrices, not through the scene: many tries a frame, one update at the end
  keep(o) { if (!this.kept.has(o)) { if (o.matrixAutoUpdate) o.updateMatrix(); this.kept.set(o, {was: o.matrix.clone(), auto: o.matrixAutoUpdate}); o.matrixAutoUpdate = false; } return o; }
  was(o) { return this.kept.get(o).was; }
  rel(o) { const m = o.matrix.clone(); for (let p = o.parent; p && p !== this.root; p = p.parent) m.premultiply(p.matrix); return m; }      // in the car's own space
  world(o) { return this.up.clone().multiply(this.root.matrix).multiply(this.rel(o)); }
  depth(o) { let n = 0; for (let p = o; p; p = p.parent) n++; return n; }
  under(o, top) { for (let p = o; p; p = p.parent) if (p === top) return true; return false; }
  // where a bone's target lies, seen from the bone as it was put into its parent; null: too near to point at
  dir(o, t) {
    const d = V().setFromMatrixPosition(this.rel(t)).applyMatrix4(this.rel(o.parent).multiply(this.was(o)).invert());
    return d.length() > 0.015 ? d.normalize() : null;
  }
  // a tyre's own radius and half width. Not from its box in the scene: a wheel with camber looks larger there
  tyre(w) {
    const inv = w.matrixWorld.clone().invert(), box = new THREE.Box3(), any = new THREE.Box3(), t = new THREE.Box3(), s = V().setFromMatrixScale(w.matrixWorld);
    w.traverseVisible(o => {
      if (!o.isMesh || !o.geometry) return;
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
      t.copy(o.geometry.boundingBox).applyMatrix4(M().multiplyMatrices(inv, o.matrixWorld)); any.union(t);
      if (/tyre|tire|rubber|tread|sidewall/i.test(o.name)) box.union(t);
    });
    const b = box.isEmpty() ? any : box; if (b.isEmpty()) return null;
    const z = b.getSize(V());
    return {r: Math.max(0.12, Math.max(z.y * Math.abs(s.y), z.z * Math.abs(s.z)) / 2), half: z.x * Math.abs(s.x) / 2 * 0.8};      // a tyre's shoulders are round
  }
  foot(c) { const m = this.world(c.w); return foot(m.elements[13], V().setFromMatrixColumn(m, 0).normalize().y, c.r, c.half); }
  // the line a front wheel is steered round: through its two ball joints, or the damper's top; so a steered wheel leans, and swings round the pin
  // instead of turning on the spot. Without them the bone's own upright; a car without the bone turns about the wheel's middle
  kingpin(c, all) {
    const turn = all.get('wheel_turn_' + c.k) || all.get('camber_' + c.k); if (!turn || !this.under(c.w, turn)) return null;
    const lo = all.get('link_mid_lookat_' + c.k), hi = all.get('link_mid_target_' + c.k), at = o => V().setFromMatrixPosition(this.rel(o)), ok = a => a.y > 0.85;
    let axis = null, p = at(turn);
    if (lo && hi && at(lo).distanceTo(at(hi)) > 0.1) { axis = at(hi).sub(at(lo)); if (axis.y < 0) axis.negate(); axis.normalize(); if (ok(axis)) p = at(lo); else axis = null; }
    if (!axis) for (const i of [0, 1, 2]) { const a = V().setFromMatrixColumn(this.rel(turn), i).normalize(); if (a.y < 0) a.negate(); if (ok(a) && (!axis || a.y > axis.y)) axis = a; }
    if (!axis || turn.name.startsWith('camber')) { axis = V().set(0, 1, 0); p = at(c.w); }
    const inv = this.rel(turn).invert(), a = axis.clone().transformDirection(inv);
    const y = this.foot(c), w = at(c.w), g = p.clone().addScaledVector(axis, (y - p.y) / axis.y);
    return {o: this.keep(turn), p: p.applyMatrix4(inv), axis: a, scrub: w.x - g.x, way: Math.sign(this.rel(turn).determinant()) || 1};
  }

  // ---- one corner: wheel up by d against the body; then what hangs on it, steered by a (radians, plus = right)
  lift(c, d) { const P = this.rel(c.drive.parent); c.drive.matrix.copy(P.clone().invert().multiply(c.slide ? M().makeTranslation(c.slide.x * d, d, c.slide.z * d) : M().makeTranslation(0, d, 0)).multiply(P).multiply(this.was(c.drive)));
  }
  corner(c, a) {
    const set = (o, m) => o.matrix.copy(m);
    if (c.steer) set(c.steer.o, this.was(c.steer.o).clone().multiply(about(c.steer.p, M().makeRotationAxis(c.steer.axis, -a * c.steer.way))));
    const q = new THREE.Quaternion();
    for (let n = 0; n < 2; n++) {
      for (const x of c.aims) { if (x.dead) continue; set(x.o, this.was(x.o)); const to = this.dir(x.o, x.t); if (to) x.o.matrix.multiply(M().makeRotationFromQuaternion(q.setFromUnitVectors(x.from, to))); }
      if (c.hold && !n) {
        const h = c.hold.o, base = c.steer?.o === h ? h.matrix.clone() : this.was(h).clone(), now = new THREE.Quaternion().setFromRotationMatrix(this.rel(h.parent).multiply(this.was(h)));
        set(h, this.was(h).clone().multiply(M().makeRotationFromQuaternion(now.invert().multiply(c.hold.q))).multiply(this.was(h).clone().invert().multiply(base)));
      }
    }
  }
  // steer: -1 to 1, plus = right; dive: the nose down, roll: the right side down, in radians; heave: the body up, in metres; rolled: metres driven
  pose({steer = 0, dive = 0, roll = 0, heave = 0, rolled = 0} = {}) {
    if (!this.sprung) dive = roll = heave = 0;
    this.body.copy(about(this.middle, M().makeRotationX(this.nose * dive).multiply(M().makeRotationZ(this.nose * roll)))).premultiply(M().makeTranslation(0, heave, 0));
    this.root.matrix.copy(this.down).multiply(this.body).multiply(this.up).multiply(this.was(this.root));
    const [left, right] = ackermann(steer * LOCK, this.wheelbase, this.track);
    for (const c of this.corners) {
      c.d = 0;                                                                                         // from rest each time, so that the same pose is the same to the letter
      const mine = V().setFromMatrixPosition(this.world(c.w)).x > this.middle.x === this.nose < 0;       // the right side, as the driver sees it
      c.a = c.steer ? mine ? right : left : 0;
    }
    // every tyre on the ground, all at once: on a rigid axle one wheel moves the other
    for (let n = 0; n < 9; n++) {
      for (const c of this.corners) if (c.drive) this.lift(c, c.d);        // all of them first: an axle points from one to the other
      for (const c of this.corners) this.corner(c, c.a);
      let worst = 0;
      for (const c of this.corners) if (c.drive) { const off = c.ground - this.foot(c); worst = Math.max(worst, Math.abs(off)); c.next = THREE.MathUtils.clamp(c.d + off, -TRAVEL, TRAVEL); }
      if (worst < 3e-5) break;
      for (const c of this.corners) if (c.drive) c.d = c.next;
    }
    for (const c of this.corners) this.corner(c, c.a);                                                      // a tie rod or an axle may end on the other side's wheel
    for (const c of this.corners) {
      const own = c.steer ? c.steer.scrub * c.a * -Math.sign(this.nose) : 0;                              // swung round the pin, a wheel rolls a little by itself
      for (const n of c.roll) n.o.matrix.copy(this.was(n.o)).multiply(M().makeRotationX(n.sign * (rolled + own) / c.r));
    }
    if (this.hand) this.hand.o.matrix.copy(this.was(this.hand.o)).multiply(M().makeRotationAxis(this.hand.axis, steer * LOCK * RATIO));
    this.root.matrixWorldNeedsUpdate = true;
    this.root.updateMatrixWorld(true);
  }
}
