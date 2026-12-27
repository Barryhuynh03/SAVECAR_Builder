#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The colour scheme of random builds (colours.py): what is picked goes with the body. Needs ../engine."""
import os
import random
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

    def test_pairs_are_harmonies(self):
        for a, l in C.PAIRS.items():
            for b in l:
                self.assertIn(C.rule(a, b), ('mono', 'near', 'triad', 'contrast', 'metal', 'pop'), (a, b))
        for a, b, want in (('blue', 'orange', 'contrast'), ('yellow', 'purple', 'contrast'), ('blue', 'red', 'triad'), ('blue', 'blue', 'mono'), ('purple', 'pink', 'near'), ('white', 'red', 'pop'),
                           ('green', 'gold', 'metal'), ('black', '', 'neutral'), ('red', '', 'plain')):
            self.assertEqual(C.rule(a, b), want)
        self.assertNotIn('green', C.PAIRS['red'])
        self.assertNotIn('red', C.PAIRS['green'])

    def test_schemes(self):
        for fam in C.PAIRS:
            for style in C.BODY:
                for i in range(60):
                    x = C.scheme(random.Random(i), fam, 'gold_bronze', style, {})
                    self.assertIn(x['accent'], ('', *C.PAIRS[fam]))
                    if x['rims'] == 'brown':                # bronze rims are the accent, or go with it
                        self.assertIn(x['accent'], ('', 'gold', 'orange'))
                        self.assertNotIn(fam, ('orange', 'pink'))
                    if style == 'murdered':
                        self.assertEqual((x['accent'], x['rims']), ('', 'black'))
        self.assertEqual(C.scheme(random.Random(1), 'blue', 'chrome_vip', 'donk', {}, lead='gold')['accent'], 'gold')
        said = [C.scheme(random.Random(i), 'blue', 'gold_bronze', 'street', {}, True)['accent'] for i in range(200)]
        self.assertGreater(said.count('gold'), 150)         # the theme the user chose

    def test_an_accent_is_small_and_seen_twice(self):
        big = twice = calipers = n = 0
        for i in range(60):
            m = CARS[i % 7]
            r, d = s.random_car(m, {'style': ('drift', 'showcar', 'street', 'track')[i % 4], 'mode': 'full'}, 900 + i), s.model_slots(m)
            h = r['harmony']
            if h['accent'] in ('', h['body']):
                continue
            n += 1
            on = {x['label'] for x in d['slots'] + d['extra'] for o in x['options'] if o['w'] == (r['set'].get(x.get('slot')) or r['fit'].get(x.get('id'))) and C.tone(o['name']) == h['accent']}
            big += len([x for x in on if C.LARGE.search(x)]) > 1
            twice += C.seen(d['slots'], d['extra'], r['set'], r['fit'], h) > 1
            calipers += 'Brake calipers' in on
        self.assertGreater(n, 20)
        self.assertEqual(big, 0)
        self.assertGreater(twice, n * 0.9)
        self.assertTrue(n * 0.3 < calipers < n * 0.9, (calipers, n))        # not on every car: players paint them on one of three

    def test_the_light_under_the_car_goes_with_it(self):
        names = {'g': 'Street Racing Build - Standard', 'o': 'Street Racing Build - Advanced', 'r': 'Street Racing Build - Elite', 'x': 'Racing Build - Elite'}
        extra = [{'id': C.BODY_KIT, 'options': [{'w': w, 'name': n} for w, n in names.items()]}]
        for body, accent, style, had, want in (('blue', '', 'showcar', 'r', None), ('green', '', 'street', 'r', 'g'), ('red', 'red', 'drift', 'g', 'r'), ('white', '', 'showcar', 'r', 'r'),
                                               ('white', 'gold', 'showcar', 'r', 'o'), ('black', '', 'murdered', 'r', None), ('blue', '', 'track', 'x', 'x')):
            fit = {C.BODY_KIT: had}
            look = {'body': body, 'accent': accent, 'rims': 'black'}
            C.glow(extra, fit, look, style)
            if want == 'r':
                self.assertEqual(look['accent'], 'red')        # the light is the accent then
            self.assertEqual(fit.get(C.BODY_KIT), want, (body, accent, style, had))
        fit = {C.BODY_KIT: 'r'}
        C.glow(extra, fit, {'body': 'blue', 'accent': '', 'rims': 'black'}, 'showcar', {C.BODY_KIT})
        self.assertEqual(fit, {C.BODY_KIT: 'r'})           # held by the user
        have = {o['name'].lower() for car in CARS for x in s.model_slots(car)['extra'] if x['id'] == C.BODY_KIT for o in x['options']}
        self.assertLessEqual(set(C.GLOW), have)

    def test_builds_keep_to_their_scheme(self):
        clash = 0
        for i in range(70):
            m, style = CARS[i % 7], [x for x in s.rb.STYLES if x != 'police'][i % 13]
            r, d = s.random_car(m, {'style': style, 'mode': 'full'}, 400 + i), s.model_slots(m)
            body = paint.FAMILY[paint.WHERE[r['fit'][paint.COLOUR]][1]]
            hues = set()
            self.assertFalse(C.THIRD & (set(r['set'].values()) | set(r['fit'].values())), (m, style))
            for x in d['slots'] + d['extra']:
                k = x.get('slot') or x['id']
                w = r['set'].get(k) or r['fit'].get(k)
                if not w or k in paint.LABEL or C.NOT_OURS.search(x['label']) or not C.COLOURED.search(x['label'] + k):
                    continue
                n = next((o['name'] for o in x['options'] if o['w'] == w), '')
                hues |= {C.tone(n)} - {'', 'brown', body, r['harmony']['accent']} - ({'gold'} if r['harmony']['rims'] == 'brown' or style in paint.LOUD and r['harmony']['accent'] in ('', body) else set())
                if body not in ('black', 'grey') and x['label'].lower() in C.SIDES:
                    self.assertRegex(n, C.FOLLOWS, (m, style, x['label']))
            clash += len(hues) > 0
            self.assertFalse([1 for x in d['slots'] if x['slot'] == 'livery' for o in x['options'] if o['w'] == r['set'].get('livery') and C.wrap(o['name'])])
        self.assertLess(clash, 3)       # a third hue beside the body's and the accent; 4 in 10 builds had two beside the body's before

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
