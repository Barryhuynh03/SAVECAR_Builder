#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""SAVECAR_builder: the local server behind index.html. Run it with Save Garage's own Python:
    python\\python.exe savecar_builder\\server.py
It lists the cars and their parts (Save Garage's engine plus data.json) and makes SGV2 codes by running make_car_code.py
on a throw-away save. Nothing touches a real save. Only listens on 127.0.0.1.

Uses Save Garage's engine (GNU GPL v3, Copyright (C) 2026 NotHGM, https://github.com/NotHGM/save-garage).
"""
import functools
import json
import os
import random
import re
import socket
import subprocess
import sys
import threading
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)
ENGINE = os.environ.get('SG_ENGINE') or os.path.join(APP, 'engine')
SCRIPT = os.path.join(HERE, 'make_car_code.py')
UI_DIR = os.path.join(APP, 'ui')      # Save Garage's page: its 3D viewer and three.js are used from there
VERSION = '0.0.13'
WEB_FILES = {'/viewer3d.js': 'viewer-hub.js', **{'/web/' + f: f for f in ('i18n.js', 'find.js', 'hqspec.js', 'viewer-hq.js', 'viewer-kept.js', 'viewer-part.js', 'viewer-pick.js', 'viewer-fly.js', 'zones.js', 'viewer-legacy.js', 'backdrops.js', 'still.js', 'carlook.js', 'rimlook.js', 'matlook.js', 'viewer-motion.js', 'viewer-rig.js', 'carrig.js', 'carphys.js', 'vendor/cannon-es.js')}}

if not os.path.isdir(ENGINE):
    print("Save Garage's engine folder was not found: %s" % ENGINE)
    print('Put the savecar_builder folder in the "app" folder of Save Garage, next to "engine" and "python".')
    print('Khong tim thay thu muc engine. Hay dat thu muc savecar_builder vao trong thu muc "app" cua Save Garage (cung cap voi "engine" va "python").')
    input('Press Enter to close / Nhan Enter de thoat...')
    sys.exit(1)

sys.path.insert(0, ENGINE)
import garage  # noqa: E402
import garagemods as gm  # noqa: E402
import garageplates  # noqa: E402
import vehicleshare as vs  # noqa: E402

sys.path.insert(0, HERE)
import assets3d  # noqa: E402
import policeparts  # noqa: E402
import policepics  # noqa: E402
import armour  # noqa: E402
import borrow  # noqa: E402
import carfacts  # noqa: E402
import fits  # noqa: E402
import unsold  # noqa: E402
import sliders  # noqa: E402
import data  # noqa: E402
import kept  # noqa: E402
import learn  # noqa: E402
import random_builder as rb  # noqa: E402
import saves  # noqa: E402
import paint  # noqa: E402
import sg_ui  # noqa: E402
import stock  # noqa: E402
import studio  # noqa: E402
import wide  # noqa: E402

ASSETS_3D = assets3d.AssetManager3D()
KEPT = kept.Kept(APP)
OWN = kept.Store(KEPT)


def _car_glb(model):
    return ASSETS_3D.reader(model + '.glb')


LENDER = borrow.Lender(garage, lambda w: part_name(w), _car_glb)
CHUTE = '11e06ead'          # the list 'Drag Chute': the muscle cars have one each, no Mod shop slot
_CHUTES = None


def chutes():
    """[(model, word, name)] of the cars that have a drag chute of their own."""
    global _CHUTES
    if _CHUTES is None:
        # set when whole: another request may look at it meanwhile
        _CHUTES = [(m, w.lower(), n) for m in data.MODELS for c in data.details(m) if c['id'].lower() == CHUTE for w, n in c['opts']]
    return _CHUTES


def lent_chutes(name):
    """The chutes another car may lend to this one: [{w, name, from}]; [] for a car with its own or one no drag build suits."""
    own = chutes()
    if any(m == name for m, _, _ in own) or not rb.rules.profile(name)['road'] or not rb.rules.suits('drag', rb.rules.profile(name)):
        return []
    label = lambda m: garage.MODELS.get(garage.J(m), {}).get('label') or m
    return [{'w': w, 'name': 'Drag Chute (%s)' % label(m), 'from': m} for m, w, _ in own if garage.J(m) in garage.MODELS]


def chute_sits(name, o):
    """True when the 3D files of both cars say that a lent chute lands at the tail of this one, where it belongs."""
    parts = ASSETS_3D._read_json(o['from'] + '_parts.opts.json') or {}
    e = ((parts.get('partGeometry') or {}).get(str(int(CHUTE, 16))) or {}).get(str(int(o['w'], 16))) or {}
    bones = {borrow.bone_of(str(p.get('mount') or '')) for p in e.get('pieces') or [] if p.get('mount')}
    d = borrow.misplaced('diffuser', bones, LENDER.shape(name), LENDER.shape(o['from']))
    return d is not None and d[0] <= 0.08 and d[1] <= 0.15 and d[2] <= 0.2


LENDER.chute_sits = chute_sits

CASE = re.compile(r'~case_lower~(.*?)~case_end~')


def clean(name):
    return CASE.sub(lambda m: m.group(1).lower(), name or '').strip()


def part_name(word):
    w = word.lower()
    return clean(data.ALL['names'].get(w) or gm.NAME.get(w) or '')


def first_name(word):
    """The name before names.json bettered it: "Livery 12", "Windscreen Tint 3", which say what kind of part it is."""
    return clean(data.WAS.get(word.lower())) or part_name(word)


def dedupe_names(opts):
    """Ensure every option has a clean human-readable name with zero visible hex hashes."""
    unnamed_idx = 0
    for o in opts:
        n = clean(o.get('name') or '')
        if not n or re.fullmatch(r'(?:option\s+)?(?:0x)?[0-9a-fA-F]{6,16}', n):
            unnamed_idx += 1
            n = 'Mẫu #%d' % unnamed_idx
        o['name'] = n
    totals = {}
    for o in opts:
        totals[o['name']] = totals.get(o['name'], 0) + 1
    counts = {}
    for o in opts:
        n = o['name']
        if totals[n] > 1:
            counts[n] = counts.get(n, 0) + 1
            o['name'] = '%s (Mẫu %d)' % (n, counts[n])
    return opts




# Bumper Hub classification helpers
FRONT_BUMPER_IDS = {
    'e7a4b1f5',  # Front Bumpers
    '473ddc0c',  # Splitter
    'b32aea33',  # Front Bumper Canards
    '7057084c',  # Bull Bars
    '2d2f5cab',  # Front Tow decorations
}
REAR_BUMPER_IDS = {
    '8d48fd33',  # Rear Bumpers
    'e646752c',  # Diffuser
    '050257b2',  # Rear Bumper Accessories
    '8d608ff1',  # Towing
    'b0f5bddc',  # Tow Hook
    '2012e970',  # Wheelie Bar
}
FRONT_FINISH_IDS = {
    '0c11ae5a',  # Front Bumper Respray
    '3c1ec8ff',  # Front Bumper Trim Detail Respray
    '3125cf57',  # Exterior Front Splitter Respray
    'edcedd22',  # Canard Respray
    '5d7b0c1c',  # Bullbars Respray
    '5c58c50c',  # Front Bumper Livery Options
    '511b683b',  # Front Bumper Stickers
}
REAR_FINISH_IDS = {
    '18ec47fb',  # Rear Bumper Respray
    '95143768',  # Rear Bumper Trim Detail Respray
    '40f88895',  # Rear Diffuser Respray
    '8ce406ca',  # Exterior Rear Splitter Respray
    'f5ef783f',  # Rear Bumper Livery Options
    'e9e16d84',  # Rear Bumper Stickers
}
BODYKIT_IDS = {
    '9bbfb64c',  # Body Kit
}


def classify_bumper_role(cid, slot_id='', label=''):
    c = (cid or '').lower().replace('0x', '')
    s = (slot_id or '').lower()
    l = (label or '').lower()
    if c in FRONT_BUMPER_IDS or s in ('bumper_f', 'bullbars'):
        return 'front'
    if c in REAR_BUMPER_IDS or s in ('bumper_r', 'towing'):
        return 'rear'
    if c in FRONT_FINISH_IDS:
        return 'front_finish'
    if c in REAR_FINISH_IDS:
        return 'rear_finish'
    if c in BODYKIT_IDS:
        return 'kit'
    if 'front bumper' in l or 'splitter' in l or 'canard' in l or 'bullbar' in l or 'bull bar' in l:
        return 'front_finish' if ('respray' in l or 'livery' in l or 'sticker' in l) else 'front'
    if 'rear bumper' in l or 'diffuser' in l or 'wheelie bar' in l:
        return 'rear_finish' if ('respray' in l or 'livery' in l or 'sticker' in l) else 'rear'
    return ''


MOD_GROUP_TO_ICON = {
    'Body': 'body',
    'Wheels & Tires': 'wheels',
    'Performance': 'performance',
    'Paint & Wraps': 'paint',
    'Lights': 'lights',
    'Windows & Interior': 'interior',
    'Police & Emergency': 'plates',
    'Plates': 'plates',
    'Advanced': 'advanced',
}

# The game files put most slots under 'Body'; these sit where a person would look for them.
SLOT_TO_ICON = {
    **dict.fromkeys(('rims', 'rims_rear', 'respray_wheel_brake_caliper'), 'wheels'),
    **dict.fromkeys(('plate_base', 'plate_front_rear', 'plate_position'), 'plates'),
    **dict.fromkeys(('respray_int_stitching', 'interior_rollcage', 'interior_shifter_head', 'plaques'), 'interior'),
    **dict.fromkeys(('respray_ext_trim1', 'respray_ext_mirrors', 'respray_ext_bonnet', 'respray_ext_roof',
                     'respray_ext_spoiler_body', 'respray_ext_bedliner'), 'paint'),
    **dict.fromkeys(('exhaust', 'exhaust_vfx', 'respray_eng_exh_tips'), 'performance'),
}


def extra_group_to_icon(raw_group, bumper_role=''):
    if bumper_role:
        return 'bumpers'
    g = (raw_group or '').lower()
    if g.startswith('wheels'):
        return 'wheels'
    if g.startswith('performance.suspension'):
        return 'wheels'
    if g.startswith('performance'):
        return 'performance'
    if g.startswith('body.respray') or g.startswith('livery'):
        return 'paint'
    if g.startswith('body.engine'):
        return 'performance'
    if g.startswith('body'):
        return 'body'
    if g.startswith('lights'):
        return 'lights'
    if g.startswith('interior') or g.startswith('windows'):
        return 'interior'
    return 'advanced'


def models():
    out = []
    for mh, m in garage.MODELS.items():
        try:
            buildable = bool(stock.bases(mh))
        except Exception:
            buildable = False
        name = m['name']
        if not name:                    # Save Garage has no model name for it: there is nothing to open
            continue
        buildable = buildable and name not in NO_CODE
        vmeta = data.ALL['vehicles'].get(name) or {}
        out.append({
            'model': name,
            'label': m.get('label') or vmeta.get('label') or name,
            'class': m.get('class') or vmeta.get('category') or 'Other',
            'buildable': buildable,
            'note': m.get('reason') or '',
            # ready-made builds to start from, where there is no plain one
            'named': 0 if buildable or name in NO_CODE else sum(1 for (h, k), _ in _recipes() if h == mh and not _aircraft(h, k)),
            'looks': len(data.ALL['police'].get(name) or ()) if name not in NO_CODE else 0,        # police cars the game has of it
            # what puts it under Police & Emergency: police liveries of the game's, or police cars to start from
            'police': max(len(police_kit(garage.J(name))[0]), len(data.ALL['police'].get(name) or ()) + len(data.LOOKS.get(name) or ())),
            'has_3d': ASSETS_3D.has_model_3d(name),
            **sg_ui.picture(UI_DIR, m['name']),
        })
    out.sort(key=lambda x: (x['class'], x['label'].lower()))
    return out


MODELS_CACHE = None
LOCK = threading.Lock()

GROUPS_VI = [
    ('wheels.fitment', 'Mâm: Fitment (offset, camber, kích cỡ)'), ('performance.suspension', 'Bộ treo & Hạ gầm'),
    ('wheels.colour', 'Mâm: Màu và kiểu sơn'), ('wheels.details', 'Mâm: Chi tiết (lip, ốc, chụp, mặt)'),
    ('wheels.tyres', 'Lốp xe (loại, gai, hông lốp)'), ('wheels.brakes', 'Phanh (đĩa, heo phanh)'),
    ('wheels', 'Mâm & Bánh xe khác'), ('body.front', 'Đầu xe & Cản trước'), ('body.rear', 'Đuôi xe & Cản sau'),
    ('body.kits', 'Bộ Body Kit'), ('body.respray', 'Sơn & Chất liệu chi tiết thân xe'), ('body.engine', 'Khoang máy & Gầm'),
    ('body', 'Thân xe: Phụ tùng khác'), ('interior', 'Nội thất'), ('lights', 'Đèn xe'), ('windows', 'Kính & Gạt mưa'),
    ('livery', 'Tem xe & Sticker'), ('performance', 'Hiệu năng & Pô'),
]


def group_vi(g):
    for k, v in GROUPS_VI:
        if g == k or g.startswith(k + '.'):
            return v
    return 'Khác'


# Cars Save Garage lists but makes no share code for: add-on edition cars, one it holds back, and some without a full record.
PRINTED = {'%08x' % (w & 0xffffffff) for w in garageplates.PLATE_TEXT_WORDS}      # each a fixed text on the plate; Save Garage takes them off for the plate typed in
TRACKERS = {'%08x' % (w & 0xffffffff) for w in {*garage.TRACKER_WORDS, *getattr(garage, 'OMITTED_PARTS', ())}}      # never written
NO_CODE = {'crusher', 'crane', 'lazer', 'stanier55', 'dominatorbuggy', 'traileruld2', 'azure', 'inflatableflamingo', 'inflatabletowring', 'marquis'}


@functools.lru_cache(maxsize=64)
def own_places(name):
    """word -> the list (category id) it is an option of, on this car."""
    out = {}
    for c in data.details(name):
        for w, _ in c['opts']:
            out.setdefault(w.lower(), c['id'].lower())
    for x in garage._mod_catalogue(garage.J(name)):
        for w in [*x['options'], *x['stock']]:
            out.setdefault(w.lower(), x['hash'].lower())
    for cid, _, _, _, opts, _ in more_parts(name):
        for w, _ in opts:
            out.setdefault(w.lower(), cid)
    return out


@functools.lru_cache(maxsize=1)
def part_owners():
    """word -> the first car whose own data lists it."""
    out = {}
    for m in data.MODELS:
        for c in data.details(m):
            for w, _ in c['opts']:
                out.setdefault(w.lower(), (m, c['id'].lower()))
    return out


def place(name, word):
    """The list a part belongs to on this car, or None: the car's own lists, paint, window tint, then the lists of other cars."""
    at = paint.WHERE[word][0] if word in paint.WHERE else own_places(name).get(word)
    if at:
        return at
    m = re.match(r'(Windscreen Tint|Window Tint \w+(?: Window)?|Rear Windscreen Tint) \d+$', first_name(word))
    if m:
        return m[1]
    x = part_owners().get(word)
    if x:
        return x[1]
    s = _slot_owner(word)
    return '%08x' % (garage.J(s) & 0xffffffff) if isinstance(s, str) else None


def spot(name, word):
    """place(), or for a part of no known list its name without the number: 'Tyre Aircraft 1' and 'Tyre Aircraft 3' are one spot."""
    return place(name, word) or re.sub(r'[\s\d]+$', '', first_name(word))


def mended(car):
    """A decoded car, repaired when Car Builder (this tool's first name) 0.3.1 or older made it from a stock build it had read backwards."""
    name = garage.MODELS[int(car['model'], 16)]['name']
    return stock.mend(car, lambda w: place(name, w))


def police_words(name):
    """The parts of the game's own police car: what a car without a known stock build starts from. () if there is none."""
    return next((mended(vs.decode(x[5]))[0]['words'] for x in data.ALL['police'].get(name) or ()), ())


STARTS = {}         # model: the parts of each ready-made car it can start from


def start_words(name, words):
    """What a car with these words started from, where Save Garage has no plain build of it: of the game's police cars and the
    ready-made builds the one it shares the most parts with. () if there is none."""
    if name not in STARTS:
        mh = garage.J(name)
        STARTS[name] = [{w.lower() for w in mended(vs.decode(x[5]))[0]['words']} for x in data.ALL['police'].get(name) or ()] + [
            {'%08x' % (w & 0xffffffff) for w in r['parts']} for (h, k), r in _recipes() if h == mh and not _aircraft(h, k)]
    have = {w.lower() for w in words}
    return max(STARTS[name], key=lambda c: len(c & have), default=())


def studio_stock(mh):
    """The car a studio code counts its changes from: Save Garage's own stock car. Where that is a one-off (stock.py), what no list
    has, and so no code can name, is the ordinary car's."""
    theirs, plain = stock.theirs(mh), stock.plain(mh)
    words = ['%08x' % w for w in theirs[0][2]] if theirs else []
    if not plain:
        return words
    name, plain = garage.MODELS[mh]['name'], ['%08x' % w for w in plain]
    listed = lambda w: bool(re.fullmatch('[0-9a-f]{8}', place(name, w) or ''))
    return list(dict.fromkeys([w for w in words if listed(w)] + [w for w in plain if not listed(w)]))


def studio_car(code):
    """A studio code as a car like vs.decode's: the stock car with the code's parts on -> (car, its name)."""
    p = studio.read(code)
    mh = int(p['model'], 16)
    if mh not in garage.MODELS:
        raise ValueError('share_unknown_model')
    name = garage.MODELS[mh]['name']
    words = studio_stock(mh) or list(police_words(name))
    if not words:
        raise ValueError('share_no_stock')
    gone, put, empty = dropped_on_import(mh), {}, set()
    for cat, w, frm in sorted(p['items'], key=lambda x: x[2] != p['model']):        # a lent part takes the place of the car's own
        if not w:
            empty.add(cat)
        elif not gone(w):
            at = paint.WHERE[w][0] if w in paint.WHERE else own_places(name).get(w) or cat or place(name, w) or 'word ' + w
            had = put.setdefault(at, [])
            if frm != p['model']:
                had[:] = [x for x in had if x in words]
            had.append(w)       # some stock cars hold two parts of one list, a sticker beside the livery
    out = empty | set(put)
    for both, axles in PAIRS:       # a part for one axle and the part for both don't go together
        if both in out:
            out |= set(axles)
        elif out & set(axles):
            out.add(both)
    new = list(dict.fromkeys(w for ws in put.values() for w in ws))
    words = [w for w in words if place(name, w) not in out and w not in new and w not in PRINTED] + new
    trunk = 'vehicle_trunk_storage_%d' % (garage.MODELS[mh].get('trunk') or 4)
    rows = [['%08x' % (garage.J(trunk) & 0xffffffff), '%08x' % (garage.J('slotid_trunk') & 0xffffffff), False, 1]]
    car = {'model': p['model'], 'preset': '0' * 8, 'name': ['0' * 8] * 2, 'plate': 'SG CUSTM', 'words': words, 'rows': rows}
    vs.catalogue_check(car)
    return car, p['name']


def studio_code(car, title=''):
    """A car as a studio code: every part that isn't the stock one, and the stock lists it left empty."""
    mh = int(car['model'], 16)
    name, zin = garage.MODELS[mh]['name'], set(studio_stock(mh))
    own = own_places(name)
    lent = {v['w']: v['from'] for v in read_car(car)['swap'].values()}
    here = {place(name, w) for w in car['words']}
    parts, busy = [], {place(name, w) for w in car['words'] if w not in zin} - {None}
    for w in car['words']:
        if w in zin and place(name, w) not in busy:
            continue
        frm = lent.get(w) or (part_owners().get(w) or ('',))[0] if w not in own and w not in zin else ''
        parts.append((w, '%08x' % (garage.J(frm) & 0xffffffff) if frm else car['model']))
    none = sorted({c for c in (place(name, w) for w in zin) if c and re.fullmatch('[0-9a-f]{8}', c)} - here)
    if len({f for _, f in parts}) > 255 or not parts and not none:
        raise ValueError('share_same_as_stock')
    return studio.write(title or garage.MODELS[mh].get('label') or name, car['model'], parts, none)


def studio_req(req):
    """{'code': an SGV code, 'name'} -> {ok, code}: the same car for Save Garage's high-quality studio."""
    try:
        with LOCK:
            return {'ok': True, 'code': studio_code(mended(vs.decode(str(req.get('code', ''))))[0], str(req.get('name') or ''))}
    except (garage.fl.FeatureError, KeyError, ValueError, TypeError) as e:
        return {'ok': False, 'error': CODE_ERRORS.get(str(e), 'Không tạo được code.')}


def dropped_on_import(mh):
    """word -> True for a part Save Garage leaves out when a code for this car is imported: it knows the part only in a
    slot this car doesn't have (a roof light bar on a car without that slot)."""
    if not hasattr(vs, '_body_index'):
        return lambda w: False
    own, where = vs._body_index()
    mine, ours = gm.slots(mh), vs._own_words(mh)

    def gone(word):
        w = int(word, 16)
        return w in own and mh not in own[w] and w not in ours and not any(s in mine for s in where[w])
    return gone


KITS, RIDE, RIDE_F, RIDE_R = '8a4a3454', 'e6de018f', '5dabd1fe', 'd2ba6a19'
STEER = '4c41a65e'
SIZES = {'70cc453c', '011a656d', 'f58f0e57'}
PAIRS = rb.PAIRS
STANCE = SIZES | {i for a, b in PAIRS for i in (a, *b)}
_STANCE = None


def stance_lists(name, have):
    """The camber, spacing, tyre and ride height lists a car doesn't have in its own data. The game keeps one such list for all
    cars and names it on a few of them only; cars shared by players hold its parts on any car, and Save Garage takes them."""
    global _STANCE
    if _STANCE is None:
        all_ = {}
        for m in data.MODELS:
            for c in data.details(m):
                if c['id'].lower() in STANCE and c['id'].lower() not in all_:
                    all_[c['id'].lower()] = {
                        'id': c['id'].lower(), 'label': c['label'], 'group': group_vi(c['group']), 'raw_group': c['group'], 'ui_group': extra_group_to_icon(c['group'], ''),
                        'bumper_role': '', 'source': 'detail', 'factory': None, 'options': [{'w': w.lower(), 'name': n} for w, n in c['opts']]}
        any_ = all_[RIDE]
        all_[STEER] = dict(any_, id=STEER, label='Steering Angle', options=[{'w': 'ae9699a7', 'name': 'Steering angle 75°'}])
        _STANCE = all_                  # set when whole: another request may look at it meanwhile
    if name not in data.MODELS or not rb.rules.profile(name)['road']:
        return []
    # the size of the whole wheel stays for picking by hand: too big a wheel goes through the body
    return [dict(c, manual=i in SIZES, options=[dict(o) for o in c['options']]) for i, c in _STANCE.items() if i not in have]


def _slot_owner(word):
    """The Mod Shop slot Save Garage files this part under, or None."""
    w = int(word, 16)
    return getattr(gm, 'LOOSE_SLOT', {}).get(w) or getattr(gm, 'ITEM', {}).get(w)


# lists whose name in the data is that of another list
LABEL_FIX = {'4fdcec19': 'Wheel Rim 1 Specular Colour', 'd0fabda3': 'Front Indicator Tint', 'd3e631b2': 'Rear Indicator Tint'}


def rim_kind(word):
    """The kind a rim is listed under on the page, from its model's name in the game's files (rim_<type>_<number>)."""
    g = getattr(gm, 'GROUP', {}).get(int(word, 16)) or ''
    if g.startswith('uni_'):
        return 'steel' if g == 'uni_steel' else 'suv' if g == 'uni_10_suv' else 'y10' if g.startswith('uni_10') else 'old'
    return {'retro': 'old', 'misc': 'other', '': 'other'}.get(g, g)


def more_parts(name):
    """[(category id, label, raw group, manual, [(word, name)], words the stock build may hold there)] of the parts taken from
    zemabinks/save-garage's tables (data.json, 'more'). manual: never picked at random (wear, cargo, unnamed surfaces)."""
    more = data.ALL['more']
    out = []
    for cid, x in (more['models'].get(name) or {}).items():
        label, group, manual = more['cats'][cid]
        out.append((cid, label, group, bool(manual), [(w, more['names'].get(w) or '') for w in x[0].split()], x[1].split() if len(x) > 1 else []))
    rims = next((s for s in garage._mod_catalogue(garage.J(name)) if s['slot'] == 'rims'), None) if garage.J(name) in garage.MODELS else None
    if rims and len(rims['options']) > 100:         # a car, not a motorbike or a quad
        out.append((rims['hash'], rims['label'], 'wheels', True, [(w, unsold.label(w)) for w in unsold.RIMS if w not in rims['options'] and w not in rims['stock']], []))
    return out


def rims_worn():
    """{word of an unsold rim: the cars that the game itself has with it}"""
    return unsold.worn([m for m in rb.rules.VEHICLES if garage.J(m) in garage.MODELS], lambda m: garage._mod_catalogue(garage.J(m)))


def add_more_to_slots(name, slots, gone):
    """Parts a Mod shop slot takes that the shop itself doesn't list ('x': True; written as a part swap)."""
    by = {s['hash']: s for s in slots}
    for cid, _, _, _, opts, _ in more_parts(name):
        s = by.get(cid)
        if s:
            have = {o['w'] for o in s['options']}
            s['options'] += [{'w': w, 'name': n, 'x': True} for w, n in opts if w not in have and not gone(w)]
            dedupe_names(s['options'])


def model_extra(name, mh, more=True):
    cat_raw = garage._mod_catalogue(mh)
    modhash, slot_names = {s['hash'].lower() for s in cat_raw}, {s['slot'] for s in cat_raw}
    seen_hashes = set()
    for s in cat_raw:
        for w in s.get('options') or []:
            seen_hashes.add(w.lower())

    out = []
    gone = dropped_on_import(mh)
    for c in data.details(name):
        cid = c['id'].lower()
        if cid in modhash:
            continue
        opts = []
        for w, n in c['opts']:
            wl = w.lower()
            seen_hashes.add(wl)
            if not gone(wl) and wl not in TRACKERS:
                opts.append({'w': wl, 'name': n})
        if not opts:
            continue
        dedupe_names(opts)
        b_role = classify_bumper_role(cid, '', c['label'])
        ui_grp = extra_group_to_icon(c['group'], b_role)
        out.append({
            'id': cid,
            'label': LABEL_FIX.get(cid, c['label']),
            'group': group_vi(c['group']),
            'raw_group': c['group'],
            'ui_group': ui_grp,
            'bumper_role': b_role,
            'source': 'detail',
            'factory': c['factory'],
            'options': opts,
        })

    # A suspension kit only stands for a ride height: the height is a part of its own, the same 60 for every car.
    out += stance_lists(name, {c['id'] for c in out} | modhash)
    seen_hashes |= {o['w'] for c in stance_lists(name, ()) for o in c['options']}      # the JSON parts have some of them without a name that says so
    more_lists = more_parts(name) if more else ()
    bases = stock.bases(mh) if more else ()
    base = {'%08x' % (w & 0xffffffff) for w in (bases[0][2] if bases else ())}
    in_slots = {w for cid, _, _, _, opts, _ in more_lists if cid in modhash for w, _ in opts}      # add_more_to_slots puts these into the slot

    # Merge new tunable parts from vehicle-parts.json (not already in Mod Shop or details)
    json_parts = data.ALL['model_parts'].get(name) or {}
    cats_meta = data.ALL['part_cats_meta']
    for cid, plist in json_parts.items():
        fresh = []
        for hw, pname in plist:
            wl = hw.lower()
            if wl in seen_hashes:
                continue
            seen_hashes.add(wl)
            if gone(wl) or wl in PRINTED or wl in TRACKERS or wl in in_slots or wl in base:     # base: on the stock car already
                continue
            o = {'w': wl, 'name': pname}
            if cid == 'json_livery' and whole_livery(wl):
                o['whole'] = True
            own = _slot_owner(wl)
            if own in slot_names:
                o['of'] = own           # the page leaves only one of the two on
            if own:
                o['owned'] = True       # really a Mod Shop part (a livery, a rim): the random builder leaves it alone
            fresh.append(o)
        if not fresh:
            continue
        dedupe_names(fresh)
        meta = cats_meta.get(cid) or {'label': cid, 'ui_group': 'advanced', 'bumper_role': ''}
        out.append({
            'id': cid,
            'label': meta['label'],
            'group': 'Dữ liệu bổ sung JSON',
            'raw_group': 'json.' + meta['ui_group'],
            'ui_group': meta['ui_group'],
            'bumper_role': meta.get('bumper_role') or '',
            'source': 'json',
            'factory': None,
            'options': fresh,
        })

    by = {c['id']: c for c in out}
    for cid, label, group, manual, opts, _ in more_lists:
        opts = [{'w': w, 'name': n} for w, n in opts if w not in seen_hashes and not gone(w)]
        if cid in modhash or not opts:
            continue
        seen_hashes |= {o['w'] for o in opts}
        if cid in by:
            by[cid]['options'] += [dict(o, x=True) for o in opts]
            dedupe_names(by[cid]['options'])
            continue
        dedupe_names(opts)
        out.append({'id': cid, 'label': LABEL_FIX.get(cid, label), 'group': group_vi(group), 'raw_group': group,
                    'ui_group': 'paint' if group == 'body.respray' else extra_group_to_icon(group), 'bumper_role': '', 'source': 'more', 'manual': manual,
                    'factory': next((o['w'] for o in opts if o['w'] in base), None), 'options': opts})

    if more:            # the game's whole colour table in place of the few colours a car's own data names
        for c in out:
            c['options'] = [o for o in c['options'] if o['w'] not in paint.WHERE]
        out = [c for c in out if c['options'] and c['id'] not in paint.OWN] + paint.lists(stock.factory(mh))

    lent = lent_chutes(name) if more else []
    if lent:
        out.append({'id': CHUTE, 'label': 'Drag Chute', 'group': group_vi('body.rear'), 'raw_group': 'body.rear', 'ui_group': 'body', 'bumper_role': '',
                    'source': 'lent', 'manual': True, 'factory': None, 'options': lent})

    kits = wide.lent(name) if more else []
    if kits:
        mine = next((c for c in out if c['id'] == wide.SLOT), None)
        if mine:
            mine['options'] += kits
        else:
            out.append({'id': wide.SLOT, 'label': 'Body Kit', 'group': group_vi('body.sides'), 'raw_group': 'body.sides', 'ui_group': 'body', 'bumper_role': '',
                        'source': 'lent', 'factory': None, 'options': kits})

    order = [v for _, v in GROUPS_VI] + ['Dữ liệu bổ sung JSON', 'Khác']
    out.sort(key=lambda c: (order.index(c['group']) if c['group'] in order else 999, c['label'].lower()))
    return out


def whole_livery(word):
    """Whether a part of the extra livery list is a full livery, which goes where the Mod shop's do, and not a sticker."""
    return _slot_owner(word) == 'livery' or bool(re.match(r'Livery( Layer)? \d', first_name(word)))


def fit_args(name, fits, donor=None):
    """[(new, old)] for chosen detail or JSON parts; old = donor build's word of that category, else none."""
    if not fits:
        return []
    mh = garage.J(name)
    detail_cats = {c['id'].lower(): {x.lower() for x, _ in c['opts']} for c in data.details(name)}
    for c in stance_lists(name, set(detail_cats)):
        detail_cats[c['id']] = {o['w'] for o in c['options']}
    json_parts = data.ALL['model_parts'].get(name) or {}
    json_cats = {cid: {hw.lower() for hw, _ in plist} for cid, plist in json_parts.items()}

    more = {cid: ({w for w, _ in opts}, set(old)) for cid, _, _, _, opts, old in more_parts(name)}
    for c in police_lists(name):
        more[c['id']] = ({o['w'] for o in c['options']}, policeparts.OF.get(c['id'], set()))
    for c in armour_lists(name):
        more[c['id']] = ({o['w'] for o in c['options']}, armour.OF[c['id']])
    more.setdefault(wide.SLOT, (set(), set()))[0].update(o['w'] for o in wide.lent(name))
    more.setdefault(CHUTE, ({o['w'] for o in lent_chutes(name)}, set()))
    more.setdefault('%08x' % (garage.J('livery') & 0xffffffff), (set(), set()))[0].update(police_kit(mh)[0])
    slot_words = {(s['hash'] or '').lower(): set(s['options']) | set(s['stock']) for s in garage._mod_catalogue(mh)}

    bases = stock.bases(mh)
    if donor is None:
        donor = {'%08x' % (w & 0xffffffff) for w in (bases[0][2] if bases else ())}
    out, gone = paint.swaps({k: str(w).lower() for k, w in fits.items() if k in paint.LABEL}, donor, stock.factory(mh) or start_words(name, donor)), set()
    for cid, w in fits.items():
        if cid in paint.LABEL:
            continue
        cid_l = cid.lower()
        wl = w.lower().replace('0x', '')
        new, held = more.get(cid_l, (set(), set()))
        valid = (detail_cats.get(cid_l) or json_cats.get(cid_l) or set()) | new
        if wl not in valid:
            raise ValueError('invalid detail option: %s' % cid)
        if wl in donor or wl in PRINTED:
            continue
        for both, axles in PAIRS:       # a part for one axle takes the place of the car's part for both, and the other way round
            if cid_l in axles or cid_l == both:
                for other in axles if cid_l == both else (both,):
                    valid = valid | detail_cats.get(other, set())
        if cid_l == 'json_livery' and whole_livery(wl):
            held = held | slot_words.get('%08x' % (garage.J('livery') & 0xffffffff), set())
        if cid_l in json_cats and cid_l not in detail_cats:     # a bag of unrelated parts: only what sits in the same place goes
            valid = {x for x in valid if spot(name, x) == spot(name, wl)}
        old = sorted(x for x in valid | held | slot_words.get(cid_l, set()) if x in donor and x != wl and x not in gone)
        gone.update(old)
        out.append((wl, '+'.join(old) if old else 'none'))
    return out


def _pretty_standout(sname, model_name):
    t = sname
    prefix = model_name + '_unique_'
    if t.startswith(prefix):
        t = t[len(prefix):]
    return t.replace('_', ' ').title()


def model_standouts(name, slots, extra):
    raw_map = data.ALL['standouts'].get(name) or {}
    slot_by_hash = {s['hash']: (s['slot'], {o['w'] for o in s['options']}, set(s['zin'])) for s in slots}
    extra_by_id = {c['id']: (set(o['w'] for o in c['options']), c.get('factory')) for c in extra}
    out = []
    for sname, mapping in raw_map.items():
        st_set, st_fit = {}, {}
        for cid, w in mapping.items():
            if cid in slot_by_hash:
                slot_name, valid_opts, stock_opts = slot_by_hash[cid]
                if w in valid_opts and w not in stock_opts:
                    st_set[slot_name] = w
            elif cid in extra_by_id:
                valid_opts, factory_w = extra_by_id[cid]
                if w in valid_opts and w != factory_w:
                    st_fit[cid] = w
        out.append({
            'id': sname,
            'label': _pretty_standout(sname, name),
            'set': st_set,
            'fit': st_fit,
        })
    return out


def police_kit(mh):
    """(liveries, light sets) of a police model: {word: (name, department keys)}, {word: department keys}. The game has no
    names for its police liveries; they are named after the department, numbered when one department has several."""
    try:
        import garagepolicekit as gk
    except ImportError:
        return {}, {}
    k = gk.MODELS.get(mh & 0xffffffff) or {}
    names = [('%08x' % w, ', '.join(gk.DEPARTMENTS[d] for d in ds) or 'Emergency Livery', ds) for w, ds in k.get('liveries', ())]
    out, seen = {}, {}
    for w, n, ds in names:
        seen[n] = seen.get(n, 0) + 1
        out[w] = (n if sum(x[1] == n for x in names) == 1 else '%s %d' % (n, seen[n]), ds)
    return out, {'%08x' % x[0]: x[3] for x in k.get('lights', ())}


def light_set_for(mh, livery, words):
    """(new, old) light set words when a police livery goes on a car whose light set is another department's, else None."""
    liveries, lights = police_kit(mh)
    old = next((w for w in words if w in lights), None)
    ds = set(liveries.get(livery, ('', ()))[1])
    if not old or not ds or ds & set(lights[old]):
        return None
    new = next((w for w, x in lights.items() if ds & set(x)), None)
    return (new, old) if new else None


@functools.lru_cache(maxsize=64)
def police_lists(name):
    """The police parts of a car, each kind in its own list (policeparts.py); none for a car that is no police car."""
    codes = [x[5] for x in data.ALL['police'].get(name) or ()] + [x[1] for x in data.LOOKS.get(name) or ()]
    mh = garage.J(name)
    liveries, lights = police_kit(mh)
    if not codes and not liveries and not lights:
        return []
    worn = set(policeparts.WORN.get(name, '').split())
    for c in codes:
        try:
            worn |= set(vs.decode(c)['words']) & policeparts.ALL
        except garage.fl.FeatureError:       # an older Save Garage
            pass
    try:
        import garagepolicekit as gk
        own = set(lights) | {'%08x' % w for w in (gk.MODELS.get(mh & 0xffffffff) or {}).get('sound', ())}
    except ImportError:
        own = set(lights)
    bases = stock.bases(mh)
    spec = mh in getattr(garage, 'POLICE_SPEC', ()) and mh not in getattr(garage, 'CRASH_WARN_POLICE_SPEC', ())
    return policeparts.lists(worn, own, {'%08x' % (w & 0xffffffff) for w in (bases[0][2] if bases else ())}, spec)


def armour_lists(name):
    """The bulletproof parts of a car (armour.py)."""
    mh = garage.J(name)
    return armour.lists(garage.MODELS[mh]['class'], set(stock.factory(mh))) if mh in garage.MODELS else []


def name_police_liveries(mh, slots, extra):
    names = police_kit(mh)[0]
    s = next((x for x in slots if x['slot'] == 'livery'), None)
    if not names or not s:
        return
    for c in extra:             # one that was listed elsewhere
        c['options'] = [o for o in c['options'] if o['w'] not in names]
    extra[:] = [c for c in extra if c['options']]
    s['stock'] = [w for w in s['stock'] if w not in names]      # stock on the game's police cars, a choice here
    have = {o['w']: o for o in s['options']}
    for w, (n, _) in names.items():
        if w in have:
            have[w].update(name=n, police=True)
        else:
            s['options'].append({'w': w, 'name': n, 'police': True, 'x': True})


def never(mh, slot, word):
    """Whether Save Garage writes no such pick: a boost on a car that crashes with one, a tracker, or a word for 'nothing'."""
    try:
        return garage._check_mods(mh, [(slot, int(word, 16))], force=True)[slot][0] is None
    except garage.fl.FeatureError:
        return True


def model_slots(name, more=True):
    mh = garage.J(name)
    if mh not in garage.MODELS:
        raise ValueError('unknown model')
    cat_raw = garage._mod_catalogue(mh)
    groups = data.ALL['slot_groups']
    bases = stock.bases(mh)
    base = {'%08x' % (w & 0xffffffff) for w in (bases[0][2] if bases else ())}
    slots = []
    for s in cat_raw:
        opts = []
        is_bumper_slot = s['slot'].lower() in ('bumper_f', 'bumper_r')
        for w in s['options']:
            if never(mh, s['slot'], w):
                continue
            n = part_name(w)
            if is_bumper_slot and re.search(r'\b(?:single|double)\s+(?:rear\s+)?bash\s+bars?\b', n, re.I):
                continue
            opts.append({'w': w, 'name': n})
        if not opts or len(base & {*s['options'], *s['stock']}) > 1:       # Save Garage leaves a slot alone that holds two parts (Schutzen)
            continue
        dedupe_names(opts)
        shash = (s.get('hash') or '').lower()
        mod_group = groups.get(s['slot']) or groups.get(shash) or 'Body'
        b_role = classify_bumper_role(shash, s['slot'], s['label'])
        ui_group = 'bumpers' if b_role else SLOT_TO_ICON.get(s['slot']) or MOD_GROUP_TO_ICON.get(mod_group, 'body')
        slots.append({
            'slot': s['slot'],
            'label': s['label'],
            'hash': shash,
            'ui_group': ui_group,
            'bumper_role': b_role,
            'stock': list(s['stock']),      # on some build of the game's; zin: on the stock car itself
            'zin': [w for w in dict.fromkeys([*s['options'], *s['stock']]) if w in base] if base else list(s['stock']),
            'options': opts,
            'lend': s['slot'] in borrow.SLOTS and LENDER.ready(),
        })
    extra = model_extra(name, mh, more)
    for c in extra:             # the data names the part of the game's usual build; what counts is the one on the stock car
        if base and c['source'] == 'detail' and c['id'] not in paint.LABEL:
            on = next((o['w'] for o in c['options'] if o['w'] in base), None)
            c['factory'] = on if c['id'] not in STANCE or on == c['factory'] else None
    if more:
        add_more_to_slots(name, slots, dropped_on_import(mh))
    name_police_liveries(mh, slots, extra)
    police = police_lists(name)
    if police:
        for c in extra:             # out of the lists that held them together
            c['options'] = [o for o in c['options'] if o['w'] not in policeparts.ALL]
        extra = [c for c in extra if c['options']] + [dict(c, options=[dict(o) for o in c['options']]) for c in police]
        for s in slots:
            for o in s['options'] if s['slot'] == 'livery' else ():
                ds = set(police_kit(mh)[0].get(o['w'], ('', ()))[1])
                o.update({'lights': next((w for w, x in police_kit(mh)[1].items() if ds & set(x)), '')} if ds else {})
                if o.get('police'):
                    o.update(policepics.of(name, sorted(ds)))
    if more:
        for c in extra:             # the game's data has a few of them among engine tunes
            c['options'] = [o for o in c['options'] if o['w'] not in armour.ALL]
        extra = [c for c in extra if c['options']] + armour_lists(name)
        zin = set(stock.factory(mh))
        for c in extra:             # what the page's sliders need: the steps, and where the car leaves the factory
            if c['id'] in sliders.OF:
                c['steps'], c['near'] = sliders.steps(c['id'], c['options'], garage.J)
                c['zin'] = next((o['w'] for o in c['options'] if o['w'] in zin), '')
    for s in slots:
        if s['slot'] == 'rims':
            for o in s['options']:
                o['kind'] = rim_kind(o['w'])
                if o['w'] in unsold.RIMS:
                    o['kind'] = unsold.KIND[unsold.RIMS[o['w']][0]]
                    o['worn'] = rims_worn()[o['w']]
        if s['slot'] == 'plate_front_rear':
            for o in s['options']:
                o.update(sg_ui.plate(UI_DIR, o['w']))
    for c in slots + extra:         # which coat of the car a "Painted" goes with: said in place of "(Mẫu 2)"
        for o in c['options']:
            coat = unsold.COATS.get(o['w']) or data.COATS.get(o['w'])
            if coat and o['name'].lower().startswith('painted'):
                o['coat'] = coat
            if o['w'] in data.WAS:
                o['was'] = data.WAS[o['w']]            # random builds go by it too
            if o['w'] in data.CODES and '#' not in o['name']:
                o['hex'] = data.CODES[o['w']]          # the page's swatch
    standouts = model_standouts(name, slots, extra)
    return {
        'slots': slots,
        'extra': extra,
        'standouts': standouts,
        'suits': {k: rb.rules.suits(k, rb.rules.profile(name)) for k in rb.STYLES},
        'catalog': {
            'vehicle': data.ALL['vehicles'].get(name) or {},
            'kits': data.ALL['kits'].get(name) or [],
        },
    }


def search_bumpers(q='', side='all', model=''):
    q_low = (q or '').strip().lower()
    side_low = (side or 'all').strip().lower()
    model_low = (model or '').strip().lower()
    db = data.ALL['bumpers_db']
    out = []
    for item in db:
        if side_low in ('front', 'rear', 'both') and item['s'] != side_low:
            continue
        if model_low and model_low not in item.get('m', []):
            continue
        if q_low and q_low not in item['n'].lower() and q_low not in item['h'] and not any(q_low in x for x in item.get('m', [])):
            continue
        out.append(item)
        if len(out) >= 120:
            break
    return {
        'total_db': len(db),
        'returned': len(out),
        'items': out,
    }


FRIENDLY = [
    ('no stock build known', 'Save Garage chưa có bản build gốc của xe này nên không tạo code được. Hãy chỉnh tay trong Mod shop với chiếc xe có trong garage.'),
    ('mod_wrong_slot', 'Có một món không thuộc slot đó của xe này.'),
    ('mod_unknown_part', 'Có một món xe này không nhận.'),
    ('read_only', 'Save Garage từ chối thay đổi (thường do biển số sai hoặc món không hợp lệ).'),
    ('mods not applied', 'Một số món không được áp dụng.'),
    ('partswap_unsupported', 'Xe này không gắn được món mượn đó.'),
    ('lent part lost', 'Xe này không gắn được món mượn đó.'),
    ('fitment not applied', 'Một số chi tiết nâng cao không được áp dụng.'),
]


def on_base(model, plate, req):
    """A build made on the car of a code (req['base']), so that the parts this page has no name for stay on it.
    -> (code, None, None) when only the plate differs, else (None, script arguments, the request with only its changes)."""
    code = str(req['base'])
    car, new = mended(vs.decode(code))
    if new:
        code = vs.encode(car)
    was = read_car(car)
    if was['model'] != model:
        raise ValueError('another model')
    lent = lambda d: {k: (x['w'] if isinstance(x, dict) else str(x)).lower() for k, x in (d or {}).items()}
    sets, fits, swaps = {k: str(v).lower() for k, v in (req.get('set') or {}).items()}, {k.lower(): str(v).lower() for k, v in (req.get('fit') or {}).items()}, lent(req.get('swap'))
    was_swap = lent(was['swap'])
    was['fit'].pop(policeparts.SPEC, None)
    if (sets, fits, swaps) == (was['set'], was['fit'], was_swap):
        car.update(plate=plate, words=[w for w in car['words'] if w.lower() not in PRINTED])      # a plate in words would be shown and not the one asked for
        return vs.encode(car), None, None
    mh = garage.J(model)
    zin = set(stock.factory(mh))
    worn = zin or start_words(model, car['words'])      # a slot's 'zin' is what any build of such a car has: only what this one had goes back on
    words = {w.lower() for w in car['words']}
    lists = model_slots(model)
    slots = {x['slot']: x for x in lists['slots']}
    odd = {(k, o['w']) for k, x in slots.items() for o in x['options'] if o.get('x')}
    shop = {k: {o['w'] for o in x['options'] if not o.get('x')} for k, x in slots.items()}
    in_list = {c['id']: {o['w'] for o in c['options']} for c in lists['extra'] if c['source'] != 'json'}
    for c in data.details(model):       # also those that are not offered
        in_list.setdefault(c['id'].lower(), set()).update(w.lower() for w, _ in c['opts'])
    if req.get('old'):          # saved when the page did not show these parts: it did not take them off
        for k, w in was['set'].items():
            if k not in sets and k not in swaps and w in (slots[k]['stock'] or ()):
                sets[k] = w
    args, new, fills = ['--base-code', code], {}, gm.slots(mh)
    # off: the part that is taken off. It goes for good where the car only started with it, as no plain build is there to go back to
    stock_in = lambda i, ws=(), off='': sorted({*(worn.intersection(ws) if worn else ws), *(x for x in worn if place(model, x) == i)} - (set() if zin else {off}))

    def stock_back(ws):
        for x in sorted(set(ws) - words):
            args.extend(['--fit', x + '='])
    for k, w in sets.items():
        if was['set'].get(k) != w:
            new[k] = w
    for k, w in was['set'].items():
        if (k, w) in odd and (sets.get(k, w) != w or k in swaps):       # one the Mod shop does not list is not replaced by itself
            args += ['--fit', '=' + w]
        if k not in sets and k not in swaps:                            # taken off again: back to the stock part
            own = stock_in(slots[k]['hash'], slots[k]['zin'], w)
            if len(own) == 1 and own[0] in shop[k]:
                new[k] = own[0]
            elif own or (k, w) in odd or not fills[k]['nullable']:
                stock_back(own)
                args += ['--fit', '=' + w]
            else:
                new[k] = 'none'
    for a, b in paint.back([k for k in was['fit'] if k in paint.LABEL and k not in fits], words, stock.factory(mh) or sorted(worn)):
        args += ['--fit', a + '=' + b]
    for k, w in was['fit'].items():
        if k not in fits and k not in paint.LABEL:
            # a part for one axle and the part for both take each other's place: the stock ones of the lists without a pick go on again
            pair = next(((a, *b) for a, b in PAIRS if k in (a, *b)), (k,))
            free = [] if pair[0] in fits else [i for i in pair if i not in fits and (i != pair[0] or not any(j in fits for j in pair[1:]))]
            stock_back(x for i in free for x in stock_in(i, in_list.get(i, set()) & worn, w))
            if k not in in_list:                # a bag of unrelated parts
                stock_back(x for x in worn if spot(model, x) == spot(model, w) and (zin or x != w))
            args += ['--fit', '=' + w]
    for k, w in was_swap.items():
        if swaps.get(k) != w:
            args += ['--fit', '=' + w]
            if k not in swaps and k not in sets and k in slots:
                stock_back(stock_in(slots[k]['hash'], slots[k]['zin']))
    # the second colour is said again, or it would follow a new body colour
    return None, args, dict(req, set=new, fit={k: w for k, w in fits.items() if was['fit'].get(k) != w or k == paint.SECOND},
                            swap={k: w for k, w in swaps.items() if was_swap.get(k) != w}, _donor=words)


def build(req):
    model = str(req.get('model', ''))
    plate = str(req.get('plate', '')).upper()
    if not re.fullmatch(r'[A-Z0-9 ]{1,8}', plate):
        return {'ok': False, 'error': 'Biển số chỉ gồm A-Z, 0-9, dấu cách, tối đa 8 ký tự.'}
    plate = plate.ljust(8)
    fit = {str(k): str(v) for k, v in (req.get('fit') or {}).items()}
    spec = fit.pop(policeparts.SPEC, '') == policeparts.SPEC_WORD
    if (req.get('set') or {}).get('livery') and whole_livery(fit.get('json_livery') or '0'):
        del fit['json_livery']          # two liveries: the Mod shop's stays
    if spec and garage.J(model) not in getattr(garage, 'POLICE_SPEC', ()):
        return {'ok': False, 'error': 'Dữ liệu chi tiết không hợp lệ.'}
    r = build_parts(model, plate, dict(req, fit=fit), policeparts.LIGHTS in fit)
    if r['ok'] and model in rb.rules.VEHICLES and any(c['id'] == policeparts.SPEC for c in police_lists(model)):
        car = vs.decode(r['code'])
        if (car.get('spec') == 'police') != spec:
            car.pop('spec', None)
            r['code'] = vs.encode(dict(car, spec='police') if spec else car)
    return r


def build_parts(model, plate, req, lit):
    """build's work on the parts. lit: the light set was picked, so the livery doesn't bring its own."""
    args = [sys.executable, '-I', SCRIPT, '--engine', ENGINE, '--model', model, '--plate', plate]
    if req.get('base'):
        try:
            same, more_args, req = on_base(model, plate, req)
        except Exception as e:              # untrusted: a code of another car, or one that can't be read
            return {'ok': False, 'error': 'Không đọc được cấu hình gốc. Hãy chọn lại.', 'detail': str(e)[:200]}
        if same:
            return {'ok': True, 'code': same, 'plate': plate, 'mods': {}, 'fit': []}
        args += more_args
    fits = dict(req.get('fit') or {})
    extra_slot = {cid: {w for w, _ in opts} for cid, _, _, _, opts, _ in more_parts(model)}
    if model in rb.rules.VEHICLES:
        extra_slot.setdefault('%08x' % (garage.J('livery') & 0xffffffff), set()).update(police_kit(garage.J(model))[0])
    for slot, word in (req.get('set') or {}).items():
        cid = '%08x' % (garage.J(str(slot)) & 0xffffffff)
        if str(word).lower() in extra_slot.get(cid, ()):        # a part the Mod shop doesn't list for its slot
            fits[cid] = str(word).lower()
            continue
        if not re.fullmatch(r'[a-z0-9_]+', slot) or not re.fullmatch(r'[0-9a-fA-F]{8,16}|none', word):
            return {'ok': False, 'error': 'Dữ liệu slot không hợp lệ: %s' % slot}
        args += ['--set', '%s=%s' % (slot, word)]
    livery = str((req.get('set') or {}).get('livery', '')).lower()
    lights = light_set_for(garage.J(model), livery, req.get('_donor') or ()) if livery and not lit else None
    if lights:          # the department's own light pattern goes with its livery
        args += ['--fit', '%s=%s' % lights]
    for slot, x in (req.get('swap') or {}).items():
        w = x.get('w', '') if isinstance(x, dict) else str(x)
        if slot not in borrow.SLOTS or not re.fullmatch(r'[0-9a-fA-F]{8}', w):
            return {'ok': False, 'error': 'Dữ liệu slot không hợp lệ: %s' % slot}
        args += ['--swap', '%s=%s' % (slot, w)]
    try:
        for new, old in fit_args(model, fits, req.get('_donor')):
            args += ['--fit', '%s=%s' % (new, old)]
    except ValueError as e:
        return {'ok': False, 'error': 'Dữ liệu chi tiết không hợp lệ.', 'detail': str(e)}
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=120, cwd=HERE)
    except subprocess.TimeoutExpired:
        return {'ok': False, 'error': 'Quá thời gian chờ.'}
    out = (p.stdout or '') + (p.stderr or '')
    i = out.find('{')
    if p.returncode == 0 and i >= 0:
        try:
            d = json.loads(out[i:])
            return {'ok': True, 'code': d['code'], 'plate': d.get('plate'), 'mods': d.get('mods'), 'fit': d.get('fit')}
        except ValueError:
            pass
    msg = out.strip().splitlines()[-1] if out.strip() else 'Lỗi không rõ'
    for key, vi in FRIENDLY:
        if key in out:
            return {'ok': False, 'error': vi, 'detail': msg}
    return {'ok': False, 'error': 'Không tạo được code.', 'detail': msg}


CODE_ERRORS = {
    'share_not_code': 'Đây không phải mã xe SGV hoặc SGT.', 'share_outfit_code': 'Đây là mã trang phục, không phải mã xe.',
    'share_checksum': 'Mã bị thiếu hoặc sai ký tự. Hãy copy lại cả mã.', 'share_bad_code': 'Mã bị thiếu hoặc sai ký tự. Hãy copy lại cả mã.',
    'share_version': 'Mã này cần Save Garage bản mới hơn.', 'share_base_changed': 'Mã này tạo từ một bản Save Garage khác nên không đọc được.',
    'share_no_stock': 'Save Garage chưa có bản gốc của xe này nên không đọc được mã studio.', 'share_same_as_stock': 'Xe đang zin nên không có gì để đưa vào mã studio.',
    'share_unknown_model': 'Save Garage trên máy này chưa biết xe đó.', 'share_too_big': 'Mã quá dài.',
}


def find_codes(text):
    """[(code, car dict or None, error)] of every SGV and SGT code in a pasted text (a chat message, a list, a wrapped code). A studio code (SGT), or an
    SGV code that had to be repaired, comes back as the SGV2 code of the same car."""
    out, seen = [], set()
    text = str(text)[:400000]
    starts = [m.start() for m in re.finditer(r'(?i)(?<![A-Za-z0-9_-])(?:SGV\d{1,3}-|SGT\d{1,3}\.)', text)]
    for i, at in enumerate(starts[:60]):
        lines = text[at:starts[i + 1] if i + 1 < len(starts) else len(text)].splitlines()
        code, car, err = re.match(r'[A-Za-z0-9]+[-.][A-Za-z0-9_-]*', lines[0]).group(), None, ''
        whole = lines[0].strip() == code
        for k in range(len(lines)):
            if k:       # a code broken over several lines: one more line, as long as it can be a part of it
                part = lines[k].strip()
                if not whole or not re.fullmatch(r'[A-Za-z0-9_-]+', part):
                    break
                code += part
            try:
                car, err = studio_car(code)[0] if code[:3].upper() == 'SGT' else vs.decode(code), ''
                car, new = mended(car)
                if new or code[:3].upper() == 'SGT':
                    code = vs.encode(car)
                break
            except Exception as e:      # untrusted text: anything it trips over is a code that can't be read
                err = err or (str(e.args[0]) if e.args else '')
                if err not in ('share_checksum', 'share_bad_code'):
                    break
        if car is None:
            code = re.match(r'[A-Za-z0-9]+[-.][A-Za-z0-9_-]*', lines[0]).group()
        if code not in seen:
            seen.add(code)
            out.append((code, car, '' if car else CODE_ERRORS.get(err, CODE_ERRORS['share_checksum'])))
    return out


def read_car(car):
    """A decoded car as this page's picks: {model, plate, set, fit, swap, unknown}. unknown: parts the page can't show."""
    mh = int(car['model'], 16)
    name = garage.MODELS[mh]['name']
    data = model_slots(name)
    words = [w.lower() for w in car['words']]
    have = set(words)
    bases = stock.bases(mh)
    base = {'%08x' % (w & 0xffffffff) for w in (bases[0][2] if bases else ())}
    done, sets, fits, swap = set(base), {}, {}, {}
    for x in data['slots']:
        for o in x['options']:
            if o['w'] in have:
                done.add(o['w'])
                if o['w'] not in (base or x['stock']):
                    sets[x['slot']] = o['w']
    fits.update(paint.picks(words, stock.factory(mh)))
    done |= {w for w in words if w in paint.WHERE or w in PRINTED}
    for c in data['extra']:
        for o in c['options'] if c['id'] not in paint.LABEL else ():
            if o['w'] in have and o['w'] not in done:
                done.add(o['w'])
                if o['w'] != c['factory'] and c['id'] not in fits:
                    fits[c['id']] = o['w']
    if car.get('spec') == 'police' and any(c['id'] == policeparts.SPEC for c in data['extra']):
        fits[policeparts.SPEC] = policeparts.SPEC_WORD
    if hasattr(vs, 'other_parts'):
        for x in vs.other_parts(car)[0]:
            if x['slot'] in borrow.SLOTS and x['word'].lower() not in base:
                w = int(x['word'], 16)
                own = garage._swap_index()[1].get(w) if hasattr(garage, '_swap_index') else None
                frm = garage.MODELS.get(own, {}).get('name') or ''
                swap[x['slot']] = {'w': x['word'].lower(), 'name': part_name(x['word'].lower()) or x['word'], 'from': frm}
                sets.pop(x['slot'], None)
                done.add(x['word'].lower())
    left = [w for w in words if w not in done]
    if left and LENDER.ready():     # lent parts that Save Garage knows no car of
        for x in data['slots']:
            for w, n, frm in LENDER.stock().get(x['slot'], ()) if x['slot'] not in swap else ():
                if '%08x' % w in left:
                    swap[x['slot']] = {'w': '%08x' % w, 'name': n or '%08x' % w, 'from': frm}
                    sets.pop(x['slot'], None)
                    done.add('%08x' % w)
                    break
    return {'model': name, 'label': garage.MODELS[mh].get('label') or name, 'plate': (car.get('plate') or '').strip(),
            'set': sets, 'fit': fits, 'swap': swap, 'unknown': len([w for w in words if w not in done]), 'rest': [w for w in words if w not in done]}


def _recipes():
    """[((model hash, key), recipe)] of every ready-made build Save Garage names; [] in an older one."""
    try:
        import standout
        return list(standout.offered())
    except (ImportError, AttributeError):
        return []


def _aircraft(mh, key):
    import standout
    return standout.kind(mh, key) == 'called'


def starter(cars):
    """What a car without a plain build starts from: the game's police car, or else its first ready-made build. None: neither."""
    return next((c for c in cars if c['kind'] == 'police'), None) or next((c for c in cars if c['code'] and c['kind'] != 'called'), None)


def _ready(mh, key, r):
    """({key, name, kind, pic, code}, the car as decoded) of one of them. Raises when this Save Garage can't write it."""
    import standout
    car = {'model': '%08x' % (mh & 0xffffffff), 'preset': '%08x' % (r['saved_preset'] & 0xffffffff), 'name': ['00000000'] * 2, 'plate': 'BOB  RU ',
           'words': ['%08x' % (w & 0xffffffff) for w in r['parts']],
           'rows': [['%08x' % (it & 0xffffffff), '%08x' % (sl & 0xffffffff), bool(eq), 1] for it, sl, eq in r['children']]}
    vs.catalogue_check(car)
    code = vs.encode(car)
    label = re.sub(r'\s*\((?:mission version)[^)]*?(?:config (\d+))?\)', lambda m: ' (mission%s)' % (' ' + m.group(1) if m.group(1) else ''), r['name'])
    label = re.sub(r'\s*\(configuration (\d+)\)', r' (\1)', label)
    pic = standout.picture(mh, key)
    return {'key': '%08x' % (key & 0xffffffff), 'name': label, 'kind': standout.kind(mh, key), 'pic': '/pic/standouts/' + pic if pic else '', 'code': code}, vs.decode(code)


FAMOUS = None
DRAWN = os.path.join(HERE, 'web', 'famous')      # pictures of builds that have no photo, taken in the 3D view (<model>-<key>.webp)


def famous():
    """The page of famous cars: each ready-made build Save Garage names, of every car, by name. [{model, key, name, kind, pic, code}]"""
    global FAMOUS
    if FAMOUS is None:
        out = []
        for (mh, key), r in _recipes():
            m = garage.MODELS.get(mh)
            if not m or not m['name'] or m['name'] in NO_CODE:
                continue
            try:
                x = _ready(mh, key, r)[0]
                if not x['pic'] and os.path.isfile(os.path.join(DRAWN, '%s-%s.webp' % (m['name'], x['key']))):
                    x.update(pic='/web/famous/%s-%s.webp' % (m['name'], x['key']), drawn=True)
                if x['kind'] != 'called':       # aircraft: a code would park one in a garage, and the game may refuse such a save
                    out.append(dict(x, model=m['name']))
            except (garage.fl.FeatureError, KeyError, ValueError, TypeError):
                continue
        n = {}
        for x in out:                           # as configurations() tells two of one name apart
            k = (x['model'], x['name'])
            n[k] = n.get(k, 0) + 1
            if n[k] > 1:
                x['name'] += ' #%d' % n[k]
        # those with a photo of their own first, then the special cars, then the game's mission and plain looks
        FAMOUS = sorted(out, key=lambda x: (not x['pic'], x['kind'] not in ('standout', 'game'), x['name'].lstrip("'").lower(), x['model']))
    return FAMOUS


def famous_words(name, key):
    """{words, livery}: every part of one of them, for the 3D view, and which one is its livery ('': it wears none)."""
    x = next((x for x in famous() if x['model'] == name and x['key'] == key), None)
    if not x:
        raise ValueError('unknown build')
    car = vs.decode(x['code'])
    has = read_car(car)
    return {'words': car['words'], 'livery': has['set'].get('livery') or has['fit'].get('json_livery') or ''}


def configurations(name):
    """The ready-made builds Save Garage has of a car (standouts, the game's own looks and mission versions), as codes:
    [{key, name, kind, pic, code, plate, set, fit, swap, unknown, rest}]."""
    mh = garage.J(name)
    if mh not in garage.MODELS:
        raise ValueError('unknown model')
    out, seen = [], []
    for (h, key), r in _recipes():
        if h != mh:
            continue
        try:
            head, car = _ready(mh, key, r)
            x = read_car(car)
        except (garage.fl.FeatureError, KeyError, ValueError, TypeError):
            continue
        seen.append({'%08x' % (w & 0xffffffff) for w in r['parts']})
        out.append({**head, **{k: x[k] for k in ('set', 'fit', 'swap', 'unknown', 'rest')}})
    for i, (label, kind, livery, _, spec, code) in enumerate(data.ALL['police'].get(name) or ()):
        try:
            car = vs.decode(code)
            vs.catalogue_check(car)
            x = read_car(car)
        except (garage.fl.FeatureError, KeyError, ValueError, TypeError):       # an older Save Garage
            continue
        n = police_kit(mh)[0].get(livery, ('',))[0]
        label = label.split(', ')[-1] if kind == 'livery' else label + (' · ' + n if n else '')
        seen.append(set(car['words']))
        out.append({'key': 'p%d' % i, 'name': label, 'kind': 'police' if kind == 'config' else 'department', 'spec': bool(spec), **{'pic': '', **policepics.of(name, police_kit(mh)[0].get(livery, ('', ()))[1])}, 'code': code,
                    **{k: x[k] for k in ('set', 'fit', 'swap', 'unknown', 'rest')}})
    for i, (label, code) in enumerate(data.LOOKS.get(name) or ()):
        try:
            car = vs.decode(code)
            vs.catalogue_check(car)
            x = read_car(car)
        except (garage.fl.FeatureError, KeyError, ValueError, TypeError):       # an older Save Garage
            continue
        seen.append(set(car['words']))
        out.append({'key': 'c%d' % i, 'name': label, 'kind': 'community', 'spec': car.get('spec') == 'police', 'pic': '', 'code': code,
                    **{k: x[k] for k in ('set', 'fit', 'swap', 'unknown', 'rest')}})
    cars = model_slots(name)
    for i, x in enumerate(cars['standouts']):   # builds known from the game's data only, without all of their parts
        ws = set(x['set'].values()) | set(x['fit'].values())
        if ws and not any(len(ws & s) >= 0.8 * len(ws) for s in seen):
            out.append({'key': 'd%d' % i, 'name': x['label'], 'kind': 'data', 'pic': '', 'code': '', 'set': x['set'], 'fit': x['fit'], 'swap': {}, 'unknown': 0, 'rest': []})
    for i, x in enumerate(carfacts.factory_builds(name, cars['slots'], cars['extra'])):
        ws = set(x['set'].values()) | set(x['fit'].values())
        if not any(ws <= s for s in seen):
            out.append({'key': 'f%d' % i, 'name': 'Factory build', 'kind': 'factory', 'n': x['n'], 'pic': '', 'code': '', 'set': x['set'], 'fit': x['fit'], 'swap': {}, 'unknown': 0, 'rest': []})
    totals = {}
    for x in out:
        totals[x['name']] = totals.get(x['name'], 0) + 1
        if totals[x['name']] > 1:
            x['name'] += ' #%d' % totals[x['name']]
    return out


def import_req(req):
    items = []
    for code, car, err in find_codes(req.get('text', '')):
        if car is None:
            items.append({'ok': False, 'code': code[:40], 'error': err})
            continue
        try:
            with LOCK:
                items.append(dict(read_car(car), ok=True, code=code))
        except (KeyError, ValueError, TypeError):
            items.append({'ok': False, 'code': code[:40], 'error': CODE_ERRORS['share_unknown_model']})
    return {'ok': bool(items), 'items': items, 'error': '' if items else CODE_ERRORS['share_not_code']}


def learn_req(req):
    """{'add': code, 'style', 'kind', 'note'} | {'remove': id} | {}: teaches a car, forgets one. -> {ok, items}"""
    try:
        if req.get('add'):
            got = [car for _, car, _ in find_codes(req['add']) if car]
            if not got:
                return {'ok': False, 'error': CODE_ERRORS['share_not_code']}
            for one in got:
                with LOCK:
                    car = read_car(one)
                    lists = model_slots(car['model'])
                x = learn.example(car, lists['slots'], lists['extra'])
                style, kind = str(req.get('style') or ''), str(req.get('kind') or '')
                if style not in rb.STYLES:
                    style, kind = learn.guess(x)
                learn.add(dict(x, style=style, kind=kind if kind in rb.variants.KINDS[style] else ''))
        if req.get('remove'):
            learn.remove(str(req['remove']))
    except (OSError, ValueError, KeyError) as e:
        return {'ok': False, 'error': str(e)}
    label = lambda m: (data.ALL['vehicles'].get(m) or {}).get('label') or m
    pub = lambda x, mine: {'id': x.get('id') if mine else '', 'model': x['model'], 'label': label(x['model']), 'style': x['style'], 'kind': x.get('kind') or ''}
    return {'ok': True, 'added': len(got) if req.get('add') else 0, 'items': [pub(x, True) for x in learn.own()]}


def new_seed(style, avoid=()):
    """A seed whose kind of build is not one of those just made, so that asking again gives another idea."""
    for _ in range(60):
        seed = random.randint(100000, 999999)
        if rb.kind_of(style, seed) not in avoid:
            break
    return seed


def random_car(name, req, seed):
    """One random build: random_builder's answer, plus 'base' when it is made on a ready-made car."""
    with LOCK:
        cars = model_slots(name)
    r = rb.randomize_build(
        name, cars['slots'], cars['extra'],
        style=str(req.get('style', 'street')),
        mode=str(req.get('mode', 'full')),
        theme=str(req.get('theme', 'auto')),
        seed=seed,
        mix_style=str(req.get('mix_style', 'none')),
        borrow=str(req.get('borrow', 'none')), lender=LENDER, keep=[str(x) for x in req.get('keep') or []][:400],
        have={str(k): str(v) for k, v in (req.get('have') or {}).items()},
        kind=str(req.get('kind') or ''),
        examples=[x for x in learn.every() if not x.get('kind') or x['kind'] != req.get('avoid')] if req.get('learn') else (),
    )
    if r['style'] == 'police' and r['mix_style'] == 'none':
        r = police_look(name, r, cars)
    if not r.get('base') and stock.bases(garage.J(name)):       # a part the car has anyway is no pick; the paint is said whole (a second colour would follow the body)
        on = {x['slot']: x['zin'] for x in cars['slots']}
        r = dict(r, set={k: w for k, w in r['set'].items() if w not in on.get(k, ())})
        on = {c['id']: c['factory'] for c in cars['extra'] if c['id'] not in paint.LABEL}
        r['fit'] = {k: w for k, w in r['fit'].items() if on.get(k) != w}
    if not r.get('base') and not stock.bases(garage.J(name)):
        with LOCK:              # Save Garage has no plain build of this car: a ready-made one is what the parts go on
            c = starter(configurations(name))
        if c:
            r = dict(r, set={**c['set'], **r['set']}, fit={**c['fit'], **r['fit']}, swap={**c['swap'], **r['swap']}, base=base_of(c))
    return r


def base_of(c):
    return {'whole': True, 'label': c['name'], **{k: c[k] for k in ('key', 'code', 'unknown', 'rest')}}


FASTER = re.compile(r'engine|turbo|transmission|gearbox|brake|exhaust$|clutch|air filter|intake', re.I)


UNMARKED = re.compile('unmarked|undercover', re.I)


def police_look(name, r, cars):
    """A police build of a car the game has as a police car: one of those cars with its light bar, siren and livery, instead
    of parts put together. Patrol: as it is. Pursuit: with the random build's engine, gearbox and brakes. Undercover: every
    other build is an unmarked car a player made, where there is one. Half of the marked ones are players' cars too."""
    if name not in data.ALL['police'] and name not in data.LOOKS:
        return r
    with LOCK:
        looks = [c for c in configurations(name) if c['kind'] in ('police', 'department', 'community')]
    hidden = r['kind'] == 'undercover'
    theirs = [c for c in looks if c['kind'] == 'community' and bool(UNMARKED.search(c['name'])) == hidden]
    games = [] if hidden else [c for c in looks if c['kind'] != 'community']
    rng = random.Random('look/%s' % r['seed'])
    looks = theirs if theirs and (rng.random() < 0.5 or not games and not hidden) else games
    if not looks:
        return r
    c = rng.choice(looks)
    out = dict(r, set=dict(c['set']), fit=dict(c['fit']), swap=dict(c['swap']), look=c['name'],
               base=base_of(c))
    if r['kind'] == 'pursuit' and not c['spec']:        # the police spec takes no mods in the game
        quick = {s['slot'] for s in cars['slots'] if s['ui_group'] == 'performance' and FASTER.search(s['slot'] + ' ' + s['label'])}
        out['set'].update({k: v for k, v in r['set'].items() if k in quick})
    return out


def randomize_req(req):
    name, seed = str(req.get('model', '')), req.get('seed')
    if seed in (None, '') and str(req.get('style')) in rb.STYLES:
        seed = new_seed(req['style'], (str(req.get('avoid') or ''),))
    try:
        return random_car(name, req, seed)
    except ValueError:
        return {'ok': False, 'error': 'Không tìm thấy xe: %s' % name}


def suggest_req(req):
    """Parts of other cars that would suit the build the page shows: [{slot, w, name, from, why, off, sure}], at most three
    per slot, best first. sure False: no 3D files to measure it with, so it may sit wrong."""
    name, style, kind = (str(req.get(k) or '') for k in ('model', 'style', 'kind'))
    if name not in rb.rules.VEHICLES or style not in rb.STYLES:
        return {'items': []}
    ruled = style + ':' + kind if kind in rb.variants.KINDS[style] else style
    prof, wants, on = rb.rules.profile(name), borrow.wishes(ruled), {str(k): str(v) for k, v in (req.get('on') or {}).items()}
    out = []
    with LOCK:
        if not LENDER.ready() or not prof['road']:
            return {'items': []}
        slots = {s['slot']: s for s in model_slots(name)['slots']}
        for slot, names in wants.items():
            s = slots.get(slot)
            if not s or any(x != slot and borrow.clears(slot, x) for x in on):
                continue
            mine = [r for r in (rb.rules.rank(o['name'], names) for o in s['options']) if r is not None]
            got, seen = [], set()
            for o in LENDER.offers(name, slot):
                r = rb.rules.rank(o['name'], names)
                if r is None or not rb._is_globally_safe(o) or not LENDER.suits(name, slot, o['from']):
                    continue
                if rb.rules.score(ruled, prof, s['label'], 'body', o['name']) is None:
                    continue
                if o['near'] or LENDER.off(name, slot, int(o['w'], 16), o['from']) is None:
                    got.append((not o['near'], r, -o['like'], o))
            for unsure, r, _, o in sorted(got, key=lambda x: x[:3]):
                if o['name'] in seen or len(seen) == 3:
                    continue
                seen.add(o['name'])
                out.append({'slot': slot, 'w': o['w'], 'name': o['name'], 'from': o['from'], 'sure': not unsure,
                            'why': 'gap' if not mine else 'better' if r < min(mine) else 'variety'})
    order = {'gap': 0, 'better': 1, 'variety': 2}
    out.sort(key=lambda x: (not x['sure'], order[x['why']]))
    return {'items': out[:24]}


def batch_req(req):
    global MODELS_CACHE
    with LOCK:
        if MODELS_CACHE is None:
            MODELS_CACHE = models()
        all_ok = [m for m in MODELS_CACHE if m['buildable'] or m['looks']]

    target_model = str(req.get('model', '') or '').strip()
    target_class = str(req.get('car_class', '') or '').strip()
    style = str(req.get('style', 'street'))
    mix_style = str(req.get('mix_style', 'none'))
    mode = str(req.get('mode', 'full'))
    theme = str(req.get('theme', 'auto'))
    try:
        count = max(1, min(15, int(req.get('count', 3))))
    except (TypeError, ValueError):
        count = 3

    if target_model:
        pool = [m for m in all_ok if m['model'] == target_model]
    elif target_class and target_class != 'ALL':
        pool = [m for m in all_ok if m['class'] == target_class]
    else:
        pool = [m for m in all_ok if rb.rules.profile(m['model'])['road']]
        if style in rb.STYLES:      # no car chosen: use cars this style is really built on
            pool = [m for m in pool if rb.rules.suits(style, rb.rules.profile(m['model'])) == 2] or pool
        if style == 'police':       # the real ones
            pool = [m for m in all_ok if m['police']] or pool

    if not pool:
        return {'ok': False, 'error': 'Không có xe hợp lệ để tạo hàng loạt.'}

    seed_in = req.get('seed')
    try:
        base_seed = int(seed_in) if seed_in not in (None, '') else random.randint(100000, 999999)
    except ValueError:
        base_seed = rb.text_seed(seed_in)

    master_rng = random.Random(base_seed)
    items, used = [], set()
    order = []
    for i in range(count):
        if not order:           # no car twice before every other had its turn
            order = master_rng.sample(pool, len(pool))
        m = order.pop()
        b_seed = base_seed + i * 7919
        while style in rb.STYLES and len(used) < len(rb.variants.KINDS[style]) and rb.kind_of(style, b_seed) in used:
            b_seed += 1             # every kind of the style once before any comes again
        used.add(rb.kind_of(style, b_seed))
        if style in rb.STYLES and len(used) == len(rb.variants.KINDS[style]):
            used.clear()
        cfg = random_car(m['model'], {'style': style, 'mode': mode, 'theme': theme, 'mix_style': mix_style, 'borrow': req.get('borrow', 'none'), 'learn': req.get('learn')}, b_seed)
        res = build({'model': m['model'], 'plate': cfg['plate'], 'set': cfg['set'], 'fit': cfg['fit'], 'swap': cfg['swap'],
                     **({'base': cfg['base']['code']} if cfg.get('base') else {})})
        items.append({
            'index': i + 1,
            'model': m['model'],
            'label': m['label'],
            'class': m['class'],
            'plate': cfg['plate'],
            'style': cfg['style'],
            'kind': cfg['kind'],
            'like': cfg['like'],
            'look': cfg.get('look') or '',
            'base': cfg.get('base'),
            'theme': cfg['theme'],
            **{k: cfg.get(k) for k in ('harmony', 'colour', 'suits')},      # what the page says about its colours
            'mode': cfg['mode'],
            'seed': cfg['seed'],
            'summary': cfg['summary'],
            'mix_style': cfg['mix_style'],
            'set_count': len(cfg['set']),
            'fit_count': len(cfg['fit']),
            'set': cfg['set'],
            'fit': cfg['fit'],
            'swap': cfg['swap'],
            'ok': bool(res.get('ok')),
            'code': res.get('code') or '',
            'error': res.get('error') or '',
        })
    return {'ok': True, 'seed': base_seed, 'items': items}


def model_hash(name):
    return '%08x' % (garage.J(name) & 0xffffffff)


def kind_3d(name):
    """Which 3D files a car has here: 'mm-hq', 'sixng', 'glb', 'kept' (Save Garage's own, kept.py) or 'none'."""
    kind = ASSETS_3D.model_source_type(name)
    return 'kept' if kind == 'none' and (KEPT.way(model_hash(name)) or OWN.car(model_hash(name))) else kind


def keep_3d(h=None):
    """Copies the 3D models Save Garage has kept into SAVECAR_builder's own folder: one car, or all that can be shown."""
    try:
        OWN.keep(h) if h else OWN.keep_all({model_hash(m['name']) for m in garage.MODELS.values() if ASSETS_3D.has_model_3d(m['name'])})
    except OSError as e:
        print('[3D] %s' % e, file=sys.stderr)


def models_now():
    """The car list, with 3D as it is now: Save Garage may have kept a model since. in_sg: it has the model, not opened yet."""
    global MODELS_CACHE
    with LOCK:
        if MODELS_CACHE is None:
            MODELS_CACHE = models()
        cars = MODELS_CACHE
    out = []
    for m in cars:
        if not m['has_3d']:
            h = model_hash(m['model'])
            m = dict(m, has_3d=KEPT.way(h) is not None or OWN.has(h), hash=h, in_sg=h in KEPT.cars())
        out.append(dict(m, crash=True) if m['model'] in rb.CRASH_WARN_MODELS else m)
    return out


def status_3d():
    return dict(ASSETS_3D.status(), hq_viewer=sg_ui.hq_viewer(UI_DIR))


def sources_changed(res):
    """The answer to a change of the 3D sources; what was worked out from the old ones is forgotten."""
    global MODELS_CACHE
    LENDER.files_changed()
    threading.Thread(target=keep_3d, daemon=True).start()
    with LOCK:
        MODELS_CACHE = None
    return dict(res, status=status_3d())


class H(BaseHTTPRequestHandler):
    def local(self):
        """Only this computer's own page is answered: not another site's script, nor a name that points here."""
        names = ('127.0.0.1', 'localhost')
        if (urlparse('//' + (self.headers.get('Host') or '')).hostname or '') not in names:
            return False
        origin = self.headers.get('Origin')
        return origin is None or origin in ['http://%s:%d' % (n, self.server.server_address[1]) for n in names]

    def send_file(self, path):
        with open(path, 'rb') as f:
            return self.send(200, f.read(), 'text/javascript; charset=utf-8', cache='no-cache')

    def send_asset(self, name):
        tag = ASSETS_3D.etag(name)
        if tag and self.headers.get('If-None-Match') == tag:
            self.send_response(304)
            self.send_header('ETag', tag)
            self.end_headers()
            return
        data, ctype = ASSETS_3D.read_bytes(name)
        if data is None:
            return self.send(404, {'error': 'asset not found'})
        self.send(200, data, ctype, cache='no-cache', etag=tag)

    def log_message(self, *a):
        pass

    def send(self, code, body, ctype='application/json; charset=utf-8', cache='no-store', etag=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        if isinstance(body, str):
            body = body.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', cache)
        self.send_header('X-Frame-Options', 'SAMEORIGIN')               # no other site can lay its own page over this one
        self.send_header('Content-Security-Policy', "frame-ancestors 'self'")
        if etag:
            self.send_header('ETag', etag)
        self.end_headers()
        self.wfile.write(body)

    def answer(self, act):
        """Every request ends with an answer: without one the page says that the tool was closed."""
        try:
            return act() if self.local() else self.send(403, {'error': 'forbidden'})
        except ConnectionError:                 # the page was closed or did not wait
            self.close_connection = True
        except Exception as e:
            traceback.print_exc()
            self.send(500, {'ok': False, 'error': '%s: %s' % (type(e).__name__, str(e)[:200])})

    def do_GET(self):
        self.answer(self.get)

    def do_POST(self):
        self.answer(self.post)

    def get(self):
        u = urlparse(self.path)
        if u.path in GETS:
            try:
                body = GETS[u.path]({k: v[0] for k, v in parse_qs(u.query).items()})
            except NotFound as e:
                return self.send(404, {'error': str(e) or 'not found'})
            return self.send(200, body)
        if not self.get_file(u.path):
            self.send(404, {'error': 'not found'})

    def get_file(self, path):
        """The page, its scripts, pictures and 3D files. -> False: there is no such file"""
        if path in ('/', '/index.html'):
            with open(os.path.join(HERE, 'index.html'), encoding='utf-8') as f:
                self.send(200, f.read().replace('{{VERSION}}', VERSION), 'text/html; charset=utf-8')
        elif path in WEB_FILES:
            self.send_file(os.path.join(HERE, 'web', WEB_FILES[path]))
        elif path.startswith('/pic/') and path.endswith('.webp'):
            return self.send_found(sg_ui.find(UI_DIR, unquote(path[5:-5])), 'image/webp', 'max-age=86400')
        elif path.startswith('/sg/'):
            p = sg_ui.file(UI_DIR, unquote(path[4:]))
            if p and os.path.basename(p) == 'viewer3d.js':
                try:
                    self.send(200, sg_ui.viewer(p)[0].encode('utf-8'), 'text/javascript; charset=utf-8', cache='no-cache')
                    return True
                except (FileNotFoundError, PermissionError, UnicodeError):
                    pass
            return self.send_found(p, 'text/javascript; charset=utf-8')
        elif path.startswith(('/mm-hq/', '/3d/')):          # Save Garage's viewer asks for its files under mm-hq/
            self.send_asset(unquote(path.split('/', 2)[2]))
        elif re.fullmatch(r'/web/backdrops/[a-z]+(\.glb|\.json|_lm\.webp)', path):          # the rooms behind a car
            p = os.path.join(HERE, 'web', 'backdrops', path[15:])
            return self.send_found(os.path.isfile(p) and p, {'b': 'model/gltf-binary', 'n': 'application/json', 'p': 'image/webp'}[p[-1]])
        elif re.fullmatch(r'/web/materials/[a-z]+(_c)?\.webp', path):          # scans for web/matlook.js
            p = os.path.join(HERE, 'web', 'materials', path[15:])
            return self.send_found(os.path.isfile(p) and p, 'image/webp', 'max-age=86400')
        elif re.fullmatch(r'/web/famous/[a-z0-9_]+-[0-9a-f]{8}\.webp', path):
            p = os.path.join(HERE, 'web', 'famous', path[12:])
            return self.send_found(os.path.isfile(p) and p, 'image/webp', 'max-age=86400')
        elif path.startswith('/3dkept/'):
            return self.send_found(KEPT.file(unquote(path[8:])), 'model/gltf-binary')
        elif path.startswith('/3down/'):
            return self.send_found(OWN.file(*(unquote(path[7:]).split('/', 1) + [''])[:2]), 'model/gltf-binary')
        else:
            return False
        return True

    def send_found(self, path, ctype, cache='no-cache'):
        if not path:
            return False
        with open(path, 'rb') as f:
            body = f.read()
        self.send(200, body, ctype, cache=cache)
        return True

    def post(self):
        act = POSTS.get(urlparse(self.path).path)
        if not act:
            return self.send(404, {'error': 'not found'})
        try:
            size = int(self.headers.get('Content-Length') or 0)
            if not 0 <= size <= MAX_POST:
                raise ValueError
            req = json.loads(self.rfile.read(size) or b'{}')
            if not isinstance(req, dict):
                raise ValueError
        except (ValueError, RecursionError):
            self.close_connection = True
            return self.send(400, {'ok': False, 'error': 'bad request'})
        self.send(200, act(req))


# ---------- GET: address -> what it answers. Each takes the query as {name: value}. Nothing is sent while LOCK is held ----------

class NotFound(Exception):
    pass


MAX_POST = 100 * 1024 * 1024


def asks(lock=False):
    """The answer as JSON text. lock: worked out and written down under LOCK, as another request may change what it holds."""
    def wrap(f):
        def run(q):
            if not lock:
                return json.dumps(f(q), ensure_ascii=False)
            with LOCK:
                return json.dumps(f(q), ensure_ascii=False)
        return run
    return wrap


def get_saved(q):
    try:
        with saves.LOCK:
            return dict(saves.read(), ok=True)
    except (saves.SaveError, OSError) as e:
        return {'ok': False, 'items': [], 'favs': [], 'error': str(e)}


def get_meta(q):
    name = q.get('m', '')
    if not q.get('brief'):
        return ASSETS_3D.model_meta(name)
    kind = kind_3d(name)                        # only which kind of 3D files this car has
    return {'model': name, 'has_glb': kind != 'none', 'format': kind}


def get_kept(q):
    h = model_hash(q.get('m', ''))
    car, base = KEPT.car(h), '/3dkept/'
    if car:
        threading.Thread(target=keep_3d, args=(h,), daemon=True).start()
    else:
        car, base = OWN.car(h), '/3down/%s/' % h
    if not car:
        raise NotFound
    return dict(car, base=base)


def get_presets(q):
    return {'styles': [{'id': k, 'label': v['label'], 'desc': v['desc'], 'kinds': [{'id': x, 'label': y['name']} for x, y in rb.variants.KINDS[k].items()]}
                       for k, v in rb.STYLES.items()],
            'themes': [{'id': k, 'label': v['label']} for k, v in rb.THEMES.items()]}


def get_borrow(q):
    """on: how far off the lent parts on the car are ('word:car,...'). slot: what other cars lend for it. from: what one car
    lends. None of them: the cars that lend something."""
    name = q.get('m', '')
    if name not in rb.rules.VEHICLES:
        raise NotFound('unknown model')
    fine = lambda os: [o for o in os if rb._is_globally_safe(o)]
    if q.get('on'):
        got = {}
        for x in q['on'].split(',')[:40]:
            w, _, frm = x.partition(':')
            f = fits.of(name, int(w, 16), frm) if re.fullmatch('[0-9a-f]{8}', w) else None
            if f:
                got[x] = f
        return {'fits': got}
    if q.get('slot'):                           # the ones that sit best first
        return {'items': sorted(fine(LENDER.offers(name, q['slot'], True)), key=lambda o: (not o['sure'], o.get('hid', False), o.get('cm', 101)))[:400]}
    if q.get('from'):
        return {'slots': {k: v for k, v in ((k, fine(v)) for k, v in LENDER.from_car(name, q['from']).items()) if v}}
    return {'cars': LENDER.lenders(name) if LENDER.ready() else []}


def of_model(f):
    def run(q):
        try:
            return f(q.get('m', ''))
        except ValueError:
            raise NotFound('unknown model') from None
    return run


def get_facts(q):
    name = q.get('m', '')
    return {'facts': carfacts.ALL['cars'].get(name), 'seen': carfacts.ALL['seen'].get(name) or []}


def get_famous_parts(q):
    try:
        return famous_words(q.get('m', ''), q.get('key', ''))
    except ValueError:
        raise NotFound('unknown build') from None


GETS = {
    '/api/saved': asks()(get_saved), '/api/presets': asks()(get_presets), '/api/facts': asks()(get_facts), '/api/kits': asks()(lambda q: carfacts.ALL['kits']),
    '/api/models': asks()(lambda q: models_now()), '/api/model': asks(lock=True)(of_model(model_slots)), '/api/configs': asks(lock=True)(of_model(configurations)),
    '/api/famous': asks(lock=True)(lambda q: famous()), '/api/famous/parts': asks(lock=True)(get_famous_parts),
    '/api/borrow': asks(lock=True)(get_borrow), '/api/bumpers': asks()(lambda q: search_bumpers(q=q.get('q', ''), side=q.get('side', 'all'), model=q.get('m', ''))),
    '/api/3d/status': asks()(lambda q: status_3d()), '/api/3d/index': asks()(lambda q: ASSETS_3D.hq_index()),
    '/api/3d/meta': asks()(get_meta), '/api/3d/kept': asks()(get_kept),
}


def change_saved(req):
    try:
        return dict(saves.change(req if isinstance(req, dict) else {}), ok=True)
    except (saves.SaveError, OSError, ValueError) as e:
        return {'ok': False, 'error': str(e)}


def pick_sources(req):
    picked = assets3d.pick_native_paths(str(req.get('kind') or 'zip'))
    return sources_changed(ASSETS_3D.add_sources(picked)) if picked else {'ok': False, 'cancelled': True, 'status': status_3d()}


CHECK = {'run': False, 'at': 0, 'of': 0, 'text': '', 'sum': None, 'error': ''}


def fit_check(req):
    """Starts the check of borrowed parts over the 3D files here; asked again, says how far it is."""
    if req.get('start') and not CHECK['run']:
        CHECK.update(run=True, at=0, of=0, text='', sum=None, error='')

        def work():
            try:
                tell = lambda i, n: CHECK.update(at=i, of=n)
                label = lambda m: (data.ALL['vehicles'].get(m) or {}).get('label') or m
                # its own Lender, so that the page stays usable meanwhile
                CHECK['text'], CHECK['sum'] = borrow.Lender(garage, part_name, LENDER.read_glb).check(label, tell)
                CHECK['text'] = 'SAVECAR_builder %s, borrowed parts check\n%s' % (VERSION, CHECK['text'])
            except Exception as e:      # the user's own files: whatever is odd in them goes to the page
                CHECK['error'] = '%s: %s' % (type(e).__name__, str(e)[:200])
            CHECK['run'] = False
        threading.Thread(target=work, daemon=True).start()
    return dict(CHECK, text='' if CHECK['run'] else CHECK['text'])


POSTS = {
    '/api/build': build, '/api/import': import_req, '/api/studio': studio_req, '/api/learn': learn_req, '/api/saved': change_saved, '/api/randomize': randomize_req, '/api/batch': batch_req,
    '/api/suggest': suggest_req, '/api/fitcheck': fit_check, '/api/3d/pick': pick_sources,
    '/api/3d/import': lambda req: sources_changed(ASSETS_3D.add_sources(req.get('paths') or [])),
    '/api/3d/remove': lambda req: sources_changed(ASSETS_3D.remove_source(str(req.get('path') or ''))),
    '/api/3d/rescan': lambda req: dict(sources_changed(ASSETS_3D.rescan_auto_sources()), kept=KEPT.report()),
    '/api/3d/keepon': lambda req: {'changed': KEPT.turn_on(), 'kept': KEPT.report()},
}


def free_port(start=8765):
    for p in range(start, start + 50):
        with socket.socket() as s:
            try:
                s.bind(('127.0.0.1', p))
                return p
            except OSError:
                continue
    return 0


def main():
    port = free_port()
    srv = ThreadingHTTPServer(('127.0.0.1', port), H)
    url = 'http://127.0.0.1:%d/' % srv.server_address[1]
    saves.move_in()
    st = status_3d()
    print('SAVECAR_builder v%s is running: %s' % (VERSION, url))
    print('3D Assets: %d .glb | %d .json (%d sources)' % (st['total_glb'], st['total_json'], len(st['sources'])))
    if not st['hq_viewer']:
        print('Note: this Save Garage has no HQ car viewer (1.59.0 or later has it), so 3D uses the old one.')
        print('Luu y: ban Save Garage nay chua co bo ve xe HQ (can 1.59.0 tro len), 3D se dung ban cu.')
    print('Copyright (C) 2026 Barryhuynh03, GPL-3.0: https://github.com/Barryhuynh03/SAVECAR_Builder')
    print('Keep this window open while you use the tool. Close it to stop.')
    print('Giu cua so nay mo khi dung. Dong cua so de tat.')
    threading.Thread(target=keep_3d, daemon=True).start()
    if '--no-browser' not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
