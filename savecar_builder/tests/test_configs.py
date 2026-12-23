#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Ready-made configurations, builds made on a code, and drag chutes. Needs ../engine."""
import json
import os
import sys
import unittest
from unittest import mock

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
sys.path.insert(0, os.path.join(CB, 'tests'))
import server as s  # noqa: E402
from test_borrow import car_glb  # noqa: E402

import garageplates  # noqa: E402

TEXT = {'%08x' % (w & 0xffffffff) for w in garageplates.PLATE_TEXT_WORDS}
words = lambda code: set(s.vs.decode(code)['words'])


def build(c, x, **kw):
    return s.build({'model': c, 'plate': 'MINE 1', **{'set': x['set'], 'fit': x['fit'], 'swap': x['swap'], 'base': x['code'], **kw}})


class TestConfigs(unittest.TestCase):
    def test_list(self):
        for c in ('elegy', 'comet7', 'sugoi'):
            l = s.configurations(c)
            self.assertTrue(l, c)
            self.assertEqual(len(l), len({x['name'] for x in l}))
            self.assertFalse([x['name'] for x in l if 'version' in x['name'] or 'configuration' in x['name']])

    def test_only_the_plate_changes(self):
        for c in ('elegy', 'enduro', 'banshee'):
            for x in s.configurations(c):
                if x['code']:
                    b = build(c, x)
                    self.assertTrue(b['ok'], b)
                    self.assertEqual(words(b['code']), words(x['code']) - TEXT)
                    self.assertEqual(s.vs.decode(b['code'])['plate'].strip(), 'MINE 1')

    def test_a_change_leaves_the_rest_alone(self):
        for c in ('elegy', 'enduro', 'ganado'):
            x = [y for y in s.configurations(c) if y['unknown']][0]
            had = words(x['code'])
            rims = next(z for z in s.model_slots(c)['slots'] if z['slot'] == 'rims')
            new = next(o['w'] for o in rims['options'] if o['w'] not in had)
            off = sorted(x['fit'])[0]
            fit = {k: v for k, v in x['fit'].items() if k != off}
            b = build(c, x, set=dict(x['set'], rims=new), fit=fit)
            self.assertTrue(b['ok'], b)
            got = words(b['code'])
            self.assertIn(new, got)
            self.assertNotIn(x['fit'][off], got)
            self.assertFalse(set(x['rest']) - TEXT - got, 'a part without a name was lost')
            self.assertLessEqual(len(had - TEXT - got), 2)
            self.assertEqual(s.vs.decode(b['code'])['preset'], s.vs.decode(x['code'])['preset'])

    def test_bad_base(self):
        x = [y for y in s.configurations('elegy') if y['code']][0]
        self.assertFalse(build('banshee', x)['ok'])
        self.assertFalse(build('elegy', dict(x, code='SGV2-junk'))['ok'])
        self.assertFalse(build('elegy', dict(x, code='--list'))['ok'])


class TestChute(unittest.TestCase):
    def roll(self, c, **kw):
        d = s.model_slots(c)
        return s.rb.randomize_build(c, d['slots'], d['extra'], style=kw.pop('style', 'drag'), seed=3, **{'borrow': 'few', 'lender': s.LENDER, **kw})

    def test_own_chute_always(self):
        for c in ('dominator', 'tulip', 'phoenix'):
            own = {w for m, w, _ in s.chutes() if m == c}
            self.assertIn(self.roll(c, borrow='none')['fit'].get(s.CHUTE), own)
        self.assertNotIn(s.CHUTE, self.roll('dominator', style='luxury')['fit'])

    def test_lent_only_where_it_sits(self):
        c = 'elegy'
        parts = {'partGeometry': {str(int(s.CHUTE, 16)): {str(int(w, 16)): {'pieces': [{'asset': 'x', 'mount': 'bumper_r'}]} for _, w, _ in s.chutes()}}}
        for x, want in ((.8, True), (-.8, False)):
            shapes = lambda m: s.borrow.glb_facts(car_glb({'bumper_r': (x if m == c else .8, .5, -2)}))
            with mock.patch.object(s.ASSETS_3D, '_read_json', return_value=json.loads(json.dumps(parts))), mock.patch.object(s.LENDER, 'shape', shapes):
                r = self.roll(c)
            self.assertEqual(s.CHUTE in r['fit'], want)
            if want:
                b = s.build({'model': c, 'plate': 'DRAG', 'set': r['set'], 'fit': r['fit'], 'swap': r['swap']})
                self.assertTrue(b['ok'], b)
                self.assertIn(r['fit'][s.CHUTE], words(b['code']))
                self.assertEqual(s.vs.other_parts(s.vs.decode(b['code']))[1], [])
                self.assertEqual(s.read_car(s.vs.decode(b['code']))['fit'].get(s.CHUTE), r['fit'][s.CHUTE])
                self.assertNotIn(s.CHUTE, self.roll(c, borrow='none')['fit'])

    def test_without_3d_files_nothing_is_lent(self):
        with mock.patch.object(s.ASSETS_3D, '_read_json', return_value=None):
            self.assertNotIn(s.CHUTE, self.roll('elegy')['fit'])


if __name__ == '__main__':
    unittest.main()
