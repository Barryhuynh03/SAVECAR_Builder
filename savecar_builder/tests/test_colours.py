#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The colour scheme of random builds (colours.py): what is picked goes with the body. Needs ../engine."""
import os
import random
import re
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server as s  # noqa: E402

C, paint = s.rb.colours, s.paint
CARS = ('elegy', 'sultan', 'dominator', 'baller2', 'banshee', 'gauntlet4', 'buffalo6')


class TestColours(unittest.TestCase):
    def test_tables(self):
        for l in [C.SHADES] + list(C.CALM.values()):
            for f, names in l.items():
                for n in names:
                    self.assertIn(n, C._AT)
                self.assertIn(f, C.SHADES)
        self.assertEqual(set(C.THEME), set(s.rb.THEMES))
        self.assertEqual(set(C.BODY) | {'police'}, set(s.rb.STYLES))

    def test_tone(self):
        for n, t in (('Anodized Red', 'red'), ('24K Gold', 'gold'), ('Twill Weave Matte Carbon', ''), ('Painted (Mẫu 2)', ''), ('Shiny Black Plastic · Torino Red #8A0D00 · Default', ''),
                     ('Blue · #001C59', 'blue'), ('Black · #262626', ''), ('Satin Black · Formula Red #D40000 · Gloss', 'red'), ('10% Black Tint', ''), ('Purple', 'purple'), ('Body Color · Blue #0F357D', '')):
            self.assertEqual(C.tone(n), t, n)

    def test_a_chosen_theme_gives_its_colour(self):
        for t, of in C.THEME.items():
            for i in range(20):
                f, n = C.body(random.Random(i), 'street', [t], {'yellow': 9}, asked=True)
                self.assertIn(f, of)

    def test_builds_keep_to_their_scheme(self):
        clash = 0
        for i in range(70):
            m, style = CARS[i % 7], [x for x in s.rb.STYLES if x != 'police'][i % 13]
            r, d = s.random_car(m, {'style': style, 'mode': 'full'}, 400 + i), s.model_slots(m)
            body = paint.FAMILY[paint.WHERE[r['fit'][paint.COLOUR]][1]]
            hues = set()
            for x in d['slots'] + d['extra']:
                k = x.get('slot') or x['id']
                w = r['set'].get(k) or r['fit'].get(k)
                if not w or k in paint.LABEL or C.NOT_OURS.search(x['label']) or not C.COLOURED.search(x['label'] + k):
                    continue
                n = next((o['name'] for o in x['options'] if o['w'] == w), '')
                hues |= {C.tone(n)} - {'', 'brown', body}
                if body not in ('black', 'grey') and x['label'].lower() in C.SIDES:
                    self.assertRegex(n, C.FOLLOWS, (m, style, x['label']))
            clash += len(hues) > 1
            self.assertFalse([1 for x in d['slots'] if x['slot'] == 'livery' for o in x['options'] if o['w'] == r['set'].get('livery') and C.wrap(o['name'])])
        self.assertLess(clash, 5)       # two colours beside the body's: 4 in 10 builds before

    def test_what_is_locked_stays(self):
        d = s.model_slots('elegy')
        x = next(x for x in d['slots'] if x['slot'] == 'respray_wheel_brake_caliper')
        w = next(o['w'] for o in x['options'] if o['name'].startswith('Purple'))
        for keep, left in (((), False), ((x['slot'],), True)):
            pick = {x['slot']: w}
            C.settle(d['slots'], d['extra'], pick, {}, {'body': 'red', 'accent': 'red', 'cloth': 'black', 'rims': 'black'}, keep)
            self.assertEqual(pick.get(x['slot']) == w, left)

    def test_police_is_left_alone(self):
        self.assertTrue(s.random_car('stanierg2', {'style': 'police'}, 3)['ok'])


if __name__ == '__main__':
    unittest.main()
