#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The steps behind the page's sliders (sliders.py). Needs ../engine."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server as s  # noqa: E402
import sliders as d  # noqa: E402


def lists(m):
    return {c['id']: c for c in s.model_slots(m)['extra'] if c['id'] in d.OF}


class Sliders(unittest.TestCase):
    def test_steps_are_even_and_named_right(self):
        n = 0
        for m in s.models_now():
            got = lists(m['model']) if m['buildable'] else {}
            if len(got) != len(d.OF):
                continue
            n += 1
            for i, c in got.items():
                what, axle = d.OF[i]
                lo, hi = d.RANGE[what]
                want = [x for x in range(lo, hi + 1) if x or what == 'camber']
                self.assertEqual(sorted(c['steps'].values()), want, (m['model'], i))
                self.assertEqual({o['w'] for o in c['options']}, set(c['steps']) | set(c['near']))
                for o in c['options']:             # the step is the size the name says
                    x = d.NUMBER.search(o['name'])
                    if o['w'] in c['steps']:
                        self.assertAlmostEqual(c['steps'][o['w']] * d.UNIT[what], float(x[0]) if x else 0, 3, o['name'])
        self.assertGreater(n, 120)

    def test_stock(self):
        c = lists('sultan')
        at = {d.OF[i]: {**x['steps'], **x['near']}[x['zin']] for i, x in c.items() if x['zin']}
        self.assertEqual(at, {('ride', 'all'): 3, ('spacing', 'all'): 0, ('camber', 'f'): 2, ('camber', 'r'): 1, ('width', 'all'): 1})

    def test_code_holds_only_what_was_picked(self):
        for m in ('sultan', 'elegy', 'bison'):
            c = lists(m)
            for what, (a, f, r) in d.LISTS.items():
                every = {o['w'] for i in (a, f, r) for o in c[i]['options']}
                word = lambda i, v: next(w for w, n in c[i]['steps'].items() if n == v)
                for fit in ({a: word(a, 4)}, {a: word(a, -2)}, {f: word(f, -3), r: word(r, 4)}):
                    b = s.build({'model': m, 'plate': 'TEST', 'set': {}, 'fit': fit})
                    self.assertTrue(b['ok'], b)
                    car = s.vs.decode(b['code'])
                    self.assertEqual(set(car['words']) & every, set(fit.values()), (m, what))
                    self.assertEqual({k: w for k, w in s.read_car(car)['fit'].items() if k in (a, f, r)}, fit, (m, what))


if __name__ == '__main__':
    unittest.main()
