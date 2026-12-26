#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""What players do with a style, and random builds that lean towards it. Needs ../engine."""
import collections
import json
import os
import sys
import tempfile
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['SAVECAR_BUILDER_DATA'] = tempfile.mkdtemp()
sys.path.insert(0, CB)
import kinds  # noqa: E402
import random_builder as rb  # noqa: E402
import server as s  # noqa: E402
import restraint  # noqa: E402
import taste  # noqa: E402


def car(style, kind='', like=None, **stance):
    return {'model': 'elegy', 'style': style, 'kind': kind, 'stance': stance, 'like': like or {}, 'bare': ['diffuser']}


class Taste(unittest.TestCase):
    def test_shipped_file_holds_no_car(self):
        raw = json.dumps(taste.SHIPPED)
        self.assertTrue(taste.SHIPPED)
        for k, e in taste.SHIPPED.items():
            style, _, kind = k.partition(':')
            self.assertTrue(not kind or kind in kinds.KINDS[style], k)
            self.assertEqual(len(e['stance']['ride_f']), e['n'])
        for x in ('SGV', 'SGT', 'model', 'plate'):
            self.assertNotIn(x, raw)

    def test_more_cars_count_for_more(self):
        rule = {'camber_f': (0.0, 0.0), 'ride_f': (-0.04, -0.02)}
        was = 0
        for n in (1, 4, 12):
            t = {}
            for _ in range(n):
                taste.add(t, car('street', camber_f=0.1))
            now = taste.tune(rule, t['street'])['camber_f'][0]
            self.assertTrue(was < now < 0.1, (n, now))
            was = now
        self.assertEqual(taste.tune(rule, taste.empty()), {})
        wild = {}
        for _ in range(50):
            taste.add(wild, car('street', camber_f=9, ride_f=-9))
        self.assertLessEqual(taste.tune(rule, wild['street'])['camber_f'][1], 0.15)
        self.assertGreaterEqual(taste.tune(rule, wild['street'])['ride_f'][0], -0.11)

    def test_one_cars_part_is_no_taste(self):
        t = {}
        for i in range(8):
            taste.add(t, car('street', like={'tow hook': 'Anodized Red', 'grill respray': 'Colour %d' % i}))
        got = [taste.likes(t['street'], i) for i in range(200)]
        self.assertTrue(100 < sum('tow hook' in g[0] for g in got) < 170)
        self.assertFalse(any('grill respray' in g[0] for g in got))
        self.assertTrue(any('diffuser' in g[1] for g in got) and not all('diffuser' in g[1] for g in got))

    def test_kits_give_way_to_hand_set_stance(self):
        self.assertEqual(taste.kit_chance(0.7, taste.empty()), 0.7)
        t = {}
        for _ in range(12):
            taste.add(t, car('showcar', 'stance'))
        self.assertAlmostEqual(taste.kit_chance(0.7, t['showcar:stance']), 0.7 * 4 / 16)
        for _ in range(12):
            taste.add(t, car('showcar', 'stance', like={'suspension kits': 'Dropped Stance'}))
        self.assertTrue(0.5 < taste.kit_chance(0.7, t['showcar:stance']) < 0.7)

    def test_kinds_do_not_mix(self):
        t = {}
        taste.add(t, car('showcar', 'stance', camber_f=0.15))
        old, taste.SHIPPED = taste.SHIPPED, t
        try:
            self.assertEqual((taste.of('showcar', 'stance')['n'], taste.of('showcar', 'candy')['n']), (1, 0))
            self.assertEqual(taste.of('showcar', 'candy', [car('showcar')])['n'], 2)
        finally:
            taste.SHIPPED = old

    def test_street_leans_like_the_players_cars(self):
        camber, n = 0, 0
        for m in ('elegy', 'sultan', 'cypher'):
            for i in range(12):
                r = s.random_car(m, {'style': 'street'}, i)
                b = s.build({'model': m, 'plate': 'TEST', 'set': r['set'], 'fit': r['fit'], 'swap': r['swap']})
                self.assertTrue(b['ok'], b)
                n += 1
                camber += any(c['id'] in ('22102152', 'f75a745a') and next((o['name'] for o in c['options'] if o['w'] == r['fit'].get(c['id'])), '0.00').find('0.00') < 0
                              for c in s.model_slots(m)['extra'])
        self.assertGreater(camber, n * 0.4)

    def test_same_seed_same_car_and_seeds_differ(self):
        a, b = (s.random_car('elegy', {'style': 'drag'}, 5) for _ in range(2))
        self.assertEqual(a, b)
        seen = collections.Counter(json.dumps(s.random_car('dominator', {'style': 'drag'}, i)['set'], sort_keys=True) for i in range(12))
        self.assertGreaterEqual(len(seen), 11)


class Restraint(unittest.TestCase):
    """restraint.py: parts players leave stock are left stock more often"""
    def test_file_holds_counts_only(self):
        self.assertEqual(set(restraint.KNOWN), {'cars', 'lists', 'random'})
        for style, t in restraint.KNOWN['lists'].items():
            self.assertIn(style, kinds.KINDS)
            self.assertTrue(all(0 <= did <= has <= restraint.KNOWN['cars'][style] for has, did in t.values()))
        self.assertNotIn('SGV', json.dumps(restraint.KNOWN))

    def test_seen_styles_lean_more(self):
        self.assertLess(restraint.keep_chance('street', 'splitter'), 0.6)
        self.assertGreater(restraint.keep_chance('luxury', 'splitter'), 0.6)
        self.assertEqual(restraint.keep_chance('street', 'no such list'), 1)

    def test_wheels_and_pinned_parts_stay(self):
        slots, extra = [{'slot': 'rims', 'label': 'Rims'}, {'slot': 'splitter', 'label': 'Splitter'}], [{'id': 'a1', 'label': 'Body kit'}]
        gone = 0
        for i in range(60):
            pick, fit = {'rims': 'x', 'splitter': 'y'}, {'a1': 'z'}
            restraint.trim('street', i, slots, extra, pick, fit, {'body kit'})
            self.assertTrue('rims' in pick and 'a1' in fit)
            gone += 'splitter' not in pick
        self.assertGreater(gone, 15)

    def test_wild_builds_keep_everything(self):
        size = lambda mode: sum(len(r['set']) + len(r['fit']) for r in (s.random_car('sultan', {'style': 'street', 'mode': mode}, i) for i in range(12)))
        self.assertGreater(size('wild'), size('full') * 1.1)


if __name__ == '__main__':
    unittest.main()
