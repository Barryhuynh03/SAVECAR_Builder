#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""SAVECAR_builder v5.1: Save Garage's viewer served, 3D index, request guard, parallel reads. Needs ../engine."""
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
import zipfile
from unittest import mock

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import assets3d  # noqa: E402
import server  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        r = self.tmp.name
        self.ui = os.path.join(r, 'app', 'ui')
        cb = os.path.join(r, 'app', 'savecar_builder')
        for d in (cb, os.path.join(self.ui, 'vendor', 'three', 'build'), os.path.join(self.ui, 'mm-hq')):
            os.makedirs(d)
        self.put('viewer3d.js', 'export class Showroom { async loadHQ() {} }')
        self.put('vendor/three/build/three.module.min.js', 'export const REVISION = "170";')
        self.put('app.js', 'secret')
        self.put('mm-hq/car.glb', 'GLB')
        self.put('mm-hq/car.opts.json', '{"categories": [], "factory": {}}')
        self.put('mm-hq/car_parts.opts.json', '{"partGeometry": {}}')
        self.put('mm-hq/wheel_x_parts.opts.json', '{"meshes": {"rimmesh": "AA=="}}')
        self.mgr = assets3d.AssetManager3D(app_dir=os.path.join(r, 'app'), here_dir=cb, config_path=os.path.join(cb, 'config.json'))
        self.old = server.ASSETS_3D, server.UI_DIR
        server.ASSETS_3D, server.UI_DIR = self.mgr, self.ui
        self.srv = server.ThreadingHTTPServer(('127.0.0.1', 0), server.H)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.port = self.srv.server_address[1]

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.mgr._close_zips()
        server.ASSETS_3D, server.UI_DIR = self.old
        self.tmp.cleanup()

    def put(self, rel, text):
        with open(os.path.join(self.ui, *rel.split('/')), 'w') as f:
            f.write(text)

    def req(self, path, data=None, **headers):
        r = urllib.request.Request('http://127.0.0.1:%d%s' % (self.port, path), data=data, headers={k.replace('_', '-'): v for k, v in headers.items()})
        try:
            with urllib.request.urlopen(r, timeout=5) as x:
                return x.status, x.read(), x.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read(), e.headers


class TestAnswers(Base):
    """Whatever is asked, there is an answer, and one request never holds up the others."""
    def test_bad_requests(self):
        for body in (b'null', b'[]', b'1', b'{', b'[' * 100000):
            self.assertEqual(self.req('/api/build', body)[0], 400, body[:9])
        for path, body in (('/api/build', {'model': 'sultan', 'set': 5}), ('/api/randomize', {'model': 'sultan', 'have': 3}), ('/api/3d/import', {'paths': 7})):
            s, b, _ = self.req(path, json.dumps(body).encode())
            self.assertIn(s, (200, 500), path)
            self.assertIsInstance(json.loads(b), dict)

    def test_too_long(self):
        for n in ('-1', str(10 ** 12)):
            with socket.create_connection(('127.0.0.1', self.port), 5) as c:
                c.sendall(('POST /api/build HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nContent-Length: %s\r\n\r\n' % (self.port, n)).encode())
                self.assertIn(b' 400 ', c.recv(100))

    def test_a_page_that_stops_reading(self):
        """The answer is sent after LOCK is let go."""
        held = []
        real = server.H.send

        def send(h, *a, **k):
            held.append(server.LOCK.locked())
            return real(h, *a, **k)
        with mock.patch.object(server.H, 'send', send):
            for p in ('/api/model?m=sultan', '/api/model?m=nope', '/api/configs?m=sultan', '/api/borrow?m=sultan&slot=spoiler', '/api/borrow?m=sultan', '/api/borrow?m=nope'):
                self.assertEqual(self.req(p)[0], 404 if 'nope' in p else 200, p)
        self.assertEqual(held, [False] * 6)

    def test_not_in_a_page_of_another_site(self):
        for p in ('/', '/api/presets'):
            self.assertEqual(self.req(p)[2]['Content-Security-Policy'], "frame-ancestors 'self'")

    def test_every_listed_car_opens(self):
        got = [m['model'] for m in server.models()]
        self.assertTrue(all(got))
        self.assertEqual(len(got), len(set(got)))

    def test_words_as_a_seed(self):
        run = lambda salt: subprocess.run([sys.executable, '-c', "import server, random_builder as rb; print(rb.text_seed('abc'), server.batch_req({'model': 'sultan', 'count': 1, 'seed': 'abc'})['items'][0]['code'])"],
                                          cwd=os.path.dirname(server.__file__), env=dict(os.environ, PYTHONHASHSEED=salt), capture_output=True, text=True, check=True).stdout
        self.assertEqual(run('1'), run('2'))


class TestDamaged(Base):
    def test_damaged_file_in_a_zip(self):
        p = os.path.join(self.tmp.name, 'x.zip')
        with zipfile.ZipFile(p, 'w') as z:
            z.writestr('index.json', b'{"paint": {}}' * 50)
            z.writestr('sultan.glb', b'GLB')
        with open(p, 'r+b') as f:
            f.seek(60)
            f.write(b'XXXX')
        self.mgr.add_sources([p])
        self.assertEqual(self.req('/api/3d/index')[0], 200)
        self.assertEqual(self.req('/3d/index.json')[0], 404)
        self.assertEqual(self.req('/3d/sultan.glb')[1], b'GLB')

    def test_rim_file_that_is_a_list(self):
        self.put('mm-hq/wheel_y_parts.opts.json', '[1]')
        self.mgr.rescan_auto_sources()
        self.assertEqual(json.loads(self.req('/api/3d/index')[1])['rimZones'], {'rimmesh': 'wheel_x_parts.opts.json'})


class TestRoutes(Base):
    def test_viewer_files_of_save_garage(self):
        self.assertEqual(self.req('/sg/viewer3d.js')[0], 200)
        s, body, h = self.req('/sg/vendor/three/build/three.module.min.js')
        self.assertEqual((s, h['Content-Type'].split(';')[0]), (200, 'text/javascript'))

    def test_nothing_else_of_save_garage(self):
        for p in ('/sg/app.js', '/sg/mm-hq/car.glb', '/sg/vendor/../app.js', '/sg/vendor/%2e%2e/app.js', '/sg/vendor/..%5capp.js', '/sg/vendor'):
            self.assertEqual(self.req(p)[0], 404, p)

    def test_own_scripts(self):
        for p in ('/viewer3d.js', '/web/viewer-hq.js', '/web/hqspec.js', '/web/viewer-legacy.js', '/web/viewer-motion.js', '/web/vendor/cannon-es.js'):
            self.assertEqual(self.req(p)[0], 200, p)
        self.assertEqual(self.req('/web/package.json')[0], 404)

    def test_rooms_behind_a_car(self):
        for p, kind in (('garage.glb', 'model/gltf-binary'), ('workshop.json', 'application/json'), ('workshop_lm.webp', 'image/webp')):
            s, body, h = self.req('/web/backdrops/' + p)
            self.assertEqual((s, h['Content-Type']), (200, kind), p)
            self.assertTrue(body)
        for p in ('nothing.glb', '../hqspec.js', '%2e%2e/hqspec.js', 'garage.py', ''):
            self.assertEqual(self.req('/web/backdrops/' + p)[0], 404, p)

    def test_scans_laid_on_a_car(self):
        for p in ('rubber', 'rubber_c', 'leather', 'carpet', 'disc', 'disc_c'):
            s, body, h = self.req('/web/materials/%s.webp' % p)
            self.assertEqual((s, h['Content-Type'], body[8:12]), (200, 'image/webp', b'WEBP'), p)
        for p in ('nothing.webp', '../hqspec.js', ''):
            self.assertEqual(self.req('/web/materials/' + p)[0], 404, p)

    def test_mm_hq_alias_and_etag(self):
        s, body, h = self.req('/mm-hq/car.glb')
        self.assertEqual((s, body), (200, b'GLB'))
        self.assertEqual(self.req('/mm-hq/car.glb', If_None_Match=h['ETag'])[0], 304)

    def test_index_without_an_index_json(self):
        s, body, _ = self.req('/api/3d/index')
        d = json.loads(body)
        self.assertIn('car.glb', d['files'])
        self.assertEqual(d['rimZones'], {'rimmesh': 'wheel_x_parts.opts.json'})

    def test_index_keeps_index_json(self):
        self.put('mm-hq/index.json', json.dumps({'paint': {'car': {'P': 'aabbcc'}}, 'rimZones': {'a': 'b'}, 'files': ['gone.glb']}))
        self.mgr.rebuild_index()
        d = json.loads(self.req('/api/3d/index')[1])
        self.assertEqual((d['paint'], d['rimZones']), ({'car': {'P': 'aabbcc'}}, {'a': 'b'}))
        self.assertNotIn('gone.glb', d['files'])

    def test_status_says_whether_the_hq_viewer_is_there(self):
        self.assertTrue(json.loads(self.req('/api/3d/status')[1])['hq_viewer'])
        self.put('viewer3d.js', 'export class Showroom {}')
        self.assertFalse(json.loads(self.req('/api/3d/status')[1])['hq_viewer'])


class TestGuard(Base):
    def test_other_sites_cannot_post(self):
        ok = 'http://127.0.0.1:%d' % self.port
        self.assertEqual(self.req('/api/3d/rescan', b'{}', Origin=ok)[0], 200)
        self.assertEqual(self.req('/api/3d/rescan', b'{}')[0], 200)
        self.assertEqual(self.req('/api/3d/rescan', b'{}', Origin='https://evil.example')[0], 403)
        self.assertEqual(self.req('/api/3d/rescan', b'{}', Origin='null')[0], 403)
        self.assertEqual(self.req('/api/3d/status', Host='evil.example:%d' % self.port)[0], 403)


class TestReads(unittest.TestCase):
    def test_a_slow_zip_does_not_hold_up_a_folder_file(self):
        with tempfile.TemporaryDirectory() as r:
            os.makedirs(os.path.join(r, 'app', 'ui', 'mm-hq'))
            cb = os.path.join(r, 'app', 'savecar_builder')
            os.makedirs(cb)
            with open(os.path.join(r, 'app', 'ui', 'mm-hq', 'a.glb'), 'wb') as f:
                f.write(b'A')
            z = os.path.join(r, 'p.zip')
            with zipfile.ZipFile(z, 'w') as zf:
                zf.writestr('b.glb', b'B')
            m = assets3d.AssetManager3D(app_dir=os.path.join(r, 'app'), here_dir=cb, config_path=os.path.join(cb, 'config.json'))
            m.add_sources([z])
            zf = m._zips[os.path.abspath(z)]
            real, go = zf.read, threading.Event()
            zf.read = lambda n: (go.wait(5), real(n))[1]
            got = {}
            t = threading.Thread(target=lambda: got.update(b=m.read_bytes('b.glb')[0]))
            t.start()
            time.sleep(0.05)
            t0 = time.time()
            self.assertEqual(m.read_bytes('a.glb')[0], b'A')
            self.assertLess(time.time() - t0, 1)
            go.set()
            t.join()
            self.assertEqual(got['b'], b'B')
            m._close_zips()


class TestSources(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = self.tmp.name
        self.fake_app = os.path.join(self.root, 'app')
        self.fake_cb = os.path.join(self.fake_app, 'savecar_builder')
        os.makedirs(self.fake_cb, exist_ok=True)
        self.cfg_path = os.path.join(self.fake_cb, 'config.json')

    def tearDown(self):
        self.tmp.cleanup()

    def _make_mgr(self):
        return assets3d.AssetManager3D(app_dir=self.fake_app, here_dir=self.fake_cb, config_path=self.cfg_path)

    def test_auto_detect_save_garage_and_user_priority(self):
        # Create Save Garage cache folders: app/ui/mm-hq and app/models3d
        ui_mmhq = os.path.join(self.fake_app, 'ui', 'mm-hq')
        m3d_cache = os.path.join(self.fake_app, 'models3d')
        os.makedirs(ui_mmhq, exist_ok=True)
        os.makedirs(m3d_cache, exist_ok=True)
        with open(os.path.join(ui_mmhq, 'elegy.glb'), 'wb') as f:
            f.write(b'AUTO_GLB')
        with open(os.path.join(m3d_cache, 'rhino.glb'), 'wb') as f:
            f.write(b'CACHE_RHINO')

        # Create user zip with newer elegy.glb
        user_zip = os.path.join(self.root, 'user_pack.zip')
        with zipfile.ZipFile(user_zip, 'w') as zf:
            zf.writestr('elegy.glb', b'USER_GLB')
            zf.writestr('elegy_parts.opts.json', json.dumps({'partGeometry': {}}))

        mgr = self._make_mgr()
        st = mgr.status()
        self.assertTrue(st['ready'])
        self.assertTrue(any(s.get('auto') for s in st['sources']))
        self.assertTrue(mgr.has_model_3d('elegy'))
        self.assertTrue(mgr.has_model_3d('rhino'))

        # User import should override auto-detected elegy.glb
        mgr.add_sources([user_zip])
        raw, _ = mgr.read_bytes('elegy.glb')
        self.assertEqual(raw, b'USER_GLB')
        self.assertEqual(mgr.model_source_type('elegy'), 'mm-hq')
        self.assertEqual(mgr.model_source_type('rhino'), 'glb')
        self.assertEqual(mgr.model_source_type('missingcar'), 'none')

    def test_rescan_auto_sources_finds_new_cache_dir(self):
        mgr = self._make_mgr()
        self.assertFalse(mgr.has_model_3d('buzzard'))

        cache_dir = os.path.join(self.fake_app, 'cache', 'models3d')
        os.makedirs(cache_dir, exist_ok=True)
        with open(os.path.join(cache_dir, 'buzzard.glb'), 'wb') as f:
            f.write(b'BUZZARD_GLB')

        res = mgr.rescan_auto_sources()
        self.assertTrue(res['ok'])
        self.assertTrue(mgr.has_model_3d('buzzard'))

    def test_sixng_nested_folders_no_collision_and_wheel_mounts(self):
        sixng_dir = os.path.join(self.root, 'sixng_exports')
        for name, scale, rear_scale in [('rhino', 0.55, 0.62), ('bulldozer', 0.48, 0.70)]:
            d = os.path.join(sixng_dir, name)
            os.makedirs(d, exist_ok=True)
            with open(os.path.join(d, 'model.glb'), 'wb') as f:
                f.write(('GLB_' + name).encode())
            meta = {
                'wheelScale': scale,
                'wheelScaleRear': rear_scale,
                'wheel_mounts': [
                    {'name': 'wheel_lf', 'position': [-0.9, 0.4, 1.5]},
                    {'name': 'wheel_rf', 'position': [0.9, 0.4, 1.5]},
                    {'name': 'wheel_lr', 'position': [-0.95, 0.45, -1.4]},
                    {'name': 'wheel_rr', 'position': [0.95, 0.45, -1.4]},
                ],
            }
            with open(os.path.join(d, 'model.json'), 'w', encoding='utf-8') as f:
                json.dump(meta, f)

        mgr = self._make_mgr()
        mgr.add_sources([sixng_dir])

        self.assertEqual(mgr.model_source_type('rhino'), 'sixng')
        self.assertEqual(mgr.model_source_type('bulldozer'), 'sixng')

        rmeta = mgr.model_meta('rhino')
        bmeta = mgr.model_meta('bulldozer')
        self.assertTrue(rmeta['has_glb'])
        self.assertEqual(rmeta['format'], 'sixng')
        self.assertEqual(len(rmeta['sixng']['wheel_mounts']), 4)
        self.assertAlmostEqual(rmeta['sixng']['wheel_scale'], 0.55, places=3)
        self.assertAlmostEqual(rmeta['sixng']['wheel_scale_rear'], 0.62, places=3)

        # Ensure rhino and bulldozer model.glb do NOT overwrite each other
        r_bytes, _ = mgr.read_bytes(rmeta['glb_url'].replace('/3d/', '', 1))
        b_bytes, _ = mgr.read_bytes(bmeta['glb_url'].replace('/3d/', '', 1))
        self.assertEqual(r_bytes, b'GLB_rhino')
        self.assertEqual(b_bytes, b'GLB_bulldozer')

    def test_sixng_inside_zip_and_path_traversal_blocked(self):
        sixng_zip = os.path.join(self.root, 'sixng_pack.zip')
        with zipfile.ZipFile(sixng_zip, 'w') as zf:
            zf.writestr('vehicles/valkyrie/model.glb', b'VALK_GLB')
            zf.writestr('vehicles/valkyrie/model.json', json.dumps({
                'wheelScale': 0.4,
                'wheel_mounts': {'wheel_lf': [-0.8, 0.3, 1.2], 'wheel_rf': [0.8, 0.3, 1.2]},
            }))

        mgr = self._make_mgr()
        mgr.add_sources([sixng_zip])
        vmeta = mgr.model_meta('valkyrie')
        self.assertTrue(vmeta['has_glb'])
        self.assertEqual(vmeta['format'], 'sixng')
        self.assertEqual(len(vmeta['sixng']['wheel_mounts']), 2)
        v_bytes, _ = mgr.read_bytes(vmeta['glb_url'].replace('/3d/', '', 1))
        self.assertEqual(v_bytes, b'VALK_GLB')

        # Path traversal must return None
        bad, _ = mgr.read_bytes('../../etc/passwd')
        self.assertIsNone(bad)


if __name__ == '__main__':
    unittest.main()
