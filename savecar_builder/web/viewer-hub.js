// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: window.CarViewer3D, the one 3D view the page talks to. High-quality (mm-hq) cars go to Save Garage's own
// viewer (viewer-hq.js); SixNG and single .glb files, and every car on a Save Garage before 1.59.0, to the old one
// (viewer-legacy.js). Each keeps its own canvas; only one is on show.
import {HQView} from './web/viewer-hq.js';
import {LegacyViewer} from './web/viewer-legacy.js';
import {PartView} from './web/viewer-part.js';
import {Picker} from './web/viewer-pick.js';
import {zoneOf} from './web/zones.js';

let Showroom = null;
try {
  const m = await import('/sg/viewer3d.js');
  if (typeof m.Showroom?.prototype.loadHQ === 'function') Showroom = m.Showroom;
} catch (e) { console.warn('Save Garage viewer:', e); }

let KeptView = null;
if (Showroom) try { ({KeptView} = await import('./web/viewer-kept.js')); } catch (e) { console.warn('Save Garage garage3d.js:', e); }

const picksOf = named => (named || []).map(s => ({cat: s.cat || '', word: s.word, name: [s.label, s.name].filter(Boolean).join(': '), from: s.from || '', quiet: !!s.quiet}));

class CarViewer {
  mount(container, statusEl, onState) {
    this.statusEl = statusEl;
    this.onState = onState || (() => {});
    container.replaceChildren();
    [this.hqHost, this.oldHost, this.keptHost] = ['hq', 'old', 'kept'].map(k => {
      const d = document.createElement('div');
      d.dataset.view = k; d.style.cssText = 'position:absolute;inset:0'; d.hidden = true;
      container.appendChild(d);
      return d;
    });
    if (getComputedStyle(container).position === 'static') container.style.position = 'relative';
    if (statusEl) statusEl.onclick = () => { if (this.details?.length) { this.open = !this.open; this.showStatus(); } };
    this.seq = 0; this.active = null; this.hq = null; this.old = null; this.kept = null;
    this.picker = new Picker(container, () => this.active === 'hq' ? this.hq.scene() : this.active === 'kept' ? this.kept.scene() : this.active === 'old' ? this.old.scenery() : null,
      p => this.active === 'hq' ? this.hq.partOf(p) : {}, part => this.emit('part', {part}), part => this.emit('point', {part}));
    this.words = []; this.named = []; this.text = ''; this.details = [];
    this.on = {
      status: (t, d) => this.setStatus(t, d), state: (s, x) => this.emit(s, x),
      quality: () => this.quality, lowered: q => { this.quality = q; this.backdrop = 'light'; this.emit('quality', {quality: q}); },
      backdrop: () => this.backdrop, steer: () => this.steer || 0,
      paint: hex => { const el = document.getElementById('paintCol'); if (el && !this.paint) el.value = hex; },
      spin: on => { this.spin = on; this.emit('spin', {on}); }};
  }
  setStatus(text, details = []) { this.text = text; this.details = details; this.open = false; this.showStatus(); }
  showStatus() {
    if (!this.statusEl) return;
    const tr = window.I18N?.status || (s => s);
    this.statusEl.textContent = tr(this.open ? [this.text, ...this.details].join('\n') : this.text);
    this.statusEl.style.whiteSpace = this.open ? 'pre-line' : '';
    this.statusEl.style.cursor = this.details.length ? 'pointer' : '';
    this.statusEl.title = this.details.length ? tr('Bấm để xem danh sách') : '';
  }
  emit(state, extra) {
    if (state === 'ready') { this.picker.clear(); this.picker.apply(); }     // the car was put together anew
    this.onState({state, ...extra});
  }
  hidePart(key) { this.picker.hide(key); }
  showHidden() { this.picker.showAll(); }
  hiddenParts() { return this.picker.hidden.size; }
  closePick() { this.picker.clear(); }
  // the view that draws with Save Garage's viewer and has a car on show; the old one can't do what follows
  live() { const v = this.active === 'hq' || this.active === 'kept' ? this[this.active] : null; return v?.viewer?.vehicle && !this.pending ? v : null; }
  // the camera goes to a part of the build and the part lights up. p: {cat, word, from} as activeSelections has them, text: its names,
  // for a place to look at when the 3D has no shape of it -> whether it moved
  focusPart(p) {
    const view = this.live(); if (!view) return false;
    const boxes = this.picker.show(q => p.from ? q.word === p.word && q.from === p.from : !q.from && !!p.cat && q.cat === p.cat), zone = zoneOf(p.text);
    return view.goTo(boxes.length && !zone.startsWith('wheel') ? view.flight.place(boxes[0]) : view.flight.zone(zone));
  }
  leavePart() { this.live()?.flight.back(); }
  // a picture of the same car with other parts, from where the camera is now; then the build is put back.
  // null: there is no such view, or the page asked for something else meanwhile
  async shotOf(words, named) {
    const view = this.live(); if (!view) return null;
    const mine = this.asked, keep = [this.words, this.named], paint = view.paint;
    let pic = null;
    view.flight.stop(); view.motion?.still(); this.picker.clear();
    view.paint = null;                                        // a colour tried on is not the stock car's
    try { if (await this.put(words, named) && mine === this.asked && this.live() === view) pic = view.shot(); }
    finally { if (view.paint === null) view.paint = paint; }
    if (mine !== this.asked) return null;
    await this.put(...keep);
    return mine === this.asked && this.live() === view ? pic : null;
  }

  async loadModel(model, words = [], named = []) {
    const seq = ++this.seq;
    this.asked = (this.asked || 0) + 1;
    if (model !== this.model) this.picker.reset();
    if (model !== this.model) this.paint = null;             // a preview colour is for the car it was tried on
    this.model = model; this.words = words; this.named = named;
    this.pending = true;
    let meta;
    this.setStatus(`Đang kiểm tra 3D cho ${model}...`);
    try {
      const r = await fetch('/api/3d/meta?brief=1&m=' + encodeURIComponent(model));
      if (!r.ok) throw new Error('HTTP ' + r.status);
      meta = await r.json();
    } catch (e) {
      if (seq !== this.seq) return false;
      this.pending = false;
      this.show(null);
      this.setStatus('Không tải được dữ liệu 3D.');
      this.emit('error', {model, message: 'Không tải được dữ liệu 3D.'});
      return false;
    }
    if (seq !== this.seq) return false;
    this.pending = false;
    if (meta.format === 'kept' && KeptView) { this.show('kept'); return this.kept.load(model, picksOf(this.named)); }
    if (!meta.has_glb || meta.format === 'kept') {
      this.show(null);
      this.setStatus(`Chưa có file 3D cho ${model}`);
      this.emit('missing', {model});
      return false;
    }
    if (meta.format === 'mm-hq' && Showroom) {
      this.show('hq');
      return this.hq.load(model, picksOf(this.named));
    }
    try { this.show('old'); }
    catch (e) {
      console.error(e);
      this.old = null; this.show(null);
      this.setStatus('Không mở được 3D. Hãy bật WebGL (tăng tốc phần cứng) trong trình duyệt.');
      this.emit('error', {model, noFile: true, message: 'Không mở được 3D. Hãy bật WebGL (tăng tốc phần cứng) trong trình duyệt.'});
      return false;
    }
    const ok = await this.old.loadModel(model, this.words, this.named);
    if (ok && seq === this.seq && meta.format === 'mm-hq') this.setStatus(this.text + ' · Cần Save Garage 1.59.0 trở lên để xem 3D đúng');
    return ok;
  }
  // which of the two is on show (null: neither)
  show(which) {
    if (which === 'hq') this.hq ||= new HQView(this.hqHost, Showroom, this.on);
    if (which === 'kept') this.kept ||= new KeptView(this.keptHost, Showroom, this.on);
    if (which === 'old' && !this.old) { this.old = new LegacyViewer(); this.old.mount(this.oldHost, {set textContent(t) { hub.setStatus(t); }}, e => this.emit(e.state, e)); }
    if (which !== 'old' && this.old) this.old.loadSeq++;     // a car it still loads is not wanted any more
    this.active = which;
    this.hqHost.hidden = which !== 'hq'; this.oldHost.hidden = which !== 'old'; this.keptHost.hidden = which !== 'kept';
    if (which !== 'kept') this.kept?.close();
    if (which !== 'hq') this.hq?.close();
    this.old?.setActive(which === 'old');
    if (which === 'hq') { this.hq.paint = this.paint || null; this.hq.setSpin(this.spin); }
    if (which === 'kept') { this.kept.paint = this.paint || null; this.kept.setSpin(this.spin); }
    if (which === 'old') { this.old.manualPaintHex = this.paint?.hex || ''; this.old.manualPaintFinish = this.paint?.finish || 'gloss'; this.old.setAutoRotate(this.spin); }
  }
  applyBuild(words = [], named = []) { this.asked = (this.asked || 0) + 1; return this.put(words, named); }
  put(words, named) {
    this.picker.leave(); this.picker.dark(false);             // it shares the shapes of the parts that may go now
    this.words = words; this.named = named;
    if (this.pending) return null;                          // the car being opened takes these picks
    if (this.active === 'hq') return this.hq.apply(picksOf(named));
    if (this.active === 'kept') return this.kept.apply(picksOf(named));
    if (this.active === 'old') return this.old.applyBuild(words, named);
    return null;
  }
  applyWords(words) { return this.applyBuild(words, this.named); }
  sourcesChanged() { this.hq?.sourcesChanged(); this.kept?.sourcesChanged(); this.old?.partCache.clear(); }

  // one part by itself in the small window, or the whole car without a word. part: {model, cat, word}; -> 'shown' | 'colour' | 'lack' | 'none' | 'old' (a newer one is asked)
  previewPart(host, part) {
    if (!Showroom) return Promise.resolve('none');
    this.hq ||= new HQView(this.hqHost, Showroom, this.on);      // for its data only: what is on show stays
    this.part ||= new PartView(host, Showroom, m => this.hq.data(m));
    return this.part.show(part);
  }
  closePart() { this.part?.close(); }
  // a whole build of any car in a window of its own, next to the car on show, in the same quality and before the same background.
  // words: all its parts as hex. -> 'shown' | 'lack' (no 3D files that can be read) | 'none' (this Save Garage can't draw it)
  async previewBuild(host, model, words) {
    if (!Showroom) return 'none';
    this.hq ||= new HQView(this.hqHost, Showroom, this.on);      // for its data only: what is on show stays
    if (!this.build) {
      const box = document.createElement('div'), quiet = () => {};
      box.style.cssText = 'position:absolute;inset:0';
      host.replaceChildren(box);
      this.build = new HQView(box, Showroom, {status: quiet, state: quiet, paint: quiet, spin: quiet, quality: this.on.quality, backdrop: this.on.backdrop, lowered: q => { this.on.lowered(q); this.build?.setBackdrop(); }});
      this.build.data = m => this.hq.data(m);
    }
    return await this.build.load(model, words.map(w => ({word: w, cat: '', name: '', from: '', quiet: true}))) ? 'shown' : 'lack';
  }
  // livery: the word of its livery, if it wears one -> whether something of the build on show is not in the 3D files
  buildLacks(livery) {
    const s = this.build?.now?.spec;
    return !!s && (s.missing.length > 0 || !!livery && !s.look.decals.some(d => d.group === 'livery.liveries.body_livery'));
  }
  closeBuild() { const b = this.build; this.build = null; if (b) { b.close(); b.dispose(); b.host.remove(); } }      // its graphics memory is given back

  setCamera(name) { if (this.active === 'hq' || this.active === 'kept') this[this.active].setCamera(name); else if (this.active === 'old') this.old.setCamera(name); }
  // what stands behind the car; the old viewer has none
  setBackdrop(kind) { this.backdrop = kind; this.hq?.setBackdrop(); this.kept?.setBackdrop(); }
  // the front wheels, for looking: 1 right, -1 left, 0 straight; and whether those of the car on show can be turned
  setSteer(to) { this.steer = to; const m = this.hq?.motion; if (m) { if (this.active === 'hq') m.steerTo(to); else m.held = m.steer = to; } }
  steers() { return this.active === 'hq' && !!this.hq.motion?.steers; }
  hasBackdrops() { return this.hasQuality() && !this[this.active].plain; }
  hasQuality() { return this.active === 'hq' || this.active === 'kept'; }
  setQuality(q) { this.quality = q; this.hq?.setQuality(q); this.kept?.setQuality(q); }
  setAutoRotate(on) { this.spin = !!on; if (this.active === 'hq' || this.active === 'kept') this[this.active].setSpin(on); else if (this.active === 'old') this.old.setAutoRotate(on); }
  setPreviewPaint(hex, finish = 'gloss') {
    this.paint = hex ? {hex, finish} : null;
    if (this.active === 'hq' || this.active === 'kept') this[this.active].setPaint(this.paint);
    else if (this.active === 'old') this.old.setPreviewPaint(hex, finish);
  }
  // the page clears it right before applyBuild or on its own; the old viewer repaints at once, the new one is asked
  clearManualPaint() {
    const had = this.paint;
    this.paint = null;
    if (this.active === 'hq' || this.active === 'kept') { if (had) this[this.active].setPaint(null); }
    else if (this.active === 'old') this.old.clearManualPaint();
  }
}

const hub = window.CarViewer3D = new CarViewer();
window.dispatchEvent(new CustomEvent('carviewer3d-ready'));
