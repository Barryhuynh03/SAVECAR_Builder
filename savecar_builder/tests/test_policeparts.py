#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Police parts, each kind in its own list (policeparts.py), and the police spec. Needs ../engine."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import data  # noqa: E402
import policeparts as pp  # noqa: E402
import server as s  # noqa: E402


def words(r):
    assert r['ok'], r
    return set(s.vs.decode(r['code'])['words'])


class PoliceParts(unittest.TestCase):
    def lists(self, m):
        return {c['id']: c for c in s.model_slots(m)['extra'] if c['source'] == 'police'}

    def test_only_police_cars_have_them(self):
        self.assertEqual(self.lists('elegy'), {})
        for m in set(data.ALL['police']) | set(data.LOOKS):
            q = s.model_slots(m)
            other = {o['w'] for c in q['extra'] if c['source'] != 'police' for o in c['options']}
            self.assertFalse(other & pp.ALL, m)
            self.assertTrue(m == 'firetruk2' or m == 'ambulance' or 'police_lights' in self.lists(m) or m == 'ambulance2', m)

    def test_one_of_each_kind_on_a_car(self):
        for m in set(data.ALL['police']) | set(data.LOOKS):
            for c in s.configurations(m):
                if c['code']:
                    have = set(s.vs.decode(c['code'])['words'])
                    for k, _, d in pp.KINDS:
                        self.assertLessEqual(len(have & set(d)), 1, (m, c['name'], k))
                        if c['kind'] in ('police', 'department', 'community') and have & set(d):
                            fac = self.lists(m)[k]['factory']
                            self.assertIn(c['fit'].get(k, fac), have, (m, c['name'], k))

    def test_a_plain_car_takes_them_all_together(self):
        fit = {'police_lights': '870403ea', 'police_bar': 'b7ec0dd7', 'police_siren': 'e98f6ca0', 'police_scanner': 'bae6a806', 'police_reader': '02beeeee'}
        r = s.build({'model': 'buffalo6', 'plate': 'TEST', 'set': {'livery': '99b774ca'}, 'fit': fit})
        self.assertLessEqual(set(fit.values()) | {'99b774ca'}, words(r))
        back = s.read_car(s.vs.decode(r['code']))
        self.assertEqual({k: back['fit'].get(k) for k in fit}, fit)

    def test_swap_and_take_off_on_a_police_car(self):
        c = next(c for c in s.configurations('stanierg2') if c['fit'].get('police_bar') == 'b7ec0dd7')
        was = set(s.vs.decode(c['code'])['words'])
        go = lambda fit: s.build({'model': 'stanierg2', 'plate': 'TEST', 'base': c['code'], 'set': c['set'], 'fit': fit, 'swap': c['swap']})
        self.assertEqual(words(go({**c['fit'], 'police_bar': '5d95d924'})), was - {'b7ec0dd7'} | {'5d95d924'})
        self.assertEqual(words(go({k: w for k, w in c['fit'].items() if k != 'police_bar'})), was - {'b7ec0dd7'})     # a slicktop

    def test_police_spec_goes_on_and_off(self):
        on = s.build({'model': 'buffalo6', 'plate': 'TEST', 'set': {}, 'fit': {'police_siren': 'e98f6ca0', pp.SPEC: pp.SPEC_WORD}})
        car = s.vs.decode(on['code'])
        self.assertEqual(car.get('spec'), 'police')
        self.assertNotIn(pp.SPEC_WORD, car['words'])
        x = s.read_car(car)
        self.assertEqual(x['fit'][pp.SPEC], pp.SPEC_WORD)
        same = s.build({'model': 'buffalo6', 'plate': 'OTHER', 'base': on['code'], 'set': x['set'], 'fit': x['fit']})
        self.assertEqual(s.vs.decode(same['code']).get('spec'), 'police')
        off = s.build({'model': 'buffalo6', 'plate': 'TEST', 'base': on['code'], 'set': x['set'], 'fit': {k: w for k, w in x['fit'].items() if k != pp.SPEC}})
        self.assertIsNone(s.vs.decode(off['code']).get('spec'))
        self.assertNotIn(pp.SPEC, self.lists('riot'))       # crash reports on that one
        self.assertFalse(s.build({'model': 'elegy', 'plate': 'TEST', 'set': {}, 'fit': {pp.SPEC: pp.SPEC_WORD}})['ok'])

    def test_random_builds_leave_them_alone(self):
        for i in range(12):
            r = s.random_car('buffalo6', {'style': ('street', 'drift', 'luxury')[i % 3]}, i)
            self.assertFalse([k for k in r['fit'] if k.startswith('police')], r['style'])


class OneLivery(unittest.TestCase):
    def test_a_full_livery_takes_the_place_of_the_other(self):
        q = s.model_slots('thrax')
        shop = next(x for x in q['slots'] if x['slot'] == 'livery')['options'][0]['w']
        more = next(o['w'] for c in q['extra'] if c['id'] == 'json_livery' for o in c['options'] if o.get('whole'))
        have = words(s.build({'model': 'thrax', 'plate': 'TEST', 'set': {'livery': shop}, 'fit': {'json_livery': more}}))
        self.assertTrue(shop in have and more not in have)
        have = words(s.build({'model': 'thrax', 'plate': 'TEST', 'set': {}, 'fit': {'json_livery': more}}))
        stock = next(x for x in q['slots'] if x['slot'] == 'livery')['stock']
        self.assertTrue(more in have and not have & set(stock))

    def test_random_builds_wear_one(self):
        for i in range(40):
            r = s.random_car(('thrax', 'elegy', 'stanier', 'picador')[i % 4], {'style': 'showcar'}, i)
            self.assertFalse('livery' in r['set'] and 'json_livery' in r['fit'], (i, r['model'] if 'model' in r else ''))


if __name__ == '__main__':
    unittest.main()
