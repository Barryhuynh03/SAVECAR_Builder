#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Per-style realism checks for the random builder, run on the real catalogue."""
import os
import re
import sys
import unittest

CB = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CB)
import random_builder as rb  # noqa: E402
import server as s  # noqa: E402

CARS = ['elegy', 'dominator', 'banshee', 'emperor', 'baller2', 'emerus']
SEEDS = range(6)
_data = {}


def picks(car, style, seed, **kw):
    if car not in _data:
        _data[car] = s.model_slots(car)
    d = _data[car]
    r = rb.randomize_build(car, d['slots'], d['extra'], style=style, seed=seed, **{'mode': 'full', **kw})
    out = {}
    for x in d['slots']:
        w = r['set'].get(x['slot'])
        if w:
            out[x['slot']] = out[x['label'].lower()] = next(o['name'] for o in x['options'] if o['w'] == w)
    for x in d['extra']:
        w = r['fit'].get(x['id'])
        if w:
            out[x['label'].lower()] = next(o['name'] for o in x['options'] if o['w'] == w)
    return out, r


def every(style, **kw):
    for car in CARS:
        for seed in SEEDS:
            p, r = picks(car, style, seed, **kw)
            yield car, seed, p, r


def rim_inches(p):
    n = p.get('for rim size adjustments') or p.get('wheel_rim_size') or ''
    m = re.fullmatch(r'Sizing: (\d+)', n)
    return int(m.group(1)) if m else None


class TestStyleRules(unittest.TestCase):
    def test_donk_never_gets_tiny_rims(self):
        sizes = [rim_inches(p) for *_, p, _ in every('donk')]
        sizes = [n for n in sizes if n is not None]
        self.assertTrue(sizes)
        self.assertGreaterEqual(min(sizes), 23)

    def test_kits_match_the_style(self):
        want = {'drift': 'drift|dropped|lowered', 'drag': 'drag', 'showcar': 'cambered|dropped', 'offroad': 'lift|all-terrain|raised suspension',
                'lowrider': 'lowrider', 'donk': 'donk'}
        for style, rx in want.items():
            got = [p['suspension kits'] for *_, p, _ in every(style) if 'suspension kits' in p]
            self.assertTrue(got, style + ' never uses a kit')
            for k in got:
                self.assertRegex(k.lower(), rx, style)

    def test_drift_setup_comes_first_when_offered(self):
        for kind, first in (('pro', 'Drift Setup'), ('missile', 'Drift Setup'), ('show', 'Dropped Stance'), ('touge', 'Lowered Suspension Kit')):
            got = {picks('elegy', 'drift', n)[0].get('suspension kits') for n in range(120) if rb.kind_of('drift', n) == kind}
            self.assertEqual(got - {None}, {first}, kind)

    def test_kit_comes_with_a_ride_height_and_no_hand_set_camber(self):
        for style in rb.STYLES:
            for car, seed, p, _ in every(style):
                if 'suspension kits' in p:
                    self.assertEqual([k for k in p if 'camber' in k or 'spacing' in k], [], (style, car, seed))
                    self.assertTrue(any('ride height' in v.lower() for v in p.values()), (style, car, seed))

    def test_carbon_only_where_it_belongs(self):
        for style in ('offroad', 'luxury', 'lowrider', 'donk', 'retro', 'police', 'ratrod'):
            for car, seed, p, _ in every(style):
                bad = {k: v for k, v in p.items() if 'carbon' in v.lower()}
                self.assertEqual(bad, {}, (style, car, seed))

    def test_rims_fit_the_style(self):
        want = {'lowrider': r'laced up|wire|spoked|crossed', 'donk': 'donk', 'offroad': 'off-road|rugged|steel|crawler|mil-spec|beaded',
                'police': 'steel|police'}
        for style, rx in want.items():
            for car, seed, p, _ in every(style):
                if 'rims' in p and rb.kind_of(style, seed) != 'undercover':      # an unmarked car wears ordinary rims
                    self.assertRegex(p['rims'].lower(), rx, (style, car))
        for style in ('street', 'drift', 'track', 'rally', 'luxury', 'retro'):
            for car, seed, p, _ in every(style):
                self.assertNotIn('donk', p.get('rims', '').lower())

    def test_tyres_are_car_tyres_and_agree(self):
        for style in rb.STYLES:
            for car, seed, p, _ in every(style):
                for k in ('tyres', 'tyre tread swap', 'tyre wall swap'):
                    self.assertNotRegex(p.get(k, '').lower(), 'bicycle|motorbike|quad|aircraft|dump|monster', (style, car))

    def test_body_kit_name_matches_style(self):
        for style, rx in {'track': '^Racing', 'lowrider': '^Lowrider', 'donk': '^Donk', 'offroad': '^Off-Road',
                          'luxury': '^Luxury', 'ratrod': '^Hot Rod', 'retro': '^Retro', 'drag': '^Muscle'}.items():
            got = [p['body kit'] for *_, p, _ in every(style) if 'body kit' in p and not rb.WIDE.search(p['body kit'])]
            self.assertTrue(got, style)
            for k in got:
                self.assertRegex(k, rx, style)

    def test_nitrous_not_on_luxury_police_offroad(self):
        for style in ('luxury', 'police', 'offroad', 'retro', 'lowrider'):
            for car, seed, p, _ in every(style):
                self.assertNotIn('Nitrous Boost', p.values(), (style, car))

    def test_body_panels_are_never_bare_metal_or_gold(self):
        for style in ('street', 'drift', 'track', 'drag', 'rally', 'luxury', 'retro', 'lowrider', 'police'):
            for car, seed, p, _ in every(style):
                for k in ('front bumper finish', 'rear bumper finish', 'hood finish', 'mirror finish', 'bonnet respray'):
                    # mirrors may be the one place outside that shows the accent (colours.show): coloured, never gold
                    self.assertNotRegex(p.get(k, '').lower(), 'copper|gold|steel|brass' + ('|anodized' if k != 'mirror finish' else ''), (style, car, k))

    def test_never_downgrades_a_stage(self):
        stage = lambda n: int((re.search(r'(?:stage|level) (\d)', n.lower()) or [0, 0])[1])
        for style in ('street', 'track', 'ratrod'):
            for car, seed, p, r in every(style):
                for x in _data[car]['slots']:
                    w = r['set'].get(x['slot'])
                    names = {o['w']: o['name'] for o in x['options']}
                    stock = max([stage(names.get(q, '')) for q in x.get('stock') or []] or [0])
                    if w and stage(names[w]):
                        self.assertGreater(stage(names[w]), stock, (car, x['slot']))
                        self.assertEqual(stage(names[w]), max(map(stage, names.values())), (car, x['slot']))

    def test_words_match_whole_words(self):
        self.assertFalse(rb._contains_any('18k gold', ('old',)))
        self.assertFalse(rb._contains_any('trim finish', ('rim',)))
        self.assertFalse(rb._contains_any('turbo torque', ('rust',)))
        self.assertTrue(rb._contains_any('wheel_rim_size', ('rim',)))
        self.assertTrue(rb._contains_any('bolted steelies', ('steelie',)))
        self.assertTrue(rb._contains_any('rusty panel', ('rust',)))

    def test_odd_pairs_warn_and_good_pairs_do_not(self):
        self.assertTrue(any('không hợp' in w for w in picks('emerus', 'lowrider', 1)[1]['warnings']))
        self.assertFalse(any('không hợp' in w for w in picks('dominator', 'drag', 1)[1]['warnings']))

    def test_one_set_of_materials(self):
        import palette
        for style in rb.STYLES:
            for car, seed, p, r in every(style):
                kinds, d = {}, _data[car]
                for bag, lists, key in ((r['set'], d['slots'], 'slot'), (r['fit'], d['extra'], 'id')):
                    for x in lists:
                        n = next((o['name'] for o in x['options'] if o['w'] == bag.get(x[key])), '')
                        f = palette.finish(n)
                        if f:
                            kinds.setdefault(f[0] + (' in' if f[0] == 'carbon' and palette.inside(x['label']) else ''), set()).add(f[1])
                at = (style, car, seed, kinds)
                self.assertLessEqual(len(kinds.get('carbon', ())), 1, at)
                self.assertLessEqual(len(kinds.get('carbon', set()) | kinds.get('carbon in', set())), 2 if style == 'showcar' else 1, at)
                self.assertLessEqual(len(kinds.get('anodised', set()) - {'black'}), 1, at)
                self.assertLessEqual(len(kinds.get('gold', ())), 1, at)
                self.assertLessEqual(len(kinds.get('chrome', ())), 1, at)

    def test_kept_carbon_leads(self):
        d = _data.get('elegy') or s.model_slots('elegy')
        hood = next(x for x in d['slots'] if x['slot'] == 'respray_ext_bonnet')
        w = next(o['w'] for o in hood['options'] if o['name'] == 'Plain Gloss Carbon')
        r = rb.randomize_build('elegy', d['slots'], d['extra'], style='track', seed=3, have={hood['slot']: w}, keep=[hood['slot']])
        import palette
        seen = {palette.finish(o['name']) for x in d['slots'] if x['slot'] != hood['slot'] for o in x['options'] if o['w'] == r['set'].get(x['slot'])}
        self.assertEqual({f for f in seen if f and f[0] == 'carbon'}, {('carbon', ('plain', 'gloss', False))})

    def test_age_counts(self):
        self.assertEqual(rb.rules.suits('retro', rb.rules.profile('elegy')), 2)
        self.assertEqual(rb.rules.suits('retro', rb.rules.profile('emerus')), 0)

    def test_old_supercars_are_no_lowriders(self):
        for car in ('cheetah2', 'infernus2'):
            p = rb.rules.profile(car)
            self.assertEqual([rb.rules.suits(x, p) for x in ('lowrider', 'donk', 'ratrod', 'offroad', 'retro')], [0, 0, 0, 0, 2], car)

    def test_random_style_suits_the_car(self):
        for seed in range(30):
            _, r = picks('emerus', 'random', seed)
            self.assertNotIn(r['style'], ('donk', 'lowrider', 'ratrod', 'offroad', 'retro'))

    def test_batch_over_all_uses_cars_that_suit(self):
        r = s.batch_req({'style': 'lowrider', 'count': 10, 'seed': 5})
        self.assertTrue(r['ok'])
        for it in r['items']:
            self.assertTrue(it['ok'], it['error'])
            self.assertNotIn(it['class'], ('Watercraft', 'Aircraft', 'Supercars', 'Bikes', 'Trailers', 'Trains'))

    def test_rims_vary(self):
        for style in rb.STYLES:
            seen = {picks('dominator', style, n)[0].get('rims') for n in range(12)}
            self.assertGreaterEqual(len(seen), 2 if style == 'police' else 4, (style, seen))

    def test_extra_parts_never_overwrite_a_mod_shop_slot(self):
        d = s.model_slots('tulip')
        for style, seed in (('lowrider', 3), ('lowrider', 5), ('track', 2), ('retro', 1), ('rally', 5), ('ratrod', 7)):
            r = rb.randomize_build('tulip', d['slots'], d['extra'], style=style, seed=seed, mode='wild')
            b = s.build({'model': 'tulip', 'plate': r['plate'], 'set': r['set'], 'fit': r['fit']})
            self.assertTrue(b['ok'], (style, seed, str(b)[:200]))

    def test_no_boost_on_vehicles_it_crashes(self):
        for style in ('street', 'drift', 'track', 'drag'):
            d = s.model_slots('wheelchair')
            self.assertNotIn('boost', rb.randomize_build('wheelchair', d['slots'], d['extra'], style=style, seed=1)['set'])

    def test_same_seed_same_build(self):
        for style in rb.STYLES:
            self.assertEqual(picks('elegy', style, 9)[1], picks('elegy', style, 9)[1])

    def test_every_mix_and_mode_builds(self):
        for a, b in rb.SIGNATURE_MIXES:
            for mode in ('safe', 'full', 'wild'):
                self.assertTrue(picks('dominator', a, 2, mix_style=b, mode=mode)[1]['ok'])


if __name__ == '__main__':
    unittest.main()
