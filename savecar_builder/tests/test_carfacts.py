#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Car specs, the game's factory builds and the stance setups (carfacts.py). Needs ../engine."""
import os
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import server as s  # noqa: E402
import carfacts as d  # noqa: E402


class TestCarFacts(unittest.TestCase):
    def test_facts(self):
        f = d.ALL['cars']['sugoi']
        self.assertEqual((f['kg'], f['rear']), (1300, 0))       # front-wheel drive
        self.assertEqual(s.get_facts({'m': 'nope'}), {'facts': None, 'seen': []})

    def test_factory_builds_make_codes(self):
        for name in ('sultan', 'elegy'):
            builds = [c for c in s.configurations(name) if c['kind'] == 'factory']
            self.assertGreater(len(builds), 5)
            self.assertEqual(len({c['name'] for c in builds}), len(builds))
            c = builds[0]
            r = s.build({'model': name, 'plate': 'TEST', 'set': c['set'], 'fit': c['fit']})
            self.assertTrue(r['ok'], r)
            self.assertLessEqual({*c['set'].values(), *c['fit'].values()}, set(s.vs.decode(r['code'])['words']))

    def test_stance_setups_make_codes(self):
        self.assertEqual(len(d.ALL['kits']), 6)
        self.assertEqual(d.ALL['kits'][1]['fit'], {'22102152': 'a16cdac3', '2709d15c': '1c80385e', 'e6de018f': 'e46beb24'})     # as in its source
        for name in ('banshee', 'bison'):
            for k in d.ALL['kits']:
                r = s.build({'model': name, 'plate': 'TEST', 'set': {}, 'fit': k['fit']})
                self.assertTrue(r['ok'], (name, k['name'], r))
                self.assertLessEqual(set(k['fit'].values()), set(s.vs.decode(r['code'])['words']), (name, k['name']))


if __name__ == '__main__':
    unittest.main()
