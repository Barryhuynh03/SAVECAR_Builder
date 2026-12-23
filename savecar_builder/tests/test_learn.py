#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Cars taught by the owner, and the stance parts every car can take. Needs ../engine."""
import collections
import json
import os
import sys
import tempfile
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['SAVECAR_BUILDER_DATA'] = tempfile.mkdtemp()
sys.path.insert(0, CB)
import learn  # noqa: E402
import server as s  # noqa: E402

CARS = ('elegy', 'sultan', 'baller2', 'tempesta', 'schafters', 'cypher', 'crawler', 'dominator')


def code_of(car, r):
    b = s.build({'model': car, 'plate': r['plate'], 'set': r['set'], 'fit': r['fit'], 'swap': r['swap']})
    assert b['ok'], b
    return b['code']


class TestLearn(unittest.TestCase):
    def test_one_part_per_axle(self):
        where = {o['w']: c['id'] for c in s.stance_lists('elegy', ()) for o in c['options']}
        for i, car in enumerate(CARS):
            for style in ('drift', 'showcar', 'drag'):
                n = collections.Counter(where[w] for w in s.vs.decode(code_of(car, s.random_car(car, {'style': style, 'borrow': 'more', 'learn': 1}, 50 + i)))['words'] if w in where and w not in s.stock.factory(s.garage.J(car)))
                self.assertLessEqual(max(n.values() or [0]), 1, (car, style))
                for both, axles in s.PAIRS:
                    self.assertFalse(n[both] and any(n[a] for a in axles), (car, style, n))

    def test_teach_follow_forget(self):
        r = s.random_car('banshee', {'style': 'track'}, 7)
        got = s.learn_req({'add': 'look ' + code_of('banshee', r), 'style': 'track', 'kind': 'club'})
        self.assertTrue(got['ok'] and got['added'] == 1, got)
        mine = learn.own()
        self.assertEqual((len(mine), mine[0]['style'], mine[0]['kind']), (1, 'track', 'club'))
        self.assertNotIn('SGV', json.dumps(mine))
        led = [x for x in (s.random_car('banshee', {'style': 'track', 'learn': 1}, i) for i in range(30)) if x['like']]
        self.assertTrue(led and all(x['kind'] == 'club' for x in led))
        self.assertIsNone(s.random_car('banshee', {'style': 'track'}, 3)['like'])
        s.learn_req({'add': code_of('banshee', r), 'style': 'street'})      # the same car again: only its style changes
        self.assertEqual([x['style'] for x in learn.own()], ['street'])
        self.assertFalse(any(x['id'] for x in s.learn_req({'remove': learn.own()[0]['id']})['items']))
        self.assertFalse(s.learn_req({'add': 'hello'})['ok'])

    def test_same_seed_same_car(self):
        a, b = (s.random_car('elegy', {'style': 'drift', 'learn': 1, 'borrow': 'few'}, 11) for _ in range(2))
        self.assertEqual(a, b)

    def test_damaged_file(self):
        with open(learn.path(), 'w') as f:
            f.write('[{"style": "x"}, 4, null]')
        self.assertEqual(learn.own(), [])
        os.remove(learn.path())


if __name__ == '__main__':
    unittest.main()
