#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Bulletproof parts (armour.py). Needs ../engine."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import armour as a  # noqa: E402
import server as s  # noqa: E402
import stock  # noqa: E402


def words(r):
    assert r['ok'], r
    return s.vs.decode(r['code'])['words']


class Armour(unittest.TestCase):
    def lists(self, m):
        return {c['id']: c for c in s.model_slots(m)['extra'] if c['source'] == 'armour'}

    def full(self, m):
        return {k: w for k, w in a.SET.items() if self.lists(m)[k]['factory'] != w}

    def test_every_car_takes_the_full_set(self):
        import garage
        n = 0
        for m in s.models_now():
            if not m['buildable'] or not self.lists(m['model']):
                continue
            w = words(s.build({'model': m['model'], 'plate': 'TEST', 'set': {}, 'fit': self.full(m['model']), 'swap': {}}))
            ints = [int(x, 16) for x in w]
            self.assertEqual(garage._protection(ints), ['glass', 'tyres', 'body'], m['model'])
            self.assertTrue(garage._protection_ok(ints), m['model'])
            self.assertFalse(garage._protection_weak(ints), m['model'])
            n += 1
        self.assertGreater(n, 120)

    def test_only_cars(self):
        import garage
        for m in s.models_now():
            if garage.J(m['model']) in garage.MODELS and m['class'] in ('Bikes', 'Watercraft', 'Aircraft', 'Trailers', 'Trains'):
                self.assertEqual(self.lists(m['model']), {}, m['model'])

    def test_no_longer_an_engine_tune(self):
        for m in ('patriot3', 'chino', 'ridgway', 'landstalker2', 'bison1800', 'pmp700'):
            for c in s.model_slots(m)['extra']:
                if c['source'] != 'armour':
                    self.assertFalse({o['w'] for o in c['options']} & a.ALL, (m, c['id']))

    def test_read_change_and_take_off(self):
        for m in ('sultan', 'landstalker2', 'windsor2', 'patriot3', 'stanierg2'):
            zin = stock.factory(s.garage.J(m))
            r = s.build({'model': m, 'plate': 'TEST', 'set': {}, 'fit': self.full(m), 'swap': {}})
            x = s.read_car(s.vs.decode(r['code']))
            self.assertEqual({k: w for k, w in x['fit'].items() if k in a.OF}, self.full(m), m)
            self.assertFalse(set(x['rest']) & (a.ALL - {'06f8b9a9'}), m)
            back = words(s.build({'model': m, 'plate': 'TEST', 'set': {}, 'fit': {}, 'swap': {}, 'base': r['code']}))
            self.assertEqual(set(back) & a.ALL, set(zin) & a.ALL, m)

    def test_never_random(self):
        for i in range(25):
            for m in ('sultan', 'landstalker2'):
                self.assertFalse(set(a.OF) & set(s.random_car(m, {'style': 'street', 'mode': 'wild'}, i)['fit']))


if __name__ == '__main__':
    unittest.main()
