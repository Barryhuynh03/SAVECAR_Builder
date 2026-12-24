# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Cars other people made that the owner likes, used as examples by random builds.

An example holds what can be read off a car: its stance in numbers and the names of its parts. Never its code, its plate or
who made it. They are in learned.json, in the user's own folder. What players share is counted together in taste.json (taste.py).
A random build takes one example of its style in some of its tries and leans towards it; style_rules.py still says no.
"""
import json
import os
import random
import re
import sys
import threading
import uuid

import files
import kinds
import saves
import style_rules as rules

LOCK = threading.Lock()
MOST = 500
# stance lists: id -> (what it sets, sign or both axles)
AXLES = {'22102152': ('camber', 'fr'), 'f75a745a': ('camber', 'f'), '96c92330': ('camber', 'r'),
         '2709d15c': ('spacing', 'fr'), '45331854': ('spacing', 'f'), '7c20a488': ('spacing', 'r'),
         'aff34718': ('tyre_width', 'fr'), '5b3d6626': ('tyre_width', 'f'), '3e67c803': ('tyre_width', 'r'),
         'e6de018f': ('ride', 'fr'), '5dabd1fe': ('ride', 'f'), 'd2ba6a19': ('ride', 'r')}
AERO = ('spoiler', 'splitter', 'diffuser', 'canard', 'skirt')
NOT_TASTE = re.compile(r'plate|wear|dirt|livery|sticker|engine upgrade|transmission|boost|sizing|rim_size', re.I)


def plain(name):
    return re.sub(r'\s*\(Mẫu #?\d+\)$', '', name or '').strip()


def rim_family(name):
    """'TORQ Super Fives' -> 'torq': rims of one maker look alike. A first word that says nothing takes the next one too."""
    w = plain(name).lower().split()
    return ' '.join(w[:1] if w and w[0] in ('torq', 'k.g', 'dinka', 'endo') else w[:2])


def _number(name):
    m = re.search(r'[-+]?\d+(?:\.\d+)?', name)
    return float(m.group()) if m else None


def example(car, slots, extra):
    """What is worth learning of a car as read_car gives it, with its lists."""
    stance, like, had = {}, {}, set()
    for bag, lists, key in ((car['set'], slots, 'slot'), (car['fit'], extra, 'id')):
        for x in lists:
            k = x[key]
            o = next((o for o in x['options'] if o['w'] == bag.get(k)), None)
            if not o:
                continue
            had.add(k)
            if k in AXLES:
                what, axles = AXLES[k]
                v = _number(o['name'])
                for a in axles if v is not None else '':
                    if len(axles) == 1 or what + '_' + a not in stance:     # one axle's own part says more than both together
                        stance[what + '_' + a] = v
            elif k == 'wheel_rim_size':
                if 'sizing' in o['name'].lower():
                    stance['rim'] = int(_number(o['name']))
            elif k == '4c41a65e':
                stance['steer'] = _number(o['name'])
            elif not k.startswith('json_') and not NOT_TASTE.search(k + ' ' + x['label']):
                like[k if key == 'slot' else x['label'].lower()] = plain(o['name'])
    for slot, v in car['swap'].items():
        had.add(slot)
        like[slot] = plain(v['name'])
    ids = {s['slot'] for s in slots}
    bare = [a for a in AERO if any(a in i for i in ids) and not any(a in i for i in had)]
    return {'model': car['model'], 'stance': stance, 'like': like, 'bare': bare}


def guess(x):
    """(style, kind) an example most likely is, from its stance and rims. The owner's word wins over this."""
    s, rim, prof = x['stance'], x['like'].get('rims', '').lower(), rules.profile(x['model'])
    ride = min(s.get('ride_f', 0), s.get('ride_r', 0))
    camber = max(s.get('camber_f', 0), s.get('camber_r', 0))
    tyres = ' '.join(v for k, v in x['like'].items() if 'tyre' in k).lower()
    if s.get('steer') or ('drift' in rim and camber):
        return 'drift', ''
    if max(s.get('ride_f', 0), s.get('ride_r', 0)) >= 0.04:
        return ('donk', '') if 'donk' in rim or s.get('rim', 0) >= 23 else ('offroad', '')
    if 'off-road' in rim or 'off-road' in tyres:
        return 'offroad', ''
    if 'laced up' in rim or 'davis' in rim:
        return 'lowrider', ''
    if 'drag' in rim or 'drag' in tyres:
        return 'drag', ''
    if camber >= 0.06 or ride <= -0.09:
        return ('luxury', 'vip') if s.get('rim', 0) >= 23 else ('showcar', 'stance')
    if any(k in x['like'].get('spoiler', '').lower() for k in ('race wing', 'gt wing', 'track')):
        return 'track', ''
    if prof['year'] and prof['year'] < 1990:
        return 'retro', ''
    return 'street', ''


def _fine(x):
    return (isinstance(x, dict) and x.get('style') in kinds.KINDS and isinstance(x.get('model'), str) and re.fullmatch(r'\w{1,60}', x['model']) is not None
            and isinstance(x.get('like'), dict) and all(isinstance(v, str) for v in x['like'].values())
            and isinstance(x.get('stance'), dict) and all(isinstance(v, (int, float)) for v in x['stance'].values())
            and isinstance(x.get('bare'), list) and (not x.get('kind') or x['kind'] in kinds.KINDS[x['style']]))


def path():
    return os.path.join(saves.folder(), 'learned.json')


def _all():
    """All that is in the file, also what this version has no use for, so that a change never drops it. A damaged file is put
    aside and the copy before the last change is used; one that can't be read now raises OSError, and nothing is written."""
    for p in (path(), path() + '.bak'):
        try:
            d = files.read_json(p, list)
        except ValueError:
            files.put_aside(p)
            continue
        if d is not None:
            return d
    return []


def own():
    try:
        return [x for x in _all() if _fine(x)]
    except OSError as e:
        print('learned.json: %s' % e, file=sys.stderr)
        return []


def every():
    return own()


def _write(xs):
    os.makedirs(saves.folder(), exist_ok=True)
    if os.path.exists(path()):
        with open(path(), 'rb') as f:
            files.write_whole(path() + '.bak', f.read())
    files.write_whole(path(), json.dumps(xs, ensure_ascii=False))


def same(a, b):
    return all(a.get(k) == b.get(k) for k in ('model', 'stance', 'like'))


def add(x):
    """Learns an example; the same car again only changes its style."""
    if not _fine(x):
        raise ValueError('bad example')
    with LOCK:
        xs = [o for o in _all() if not (isinstance(o, dict) and same(o, x))]
        x = dict(x, id=uuid.uuid4().hex)
        _write(([x] + xs)[:MOST])
    return x


def remove(i):
    with LOCK:
        _write([x for x in _all() if not (isinstance(x, dict) and x.get('id') == i)])


def choose(examples, style, kind, prof, seed):
    """(example, its liked names) for this build, or (None, {}). The more examples a style has the more often one leads, at
    most in two of three builds, so that a style never becomes one car. An example of the same class of car comes first."""
    rng = random.Random('like/%s/%s' % (style, seed))
    xs = [x for x in examples if x['style'] == style and (not kind or not x.get('kind') or x['kind'] == kind)]
    if not xs or rng.random() >= min(0.67, (len(xs) + 1) / (len(xs) + 3)):
        return None, {}
    x = rng.choices(xs, [3 if rules.profile(x['model'])['class'] == prof['class'] else 1 for x in xs])[0]
    like = {k: v for k, v in x['like'].items() if rng.random() < 0.75}
    if rng.random() < 0.4:
        x = dict(x, bare=[])
    return x, like


def stance(x):
    """The example's stance as changes to a style's numbers (random_builder.STYLES)."""
    out, near = {}, {'camber': 0.0, 'ride': 0.01, 'spacing': 0.01, 'tyre_width': 0.01}
    for what, d in near.items():
        for a in 'fr':
            v = x['stance'].get('%s_%s' % (what, a))
            if v is not None:
                v = max(-0.12, min(0.12, v))
                out['%s_%s' % (what, a)] = (round(v - d, 3), round(v + d, 3))
            elif what in ('ride', 'camber') and '%s_%s' % (what, 'r' if a == 'f' else 'f') in x['stance']:
                out['%s_%s' % (what, a)] = (0.0, 0.0)
    return out
