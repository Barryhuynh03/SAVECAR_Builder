// SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
// SAVECAR_builder: the simple 3D viewer, for SixNG exports and single .glb files: the whole car as it is in the file, with
// paint, window tint, wheel size and stance. It doesn't change parts; high-quality cars are drawn by viewer-hq.js.
// three.js comes from this computer: Save Garage's ui/vendor, through the page's import map.
import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

// a copy of a model with its own skeletons (what three.js's SkeletonUtils.clone does; it isn't in ui/vendor)
const SkeletonUtils = {clone(source) {
  const copy = source.clone(), from = [], to = [];
  source.traverse(o => from.push(o));
  copy.traverse(o => to.push(o));
  const twin = new Map(from.map((o, i) => [o, to[i]]));
  from.forEach((o, i) => {
    if (!o.isSkinnedMesh) return;
    to[i].skeleton = o.skeleton.clone();
    to[i].bindMatrix.copy(o.bindMatrix);
    to[i].skeleton.bones = o.skeleton.bones.map(b => twin.get(b) || b);
    to[i].bind(to[i].skeleton, to[i].bindMatrix);
  });
  return copy;
}};

// ---------------------------------------------------------------------------
// Authentic GTA & Automotive Color Dictionary (Name -> {hex, finish})
// ---------------------------------------------------------------------------
const COLOR_DB = [
  // Blacks & Greys
  ['pure black', '#0b0c0e', 'gloss'], ['matte black', '#16171a', 'matte'], ['satin black', '#1b1d22', 'satin'],
  ['obsidian', '#111318', 'metallic'], ['onyx', '#14161b', 'gloss'], ['carbon black', '#17191e', 'carbon'],
  ['graphite', '#2a2e35', 'metallic'], ['anthracite', '#32363e', 'metallic'], ['gunmetal', '#434952', 'metallic'],
  ['charcoal', '#26292e', 'matte'], ['black steel', '#23272c', 'metallic'], ['dark steel', '#3a4048', 'metallic'],
  ['dark silver', '#5b616a', 'metallic'], ['shadow silver', '#4a5058', 'metallic'], ['silver', '#a9b1bc', 'metallic'],
  ['brilliant silver', '#cfd6df', 'metallic'], ['diamond silver', '#dce3ec', 'metallic'], ['chrome', '#e8edf2', 'chrome'],
  ['stainless', '#c7ced6', 'chrome'], ['titanium', '#7c828c', 'metallic'], ['primer', '#7e8389', 'matte'],
  ['black', '#14161a', 'gloss'], ['grey', '#6b727d', 'gloss'], ['gray', '#6b727d', 'gloss'],
  // Whites & Creams
  ['ice white', '#f4f7fb', 'gloss'], ['frost white', '#eef2f6', 'gloss'], ['pure white', '#ffffff', 'gloss'],
  ['pearl white', '#f2f0eb', 'metallic'], ['championship white', '#ecebe3', 'gloss'], ['cream', '#e6dec8', 'gloss'],
  ['beige', '#cbbd9f', 'gloss'], ['tan', '#b59d78', 'matte'], ['sand', '#c4b18d', 'matte'], ['desert', '#b89f74', 'matte'],
  ['white', '#edf0f4', 'gloss'],
  // Reds & Oranges
  ['torino red', '#b81d18', 'metallic'], ['formula red', '#d61e1e', 'gloss'], ['candy red', '#a80f1c', 'metallic'],
  ['wine red', '#5e111b', 'metallic'], ['cabernet', '#4a0f1c', 'metallic'], ['crimson', '#9c1421', 'metallic'],
  ['blaze red', '#d12617', 'gloss'], ['sunset red', '#c7361e', 'metallic'], ['garnet', '#6e161d', 'metallic'],
  ['grace red', '#7d1c22', 'metallic'], ['lava red', '#b82914', 'metallic'], ['anodized red', '#c41622', 'metallic'],
  ['red', '#c61f26', 'gloss'],
  ['sunrise orange', '#e85d1a', 'metallic'], ['orange', '#e86a17', 'gloss'], ['copper', '#9c522b', 'metallic'],
  ['amber', '#d98a16', 'metallic'], ['rust', '#7c3f24', 'matte'], ['patina', '#6d4c3b', 'matte'],
  // Yellows, Golds & Bronzes
  ['race yellow', '#f2c318', 'gloss'], ['taxi yellow', '#e5b217', 'gloss'], ['yellow', '#ecc01c', 'gloss'],
  ['18k gold', '#d4af37', 'chrome'], ['anodized gold', '#cfa22b', 'metallic'], ['classic gold', '#b8943a', 'metallic'],
  ['champagne', '#c7b595', 'metallic'], ['yellow bronze', '#9e7d3c', 'metallic'], ['bronze', '#7f5e36', 'metallic'],
  ['brass', '#a8873c', 'metallic'], ['gold', '#c9a032', 'metallic'],
  // Greens
  ['racing green', '#0e3b26', 'metallic'], ['dark green', '#123322', 'metallic'], ['emerald', '#0f6e43', 'metallic'],
  ['olive', '#4b5732', 'matte'], ['lime', '#78cc1e', 'gloss'], ['mint', '#5bd1a4', 'gloss'],
  ['sea green', '#1d6e64', 'metallic'], ['forest green', '#1d3d28', 'metallic'], ['green', '#1c6b3a', 'gloss'],
  // Blues & Teals
  ['midnight blue', '#101d3b', 'metallic'], ['navy', '#162544', 'metallic'], ['dark blue', '#152952', 'metallic'],
  ['ultra blue', '#1c5cd6', 'metallic'], ['racing blue', '#1a4eb8', 'gloss'], ['electric blue', '#2188e8', 'metallic'],
  ['lightning blue', '#2575e6', 'metallic'], ['anodized blue', '#1752c4', 'metallic'], ['saxon blue', '#4f7ea8', 'metallic'],
  ['mariner blue', '#23598c', 'metallic'], ['surf blue', '#4da3c4', 'gloss'], ['bayside blue', '#1a52b8', 'metallic'],
  ['teal', '#137a7f', 'metallic'], ['cyan', '#1fb8cc', 'gloss'], ['blue', '#1e57b8', 'gloss'],
  // Purples & Pinks
  ['midnight purple', '#2c1342', 'metallic'], ['schafter purple', '#3c1b5c', 'metallic'],
  ['anodized purple', '#6022a8', 'metallic'], ['violet', '#5c2699', 'metallic'], ['indigo', '#2c256e', 'metallic'],
  ['chameleon', '#4b2478', 'metallic'], ['iridescent', '#3d3c8a', 'metallic'], ['candy', '#9c164f', 'metallic'],
  ['magenta', '#b81d78', 'metallic'], ['hot pink', '#e0288c', 'gloss'], ['salmon pink', '#e07a8a', 'gloss'],
  ['purple', '#55218a', 'metallic'], ['pink', '#d9488f', 'gloss'],
  // Browns
  ['chocolate', '#3d2518', 'metallic'], ['brown', '#523421', 'gloss'],
];

function resolveColorFromName(name) {
  const n = String(name || '').toLowerCase();
  if (!n) return null;
  let found = null;
  for (const [key, hex, defFin] of COLOR_DB) {
    if (n.includes(key)) {
      found = { hex, finish: defFin };
      break;
    }
  }
  if (!found) {
    if (n.includes('carbon') || n.includes('twill') || n.includes('forged')) {
      found = { hex: '#1e2128', finish: 'carbon' };
    } else if (n.includes('chrome')) {
      found = { hex: '#e8edf2', finish: 'chrome' };
    } else {
      return null;
    }
  }
  // Finish overrides from explicit words
  if (n.includes('chrome')) found.finish = 'chrome';
  else if (n.includes('matte') || n.includes('flat') || n.includes('primer') || n.includes('worn')) found.finish = 'matte';
  else if (n.includes('satin')) found.finish = 'satin';
  else if (n.includes('carbon') || n.includes('twill') || n.includes('forged')) found.finish = 'carbon';
  else if (n.includes('metallic') || n.includes('candy') || n.includes('pearl') || n.includes('anodized') || n.includes('chameleon')) found.finish = 'metallic';
  else if (n.includes('gloss') || n.includes('shiny')) found.finish = 'gloss';
  return found;
}

const FINISH_PARAMS = {
  gloss:    { metalness: 0.18, roughness: 0.14, clearcoat: 1.0, clearcoatRoughness: 0.08 },
  metallic: { metalness: 0.72, roughness: 0.22, clearcoat: 0.9, clearcoatRoughness: 0.10 },
  satin:    { metalness: 0.35, roughness: 0.42, clearcoat: 0.2, clearcoatRoughness: 0.35 },
  matte:    { metalness: 0.06, roughness: 0.78, clearcoat: 0.0, clearcoatRoughness: 0.80 },
  chrome:   { metalness: 0.98, roughness: 0.06, clearcoat: 1.0, clearcoatRoughness: 0.04 },
  carbon:   { metalness: 0.28, roughness: 0.26, clearcoat: 0.75, clearcoatRoughness: 0.14 },
};

function extractFloat(str) {
  const m = String(str || '').match(/[-+]?\d+(?:\.\d+)?/);
  return m ? parseFloat(m[0]) : null;
}

function isDescendantOf(child, parent) {
  let p = child ? child.parent : null;
  while (p) {
    if (p === parent) return true;
    p = p.parent;
  }
  return false;
}

function cornerFromName(name) {
  const n = String(name || '').toLowerCase();
  if (/(^|[_\-\s])(lf|fl|front_left|wheel_lf|hub_lf)($|[_\-\s\d])/.test(n) || n.includes('_lf')) return 'lf';
  if (/(^|[_\-\s])(rf|fr|front_right|wheel_rf|hub_rf)($|[_\-\s\d])/.test(n) || n.includes('_rf')) return 'rf';
  if (/(^|[_\-\s])(lr|rl|rear_left|wheel_lr|hub_lr)($|[_\-\s\d])/.test(n) || n.includes('_lr')) return 'lr';
  if (/(^|[_\-\s])(rr|rear_right|wheel_rr|hub_rr)($|[_\-\s\d])/.test(n) || n.includes('_rr')) return 'rr';
  if (n.includes('_lm')) return 'lm';
  if (n.includes('_rm')) return 'rm';
  return '';
}

export class LegacyViewer {
  constructor() {
    this.container = null;
    this.statusEl = null;
    this.onStateChange = null;
    this.renderer = null;
    this.scene = null;
    this.camera = null;
    this.controls = null;
    this.loader = new GLTFLoader();
    this.partCache = new Map();
    this.carGroup = null;
    this.carRoot = null;
    this.baseRootPos = new THREE.Vector3();
    this.origTransforms = new Map();
    this.origMatState = new WeakMap();
    // corner -> {isFront, outwardDir, nodes: [{node, pos, quat, scale}]}
    this.wheelCorners = new Map();
    this.wheelbase = 2.6;
    this.frontZSign = 1;
    this.approxWheelRadius = 0.34;
    this.meta = null;
    this.currentModel = '';
    this.loadSeq = 0;
    this.lastWords = [];
    this.carRadius = 2.6;
    this.manualPaintHex = '';
    this.manualPaintFinish = 'gloss';
    this.lastNamed = [];
    this._raf = 0;
    this._ro = null;
  }

  mount(container, statusEl, onStateChange = null) {
    this.container = container;
    this.statusEl = statusEl;
    if (typeof onStateChange === 'function') this.onStateChange = onStateChange;

    if (this.renderer) {
      if (this.renderer.domElement.parentNode !== container) {
        container.innerHTML = '';
        container.appendChild(this.renderer.domElement);
      }
      this._resize();
      return;
    }

    const w = Math.max(container.clientWidth || 720, 300);
    const h = Math.max(container.clientHeight || 480, 240);

    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: false });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.setSize(w, h);
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.15;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    container.innerHTML = '';
    container.appendChild(this.renderer.domElement);

    this.scene = new THREE.Scene();

    // CRITICAL: Studio PMREM RoomEnvironment so metallic / gloss / chrome car paints reflect light instead of pitch-black!
    try {
      const pmrem = new THREE.PMREMGenerator(this.renderer);
      const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
      this.scene.environment = envTex;
      if ('environmentIntensity' in this.scene) this.scene.environmentIntensity = 0.85;
      pmrem.dispose();
    } catch (_) {}

    // Studio 3-point + hemisphere lighting
    const hemi = new THREE.HemisphereLight(0xf0f5ff, 0x222836, 1.1);
    this.scene.add(hemi);

    const key = new THREE.DirectionalLight(0xffffff, 2.2);
    key.position.set(5.5, 8.5, 6.5);
    this.scene.add(key);

    const fill = new THREE.DirectionalLight(0xa8ceff, 1.0);
    fill.position.set(-6.5, 4.2, -4.5);
    this.scene.add(fill);

    const rim = new THREE.DirectionalLight(0xffe0c2, 0.85);
    rim.position.set(0, 5.2, -7.5);
    this.scene.add(rim);

    // Subtle showroom floor grid
    const grid = new THREE.GridHelper(18, 36, 0x333b4d, 0x1c212c);
    grid.position.y = 0;
    this.scene.add(grid);

    this.camera = new THREE.PerspectiveCamera(36, w / h, 0.05, 140);
    this.camera.position.set(4.4, 2.0, 4.8);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.065;
    this.controls.maxPolarAngle = Math.PI * 0.495;
    this.controls.minDistance = 1.2;
    this.controls.maxDistance = 22;
    this.controls.target.set(0, 0.72, 0);

    this._ro = new ResizeObserver(() => this._resize());
    this._ro.observe(container);

    const tick = () => {
      this._raf = this.active === false ? 0 : requestAnimationFrame(tick);
      this.controls.update();
      this.renderer.render(this.scene, this.camera);
    };
    this._tick = tick;
    tick();
  }

  setActive(on) {
    this.active = !!on;
    if (on && !this._raf && this._tick) { this._resize(); this._tick(); }
  }

  _resize() {
    if (!this.renderer || !this.container) return;
    const w = Math.max(this.container.clientWidth || 720, 200);
    const h = Math.max(this.container.clientHeight || 480, 200);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h);
  }

  setStatus(msg) {
    if (this.statusEl) this.statusEl.textContent = msg;
  }

  _emitState(state, extra = {}) {
    if (this.onStateChange) {
      try { this.onStateChange({ state, model: this.currentModel, meta: this.meta, ...extra }); } catch (_) {}
    }
  }

  clearCar() {
    if (this.carGroup) {
      this.scene.remove(this.carGroup);
      this.carGroup = null;
    }
    this.carRoot = null;
    this.origTransforms.clear();
    this.origMatState = new WeakMap();
    this.wheelCorners.clear();
    this.currentModel = '';
  }

  _indexWheelCorners(root) {
    this.wheelCorners.clear();
    const rawByCorner = new Map();

    root.traverse(obj => {
      if (!obj.name) return;
      const n = obj.name.toLowerCase();
      // Match Save Garage native wheel / brakedisc / caliper / hub / sixng wheel bones
      if (/^(wheel|hub|brakedisc|brake|caliper|rim|tyre|tire|wheelmesh|sixng_wheel)[_\-]?(lf|rf|lr|rr|lm|rm)/i.test(n) ||
          n.startsWith('sixng_')) {
        const c = cornerFromName(n);
        if (!c) return;
        if (!rawByCorner.has(c)) rawByCorner.set(c, []);
        rawByCorner.get(c).push(obj);
      }
    });

    root.updateMatrixWorld(true);
    let frontZ = null, rearZ = null;

    for (const [c, list] of rawByCorner.entries()) {
      // CRITICAL: Remove descendants of another bone in the SAME corner so we NEVER double-apply camber/spacing!
      const topNodes = list.filter(node => !list.some(other => other !== node && isDescendantOf(node, other)));
      const isLeft = c.endsWith('l') || c.startsWith('l');
      const isFront = c.endsWith('f') || c.startsWith('f');

      // Compute corner center in carRoot local space
      const center = new THREE.Vector3();
      const invRoot = new THREE.Matrix4().copy(root.matrixWorld).invert();
      const wPos = new THREE.Vector3();
      for (const node of topNodes) {
        node.getWorldPosition(wPos);
        wPos.applyMatrix4(invRoot);
        center.add(wPos);
      }
      if (topNodes.length) center.divideScalar(topNodes.length);
      // CRITICAL: Compute true outward X sign directly from actual 3D geometry (never guess from L/R name!)
      // In right-handed glTF (+Z forward, +Y up), +X is Left and -X is Right; using center.x works for ALL orientations!
      const outwardDir = Math.abs(center.x) > 0.05 ? (center.x >= 0 ? 1 : -1) : (isLeft ? 1 : -1);

      // Estimate wheel radius from mesh bounds
      for (const node of topNodes) {
        const b = new THREE.Box3().setFromObject(node);
        if (!b.isEmpty()) {
          const sz = b.getSize(new THREE.Vector3());
          const r = Math.max(sz.y, sz.z) * 0.5;
          if (r > 0.18 && r < 0.75) this.approxWheelRadius = r;
        }
      }

      if (isFront) frontZ = center.z;
      else rearZ = center.z;

      this.wheelCorners.set(c, {
        isFront,
        outwardDir,
        nodes: topNodes.map(node => ({
          node,
          isBrakeOnly: /^(brakedisc|brake|caliper|disc|rotor)/i.test(node.name || ''),
          pos: node.position.clone(),
          quat: node.quaternion.clone(),
          scale: node.scale.clone(),
        })),
      });
    }

    if (frontZ !== null && rearZ !== null && Math.abs(frontZ - rearZ) > 0.5) {
      this.wheelbase = Math.abs(frontZ - rearZ);
      this.frontZSign = frontZ >= rearZ ? 1 : -1;
    } else {
      this.wheelbase = 2.6;
      this.frontZSign = 1;
    }
  }

  _snapshotTransforms(root) {
    this.origTransforms.clear();
    root.traverse(obj => {
      this.origTransforms.set(obj, {
        pos: obj.position.clone(),
        quat: obj.quaternion.clone(),
        scale: obj.scale.clone(),
      });
    });
  }

  _snapshotMaterials(root) {
    root.traverse(obj => {
      if (!obj.isMesh || !obj.material) return;
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      // Clone materials so tinting one mesh never corrupts cached GLB prototypes
      const cloned = mats.map(m => {
        const cm = m.clone();
        this.origMatState.set(cm, {
          color: cm.color ? cm.color.clone() : null,
          metalness: 'metalness' in cm ? cm.metalness : undefined,
          roughness: 'roughness' in cm ? cm.roughness : undefined,
          opacity: 'opacity' in cm ? cm.opacity : undefined,
          transparent: 'transparent' in cm ? cm.transparent : undefined,
          clearcoat: cm.clearcoat, clearcoatRoughness: cm.clearcoatRoughness,
        });
        return cm;
      });
      obj.material = Array.isArray(obj.material) ? cloned : cloned[0];
    });
  }

  async loadModel(modelName, activeWords = [], namedSelections = []) {
    const seq = ++this.loadSeq;
    this.setStatus(`Đang kiểm tra 3D cho ${modelName}...`);
    this._emitState('loading', { model: modelName });

    let meta = null;
    try {
      meta = await (await fetch('/api/3d/meta?m=' + encodeURIComponent(modelName))).json();
    } catch (e) {
      this.setStatus('Không tải được metadata 3D.');
      this._emitState('error', { model: modelName, message: 'Không tải được metadata 3D.' });
      return false;
    }
    if (seq !== this.loadSeq) return false;

    if (!meta.has_glb) {
      this.clearCar();
      this.setStatus(`Chưa có file 3D cho ${modelName}`);
      this._emitState('missing', { model: modelName });
      return false;
    }

    this.setStatus(`Đang tải ${modelName} (${meta.format || 'glb'})...`);
    try {
      const gltf = await this._loadGLB(meta.glb_url);
      if (seq !== this.loadSeq) return false;

      this.clearCar();
      this.meta = meta;
      this.currentModel = modelName;

      const root = SkeletonUtils.clone(gltf.scene);
      root.updateMatrixWorld(true);
      this._snapshotMaterials(root);

      this.carGroup = new THREE.Group();
      this.carGroup.add(root);
      this.carRoot = root;
      this.scene.add(this.carGroup);

      root.traverse(obj => {
        if (obj.isMesh) obj.frustumCulled = false;
      });

      if (meta.format === 'sixng' && meta.sixng && Array.isArray(meta.sixng.wheel_mounts) && meta.sixng.wheel_mounts.length) {
        await this._attachSixngWheels(meta.sixng, seq);
        if (seq !== this.loadSeq) return false;
      }

      this._snapshotTransforms(root);
      this._indexWheelCorners(root);
      this._centerAndFrame();
      this.baseRootPos.copy(this.carRoot.position);

      this.applyBuild(activeWords, namedSelections);
      this._emitState('ready', { model: modelName, format: meta.format });
      return true;
    } catch (err) {
      console.error(err);
      this.setStatus(`Lỗi đọc 3D ${modelName}: ${err.message || err}`);
      this._emitState('error', { model: modelName, message: String(err.message || err) });
      return false;
    }
  }

  _centerAndFrame() {
    if (!this.carRoot) return;
    this.carRoot.position.set(0, 0, 0);
    this.carRoot.rotation.set(0, 0, 0);
    this.carRoot.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(this.carRoot);
    if (!box.isEmpty()) {
      const center = box.getCenter(new THREE.Vector3());
      const size = box.getSize(new THREE.Vector3());
      this.carRoot.position.x = -center.x;
      this.carRoot.position.z = -center.z;
      this.carRoot.position.y = -box.min.y;
      this.carRoot.updateMatrixWorld(true);
      this.carRadius = Math.max(size.length() * 0.55, 1.8);
    } else {
      this.carRadius = 2.6;
    }
    this.setCamera('front34');
  }

  async _attachSixngWheels(sixng, seq) {
    let wheelScene = null;
    let baseDiameter = 0;

    if (sixng.default_wheel_url) {
      try {
        const wGltf = await this._loadGLB(sixng.default_wheel_url);
        if (seq !== this.loadSeq) return;
        wheelScene = wGltf.scene;
        const wBox = new THREE.Box3().setFromObject(wheelScene);
        const wSize = wBox.getSize(new THREE.Vector3());
        baseDiameter = Math.max(wSize.y, wSize.z, 0.01);
      } catch (_) {
        wheelScene = null;
      }
    }

    const factor = Number(sixng.sixng_diameter_factor) || 1.625;
    const frontScale = Number(sixng.wheel_scale) || 0.36;
    const rearScale = Number(sixng.wheel_scale_rear) || frontScale;

    for (const m of sixng.wheel_mounts) {
      const targetDiam = factor * (m.is_rear ? rearScale : frontScale);
      const holder = new THREE.Group();
      const suffix = (m.is_rear ? 'r' : 'f');
      const side = (m.is_left ? 'l' : 'r');
      holder.name = 'sixng_wheel_' + side + suffix;
      holder.position.set(m.position[0], m.position[1], m.position[2]);

      if (wheelScene) {
        const clone = SkeletonUtils.clone(wheelScene);
        const s = baseDiameter > 0.01 ? (targetDiam / baseDiameter) : (m.is_rear ? rearScale : frontScale);
        clone.scale.set(m.is_left ? s : -s, s, s);
        if (!m.is_left) {
          clone.traverse(o => {
            if (o.isMesh && o.material) {
              const mats = Array.isArray(o.material) ? o.material : [o.material];
              mats.forEach(mat => { mat.side = THREE.DoubleSide; });
            }
          });
        }
        clone.traverse(o => { if (o.isMesh) o.frustumCulled = false; });
        holder.add(clone);
      } else {
        const radius = Math.max(targetDiam * 0.5, 0.22);
        const width = radius * 0.62;
        const tyreGeo = new THREE.CylinderGeometry(radius, radius, width, 24);
        tyreGeo.rotateZ(Math.PI / 2);
        const tyreMat = new THREE.MeshStandardMaterial({ name: 'tyre', color: 0x1a1d24, roughness: 0.85, metalness: 0.08 });
        const tyre = new THREE.Mesh(tyreGeo, tyreMat);
        tyre.name = 'tyre_mesh';

        const rimGeo = new THREE.CylinderGeometry(radius * 0.62, radius * 0.62, width * 1.02, 18);
        rimGeo.rotateZ(Math.PI / 2);
        const rimMat = new THREE.MeshStandardMaterial({ name: 'wheel_rim', color: 0x9aa4b8, roughness: 0.24, metalness: 0.85 });
        const rim = new THREE.Mesh(rimGeo, rimMat);
        rim.name = 'rim_mesh';

        holder.add(tyre);
        holder.add(rim);
      }

      this._snapshotMaterials(holder);
      this.carRoot.add(holder);
    }
  }

  _loadGLB(url) {
    if (this.partCache.has(url)) return this.partCache.get(url);
    const p = new Promise((resolve, reject) => {
      this.loader.load(url, resolve, undefined, reject);
    });
    this.partCache.set(url, p);
    p.catch(() => this.partCache.delete(url));
    return p;
  }

  // Wheel numbers from Save Garage's table (game.json), else from the names of the options
  _resolveFitment(resolvedWords, namedSelections) {
    const fitMap = (this.meta && this.meta.fit) || {};
    const out = {
      camberF: 0, camberR: 0,
      spacingF: 0, spacingR: 0,
      rideF: 0, rideR: 0,
      radiusF: 0, radiusR: 0,
      widthF: 0, widthR: 0,
      wheelSizeScale: 1.0,
      rimScale: 1.0,
      rimOffset: 0,
    };
    const seen = {
      camberF: false, camberR: false,
      spacingF: false, spacingR: false,
      rideF: false, rideR: false,
      radiusF: false, radiusR: false,
      widthF: false, widthR: false,
      rimScale: false, rimOffset: false,
    };

    const applyProp = (axle, prop, rawVal, mode = 1) => {
      const num = Number(rawVal);
      if (!Number.isFinite(num)) return;
      const isF = (axle === 'front' || axle === 'both');
      const isR = (axle === 'rear' || axle === 'both');

      if (prop === 'camber') {
        if (isF) { out.camberF = num; seen.camberF = true; }
        if (isR) { out.camberR = num; seen.camberR = true; }
      } else if (prop === 'spacing' || prop === 'track') {
        if (isF) { out.spacingF = num; seen.spacingF = true; }
        if (isR) { out.spacingR = num; seen.spacingR = true; }
      } else if (prop === 'spacing2') {
        if (isF) { out.spacingF += num * 0.5; seen.spacingF = true; }
        if (isR) { out.spacingR += num * 0.5; seen.spacingR = true; }
      } else if (prop === 'ride_height' || prop === 'suspension' || prop === 'height') {
        if (isF) { out.rideF = num; seen.rideF = true; }
        if (isR) { out.rideR = num; seen.rideR = true; }
      } else if (prop === 'radius' || prop === 'tyre_radius') {
        const rd = (mode === 0 && num > 0.15) ? (num - this.approxWheelRadius) : num;
        if (isF) { out.radiusF = Math.max(-0.18, Math.min(0.22, rd)); seen.radiusF = true; }
        if (isR) { out.radiusR = Math.max(-0.18, Math.min(0.22, rd)); seen.radiusR = true; }
      } else if (prop === 'width' || prop === 'tyre_width' || prop === 'wheel_width') {
        const wd = (mode === 0 && num > 0.15) ? (num - 0.28) : num;
        if (isF) { out.widthF = Math.max(-0.18, Math.min(0.22, wd)); seen.widthF = true; }
        if (isR) { out.widthR = Math.max(-0.18, Math.min(0.22, wd)); seen.widthR = true; }
      } else if (prop === 'rimRatio' || prop === 'rimScale') {
        const ratio = mode === 0 ? num / 0.72 : 1.0 + num;
        out.rimScale = Math.max(0.84, Math.min(1.18, ratio));
        seen.rimScale = true;
      } else if (prop === 'rimOffset') {
        out.rimOffset = Math.max(-0.15, Math.min(0.15, num));
        seen.rimOffset = true;
      }
    };

    // both axles first, then one axle's own values
    for (const passSpecific of [false, true]) {
      for (const w of resolvedWords) {
        const fArr = fitMap[w];
        if (Array.isArray(fArr)) {
          for (const item of fArr) {
            if (!Array.isArray(item) || item.length < 3) continue;
            const [axle, kind, val, mode] = item;
            const isSpecific = (axle === 'front' || axle === 'rear');
            if (isSpecific !== passSpecific) continue;
            applyProp(axle, kind, val, mode === 0 ? 0 : 1);
          }
        }
      }
    }

    // Fallback: parse option names ONLY for values not already supplied by Save Garage's native tables (e.g. Sizing / Ride Height / SixNG)
    for (const passSpecific of [false, true]) {
      for (const sel of (namedSelections || [])) {
        const slot = String(sel.slot || '').toLowerCase();
        const lbl = String(sel.label || '').toLowerCase();
        const name = String(sel.name || '').toLowerCase();
        const ctx = slot + ' ' + lbl + ' ' + name;
        const v = extractFloat(name);
        if (v === null) continue;

        const hasFront = (ctx.includes('front') && !ctx.includes('rear') && !ctx.includes('both') && !ctx.includes('combined'));
        const hasRear = (ctx.includes('rear') && !ctx.includes('front') && !ctx.includes('both') && !ctx.includes('combined'));
        const isSpecific = hasFront || hasRear;
        if (isSpecific !== passSpecific) continue;

        const setIfUnseen = (propF, propR, val) => {
          if (hasFront) { if (!seen[propF]) out[propF] = val; }
          else if (hasRear) { if (!seen[propR]) out[propR] = val; }
          else { if (!seen[propF]) out[propF] = val; if (!seen[propR]) out[propR] = val; }
        };

        if (name.includes('sizing:')) {
          out.wheelSizeScale = Math.max(0.76, Math.min(1.26, 1.0 + (v - 17) * 0.024));
        } else if (name.includes('rim centre offset') || name.includes('rim center') || ctx.includes('rim centre offset') || ctx.includes('rim center') || slot.includes('rim_offset')) {
          if (!seen.rimOffset && Math.abs(v) <= 0.20) out.rimOffset = v;
        } else if (name.includes('camber') || ctx.includes('camber')) {
          if (Math.abs(v) <= 0.35) setIfUnseen('camberF', 'camberR', v);
        } else if (name.includes('ride height') || ctx.includes('ride height') || (slot.includes('suspension') && !ctx.includes('kit') && !ctx.includes('respray'))) {
          if (Math.abs(v) <= 0.35) setIfUnseen('rideF', 'rideR', v);
        } else if (name.includes('spacing') || ctx.includes('spacing') || ctx.includes('track width')) {
          if (Math.abs(v) <= 0.35) setIfUnseen('spacingF', 'spacingR', v);
        } else if (name.includes('tyre width') || name.includes('tire width') || name.includes('wheel width') || lbl.includes('width of the wheel')) {
          if (Math.abs(v) <= 0.35) setIfUnseen('widthF', 'widthR', v);
        } else if (name.includes('tyre radius') || name.includes('tire radius') || name.includes('wheel radius') || (slot.includes('wheel_size') && Math.abs(v) <= 0.35)) {
          if (Math.abs(v) <= 0.35) setIfUnseen('radiusF', 'radiusR', v);
        } else if (name.includes('rim scale') && v > 0.2 && !seen.rimScale) {
          if (v > 1.0) out.rimScale = Math.min(1.15, 1.0 + (v - 1.0) * 0.45);
          else out.rimScale = Math.max(0.86, Math.min(1.12, 1.0 + (v - 0.70) * 0.45));
        }
      }
    }
    return out;
  }

  _applyLinkedFitment(f) {
    if (!this.carRoot) return;

    const sRadF = Math.max(0.76, Math.min(1.30, (f.wheelSizeScale || 1.0) + f.radiusF * 1.25));
    const sRadR = Math.max(0.76, Math.min(1.30, (f.wheelSizeScale || 1.0) + f.radiusR * 1.25));
    const maxSRad = Math.max(sRadF, sRadR);

    // 1. Reset carRoot to base ground-aligned position & apply Suspension Ride Height + Wheel Size Lift + Raked Pitch
    const avgRide = (f.rideF + f.rideR) * 0.5;
    const wheelLift = (maxSRad - 1.0) * this.approxWheelRadius;
    this.carRoot.position.copy(this.baseRootPos);
    this.carRoot.position.y += avgRide + wheelLift;

    // Raked stance pitch (Drag / Rat Rod: front lower than rear; respects +Z or -Z forward orientation!)
    if (Math.abs(f.rideF - f.rideR) > 0.002 && this.wheelbase > 0.5) {
      this.carRoot.rotation.x = this.frontZSign * Math.atan2(f.rideR - f.rideF, this.wheelbase) * 0.65;
    } else {
      this.carRoot.rotation.x = 0;
    }

    // 2. Apply exact carRoot-space linked transforms to EVERY wheel corner (immune to flipped L/R bone axes!)
    this.carRoot.updateMatrixWorld(true);
    const rootQuat = new THREE.Quaternion();
    this.carRoot.getWorldQuaternion(rootQuat);
    const parentWorldQuat = new THREE.Quaternion();
    const invParentQuat = new THREE.Quaternion();
    const qCamber = new THREE.Quaternion();

    for (const cInfo of this.wheelCorners.values()) {
      const outDir = cInfo.outwardDir; // +1 for +X side, -1 for -X side (strictly OUTWARD from car center)
      const cb = cInfo.isFront ? f.camberF : f.camberR;
      const sp = cInfo.isFront ? f.spacingF : f.spacingR;
      const ride = cInfo.isFront ? f.rideF : f.rideR;
      const widDelta = cInfo.isFront ? f.widthF : f.widthR;

      const sRad = cInfo.isFront ? sRadF : sRadR;
      const sWid = Math.max(0.78, Math.min(1.32, 1.0 + widDelta * 1.6));
      // Exact floor-lock math: chassis already rose by (avgRide + wheelLift), so wheel counter-shifts only by -ride + (sRad - maxSRad)*R
      const dy = -ride + (sRad - maxSRad) * this.approxWheelRadius;
      // When widening tires, shift slightly outward so deep-dish expands outward instead of colliding with brake disc!
      const widthOutBoost = Math.max(0, sWid - 1.0) * 0.055;
      const rimOffX = (f.rimOffset || 0) * 0.75;

      // Exact carRoot-space translation & camber axis
      // Rotation around +Z by (+outDir * cb) ALWAYS tilts top (+Y) INWARD toward x=0 (true negative camber /\)!
      const worldDeltaWheel = new THREE.Vector3(outDir * (sp + rimOffX + widthOutBoost), dy, 0).applyQuaternion(rootQuat);
      const worldDeltaBrake = new THREE.Vector3(outDir * sp, dy, 0).applyQuaternion(rootQuat);
      const worldZAxis = new THREE.Vector3(0, 0, 1).applyQuaternion(rootQuat).normalize();

      // Apply to top-level base wheel/hub bones (converting world/carRoot delta into each bone's parent local space!)
      for (const rec of cInfo.nodes) {
        const parent = rec.node.parent || this.carRoot;
        parent.getWorldQuaternion(parentWorldQuat);
        invParentQuat.copy(parentWorldQuat).invert();

        const localDelta = (rec.isBrakeOnly ? worldDeltaBrake : worldDeltaWheel).clone().applyQuaternion(invParentQuat);
        rec.node.position.copy(rec.pos).add(localDelta);

        const localAxis = worldZAxis.clone().applyQuaternion(invParentQuat).normalize();
        qCamber.setFromAxisAngle(localAxis, outDir * cb);
        rec.node.quaternion.copy(qCamber).multiply(rec.quat);

        if (rec.isBrakeOnly) {
          // Never stretch brake disc/caliper along X width!
          rec.node.scale.copy(rec.scale);
        } else {
          rec.node.scale.set(rec.scale.x * sWid, rec.scale.y * sRad, rec.scale.z * sRad);
        }
      }

      // Ensure brake/caliper & rim sub-meshes compute strictly from baseline origScale (NEVER compounding!)
      // Only compensate X-width on brake sub-meshes whose parent actually received sWid scaling!
      for (const {node: rt, isBrakeOnly} of cInfo.nodes) {
        rt.traverse(o => {
          if (!o.isMesh || !o.name) return;
          const bs = this.origTransforms.get(o).scale;
          const on = o.name.toLowerCase();
          if (on.includes('brake') || on.includes('caliper') || on.includes('disc') || on.includes('rotor')) {
            o.scale.set(!isBrakeOnly && Math.abs(sWid - 1.0) > 0.02 ? (bs.x / sWid) : bs.x, bs.y, bs.z);
          } else if ((on.includes('rim') || on.includes('spoke')) && !on.includes('tyre') && !on.includes('tire')) {
            const rs = f.rimScale || 1.0;
            o.scale.set(bs.x, bs.y * rs, bs.z * rs);
          }
        });
      }
    }
  }

  _applyAutoColors(namedSelections, resolvedWords = []) {
    if (!this.carRoot) return;

    // 1. Restore original materials before applying fresh build colors
    this.carRoot.traverse(obj => {
      if (!obj.isMesh || !obj.material) return;
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const m of mats) {
        const orig = this.origMatState.get(m);
        if (!orig) continue;
        if (m.color && orig.color) m.color.copy(orig.color);
        if (orig.metalness !== undefined) m.metalness = orig.metalness;
        if (orig.roughness !== undefined) m.roughness = orig.roughness;
        if (orig.opacity !== undefined) m.opacity = orig.opacity;
        if (orig.clearcoat !== undefined) { m.clearcoat = orig.clearcoat; m.clearcoatRoughness = orig.clearcoatRoughness; }
        if (orig.transparent !== undefined) m.transparent = orig.transparent;
        m.needsUpdate = true;
      }
    });

    // 2. Priority 1: Save Garage's paint and tint tables (index.json, game.json)
    const fp = (this.meta && this.meta.factory_paint) || {};
    const paintWords = (this.meta && this.meta.paint_words) || {};
    const tintWords = (this.meta && this.meta.tint_words) || {};

    let primary = fp.P ? { hex: fp.P, finish: 'gloss' } : null;
    let secondary = fp.S ? { hex: fp.S, finish: 'gloss' } : null;
    let trimCol = fp.T ? { hex: fp.T, finish: 'satin' } : null;
    let pearl = null, rimCol = null, caliperCol = null, interiorCol = null;
    let tintOpacity = null, tintHex = '#0c0f14';
    const applyFinishRow = (target, pw) => {
      if (!target) return;
      const fn = String(pw.name || '').toLowerCase();
      if (fn.includes('chrome') || fn.includes('gold')) target.finish = 'chrome';
      else if (fn.includes('matte') || fn.includes('worn')) target.finish = 'matte';
      else if (fn.includes('satin')) target.finish = 'satin';
      else if (fn.includes('carbon')) target.finish = 'carbon';
      else if (pw.metal > 0.5 || fn.includes('metallic') || fn.includes('pearl') || fn.includes('flip')) target.finish = 'metallic';
      else target.finish = 'gloss';
      if (pw.rough > 0.05) target.roughOverride = Math.min(0.88, pw.rough);
    };

    for (const w of (resolvedWords || [])) {
      const pw = paintWords[w];
      if (pw) {
        if (pw.kind === 'col' && pw.hex) {
          if (pw.ch === 'P') primary = { ...(primary || { finish: 'gloss' }), hex: pw.hex };
          else if (pw.ch === 'S') secondary = { ...(secondary || { finish: 'gloss' }), hex: pw.hex };
          else if (pw.ch === 'T') trimCol = { ...(trimCol || { finish: 'satin' }), hex: pw.hex };
          else if (pw.ch === 'Q') pearl = { hex: pw.hex, finish: 'metallic' };
          else if (pw.ch === 'V') interiorCol = { ...(interiorCol || { finish: 'matte' }), hex: pw.hex };
        } else if (pw.kind === 'fin') {
          if (pw.ch === 'P') { if (!primary) primary = { hex: fp.P || '#1c1f24', finish: 'gloss' }; applyFinishRow(primary, pw); }
          else if (pw.ch === 'S') { if (!secondary) secondary = { hex: fp.S || '#1c1f24', finish: 'gloss' }; applyFinishRow(secondary, pw); }
          else if (pw.ch === 'T') { if (!trimCol) trimCol = { hex: fp.T || '#1c1f24', finish: 'satin' }; applyFinishRow(trimCol, pw); }
        } else if (pw.kind === 'spec' && pw.hex && (pw.ch === 'P' || pw.ch === 'Q')) {
          pearl = { hex: pw.hex, finish: 'metallic' };
        }
      }

      const tw = tintWords[w];
      if (tw && tw.hex) {
        const c = new THREE.Color(tw.hex);
        const lum = 0.299 * c.r + 0.587 * c.g + 0.114 * c.b;
        tintHex = tw.hex;
        tintOpacity = Math.max(0.20, Math.min(0.90, 1.0 - lum * 0.78));
      }

    }

    // 3. Fallback: parse human-readable names ONLY for slots not already resolved from Save Garage native tables
    for (const sel of (namedSelections || [])) {
      const slot = String(sel.slot || '').toLowerCase();
      const lbl = String(sel.label || '').toLowerCase();
      const name = String(sel.name || '').toLowerCase();

      if (tintOpacity === null && (slot.includes('tint') || lbl.includes('window tint') || lbl.includes('glass tint'))) {
        if (name.includes('limo') || name.includes('pure black') || name.includes('darkest')) tintOpacity = 0.88;
        else if (name.includes('dark')) tintOpacity = 0.72;
        else if (name.includes('light') || name.includes('smoke')) tintOpacity = 0.48;
        else if (name.includes('none') || name.includes('clear')) tintOpacity = 0.22;
        continue;
      }

      const col = resolveColorFromName(name);
      if (!col) continue;

      if (!primary && (slot === 'paint_primary' || slot === 'paint1_colour' || lbl.includes('primary paint') || lbl.includes('màu sơn chính'))) {
        primary = col;
      } else if (!secondary && (slot === 'paint_secondary' || slot === 'paint2_colour' || lbl.includes('secondary paint') || lbl.includes('màu sơn phụ'))) {
        secondary = col;
      } else if (!pearl && (slot === 'paint_pearl' || lbl.includes('pearlescent'))) {
        pearl = col;
      } else if (!rimCol && (lbl.includes('rim 1 colour') || lbl.includes('rim colour') || slot.includes('wheel_colour') || slot.includes('rim_colour'))) {
        rimCol = col;
      } else if (!caliperCol && (lbl.includes('caliper') || slot.includes('caliper'))) {
        caliperCol = col;
      } else if (!trimCol && lbl.includes('respray') && (lbl.includes('bumper') || lbl.includes('grill') || lbl.includes('splitter') || lbl.includes('trim'))) {
        trimCol = col;
      } else if (!interiorCol && (lbl.includes('interior') || lbl.includes('seat') || slot.includes('interior'))) {
        interiorCol = col;
      }
    }

    // Manual toolbar color picker overrides primary paint if user explicitly dragged it
    if (this.manualPaintHex) {
      primary = { hex: this.manualPaintHex, finish: this.manualPaintFinish || 'gloss' };
    } else if (primary) {
      const sw = document.getElementById('paintCol');
      if (sw) sw.value = primary.hex;
    }

    const applyMat = (m, spec, pearlSpec = null) => {
      if (!m || !spec) return;
      const baseCol = new THREE.Color(spec.hex);
      if (pearlSpec) {
        baseCol.lerp(new THREE.Color(pearlSpec.hex), 0.18);
      }
      const fpObj = FINISH_PARAMS[spec.finish] || FINISH_PARAMS.gloss;
      if (m.color) m.color.copy(baseCol);
      if ('metalness' in m) m.metalness = fpObj.metalness;
      if ('roughness' in m) m.roughness = spec.roughOverride !== undefined ? spec.roughOverride : fpObj.roughness;
      if ('clearcoat' in m) {
        m.clearcoat = fpObj.clearcoat;
        m.clearcoatRoughness = fpObj.clearcoatRoughness;
      }
      m.needsUpdate = true;
    };

    this.carRoot.traverse(obj => {
      if (!obj.isMesh || !obj.material) return;
      const on = (obj.name || '').toLowerCase();
      const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
      for (const m of mats) {
        const mn = (m.name || '').toLowerCase();

        if (tintOpacity !== null && (mn.includes('glass') || mn.includes('window') || on.includes('window') || on.includes('windscreen'))) {
          m.transparent = true;
          m.opacity = tintOpacity;
          if (m.color) m.color.set(tintHex);
          m.needsUpdate = true;
        } else if (caliperCol && (mn.includes('caliper') || on.includes('caliper'))) {
          applyMat(m, caliperCol);
        } else if (rimCol && (mn.includes('paint4') || mn.includes('wheel_rim') || mn.includes('rim') || mn.includes('alloy') || (on.includes('rim') && !on.includes('tyre')))) {
          applyMat(m, rimCol);
        } else if (secondary && (mn.includes('paint2') || mn.includes('secondary'))) {
          applyMat(m, secondary);
        } else if (interiorCol && (mn.includes('paint5') || mn.includes('interior') || mn.includes('leather') || mn.includes('seat'))) {
          applyMat(m, interiorCol);
        } else if (trimCol && (mn.includes('trim') || mn.includes('carbon') || on.includes('splitter') || on.includes('diffuser') || on.includes('grille'))) {
          applyMat(m, trimCol);
        } else if (primary && (mn.includes('paint1') || mn.includes('carpaint') || mn.includes('vehicle_paint') || mn.includes('body') || mn.includes('primary') || (mn.includes('paint') && !mn.includes('paint2') && !mn.includes('paint4') && !mn.includes('paint5')))) {
          applyMat(m, primary, pearl);
        }
      }
    });
  }

  applyBuild(userWords = [], namedSelections = []) {
    if (!this.carRoot || !this.meta || !this.currentModel) return;
    this.lastNamed = Array.isArray(namedSelections) ? namedSelections : [];
    // every node back to where the file has it, so nothing adds up over several picks
    for (const [obj, tr] of this.origTransforms.entries()) {
      obj.position.copy(tr.pos);
      obj.quaternion.copy(tr.quat);
      obj.scale.copy(tr.scale);
    }
    const words = this.lastWords = [...new Set(userWords.map(w => String(w || '').toLowerCase()).filter(Boolean))];
    this._applyLinkedFitment(this._resolveFitment(words, this.lastNamed));
    this._applyAutoColors(this.lastNamed, words);
    this.carRoot.updateMatrixWorld(true);
    this.setStatus(this.meta.format === 'sixng' ? `${this.currentModel} · SixNG · ${(this.meta.sixng?.wheel_mounts || []).length} bánh` : `${this.currentModel} · GLB`);
  }

  scenery() { return this.carRoot ? {root: this.carRoot, scene: this.scene, camera: this.camera, canvas: this.renderer.domElement, render() {}} : null; }

  setCamera(preset) {
    if (!this.camera || !this.controls) return;
    const d = this.carRadius * 1.9;
    const h = this.carRadius * 0.42;
    this.controls.target.set(0, h * 0.65, 0);
    if (preset === 'front34') this.camera.position.set(d * 0.78, h * 1.12, d * 0.78);
    else if (preset === 'side') this.camera.position.set(d * 1.12, h * 0.85, 0.01);
    else if (preset === 'rear34') this.camera.position.set(-d * 0.78, h * 1.12, -d * 0.78);
    else if (preset === 'top') this.camera.position.set(0.01, d * 1.35, 0.01);
    this.controls.update();
  }

  setAutoRotate(on) {
    if (this.controls) {
      this.controls.autoRotate = !!on;
      this.controls.autoRotateSpeed = 1.6;
    }
  }

  setPreviewPaint(hex, finish = 'gloss') {
    this.manualPaintHex = hex || '';
    this.manualPaintFinish = finish || 'gloss';
    this._applyAutoColors(this.lastNamed, this.lastWords || []);
  }

  clearManualPaint() {
    this.manualPaintHex = '';
    this._applyAutoColors(this.lastNamed, this.lastWords || []);
  }
}
