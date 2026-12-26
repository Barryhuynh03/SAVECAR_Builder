# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The cars whose only stock build in Save Garage is a one-off start from an ordinary one (stock.py, plainstock.py)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import server as s
import plainstock
import stock

CARS = {n: s.garage.J(n) for n in plainstock.PLAIN}
hexed = lambda ws: {'%08x' % (w & 0xffffffff) for w in ws}


def one_offs(mh):
    return [hexed(r['parts']) for (m, _), r in s._recipes() if m == mh]


def like(a, b):
    return len(a & b) / len(a | b)


class PlainStock(unittest.TestCase):
    def test_none_of_them_is_a_one_off(self):
        for n, mh in CARS.items():
            ws = plainstock.PLAIN[n].split()
            self.assertEqual(len(ws), len(set(ws)), n)
            self.assertFalse(set(ws) & hexed(s.garage.TRACKER_WORDS), n)
            self.assertLess(max(like(set(ws), p) for p in one_offs(mh)), .7, n)

    def test_no_other_car_starts_from_a_one_off(self):
        """A new Save Garage may bring one. '95 Impaler SZ: its only build is a police car, and no ordinary one is known."""
        for (mh, _), r in s._recipes():
            f = set(stock.factory(mh))
            if f and s.garage.MODELS[mh]['name'] != 'impaler5':
                self.assertLess(like(f, hexed(r['parts'])), .95, r['name'])

    def test_the_famous_ones_are_still_there(self):
        """What Save Garage starts from stays readable: studio codes and old backwards codes go by it."""
        for n, mh in CARS.items():
            self.assertGreater(max(like(hexed(stock.theirs(mh)[0][2]), p) for p in one_offs(mh)), .9, n)
            self.assertEqual([b for b in stock.bases(mh)[1:]], [b for b in stock.theirs(mh) if b[0] == s.vs.BASE_BUILD], n)

    def test_a_code_without_changes_is_the_ordinary_car(self):
        for n in ('cypher', 'elegy', 'cheetah2', 'rumpo', 'polmav'):
            r = s.build({'model': n, 'plate': 'TEST'})
            self.assertTrue(r['ok'], (n, r))
            car = s.vs.decode(r['code'])
            self.assertEqual(set(car['words']), set(stock.factory(CARS[n])) - s.PRINTED, n)      # its printed plate gives way to the one asked for
            got = s.read_car(car)
            self.assertEqual((got['set'], got['fit'], got['swap'], got['unknown']), ({}, {}, {}, 0), n)

    def test_a_one_off_reads_as_changed(self):
        own = next(c for c in s.famous() if c['model'] == 'cypher' and 'Bareback' in c['name'])
        got = s.read_car(s.vs.decode(own['code']))
        self.assertGreater(len(got['set']) + len(got['fit']), 10)

    def test_a_studio_code_keeps_save_garages_meaning(self):
        r = s.build({'model': 'cypher', 'plate': 'TEST'})
        car = s.vs.decode(r['code'])
        back, _ = s.studio_car(s.studio_code(car))
        self.assertEqual(set(back['words']), set(car['words']))


if __name__ == '__main__':
    unittest.main()
