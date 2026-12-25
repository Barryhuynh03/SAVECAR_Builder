#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Rims no shop sells, and which coat a "Painted" takes (unsold.py). Needs ../engine."""
import os
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server as s  # noqa: E402

G = s.unsold
rims = lambda m: next(x for x in s.model_slots(m)['slots'] if x['slot'] == 'rims')


class TestUnsold(unittest.TestCase):
    def test_every_word_is_its_name(self):
        for w in G.RIMS:
            self.assertEqual('%08x' % (s.garage.J(G.file_of(w)) & 0xffffffff), w, G.file_of(w))

    def test_offered_on_cars_only(self):
        for m in ('sultan', 'elegy', 'primo', 'baller2'):
            o = {x['w']: x for x in rims(m)['options']}
            self.assertGreater(len(set(G.RIMS) & set(o)), 35, m)
            names = [x['name'] for x in o.values()]
            self.assertEqual(len(names), len(set(names)), m)
        self.assertFalse(set(G.RIMS) & {x['w'] for x in rims('sanchez')['options']})

    def test_who_has_them(self):
        on = s.rims_worn()
        self.assertIn('primo', on['f21f0316'])
        self.assertIn('ruiner', on['b4100851'])
        self.assertEqual(on['c322a756'], [])
        self.assertGreater(sum(bool(v) for v in on.values()), 15)

    def test_into_a_code_and_out_again(self):
        for m, w in (('sultan', 'f21f0316'), ('elegy', 'c322a756'), ('gauntlet4', '4372d163'), ('primo', 'eedafc86'), ('baller2', 'abb1e036'), ('banshee', '29603537')):
            r = s.build({'model': m, 'plate': 'RIMS', 'set': {'rims': w}, 'fit': {}, 'swap': {}})
            self.assertTrue(r['ok'], (m, r))
            car = s.vs.decode(r['code'])
            self.assertIn(w, [x.lower() for x in car['words']])
            self.assertEqual(s.read_car(car)['set'].get('rims'), w)
            zin = set(rims(m)['zin'])
            self.assertFalse(zin & {x.lower() for x in car['words']}, m)            # the stock rims are off
            back = s.build({'model': m, 'plate': 'RIMS', 'set': {}, 'fit': {}, 'swap': {}, 'base': r['code']})
            self.assertTrue(back['ok'], (m, back))
            words = {x.lower() for x in s.vs.decode(back['code'])['words']}
            self.assertNotIn(w, words)
            self.assertTrue(not zin or zin & words, m)                               # and on again
            other = next(o['w'] for o in rims(m)['options'] if not o.get('x') and o['w'] not in zin)
            now = s.build({'model': m, 'plate': 'RIMS', 'set': {'rims': other}, 'fit': {}, 'swap': {}, 'base': r['code']})
            words = {x.lower() for x in s.vs.decode(now['code'])['words']}
            self.assertTrue(other in words and w not in words, m)

    def test_in_one_list_only(self):
        """The bag of extra wheel parts had some of them too: a car could get two sets of rims."""
        for m in ('spritz', 'bison3800', 'sultan'):
            d = s.model_slots(m)
            for c in d['extra']:
                self.assertFalse(set(G.RIMS) & {o['w'] for o in c['options']}, (m, c['id']))

    def test_never_rolled(self):
        for i in range(60):
            r = s.random_car(('sultan', 'futo', 'primo')[i % 3], {'style': ('retro', 'lowrider', 'offroad', 'police')[i % 4], 'mode': 'wild'}, 50 + i)
            got = r['set'].get('rims')
            self.assertFalse(got in G.RIMS, (i, got))

    def test_coats(self):
        o = {x['w']: x for c in s.model_slots('sultan')['extra'] for x in c['options']}
        self.assertEqual([o[w].get('coat') for w in ('2954c7e7', '3986e84b', '0bfd0d38')], ['P', 'S', 'T'])
        self.assertEqual({w for w, c in G.COATS.items() if c == 'T'}, s.rb.colours.THIRD)


if __name__ == '__main__':
    unittest.main()
