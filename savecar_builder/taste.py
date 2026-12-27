# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""What players do with each style, learned from the cars they share, and how a style leans towards it.

taste.json holds no car, code or plate: only, per style and kind, how many cars were read, their stance numbers, how often a part
was chosen, and which aero they left off. The more cars a style has the more they count against its written rules (n cars weigh
n / (n + 4)): one car changes little, nine cars count for two thirds. A part counts only when two cars or more have it. The cars
the owner teaches on the page (learned.json) are added on top. style_rules.py still refuses what a style can't have.

    python taste.py cars.txt     adds the cars of a text file: a line "street" or "showcar:stance", then the codes of that style
"""
import json
import os
import random
import re
import sys

import kinds
import learn
import paint

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, 'taste.json')
WHAT = ('ride', 'camber', 'spacing', 'tyre_width', 'tyre_radius')
LIMIT = {'ride': (-0.11, 0.12), 'camber': (0.0, 0.15), 'spacing': (-0.04, 0.06), 'tyre_width': (-0.1, 0.12), 'tyre_radius': (-0.04, 0.1)}
SIZE = {'for wheel radius and width adjustments': 'fr', 'for front wheel radius adjustments': 'f', 'for rear wheel radius adjustments': 'r'}
# colours and cabins are a car's own; names of one car's own parts mean nothing on another
NOT_SHARED = re.compile(r'colour|body paint finish|interior|paint type|^for |offset|stitching|plate|seat|drag chute|steering|props|shell|livery|sticker|calipers rear', re.I)
TYRES = ('tyres', 'tyre wall swap', 'tyre tread swap')
USE = re.compile(r'drift|drag|race|track|rally|off-road|lowpro|vintage', re.I)
NO_NAME = re.compile(r'factory fit|default|component|release|#[0-9a-f]{6}|^mẫu|^$|varies|apply wheel|color fill', re.I)


def empty():
    return {'n': 0, 'stance': {}, 'parts': {}, 'bare': {}, 'body': {}, 'sheen': {}, 'pairs': {}}


def add(table, x):
    """Counts one example (learn.example with its style and kind) in."""
    e = table.setdefault(x['style'] + (':' + x['kind'] if x.get('kind') else ''), empty())
    e['n'] += 1
    s = dict(x['stance'])
    for label, axles in SIZE.items():
        m = re.match(r'Tyre radius · (-?[\d.]+)', x['like'].get(label, ''))
        for a in axles if m else '':
            if len(axles) == 1 or 'tyre_radius_' + a not in s:
                s['tyre_radius_' + a] = float(m[1])
    for w in WHAT:
        for a in 'fr':          # no part for it: as it left the factory
            e['stance'].setdefault('%s_%s' % (w, a), []).append(s.get('%s_%s' % (w, a), 0.0))
    if s.get('rim', 0) >= 13:
        e['stance'].setdefault('rim', []).append(s['rim'])
    for k, v in x['like'].items():
        v = learn.plain(v)
        if not NOT_SHARED.search(k) and not NO_NAME.search(v):
            c = e['parts'].setdefault(k, {})
            c[v] = c.get(v, 0) + 1
    body = re.search(r'#([0-9A-F]{6})', x['like'].get('primary paint colour', ''))
    if body:
        fam = paint.family(body[1])
        rim = re.search(r'#([0-9A-F]{6})', x['like'].get('wheel rim 1 colour', '')) or re.search(r'#([0-9A-F]{6})', x['like'].get('wheel rim 2 colour', ''))
        keys = [('body', fam), ('sheen', paint.sheen(x['like'].get('body paint finish', '')))] + ([('pairs', fam + '>' + paint.family(rim[1]))] if rim else [])
        for bag, key in keys:
            if key:
                b = e.setdefault(bag, {})
                b[key] = b.get(key, 0) + 1
    for a in x['bare']:
        e['bare'][a] = e['bare'].get(a, 0) + 1
    return table


def _load():
    try:
        with open(FILE, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


SHIPPED = _load()


def of(style, kind, own=()):
    """What is known of a style: the cars of no special kind, those of this kind, and the owner's own (counted twice)."""
    mine = {}
    for x in own:
        add(add(mine, x), x)
    out = empty()
    for t in (SHIPPED, mine):
        for k in {style, style + ':' + kind}:
            e = t.get(k)
            if not e:
                continue
            out['n'] += e['n']
            for a, vs in e['stance'].items():
                out['stance'].setdefault(a, []).extend(vs)
            for a, c in e['parts'].items():
                for name, n in c.items():
                    out['parts'].setdefault(a, {}).setdefault(name, 0)
                    out['parts'][a][name] += n
            for bag in ('bare', 'body', 'sheen', 'pairs'):
                for a, n in (e.get(bag) or {}).items():
                    out[bag][a] = out[bag].get(a, 0) + n
    return out


def pairs():
    """'body>rim' colour counts of all styles together: one style alone has too few cars to say."""
    out = {}
    for e in SHIPPED.values():
        for k, n in (e.get('pairs') or {}).items():
            out[k] = out.get(k, 0) + n
    return out


def weight(n):
    return n / (n + 4)


def _quarter(xs, q):
    xs = sorted(xs)
    i = q * (len(xs) - 1)
    lo = int(i)
    return xs[lo] + (xs[min(lo + 1, len(xs) - 1)] - xs[lo]) * (i - lo)


def tune(cfg, t):
    """The style's stance numbers moved towards the middle half of the cars."""
    out, w = {}, weight(t['n'])
    for key, vs in t['stance'].items():
        what = key[:-2]
        if key == 'rim':
            now, w1, (least, most) = cfg.get('rim_sizing'), weight(len(vs)), (13, 24)
        else:
            now, w1, (least, most) = cfg.get(key), w, LIMIT[what]
        if not now or not vs:
            continue
        lo, hi = ((1 - w1) * old + w1 * max(least, min(most, _quarter(vs, q))) for old, q in zip(now, (0.25, 0.75)))
        if key == 'rim':
            out['rim_sizing'] = (round(lo), round(hi))
        else:
            out[key] = (round(lo, 3), round(hi, 3))
    return out


def kit_chance(rule, t):
    """How often a build wears a suspension kit, which throws the hand-set camber and track width away: the style's own
    chance, moved towards the share of the cars that wear one."""
    if not t['n']:
        return rule
    w = weight(t['n'])
    return (1 - w) * rule + w * min(1.0, sum((t['parts'].get('suspension kits') or {}).values()) / t['n'])


def _twice(k, c):
    """The parts of a list that two cars or more have. Of tyres it is their use that counts: Drift 2 and Drift 3 are one taste."""
    if k not in TYRES:
        return {a for a in c if c[a] >= 2}
    use, n = {a: (USE.search(a) or [''])[0].lower().replace('track', 'race') for a in c}, {}
    for a in c:
        n[use[a]] = n.get(use[a], 0) + c[a]
    return {a for a in c if use[a] and n[use[a]] >= 2}


def likes(t, seed):
    """({list: part}, aero to leave off) of one build: each as often as the cars have it, so that builds stay different."""
    rng, like, bare, n = random.Random('taste/%s' % seed), {}, set(), t['n']
    for k in sorted(t['parts']):
        c = t['parts'][k]
        rims, two = k == 'rims', _twice(k, c)
        at, roll = 0, rng.random()
        for name in sorted(c):
            if name in two or rims:
                at += c[name] / n * (0.5 if rims else weight(n))
                if roll < at:
                    like[k] = name
                    break
    for a in sorted(t['bare']):
        if t['bare'][a] >= 2 and rng.random() < t['bare'][a] / n * weight(n):
            bare.add(a)
    return like, bare


def main(path):
    import server
    style, n = '', 0
    text = open(path, encoding='utf-8').read()
    heads = [(m.start(), m[1].lower()) for m in re.finditer(r'(?m)^\s*#?\s*([a-z]+(?::[a-z0-9]+)?)\s*$', text, re.I) if m[1].lower().split(':')[0] in kinds.KINDS]
    for i, (at, style) in enumerate(heads):
        style, _, kind = style.partition(':')
        if kind and kind not in kinds.KINDS[style]:
            sys.exit('no kind %s in %s' % (kind, style))
        for code, car, err in server.find_codes(text[at:heads[i + 1][0] if i + 1 < len(heads) else len(text)]):
            if not car:
                print('not read:', code[:24], err)
                continue
            r = server.read_car(car)
            lists = server.model_slots(r['model'])
            add(SHIPPED, dict(learn.example(r, lists['slots'], lists['extra']), style=style, kind=kind))
            n += 1
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(SHIPPED, f, ensure_ascii=False, indent=1, sort_keys=True)
    print('%d cars added' % n)


if __name__ == '__main__':
    main(sys.argv[1])
