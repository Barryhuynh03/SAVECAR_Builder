# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""What each style really looks like, as data: one block per style.

random_builder.py asks this module four things:
  * profile(model)            what kind of vehicle is it (class, old or modern)
  * suits(style, prof)        2 = natural, 1 = seen in real life, 0 = odd pairing
  * score(style, prof, ...)   None = never on this style, else points to add
  * kit / rim size helpers    suspension kit names and rim inches for this vehicle

Rules read option NAMES, because the names come from the game's own files. The
'non_car' tag in data.json is not used: it sits on ordinary car parts
("Chrome finish", "Engine Upgrade Stage 1", most off-road and wire rims).
"""
import functools
import re

import data
import kinds as variants

ROAD = {'Coupes & Sedans', 'SUVs & Pickups', 'Vans & Buses', 'Muscle', 'Sports Classics',
        'Off-Road', 'Sports', 'Super', 'Police & Service', 'Emergency & Military'}
BIG = {'SUVs & Pickups', 'Vans & Buses', 'Off-Road'}
OLD_CLASSES = {'Muscle', 'Sports Classics'}
NOT_CAR = re.compile(r'\b(bicycle|bmx|motorbike|motorcycle|chopper|quad|aircraft|dump|monster|tractor)\b', re.I)

NO_BOOST = {'firetruk2', 'wheelchair'}      # Save Garage refuses a boost here: it crashes the game

SEDAN, SUV, VAN, MUSCLE = 'Coupes & Sedans', 'SUVs & Pickups', 'Vans & Buses', 'Muscle'
CLASSIC, OFF, SPORT, SUPER = 'Sports Classics', 'Off-Road', 'Sports', 'Super'
EMERG = 'Emergency & Military'

ANY = ('',)     # matches every part label
# carbon as an accent: aero, bonnet, roof, mirrors and cabin trim. Doors, boot, fenders and bumpers stay painted
ACCENT = ('hood', 'bonnet', 'roof', 'mirror', 'splitter', 'diffuser', 'spoiler', 'canard', 'skirt', 'trim finish', 'grill',
          'engine cover', 'air filter', 'interior main inlay', 'interior secondary inlay', 'interior seat back', 'interior trim')
PAINT = ['painted', 'body color', 'body colour']
PLASTIC = ['black plastic', 'shiny black plastic', 'black']

# good / ok      vehicle classes; anything else on wheels is an odd pairing
# rims           best first; the first hit wins. rims_no: never
# tyres          tyre families, best first (used for tread, sidewall and whole tyre)
# body_kit       word in the game's "<X> Build - <level>" kits
# susp           suspension kit names, best first; susp_prob: how often a kit replaces hand-set height
# boost          allowed boost part, '' = none
# carbon         part labels where carbon is believable; () = nowhere, ANY = everywhere
# panel/trim/tip preferred finishes on body panels, small trim and the exhaust tip
# cloth, plate   seat fabric and plate frame
RULES = {
    'street': dict(
        good={SEDAN, SPORT, CLASSIC}, ok={SUPER, MUSCLE, SUV, VAN},
        rims=['street', 'tuner', 'mesh', 'multispoke', 'forged', 'sport', 'split', 'endo', 'cup hero', 'open fives'],
        rims_no=['donk', 'off-road', 'steelie', 'laced up', 'davis', 'muscle', 'wire', 'police'],
        tyres=['lowpro', 'sport', 'car 1', 'standard', 'track', 'race', 'drift'], body_kit='street racing build',      # the last three only as players have them (taste.py)
        susp=['lowered suspension kit', 'street racing setup'], susp_prob=0.45, boost='nitrous',
        carbon=('hood', 'bonnet', 'mirror', 'splitter', 'spoiler'),
        panel=PAINT, trim=PLASTIC, tip=['stainless', 'titanium', 'plain steel'],
        cloth=['suede', 'cloth'], plate=['basic', 'modern']),
    'drift': dict(
        good={SEDAN, SPORT, CLASSIC}, ok={MUSCLE, SUPER},
        rims=['driftmeister', 'dori', 'stanced', 'slideways', 'deep', 'dished', 'hairpin', 'split', 'mesh', 'concave'],
        rims_no=['donk', 'off-road', 'steelie', 'laced up', 'davis', 'wire', 'suv', 'police'],
        tyres=['drift', 'race', 'sport'], body_kit='street racing build',
        susp=['drift setup', 'dropped stance', 'lowered suspension kit'], susp_prob=0.6, boost='nitrous',
        carbon=('hood', 'bonnet', 'boot'),
        panel=PAINT, trim=PLASTIC, tip=['titanium', 'stainless'],
        cloth=['suede', 'cloth'], plate=['bolted', 'basic']),
    'track': dict(
        good={SPORT, SUPER, SEDAN, CLASSIC}, ok={MUSCLE},
        rims=['track master', 'endurance', 'race', 'track', 'turbofan', 'weight savers', 'lightweight', 'low-weight', 'cup hero', 'forged'],
        rims_no=['donk', 'off-road', 'steelie', 'laced up', 'davis', 'wire', 'muscle', 'suv', 'police'],
        tyres=['track', 'race'], body_kit='racing build',
        susp=['track racing setup', 'lowered suspension kit'], susp_prob=0.4, boost='kers',
        carbon=ANY, panel=['carbon'], trim=['carbon', 'black'], tip=['titanium', 'stainless'],
        cloth=['suede'], plate=['basic']),
    'drag': dict(
        good={MUSCLE, SEDAN, CLASSIC}, ok={SPORT, SUV, SUPER},
        rims=['drag', 'weld', 'v8 killers', 'muscle', 'hot rod', 'deep fives', 'five'],
        rims_no=['donk', 'off-road', 'laced up', 'davis', 'suv', 'police'],
        tyres=['drag'], body_kit='muscle build',
        susp=['raked drag stance', 'levelled drag stance'], susp_prob=0.7, boost='nitrous',
        carbon=('hood', 'bonnet', 'scoop'),
        panel=PAINT, trim=PLASTIC + ['chrome'], tip=['chrome', 'plain steel'],
        cloth=['cloth'], plate=['flame', 'bolted', 'basic']),
    'offroad': dict(
        good={OFF, SUV}, ok={VAN, SEDAN, EMERG},
        rims=['off-road', 'mil-spec', 'rugged', 'crawler', 'beaded', 'heavy duty steelie', 'steelie'],
        rims_no=['donk', 'sport', 'muscle', 'laced up', 'davis', 'race'],
        tyres=['off-road', 'mud', 'all terrain'], body_kit='off-road build',
        susp=['all-terrain lift kit', 'moderate lift kit'], susp_prob=0.65, boost='',
        carbon=(), panel=PAINT, trim=PLASTIC, tip=['black steel', 'galvanized', 'plain steel', 'satin black'],
        cloth=['camo', 'cloth'], plate=['bolted', 'chain']),
    'rally': dict(
        good={SEDAN, CLASSIC, SPORT}, ok={OFF, SUV},
        rims=['rally', 'gravel', 'turbofan', 'mesh', 'multispoke', 'steelie', 'lightweight'],
        rims_no=['donk', 'laced up', 'davis', 'muscle', 'suv', 'police', 'wire'],
        tyres=['rally'], body_kit='racing build',
        susp=['all-terrain setup', 'raised suspension kit'], susp_prob=0.5, boost='',
        carbon=('hood', 'bonnet', 'roof'),
        panel=PAINT, trim=PLASTIC, tip=['plain steel', 'stainless'],
        cloth=['cloth', 'suede'], plate=['basic', 'bolted']),
    'luxury': dict(
        good={SEDAN, SUV, SUPER}, ok={SPORT, CLASSIC, VAN},
        rims=['vip', 'high-end', 'upper class', 'multispoke', 'diamond', 'mesh', 'snowflake', 'forged'],
        rims_no=['donk', 'off-road', 'steelie', 'laced up', 'davis', 'muscle', 'drag', 'race', 'drift', 'track', 'wire', 'police', 'racer'],
        tyres=['lowpro', 'car 1', 'standard'], body_kit='luxury build',
        susp=['lowered suspension kit'], susp_prob=0.4, boost='',
        carbon=(), panel=PAINT, trim=['chrome', 'satin chrome', 'shiny black plastic'], tip=['chrome', 'stainless'],
        cloth=['suede', 'velvet'], plate=['modern', 'basic']),
    'lowrider': dict(
        good={SEDAN, MUSCLE, CLASSIC}, ok={SUV, VAN},
        rims=['laced up', 'davis', 'wire', 'spoked'],
        rims_no=['donk', 'off-road', 'steelie', 'race', 'track', 'sport'],
        tyres=['lowrider'], body_kit='lowrider build',
        susp=['slammed lowrider setup', 'lowrider tires package'], susp_prob=0.8, boost='',
        carbon=(), panel=PAINT, trim=['chrome', 'gold'], tip=['chrome'],
        cloth=['velvet'], plate=['lowridaz', "low n' steady", 'palm tree']),
    'donk': dict(
        good={SEDAN, MUSCLE, SUV}, ok={CLASSIC, VAN},
        rims=['donk'], rims_no=['off-road', 'steelie', 'laced up', 'davis', 'race'],
        tyres=['lowpro', 'car 1'], body_kit='donk build',
        susp=['full donk setup', 'medium donk setup', 'subtle donk setup'], susp_prob=0.8, boost='nitrous',
        carbon=(), panel=PAINT, trim=['chrome', 'gold'], tip=['chrome', 'gold'],
        cloth=['donk', 'gilded', 'velvet'], plate=["dolla'", 'palm tree']),
    'retro': dict(
        good={CLASSIC, SEDAN, MUSCLE}, ok={SUV, VAN, OFF},
        rims=['80s', '90s', 'retro', 'classic', 'snowflake', 'mesh'],
        rims_no=['donk', 'off-road', 'laced up', 'davis', '10s', 'police', 'suv', 'race'],
        tyres=['vintage', 'car 1'], body_kit='retro build',
        susp=['lowered suspension kit'], susp_prob=0.3, boost='',
        carbon=(), panel=PAINT, trim=['chrome', 'black plastic'], tip=['chrome', 'stainless'],
        cloth=['tartan', 'checker', 'cloth'], plate=['classic', 'basic']),
    'showcar': dict(
        good={SEDAN, SPORT, SUPER}, ok={CLASSIC, MUSCLE, SUV, VAN},
        rims=['stanced', 'deep', 'dished', 'fractal', 'snowflake', 'concave', 'forged', 'mesh'],
        rims_no=['donk', 'off-road', 'steelie', 'police', 'suv'],
        tyres=['lowpro', 'sport', 'drift'], body_kit='street racing build',
        susp=['cambered stance', 'dropped stance'], susp_prob=0.7, boost='nitrous',
        carbon=ACCENT, panel=['carbon'] + PAINT, trim=['anodized', 'carbon'], tip=['anodized', 'titanium'],
        cloth=['velvet', 'suede', 'fade'], plate=['flame', 'modern']),
    'murdered': dict(
        good={SEDAN, SUV, SPORT, SUPER, MUSCLE}, ok={VAN, CLASSIC},
        rims=['forged', 'mesh', 'concave', 'multispoke', 'five', 'open'],
        rims_no=['donk', 'off-road', 'steelie', 'laced up', 'davis', 'wire', 'police'],
        tyres=['lowpro', 'car 1', 'standard'], body_kit='street racing build',
        susp=['dropped stance', 'lowered suspension kit'], susp_prob=0.5, boost='',
        carbon=ACCENT, panel=['matte carbon', 'black plastic'] + PAINT, trim=['anodized black', 'black plastic', 'matte carbon'],
        tip=['satin black', 'black', 'galvanized black'],
        cloth=['suede'], plate=['basic', 'modern']),
    'police': dict(
        good={EMERG, SEDAN, SUV, 'Police & Service'}, ok={MUSCLE, SPORT, VAN},
        rims=['police', 'steelie'], rims_no=['donk', 'laced up', 'davis'],
        tyres=['standard', 'car 1', 'sport'], body_kit=None, susp=[], susp_prob=0, boost='',
        carbon=(), panel=PAINT, trim=PLASTIC, tip=['plain steel', 'stainless'],
        cloth=['cloth'], plate=['basic']),
    'ratrod': dict(
        good={MUSCLE, CLASSIC, SEDAN}, ok={SUV, OFF},
        rims=['hot rod', 'steelie', 'wire', 'classic'],
        rims_no=['donk', '10s', '00s', 'sport', 'race', 'turbofan', 'suv', 'police'],
        tyres=['vintage', 'muscle'], body_kit='hot rod build',
        susp=['raked drag stance', 'classic muscle setup'], susp_prob=0.5, boost='nitrous',
        carbon=(), panel=PAINT, trim=['black plastic', 'chrome'], tip=['galvanized', 'plain steel', 'black steel'],
        cloth=['checker', 'cloth'], plate=['barbed', 'chain', 'bone']),
}
BLOWERS = {'drag', 'ratrod', 'showcar'}      # tall blowers and bug catchers through the bonnet
SIZE_BY_CLASS = {'street', 'track', 'luxury', 'murdered', 'showcar', 'police', 'drift'}


@functools.lru_cache(maxsize=None)
def _rx(words):
    alts = '|'.join(re.escape(w.strip().lower()) for w in words if w.strip())
    return re.compile(r'(?<![a-z0-9])(?:' + (alts or '(?!)') + r')(?:s|es|d|ed|y)?(?![a-z0-9])')


@functools.lru_cache(maxsize=400000)
def _has(text, words):
    return bool(_rx(words).search(text.lower()))


def has(text, words):
    """Whole-word match (plural and -ed/-y endings allowed): 'old' is not in 'gold'."""
    return _has(text or '', tuple(words))


def rank(text, words):
    for i, w in enumerate(words):
        if has(text, (w,)):
            return i
    return None


VEHICLES = data.ALL['vehicles']


# mid-engined supercars that the data files under Sports Classics: never a lowrider, donk or rat rod
OLD_SUPERS = {'cheetah2', 'infernus2'}


def profile(model):
    v = VEHICLES.get(model) or VEHICLES.get((model or '').lower()) or {}
    cls = v.get('category') or ''
    y = re.search(r'\(((?:19|20)\d\d)\)', v.get('label') or '')      # labels such as 'Elegy (1990)'
    year = int(y.group(1)) if y else 0
    return {'class': cls, 'road': cls in ROAD or not cls, 'known': bool(cls),
            'boost': cls in ROAD and (model or '').lower() not in NO_BOOST, 'old': cls in OLD_CLASSES, 'year': year,
            'super': (model or '').lower() in OLD_SUPERS, 'archive': v.get('archive') or ''}


def base(style):
    """'street:jdm' -> 'street'"""
    return style.split(':')[0]


@functools.lru_cache(maxsize=None)
def rule(style):
    """The rules of a style, with the changes of its kind when it names one ('street:jdm')."""
    s, _, k = style.partition(':')
    if not k:
        return dict(RULES[s], top=0)
    v = variants.KINDS[s][k]
    r = dict(RULES[s], **v.get('rules') or {})
    r.update(rims=list(v['rims']) + [x for x in r['rims'] if x not in v['rims']], top=len(v['rims']), body_kit=r['body_kit'])
    return r


def suits(style, prof):
    if not prof['known']:
        return 1
    style = base(style)
    r = RULES[style]
    fit = 2 if prof['class'] in r['good'] else 1 if prof['class'] in r['ok'] else 0
    if prof.get('super'):
        if style in ('lowrider', 'donk', 'ratrod', 'offroad'):
            return 0
    if prof['year'] and fit < 2:       # an old sports car takes a period build naturally
        if style == 'retro' and prof['year'] < 2000:
            return 2
        if style == 'ratrod' and prof['year'] < 1980:
            return 1
    return fit


@functools.lru_cache(maxsize=100000)
def _not_car(name):
    return bool(NOT_CAR.search(name))


def usable(name, prof):
    """False for a bike, aircraft or dump-truck part on a road car."""
    return not (prof['road'] and _not_car(name or ''))


def stage(name):
    m = re.search(r'\b(?:stage|level) (\d)', name or '', re.I)
    return int(m.group(1)) if m else 0


def upgrades(options, stock):
    """Without the performance stages that are no better than the ones the car already has."""
    have = max([stage(o['name']) for o in options if o['w'] in stock] or [0])
    return [o for o in options if not stage(o['name']) or stage(o['name']) > have]


def rim_inches(style, prof, lo, hi):
    """Bigger rims on bigger or faster vehicles, smaller on old ones (donk, lowrider, drag keep theirs)."""
    if style in SIZE_BY_CLASS:
        step = 2 if prof['class'] in BIG or prof['class'] == SUPER else -1 if prof['old'] else 0
        return min(lo + step, 22), min(hi + step, 22)
    return lo, hi


def kits(style, prof, opts, inches):
    """Suspension kits that suit this style, for this vehicle, out of what the car offers."""
    names, special, style = list(rule(style)['susp']), ':' in style, base(style)
    if style == 'offroad' and prof['class'] in (OFF, SUV):
        names = ['extreme off-road lift kit'] + names
    elif style == 'offroad':
        names = ['moderate lift kit']
    elif style == 'retro' and prof['class'] == MUSCLE and not special:
        names = ['classic muscle setup']
    out = []
    for o in opts:
        n = o['name'].lower()
        if not any(k in n for k in names):
            continue
        m = re.search(r'sizing: (\d+)', n)
        if m and not inches[0] <= int(m.group(1)) <= inches[1]:
            continue
        out.append(o)
    # one entry per kit family, so 3 rim sizes of one package do not outvote the plain kit
    whole = [o for o in out if 'sizing' not in o['name'].lower()]
    if style in ('street', 'drift', 'track', 'drag', 'rally', 'ratrod', 'murdered'):    # the purpose-built kit, when the car has it
        whole = next((hit for k in names if (hit := [o for o in whole if k in o['name'].lower()])), [])
    packs = [o for o in out if 'sizing' in o['name'].lower()]
    return whole, packs


def is_tyre(label):
    return label in ('tyres', 'tyre tread swap', 'tyre wall swap')


def is_rim(label, group):
    return label == 'rims' or label == 'json_wheels' or group == 'json_wheels'


TIP = ('exhaust tip',)
PANEL = ('hood', 'bonnet', 'roof', 'boot', 'doors respray', 'mirror', 'bumper', 'arch', 'wings respray', 'side skirt')
FITTINGS = {'roof rack', 'roof lights', 'roof scoop', 'roof accessories'}
TRIM = ('trim finish', 'secondary trim', 'grill', 'door handle', 'splitter', 'diffuser', 'spoiler', 'canard')


def score(style, prof, label, group, name):
    """Points this style adds to one option, or None when it never belongs."""
    r, style = rule(style), base(style)
    l, n = (label or '').lower(), (name or '').lower()
    g = (group or '').lower()
    if 'carbon' in n and not (r['carbon'] == ANY or ('interior' not in l and any(k in l for k in r['carbon'])) or any(k in l for k in r['carbon'] if k.startswith('interior'))):
        return None
    if is_rim(l, g):
        if has(n, r['rims_no']) or 'pushout' in n and style not in ('donk', 'lowrider'):       # their centre sticks far out of the tyre
            return None
        i = rank(n, r['rims'])
        if i is not None:
            if r['top']:        # the rims of this kind of build all count the same; the style's others only stand in
                return 290 if i < r['top'] else 265 - i
            return 290 - (5 * i if len(r['rims']) > 4 else 0)
        return 0 if style not in ('donk', 'lowrider', 'offroad', 'police') else None
    if is_tyre(l):
        i = rank(n, r['tyres'])
        return None if i is None else 400 - 60 * i
    if l == 'body kit':
        k = r['body_kit']
        # "Street Racing Build" also contains "Racing Build", so compare from the start
        return 300 if k and n.startswith(k) else None
    if l == 'boost':
        return 200 if prof['boost'] and r['boost'] and has(n, (r['boost'],)) else None
    if 'blower' in n or 'bug catcher' in n:
        return 80 if style in BLOWERS else None
    if stage(n):
        return 150 * stage(n)
    if 'textile material' in l:
        i = rank(n, r['cloth'])
        return 0 if i is None else 200 - 30 * i
    if l == 'plate frame':
        i = rank(n, r['plate'])
        return 0 if i is None else 200 - 30 * i
    if 'interior' in l or 'engine' in l or l in FITTINGS:
        return 0
    for keys, want in ((TIP, r['tip']), (TRIM, r['trim']), (PANEL, r['panel'])):
        if any(k in l for k in keys):
            i = rank(n, want)
            if i is None:       # no fitting finish on offer: a panel keeps its factory paint
                return None if keys is PANEL and 'interior' not in l else 0
            return 220 - 12 * i
    return 0
