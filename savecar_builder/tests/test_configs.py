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
garagename = lambda mh: s.garage.MODELS[mh]['name']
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


class TestFamous(unittest.TestCase):
    def test_every_car_is_there_and_its_code_is_whole(self):
        l = s.famous()
        self.assertGreater(len(l), 200)
        self.assertEqual(len(l), len({(x['model'], x['key']) for x in l}))
        self.assertEqual(len(l), len({(x['model'], x['name']) for x in l}))
        want = {(garagename(mh), '%08x' % key) for (mh, key), _ in s._recipes() if not s._aircraft(mh, key)}
        self.assertEqual({(x['model'], x['key']) for x in l}, want)
        parts = {(garagename(mh), '%08x' % key): {'%08x' % (w & 0xffffffff) for w in r['parts']} for (mh, key), r in s._recipes()}
        for x in l:
            self.assertEqual(words(x['code']), parts[x['model'], x['key']], x['name'])

    def test_what_the_car_page_opens(self):
        for c in ('dubsta', 'toros', 'reclaimerclassic'):
            mine = {x['key']: x['code'] for x in s.configurations(c)}
            for x in s.famous():
                if x['model'] == c:
                    self.assertEqual(mine.get(x['key']), x['code'], x['name'])

    def back(self, model, x, k, new, extra):
        """The words of a ready-made car, and of the same car after one part was changed, its code pasted and the part put back."""
        first = build(model, x)
        self.assertTrue(first['ok'], first)
        at = 'fit' if extra else 'set'
        b = build(model, x, **{at: dict(x[at], **{k: new})})
        self.assertTrue(b['ok'], b)
        self.assertNotEqual(words(b['code']), words(first['code']))
        r = s.read_car(s.vs.decode(b['code']))
        bag = {i: w for i, w in r[at].items() if i != k}
        if k in x[at]:
            bag[k] = x[at][k]
        c = build(model, dict(r, code=b['code']), **{at: bag, 'old': True})
        self.assertTrue(c['ok'], c)
        return words(first['code']), words(c['code'])

    def test_a_part_goes_back_on_a_car_without_a_plain_build(self):
        for m in ('blazer4', 'ruiner', 'emperor', 'rancher'):
            d = s.model_slots(m)
            for x in s.configurations(m):
                if not x['code'] or x['kind'] == 'called':
                    continue
                has = words(x['code'])
                rims = next(z for z in d['slots'] if z['slot'] == 'rims')
                w = next(o['w'] for o in rims['options'] if o['w'] and o['w'] not in has and o['w'] not in rims['zin'])
                with self.subTest(car=x['name'], part='rims'):
                    self.assertEqual(*self.back(m, x, 'rims', w, False))
                for c in d['extra']:
                    if c['id'] in ('aff34718', 'e6de018f', '814a6407', s.paint.COLOUR, s.paint.SECOND, s.paint.FINISH):
                        w = next(o['w'] for o in c['options'] if o['w'] not in has and o['w'] != c.get('factory'))
                        with self.subTest(car=x['name'], part=c['label']):
                            self.assertEqual(*self.back(m, x, c['id'], w, True))

    def test_a_police_car_goes_back_to_its_own_look(self):
        """The Riot is known only as police cars, each with parts of its own: back to those, not to the first one's."""
        d = s.model_slots('riot')
        l = [x for x in s.configurations('riot') if x['code']]
        for x in (l[0], l[len(l) // 2], l[-1]):
            has = words(x['code'])
            for k, extra in (('respray_ext_mirrors', False), ('respray_ext_trim1', False), (s.paint.SECOND, True)):
                c = next(z for z in (d['extra'] if extra else d['slots']) if z['id' if extra else 'slot'] == k)
                w = next(o['w'] for o in c['options'] if o['w'] and o['w'] not in has and o['w'] not in (c.get('zin') or ()) and o['w'] != c.get('factory'))
                with self.subTest(car=x['name'], part=k):
                    self.assertEqual(*self.back('riot', x, k, w, extra))

    def test_another_part_leaves_the_paint_alone(self):
        x = next(x for x in s.configurations('blazer4') if '7b78f5f4' in words(x['code']))       # a highlight that is not the colour's usual one
        w = next(o['w'] for c in s.model_slots('blazer4')['extra'] if c['id'] == '8ac08784' for o in c['options'] if o['w'] not in words(x['code']))
        b = build('blazer4', x, fit=dict(x['fit'], **{'8ac08784': w}))
        self.assertTrue({'7b78f5f4', w} <= words(b['code']))
        self.assertNotIn('09a48901', words(b['code']))

    def test_parts_for_the_3d_view(self):
        x = next(x for x in s.famous() if x['name'].startswith('Dre') and x['model'] == 'dubsta')
        r = s.famous_words('dubsta', x['key'])
        self.assertEqual(set(r['words']), words(x['code']))
        self.assertEqual(sum(bool(s.famous_words(x['model'], x['key'])['livery']) for x in s.famous()[:40]) > 0, True)
        for bad in (('dubsta', '00000000'), ('elegy', x['key']), ('', '')):
            self.assertRaises(ValueError, s.famous_words, *bad)

    def test_the_drawn_pictures(self):
        have = set(os.listdir(s.DRAWN)) if os.path.isdir(s.DRAWN) else set()
        l = s.famous()
        self.assertEqual(have, {x['pic'].split('/')[-1] for x in l if x.get('drawn')}, 'a picture no car has')
        self.assertFalse([x['name'] for x in l if x.get('drawn') and not x['pic'].startswith('/web/famous/')])

    def test_no_aircraft(self):
        self.assertFalse([x['name'] for x in s.famous() if x['kind'] == 'called'])
        self.assertTrue([1 for (mh, k), _ in s._recipes() if s._aircraft(mh, k)])

    def test_a_car_without_a_plain_build(self):
        m = {x['model']: x for x in s.models()}
        self.assertTrue(m['ruiner']['named'] and not m['ruiner']['buildable'])
        self.assertEqual((m['elegy']['named'], m['mallard']['named']), (0, 0))
        x = s.starter(s.configurations('ruiner'))
        b = build('ruiner', x)
        self.assertTrue(b['ok'], b)
        r = s.randomize_req({'model': 'ruiner', 'style': 'street', 'seed': 5})
        b = s.build({'model': 'ruiner', 'plate': 'MINE 1', 'set': r['set'], 'fit': r['fit'], 'swap': r['swap'], 'base': r['base']['code']})
        self.assertTrue(b['ok'], b)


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
