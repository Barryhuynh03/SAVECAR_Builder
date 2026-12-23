#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""3D models Save Garage kept on this PC (kept.py), with made-up cars. Needs ../engine."""
import json
import os
import shutil
import struct
import sys
import tempfile
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import kept  # noqa: E402

A, B, C = 'aaaaaaaa', 'bbbbbbbb', 'cccccccc'


def box(name, x, y, z, at=(0, 0, 0), paint=False):
    """a box as a .glb"""
    v = [(sx * x + at[0], sy * y + at[1], sz * z + at[2]) for sx in (-.5, .5) for sy in (-.5, .5) for sz in (-.5, .5)]
    f = [0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3]
    data = b''.join(struct.pack('<3f', *p) for p in v) + struct.pack('<36H', *f)
    lo, hi = [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
    j = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': name}],
         'materials': [{'name': 'carpaint' if paint else 'dark', 'pbrMetallicRoughness': {'baseColorFactor': [.8, .1, .1, 1] if paint else [.1, .1, .1, 1]}}],
         'meshes': [{'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1, 'material': 0}]}], 'buffers': [{'byteLength': len(data)}],
         'bufferViews': [{'buffer': 0, 'byteLength': 96}, {'buffer': 0, 'byteOffset': 96, 'byteLength': 72}],
         'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': 8, 'type': 'VEC3', 'min': lo, 'max': hi}, {'bufferView': 1, 'componentType': 5123, 'count': 36, 'type': 'SCALAR'}]}
    t = json.dumps(j).encode()
    t += b' ' * (-len(t) % 4)
    return b'glTF' + struct.pack('<III', 2, 28 + len(t) + len(data), len(t)) + b'JSON' + t + struct.pack('<I', len(data)) + b'BIN\0' + data


def library(root, cars=(A, B, C)):
    """assets3d-cache with car 1 kept in pieces, car 2 as one high-detail file, car 3 never opened"""
    d = os.path.join(root, kept.FOLDER)
    os.makedirs(os.path.join(d, 'vehicles'), exist_ok=True)
    f = lambda n: {'file': 'vehicles/%s.glb' % n, 'bytes': 1}
    wheels = {'w%d' % i: dict(f('w%d' % i), role='wheel') for i in range(4)}
    v = {cars[0]: {'body': [f('body')], 'pieces': wheels, 'configurations': {'0': {'paint_linear': [.1, .2, .6], 'pieces': list(wheels), 'body_hidden': []}}},
         cars[1]: {'body': [f('gone')], 'pieces': {}, 'configurations': {'0': {'pieces': []}, '3': {'pieces': [], 'hd': f('whole')}}},
         cars[2]: {'body': [f('gone')], 'pieces': {}, 'configurations': {'0': {'pieces': []}}}}
    with open(os.path.join(d, 'manifest.json'), 'w') as h:
        json.dump({'format': 'save-garage-web3d/1', 'vehicles': v}, h)
    for n, b in [('body', box('body', 2, 1, 4.6, (0, .8, 0), True)), ('whole', box('body', 2.4, 2.4, 9, (0, 1.4, 0), True))] + \
            [('w%d' % i, box('wheel', .3, .7, .7, ((-1, 1)[i % 2], .35, (-1.4, 1.4)[i // 2]))) for i in range(4)]:
        with open(os.path.join(d, 'vehicles', n + '.glb'), 'wb') as h:
            h.write(b)
    return d


class TestKept(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        os.environ['SAVEGARAGE_DATA'] = self.dir
        self.k = kept.Kept(self.dir)

    def tearDown(self):
        os.environ.pop('SAVEGARAGE_DATA', None)

    def test_nothing_kept(self):
        self.assertEqual((self.k.cars(), self.k.way(A), self.k.car(A), self.k.file('a.glb')), ({}, None, None, None))

    def test_ways(self):
        d = library(self.dir)
        self.assertEqual([self.k.way(h) for h in (A, B, C)], [('0', 'web'), ('3', 'hd'), None])
        self.assertEqual(len(self.k.car(A)['files']), 5)
        os.remove(os.path.join(d, 'vehicles', 'w1.glb'))        # one wheel short: still a car
        self.assertEqual(self.k.way(A), ('0', 'web'))
        os.remove(os.path.join(d, 'vehicles', 'w2.glb'))
        self.assertIsNone(self.k.way(A))

    def test_only_model_files_inside(self):
        library(self.dir)
        for bad in ('../config.json', 'vehicles/../../x.glb', '/etc/passwd', 'manifest.json', 'vehicles\\body.glb', '', None, 'C:/x.glb'):
            self.assertIsNone(self.k.file(bad), bad)
        self.assertTrue(self.k.file('vehicles/body.glb'))

    def test_damaged_or_other_manifest(self):
        d = library(self.dir)
        for text in ('{', '[]', '{"format": "x", "vehicles": {}}', '{"format": "save-garage-web3d/1", "vehicles": 3}'):
            with open(os.path.join(d, 'manifest.json'), 'w') as f:
                f.write(text)
            self.assertEqual(kept.Kept(self.dir).cars(), {}, text)

    def test_own_copy_outlives_the_cache(self):
        os.environ['SAVECAR_BUILDER_DATA'] = os.path.join(self.dir, 'own')
        d, own = library(self.dir), kept.Store(self.k)
        self.assertEqual((own.keep_all(), own.keep_all()), (2, 0))      # nothing new: nothing copied
        shutil.rmtree(d)
        again = kept.Store(kept.Kept(self.dir))
        self.assertEqual([again.has(h) for h in (A, B, C)], [True, True, False])
        self.assertEqual(len(again.car(A)['files']), 5)
        self.assertTrue(again.file(A, 'vehicles/body.glb'))
        for h, rel in ((A, '../car.json'), (A, 'car.json'), ('..', 'x.glb'), ('', 'vehicles/body.glb'), (A, '../%s/vehicles/whole.glb' % B)):
            self.assertIsNone(again.file(h, rel), rel)
        os.remove(again.file(A, 'vehicles/body.glb'))
        self.assertIsNone(again.car(A))
        self.assertEqual(again.keep_all(), 0)

    def test_more_kept_later_is_added(self):
        os.environ['SAVECAR_BUILDER_DATA'] = os.path.join(self.dir, 'own2')
        d, own = library(self.dir), kept.Store(self.k)
        w = os.path.join(d, 'vehicles', 'w1.glb')
        os.rename(w, w + '.x')
        self.assertTrue(own.keep(A))
        self.assertEqual(len(own.car(A)['files']), 4)
        os.rename(w + '.x', w)
        self.assertTrue(own.keep(A))
        self.assertEqual(len(own.car(A)['files']), 5)


    def hd_car(self):
        """an edited car opened at High: the HD body in place of the web one, and pieces in high detail"""
        d = library(self.dir)
        m = os.path.join(d, 'manifest.json')
        with open(m) as f:
            j = json.load(f)
        v = j['vehicles'][A]
        v['hdcar'] = {'format': 1, 'body': [{'file': 'hd/body.glb', 'bytes': 1}]}
        os.makedirs(os.path.join(d, 'hd'))
        os.rename(os.path.join(d, 'vehicles', 'body.glb'), os.path.join(d, 'hd', 'body.glb'))
        for k, p in v['pieces'].items():
            p['hd'] = {'file': 'hd/%s.glb' % k, 'bytes': 1}
            os.rename(os.path.join(d, 'vehicles', k + '.glb'), os.path.join(d, 'hd', k + '.glb'))
        with open(m, 'w') as f:
            json.dump(j, f)
        return d

    def test_opened_in_high_detail(self):
        d = self.hd_car()
        self.assertEqual(self.k.way(A), ('0', 'mix'))
        self.assertEqual(len(self.k.car(A)['files']), 5)
        os.remove(os.path.join(d, 'hd', 'body.glb'))
        self.assertIsNone(self.k.way(A))

    def test_models_in_both_folders(self):
        """an old, empty cache beside the tool must not hide the desktop app's"""
        os.environ.pop('SAVEGARAGE_DATA')
        old, new = os.path.join(self.dir, 'app', 'data'), os.path.join(self.dir, 'home', 'SaveGarage')
        key = 'LOCALAPPDATA' if os.name == 'nt' else 'XDG_DATA_HOME'
        was = os.environ.get(key)
        os.environ[key] = os.path.join(self.dir, 'home')
        try:
            library(new)
            shutil.rmtree(os.path.join(library(old), 'vehicles'))
            k = kept.Kept(os.path.join(self.dir, 'app'))
            self.assertEqual([k.way(h) for h in (A, B)], [('0', 'web'), ('3', 'hd')])
        finally:
            os.environ.pop(key) if was is None else os.environ.update({key: was})

    def test_report_says_why(self):
        r = self.k.report()
        self.assertEqual((r['places'], r['list'], r['shown'], r['part']), ([], False, 0, []))
        c = os.path.join(self.dir, 'config.json')
        with open(c, 'w') as f:
            json.dump({'garlicSaves': {'key': 'x'}, 'models3d': {'assetsBase': 'y'}}, f)
        self.assertEqual([p['cache'] for p in self.k.report()['places']], [False])
        self.assertEqual(self.k.turn_on(), 1)
        with open(c) as f:
            self.assertEqual(json.load(f), {'garlicSaves': {'key': 'x'}, 'models3d': {'assetsBase': 'y', 'cache': True}})
        self.assertEqual([p['cache'] for p in self.k.report()['places']], [True])
        self.assertEqual(self.k.turn_on(), 0)
        d = library(self.dir)
        for i in (0, 1):
            os.remove(os.path.join(d, 'vehicles', 'w%d.glb' % i))
        r = self.k.report()
        self.assertEqual((r['list'], r['shown'], r['part']), (True, 1, [A]))

    def test_a_broken_config_is_left_alone(self):
        c = os.path.join(self.dir, 'config.json')
        with open(c, 'w') as f:
            f.write('{"a": 1,')
        self.assertEqual((self.k.turn_on(), self.k.report()['places'][0]['cache']), (0, None))
        with open(c) as f:
            self.assertEqual(f.read(), '{"a": 1,')


if __name__ == '__main__':
    unittest.main()
