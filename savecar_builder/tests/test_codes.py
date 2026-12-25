#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""A code holds what the page shows: made, read back, changed, taken off again. Needs ../engine."""
import json
import os
import random
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server as s  # noqa: E402


def words(code):
    return {w.lower() for w in s.vs.decode(code)['words']}


def zin(m):
    return {w for w in s.stock.factory(s.garage.J(m)) if w not in s.PRINTED}


class Base(unittest.TestCase):
    def make(self, m, set_=(), fit=(), swap=(), base=None, **k):
        r = s.build(dict({'model': m, 'plate': 'TEST', 'set': dict(set_), 'fit': dict(fit), 'swap': dict(swap)}, **({'base': base} if base else {}), **k))
        self.assertTrue(r['ok'], (m, set_, fit, swap, r))
        return r['code']

    def read(self, code):
        return s.import_req({'text': code})['items'][0]

    def slot(self, m, slot):
        return next(x for x in s.model_slots(m)['slots'] if x['slot'] == slot)

    def list_(self, m, cid):
        return next(x for x in s.model_slots(m)['extra'] if x['id'] == cid)

    def other(self, m, cid):
        """A part of the list that is not on the stock car."""
        return next(o['w'] for o in self.list_(m, cid)['options'] if o['w'] not in zin(m))


class TestThereAndBack(Base):
    def test_a_part_some_builds_have(self):
        """'stock' lists hold what any build of the game's has: on the stock car only 'zin' is."""
        c = self.make('elegy', {'spoiler': 'bb6887a7'})
        x = self.read(c)
        self.assertEqual((x['set'], x['unknown']), ({'spoiler': 'bb6887a7'}, 0))
        self.assertEqual(words(self.make('elegy', x['set'], x['fit'], x['swap'])), words(c))

    def test_the_part_marked_as_stock_is_on_the_car(self):
        for m in list(s.data.MODELS)[::7]:
            have = zin(m)
            for c in s.model_slots(m)['extra'] if have else ():
                if c['source'] == 'detail' and c['factory']:
                    self.assertIn(c['factory'], have, (m, c['label']))

    def test_own_part_is_not_a_lent_one(self):
        x = self.read(self.make('walton'))
        self.assertEqual((x['set'], x['fit'], x['swap']), ({}, {}, {}))

    def test_second_colour_like_the_body(self):
        fit = {'fdb508cb': '67465a79', '96853611': '050b76a3'}
        c = self.make('paragon', (), fit)
        x = self.read(c)
        self.assertEqual(x['fit'], fit)
        self.assertEqual(words(self.make('paragon', x['set'], x['fit'])), words(c))

    def test_picks_by_chance(self):
        rng = random.Random(4)
        for m in ('sultan', 'banshee', 'bison1800', 'futo', 'baller2', 'manchez', 'coquette4', 'elegy', 'akane', 'kamacho'):
            cars = s.model_slots(m)
            pick = {x['slot']: rng.choice(x['options'])['w'] for x in rng.sample(cars['slots'], min(5, len(cars['slots']))) if x['slot'] != 'livery'}
            fit = {x['id']: rng.choice(x['options'])['w'] for x in rng.sample([x for x in cars['extra'] if x['source'] == 'detail' and x['id'] not in s.STANCE | {s.KITS}], 4)}
            with self.subTest(m, pick=pick, fit=fit):
                c = self.make(m, pick, fit)
                self.assertLessEqual({*pick.values(), *fit.values()}, words(c))
                x = self.read(c)
                self.assertEqual(words(self.make(m, x['set'], x['fit'], x['swap'])), words(c))
                self.assertEqual(words(self.make(m, base=c)), words(self.make(m)))      # all taken off again


class TestLists(Base):
    def test_no_stock_part_in_the_bags(self):
        """A bag of extra parts can't say which of its parts is on the stock car: picking that one did nothing."""
        for m in ('sultan', 'drafter', 'cypher', 'walton', 'jet'):
            on = zin(m)
            for c in s.model_slots(m)['extra']:
                if c['source'] == 'json':
                    self.assertFalse(on & {o['w'] for o in c['options']}, (m, c['id']))

    def test_random_picks_are_changes(self):
        for m, seed in (('pmp700', 7), ('thrax', 3), ('stockade', 7), ('gauntlet5', 5), ('biff', 660156)):
            d = s.model_slots(m)
            for style in ('luxury', 'rally', 'track'):
                r = s.random_car(m, {'style': style, 'mode': 'full'}, seed)
                for x in d['slots']:
                    self.assertNotIn(r['set'].get(x['slot']), x['zin'], (m, style, x['slot']))
                for x in d['extra']:
                    self.assertFalse(x['factory'] and x['id'] not in s.paint.LABEL and r['fit'].get(x['id']) == x['factory'], (m, style, x['label']))


class TestWhatIsSaid(Base):
    def test_a_batch_says_its_colours(self):
        """Without them the page named the theme, which may have nothing to do with the car's colour."""
        one = s.random_car('sultan', {'style': 'drift', 'mode': 'full'}, 5)
        got = s.batch_req({'model': 'sultan', 'count': 1, 'style': 'drift', 'mode': 'full', 'seed': 5})['items'][0]
        for k in ('harmony', 'colour', 'suits', 'kind', 'like'):
            self.assertEqual(got.get(k), one[k], k)


class TestOnABase(Base):
    def test_lent_part_over_a_picked_one(self):
        b = self.make('elegy', {'spoiler': 'bb6887a7'})
        o = next(o for o in s.LENDER.offers('elegy', 'spoiler', True))
        w = words(self.make('elegy', swap={'spoiler': o}, base=b))
        self.assertTrue(o['w'] in w and 'bb6887a7' not in w)

    def test_taken_off(self):
        cars = s.model_slots('elegy')
        rims = self.slot('elegy', 'rims')
        own = next(x for x in rims['options'] if x['w'] not in rims['zin'])['w']
        steps = {i: self.other('elegy', i) for i in (s.RIDE_F, s.RIDE_R)}
        for set_, fit in (({'spoiler': 'bb6887a7'}, {}), ({'rims': own}, {}), ({}, steps), ({'spoiler': 'bb6887a7', 'rims': own}, steps)):
            with self.subTest(set=set_, fit=fit):
                self.assertEqual(words(self.make('elegy', base=self.make('elegy', set_, fit))), words(self.make('elegy')))
        both = self.other('elegy', s.RIDE)
        self.assertEqual(words(self.make('elegy', (), {s.RIDE: both}, base=self.make('elegy', (), steps))), words(self.make('elegy', (), {s.RIDE: both})))
        self.assertTrue(cars['slots'])

    def test_stock_rims_of_a_car_known_as_a_police_car_only(self):
        for m in ('blast', 'granger'):
            c = next(c for c in s.configurations(m) if c['kind'] == 'police')
            own = {k: c[k] for k in ('set', 'fit', 'swap')}
            x = next(x for x in s.model_slots(m)['slots'] if x['slot'] == 'rims')
            other = next(o['w'] for o in x['options'] if o['w'] not in x['zin'] and not o.get('x'))
            code = self.make(m, {**own['set'], 'rims': other}, own['fit'], own['swap'], base=c['code'])
            self.assertIn(other, words(code))
            back = words(self.make(m, own['set'], own['fit'], own['swap'], base=code))
            self.assertNotIn(other, back)
            self.assertEqual(back & set(x['zin']), words(c['code']) & set(x['zin']), m)

    def test_one_livery(self):
        for m in ('coquette4', 'gauntlet4', 'tempesta'):
            shop = {o['w'] for o in self.slot(m, 'livery')['options']}
            for c in [c for c in s.configurations(m) if c['set'].get('livery')][:2]:
                new = next(o['w'] for o in self.slot(m, 'livery')['options'] if not o.get('x') and o['w'] != c['set']['livery'])
                with self.subTest(m, on=c['name']):
                    self.assertEqual(words(self.make(m, dict(c['set'], livery=new), c['fit'], c['swap'], base=c['code'])) & shop, {new})

    def test_builds_saved_before(self):
        """An older page did not show such a part, so a build it saved does not name it: it stays."""
        b = self.make('elegy', {'spoiler': 'bb6887a7', 'exhaust': next(o['w'] for o in self.slot('elegy', 'exhaust')['options'] if o['w'] not in self.slot('elegy', 'exhaust')['stock'])})
        x = self.read(b)
        old = {k: w for k, w in x['set'].items() if k != 'spoiler'}
        fit = {'22102152': self.other('elegy', '22102152')}
        self.assertIn('bb6887a7', words(self.make('elegy', old, fit, base=b, old=True)))
        self.assertNotIn('bb6887a7', words(self.make('elegy', old, fit, base=b)))


class TestOffered(Base):
    def test_a_bag_of_parts_takes_nothing_else_off(self):
        w = words(self.make('sultan', (), {'json_wheels': 'd005480c'}))
        self.assertLessEqual({'d005480c', '589ce4a2'}, w)

    def test_nothing_that_can_not_be_made(self):
        for m, w in (('elegy', 'ef849027'), ('buffalo', 'f25197fa')):
            self.assertNotIn(w, json.dumps(s.model_slots(m)))
        self.assertFalse([x for x in s.model_slots('schutzen')['slots'] if x['slot'] == 'respray_int_stitching'])
        for m in list(s.data.MODELS)[::9]:
            cars = s.model_slots(m)
            ws = {o['w'] for x in cars['slots'] + cars['extra'] for o in x['options']}
            self.assertFalse(ws & (s.PRINTED | s.TRACKERS), m)

    def test_shop_part_in_a_bag_says_so(self):
        o = next(o for o in self.list_('pmp700', 'json_other')['options'] if o['w'] == 'fccb146e')
        self.assertEqual(o['of'], 'livery')


if __name__ == '__main__':
    unittest.main()
