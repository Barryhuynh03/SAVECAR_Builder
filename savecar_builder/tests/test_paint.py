#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Body paint: read, written, chosen. Needs ../engine."""
import collections
import os
import random
import sys
import tempfile
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ['SAVECAR_BUILDER_DATA'] = tempfile.mkdtemp()
sys.path.insert(0, CB)
import paint  # noqa: E402
import server as s  # noqa: E402
import stock  # noqa: E402

vs, C, S, F = s.vs, paint.COLOUR, paint.SECOND, paint.FINISH
CARS = ('elegy', 'sultan', 'gauntlet5', 'mule', 'baller2', 'riot', 'stanierg2')


def word(cid, text):
    k = {C: 'Pc', S: 'Sc', F: 'Pf'}[cid]
    table = paint.FIN if cid == F else [(n, h) for h, n in paint.COL]
    return paint.WORDS[k][next(i for i, x in enumerate(table) if x[0] == text)]


def made(m, fit, **k):
    r = s.build(dict({'model': m, 'plate': 'TEST', 'set': {}, 'fit': fit}, **k))
    assert r['ok'], (m, r)
    return r['code'], vs.decode(r['code'])


class Paint(unittest.TestCase):
    def one_each(self, car):
        n = collections.Counter(paint.WHERE[w][0] for w in car['words'] if w in paint.WHERE)
        self.assertLessEqual(max(n.values()), 1, n)

    def test_table(self):
        self.assertEqual(len(paint.WHERE), 5 * (250 + 420 + 84))
        self.assertEqual(paint.name(paint.WHERE[word(C, 'Lightning Blue')][1]), 'Lightning Blue · #1F3E73')
        for i in range(250):
            self.assertTrue(0 <= paint.highlight(i) < 420)

    def test_pick_change_and_take_off(self):
        for m in CARS:
            d = s.model_slots(m)
            red, matte = word(C, 'Torino Red'), word(F, 'Matte Solid')
            base = next((c['code'] for c in s.configurations(m)), None) if not stock.bases(s.garage.J(m)) else None
            code, car = made(m, {C: red, F: matte, S: word(S, 'Torino Red')}, **({'base': base} if base else {}))
            self.one_each(car)
            now = paint.on(car['words'])
            self.assertEqual((paint.COL[now['Pc']][1], paint.COL[now['Sc']][1], paint.SPEC[now['Ps']][1], paint.FIN[now['Pf']][0]), ('Torino Red',) * 3 + ('Matte Solid',), m)
            got = s.read_car(car)
            zin = paint.on(stock.factory(s.garage.J(m)))
            two = zin.get('Sc', zin.get('Pc')) != zin.get('Pc')         # a car of two colours: the second in the body's is a pick of its own
            self.assertEqual({k: v for k, v in got['fit'].items() if k in paint.LABEL}, dict({C: red, F: matte}, **({S: word(S, 'Torino Red')} if two else {})), m)
            code, car = made(m, dict(got['fit'], **{C: word(C, 'Pure White')}), set=got['set'], base=code)       # another colour on that car
            self.one_each(car)
            self.assertEqual(paint.COL[paint.on(car['words'])['Sc']][1], 'Torino Red' if two else 'Pure White')       # the second layer was as the body
            got = s.read_car(car)
            code, car = made(m, {k: v for k, v in got['fit'].items() if k not in paint.LABEL}, set=got['set'], base=code)
            zin = {w for w in stock.factory(s.garage.J(m)) if w in paint.WHERE}
            if zin:
                self.assertEqual({w for w in car['words'] if w in paint.WHERE}, zin, m)

    def test_two_tone(self):
        code, car = made('elegy', {C: word(C, 'Pure White'), S: word(S, 'Black')})
        got = s.read_car(car)
        self.assertEqual((got['fit'][C], got['fit'][S]), (word(C, 'Pure White'), word(S, 'Black')))
        _, car = made('elegy', dict(got['fit'], **{C: word(C, 'Torino Red')}), base=code)
        self.assertEqual(paint.COL[paint.on(car['words'])['Sc']][1], 'Black')

    def test_wrong_words_are_refused(self):
        for x in ({C: word(S, 'Black')}, {C: 'zz'}, {F: word(C, 'Black')}):
            self.assertFalse(s.build({'model': 'elegy', 'plate': 'TEST', 'set': {}, 'fit': x})['ok'])

    def test_studio_code_has_one_paint(self):
        for m in ('gauntlet5', 'gauntlet4', 'elegy'):
            code, car = made(m, {C: word(C, 'Pure Violet'), F: word(F, 'Metallic')})
            back = s.find_codes(s.studio_code(car))[0][1]
            self.one_each(back)
            self.assertEqual(paint.on(back['words']), paint.on(car['words']))

    def test_families(self):
        for h, f in {'0d0d0d': 'black', 'b3b9c9': 'white', 'ffffff': 'white', '1f3e73': 'blue', '8a0b00': 'red', 'ffda04': 'yellow', '678900': 'green',
                     '862ecc': 'purple', '694832': 'brown', '858585': 'grey', 'cc8b4e': 'orange', 'db2c7b': 'pink'}.items():
            self.assertEqual(paint.family(h), f, h)

    def test_random_builds_are_painted_and_codes_work(self):
        fams = collections.Counter()
        for style in ('street', 'drag', 'showcar', 'murdered', 'offroad', 'retro'):
            for i in range(8):
                m = ('elegy', 'sultan', 'dominator', 'baller2')[i % 4]
                r = s.random_car(m, {'style': style}, i)
                self.assertTrue({C, S, F} <= set(r['fit']))
                b = s.build({'model': m, 'plate': 'TEST', 'set': r['set'], 'fit': r['fit'], 'swap': r['swap']})
                self.assertTrue(b['ok'], b)
                self.one_each(vs.decode(b['code']))
                fams[paint.FAMILY[paint.WHERE[r['fit'][C]][1]]] += 1
                if style == 'murdered':
                    self.assertEqual(paint.FAMILY[paint.WHERE[r['fit'][C]][1]], 'black')
        self.assertGreaterEqual(len(fams), 5)
        self.assertNotIn(C, s.random_car('stanierg2', {'style': 'police'}, 3)['fit'] if s.random_car('stanierg2', {'style': 'police'}, 3).get('base') is None else {})

    def test_one_colour_and_finish_for_rims_and_cabin(self):
        import re
        plain = lambda n: re.sub(r'\s*\(Mẫu #?\d+\)$', '', n)
        for i in range(24):
            m, style = ('elegy', 'sultan', 'dominator', 'coquette')[i % 4], ('street', 'drag', 'luxury', 'retro', 'showcar', 'offroad')[i % 6]
            r, d = s.random_car(m, {'style': style}, i), s.model_slots(m)
            for group, most in ((paint.RIM[:3], 3600), (paint.RIM[3:], 0), (paint.CLOTH, 3600)):
                got = [next(o['name'] for o in c['options'] if o['w'] == r['fit'][c['id']]) for p in group for c in d['extra'] if p.match(c['label'].lower()) and c['id'] in r['fit']]
                for n in got[1:]:
                    a, b = paint._hex(got[0]), paint._hex(n)
                    self.assertTrue(plain(n) == plain(got[0]) or most and a and b and sum((x - y) ** 2 for x, y in zip(paint._rgb(a), paint._rgb(b))) < most, (m, style, got))
                if group is paint.RIM[:3]:
                    self.assertFalse([n for n in got if paint.glaring(n)], (m, style, got))
            self.assertFalse(style == 'drag' and 'wheel_rim_size' in r['set'])

    def test_a_kept_colour_stays(self):
        red = word(C, 'Torino Red')
        r = s.random_car('elegy', {'style': 'street', 'keep': [C], 'have': {C: red}}, 4)
        self.assertNotEqual(r['fit'].get(C, red), None)
        self.assertIn(r['fit'].get(C, red), (red,))

    def test_rims_follow_what_was_seen(self):
        n = collections.Counter()
        for i in range(300):
            _, rims = paint.choose(random.Random(i), 'street', {'paint_colors': ['white']}, {}, {'white>black': 20})
            n[bool(rims)] += 1
        self.assertGreater(n[True], 200)


if __name__ == '__main__':
    unittest.main()
