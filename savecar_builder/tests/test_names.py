#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Names, hashes and colour codes of all cars and parts (names.json). Needs ../engine."""
import os
import re
import sys
import tempfile
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['SAVECAR_BUILDER_DATA'] = tempfile.mkdtemp()
sys.path.insert(0, CB)
import data  # noqa: E402
import paint  # noqa: E402
import random_builder as rb  # noqa: E402
import server as s  # noqa: E402


class Names(unittest.TestCase):
    def test_every_car_s_hash_is_that_of_its_name(self):
        for m, v in data.ALL['vehicles'].items():
            self.assertEqual(int(v['joaat'], 16), s.garage.J(m) & 0xffffffff, m)

    def test_words_are_whole_and_a_list_holds_each_once(self):
        for m in ('elegy', 'sultan', 'buffalo6', 'double', 'sandkingxt', 'montagne'):
            d = s.model_slots(m)
            for c in d['slots'] + d['extra']:
                ws = [o['w'] for o in c['options']]
                self.assertEqual(len(ws), len(set(ws)), (m, c['label']))
                self.assertTrue(all(re.fullmatch('[0-9a-f]{8}', w) for w in ws), (m, c['label']))

    def test_a_colour_is_called_by_its_colour(self):
        self.assertEqual(s.part_name('0e91c84f'), 'Dark Grey · #4F4F4F')          # was "Interior Colormatch Stitching 50"
        self.assertFalse([n for n in data.ALL['names'].values() if re.match(r'Interior Colormatch Stitching \d+$', n)][60:])
        o = {o['w']: o for c in s.model_slots('elegy')['slots'] + s.model_slots('elegy')['extra'] for o in c['options']}
        self.assertEqual(o['00a559fa']['hex'], 'D9A600')            # "Yellow": the swatch beside it
        for w, c in data.CODES.items():
            self.assertRegex(w + c, '^[0-9a-f]{8}[0-9A-F]{6}$')

    def test_a_coat_of_the_body_is_not_called_black_metal(self):
        for w, coat in (('dc98cba9', 'P'), ('76143f5a', 'S'), ('56f90124', 'T')):
            self.assertEqual((s.part_name(w), data.COATS[w]), ('Painted', coat))
        self.assertEqual(s.part_name('3be9930c'), 'Black Metal')         # this one is black

    def test_logic_still_goes_by_what_a_part_is(self):
        w = next(w for w, n in data.WAS.items() if n.startswith('Livery ') and '#' in data.ALL['names'][w])
        self.assertTrue(s.whole_livery(w))
        w = next(w for w, n in data.WAS.items() if n.startswith('Paint Wear '))
        self.assertFalse(rb._is_globally_safe({'w': w, 'name': s.part_name(w), 'was': data.WAS[w]}))

    def test_a_name_of_ours_never_says_another_code_than_the_paint_table(self):
        for w, (k, i) in paint.WHERE.items():
            if k[1] == 'c' and w in data.ALL['names'] and '#' in data.ALL['names'][w]:
                self.assertIn(paint.COL[i][0].upper(), data.ALL['names'][w].upper(), w)

    def test_random_builds_leave_colours_without_a_value(self):
        for n in ('Indexed palette colour 150 (Mẫu 1)', 'Default', 'Default (Mẫu 4)', 'Textile palette assignment'):
            self.assertFalse(rb._is_globally_safe({'w': '00000000', 'name': n}), n)
        for n in ('Torino Red #8A0D00 · Default', 'Body Color · Default', 'Black'):
            self.assertTrue(rb._is_globally_safe({'w': '00000000', 'name': n}), n)


if __name__ == '__main__':
    unittest.main()
