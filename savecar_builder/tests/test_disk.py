#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""What is written to disk: whole or not at all, and never over something that could not be read."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server  # noqa: E402,F401
import assets3d  # noqa: E402
import files  # noqa: E402
import learn  # noqa: E402
import saves  # noqa: E402


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


class Disk(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d = d.name
        p = mock.patch.dict(os.environ, SAVECAR_BUILDER_DATA=self.d)
        p.start()
        self.addCleanup(p.stop)

    def put(self, name, text, enc='utf-8'):
        with open(os.path.join(self.d, name), 'w', encoding=enc) as f:
            f.write(text if isinstance(text, str) else json.dumps(text))

    def get(self, name):
        with open(os.path.join(self.d, name), encoding='utf-8') as f:
            return json.load(f)

    def aside(self):
        return [n for n in os.listdir(self.d) if '.damaged-' in n]


class TestWriteWhole(Disk):
    def test_as_it_was_when_it_fails(self):
        p = os.path.join(self.d, 'a')
        files.write_whole(p, 'one')
        with mock.patch('os.replace', side_effect=PermissionError), mock.patch('time.sleep'):
            self.assertRaises(PermissionError, files.write_whole, p, 'two')
        self.assertRaises(ValueError, files.write_whole, p, 'a\ud83d')
        with mock.patch('os.fsync', side_effect=OSError(28, 'full')):
            self.assertRaises(OSError, files.write_whole, p, 'two')
        self.assertEqual((os.listdir(self.d), read(p)), (['a'], 'one'))

    def test_a_file_open_for_a_moment(self):
        p, real, n = os.path.join(self.d, 'a'), os.replace, []

        def busy(a, b):
            n.append(1)
            if len(n) < 3:
                raise PermissionError
            real(a, b)
        with mock.patch('os.replace', busy), mock.patch('time.sleep'):
            files.write_whole(p, 'x')
        self.assertEqual(read(p), 'x')

    @unittest.skipIf(os.name == 'nt', 'links and modes')
    def test_link_and_mode(self):
        real, link = os.path.join(self.d, 'real'), os.path.join(self.d, 'link')
        self.put('real', '{}')
        os.chmod(real, 0o600)
        os.symlink(real, link)
        files.write_whole(link, 'x')
        self.assertTrue(os.path.islink(link))
        self.assertEqual((read(real), os.stat(real).st_mode & 0o777), ('x', 0o600))


class TestLearned(Disk):
    def cars(self, n):
        return [{'id': str(i), 'model': 'sugoi', 'style': 'street', 'kind': '', 'like': {'a': str(i)}, 'stance': {}, 'bare': []} for i in range(n)]

    def new(self):
        return {'model': 'futo', 'style': 'drift', 'kind': '', 'like': {}, 'stance': {}, 'bare': []}

    def test_damaged(self):
        self.put('learned.json', json.dumps(self.cars(40))[:-20])
        learn.add(self.new())
        self.assertEqual((len(learn.own()), len(self.aside())), (1, 1))

    def test_damaged_with_the_copy_before(self):
        self.put('learned.json', self.cars(40))
        learn.add(self.new())
        self.put('learned.json', '[{')
        self.assertEqual(len(learn.own()), 40)

    def test_a_mark_from_notepad(self):
        self.put('learned.json', self.cars(40), 'utf-8-sig')
        learn.remove('3')
        self.assertEqual(len(learn.own()), 39)

    def test_can_not_be_read_now(self):
        self.put('learned.json', self.cars(40))
        with mock.patch.object(files, 'read_json', side_effect=PermissionError):
            self.assertRaises(OSError, learn.add, self.new())
            self.assertEqual(learn.own(), [])
        self.assertEqual(len(learn.own()), 40)

    def test_a_style_of_another_version_stays(self):
        self.put('learned.json', self.cars(3) + [{'style': 'new one', 'id': 'n'}])
        learn.remove('0')
        self.assertEqual(([x['id'] for x in learn.own()], [x['id'] for x in self.get('learned.json')]), (['1', '2'], ['1', '2', 'n']))


class TestSaved(Disk):
    def test_both_damaged_is_said(self):
        self.put('saved.json', '{"items": [')
        self.put('saved.json.bak', '')
        r = server.change_saved({})
        self.assertEqual((r['ok'], r['items'], len(r['damaged'])), (True, [], 2))
        self.assertEqual(server.change_saved({})['damaged'], [])

    def test_what_this_version_can_not_use_stays(self):
        self.put('saved.json', {'items': [{'name': 'a', 'model': 'sugoi'}, {'name': 5}], 'favs': []})
        for n in 'bc':
            r = saves.change({'add': [{'name': n, 'model': 'futo'}]})
        self.assertEqual(len(r['items']), 3)
        self.assertEqual(self.get('saved.json')['odd'], [{'name': 5}])

    def test_pins_one_by_one(self):
        self.put('saved.json', {'items': [], 'favs': ['aaaaaaaa', 'bbbbbbbb']})
        self.assertEqual(saves.change({'addFavs': ['cccccccc']})['favs'], ['aaaaaaaa', 'bbbbbbbb', 'cccccccc'])
        self.assertEqual(saves.change({'dropFavs': ['aaaaaaaa']})['favs'], ['bbbbbbbb', 'cccccccc'])

    def test_a_broken_character(self):
        r = server.change_saved({'add': [{'name': 'a\ud83d', 'model': 'sugoi'}]})
        self.assertFalse(r['ok'])
        self.assertEqual(saves.read()['items'], [])

    def test_move_in(self):
        base = os.path.join(self.d, 'share')
        old = os.path.join(base, 'car-builder' if sys.platform not in ('win32', 'darwin') else 'CarBuilder')
        os.makedirs(old)
        for n in ('saved.json', 'learned.json'):
            with open(os.path.join(old, n), 'w') as f:
                f.write('{"items": []}' if n == 'saved.json' else '[]')
        with mock.patch.dict(os.environ), mock.patch.object(saves, 'folder', lambda: os.path.join(base, 'SAVECAR')):
            del os.environ['SAVECAR_BUILDER_DATA']
            real, n = saves.shutil.copyfile, []

            def cut(a, b):
                n.append(1)
                if len(n) == 2:
                    raise OSError(28, 'full')
                return real(a, b)
            with mock.patch.object(saves.shutil, 'copyfile', cut):
                saves.move_in()
            self.assertFalse(os.path.isdir(saves.folder()))
            saves.move_in()
            self.assertEqual(sorted(os.listdir(saves.folder())), ['learned.json', 'saved.json'])


class TestSources(Disk):

    def test_full_disk_and_unplugged_drive(self):
        p = os.path.join(self.d, 'config.json')
        gone, here = os.path.join(self.d, 'usb'), os.path.join(self.d, 'here')
        os.mkdir(here)
        self.put('config.json', {'sources_3d': [gone], 'other': 1})
        a = assets3d.AssetManager3D(config_path=p)
        a.add_sources([here])
        self.assertEqual(self.get('config.json'), {'sources_3d': [gone, here], 'other': 1})
        with mock.patch('os.fsync', side_effect=OSError(28, 'full')):
            r = a.add_sources([self.d])
        self.assertTrue(r['errors'])
        self.assertEqual(self.get('config.json')['sources_3d'], [gone, here])


if __name__ == '__main__':
    unittest.main()
