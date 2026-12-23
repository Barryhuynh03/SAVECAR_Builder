#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Codes from other people: SGV1 and SGV2, alone, wrapped or inside a message. Needs ../engine."""
import os
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server as s  # noqa: E402

rb, vs = s.rb, s.vs


def made(car, style, seed):
    d = s.model_slots(car)
    r = rb.randomize_build(car, d['slots'], d['extra'], style=style, seed=seed, borrow='more', lender=s.LENDER)
    b = s.build({'model': car, 'plate': r['plate'], 'set': r['set'], 'fit': r['fit'], 'swap': r['swap']})
    assert b['ok'], b
    return r, b['code']


def words(code):
    return set(vs.decode(code)['words'])


class TestImport(unittest.TestCase):
    CASES = [('elegy', 'drift', 4), ('dominator', 'drag', 1), ('baller2', 'offroad', 2), ('banshee', 'showcar', 3), ('sultan', 'rally', 5), ('tulip', 'retro', 6)]

    def test_round_trip_keeps_every_part(self):
        for car, st, seed in self.CASES:
            r, code = made(car, st, seed)
            for c in (code, vs.encode_v1(vs.decode(code))):
                x = s.import_req({'text': c})['items'][0]
                self.assertTrue(x['ok'], x)
                self.assertEqual((x['model'], x['plate'], x['unknown']), (car, r['plate'].strip(), 0), (car, c[:5]))
                self.assertEqual({k: v['w'] for k, v in x['swap'].items()}, {k: v['w'] for k, v in r['swap'].items()})
                self.assertTrue(all(v['from'] for v in x['swap'].values()))
                b = s.build({'model': car, 'plate': x['plate'], 'set': x['set'], 'fit': x['fit'], 'swap': x['swap']})
                self.assertTrue(b['ok'], b)
                self.assertEqual(words(b['code']), words(code), (car, st))

    def test_message_with_several_codes(self):
        a, b = made('elegy', 'street', 1)[1], made('sultan', 'track', 2)[1]
        wrapped = '\n'.join(b[i:i + 60] for i in range(0, len(b), 60))
        r = s.import_req({'text': f'yo check `{a}` 🔥\nand this one:\n{wrapped}\nthanks! SGV2-broken123'})
        self.assertEqual([x['ok'] for x in r['items']], [True, True, False])
        self.assertEqual([x.get('model') for x in r['items'][:2]], ['elegy', 'sultan'])

    def test_bad_input(self):
        for t in ('', 'hello', 'SGV9-abc', 'SGV2-', 'SGV2-' + 'A' * 9000, 'SG2-L-abcdef', 'SGV1-****', '\x00' * 50, 'SGV2-é'):
            r = s.import_req({'text': t})
            self.assertFalse(any(x['ok'] for x in r['items']), t[:20])
            self.assertTrue(r['error'] or all(x['error'] for x in r['items']))
        code = made('elegy', 'street', 1)[1]
        self.assertIn('thiếu hoặc sai', s.import_req({'text': code[:-3]})['items'][0]['error'])

    def test_game_builds(self):
        """a car with parts of the game's own special builds"""
        for mh in list(s.garage.MODELS)[::23]:
            for kind, key, ws in vs.bases(mh)[-1:]:
                car = {'model': '%08x' % mh, 'preset': '00000000', 'name': ['00000000'] * 2, 'plate': 'ABC 1234', 'words': ['%08x' % w for w in ws], 'rows': []}
                x = s.read_car(car)
                self.assertGreaterEqual(x['unknown'], 0)


if __name__ == '__main__':
    unittest.main()
