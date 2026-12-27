# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Police and emergency cars: every look is offered, reads back whole, and takes any other department's livery."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import data  # noqa: E402
import server as s  # noqa: E402

MODELS = data.ALL['police']


class Police(unittest.TestCase):
    def test_every_look_is_a_configuration(self):
        n = 0
        for m, rows in MODELS.items():
            got = [c for c in s.configurations(m) if c['kind'] in ('police', 'department')]
            self.assertEqual(len(got), len(rows), m)
            self.assertEqual(len({c['name'] for c in got}), len(got), m)
            n += len(got)
        self.assertEqual(n, 95)

    def test_own_police_cars(self):
        """community_looks.json: police cars the user adds are ready-made versions, and random police builds use them"""
        rows = [x[5] for x in MODELS['stanierg2']]
        mine = [['Mine, patrol', rows[0]], ['Mine, unmarked', rows[1]]]
        s.data.LOOKS['stanierg2'] = mine
        try:
            got = [c for c in s.configurations('stanierg2') if c['kind'] == 'community']
            self.assertEqual([[c['name'], c['code']] for c in got], mine)
            seen = {s.random_car('stanierg2', {'style': 'police', 'kind': 'patrol'}, i).get('look') for i in range(40)}
            self.assertTrue('Mine, patrol' in seen and 'Mine, unmarked' not in seen)
            seen = {s.random_car('stanierg2', {'style': 'police', 'kind': 'undercover'}, i).get('look') for i in range(40)}
            self.assertEqual(seen, {None, 'Mine, unmarked'})
        finally:
            del s.data.LOOKS['stanierg2']

    def test_police_section(self):
        cars = {m['model']: m['police'] for m in s.models_now() if m['police']}
        self.assertEqual(set(cars), set(MODELS) | set(data.LOOKS) | {s.garage.MODELS[mh]['name'] for mh in __import__('garagepolicekit').MODELS if s.police_kit(mh)[0]})

    def test_every_livery_has_its_departments_name(self):
        import garagepolicekit as gk
        n = 0
        for mh, k in gk.MODELS.items():
            opts = {o['w']: o for x in s.model_slots(s.garage.MODELS[mh]['name'])['slots'] if x['slot'] == 'livery' for o in x['options']}
            for w, ds in k['liveries']:
                o = opts['%08x' % w]
                self.assertTrue(o.get('police'))
                self.assertIn(gk.DEPARTMENTS[ds[0]] if ds else 'Emergency Livery', o['name'])
                n += 1
        self.assertEqual(n, 80)

    def test_another_departments_livery_brings_its_light_set(self):
        c = next(c for c in s.configurations('stanierg2') if 'config 6' in c['name'])
        other = next(o for x in s.model_slots('stanierg2')['slots'] if x['slot'] == 'livery' for o in x['options'] if o['name'].startswith('Port Gellhorn'))
        r = s.build({'model': 'stanierg2', 'plate': 'POLICE 1', 'base': c['code'], 'set': {**c['set'], 'livery': other['w']}, 'fit': {**c['fit'], 'police_lights': other['lights']}, 'swap': c['swap']})     # as the page does
        self.assertTrue(r['ok'], r)
        made = next(x[5] for x in MODELS['stanierg2'] if 'Port Gellhorn' in x[0])
        import paint
        plain = lambda code: {w for w in s.vs.decode(code)['words'] if w not in paint.WHERE}       # the paint is that of the car it was put on
        self.assertEqual(plain(r['code']), plain(made))

    def test_a_police_livery_goes_on_a_plain_car(self):
        for m in ('stanierg2', 'tempesta', 'coquette4'):         # listed by the Mod shop, not listed
            o = [o for x in s.model_slots(m)['slots'] if x['slot'] == 'livery' for o in x['options'] if o.get('police')][-1]
            r = s.build({'model': m, 'plate': 'TEST', 'set': {'livery': o['w']}, 'fit': {}})
            self.assertTrue(r['ok'], (m, r))
            self.assertIn(o['w'], s.vs.decode(r['code'])['words'])
            self.assertEqual(s.read_car(s.vs.decode(r['code']))['set'].get('livery'), o['w'])


if __name__ == '__main__':
    unittest.main()
