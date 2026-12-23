#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The parts from more_parts.json: in the right list, written into the code, read back, never picked at random."""
import os
import re
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server as s  # noqa: E402

CARS = ['mule', 'seacab', 'towtruck', 'chino', 'elegy', 'phantom3', 'maverick', 'windsor2', 'trailersmall']


class TestMoreParts(unittest.TestCase):
    def test_no_part_twice_and_every_part_named(self):
        for c in CARS + ['banshee', 'bison3800', 'biff']:
            d = s.model_slots(c)
            seen = set()
            ids = [x['id'] for x in d['extra']]
            self.assertEqual(len(ids), len(set(ids)), c)
            for x in d['slots'] + d['extra']:
                for o in x['options']:
                    if x.get('source') == 'more' or o.get('x'):
                        self.assertNotIn(o['w'], seen, (c, x['label'], o))
                        self.assertTrue(o['name'].strip())
                        self.assertNotRegex(o['name'], r'(?<!#)\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{8}\b')
                seen |= {o['w'] for o in x['options']}

    def test_trucks_and_boats_have_much_more(self):
        for c in ('mule', 'seacab', 'towtruck'):
            n = [sum(len(x['options']) for x in d['slots'] + d['extra']) for d in (s.model_slots(c, more=False), s.model_slots(c))]
            self.assertGreater(n[1], 1.5 * n[0], (c, n))

    def test_round_trip(self):
        for c in CARS:
            d = s.model_slots(c)
            st = {x['slot']: [o['w'] for o in x['options'] if o.get('x')][-1] for x in d['slots'] if any(o.get('x') for o in x['options'])}
            ft = {x['id']: x['options'][-1]['w'] for x in d['extra'] if x['source'] == 'more'}
            b = s.build({'model': c, 'plate': 'TEST', 'set': st, 'fit': ft})
            self.assertTrue(b['ok'], (c, b))
            car = s.vs.decode(b['code'])
            self.assertFalse((set(st.values()) | set(ft.values())) - set(car['words']), c)
            x = s.read_car(car)
            base = {'%08x' % (w & 0xffffffff) for w in s.stock.bases(s.garage.J(c))[0][2]}
            self.assertEqual(x['fit'], {k: v for k, v in ft.items() if v not in base}, c)
            self.assertEqual({k: x['set'].get(k) for k in st}, st, c)

    def test_the_old_part_goes_out(self):
        """one word per list in the car, not two"""
        for c in CARS:
            base = {'%08x' % (w & 0xffffffff) for w in s.stock.bases(s.garage.J(c))[0][2]}
            for cid, _, _, _, opts, old in s.more_parts(c):
                pair = s.fit_args(c, {cid: opts[0][0]})
                on = base & (set(old) | {w for w, _ in opts}) - {opts[0][0]}
                if opts[0][0] not in base:
                    self.assertLessEqual(on, set(pair[0][1].split('+')), (c, cid))

    def test_random_leaves_wear_and_cargo_alone(self):
        for c in ('mule', 'biff', 'chino', 'elegy'):
            d = s.model_slots(c)
            manual = {x['id'] for x in d['extra'] if x.get('manual')}
            odd = {o['w'] for x in d['slots'] + d['extra'] for o in x['options'] if o.get('x')}
            self.assertTrue(manual)
            for seed in range(4):
                r = s.rb.randomize_build(c, d['slots'], d['extra'], style='street', seed=seed)
                self.assertFalse(manual & set(r['fit']))
                self.assertFalse(odd & (set(r['fit'].values()) | set(r['set'].values())))

    def test_rims_by_kind(self):
        page = open(os.path.join(CB, 'index.html'), encoding='utf-8').read()
        known = set(re.findall(r"\['([a-z0-9_]+)', '", page[page.index('const RIM_KINDS'):page.index('let rimKind')]))
        for c in ('elegy', 'enduro', 'mule', 'baller2', 'blazer'):
            if s.garage.J(c) not in s.garage.MODELS:
                continue
            for x in s.model_slots(c)['slots']:
                if x['slot'] == 'rims':
                    kinds = [o['kind'] for o in x['options']]
                    self.assertFalse(set(kinds) - known)
                    self.assertLess(kinds.count('other'), 5)
        self.assertFalse({s.rim_kind('%08x' % w) for w in s.gm.GROUP} - known)


if __name__ == '__main__':
    unittest.main()
