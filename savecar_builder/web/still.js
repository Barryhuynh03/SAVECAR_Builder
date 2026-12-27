// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// Smooth edges in the workshop. Save Garage's viewer draws a picture that stands still again 8 or 16 times, each time moved by a part of a pixel, and shows
// the average (viewer3d.js, aaKick). It can't where a room is drawn our own way (backdrops.js, Glow): the same is done here for those.
import * as THREE from 'three';

const halton = (i, b) => { let f = 1, x = 0; while (i > 0) { f /= b; x += f * (i % b); i = Math.floor(i / b); } return x; };

export class Still {
  // draw(camera, target): one picture of the view into target
  constructor(viewer, draw) { this.v = viewer; this.draw = draw; this.n = 0; this.timer = this.raf = 0; this.off = false; this.slow = 700; }

  stop() { clearTimeout(this.timer); cancelAnimationFrame(this.raf); this.timer = this.raf = 0; }
  // a plain picture was drawn: if nothing moves for a moment, the smooth one follows
  kick() {
    this.stop(); this.n = this.last = 0;
    if (this.off || this.v.quality === 'simple' || this.v.raf) return;
    this.timer = setTimeout(() => { this.timer = 0; this.raf = requestAnimationFrame(() => this.step()); }, 120);
  }

  targets(r) {
    const {x: w, y: h} = r.getDrawingBufferSize(new THREE.Vector2());
    if (this.one?.width === w && this.one.height === h) return [w, h];
    this.one?.dispose(); this.all?.dispose();
    this.one = new THREE.WebGLRenderTarget(w, h, {type: THREE.HalfFloatType, depthBuffer: false});
    this.one.isXRRenderTarget = true; this.one.texture.colorSpace = THREE.SRGBColorSpace;      // the renderer takes it for the screen: tone mapping, screen colours
    this.all = new THREE.WebGLRenderTarget(w, h, {type: THREE.HalfFloatType, depthBuffer: false});
    if (!this.quad) {
      this.mat = new THREE.ShaderMaterial({uniforms: {t: {value: null}, k: {value: 1}}, depthTest: false, depthWrite: false, toneMapped: false, premultipliedAlpha: true,
        vertexShader: 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
        fragmentShader: 'uniform sampler2D t; uniform float k; varying vec2 v; void main() { gl_FragColor = texture2D(t, v) * k; }'});
      this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.mat); this.quad.frustumCulled = false; this.eye = new THREE.Camera();
    }
    return [w, h];
  }

  step() {
    this.raf = 0;
    const v = this.v, r = v.renderer, cam = v.camera;
    if (!r || v.lost || v.disposing || this.off || document.visibilityState === 'hidden') return;
    const now = performance.now();
    if (this.last && now - this.last > this.slow) { this.off = true; return v.render(); }      // this machine draws the room too slowly: the page must not hang over a finer picture
    this.last = now;
    const N = v.quality === 'hd' ? 16 : 8, clear = r.autoClear, shadows = r.shadowMap.autoUpdate, colour = r.getClearColor(new THREE.Color()), alpha = r.getClearAlpha();
    const put = (from, k, blending, to) => { this.mat.uniforms.t.value = from.texture; this.mat.uniforms.k.value = k; this.mat.blending = blending; r.setRenderTarget(to); r.autoClear = false; r.render(this.quad, this.eye); r.autoClear = clear; };
    try {
      const [w, h] = this.targets(r);
      cam.setViewOffset(w, h, halton(this.n + 1, 2) - .5, halton(this.n + 1, 3) - .5, w, h);
      r.shadowMap.autoUpdate = false;
      this.draw(cam, this.one);
      if (!this.n) { r.setRenderTarget(this.all); r.setClearColor(0x000000, 0); r.clear(); r.setClearColor(colour, alpha); }
      put(this.one, 1 / N, THREE.AdditiveBlending, this.all);
      this.n++;
      put(this.all, N / this.n, THREE.NoBlending, null);
    } catch (e) { this.off = true; console.warn('smooth edges:', e); }
    finally { cam.clearViewOffset(); r.autoClear = clear; r.shadowMap.autoUpdate = shadows; r.setRenderTarget(null); }
    if (this.off) v.render(); else if (this.n < N) this.raf = requestAnimationFrame(() => this.step());
  }
  dispose() { this.stop(); this.off = true; this.one?.dispose(); this.all?.dispose(); this.mat?.dispose(); this.quad?.geometry.dispose(); this.one = this.all = null; }
}
