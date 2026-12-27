// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: cars that only Save Garage's own kept models can show (kept.py), drawn by Save Garage's viewer from the list
// its garage3d.js makes. The car is one of the game's configurations; a picked part shows when its model was kept too.
import {HQView} from './viewer-hq.js';
import {readGarage, assemble} from '/sg/garage3d.js';

// the manifest's car with only the files that are here, so that Save Garage's list takes, piece by piece, the detail that was
// kept: an edited car opened at High leaves its body and pieces in high detail only
export function onlyHere(car, files) {
  const at = new Set(files), ok = x => !!x && at.has(x.file), c = {...car, pieces: {}, configurations: {}, decals: {}};
  for (const [k, p] of Object.entries(car.pieces || {})) c.pieces[k] = ok(p.hd) ? p : {...p, hd: undefined};
  for (const [k, d] of Object.entries(car.decals || {})) c.decals[k] = ok(d.hd) ? d : {...d, hd: undefined};
  for (const [n, x] of Object.entries(car.configurations || {})) c.configurations[n] = ok(x.hd) ? x : {...x, hd: undefined};
  if (!car.hdcar?.body?.length || !car.hdcar.body.every(ok)) delete c.hdcar;
  return c;
}

export class KeptView extends HQView {
  async data(model) {
    const r = await fetch('/api/3d/kept?m=' + encodeURIComponent(model));
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const j = await r.json(), base = new URL(j.base, location.href).href;
    return {...j, model, base, have: new Set(j.files.map(f => base + f)), car: this.read(j, base)};
  }
  read(j, base) {
    const v = Object.fromEntries(Object.entries(j.manifest.vehicles).map(([h, c]) => [h, onlyHere(c, j.files)]));
    return Object.values(readGarage({...j.manifest, vehicles: v}, base))[0];
  }
  // a pick this car's kept models can show: all pieces of the part, or its stickers (a livery may be stickers alone)
  shows(d, p) {
    const here = f => !!f && d.have.has(f.url), m = !p.from && d.car.mods[p.word], v = d.car.tiers.web.pieces, s = d.car.decals[p.word];
    return !!m && (m.pieces.length || s) && m.pieces.every(k => v[k] && (here(v[k].src) || v[k].hd)) && (!s || here(s.src) || here(s.hd)) && !!(d.car.hdcar || d.car.tiers.web.body.every(here));
  }
  async draw({model, picks}, signal, current) {
    const same = this.shown?.model === model;
    if (!same) { this.flight?.forget(); this.on.status(`Đang tải ${model}...`); this.on.state('loading', {model}); }
    if (this.kept?.model !== model) this.kept = null;
    const d = this.kept ||= await this.data(model);
    if (!current()) return false;
    if (!d.car) throw new Error('manifest.json');
    const here = f => d.have.has(f.url), mods = {};
    for (const p of picks || []) if (this.shows(d, p)) mods[d.car.mods[p.word].slot] = p.word;
    // another part than the configuration's: from the pieces, as the whole-car file can't change
    const asm = assemble(d.car, d.config, 'hd', {mods});
    const files = asm.files.filter(f => here(f.src)), key = files.map(f => f.src.url).join() + asm.hidden.join();
    if (!same || this.shown.key !== key) {
      await this.view().loadAssembly({...asm, files}, {signal, keepView: same});
      this.shown = {model, key}; this.stage = model;
      if (!current()) return false;
    }
    // the body paint of the build (its list, 'Vehicle Paint Colour', has the colour in the name), else the configuration's
    const hex = (picks || []).map(p => p.cat === 'fdb508cb' && p.name.match(/#[0-9A-F]{6}/i)?.[0]).find(Boolean) || asm.paint;
    this.view().setPaint(this.paint?.hex || hex || null);
    this.surface();
    if (hex) this.on.paint(hex.toLowerCase());
    const left = asm.files.length - files.length;
    this.on.status(`${model} · Mẫu 3D lấy từ Save Garage trên máy này` + (left ? ` · Thiếu ${left} chi tiết 3D` : ''));
    this.on.state('ready', {model, format: 'kept', strays: []});
    return true;
  }
  partOf() { return {}; }
  sourcesChanged() { this.kept = null; if (this.shown) this.shown.key = ''; }
}
