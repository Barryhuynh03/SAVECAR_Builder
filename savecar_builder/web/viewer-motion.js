// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: the car in the 3D view on its own suspension: the front wheels steer (viewer-rig.js), and with other springs under it
// the body comes down on them and settles (carphys.js). Only for looking: nothing of it goes into a code.
import {Body} from './carphys.js';
import {Rig} from './viewer-rig.js';

export class Motion {
  // back(): the room behind the car, if there is one: its shadow follows the wheels
  constructor(viewer, flight, back) { Object.assign(this, {v: viewer, flight, back}); this.car = this.rig = null; this.raf = 0; this.steer = this.held = 0; this.sit(); }
  get moving() { return !!this.raf; }
  get steers() { return !!this.rig?.steers; }

  // the car was put together or dressed anew. spec: what the viewer was given
  attach(spec) {
    const root = this.v.vehicle?.root; if (!root) return;
    let lands = false;
    if (root !== this.car) {
      this.halt(); this.car = root; this.shade = 0;
      const fit = spec?.look?.fit || {}, stands = JSON.stringify(fit), url = spec?.body?.url, shape = this.flight.car();
      const r = this.rig = new Rig(root, shape.nose, -((fit.f?.rideHeight || 0) + (fit.r?.rideHeight || 0)) / 2);
      this.phys = new Body({wheelbase: r.wheelbase, track: r.track || 1.5, size: shape.size, springs: r.springs, bike: r.bike}); this.sit();
      lands = !!url && url === this.which && stands !== this.stands; this.which = url; this.stands = stands;
    }
    this.pose();
    if (lands) this.rock(this.phys.rise(0.045));               // other springs under the same car
  }
  // the car on its wheels. steer: -1 to 1, plus = right; dive, roll, heave: how the body lies on its springs
  pose() {
    if (!this.car) return;
    this.rig.pose(this);
    if (Math.abs(this.steer - this.shade) > 0.12 || !this.steer && this.shade || Math.abs(this.steer) === 1 && Math.abs(this.shade) !== 1) { this.shade = this.steer; this.back()?.reshade(); }
  }
  sit(q) { this.dive = q?.dive || 0; this.roll = q?.roll || 0; this.heave = q?.heave || 0; }
  // the body swings till it is still
  rock(phys, sec = 1.6) {
    if (!this.rig.sprung) return;
    let done = 0;
    this.play(sec * 1000, k => { const n = Math.round(k * sec * 240); if (n > done) { phys.run((n - done) / 240); done = n; } this.sit(k < 1 ? phys.now() : null); this.pose(); if (k >= 1) this.rocking = false; });
    this.rocking = !!this.raf;
  }
  steerTo(to, ms = 900) {
    const from = this.steer; this.held = to;
    this.play(ms, k => { this.steer = from + (to - from) * k * k * (3 - 2 * k); this.pose(); });
  }
  // stands still at once, for a picture
  still() { this.halt(); this.steer = this.held; this.sit(); this.pose(); }
  halt() { cancelAnimationFrame(this.raf); this.raf = 0; if (this.rocking) { this.rocking = false; this.sit(); } }
  play(ms, draw) {
    this.halt();
    if (document.visibilityState === 'hidden' || matchMedia('(prefers-reduced-motion: reduce)').matches) { draw(1); this.v.render(); return; }
    let t0 = 0;
    const step = now => {
      if (!this.v.renderer) { this.raf = 0; return; }
      t0 ||= now;
      const k = Math.min(1, (now - t0) / ms);
      this.raf = k < 1 ? requestAnimationFrame(step) : 0;
      draw(k); this.v.render();
    };
    this.raf = requestAnimationFrame(step);
  }
  dispose() { this.halt(); this.car = this.rig = null; }
}
