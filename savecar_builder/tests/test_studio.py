#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Studio codes (SGT) in and out, and stock builds the right way round. Needs ../engine and Save Garage's ../tests."""
import base64
import json
import os
import re
import sys
import unittest
import zlib

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import data  # noqa: E402
import server as s  # noqa: E402
import stock  # noqa: E402
import studio  # noqa: E402

vs = s.vs
KNOWN = os.path.join(s.APP, 'tests', 'test_presetcode_160.py')


def made(car, style, seed, **k):
    r = s.random_car(car, {'style': style, **k}, seed)
    b = s.build({'model': car, 'plate': r['plate'], 'set': r['set'], 'fit': r['fit'], 'swap': r['swap'], 'base': (r.get('base') or {}).get('code')})
    assert b['ok'], b
    return vs.decode(b['code'])


class Studio(unittest.TestCase):
    CARS = [('elegy', 'drift', 4), ('dominator', 'drag', 1), ('baller2', 'offroad', 2), ('banshee', 'showcar', 3), ('sultan', 'rally', 5),
            ('tulip', 'retro', 6), ('tempesta', 'street', 7), ('stanierg2', 'police', 8), ('gauntlet4', 'drag', 9)]

    def test_there_and_back_keeps_every_part(self):
        for car, style, seed in self.CARS:
            for borrow in ('none', 'more'):
                c = made(car, style, seed, borrow=borrow)
                t = s.studio_code(c, 'Xe thử')
                self.assertTrue(t.startswith('SGT3.'))
                [(code, back, err)] = s.find_codes('look: `%s` nice' % t)
                self.assertFalse(err)
                self.assertEqual(set(back['words']), set(c['words']), (car, style, borrow))
                self.assertEqual(vs.decode(code)['words'], back['words'])

    def test_lent_parts_name_their_car(self):
        for seed in range(12):          # not every build borrows
            c = made('elegy', 'showcar', seed, borrow='more')
            lent = {v['w']: v['from'] for v in s.read_car(c)['swap'].values()}
            if lent:
                break
        self.assertTrue(lent)
        frm = {w: f for _, w, f in studio.read(s.studio_code(c))['items']}
        for w, m in lent.items():
            self.assertEqual(frm[w], '%08x' % (s.garage.J(m) & 0xffffffff))

    @unittest.skipUnless(os.path.exists(KNOWN), "Save Garage's tests are not here")
    def test_save_garages_own_example(self):
        with open(KNOWN, encoding='utf-8') as f:
            t = ''.join(re.findall(r"'([^']*)'", re.search(r'SGT3 = \((.*?)\)\n', f.read(), re.S)[1]))
        p = studio.read(t)
        self.assertEqual((p['model'], len(p['items']), len([x for x in p['items'] if not x[1]])), ('8ef5e388', 117, 2))
        own = [w for _, w, f in p['items'] if w and f == p['model']]
        lent = {}
        for _, w, f in p['items']:
            if w and f != p['model']:
                lent.setdefault(f, []).append(w)
        parts = [(w, f) for f, ws in ({p['model']: own} | lent).items() for w in ws]
        order = list(dict.fromkeys(f for _, w, f in p['items'] if w))
        parts.sort(key=lambda x: order.index(x[1]))
        self.assertEqual(studio.write(p['name'], p['model'], parts, [c for c, w, _ in p['items'] if not w]), t)
        car = s.import_req({'text': '\n'.join(t[i:i + 80] for i in range(0, len(t), 80))})['items'][0]
        self.assertTrue(car['ok'], car)
        self.assertEqual(car['model'], 'yosemite1500')
        have = set(vs.decode(car['code'])['words'])
        self.assertGreaterEqual(len(have & {w for _, w, _ in p['items'] if w}), 112)

    def test_older_studio_codes(self):
        c = made('elegy', 'street', 2)
        p = studio.read(s.studio_code(c, 'x'))
        cars = sorted({f for _, _, f in p['items']})
        n36 = _b36
        j = json.dumps({'v': 1, 'n': 'x', 'm': p['model'], 'f': cars, 'i': [[n36(int(a or '0', 16)), n36(int(w or '0', 16)), cars.index(f)] for a, w, f in p['items']]}).encode()
        z = zlib.compressobj(9, zlib.DEFLATED, -15)
        for t in ('SGT1.' + _b64(j), 'SGT2.' + _b64(z.compress(j) + z.flush())):
            self.assertEqual(studio.read(t), p)

    def test_bad_codes(self):
        t = s.studio_code(made('elegy', 'street', 1))
        bomb = zlib.compressobj(9, zlib.DEFLATED, -15)
        bomb = bomb.compress(b'[' * (1 << 24)) + bomb.flush()
        for x in (t[:-6], t + 'AAAA', 'SGT9.' + t[5:], 'SGT3.', 'SGT3.A', 'SGT1.' + _b64(b'{"v":1}'), 'SGT1.' + _b64(b'[' * 9000), 'SGT2.' + _b64(bomb),
                  studio.write('x', '00000001', [('00000002', '00000001')])):
            r = s.import_req({'text': x})
            self.assertFalse(any(i['ok'] for i in r['items']), x[:30])
        self.assertFalse(s.studio_req({'code': 'SGV2-zzz'})['ok'])


class Stock(unittest.TestCase):
    def test_stock_parts_are_what_save_garage_writes(self):
        for m in ('sultan', 'dominator', 'yosemite1500'):
            mh = s.garage.J(m)
            want = s.garage._build_words(dict(s.garage.garagestock.STOCK[mh], kind='stock')) if hasattr(s.garage, 'garagestock') else None
            zin = set(stock.factory(mh))
            if want:
                self.assertEqual(zin, {'%08x' % w for w in want if w not in s.garage.TRACKER_WORDS})
            known = [c['factory'] for c in data.details(m) if c['factory']]
            self.assertGreater(len([w for w in known if w in zin]), len(known) * 0.3, m)
            made_ = set(vs.decode(s.build({'model': m, 'plate': 'TEST', 'set': {}, 'fit': {}})['code'])['words'])
            import garageplates
            self.assertEqual(made_, {w for w in zin if int(w, 16) not in garageplates.PLATE_TEXT_WORDS})

    def test_one_part_per_list(self):
        import collections
        for car, style, seed in Studio.CARS:
            c = made(car, style, seed)
            n = collections.Counter(s.own_places(car).get(w) for w in c['words'])
            twice = {k for k, v in n.items() if k and v > 1} - {'805d8f10'}       # a stock sticker may sit beside a livery
            self.assertEqual(twice, set(), (car, style))

    def test_old_codes_are_repaired(self):
        mh = s.garage.J('sultan')
        turn = {v: k for k, v in stock._backwards(mh).items()}
        c = made('sultan', 'drift', 3)
        old = dict(c, words=[turn.get(w, w) for w in c['words']])
        self.assertNotEqual(old['words'], c['words'])
        x = s.import_req({'text': vs.encode(old)})['items'][0]
        self.assertTrue(x['ok'])
        self.assertEqual(set(vs.decode(x['code'])['words']), set(c['words']))
        whole = vs.decode(vs.encode(c))
        self.assertEqual(s.mended(whole), (whole, False))


def _b36(x):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    out = ''
    while x:
        x, r = divmod(x, 36)
        out = d[r] + out
    return out or '0'


def _b64(b):
    return base64.urlsafe_b64encode(b).decode().rstrip('=')


if __name__ == '__main__':
    unittest.main()
