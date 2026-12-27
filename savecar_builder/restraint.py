# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""What players leave alone: how often the cars they share have a part of a list changed, against how often a random build has.

restraint.json holds counts only, no car and no code: 'cars' {style: number}, 'lists' {style: {list: [cars with that list, cars with a
part changed in it]}} and 'random' {style: {list: share of random builds that change it}}, counted without this file. A list that
players mostly leave stock is taken back to stock as often. Wheels, stance, paint and cabin colours are not touched here: taste.py
and paint.py see to them. Styles no car was sent of lean only a little.

    python restraint.py cars.txt     counts the cars of a text file (as taste.py reads it) in, then the random builds anew
"""
import json
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(HERE, 'restraint.json')
ELSEWHERE = re.compile(r'(?<!t)rim|wheel(?!_brake)|tyre|^for |suspension|stance|steering angle|colour|paint|interior|livery|plate|chute|police|siren|seat|brakes$|engine$|transmission|turbo|boost|json_', re.I)
ON = [True]          # off while the random builds are counted


def _load():
    try:
        with open(FILE, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {'cars': {}, 'lists': {}, 'random': {}}


KNOWN = _load()


def key(x, is_slot):
    return x['slot'] if is_slot else x['label'].lower()


def count(car, slots, extra):
    """{list: whether this car has a part changed in it} for the lists this file is about."""
    out = {key(x, True): x['slot'] in car['set'] or x['slot'] in (car.get('swap') or {}) for x in slots}
    out.update({key(x, False): x['id'] in car['fit'] for x in extra if not x['id'].startswith('json_')})
    return {k: v for k, v in out.items() if not ELSEWHERE.search(k)}


def keep_chance(style, name):
    """How often a random build of this style keeps a part it picked in this list."""
    q = KNOWN['random'].get(style, {}).get(name, 0)
    has, did = (sum(t.get(name, (0, 0))[i] for t in KNOWN['lists'].values()) for i in (0, 1))
    if has < 8 or q < 0.1:
        return 1.0
    n = KNOWN['cars'].get(style, 0)
    h, d = KNOWN['lists'].get(style, {}).get(name, (0, 0))
    share = (d + 4 * (did + 0.5) / (has + 1)) / (h + 4)       # this style's cars, leaning on those of all styles while they are few
    sure = 0.5 + 0.5 * n / (n + 4) if n else 0.35
    return min(1.0, (1 - sure) + sure * share / q)


def trim(style, seed, slots, extra, pick, fit, safe):
    """Takes parts players would have left stock out of a random build. safe: lists (by name) and ids that stay.
    -> what it took out, so that nothing later on puts it back."""
    if not ON[0]:
        return set()
    rng, gone = random.Random('restraint/%s' % seed), set()
    for lists, bag, is_slot in ((slots, pick, True), (extra, fit, False)):
        for x in lists:
            i = x['slot'] if is_slot else x['id']
            name = key(x, is_slot)
            if i not in bag or i.startswith('json_') or ELSEWHERE.search(name) or i in safe or name in safe:
                continue
            if rng.random() > keep_chance(style, name):
                del bag[i]
                gone.add(i)
    return gone


def main(path):
    import kinds
    import random_builder as rb
    import server
    text = open(path, encoding='utf-8').read()
    heads = [(m.start(), m[1].lower()) for m in re.finditer(r'(?m)^\s*#?\s*([a-z]+)(?::[a-z0-9]+)?\s*$', text, re.I) if m[1].lower() in kinds.KINDS]
    models = []
    for i, (at, style) in enumerate(heads):
        for _, car, _ in server.find_codes(text[at:heads[i + 1][0] if i + 1 < len(heads) else len(text)]):
            if car:
                r = server.read_car(car)
                q = server.model_slots(r['model'])
                KNOWN['cars'][style] = KNOWN['cars'].get(style, 0) + 1
                for k, v in count(r, q['slots'], q['extra']).items():
                    c = KNOWN['lists'].setdefault(style, {}).setdefault(k, [0, 0])
                    c[0] += 1
                    c[1] += v
                models.append(r['model'])
    ON[0], KNOWN['random'] = False, {}
    pool = sorted(m['name'] for m in server.garage.MODELS.values() if m['name'] in rb.rules.VEHICLES and rb.rules.profile(m['name'])['road'] and server.stock.bases(server.garage.J(m['name'])))
    for style in rb.STYLES:
        if style == 'police':
            continue
        fit = [m for m in pool if rb.rules.suits(style, rb.rules.profile(m)) == 2] or pool
        rng, has, did = random.Random(style), {}, {}
        for i in range(150):
            m = rng.choice(fit)
            q = server.model_slots(m)
            r = server.random_car(m, {'style': style}, i)
            for k, v in count(r, q['slots'], q['extra']).items():
                has[k] = has.get(k, 0) + 1
                did[k] = did.get(k, 0) + v
        KNOWN['random'][style] = {k: round(did[k] / has[k], 2) for k in sorted(has) if has[k] >= 15 and did[k] / has[k] >= 0.1}
    with open(FILE, 'w', encoding='utf-8') as f:
        json.dump(KNOWN, f, ensure_ascii=False, indent=1, sort_keys=True)
    print('%d cars counted' % len(models))


if __name__ == '__main__':
    main(sys.argv[1])
