// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: a car's springs and steering, as numbers only (carphys.js moves the body on them, viewer-rig.js the bones).
// Springs by what hangs under the car: the game names each axle's suspension after its kind (sus_dw_modern_car, sus_pickup_r ...).
// hz: how fast the body swings on them, damp: share of critical damping, high: the centre of gravity above the wheels' middle, in metres.
// The frequencies follow the usual ranges for ride frequency: about 1 Hz soft road cars, 1.5 to 2 sports cars, above 2.5 racing cars.
export const SPRINGS = [
  {is: /pushrod/, hz: 2.6, damp: 0.5, high: 0.12},
  {is: /monster|truck|heavy|van|pickup|bobcat/, hz: 1.35, damp: 0.24, high: 0.42},
  {is: /suv|suspension_[fr]$/, hz: 1.35, damp: 0.28, high: 0.4},
  {is: /air/, hz: 1.15, damp: 0.34, high: 0.26},
  {is: /classic|torsion|hustler/, hz: 1.1, damp: 0.2, high: 0.28},
  {is: /dw_modern_car|dw_compact/, hz: 1.75, damp: 0.36, high: 0.2},
  {is: /mp_car|spring_std/, hz: 1.4, damp: 0.3, high: 0.25},
];
const PLAIN = {hz: 1.4, damp: 0.3, high: 0.27};
// kinds: the names of the front and the rear suspension; drop: how much lower than stock the car stands, in metres (lower = stiffer)
export function springs(kinds, drop = 0) {
  const all = kinds.map(k => SPRINGS.find(s => s.is.test(k)) || PLAIN), mean = f => all.reduce((n, s) => n + s[f], 0) / (all.length || 1);
  return all.length ? {hz: mean('hz') * (1 + Math.min(0.6, Math.max(0, drop) * 6)), damp: mean('damp'), high: mean('high')} : {...PLAIN};
}

// Ackermann: both front wheels roll round the same point, which lies on the line of the rear axle. turn: what one wheel in the middle would
// steer, in radians, plus = right. -> [left, right]
export function ackermann(turn, wheelbase, track) {
  if (Math.abs(turn) < 1e-6) return [0, 0];
  const r = wheelbase / Math.tan(turn);                      // from the middle of the rear axle to the turning point, plus = to the right
  return [Math.atan(wheelbase / (r + track / 2)), Math.atan(wheelbase / (r - track / 2))];
}

// the lowest point of a tyre: up: how much of its axle points up (0 = stands upright), r its radius, half its half width
export const foot = (y, up, r, half) => y - r * Math.sqrt(Math.max(0, 1 - up * up)) - half * Math.abs(up);
