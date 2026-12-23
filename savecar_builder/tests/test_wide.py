# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Wide bodies: worn by random builds on the cars that have or can borrow one, never with skirts on top, and kept in the code."""
import os
import sys
import tempfile
import unittest

os.environ['SAVECAR_BUILDER_DATA'] = tempfile.mkdtemp()
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server  # noqa: E402
import wide  # noqa: E402

WORDS = {k[0] for k in wide.KITS.values()}


def build(model, style, seed, borrow='few', **more):
    return server.random_car(model, dict({'style': style, 'borrow': borrow}, **more), seed)


def wears(r):
    return r['fit'].get(wide.SLOT) in WORDS


class Wide(unittest.TestCase):
    def test_own_kit_is_worn_and_nothing_sits_on_it(self):
        for model in wide.KITS:
            got = [r for r in (build(model, 'showcar', i) for i in range(12)) if wears(r)]
            self.assertGreater(len(got), 6, model)
            for r in got:
                self.assertEqual(r['fit'][wide.SLOT], wide.KITS[model][0])
                self.assertFalse([k for k in list(r['set']) + list(r['swap']) if 'skirt' in k or 'canard' in k and 'respray' not in k])

    def test_the_wide_body_kind_always_wears_it(self):
        self.assertTrue(all(wears(build('elegy', 'showcar', i, kind='wide')) for i in range(6)))

    def test_styles_that_leave_it_off(self):
        self.assertFalse(any(wears(build('elegy', s, i)) for s in ('lowrider', 'donk', 'police') for i in range(5)))

    def test_lent_only_when_borrowing(self):
        self.assertTrue(any(wears(build('hellion', 'offroad', i)) for i in range(8)))
        self.assertFalse(any(wears(build('hellion', 'offroad', i, borrow='none')) for i in range(8)))

    def test_by_hand_only_cars_never_get_one_at_random(self):
        for by in wide.BY_HAND.values():
            for m in by:
                if m not in wide.KITS and not any(m in v for v in wide.HOSTS.values()):
                    self.assertFalse(any(wears(build(m, 'showcar', i)) for i in range(4)), m)

    def test_code_keeps_a_lent_kit(self):
        for word, cars in ((wide.KITS[k][0], v[:2]) for k, v in wide.HOSTS.items()):
            for m in cars:
                b = server.build({'model': m, 'plate': 'WIDE', 'fit': {wide.SLOT: word}})
                self.assertTrue(b['ok'], b)
                self.assertEqual(server.read_car(server.vs.decode(b['code']))['fit'].get(wide.SLOT), word)


if __name__ == '__main__':
    unittest.main()
