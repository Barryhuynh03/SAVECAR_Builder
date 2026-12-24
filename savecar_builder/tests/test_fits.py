#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The measured fits of lent parts (fits.py, fits.bin). Needs ../engine."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import fits  # noqa: E402
import server as s  # noqa: E402


class Fits(unittest.TestCase):
    def test_table(self):
        cars, parts, t = fits._table()
        self.assertGreater(len(cars), 140)
        self.assertGreater(len(parts), 3500)
        self.assertTrue(set(cars) <= set(s.LENDER.models()))
        self.assertTrue(all(v == 255 or v & 127 <= 100 for v in t))
        self.assertIsNone(fits.of('nope', 1, 'sultan'))
        self.assertIsNone(fits.of('sultan', 1, 'nope'))

    def test_seen_in_pictures(self):       # parts looked at in the 3D view
        good, bad = (('sultan', 0x1ddb5b4e, 'astron'), ('banshee', 0x0678c01e, 'fr36')), \
            (('sultan', 0x9da8d411, 'ruiner'), ('sultan', 0x799a9752, 'landstalker2'), ('sultan', 0x3f463288, 'italirsx'), ('sultan', 0x8645dc16, 'picador'))
        for x in good:
            self.assertTrue(fits.of(*x)[0] <= 4 and not fits.of(*x)[1], x)
        for x in bad:
            self.assertGreater(fits.of(*x)[0], 20, x)

    def test_offers(self):
        l = s.LENDER.offers('sultan', 'diffuser', True)
        self.assertGreater(sum('cm' in o for o in l), 150)
        for o in l:
            if 'cm' in o:
                self.assertEqual((o['cm'], o['hid']), fits.of('sultan', int(o['w'], 16), o['from']))
        self.assertFalse([o for o in s.LENDER.offers('sultan', 'diffuser') if 'cm' in o])       # random builds don't use it


if __name__ == '__main__':
    unittest.main()
