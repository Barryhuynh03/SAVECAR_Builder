#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""3D Asset Manager for SAVECAR_builder.

Features:
- Zero-extract reading from one or more .zip archives and/or folders.
- Auto-detection of Save Garage 3D caches (ui/mm-hq, models3d, cache/models3d) with manual sources taking priority.
- Support for mm-hq modular metadata (.opts.json / _parts.opts.json) AND SixNG exports (model.glb + model.json).
- Persistent manual source list in savecar_builder/config.json.
"""
import json
import os
import subprocess
import sys
import threading
import zipfile

import files

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
CONFIG_PATH = os.path.join(HERE, 'config.json')

MIME_TYPES = {
    '.glb': 'model/gltf-binary',
    '.gltf': 'model/gltf+json',
    '.json': 'application/json; charset=utf-8',
    '.webp': 'image/webp',
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.bin': 'application/octet-stream',
}

ALLOWED_EXTS = set(MIME_TYPES.keys())
MAX_FILE = 512 * 1024 * 1024            # one file in a zip
GENERIC_SIXNG_NAMES = {'model.glb', 'model_lod0.glb', 'model_parts.glb', 'model.json', 'wheel.glb'}


def _warn(what, err):
    print('[3D] %s: %s' % (what, err), file=sys.stderr)


def _safe_hex8(val):
    try:
        return '%08x' % (int(val) & 0xffffffff)
    except (TypeError, ValueError):
        s = str(val).strip().lower().replace('0x', '')
        return s if len(s) == 8 else None


def _norm_key(raw):
    if not raw or not isinstance(raw, str):
        return ''
    s = raw.replace('\\', '/').strip().lstrip('/')
    parts = [p for p in s.split('/') if p]
    if not parts or any(p in ('.', '..') for p in parts):
        return ''
    return '/'.join(parts).lower()


def _parse_sixng_wheel_mounts(data):
    """Normalize SixNG model.json wheel_mounts into [{name, position:[x,y,z], is_rear, is_left}]."""
    raw = data.get('wheel_mounts') or data.get('wheelMounts') or data.get('wheels') or []
    mounts = []

    def _add(name, pos):
        if not isinstance(pos, (list, tuple)) or len(pos) < 3:
            return
        try:
            xyz = [float(pos[0]), float(pos[1]), float(pos[2])]
        except (TypeError, ValueError):
            return
        n = str(name or '').lower()
        is_rear = any(k in n for k in ('_lr', '_rr', '_lm', '_rm', 'rear', 'back'))
        is_left = ('_l' in n) or ('left' in n) or (xyz[0] < 0)
        mounts.append({'name': n or f'wheel_{len(mounts)}', 'position': xyz, 'is_rear': is_rear, 'is_left': is_left})

    if isinstance(raw, dict):
        for k, v in raw.items():
            if isinstance(v, (list, tuple)):
                _add(k, v)
            elif isinstance(v, dict):
                _add(v.get('name') or k, v.get('position') or v.get('pos') or v.get('offset'))
    elif isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict):
                _add(item.get('name') or item.get('bone') or '', item.get('position') or item.get('pos') or item.get('offset'))

    try:
        w_scale = float(data.get('wheelScale') or data.get('wheel_scale') or 0.36)
    except (TypeError, ValueError):
        w_scale = 0.36
    try:
        w_scale_rear = float(data.get('wheelScaleRear') or data.get('wheel_scale_rear') or w_scale)
    except (TypeError, ValueError):
        w_scale_rear = w_scale

    return {
        'wheel_mounts': mounts,
        'wheel_scale': w_scale,
        'wheel_scale_rear': w_scale_rear,
        'sixng_diameter_factor': 1.625,
    }


def _studio_libraries():
    """The 3D car library that zemabinks' Garage Development Build installed on this PC, if there is one."""
    home = os.path.expanduser('~')
    base = (os.environ.get('LOCALAPPDATA') or home if os.name == 'nt' else os.path.join(home, 'Library', 'Application Support') if sys.platform == 'darwin'
            else os.environ.get('XDG_DATA_HOME') or os.path.join(home, '.local', 'share'))
    data = os.path.join(base, 'GarageDevBuild')
    out = [os.path.join(data, 'car-editor', 'mm-hq')]
    try:
        with open(os.path.join(data, 'model-location.json'), encoding='utf-8') as f:
            at = json.load(f)
        out += [os.path.join(at[k], 'mm-hq') for k in ('folder', 'activeFolder') if isinstance(at.get(k), str) and os.path.isabs(at[k])]
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    return out


class AssetManager3D:
    def __init__(self, app_dir=None, here_dir=None, config_path=None):
        self._lock = threading.RLock()
        self._here_dir = os.path.abspath(here_dir or HERE)
        self._app_dir = os.path.abspath(app_dir or APP)
        self._config_path = os.path.abspath(config_path or CONFIG_PATH)

        self._user_sources = []   # persisted manual sources (highest priority)
        self._auto_sources = []   # auto-detected Save Garage folders (lower priority)
        self._source_stats = []   # [{path, kind, auto, label, glb_count, json_count, ok, error}]
        self._index = {}          # normalized_key -> ('zip', zip_path, inner_name) | ('dir', full_path)
        self._sixng_models = {}   # model_lower -> {'glb_key': str, 'json_key': str, 'wheel_key': str}
        self._zips = {}           # zip_path -> zipfile.ZipFile
        self._zip_locks = {}      # zip_path -> Lock (a ZipFile reads one member at a time)
        self._hq_index = None     # hq_index(), made once per rebuild
        self._scan = 0            # counts the rebuilds
        self._meta_cache = {}     # model -> parsed metadata dict
        self._game_cache = None   # parsed Save Garage game.json (fit, paint_words, tint_words)
        self._index_paint = None  # parsed Save Garage index.json['paint']
        self._load_config()

    def _close_zips(self):
        for zp, zf in self._zips.items():
            with self._zip_locks.setdefault(zp, threading.Lock()):
                try:
                    zf.close()
                except Exception as e:
                    _warn(zp, e)
        self._zips.clear()

    def _discover_auto_sources(self):
        parent_app = os.path.dirname(self._app_dir)
        candidates = _studio_libraries() + [        # Save Garage's own files come later, so they win
            os.path.join(self._app_dir, 'ui', 'mm-hq'),
            os.path.join(self._app_dir, 'models3d'),
            os.path.join(self._app_dir, 'cache', 'models3d'),
            os.path.join(self._app_dir, 'ui', 'models3d'),
            os.path.join(self._app_dir, 'data', 'mm-hq'),
            os.path.join(self._app_dir, 'mm-hq'),
            os.path.join(self._app_dir, '3d_models'),
            os.path.join(self._here_dir, 'mm-hq'),
            os.path.join(self._here_dir, '3d_models'),
            os.path.join(parent_app, 'ui', 'mm-hq'),
            os.path.join(parent_app, 'models3d'),
            os.path.join(parent_app, 'cache', 'models3d'),
        ]
        found = []
        for c in candidates:
            ap = os.path.abspath(c)
            if os.path.isdir(ap) and ap not in found and ap not in self._user_sources:
                found.append(ap)
        return found

    def _load_config(self):
        paths = []
        if os.path.isfile(self._config_path):
            try:
                cfg = files.read_json(self._config_path, dict) or {}
                paths = [p for p in cfg.get('sources_3d') or [] if isinstance(p, str)]
            except (OSError, ValueError, TypeError) as e:
                _warn(self._config_path, e)
        self._user_sources = []
        for p in paths:
            ap = os.path.abspath(p)
            if ap not in self._user_sources:            # not there now (a drive that is unplugged): it stays in the list
                self._user_sources.append(ap)
        self._auto_sources = self._discover_auto_sources()
        self.rebuild_index()

    def _save_config(self):
        """-> '' or why the list could not be kept: it then holds until the tool is closed."""
        try:
            try:
                cfg = files.read_json(self._config_path, dict) or {}
            except ValueError:
                files.put_aside(self._config_path)
                cfg = {}
            files.write_whole(self._config_path, json.dumps(dict(cfg, sources_3d=self._user_sources), ensure_ascii=False, indent=2))
            return ''
        except (OSError, ValueError) as e:
            _warn(self._config_path, e)
            return str(e)

    def _register_entry(self, rel_path, loc):
        rel_norm = rel_path.replace('\\', '/').strip('/')
        parts = [p for p in rel_norm.split('/') if p]
        if not parts:
            return ''
        base = parts[-1]
        base_low = base.lower()
        ext = os.path.splitext(base_low)[1]
        if ext not in ALLOWED_EXTS:
            return ''

        # Handle nested SixNG structure: .../<model>/model.glb, model.json, wheel.glb
        if len(parts) >= 2 and base_low in GENERIC_SIXNG_NAMES:
            model_dir = parts[-2].lower()
            vkey = f'sixng/{model_dir}/{base_low}'
            self._index[vkey] = loc
            entry = self._sixng_models.setdefault(model_dir, {})
            if base_low == 'model.glb' or (base_low == 'model_lod0.glb' and 'glb_key' not in entry):
                entry['glb_key'] = vkey
            elif base_low == 'model.json':
                entry['json_key'] = vkey
            elif base_low == 'wheel.glb':
                entry['wheel_key'] = vkey
            return ext

        # Flat files (mm-hq, standalone .glb, or <model>.model.json)
        self._index[base_low] = loc
        if base_low.endswith('.model.json'):
            mname = base_low[:-len('.model.json')]
            if mname:
                entry = self._sixng_models.setdefault(mname, {})
                entry['json_key'] = base_low
                if (mname + '.glb') in self._index:
                    entry.setdefault('glb_key', mname + '.glb')
        elif ext == '.glb':
            mname = base_low[:-4]
            if mname in self._sixng_models:
                self._sixng_models[mname]['glb_key'] = base_low
        return ext

    def rebuild_index(self):
        with self._lock:
            self._close_zips()
            self._index.clear()
            self._sixng_models.clear()
            self._meta_cache.clear()
            self._game_cache = None
            self._index_paint = None
            self._hq_index = None
            self._scan += 1
            self._source_stats = []

            # Auto sources first, user sources second so user imports override auto caches
            ordered = [(p, True) for p in self._auto_sources] + [(p, False) for p in self._user_sources]

            for p, is_auto in ordered:
                label = 'Auto (Save Garage)' if is_auto else 'Thủ công'
                if os.path.isfile(p) and p.lower().endswith('.zip'):
                    glb_n, json_n = 0, 0
                    try:
                        zf = zipfile.ZipFile(p, 'r')
                        self._zips[p] = zf
                        for info in zf.infolist():
                            if info.is_dir():
                                continue
                            ext = self._register_entry(info.filename, ('zip', p, info.filename))
                            if ext == '.glb':
                                glb_n += 1
                            elif ext == '.json':
                                json_n += 1
                        self._source_stats.append({
                            'path': p, 'kind': 'zip', 'auto': is_auto, 'label': label,
                            'glb_count': glb_n, 'json_count': json_n, 'ok': True, 'error': ''
                        })
                    except Exception as e:
                        self._source_stats.append({
                            'path': p, 'kind': 'zip', 'auto': is_auto, 'label': label,
                            'glb_count': 0, 'json_count': 0, 'ok': False, 'error': str(e)
                        })
                elif os.path.isdir(p):
                    glb_n, json_n = 0, 0
                    try:
                        for root, _, fnames in os.walk(p):
                            for fn in fnames:
                                full = os.path.join(root, fn)
                                rel = os.path.relpath(full, p)
                                ext = self._register_entry(rel, ('dir', full))
                                if ext == '.glb':
                                    glb_n += 1
                                elif ext == '.json':
                                    json_n += 1
                        self._source_stats.append({
                            'path': p, 'kind': 'folder', 'auto': is_auto, 'label': label,
                            'glb_count': glb_n, 'json_count': json_n, 'ok': True, 'error': ''
                        })
                    except Exception as e:
                        self._source_stats.append({
                            'path': p, 'kind': 'folder', 'auto': is_auto, 'label': label,
                            'glb_count': 0, 'json_count': 0, 'ok': False, 'error': str(e)
                        })
                else:
                    self._source_stats.append({
                        'path': p, 'kind': 'missing', 'auto': is_auto, 'label': label,
                        'glb_count': 0, 'json_count': 0, 'ok': False,
                        'error': 'Không tìm thấy file/thư mục'
                    })

    def rescan_auto_sources(self):
        with self._lock:
            self._auto_sources = self._discover_auto_sources()
            self.rebuild_index()
        return {'ok': True, 'status': self.status()}

    def add_sources(self, paths):
        added = []
        errors = []
        with self._lock:
            for raw in paths:
                if not raw or not isinstance(raw, str):
                    continue
                p = os.path.abspath(raw.strip().strip('"'))
                if not os.path.exists(p):
                    errors.append(['Không tồn tại: {x}', p])
                    continue
                if os.path.isfile(p) and not p.lower().endswith('.zip'):
                    errors.append(['Chỉ hỗ trợ file .zip hoặc thư mục: {x}', p])
                    continue
                if p not in self._user_sources:
                    self._user_sources.append(p)
                    added.append(p)
            if added:
                self._auto_sources = self._discover_auto_sources()
                why = self._save_config()
                if why:
                    errors.append(['config.json: {x}', why])
                self.rebuild_index()
        return {'ok': len(errors) == 0 or len(added) > 0, 'added': added, 'errors': errors, 'status': self.status()}

    def remove_source(self, path):
        with self._lock:
            ap = os.path.abspath(path)
            if ap in self._user_sources:
                self._user_sources.remove(ap)
                self._save_config()
            elif ap in self._auto_sources:
                self._auto_sources.remove(ap)
            self.rebuild_index()
        return {'ok': True, 'status': self.status()}

    def status(self):
        with self._lock:
            total_glb = sum(1 for k in self._index if k.endswith('.glb'))
            total_json = sum(1 for k in self._index if k.endswith('.json'))
            auto_count = sum(1 for s in self._source_stats if s.get('auto') and s.get('ok'))
            return {
                'ready': total_glb > 0,
                'total_glb': total_glb,
                'total_json': total_json,
                'auto_count': auto_count,
                'sixng_count': len(self._sixng_models),
                'sources': list(self._source_stats),
            }

    def has_model_3d(self, model_name):
        return self.model_source_type(model_name) != 'none'

    def model_source_type(self, model_name):
        m = os.path.basename(model_name or '').lower()
        if not m:
            return 'none'
        with self._lock:
            has_flat_glb = (m + '.glb') in self._index
            has_mmhq_meta = ((m + '_parts.opts.json') in self._index) or ((m + '.opts.json') in self._index)
            if has_flat_glb and has_mmhq_meta:
                return 'mm-hq'
            s_entry = self._sixng_models.get(m)
            if s_entry and s_entry.get('glb_key') in self._index:
                return 'sixng'
            if has_flat_glb:
                return 'glb'
            return 'none'

    def _locate(self, filename):
        k = _norm_key(filename)
        ext = os.path.splitext(k)[1].lower()
        if not k or ext not in ALLOWED_EXTS:
            return None, ''
        with self._lock:
            return self._index.get(k) or self._index.get(os.path.basename(k)), ext

    def _zip(self, zp):
        with self._lock:
            zf = self._zips.get(zp)
            if zf is None:
                zf = self._zips[zp] = zipfile.ZipFile(zp, 'r')
            return zf, self._zip_locks.setdefault(zp, threading.Lock())

    def _read_zip(self, filename, loc):
        for again in (True, False):
            try:
                zf, lock = self._zip(loc[1])
                with lock:
                    if zf.getinfo(loc[2]).file_size > MAX_FILE:
                        raise ValueError('too big')
                    return zf.read(loc[2])
            except Exception as e:              # damaged, packed in a way Python can't read, or closed by a new scan meanwhile
                if not again or 'closed' not in str(e):
                    _warn(filename, e)
                    return None

    def read_bytes(self, filename):
        # the index lock is held for the lookup only, so the parts of a car are read side by side
        loc, ext = self._locate(filename)
        if not loc:
            return None, None
        if loc[0] == 'zip':
            data = self._read_zip(filename, loc)
            if data is None:
                return None, None
        else:
            try:
                with open(loc[1], 'rb') as f:
                    data = f.read()
            except OSError as e:
                _warn(filename, e)
                return None, None
        return data, MIME_TYPES.get(ext, 'application/octet-stream')

    def reader(self, filename):
        """read(start, count) -> bytes, for a look at a big file's head without reading it all; None: no such file."""
        loc, _ = self._locate(filename)
        if not loc:
            return None

        def read(start, count):
            if loc[0] == 'zip':
                zf, lock = self._zip(loc[1])
                with lock, zf.open(loc[2]) as f:
                    f.seek(start)
                    return f.read(count)
            with open(loc[1], 'rb') as f:
                f.seek(start)
                return f.read(count)
        return read

    def etag(self, filename):
        """A tag that changes with the file, or None: lets the browser keep a model it already has."""
        loc, _ = self._locate(filename)
        if not loc:
            return None
        try:
            if loc[0] == 'zip':
                info = self._zip(loc[1])[0].getinfo(loc[2])
                return '"z%x-%x"' % (info.CRC, info.file_size)
            st = os.stat(loc[1])
            return '"f%x-%x"' % (st.st_mtime_ns, st.st_size)
        except (OSError, KeyError, ValueError, zipfile.BadZipFile):
            return None

    def _read_json(self, filename):
        raw, _ = self.read_bytes(filename)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except ValueError as e:
            _warn(filename, e)
            return None

    def hq_index(self):
        """What the high-quality viewer needs to know of all the files: their names, and from Save Garage's index.json
        the factory paint, the named colours and the rims' zone files. Zone files are found here when it lists none."""
        with self._lock:
            if self._hq_index is not None:
                return self._hq_index
            scan = self._scan
            files = sorted(k for k in self._index if '/' not in k)
        ix = self._read_json('index.json')
        ix = ix if isinstance(ix, dict) else {}
        out = {k: ix.get(k) or d for k, d in (('paint', {}), ('colours', []), ('rimZones', {}), ('labelRegions', {}))}
        out['files'] = files
        if not out['rimZones']:
            for f in files:
                if f.startswith('wheel_') and f.endswith('_parts.opts.json'):
                    opts = self._read_json(f)
                    for mesh in (opts.get('meshes') if isinstance(opts, dict) else None) or {}:
                        out['rimZones'][mesh] = f
        with self._lock:
            if self._scan == scan:              # not of files that were changed meanwhile
                self._hq_index = out
        return out

    def _get_game_tables(self):
        with self._lock:
            if self._game_cache is not None:
                return self._game_cache
            fit_out = {}
            paint_out = {}
            tint_out = {}
            raw, _ = self.read_bytes('game.json')
            if raw:
                try:
                    g = json.loads(raw)
                    for k, v in (g.get('fit') or {}).items():
                        hx = _safe_hex8(k)
                        if hx:
                            fit_out[hx] = v
                    # Exact Save Garage paint word tables: P/S/T/Q/V -> [fin_words(84), col_words(250), spec_words(420)]
                    p = g.get('paint') or {}
                    cols = p.get('col') or []
                    fins = p.get('fin') or []
                    specs = p.get('spec') or []
                    for ch, arrs in (p.get('w') or {}).items():
                        if not isinstance(arrs, list) or len(arrs) < 2:
                            continue
                        fin_words = arrs[0] if len(arrs) > 0 and isinstance(arrs[0], list) else []
                        col_words = arrs[1] if len(arrs) > 1 and isinstance(arrs[1], list) else []
                        spec_words = arrs[2] if len(arrs) > 2 and isinstance(arrs[2], list) else []
                        for i, w in enumerate(fin_words):
                            hx = _safe_hex8(w)
                            if hx and i < len(fins) and isinstance(fins[i], list) and fins[i]:
                                frow = fins[i]
                                paint_out[hx] = {
                                    'ch': ch, 'kind': 'fin',
                                    'name': str(frow[0]),
                                    'rough': float(frow[2]) if len(frow) > 2 and isinstance(frow[2], (int, float)) else 0.0,
                                    'metal': float(frow[3]) if len(frow) > 3 and isinstance(frow[3], (int, float)) else 0.0,
                                }
                        for i, w in enumerate(col_words):
                            hx = _safe_hex8(w)
                            if hx and i < len(cols) and isinstance(cols[i], list) and cols[i]:
                                crow = cols[i]
                                hex6 = str(crow[0]).lstrip('#')
                                if len(hex6) == 6:
                                    paint_out[hx] = {
                                        'ch': ch, 'kind': 'col',
                                        'hex': '#' + hex6,
                                        'name': str(crow[1]) if len(crow) > 1 else '',
                                    }
                        for i, w in enumerate(spec_words):
                            hx = _safe_hex8(w)
                            if hx and i < len(specs):
                                srow = specs[i]
                                hex6 = ''
                                if isinstance(srow, list) and srow:
                                    hex6 = str(srow[0]).lstrip('#')
                                elif isinstance(srow, str):
                                    hex6 = srow.lstrip('#')
                                if len(hex6) == 6:
                                    paint_out[hx] = {'ch': ch, 'kind': 'spec', 'hex': '#' + hex6}
                    # Exact Save Garage window tint table
                    for k, v in (g.get('tint') or {}).items():
                        hx = _safe_hex8(k)
                        if hx and isinstance(v, list) and len(v) >= 2:
                            hex6 = str(v[1]).lstrip('#')
                            if len(hex6) == 6:
                                tint_out[hx] = {
                                    'hex': '#' + hex6,
                                    'name': str(v[2]) if len(v) > 2 else '',
                                }
                except Exception as e:
                    _warn('game.json', e)
            self._game_cache = {'fit': fit_out, 'paint': paint_out, 'tint': tint_out}
            return self._game_cache

    def _get_factory_paint(self, model_name):
        with self._lock:
            if self._index_paint is None:
                out = {}
                raw, _ = self.read_bytes('index.json')
                if raw:
                    try:
                        d = json.loads(raw)
                        for mk, pv in (d.get('paint') or {}).items():
                            if isinstance(pv, dict):
                                out[mk.lower()] = {
                                    ch: ('#' + str(hx).lstrip('#'))
                                    for ch, hx in pv.items()
                                    if isinstance(hx, str) and len(hx.lstrip('#')) == 6
                                }
                    except Exception as e:
                        _warn('index.json', e)
                self._index_paint = out
            return self._index_paint.get((model_name or '').lower(), {})

    def _find_fallback_wheel_url(self, wheel_key=None):
        with self._lock:
            if wheel_key and wheel_key in self._index:
                return '/3d/' + wheel_key
            # Try to find a generic wheel glb in indexed mm-hq/sixng assets
            for k in self._index:
                if k.endswith('.glb') and (k.startswith('wheel_') or k.startswith('rim_')):
                    return '/3d/' + k
        return ''

    def model_meta(self, model_name):
        """What the page asks first about a car: which kind of 3D file it has, and what viewer-legacy.js needs to show a plain one."""
        m = os.path.basename(model_name or '').lower()
        src_type = self.model_source_type(m)
        with self._lock:
            s_entry = self._sixng_models.get(m) or {}
            if src_type == 'sixng' and s_entry.get('glb_key'):
                glb_key = s_entry['glb_key']
            elif (m + '.glb') in self._index:
                glb_key = m + '.glb'
            else:
                glb_key = ''

            if m not in self._meta_cache:
                sixng_meta = None
                if s_entry.get('json_key'):
                    raw_sj, _ = self.read_bytes(s_entry['json_key'])
                    if raw_sj:
                        try:
                            sixng_meta = _parse_sixng_wheel_mounts(json.loads(raw_sj))
                            sixng_meta['default_wheel_url'] = self._find_fallback_wheel_url(s_entry.get('wheel_key'))
                        except Exception as e:
                            _warn(s_entry['json_key'], e)
                            sixng_meta = None

                self._meta_cache[m] = sixng_meta
            sixng_meta = self._meta_cache[m]
            gt = self._get_game_tables()

        return {
            'model': m,
            'has_glb': bool(glb_key),
            'format': src_type,
            'glb_url': ('/3d/' + glb_key) if glb_key else '',
            'factory_paint': self._get_factory_paint(m),
            'sixng': sixng_meta,
            'fit': gt['fit'],
            'paint_words': gt['paint'],
            'tint_words': gt['tint'],
        }


def pick_native_paths(kind='zip'):
    """Open a native OS File/Folder picker dialog. Uses PowerShell STA on Windows (works even with embedded Python)."""
    if sys.platform.startswith('win'):
        if kind == 'folder':
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms; "
                "$d = New-Object System.Windows.Forms.FolderBrowserDialog; "
                "$d.Description = 'Chon thu muc chua file 3D (.glb / mm-hq / SixNG)'; "
                "if ($d.ShowDialog() -eq 'OK') { Write-Output $d.SelectedPath }"
            )
        else:
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms; "
                "$d = New-Object System.Windows.Forms.OpenFileDialog; "
                "$d.Title = 'Chon file .zip chua model 3D (.glb / mm-hq / SixNG)'; "
                "$d.Filter = 'ZIP files (*.zip)|*.zip|All files (*.*)|*.*'; "
                "$d.Multiselect = $true; "
                "if ($d.ShowDialog() -eq 'OK') { $d.FileNames | ForEach-Object { Write-Output $_ } }"
            )
        try:
            p = subprocess.run(
                ['powershell', '-NoProfile', '-STA', '-Command', ps],
                capture_output=True, text=True, timeout=180
            )
            return [line.strip() for line in (p.stdout or '').splitlines() if line.strip()]
        except Exception:
            return []

    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes('-topmost', True)
        if kind == 'folder':
            res = filedialog.askdirectory(title='Chon thu muc 3D (.glb / mm-hq / SixNG)')
            root.destroy()
            return [res] if res else []
        else:
            res = filedialog.askopenfilenames(
                title='Chon file .zip 3D (.glb / mm-hq / SixNG)',
                filetypes=[('ZIP files', '*.zip'), ('All files', '*.*')]
            )
            root.destroy()
            return list(res) if res else []
    except Exception:
        return []
