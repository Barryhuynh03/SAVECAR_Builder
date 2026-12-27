// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
import test from 'node:test';
import assert from 'node:assert/strict';
import {springs, ackermann, foot} from '../web/carrig.js';
import {Body} from '../web/carphys.js';

const deg = r => r * 180 / Math.PI;
test('springs go by the kind of suspension: a racing car stiff, a classic soft, a lowered car stiffer', () => {
  const race = springs(['sus_pushrod']), old = springs(['sus_dw_classic_small', 'sus_classic_r']), sport = springs(['sus_dw_modern_car']);
  assert.ok(race.hz > sport.hz && sport.hz > old.hz && old.hz >= 1);
  assert.ok(springs(['sus_dw_modern_car'], 0.05).hz > sport.hz && springs(['sus_dw_modern_car'], -0.1).hz === sport.hz);
  for (const s of [race, old, sport, springs([]), springs(['never_seen'])]) assert.ok(s.hz >= 1 && s.hz <= 3.5 && s.damp > 0.1 && s.damp < 0.7);
});
test('the physics: nose down under the brakes, up when it pulls away, leaning out of a bend, at rest afterwards', () => {
  for (const k of ['sus_pushrod', 'sus_dw_classic_small', 'sus_pickup_r', 'sus_mp_car']) {
    const b = new Body({springs: springs([k])}), at = f => { b.rise(0); return b.run(3, f); }, brake = at({slow: 2.8}), go = at({slow: -2.8}), turn = at({side: 6}), still = b.run(8);
    assert.ok(deg(brake.dive) > 0.05 && deg(brake.dive) < 2 && go.dive < 0, `${k} ${deg(brake.dive)}`);
    assert.ok(deg(turn.roll) < -0.3 && deg(turn.roll) > -8, `${k} ${deg(turn.roll)}`);
    for (const x of Object.values(still)) assert.ok(Math.abs(x) < 1e-3, `${k} ${JSON.stringify(still)}`);
  }
});
test('dropped, it goes below its rest once and settles; a motorcycle never leans', () => {
  const b = new Body({springs: springs(['sus_classic_r'])}); let low = 0; b.rise(0.045); for (let i = 0; i < 100; i++) low = Math.min(low, b.run(1 / 60).heave);
  assert.ok(low < -0.005 && low > -0.045); assert.ok(Math.abs(b.run(5).heave) < 1e-3);
  const m = new Body({springs: springs([]), wheelbase: 1.4, bike: true}); m.rise(0); const q = m.run(2, {slow: 6, side: 5}); assert.ok(q.dive > 0.01 && Math.abs(q.roll) < 1e-6);
});
test('the inner wheel turns more, and both point at one centre on the line of the rear axle', () => {
  for (const a of [0.1, 0.3, 0.5]) for (const L of [2.4, 3.6]) {
    const [l, r] = ackermann(a, L, 1.6), [l2, r2] = ackermann(-a, L, 1.6);
    assert.ok(r > a && a > l && l > 0); assert.ok(Math.abs(l2 + r) < 1e-9 && Math.abs(r2 + l) < 1e-9);
    assert.ok(Math.abs((L / Math.tan(l) - 0.8) - (L / Math.tan(r) + 0.8)) < 1e-9);
  }
  assert.deepEqual(ackermann(0, 2.6, 1.6), [0, 0]);
});
test('a tyre that leans stands on its shoulder', () => { assert.equal(foot(0.33, 0, 0.33, 0.1), 0); assert.ok(foot(0.33, 0.1, 0.33, 0.1) < 0); assert.equal(foot(0.33, 0.1, 0.33, 0.1), foot(0.33, -0.1, 0.33, 0.1)); });
