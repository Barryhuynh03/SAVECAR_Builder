#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Lent parts: every one must belong on the car. Needs ../engine."""
import json
import os
import struct
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import borrow  # noqa: E402
import wide  # noqa: E402
import server as s  # noqa: E402

rb, L = s.rb, s.LENDER
CARS = ['elegy', 'dominator', 'banshee', 'emperor', 'baller2', 'emerus', 'sultan', 'kamacho', 'bison1800', 'sungrazer']


def roll(car, style, seed, **kw):
    d = s.model_slots(car)
    return d, rb.randomize_build(car, d['slots'], d['extra'], style=style, seed=seed, lender=L, **{'borrow': 'more', **kw})


def size(raw):
    x = borrow.glb_facts(lambda start, n: raw[start:start + n])
    return x and x['size']


class TestBorrow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all = [(car, st, seed) + roll(car, st, seed) for car in CARS for st in rb.STYLES for seed in (1, 2)]
        cls.lent = [(car, st, slot, x, r) for car, st, _, _, r in cls.all for slot, x in r['swap'].items()]

    def test_it_lends(self):
        self.assertGreater(len(self.lent), 60)

    def test_only_in_slots_the_car_has_and_with_its_mounts(self):
        for car, st, slot, x, _ in self.lent:
            mh = s.garage.J(car)
            self.assertIn(slot, s.gm.slots(mh))
            self.assertEqual(s.garage.partswap_grade(mh, int(x['w'], 16))[0], 'fits', (car, slot, x))

    def test_lender_is_a_like_car(self):
        P = rb.rules.profile
        for car, st, slot, x, _ in self.lent:
            a, b = P(car), P(x['from'])
            self.assertEqual(a['class'] in rb.rules.BIG, b['class'] in rb.rules.BIG, (car, x))
            if slot in borrow.SHAPED:
                self.assertEqual(a['class'], b['class'], (car, slot, x))

    def test_name_is_one_the_style_asks_for(self):
        for car, st, slot, x, r in self.lent:
            self.assertIsNotNone(rb.rules.rank(x['name'], borrow.wishes(st + ':' + r['kind'])[slot]), (st, slot, x))
            self.assertNotRegex(x['name'].lower(), 'damaged|derby')
            self.assertNotIn(slot, borrow.PANELS)

    def test_few_lenders_few_parts(self):
        for car, st, seed, _, r in self.all:
            self.assertLessEqual(len(r['swap']), borrow.LIMIT['more'])
            self.assertLessEqual(len({x['from'] for x in r['swap'].values()}), borrow.LENDERS['more'])
            self.assertLessEqual(len(roll(car, st, seed, borrow='few')[1]['swap']), borrow.LIMIT['few']) if seed == 1 else None

    def test_nothing_in_the_way(self):
        for car, st, seed, d, r in self.all:
            for slot in r['swap']:
                self.assertNotIn(slot, r['set'])
                self.assertNotIn(borrow.NEEDS_STOCK.get(slot), r['set'])
            on_roof = borrow.ON_ROOF & (set(r['swap']) | set(r['set']))
            if borrow.ON_ROOF & set(r['swap']):
                self.assertEqual(len(on_roof), 1, (car, st, on_roof))
            if r['swap'] and r['fit'].get(wide.SLOT) not in {k[0] for k in wide.KITS.values()}:       # a wide body stays, see test_wide.py
                self.assertFalse(any(c['label'] == 'Body Kit' and c['id'] in r['fit'] for c in d['extra']))

    def test_kept_parts_are_left_alone(self):
        for car, st, slot, x, _ in self.lent[:40]:
            r = roll(car, st, 1, keep=[slot, 'bumper_f'])[1]
            self.assertNotIn(slot, r['swap'])
            self.assertFalse({'splitter', 'bullbars', 'skidplate'} & set(r['swap']))

    def test_off_means_off_and_same_seed_same_build(self):
        self.assertEqual(roll('elegy', 'drift', 1, borrow='none')[1]['swap'], {})
        self.assertEqual(roll('elegy', 'drift', 4)[1], roll('elegy', 'drift', 4)[1])

    def test_codes_keep_the_lent_parts(self):
        seen = set()
        for car, st, slot, x, r in self.lent:
            if (car, slot) in seen or len(seen) > 24:
                continue
            seen |= {(car, k) for k in r['swap']}
            b = s.build({'model': car, 'plate': r['plate'], 'set': r['set'], 'fit': r['fit'], 'swap': r['swap']})
            if b.get('error', '').startswith('Save Garage chưa có'):
                continue
            self.assertTrue(b['ok'], (car, st, str(b)[:300]))

    def test_nothing_offered_is_dropped_on_import(self):
        for m in ('blista2', 'marshall', 'elegy', 'riata'):
            gone = s.dropped_on_import(s.garage.J(m))
            for c in s.model_slots(m)['extra']:
                self.assertEqual([o['name'] for o in c['options'] if gone(o['w'])], [], (m, c['label']))

    def test_a_lent_part_save_garage_has_no_owner_of(self):
        """Some lent parts were read back as parts without a name, so they could not be taken off again."""
        for m, slot, w in (('rebel', 'towing', '5c87d09d'), ('rhino', 'livery', 'b369d08b')):
            self.assertIn(w, {o['w'] for o in L.offers(m, slot, True)}, m)
            code = s.build({'model': m, 'plate': 'A', 'swap': {slot: w}})['code']
            got = s.read_car(s.vs.decode(code))
            self.assertEqual(got['swap'].get(slot, {}).get('w'), w, m)
            self.assertNotIn(w, got['rest'])
            off = s.build({'model': m, 'plate': 'A', 'base': code, 'set': got['set'], 'fit': got['fit'], 'swap': {}})
            self.assertTrue(off['ok'], off)
            self.assertNotIn(w, [x.lower() for x in s.vs.decode(off['code'])['words']])

    def test_a_part_without_a_place_is_refused(self):
        w = next(o['w'] for o in L.offers('elegy', 'spoiler')) if L.offers('elegy', 'spoiler') else '00000001'
        b = s.build({'model': 'elegy', 'plate': 'TEST', 'set': {}, 'swap': {'bullbars': w}})
        self.assertFalse(b['ok'])
        self.assertFalse(s.build({'model': 'elegy', 'plate': 'TEST', 'set': {}, 'swap': {'x;y': 'zz'}})['ok'])

    def test_width_from_the_3d_file(self):
        def raw(w):
            J = json.dumps({'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'scale': [w / 2, 0.7, 2.3]}], 'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}],
                            'accessors': [{'componentType': 5122, 'normalized': True, 'min': [-32767] * 3, 'max': [32767] * 3}]}).encode()
            return b'glTF' + struct.pack('<III', 2, 20 + len(J), len(J)) + b'JSON' + J
        def glb(w):
            return lambda start, n: raw(w)[start:start + n]
        self.assertAlmostEqual(size(raw(1.8))[0], 1.8, 4)
        self.assertIsNone(size(raw(40)))
        self.assertIsNone(size(b'junk'))
        l = borrow.Lender(s.garage, s.part_name, lambda m: glb({'a': 1.8, 'b': 2.1}[m]) if m in 'ab' else None)
        self.assertFalse(l.same_width('a', 'b', 'spoiler'))
        self.assertTrue(l.same_width('a', 'c', 'spoiler'))


def car_glb(bones, rear=-2.3, skinned=False, turn=False):
    """A read() of a made-up car: a body box 1.8 m wide, four wheels, and the given bones."""
    nodes = [{'name': 'body', 'mesh': 0}] + [{'name': 'wheel_' + k, 'translation': [x, 0.35, z]} for k, x, z in (('lf', .8, 1.3), ('rf', -.8, 1.3), ('lr', .8, -1.3), ('rr', -.8, -1.3))]
    nodes += [{'name': k, 'translation': list(v), **({'rotation': [0, 0.7071, 0, 0.7071]} if turn else {})} for k, v in bones.items()]
    J, tail = {'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': [{'primitives': [{'attributes': {'POSITION': 0}}]}],
               'accessors': [{'componentType': 5126, 'min': [-.9, 0, rear], 'max': [.9, 1.3, 2.3]}]}, b''
    if skinned:         # the mesh's own node is far off; its bone puts it right
        nodes[0].update(skin=0, translation=[50, 0, 0])
        nodes.append({'name': 'root', 'translation': [0, 1, 0]})
        J['scenes'][0]['nodes'].append(len(nodes) - 1)
        J.update(skins=[{'joints': [len(nodes) - 1], 'inverseBindMatrices': 1}], bufferViews=[{'buffer': 0, 'byteLength': 64}])
        J['accessors'].append({'componentType': 5126, 'bufferView': 0})
        tail = struct.pack('<II16f', 64, 0x4E4942, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -1, 0, 1)
    j = json.dumps(J).encode()
    j += b' ' * (-len(j) % 4)
    raw = b'glTF' + struct.pack('<III', 2, 20 + len(j), len(j)) + b'JSON' + j + tail
    return lambda start, n: raw[start:start + n]


class TestPlace(unittest.TestCase):
    """A part hangs on the bone of its name. It fits only where both cars have that bone at the same spot."""
    B = borrow.joaat('bumper_r')

    def off(self, a, b, slot='diffuser', bone=None):
        return borrow.misplaced(slot, {bone or self.B}, borrow.glb_facts(a), borrow.glb_facts(b))

    def test_hash(self):
        for n in ('chassis', 'bumper_r', 'wheel_lf'):
            self.assertEqual(borrow.joaat(n), s.garage.J(n) & 0xffffffff)
        self.assertEqual([borrow.bone_of(n) for n in ('2854db91', 'hash_2854DB91', 'bumper_r')], [0x2854db91, 0x2854db91, self.B])

    def test_bone_at_the_other_end_of_the_bumper(self):
        self.assertAlmostEqual(self.off(car_glb({'bumper_r': (-.8, .5, -2)}), car_glb({'bumper_r': (.8, .5, -2)}))[0], 1.6, 3)
        self.assertLess(max(self.off(car_glb({'bumper_r': (.8, .5, -2)}), car_glb({'bumper_r': (.8, .5, -2)}))), 1e-6)

    def test_longer_tail(self):
        near = car_glb({'bumper_r': (.8, .5, -2)})
        self.assertLess(max(self.off(car_glb({'bumper_r': (.8, .5, -2.4)}, rear=-2.7), near)), 1e-6)
        self.assertAlmostEqual(self.off(car_glb({}, rear=-2.7), car_glb({}), bone=borrow.CHASSIS)[2], .4, 3)

    def test_turned_or_unknown(self):
        a = car_glb({'bumper_r': (.8, .5, -2)})
        self.assertGreater(max(self.off(car_glb({'bumper_r': (.8, .5, -2)}, turn=True), a)), 5)
        self.assertIsNone(self.off(car_glb({}), a))
        self.assertIsNone(borrow.misplaced('diffuser', {self.B}, None, borrow.glb_facts(a)))

    def test_skinned_body(self):
        f = borrow.glb_facts(car_glb({}, skinned=True))
        for got, want in zip(f['box'][0] + f['box'][1], (-.9, 0, -2.3, .9, 1.3, 2.3)):
            self.assertAlmostEqual(got, want, 4)

    def test_random_never_takes_a_misplaced_part(self):
        bone = {o['from'] for o in L.offers('elegy', 'splitter', True) if {b & 0xffffffff for b in s.garage.gps.MOUNT.get(int(o['w'], 16)) or ()} == {borrow.joaat('bumper_f')}}
        self.assertTrue(bone)
        for x, want in ((.8, True), (-.8, False)):
            l = borrow.Lender(s.garage, s.part_name, lambda m: car_glb({'bumper_f': (.8 if m != 'elegy' else x, .5, 2), 'boot': (0, 1, -2)}))
            got = [o for o in l.offers('elegy', 'splitter', True) if o['from'] in bone]
            self.assertEqual(any(o['near'] for o in got), want)
            self.assertEqual(any(o.get('off') == 1.6 for o in got), not want)

    def test_without_files_only_chassis_parts(self):
        l = borrow.Lender(s.garage, s.part_name)
        for car in CARS[:4]:
            for slot in borrow.SHAPED | borrow.LOOSE:
                for o in l.offers(car, slot):
                    if o['near']:
                        self.assertEqual({b & 0xffffffff for b in s.garage.gps.MOUNT[int(o['w'], 16)]}, {borrow.CHASSIS})


if __name__ == '__main__':
    unittest.main()
