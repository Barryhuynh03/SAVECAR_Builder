// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// Ported from Save Garage, Copyright (C) 2026 NotHGM (expcodes' fork).
// SAVECAR_builder: what to draw for a high-quality (mm-hq) car, from its data files and the picked options.
// Pure data in, pure data out: no DOM, no three.js. The result is the input of Showroom.loadHQ() in Save Garage's
// ui/viewer3d.js.
//
// Ported from Save Garage 1.67.0 ui/app.js (mmHqSpec, mmHqLook, mmHqWheelFx and their helpers; expcodes' fork).
// Save Garage - Copyright (C) 2026 NotHGM - GNU GPL v3 with the additional terms in its NOTICE. This file is under the
// same licence.
//
// Option words: hex strings in SAVECAR_builder, decimal keys in the JSON files. They are numbers in here.

export const LAYER = {P: '7ed76b9f', S: '4c440679', T: 'a16130b6', Q: '70decfae', V: '13c5157c'};
const RIMS = 1606258253, RIMS_REAR = 3443262952, CALIPER = 0x1713bfaf, CALIPER_KEY = 'm22b3aad0', CALIPER_ZONE = 32;      // the files have a colour for the calipers but don't say where it goes: zone 32 is the body of every caliper looked at
const HEX6 = /^[0-9a-f]{6}$/i;

export function joaat(text) {
  let h = 0;
  for (const c of new TextEncoder().encode(String(text).toLowerCase())) { h = (h + c) >>> 0; h = (h + (h << 10)) >>> 0; h = (h ^ (h >>> 6)) >>> 0; }
  h = (h + (h << 3)) >>> 0; h = (h ^ (h >>> 11)) >>> 0;
  return (h + (h << 15)) >>> 0;
}
const word = v => (/^(0x)?[0-9a-f]{1,8}$/i.test(String(v ?? '')) ? parseInt(v, 16) >>> 0 : null);

// ---- a car's data, with the lookups made once
export function makeCar({asset, opts, parts, index, game}) {
  const optCat = new Map(), catGroup = new Map(), catLabel = new Map();
  for (const c of opts?.categories || []) {
    const id = c.id >>> 0;
    catGroup.set(id, c.group || ''); catLabel.set(id, String(c.label || ''));
    for (const o of c.options || []) if (!optCat.has(o >>> 0)) optCat.set(o >>> 0, id);
  }
  const d = {asset, opts: opts || {}, parts: parts || {}, index: index || {}, game: game || null, files: new Set(index?.files || []), optCat, catGroup, catLabel};
  d.geo = d.parts.partGeometry || {};
  d.labels = d.parts.labels || {};
  d.regs = paintRegions(d);
  d.paintMap = paintMap(d.game);
  d.doorMap = doorMap(d.game);
  d.plates = null;
  return d;
}

// the regions of a car's paint: which its categories say they colour, and which its files have zones for
function paintRegions(d) {
  const byCat = new Map(), claimed = new Set(), zoned = new Set();
  for (const [cid, options] of Object.entries(d.geo)) for (const e of Object.values(options || {})) {
    const fx = e?.effects || {};
    for (const src of [fx.cabinPaint, fx.wheelPaint, fx.wheelSurface]) {
      if (!src) continue;
      for (const r of Object.keys(src.slots || {})) zoned.add(r);
      const rs = Object.keys(src.regions || {});
      if (rs.length) { byCat.set(cid, [...new Set([...byCat.get(cid) || [], ...rs])]); for (const r of rs) claimed.add(r); }      // of all options: some name only one of two places
    }
    for (const zm of Object.values(fx.partZoneMaps || {})) for (const r of Object.keys(zm?.slots || {})) zoned.add(r);
  }
  return {byCat, claimed, zoned};
}

// ---- which options are on: the factory's, each pick in the place of its category's
// picks: [{cat: 'hex category' | '', word: 'hex', name}]
function resolveWords(d, picks) {
  const byCat = new Map(), loose = [], names = new Map(), picked = new Set(), lent = [];
  for (const [c, w] of Object.entries(d.opts.factory || {})) if (w != null) byCat.set(Number(c) >>> 0, Number(w) >>> 0);
  const list = [];
  for (const p of picks || []) {
    const w = word(p?.word), cat = w == null ? null : d.optCat.get(w) ?? word(p.cat);
    if (w == null) continue;
    if (p.from) { lent.push({w, cat: word(p.cat), from: p.from, name: p.name || ''}); continue; }
    if (!p.quiet) names.set(w, p.name || '');
    if (cat == null) { loose.push(w); continue; }
    picked.add(cat); list.push([cat, w]);
  }
  // a kit (Suspension Kits and the like) sets other categories too; a pick made there itself wins
  for (const [cat, w] of list) {
    byCat.set(cat, w);
    for (const [lc, lw] of Object.entries(d.geo[cat]?.[w]?.parts || {})) if (!picked.has(Number(lc) >>> 0)) byCat.set(Number(lc) >>> 0, Number(lw) >>> 0);
  }
  // a part of another car takes the place of this car's own part of that list
  for (const x of lent) byCat.delete(x.cat);
  return {words: [...new Set([...byCat.values(), ...loose])], byCat, names, lent};
}

// ---- wheels: what an option does to them. game.json fit: [axle, property, value, relative]; a relative value is
// added to the car's own, another is the size itself. Ride height comes from the car files' own numbers
function rimFactory(d, axle) {
  if (!d.rimFac) {
    d.rimFac = {};
    for (const cat of Object.values(d.geo)) for (const e of Object.values(cat || {})) for (const x of e?.effects?.wheels || []) if (x.property === 'rimRatio' && x.factory) d.rimFac[x.axle] ??= x.factory;
  }
  return d.rimFac[axle] || d.rimFac.both || (axle === 'both' ? d.rimFac.front : 0) || 0;
}
const FIT_KIND = {tyre_width: 'width', tyre_size: 'radius', wheel_spacing: 'spacing', camber: 'camber', rim_offset: 'rimOffset'};
function fitByName(d, c, w) {
  const m = /^wheels\.fitment\.(.+?)(?:_([fr]))?$/.exec(d.catGroup.get(c) || ''), property = m && FIT_KIND[m[1]];
  const n = property && /[-+]?\d+(?:\.\d+)?/.exec(String(d.labels[w] || ''));
  return n && +n[0] ? [{axle: m[2] === 'f' ? 'front' : m[2] === 'r' ? 'rear' : 'both', property, value: +n[0]}] : [];
}
function wheelFx(d, c, w) {
  const g = d.game?.fit?.[w], own = d.geo[c]?.[w]?.effects?.wheels || [], out = [];
  for (const [axle, property, value, rel] of g || []) {
    if (property === 'spacing2') continue;                  // the second spacing of twin wheels: not drawn
    if (property === 'rimRatio') out.push(rel ? {axle, property: 'rimRatioDelta', value} : {axle, property, value, factory: rimFactory(d, axle) || undefined});
    else out.push({axle, property, value, ...(rel ? {} : {abs: true})});
  }
  for (const x of own) if (!g || x.property === 'rideHeight' || !g.some(r => r[1] === String(x.property).replace('rimRatioDelta', 'rimRatio'))) out.push({...x});
  return out.length || d.game?.fit ? out : fitByName(d, c, w);
}
function fitOf(wheels, axle) {
  const w = wheels[`${axle}:rideHeight`] || wheels['both:rideHeight'];
  return w && Number.isFinite(+w.value) ? {rideHeight: +w.value - (+w.factory || 0)} : {};
}

// ---- colours and finishes. A finish by its name, for an option whose data has no colour of its own
const FINISH = [[/24k gold|\bgold\b/i, 'c9a43a', 0.2, 1], [/satin chrome/i, 'b4b8be', 0.3, 1], [/chrome/i, 'e2e5ea', 0.04, 1],
  [/plain steel|brushed|steel/i, '8c8f93', 0.38, 1], [/aluminium|aluminum/i, 'a7aaae', 0.3, 1], [/carbon/i, '1d1d20', 0.32, 0.15],
  [/galvani[sz]ed black/i, '2a2b2d', 0.5, 0.9], [/galvani[sz]ed/i, '9a9da0', 0.5, 0.9], [/\bbrass\b/i, 'a8873f', 0.28, 1], [/titanium/i, '8b8680', 0.32, 1], [/black metal/i, '222222', 0.35, 0.9],
  [/shiny black plastic/i, '0d0d0d', 0.22, 0], [/black plastic/i, '151515', 0.62, 0], [/satin black/i, '121212', 0.45, 0.1], [/matte black/i, '121212', 0.8, 0]];
const GLOSS = {black: '0b0b0c', white: 'e9e9e6', red: 'a3120f', orange: 'd9600f', yellow: 'e0b60e', green: '1c6b2c', blue: '12408f', purple: '4b1f7a', pink: 'd95a96', grey: '6b6e72', gray: '6b6e72', silver: 'a7aaae'};
function finishByName(d, label) {
  const t = String(label || ''), hex = /#([0-9a-f]{6})\b/i.exec(t)?.[1]?.toLowerCase(), an = /anodi[sz]ed\s+([a-z ]+)/i.exec(t);
  if (an) {
    const w = an[1].trim().toLowerCase(), all = d.index.colours || [];
    const c = all.find(x => String(x.name).toLowerCase() === w) || all.find(x => String(x.name).toLowerCase().includes(w));
    return {hex: hex || c?.srgb || GLOSS[w.split(' ').pop()] || 'b0b0b0', f: [0.28, 0.85]};
  }
  // carbon: its weave (1 twill, 2 plain, 3 forged, +0.5 large), lacquered or dry
  if (/carbon/i.test(t)) return {hex: '1b1b1d', f: [/dry|matte/i.test(t) ? 0.5 : 0.1, 0.2, (/forged/i.test(t) ? 3 : /plain/i.test(t) ? 2 : 1) + (/large/i.test(t) ? 0.5 : 0)]};
  for (const [re, h, r, m] of FINISH) if (re.test(t)) return {hex: hex || h, f: [r, m]};
  const gl = /\b(gloss|matte|satin)\s+(black|white|red|orange|yellow|green|blue|purple|pink|grey|gray|silver)\b/i.exec(t);
  if (gl && !hex) return {hex: GLOSS[gl[2].toLowerCase()], f: [{gloss: 0.12, satin: 0.4, matte: 0.8}[gl[1].toLowerCase()], 0.05]};
  if (/vinyl roof/i.test(t)) return {hex: '101010', f: [0.75, 0]};
  return hex ? {hex, f: null} : hueByName(d, t);
}
// a colour that the data gives as a word only. The first list is the game's own: cloth, stitching and rims of these names have these codes in
// every car's files. The others are the nearest thing to the word, not the game's code: told as such (`near`)
const HUES = {black: '1f1f1f', gray: '646464', white: 'e6e6e6', beige: 'bab4a4', taupe: '9e8c77', brown: '826d58', yellow: 'd9a600', orange: 'e05707', red: 'bf0606', pink: 'db2c7b', blue: '006cab', lime: '6eb800', green: '0d5713'};
const NEAR = {copper: 'b06a43', bronze: '8c6a42', wine: '4a0f1c', tan: 'a88a66', silver: 'a7aaae', purple: '4b1f7a', violet: '4b1f7a', grey: '646464'};
function hueByName(d, t) {
  const w = t.split(' \u00b7 ').pop().replace(/\s*\(M\u1eabu #?\d+\)$/, '').trim().toLowerCase();
  if (HUES[w]) return {hex: HUES[w], f: null, near: true};
  const c = /^[a-z ]+$/.test(w) && (d.index.colours || []).find(x => String(x.name).toLowerCase() === w), hex = c?.srgb || NEAR[w];
  return hex ? {hex: hex.toLowerCase(), f: null, near: true} : null;
}
// the code of a colour as the lists have it: in its name, or among the car's swatches. The files' own numbers are up to 6 of 255 off it
function codeOf(d, w, label) {
  const all = String(label || '').match(/#[0-9a-f]{6}\b/gi) || [], s = d.parts.swatches?.[w];
  return all.length === 1 ? all[0].slice(1).toLowerCase() : !all.length && HEX6.test(s || '') ? s.toLowerCase() : null;
}
// a finish row of game.json, [name, 'p', roughness, metal, flake size, pearl strength], as the viewer draws it:
// f [roughness, metalness, weave], fx [clear coat, its roughness, flake size, pearl strength]
function coat(f) {
  const rough = Number(f[2]) || 0, metal = Number(f[3]) || 0, flake = Number(f[4]) || 0, pearl = Number(f[5]) || 0, coated = /^Coated metal/.test(f[0]);
  return {f: [coated ? Math.max(0.12, rough) : Math.max(0.42, rough), coated ? 0.9 : metal ? (/Premium/.test(f[0]) ? 0.68 : 0.58) : 0.06, 0],
    fx: [coated ? 0.3 : Math.max(0, Math.min(1, 1 - rough / 0.7)), Math.max(0.035, rough * 0.9), flake, pearl]};
}
// paint word -> [layer, 0 finish | 1 colour | 2 highlight, its number in that list]
function paintMap(game) {
  const m = new Map();
  for (const [layer, lists] of Object.entries(game?.paint?.w || {})) (lists || []).forEach((ws, k) => (ws || []).forEach((w, i) => m.set(w >>> 0, [layer, k, i])));
  return m;
}
function savedPaint(d, words) {
  const pt = d.game?.paint, out = {};
  for (const w of words) {
    const x = d.paintMap.get(w);
    if (!x) continue;
    const o = out[x[0]] ||= {};
    if (x[1] === 1) { const c = pt.col?.[x[2]]; if (c?.[0]) o.hex = c[0]; }
    else if (x[1] === 2) { const c = pt.spec?.[x[2]]; if (c?.[0]) o.spec = c[0]; }
    else o.fin = pt.fin?.[x[2]] || null;
  }
  for (const o of Object.values(out)) {
    if (!o.fin) continue;
    if (o.fin[1] === 'm') {                          // a material in place of paint
      const m = finishByName(d, o.fin[0]);
      if (m) Object.assign(o, {hex: m.hex, f: m.f, fx: [/gloss/i.test(o.fin[0]) ? 1 : 0, 0.05, 0, 0], spec: null});
    } else Object.assign(o, coat(o.fin));
  }
  return out;
}
const PREVIEW = {gloss: {f: [0.42, 0.06, 0], fx: [1, 0.035, 0, 0]}, metallic: {f: [0.42, 0.58, 0], fx: [1, 0.035, 1, 0]},
  matte: {f: [0.8, 0.06, 0], fx: [0, 0.72, 0, 0]}, chrome: {f: [0.04, 1, 0], fx: [1, 0.05, 0, 0]}};

// ---- lamps, windows, neon, bulbs
const WINDOW_TAKES = {ws: 'C', fs: 'B', rs: 'A', rw: 'A'};
function tints(d, words) {
  const G = d.game;
  if (!G) return null;
  const t = {}, grp = {}, zone = {...WINDOW_TAKES}, neon = {};
  for (const w of words) { const kit = G.kit?.[w]; if (kit) 'CBA'.split('').forEach((g, i) => { if (kit[i]) grp[g] = kit[i]; }); }
  for (const w of words) {
    const x = G.tint?.[w], z = G.zone?.[w], n = G.neon?.[w], b = G.bulb?.[w];
    if (b) t.bulb = b[2];
    if (x) { if (x[0][0] === 'g') grp[x[0][1]] = x[1]; else if (x[1] !== 'ffffff') t[x[0]] = x[1]; }
    if (z) zone[z[0]] = z[1];
    if (n) neon[n[0]] = n[2];
  }
  for (const [z, g] of Object.entries(zone)) if (grp[g] && grp[g] !== 'ffffff') t[z] = grp[g];
  if (Object.keys(neon).length) t.neon = neon;
  return Object.keys(t).length ? t : null;
}

// ---- doors taken off, in carbon, in a paint layer or in a replacement colour
const DOOR_LIST = {da: 'all', df: 'front', dr: 'rear'};
function doorMap(game) {
  const D = game?.door, m = new Map();
  if (!D) return m;
  for (const [k, key] of Object.entries(DOOR_LIST)) (D[key] || []).forEach((o, i) => m.set(o[0] >>> 0, [k, i]));
  for (const g of 'AB') (D.w?.[g] || []).forEach((ws, j) => (ws || []).forEach((w, i) => m.set(w >>> 0, ['r' + g + 'fc'[j], i])));
  return m;
}
function doors(d, words) {
  const D = d.game?.door, KEY = {...LAYER, A: '8856fc88', B: '797d5ed5'}, rep = {A: {}, B: {}};
  const out = {off: [], z: {}, r: {}, colours: {}, finishes: {}, coats: {}, all: false};
  let any = false;
  for (const w of words) {
    const x = d.doorMap.get(w);
    if (!x) continue;
    any = true;
    const [k, i] = x;
    if (k[0] === 'r') { if (k[2] === 'c') rep[k[1]].hex = D.col?.[i]?.[0] || null; else rep[k[1]].fin = D.fin?.[i] || null; continue; }
    const o = D[DOOR_LIST[k]][i], fx = o[2] || {};
    out.off.push(...(fx.off || []));
    Object.assign(out.z, fx.z || {});
    for (const [r, g] of Object.entries(fx.r || {})) {
      if (g !== 'w') { out.r[r] = KEY[g] || g; continue; }
      const m = finishByName(d, o[1]), key = 'w' + w;
      if (!m) continue;
      out.colours[key] = m.hex;
      if (m.f) out.finishes[key] = m.f;
      out.r[r] = key;
    }
    if (k === 'da') out.all = true;
  }
  for (const g of 'AB') {
    if (rep[g].hex) out.colours[KEY[g]] = rep[g].hex;
    if (rep[g].fin) { const c = coat(rep[g].fin); out.finishes[KEY[g]] = c.f; out.coats[KEY[g]] = c.fx; }
  }
  return any ? out : null;
}

// ---- files. A plate whose own file isn't here is made from two that are: a plate of its shape, with the pictures of
// its design from the other shape
function source(d, asset) {
  const url = f => ({url: 'mm-hq/' + f});
  if (d.files.has(asset + '.glb')) return {src: url(asset + '.glb')};
  const m = /^plate_([0-9a-f]{8})([0-9a-f]{8})$/.exec(asset || '');
  if (!m) return null;
  if (!d.plates) {
    d.plates = {shape: new Map(), design: new Map()};
    for (const f of d.files) {
      const x = /^plate_([0-9a-f]{8})([0-9a-f]{8})\.glb$/.exec(f);
      if (!x) continue;
      if (!d.plates.shape.has(x[2])) d.plates.shape.set(x[2], f);
      if (!d.plates.design.has(x[1])) d.plates.design.set(x[1], f);
    }
  }
  const g = d.plates.shape.get(m[2]), s = d.plates.design.get(m[1]);
  return g && s ? {src: url(g), skin: url(s)} : null;
}

// ---- the look: paint zones and what colours them, wheel changes, tints (viewer3d.js mmApplyLook says what each is)
// what a name says; of a rim's paint type only a plain finish ("Chrome finish"): "Chrome Street Blazer" is the name of a car
const byName = (d, c, label) => /paint type$/i.test(d.catLabel.get(c) || '') && !/finish( \(M\u1eabu.*)?$/i.test(label || '') ? null : finishByName(d, label);
// whether the data, or at least the name, says how an option looks
function hasColour(d, c, w, label) {
  const fx = d.geo[c]?.[w]?.effects || {}, srcs = [fx.cabinPaint, fx.wheelPaint, fx.wheelSurface].filter(Boolean);
  return srcs.some(s => Object.keys(s.colours || {}).length || Object.keys(s.finishes || {}).length || Object.keys(s.specular || {}).length || Object.values(s.regions || {}).some(k => k != null)) || !!codeOf(d, w, label)
    || !!byName(d, c, label) || /body paint|painted|body colou?r/i.test(label || '') || !!d.geo[c]?.[w]?.pieces?.length || !!(fx.decals || []).length;
}
function makeLook(d, words, byCat, paint, names = new Map(), told = new Map()) {      // told: word -> what the look made of it (see `whys`)
  const look = {zones: {}, partZones: {}, regions: {}, colours: {}, finishes: {}, coats: {}, specs: {}, meshPaint: {}, meshKeys: {}, decals: [], rim: null, rimR: null};
  const catOf = new Map([...byCat].map(([c, w]) => [w, c])), effects = [], ride = {}, painted = new Set(), shine = new Map();
  const regionsOf = c => d.regs.byCat.get(String(c)) || (d.index.labelRegions?.[d.catLabel.get(c)] || []).filter(r => d.regs.zoned.has(r) && !d.regs.claimed.has(r));
  // the stock option goes first under a pick whose data gives no colour, so that the place keeps the stock one and isn't left bare
  const stock = new Map(Object.entries(d.opts.factory || {}).map(([c, w]) => [Number(c) >>> 0, Number(w) >>> 0])), dress = [];
  for (const w of words) {
    const c = d.optCat.get(w) ?? catOf.get(w), z = c == null ? null : stock.get(c);
    if (z != null && z !== w && names.has(w) && TINTED.test(d.catLabel.get(c) || '') && !hasColour(d, c, w, d.labels[w] || names.get(w))) dress.push(z);
    dress.push(w);
  }
  for (const w of dress) {
    const c = d.optCat.get(w) ?? catOf.get(w);
    if (c == null) continue;
    if (c === RIMS) { look.rim = w; continue; }
    if (c === RIMS_REAR) { look.rimR = w; continue; }
    const fx = d.geo[c]?.[w]?.effects || {}, label = String(d.labels[w] || names.get(w) || ''), grp = d.catGroup.get(c) || '', code = codeOf(d, w, d.labels[w] ? label : names.get(w));
    let coloured = false, empty = null;
    for (const src of [fx.cabinPaint, fx.wheelPaint, fx.wheelSurface]) {
      if (!src) continue;
      for (const [r, zs] of Object.entries(src.slots || {})) for (const z of zs) look.zones[z] = r;
      for (const [r, k] of Object.entries(src.regions || {})) if (k != null || !(r in look.regions) || !names.has(w)) look.regions[r] = k;
      const hues = Object.entries(src.colours || {});
      for (const [k, h] of hues) { look.colours[k] = hues.length === 1 && code || String(h).toLowerCase(); coloured = true; }
      Object.assign(look.finishes, src.finishes || {});
      if (src.regions && !Object.keys(src.finishes || {}).length && !hues.length && !code && Object.values(src.regions).every(k => k == null) && finishByName(d, label)) empty = Object.keys(src.regions);      // only its name says what it is: below
      else if (src.regions) {
        coloured = true;
        // a place without a colour although the name or the swatch has its code: stitching stayed as it was whatever was picked
        const bare = !hues.length && code && !/body colou?r|body paint/i.test(label) ? Object.entries(src.regions).filter(([, k]) => k == null).map(([r]) => r) : [];
        // half told (`partial`): the option names one of its list's places, and the bumper stayed as it was under Anodized Red but not under Black Plastic
        const ks = [...new Set(Object.values(src.regions))];
        if (d.geo[c]?.[w]?.partial && ks.length === 1 && ks[0] != null && names.has(w)) for (const r of regionsOf(c)) if (!(r in src.regions)) look.regions[r] = ks[0];
        if (bare.length) { look.colours['w' + w] = code; for (const r of bare) look.regions[r] = 'w' + w; }
      }
      if (coloured || Object.keys(src.finishes || {}).length) told.set(w, {regions: [...new Set([...Object.keys(src.regions || {}), ...(src.regions && d.geo[c]?.[w]?.partial ? regionsOf(c) : [])])], keys: [...hues.map(([k]) => k), ...Object.keys(src.finishes || {})]});
    }
    for (const n of Object.keys(fx.wheelPaint?.colours || {})) painted.add(n);
    for (const [n, sp] of Object.entries(fx.wheelSurface?.specular || {})) {
      const hx = /#([0-9a-f]{6})/i.exec(label)?.[1] || sp?.high_spec;
      if (HEX6.test(hx || '')) { shine.set(n, {hex: hx.toLowerCase(), own: Number(d.opts?.factory?.[c]) !== w}); coloured = true; told.set(w, {regions: [], keys: [n]}); }
    }
    Object.assign(look.meshPaint, fx.paint || {});
    for (const [asset, zm] of Object.entries(fx.partZoneMaps || {})) if (zm?.slots) look.partZones[asset] = zm.slots;
    for (const x of wheelFx(d, c, w)) if (x.property === 'rideHeight') ride[`${x.axle}:rideHeight`] = x; else effects.push(x);
    for (const [k, f] of Object.entries(fx.tyreSurfaces || {})) if (/^(rear_)?(sidewall|tread)$/.test(k) && d.files.has(f)) (look.surf ||= {})[k] = f;
    // the body livery first; patterns are tints, not drawn
    if (grp !== 'livery.liveries.patterns') for (const x of fx.decals || []) if (d.files.has(x.asset)) look.decals[grp === 'livery.liveries.body_livery' ? 'unshift' : 'push']({...x, group: grp});
    if (coloured) continue;
    // no colour in its data: by its name, on its category's regions
    const fin = byName(d, c, label);
    let k = null;
    if (fin) { k = 'w' + w; look.colours[k] = fin.hex; if (fin.f) look.finishes[k] = fin.f; }
    else if (/secondary body paint/i.test(label)) k = LAYER.S;
    else if (/tertiary body paint/i.test(label)) k = LAYER.T;
    else if (/primary body paint|·\s*painted\s*$|^painted$|^(.* · )?body colou?r · default$/i.test(label)) k = LAYER.P;
    const rs = k ? empty || regionsOf(c) : [];
    for (const r of rs) look.regions[r] = k;
    const one = fin && (c === CALIPER ? CALIPER_KEY : /^wheel rim ([123]) (?:colou?r|paint type)$/i.exec(d.catLabel.get(c) || '')?.[1]) || null;      // lists that paint a colour and not a place
    if (one) { if (!/paint type$/i.test(d.catLabel.get(c) || '')) look.colours[one] = fin.hex; if (fin.f) look.finishes[one] = fin.f; }
    if (k) told.set(w, {regions: rs, keys: one ? [one] : [], near: !!fin?.near});
    if (k && !rs.length && /^body\.roof/.test(grp) && /roof material/i.test(d.catLabel.get(c) || '')) { look.meshKeys.roof = k; told.get(w).keys.push(k); }
  }
  for (const [w, t] of told) { const c = d.optCat.get(w) ?? catOf.get(w); t.blank = !hasColour(d, c, w, d.labels[w] || names.get(w)); }
  // a rim zone's highlight ("Specular Colour") is its colour only where the car gives that zone no paint of its own. It used to take the
  // paint's place whenever its word came later: zone 2 of the '90 Elegy stayed grey whatever was picked. One picked for the build tints the shine
  for (const [n, x] of shine) if (!painted.has(n)) look.colours[n] = x.hex; else if (x.own) look.specs[n] = x.hex;
  // the body paint: the factory's, then the paint words', then the colour picked to preview
  const fp = d.index.paint?.[d.asset] || {};
  for (const [k, h] of Object.entries(fp)) if (h && LAYER[k]) look.colours[LAYER[k]] = String(h).replace('#', '').toLowerCase();
  look.factoryP = fp.P || 'c8c8c8';
  look.colours[LAYER.P] ||= look.factoryP;
  for (const [layer, x] of Object.entries(savedPaint(d, words))) {
    const key = LAYER[layer];
    if (!key) continue;
    if (x.hex) look.colours[key] = x.hex;
    if (x.f) look.finishes[key] = x.f;
    if (x.fx) look.coats[key] = x.fx;
    if (x.spec) look.specs[key] = x.spec;
  }
  const dr = doors(d, words);
  if (dr) {
    if (dr.all) for (const z of [59, 60, 63, 64]) look.zones[z] ||= '87c4912b';
    Object.assign(look.zones, dr.z); Object.assign(look.regions, dr.r);
    Object.assign(look.colours, dr.colours); Object.assign(look.finishes, dr.finishes); Object.assign(look.coats, dr.coats);
    if (dr.off.length) look.off = dr.off;
  }
  const want = String(paint?.hex || '').replace('#', '').toLowerCase();
  if (HEX6.test(want)) {
    const p = PREVIEW[paint.finish] || PREVIEW.gloss;
    look.colours[LAYER.P] = want; look.finishes[LAYER.P] = p.f; look.coats[LAYER.P] = p.fx; delete look.specs[LAYER.P];
  }
  look.fit = {f: fitOf(ride, 'front'), r: fitOf(ride, 'rear')};
  look.fx = effects;
  look.tints = tints(d, words);
  look.rimZones = d.index.rimZones || {};
  return look;
}

// ---- a part of another car, drawn from that car's files on this body's mount of the same name (Save Garage's Merge)
const KEEP_SHOWN = ['bodyshell', 'chassis', 'interior'];
function lend(d, dd, x, out) {
  const c = dd?.optCat.get(x.w), e = c != null ? dd.geo[c]?.[x.w] : null;
  const decals = (e?.effects?.decals || []).filter(q => q?.asset && dd.files.has(q.asset));
  if (!e?.pieces?.length && !decals.length) { out.unknown.push(x.name || x.w.toString(16).padStart(8, '0')); return; }
  for (const q of [...decals].reverse()) out.look.decals.unshift({...q, group: dd.catGroup.get(c) || '', from: x.from});
  for (const p of e.pieces || []) {
    if (!p?.asset) continue;
    const at = source(dd, p.asset);
    if (at) out.pieces.push({...at, mount: p.mount, matrix: p.matrix || null, asset: p.asset, parentMount: p.parentMount || null, from: x.from,
      grp: `${x.from}:${x.w}:${p.mount}`, donor: {url: `mm-hq/${dd.asset}.glb`}, whole: /^(chassis|bodyshell|body_storage)$/.test(p.mount || '')});
    else out.missing.add(p.asset + '.glb');
  }
  // what every part of this car's own list takes off the body (the stock splitter, the stock pipes) goes as well
  if (e.pieces?.length) {
    let stock = null;
    for (const o of Object.values(d.geo[x.cat] || {})) if (o?.pieces?.length) { const h = new Set(o.hide || []); stock = stock ? stock.filter(n => h.has(n)) : [...h]; }
    out.hidden.push(...(stock || []).filter(n => !KEEP_SHOWN.includes(String(n).split('@')[1]) && !out.hidden.includes(n)));
  }
  for (const [asset, zm] of Object.entries(e.effects?.partZoneMaps || {})) if (zm?.slots) out.look.partZones[asset] = zm.slots;
}

// ---- one part by itself, for the small preview -> {asset files, look} or {swatch} or null (nothing to see)
export function partSpec(d, cat, w) {
  if (!d) return null;
  if (cat === RIMS || cat === RIMS_REAR) {
    const f = `rim_${cat === RIMS_REAR ? d.game?.rimr?.[w] ?? w : w}.glb`;
    return d.files.has(f) ? {pieces: [{src: {url: 'mm-hq/' + f}, asset: f.slice(0, -4), mount: ''}], look: buildSpec(d, []).look} : {lack: true};
  }
  const c = d.optCat.get(w) ?? cat, e = d.geo[c]?.[w], want = (e?.pieces || []).filter(p => p?.asset);
  if (want.length) {
    const pieces = want.map(p => ({...source(d, p.asset), asset: p.asset, mount: p.mount, matrix: p.matrix || null, parentMount: p.parentMount || null})).filter(p => p.src);
    return pieces.length ? {pieces, look: buildSpec(d, [{cat: c.toString(16), word: w.toString(16), name: ''}]).look} : {lack: true};
  }
  const colours = Object.values(e?.effects?.cabinPaint?.colours || e?.effects?.wheelPaint?.colours || {});
  const hex = HEX6.test(colours[0] || '') ? colours[0] : finishByName(d, d.labels[w])?.hex;
  return hex ? {swatch: '#' + hex} : null;
}

const hex8 = w => (w >>> 0).toString(16).padStart(8, '0');
// ---- why a pick doesn't look as it should: {word: reason}, for the page to say. Colours and finishes, and parts whose files are not here
//   file    its 3D file isn't in the pack            data   this car's files don't know it
//   wheel   the car's wheel is one piece             place  this car has no spot that takes this colour
//   carrier only on a part that isn't on (sports seats, a roll cage)
//   hue     the game's data gives no colour for it, only a name or a number: the stock colour stays
//   near    only the colour's name is known: a near colour is shown
//   flip    the paint changes its colour with the angle: shown in one colour
const TINTED = /respray|colou?r|finish|stitch|caliper|livery|sticker|paint|tint/i;
// needs: word -> the places (regions) its colour goes to; whether they are on this car only its loaded shapes know: `seated`
function whys({d, words, catOf, names, look, told, lack, front, rear, fac}, needs) {
  const out = {};
  const one = new Set((d.parts.unfittedRims?.[RIMS] || []).map(x => x >>> 0));
  for (const w of words) {
    if (!names.has(w)) continue;
    const c = d.optCat.get(w) ?? catOf.get(w), h = hex8(w), e = d.geo[c]?.[w], t = told.get(w), label = `${d.catLabel.get(c) || ''}`, grp = d.catGroup.get(c) || '';
    if (c === RIMS || c === RIMS_REAR) { const x = c === RIMS ? front : rear; if (x != null && x !== Number(fac[c])) { if (one.has(x)) out[h] = 'wheel'; else if (!d.files.has(`rim_${x}.glb`)) out[h] = 'file'; } continue; }
    if ((e?.pieces || []).some(p => p?.asset && !source(d, p.asset))) { out[h] = 'file'; continue; }
    if (lack.includes(h)) { out[h] = (e?.effects?.decals || []).length ? 'file' : 'data'; continue; }
    const m = d.paintMap.get(w);
    if (m) { if (m[1] === 0 && /pearl|shift|flip/i.test(d.game.paint.fin?.[m[2]]?.[0] || '')) out[h] = 'flip'; continue; }
    if (e?.pieces?.length || (e?.hide || []).length || (e?.effects?.decals || []).length || d.doorMap.has(w) || ['fit', 'tint', 'kit', 'zone', 'neon', 'bulb', 'hand'].some(k => d.game?.[k]?.[w] != null)) continue;
    if (Number(fac[c]) === w || !TINTED.test(label) || /tint/i.test(label)) continue;
    if (/wheels\./.test(grp) && !t) { if (!e) out[h] = 'hue'; continue; }
    if (!t || t.blank) { out[h] = 'hue'; continue; }
    if (!t.regions.length && !t.keys.length) { out[h] = /^wheels\./.test(grp) ? 'hue' : 'place'; continue; }
    if (t.regions.length) needs[h] = t.regions; else if (look.meshKeys.roof && t.keys.includes(look.meshKeys.roof)) needs[h] = ['roof'];
    if (c === CALIPER && !look.regions.calipers) { out[h] = 'place'; continue; }
    if (t.near) out[h] = 'near';
  }
  return out;
}
// the reasons once the car is loaded. here: the places its shapes have; a colour with none of its own among them doesn't show
export function seated(d, spec, here) {
  const out = {...spec.why};
  for (const [w, rs] of Object.entries(spec.needs)) if (!rs.some(r => here.has(r))) out[w] = rs.some(r => d.regs.zoned.has(r)) ? 'carrier' : 'place';
  return out;
}

// ---- the whole spec. picks: [{cat, word, name}], paint: {hex, finish} | null (the preview colour)
// -> {body, pieces, hidden, look, missing: [files not on this PC], unknown: [picks this car has no 3D data for],
//     why: {word: reason} (`whys`), needs: {word: [places]} (`seated`)}
// donors: model -> the makeCar() data of a car that lends a part (a pick with 'from'), or null when its files are not here
export function buildSpec(d, picks, paint = null, donors = {}) {
  const {words, byCat, names, lent} = resolveWords(d, picks), catOf = new Map([...byCat].map(([c, w]) => [w, c]));
  const told = new Map(), look = makeLook(d, words, byCat, paint, names, told);
  const calipers = byCat.has(CALIPER) && look.colours[CALIPER_KEY];
  const pieces = [], hidden = [], missing = new Set(), unknown = [], lack = [], owners = {};       // owners: asset -> the part it is of
  for (const w of words) {
    const c = d.optCat.get(w) ?? catOf.get(w), e = c != null ? d.geo[c]?.[w] : null;
    for (const p of e?.pieces || []) {
      if (!p?.asset) continue;
      const at = source(d, p.asset);
      owners[p.asset] ||= {cat: c, word: w};
      if (at) pieces.push({...at, mount: p.mount, matrix: p.matrix || null, asset: p.asset, parentMount: p.parentMount || null}); else missing.add(p.asset + '.glb');
    }
    hidden.push(...(e?.hide || []));
    const G = d.game || {};
    const known = d.optCat.has(w) || c === RIMS || c === RIMS_REAR || e || d.paintMap.has(w) || d.doorMap.has(w) || told.get(w)?.regions.length || told.get(w)?.keys.length || ['fit', 'tint', 'kit', 'zone', 'neon', 'bulb', 'hand'].some(k => G[k]?.[w] != null);
    const stickers = (e?.effects?.decals || []).filter(q => q?.asset);
    if (!known && names.has(w)) { unknown.push(names.get(w) || hex8(w)); lack.push(hex8(w)); }
    else if (names.has(w) && stickers.length && !e.pieces?.length && !stickers.some(q => d.files.has(q.asset))) lack.push(hex8(w));
  }
  for (const x of lent) lend(d, donors[x.from], x, {pieces, hidden, missing, unknown, look});
  // a ride height this car's own files say nothing of (it came with a suspension kit): its name holds the number
  for (const [w, n] of names) {
    const m = d.optCat.has(w) ? null : /(combined|front|rear) ride height ([-+]?\d+(?:\.\d+)?)/i.exec(n);
    if (m) for (const k of m[1][0].toLowerCase() === 'c' ? ['f', 'r'] : [m[1][0].toLowerCase()]) look.fit[k] = {rideHeight: +m[2]};
  }
  // rims: an option's model is rim_<word>.glb; the stock ones are part of the body. A car with a rear list of its own
  // takes the front pick in front and the rear pick behind
  const fac = d.opts.factory || {}, front = look.rim != null && look.rim !== Number(fac[RIMS]) ? look.rim : null;
  let rear = front;
  if (look.rimR != null) rear = look.rimR === Number(fac[RIMS_REAR]) ? null : d.game?.rimr?.[look.rimR] ?? look.rimR;
  const addRim = (w, corners) => {
    if (w == null) return;
    // rims the files say don't go on this body: its wheel is one piece, tyre and rim, and the new rim would be drawn over it
    if ((d.parts.unfittedRims?.[RIMS] || []).some(x => x >>> 0 === w >>> 0)) { if (!unknown.includes('Mâm')) unknown.push('Mâm'); return; }
    const f = `rim_${w}.glb`;
    if (!d.files.has(f)) { missing.add(f); return; }
    for (const c of corners) pieces.push({src: {url: 'mm-hq/' + f}, mount: 'wheel_' + c, matrix: null, rim: c, asset: `rim_${w}`, rimWord: w});
  };
  addRim(front, ['lf', 'rf']); addRim(rear, ['lr', 'rr']);
  if (calipers) for (const p of pieces) if (/^caliper_/.test(p.mount || '')) { look.partZones[p.asset] = {...look.partZones[p.asset], calipers: [CALIPER_ZONE]}; look.regions.calipers = CALIPER_KEY; }
  const needs = {}, why = whys({d, words, catOf, names, look, told, lack, front, rear, fac}, needs);
  const rims = {f: {cat: RIMS, word: front ?? fac[RIMS]}, r: look.rimR != null ? {cat: RIMS_REAR, word: look.rimR} : {cat: RIMS, word: front ?? fac[RIMS]}};
  return {body: {url: `mm-hq/${d.asset}.glb`}, pieces, hidden, look, missing: [...missing], unknown, why, needs, owners, rims, on: byCat};
}

// the list a panel of the car's own body belongs to: the one whose parts take it off. null: no list changes it
export function panelCat(d, name) {
  if (!d.panels) {
    const n = new Map();                                   // panel -> list -> how many of its parts hide it
    for (const [c, list] of Object.entries(d.geo)) for (const e of Object.values(list || {})) for (const h of e?.hide || []) {
      const m = n.get(h) || n.set(h, new Map()).get(h);
      m.set(c, (m.get(c) || 0) + 1);
    }
    const all = c => Object.keys(d.geo[c]).length;
    d.panels = new Map([...n].map(([h, m]) => [h, Number([...m].sort((a, b) => b[1] / all(b[0]) - a[1] / all(a[0]) || a[0] - b[0])[0][0]) >>> 0]));
  }
  return d.panels.get(name) ?? null;
}

// what needs the car put together again when it changes; anything else is a recolour
export const buildKey = s => JSON.stringify([s.body, s.pieces, s.hidden, s.look.fit, s.look.fx, s.look.off || null, s.look.tints?.neon || null]);
