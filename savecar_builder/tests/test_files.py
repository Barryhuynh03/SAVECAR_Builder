#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Saved builds in a file, pictures, the fixes laid over Save Garage's viewer, and the 3D library found by itself."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import assets3d  # noqa: E402
import saves  # noqa: E402
import server as s  # noqa: E402
import sg_ui as ui  # noqa: E402


def build(n, **kw):
    return {'name': 'Xe %d' % n, 'model': 'elegy', 'plate': 'A', 'set': {}, 'fit': {}, 'swap': {}, 'code': 'SGV2-%d' % n, **kw}


class TestSaves(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        p = mock.patch.dict(os.environ, SAVECAR_BUILDER_DATA=os.path.join(self.dir.name, 'dữ liệu'))
        p.start()
        self.addCleanup(p.stop)

    def test_add_twice_and_remove(self):
        self.assertEqual(saves.read()['items'], [])
        self.assertEqual(saves.change({'add': [build(1), build(2)]})['added'], 2)
        r = saves.change({'add': [build(2), build(3)]})
        self.assertEqual((r['added'], [x['name'] for x in r['items']]), (1, ['Xe 3', 'Xe 1', 'Xe 2']))
        self.assertEqual([x['name'] for x in saves.change({'remove': r['items'][1]['id']})['items']], ['Xe 3', 'Xe 2'])

    def test_favourites(self):
        saves.change({'favs': ['0000000a', 'no', 5]})
        self.assertEqual(saves.change({'addFavs': ['0000000b']})['favs'], ['0000000a', '0000000b'])

    def test_junk_is_left_out(self):
        self.assertEqual(saves.change({'add': [None, 5, {}, {'name': 'x'}, build(1, model='<b>'), build(2, set=[1]), build(3)]})['added'], 1)

    def test_damaged_file(self):
        saves.change({'add': [build(1)]})
        saves.change({'add': [build(2)]})
        with open(saves.path(), 'w') as f:
            f.write('{"items": [')
        self.assertEqual([x['name'] for x in saves.read()['items']], ['Xe 1'])       # the copy before the last change
        self.assertTrue(any('damaged' in x for x in os.listdir(saves.folder())))
        self.assertEqual(len(saves.change({'add': [build(3)]})['items']), 2)

    def test_full(self):
        with mock.patch.object(saves, 'MAX_ITEMS', 2):
            saves.change({'add': [build(1), build(2)]})
            with self.assertRaises(saves.SaveError):
                saves.change({'add': [build(3)]})
        self.assertEqual(len(saves.read()['items']), 2)


class TestPatch(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(os.path.dirname(CB), 'ui', 'viewer3d.js'), encoding='utf-8') as f:
            self.src = f.read()

    def test_all_go_in_once(self):
        t, done = ui.apply(self.src)
        self.assertEqual(done, list(ui.NAMES))
        self.assertEqual(ui.apply(t), (t, []))
        self.assertEqual(ui.apply(self.src.replace('\n', '\r\n'))[0], t)

    def test_another_version_is_left_as_it_is(self):
        with open(os.path.join(ui.DIR, 'wheels.patch'), encoding='utf-8') as f:
            old = ui.hunks(f.read())[-1][0]
        changed = self.src.replace(old, old + '\n// new')
        t, done = ui.apply(changed.replace(old, '// gone'))
        self.assertNotIn('wheels', done)
        self.assertNotIn('lateralOnly', t)          # nothing of a patch that does not go in whole
        self.assertEqual(ui.apply('hello'), ('hello', []))


class TestLibrary(unittest.TestCase):
    def test_found(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, XDG_DATA_HOME=d, LOCALAPPDATA=d):
            lib = os.path.join(d, 'drive', 'Garage Studio Models')
            os.makedirs(os.path.join(lib, 'mm-hq'))
            os.makedirs(os.path.join(d, 'GarageDevBuild'))
            with open(os.path.join(d, 'GarageDevBuild', 'model-location.json'), 'w') as f:
                json.dump({'folder': lib, 'activeFolder': 7}, f)
            if sys.platform != 'darwin':
                self.assertIn(os.path.join(lib, 'mm-hq'), assets3d.AssetManager3D(config_path=os.path.join(d, 'c.json'))._auto_sources)


class TestPictures(unittest.TestCase):
    def test_own_picture_first(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, 'art', 'vehicles'))
            self.assertEqual(ui.picture(d, 'hermes')['page'], 'https://six.mics.dev/vehicles/50-hermes')
            open(os.path.join(d, 'art', 'vehicles', 'hermes-320.webp'), 'wb').close()
            self.assertEqual(ui.picture(d, 'hermes'), {'pic': '/pic/hermes.webp'})
            self.assertEqual(ui.picture(d, 'nosuchcar'), {})

    def test_no_way_out_of_the_folder(self):
        for bad in ('../../x', 'a/b', '', None, 'a\\b', 'x.y', 'A'):
            self.assertIsNone(ui.local(CB, bad))

    def test_only_known_vehicles(self):
        self.assertFalse([m for m in ui.PAGES if s.garage.J(m) not in s.garage.MODELS])


if __name__ == '__main__':
    unittest.main()
