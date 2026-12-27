// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: how a car's body moves on its springs, worked out by a ready-made physics engine: cannon-es (MIT, vendor/), its RaycastVehicle.
// Numbers in, numbers out: the road's push on the tyres goes in, how far the nose, a side and the whole body are down comes out. The engine's
// car is a box of the car's size on four springs (a motorcycle: two, and it can't fall over). It drives along +z, its right side is -x.
import * as C from './vendor/cannon-es.js';

const DT = 1 / 240, G = 9.82;
export class Body {
  // springs: of carrig.js; size: {x, y, z} of the car in metres; bike: only two wheels
  constructor({wheelbase = 2.7, track = 1.5, size = {x: 1.8, y: 1.3, z: 4.4}, springs, mass = 1400, bike = false}) {
    const world = this.world = new C.World({gravity: new C.Vec3(0, -G, 0)}); this.bike = bike;
    const ground = new C.Body({mass: 0, shape: new C.Plane()}); ground.quaternion.setFromEuler(-Math.PI / 2, 0, 0); ground.updateAABB(); world.addBody(ground);
    this.high = 0.33 + springs.high; this.mass = mass; this.base = wheelbase; this.half = track / 2;
    const b = this.b = new C.Body({mass, shape: new C.Box(new C.Vec3(size.x / 2 * 0.9, size.y * 0.32, size.z / 2 * 0.92)), linearDamping: 0, angularDamping: 0}); b.collisionResponse = false;
    if (bike) b.angularFactor.set(1, 0, 0);
    const v = this.v = new C.RaycastVehicle({chassisBody: b, indexRightAxis: 0, indexUpAxis: 1, indexForwardAxis: 2});
    // the rear springs a tenth quicker than the front ones, as cars are built: over a bump both ends come to rest together (Olley)
    const n = bike ? 1 : 2, w = f => 2 * Math.PI * springs.hz * f, r = 0.3;
    for (const [z, f] of [[wheelbase / 2, 0.95], [-wheelbase / 2, 1.05]]) for (const x of bike ? [0] : [track / 2, -track / 2]) {
      const k = w(f) ** 2 / (2 * n), sag = G / (2 * n) / k;
      v.addWheel({radius: r, chassisConnectionPointLocal: new C.Vec3(x, 0.25, z), directionLocal: new C.Vec3(0, -1, 0), axleLocal: new C.Vec3(1, 0, 0), suspensionRestLength: this.high + 0.25 - r + sag, maxSuspensionTravel: 1,
        suspensionStiffness: k, dampingRelaxation: springs.damp * w(f) / n * 1.15, dampingCompression: springs.damp * w(f) / n * 0.85, frictionSlip: 0, maxSuspensionForce: 1e6, useCustomSlidingRotationalSpeed: false});
    }
    v.addToWorld(world); this.rise(0);
  }
  // put down anew: so many metres above its rest, not moving
  rise(up = 0) { const b = this.b; b.position.set(0, this.high + up, 0); b.quaternion.set(0, 0, 0, 1); b.velocity.setZero(); b.angularVelocity.setZero(); this.up0 ??= null; if (this.up0 === null) { this.up0 = 0; this.run(4); this.up0 = b.position.y; } b.position.set(0, this.up0 + up, 0); b.quaternion.set(0, 0, 0, 1); b.velocity.setZero(); b.angularVelocity.setZero(); return this; }
  // so many seconds. slow: braking, m/s2 (minus: speeding up); side: cornering to the right, m/s2; twist: the engine turning in its mounts, N m
  run(sec, {slow = 0, side = 0, twist = 0} = {}) {
    const b = this.b, m = this.mass, f = new C.Vec3(), p = new C.Vec3(), at = -b.position.y;
    for (let i = 0, n = Math.round(sec / DT); i < n; i++) {
      // brakes work two thirds in front, the engine pushes behind; the arms are built to take a third of the dive away
      for (const [z, share] of [[this.base / 2, slow > 0 ? 0.66 : 0], [-this.base / 2, slow > 0 ? 0.34 : 1]]) { f.set(0, 0, -m * slow * share); p.set(0, at * 0.67, z); b.applyForce(f, p); }
      if (side && !this.bike) { f.set(-m * side, 0, 0); p.set(0, at * 0.6, 0); b.applyForce(f, p); }
      if (twist && !this.bike) { f.set(0, 0, twist); b.applyTorque(f); }
      this.world.step(DT); b.position.x = b.position.z = b.velocity.x = b.velocity.z = 0;
    }
    return this.now();
  }
  now() {
    const q = this.b.quaternion, nose = q.vmult(new C.Vec3(0, 0, 1)), right = q.vmult(new C.Vec3(-1, 0, 0));
    return {dive: -Math.asin(nose.y), roll: -Math.asin(right.y), heave: this.b.position.y - this.up0};
  }
}
