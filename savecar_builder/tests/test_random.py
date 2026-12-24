#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Random builds: parts that don't go together, parts a style asks for, locked parts. Needs ../engine."""
import functools
import os
import re
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server as s  # noqa: E402
import random_builder as rb  # noqa: E402

s.model_slots = functools.lru_cache(maxsize=None)(s.model_slots)
ROAD = [m for m in rb.rules.VEHICLES if s.garage.J(m) in s.garage.MODELS and rb.rules.profile(m)['road'] and s.stock.bases(s.garage.J(m))]
FRONT, REAR, KIT, CHUTE, STRIPE = '5b3d6626', '3e67c803', rb.KIT, '11e06ead', '46268fee'


def lists(m):
    return {x.get('slot') or x['id']: x for x in s.model_slots(m)['slots'] + s.model_slots(m)['extra']}


def find(m, i, rx):
    x = lists(m).get(i)
    return next((o['w'] for o in x['options'] if re.search(rx, o['name'], re.I)), None) if x else None


def name(m, i, w):
    return next((o['name'] for o in lists(m)[i]['options'] if o['w'] == w), '')


class TestStyles(unittest.TestCase):
    def test_roof(self):
        n = 0
        for m in [m for m in ROAD if 'roof_attachments' in lists(m)][::4]:
            r = s.random_car(m, {'style': 'offroad'}, 3)
            got = rb.lending.ON_ROOF & set(r['set'])
            self.assertLessEqual(len(got), 1)
            n += bool(got)
            for st in ('luxury', 'track', 'lowrider'):
                self.assertFalse(rb.lending.ON_ROOF & set(s.random_car(m, {'style': st}, 3)['set']), (m, st))
        self.assertGreater(n, 3)

    def test_drag_has_wide_rear_tyres(self):
        for m in ('dominator', 'gauntlet4', 'stallion', 'banshee'):
            for seed in range(4):
                fit = s.random_car(m, {'style': 'drag', 'kind': 'strip'}, seed)['fit']
                self.assertIn(REAR, fit, (m, seed))
                self.assertRegex(name(m, REAR, fit[REAR]), r'\+0\.(0[7-9]|1)')

    def test_what_does_not_go_together(self):
        for i, m in enumerate(ROAD[::3]):
            for st in ('drift', 'retro', 'police', 'drag', 'ratrod', 'offroad'):
                r = s.random_car(m, {'style': st, 'borrow': 'more'}, i)
                with self.subTest(m, style=st, seed=i):
                    self.assertFalse('livery' in {*r['set'], *r['swap']} and STRIPE in r['fit'])
                    self.assertFalse(CHUTE in r['fit'] and st != 'drag')
                    for both, axles in rb.PAIRS:
                        self.assertFalse(both in r['fit'] and set(axles) & set(r['fit']), both)

    def test_no_police_parts(self):
        for m in ('lowline', 'granger3600lx'):
            for seed in range(6):
                r = s.random_car(m, {'style': 'street'}, seed)
                self.assertFalse([1 for i, w in [*r['set'].items(), *r['fit'].items()] if re.search(r'\bpol(ice)?\b', name(m, i, w), re.I)])

    def test_mixes_suit_the_car(self):
        for m in ('emerus', 'infernus2', 'zorrusso'):
            for seed in range(12):
                x = s.random_car(m, {'style': 'track', 'mode': 'wild'}, seed)['mix_style']
                self.assertTrue(rb.rules.suits(x, rb.rules.profile(m)), (m, x))


class TestLocked(unittest.TestCase):
    """The page puts the locked parts back on the new build: nothing on it may contradict them."""
    def roll(self, m, q, seed, have, lent=()):
        r = s.random_car(m, dict(q, keep=[*have, *lent], have=have), seed)
        fit = {**r['fit'], **{k: w for k, w in have.items() if k in {x['id'] for x in s.model_slots(m)['extra']}}}
        return r['set'], fit, r['swap']

    def test_stance(self):
        for i, m in enumerate([m for m in ROAD if KIT in lists(m)][::5]):
            for st in ('drift', 'showcar', 'street'):
                camber, ride, width, kit = find(m, 'f75a745a', r'^Camber · 0\.09'), find(m, '5dabd1fe', r'-0\.05'), find(m, 'aff34718', r'0\.05'), find(m, KIT, 'lowered')
                with self.subTest(m, style=st):
                    self.assertFalse({KIT, '22102152'} & set(self.roll(m, {'style': st}, i, {'f75a745a': camber})[1]))
                    self.assertNotIn('e6de018f', self.roll(m, {'style': st}, i, {'5dabd1fe': ride})[1])
                    self.assertFalse({FRONT, REAR} & set(self.roll(m, {'style': st}, i, {'aff34718': width})[1]))
                    if kit:
                        self.assertFalse({x for p in rb.PAIRS[:2] for x in (p[0], *p[1])} & set(self.roll(m, {'style': st}, i, {KIT: kit})[1]))

    def test_livery_and_lent_parts(self):
        for i, m in enumerate(ROAD[::4]):
            w = next((o['w'] for o in lists(m).get('json_livery', {'options': ()})['options'] if o.get('whole')), None)
            if w:
                set_, _, swap = self.roll(m, {'style': 'drift', 'mode': 'wild', 'borrow': 'more'}, i, {'json_livery': w})
                self.assertFalse('livery' in set_ or 'livery' in swap, m)
            if {'bumper_f', 'splitter'} <= set(lists(m)):
                self.assertNotIn('bumper_f', self.roll(m, {'style': 'drift'}, i, {}, ['splitter'])[0], m)

    def test_rims_take_the_locked_colour(self):
        n = 0
        for i, m in enumerate(ROAD[::6]):
            by = {x['label']: x for x in s.model_slots(m)['extra']}
            a, b = by.get('Wheel Rim 1 Colour'), by.get('Wheel Rim 2 Colour')
            w = a and b and next((o['w'] for o in a['options'] if '#' in o['name'] and s.paint.family(re.search(r'#(\w{6})', o['name'])[1]) == 'blue'), None)
            if w:
                fit = self.roll(m, {'style': 'street'}, i, {a['id']: w})[1]
                if b['id'] in fit:
                    n += 1
                    self.assertIsNotNone(s.paint._near([{'name': name(m, a['id'], w)}], name(m, b['id'], fit[b['id']])), m)
        self.assertGreater(n, 5)


if __name__ == '__main__':
    unittest.main()
