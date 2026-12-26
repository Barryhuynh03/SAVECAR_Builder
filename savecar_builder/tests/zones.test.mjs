// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// Run: node --test savecar_builder/tests/zones.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {zoneOf} from '../web/zones.js';

test('a part is looked for where it sits', () => {
  const want = {wheel: ['wheel rims Rims', '4c41a65e Steering Angle', 'e6de018f Suspension', 'respray_wheel_brake_caliper Brake calipers'], wheelF: ['5dabd1fe Suspension Front', 'f75a745a For front axle camber adjustments'],
    wheelR: ['96c92330 For rear axle camber adjustments', 'c98dbea6 CALIPERS REAR'], inside: ['steering Steering wheel', 'interior_rollcage Roll cage', '5d32dcec Interior Seat Back Respray'], hood: ['bonnet Hood', 'bonnet_catches Hood catches'],
    front: ['splitter Splitter', 'light_tint_front Headlight tint', 'respray_ext_bumper_f Front bumper finish'], rear: ['spoiler Spoiler', 'exhaust Exhaust', '8ce406ca Exterior Rear Splitter Respray', 'plate_base Plate frame'],
    side: ['skirt_splitter Skirt splitter', '32418394 Right Fender'], top: ['roof_scoops Roof scoop'], whole: ['fdb508cb Vehicle Paint Colour', 'livery Livery'],
    '': ['engine Engine', '6141e232 Brake Reservior Respray', 'boost Boost', '']};
  for (const [zone, names] of Object.entries(want)) for (const n of names) assert.equal(zoneOf(n), zone, n);
});
