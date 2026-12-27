// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// Run: node --test savecar_builder/tests/hqspec.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import {makeCar, buildSpec, joaat, panelCat, seated, LAYER} from '../web/hqspec.js';

const RIMS = 1606258253, RIMS_R = 3443262952, W = ['lf', 'rf', 'lr', 'rr'];
const hex = n => (n >>> 0).toString(16).padStart(8, '0');
function car(extra = {}) {
  const parts = {labels: {30: 'No component overrides', 60: 'Shiny Black Plastic', 61: 'Painted'}, partGeometry: {
    1: {10: {pieces: W.map(c => ({asset: 'tyre_new', mount: 'wheel_' + c})), hide: W.map(c => `wheel_${c}_stock_tyre`)}},
    2: {20: {pieces: [{asset: 'part_wing', mount: 'boot'}], hide: ['a@boot'],
      effects: {partZoneMaps: {part_wing: {slots: {aaaa0001: [7]}}}}}},
    3: {40: {effects: {wheels: [{axle: 'both', property: 'rideHeight', value: -0.08, factory: 0}]}},
        41: {effects: {wheels: [{axle: 'front', property: 'rimRatio', value: 0.8, factory: 0.7}]}}},
    4: {50: {parts: {3: 40}}},
    5: {60: {effects: {}}, 61: {effects: {wheelPaint: {slots: {bbbb0001: [3]}, regions: {bbbb0001: 'x'}, colours: {x: 'FF0000'}}}}},
    8: {80: {pieces: [{asset: 'part_nofile', mount: 'boot'}]}}}};
  const opts = {factory: {2: 20, [RIMS]: 999}, categories: [
    {id: 1, label: 'Tyres', options: [10]}, {id: 2, label: 'Wing', options: [20, 30]}, {id: 3, label: 'Ride', options: [40, 41]},
    {id: 4, label: 'Suspension Kits', options: [50]}, {id: 5, label: 'Rim face', options: [60, 61]}, {id: 7, label: 'Width', options: [70, 71]},
    {id: 8, label: 'Broken', options: [80]}, {id: RIMS, label: 'Rims', options: [123456, 999]}, ...(extra.cats || [])]};
  const index = {files: ['car.glb', 'tyre_new.glb', 'part_wing.glb', 'rim_123456.glb', 'rim_777.glb', 'plate_aaaaaaaa00000001.glb', 'plate_bbbbbbbb00000001.glb', 'plate_bbbbbbbb00000002.glb'],
    paint: {car: {P: 'c01818', S: '101418'}}, rimZones: {}, labelRegions: {}};
  const game = extra.game === undefined ? {fit: {70: [['both', 'width', 0.1, 1]], 71: [['rear', 'width', 1, 0]]}} : extra.game;
  return makeCar({asset: 'car', opts, parts, index, game});
}
const pick = (cat, w) => ({cat: hex(cat), word: hex(w), name: 'n' + w});
const assets = s => s.pieces.map(p => p.asset);

test('a rim zone shows its paint, not its highlight, whichever word comes first', () => {
  const zone = {id: 11, label: 'Wheel Rim 2 Colour', options: [110, 111]}, shine = {id: 12, label: 'Wheel Rim 2 Specular Colour', options: [120, 121]};
  for (const cats of [[zone, shine], [shine, zone]]) {
    const c = car({cats}); Object.assign(c.parts.partGeometry, {11: {110: {effects: {wheelPaint: {colours: {2: '877868'}}}}, 111: {effects: {wheelPaint: {colours: {2: '0D4DB8'}}}}},
      12: {120: {effects: {wheelSurface: {specular: {2: {high_spec: '969696'}}}}}, 121: {effects: {wheelSurface: {specular: {2: {high_spec: 'ff0000'}}}}}}});
    c.opts.factory[11] = 110; c.opts.factory[12] = 120;
    assert.equal(buildSpec(c, []).look.colours[2], '877868');
    assert.equal(buildSpec(c, [pick(11, 111)]).look.colours[2], '0d4db8'); assert.equal(buildSpec(c, [pick(11, 111)]).look.specs[2], undefined);
    const s = buildSpec(c, [pick(11, 111), pick(12, 121)]).look; assert.equal(s.colours[2], '0d4db8'); assert.equal(s.specs[2], 'ff0000');
    delete c.opts.factory[11]; assert.equal(buildSpec(c, []).look.colours[2], '969696');      // no paint of its own: the highlight is all it has
  }
});
test('a rim that has no place on a one-piece wheel is not drawn', () => {
  const c = car(); c.parts.unfittedRims = {[RIMS]: [123456]};
  const s = buildSpec(c, [pick(RIMS, 123456)]);
  assert.ok(!s.pieces.some(p => p.rim)); assert.deepEqual(s.unknown, ['Mâm']);
});
test('joaat matches the game hash of the rims list', () => assert.equal(joaat('rims'), RIMS));
test('no picks: the factory parts are drawn, stock rims stay', () => {
  const s = buildSpec(car(), []);
  assert.deepEqual(assets(s), ['part_wing']);
  assert.equal(s.body.url, 'mm-hq/car.glb');
  assert.deepEqual(s.hidden, ['a@boot']);
});
test('tyres: four pieces and the four whole stock nodes hidden', () => {
  const s = buildSpec(car(), [pick(1, 10)]);
  assert.equal(assets(s).filter(a => a === 'tyre_new').length, 4);
  for (const c of W) assert.ok(s.hidden.includes(`wheel_${c}_stock_tyre`));
});
test('rims: rim_<decimal word>.glb on the four corners', () => {
  const s = buildSpec(car(), [{cat: hex(RIMS), word: '0001e240', name: 'x'}]);
  const r = s.pieces.filter(p => p.asset === 'rim_123456');
  assert.deepEqual(r.map(p => p.rim), W);
  assert.deepEqual(r.map(p => p.mount), W.map(c => 'wheel_' + c));
  assert.equal(r[0].rimWord, 123456);
  assert.equal(r[0].src.url, 'mm-hq/rim_123456.glb');
});
test('a rear rim list of its own: front pick in front, rear pick behind', () => {
  const c = car({cats: [{id: RIMS_R, label: 'Rims rear', options: [555]}], game: {rimr: {555: 777}, fit: {}}});
  const s = buildSpec(c, [pick(RIMS, 123456), pick(RIMS_R, 555)]);
  assert.deepEqual(s.pieces.filter(p => p.rim).map(p => [p.rim, p.asset]), [['lf', 'rim_123456'], ['rf', 'rim_123456'], ['lr', 'rim_777'], ['rr', 'rim_777']]);
});
test('an option without geometry takes the factory part off', () => {
  const s = buildSpec(car(), [pick(2, 30)]);
  assert.deepEqual(assets(s), []);
  assert.deepEqual(s.hidden, []);
});
test('ride height reaches both axles', () => {
  const s = buildSpec(car(), [pick(3, 40)]);
  assert.equal(s.look.fit.f.rideHeight, -0.08);
  assert.equal(s.look.fit.r.rideHeight, -0.08);
});
test('a kit brings the options it is linked to, unless they were picked too', () => {
  assert.equal(buildSpec(car(), [pick(4, 50)]).look.fit.f.rideHeight, -0.08);
  assert.equal(buildSpec(car(), [pick(4, 50), pick(3, 41)]).look.fit.f.rideHeight, undefined);
});
test('width: added in metres, or the size itself', () => {
  assert.deepEqual(buildSpec(car(), [pick(7, 70)]).look.fx, [{axle: 'both', property: 'width', value: 0.1}]);
  assert.deepEqual(buildSpec(car(), [pick(7, 71)]).look.fx, [{axle: 'rear', property: 'width', value: 1, abs: true}]);
});
test('a file that is not here is listed, not dropped in silence', () => {
  assert.deepEqual(buildSpec(car(), [pick(8, 80)]).missing, ['part_nofile.glb']);
  assert.deepEqual(buildSpec(car(), [pick(RIMS, 424242)]).missing, ['rim_424242.glb']);
});
test('a pick this car has no 3D data for is reported by name', () => {
  assert.deepEqual(buildSpec(car(), [{cat: hex(99), word: hex(98), name: 'Lạ'}]).unknown, ['Lạ']);
});
test('paint: factory layers, zones of parts, rim colours, preview', () => {
  const s = buildSpec(car(), [pick(5, 61)]);
  assert.equal(s.look.colours[LAYER.P], 'c01818');
  assert.equal(s.look.colours[LAYER.S], '101418');
  assert.deepEqual(s.look.partZones.part_wing, {aaaa0001: [7]});
  assert.equal(s.look.zones[3], 'bbbb0001');
  assert.equal(s.look.colours.x, 'ff0000');
  const p = buildSpec(car(), [], {hex: '#00FF00', finish: 'matte'});
  assert.equal(p.look.colours[LAYER.P], '00ff00');
  assert.equal(p.look.colours[LAYER.S], '101418');
  assert.ok(p.look.finishes[LAYER.P][0] >= 0.7);
});
test('paint words of game.json: colour and finish of their layer', () => {
  const game = {fit: {}, paint: {fin: [['Gloss', 'p', 0, 0, 0, 0], ['Matte', 'p', 0.8, 0, 0, 0]], col: [['112233', 'Navy']], spec: [], w: {S: [[900, 901], [902], []]}}};
  const s = buildSpec(car({game}), [{cat: '', word: hex(902)}, {cat: '', word: hex(901)}]);
  assert.equal(s.look.colours[LAYER.S], '112233');
  assert.equal(s.look.finishes[LAYER.S][0], 0.8);
  assert.deepEqual(s.unknown, []);
});
test('window tint and neon words', () => {
  const game = {fit: {}, tint: {910: ['gC', '303030', '80% black']}, neon: {911: ['front', 'Blue', '0000ff']}};
  const s = buildSpec(car({game}), [{word: hex(910)}, {word: hex(911)}]);
  assert.equal(s.look.tints.ws, '303030');
  assert.deepEqual(s.look.tints.neon, {front: '0000ff'});
});
test('a plate without its own file is made from two that are here', () => {
  const c = car();
  c.parts.partGeometry[8][80].pieces[0].asset = 'plate_aaaaaaaa00000002';
  const p = buildSpec(c, [pick(8, 80)]).pieces.find(x => x.asset.startsWith('plate_'));
  assert.equal(p.src.url, 'mm-hq/plate_bbbbbbbb00000002.glb');
  assert.equal(p.skin.url, 'mm-hq/plate_aaaaaaaa00000001.glb');
});
test('bad input never throws', () => {
  const s = buildSpec(makeCar({asset: 'car', opts: {}, parts: {}, index: {files: []}, game: null}), [{word: 'none', cat: 'zz'}, {}, null]);
  assert.deepEqual(s.pieces, []);
});
test('a part of another car: its pieces with the lender named, this car\'s own part and stock piece off', async () => {
  const {partSpec} = await import('../web/hqspec.js');
  const d = car(), dd = makeCar({asset: 'other', opts: {factory: {}, categories: [{id: 2, label: 'Wing', options: [900]}]},
    parts: {labels: {900: 'GT Wing'}, partGeometry: {2: {900: {pieces: [{asset: 'tyre_new', mount: 'boot'}], hide: ['z@trunk']}}}}, index: d.index, game: null});
  const lent = {cat: hex(2), word: hex(900), name: 'GT Wing', from: 'other'};
  const s = buildSpec(d, [lent], null, {other: dd});
  assert.deepEqual(assets(s), ['tyre_new']);
  assert.equal(s.pieces[0].donor.url, 'mm-hq/other.glb');
  assert.equal(s.pieces[0].from, 'other');
  assert.ok(s.hidden.includes('a@boot'));
  assert.deepEqual(buildSpec(d, [lent], null, {other: null}).unknown, ['GT Wing']);
  assert.deepEqual(partSpec(dd, 2, 900).pieces.map(p => p.asset), ['tyre_new']);
  assert.equal(partSpec(d, 8, 80).lack, true);
  assert.match(partSpec(d, 5, 60).swatch, /^#[0-9a-f]{6}$/);
  assert.equal(partSpec(d, RIMS, 123456).pieces[0].asset, 'rim_123456');
});
test('a ride height the car has no list for is read from its name', () => {
  const s = buildSpec(car(), [{cat: 'e6de018f', word: '00abc123', name: 'Suspension: Combined ride height -0.05 · Air suspension +0.01'}]);
  assert.deepEqual([s.look.fit.f.rideHeight, s.look.fit.r.rideHeight], [-0.05, -0.05]);
});

test('a click: which part a piece, a rim and a panel of the body belong to', () => {
  const d = car(), s = buildSpec(d, [pick(1, 10), pick(RIMS, 123456)]);
  assert.deepEqual(s.owners, {part_wing: {cat: 2, word: 20}, tyre_new: {cat: 1, word: 10}});
  assert.deepEqual([s.rims.f, s.rims.r], [{cat: RIMS, word: 123456}, {cat: RIMS, word: 123456}]);
  assert.equal(buildSpec(d, []).rims.f.word, 999);
  assert.equal(panelCat(d, 'a@boot'), 2);
  assert.equal(panelCat(d, 'wheel_lf_stock_tyre'), 1);
  assert.equal(panelCat(d, 'x@bodyshell'), null);
});

test('a picked colour is shown as its code, also where the files only name it; what cannot be shown says why', () => {
  const cats = [{id: 1, label: 'Interior Stitching Respray', options: [10, 11, 12]}, {id: 2, label: 'Front Bumper Respray', options: [20, 21, 22, 23]}, {id: 0x1713bfaf, label: 'Wheel Brake Caliper', options: [30, 31]}, {id: 4, label: 'Wheel Rim 1 Colour', group: 'wheels.colour', options: [40, 41]}];
  const d = makeCar({asset: 'x', opts: {categories: cats, factory: {1: 12, 2: 23, 4: 41}}, index: {files: ['cal.glb'], labelRegions: {'Front Bumper Respray': ['aa', 'bb']}}, game: null,
    parts: {labels: {10: 'Yellow', 11: 'Indexed palette colour 150', 12: 'Black', 20: 'Anodized Red', 21: 'Copper', 22: 'Default', 23: 'Red #8A0D00', 30: 'Dark Red #9E0000', 31: 'Factory', 40: 'Indexed palette colour 3', 41: 'White #E6E6E6'}, swatches: {10: 'D9A600'},
      partGeometry: {1: {10: {effects: {cabinPaint: {regions: {st: null}}}}, 11: {effects: {cabinPaint: {regions: {st: null}}}}, 12: {effects: {cabinPaint: {regions: {st: 'k'}, colours: {k: '1f1f1f'}}}}},
        2: {20: {partial: true, effects: {cabinPaint: {regions: {aa: 'm'}, colours: {m: '8a0d00'}, slots: {aa: [1], bb: [2]}}}}, 23: {effects: {cabinPaint: {regions: {aa: 'n', bb: 'n'}, colours: {n: '8b0c01'}}}}},
        3: {}, 4: {41: {effects: {wheelPaint: {colours: {1: 'e5e5e5'}}}}}, 9: {90: {pieces: [{asset: 'cal', mount: 'caliper_lf'}]}}}}});
  const see = (cat, w, n) => { const s = buildSpec(d, [{cat: cat.toString(16), word: w.toString(16), name: n || ''}, {cat: '9', word: '5a', name: ''}]), key = w.toString(16).padStart(8, '0'); return {s, L: s.look, why: s.why[key], at: r => s.look.colours[s.look.regions[r]]}; };
  assert.equal(see(1, 10, 'Yellow').at('st'), 'd9a600');                       // from the swatch: the file gives the place and no colour
  const blank = see(1, 11, 'Indexed palette colour 150');
  assert.deepEqual([blank.at('st'), blank.why], ['1f1f1f', 'hue']);              // no colour known: the stock one stays, and it is said
  const red = see(2, 20, 'Anodized Red');
  assert.deepEqual([red.at('aa'), red.at('bb')], ['8a0d00', '8a0d00']);          // half told: both places of the bumper
  assert.equal(see(2, 23, 'Red #8A0D00').at('aa'), '8a0d00');                     // the listed code and not the file's rounded one
  assert.equal(see(2, 21, 'Copper').why, 'near');
  assert.equal(see(0x1713bfaf, 30, 'Dark Red #9E0000').at('calipers'), '9e0000');
  assert.deepEqual(see(0x1713bfaf, 30, 'x').L.partZones.cal, {calipers: [32]});
  assert.equal(see(4, 40, 'Indexed palette colour 3').L.colours[1], 'e6e6e6');
  assert.equal(seated(d, red.s, new Set(['bb']))['00000014'], undefined);
  assert.equal(seated(d, red.s, new Set())['00000014'], 'carrier');
});
