# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""One set of materials for the whole car.

Each part is picked on its own, so left alone a build ends up with eight kinds of carbon and four of chrome. After the
parts are chosen this settles the materials for the whole car and changes every part to them:
  carbon    one kind outside; at most one more, only in the cabin and the engine bay (show cars)
  anodised  one colour, beside black
  gold      one karat; chrome: bright or satin
A list that doesn't offer the chosen kind gets paint or its factory finish, never another kind.
"""
import re

CARBON = re.compile(r'(?:(large) )?(twill weave|plain|forged)? ?(gloss|matte|dry)? ?carbon(?: fibre finish)?$')
ANOD = re.compile(r'anodi[sz]ed ([a-z ]+)$')
GOLD = re.compile(r'(\d\dk)(?: (brushed|rose))? gold(?: finish)?$')
CHROME = re.compile(r'(satin )?chrome(?: finish)?$')
INSIDE = ('interior', 'engine', 'air filter', 'induction', 'suspension', 'hose', 'strutbrace', 'radiator', 'butterfly', 'chassis frame')

# carbon kinds by style, best first: (weave, sheen). The first ones the car's own lists offer widely are used
KINDS = {
    'showcar': [('forged', 'gloss'), ('twill weave', 'gloss'), ('plain', 'gloss')],
    'track': [('twill weave', 'matte'), ('twill weave', 'gloss'), ('plain', 'gloss')],
    'murdered': [('twill weave', 'matte')],
}
SECOND = {'showcar'}        # styles that may use a second kind inside
OTHER = [('twill weave', 'gloss'), ('twill weave', 'matte')]


def finish(name):
    """('carbon', (weave, sheen, large)) | ('anodised', colour) | ('gold', karat) | ('chrome', 'satin'|'bright') | None"""
    n = re.sub(r'\s*\((?:mẫu) ?#?\d+\)$', '', (name or '').strip().lower())
    m = CARBON.fullmatch(n)
    if m:
        return 'carbon', (m.group(2) or 'twill weave', m.group(3) or 'gloss', bool(m.group(1)))
    m = ANOD.fullmatch(n)
    if m:
        return 'anodised', m.group(1).strip()
    m = GOLD.fullmatch(n)
    if m:
        return 'gold', m.group(1) + (' ' + m.group(2) if m.group(2) else '')
    m = CHROME.fullmatch(n)
    if m:
        return 'chrome', 'satin' if m.group(1) else 'bright'
    return None


def inside(label):
    l = (label or '').lower()
    return any(k in l for k in INSIDE)


def unify(slots, extra, pick, fit, style, rng, have=None):
    """Change pick and fit in place. have: {slot or list id: word} of parts the player keeps: their materials lead."""
    have = have or {}
    rows = []
    for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id')):
        for x in lists:
            k = x[key]
            w = have.get(k) or bag.get(k)
            o = next((o for o in x['options'] if o['w'] == w), None) if w else None
            f = finish(o['name']) if o else None
            if f:
                rows.append({'bag': bag, 'key': k, 'x': x, 'f': f, 'kept': k in have, 'in': inside(x['label'])})
    if not rows:
        return {}

    def offers(row):
        if 'has' not in row:
            row['has'] = {}
            for o in row['x']['options']:
                f = finish(o['name'])
                if f:
                    row['has'].setdefault(f, o['w'])
        return row['has']

    def widest(kinds, some):
        """the kind most of these parts can take; among equally good ones, any"""
        n = {k: sum(k in offers(r) for r in some) for k in kinds}
        best = max(n.values(), default=0)
        good = [k for k in kinds if n[k] and n[k] >= best * 0.85]
        return rng.choice(good) if good else None

    plan = {}
    carbon = [r for r in rows if r['f'][0] == 'carbon']
    if carbon:
        kinds = [('carbon', (w, s, False)) for w, s in KINDS.get(style, OTHER)]
        out = [r for r in carbon if not r['in']] or carbon
        kept = [r['f'] for r in carbon if r['kept']]
        main = kept[0] if kept else widest(kinds, out)
        plan['carbon'] = main
        cabin = [r for r in carbon if r['in']]
        if style in SECOND and cabin and main:
            # inside: the same kind when the lists have it for most parts, else one other kind for all of them
            share = sum(main in offers(r) for r in cabin) / len(cabin)
            plan['carbon inside'] = main if share >= 0.7 else widest([('carbon', (w, s, False)) for w, s in KINDS[style] + OTHER if ('carbon', (w, s, False)) != main], cabin)
    for fam in ('anodised', 'gold', 'chrome'):
        some = [r for r in rows if r['f'][0] == fam and r['f'] != ('anodised', 'black')]
        if not some:
            continue
        kept = [r['f'] for r in some if r['kept']]
        count = {}
        for r in some:
            count[r['f']] = count.get(r['f'], 0) + 1
        # the one most parts have already: the theme's colour
        plan[fam] = kept[0] if kept else max(count, key=lambda k: (sum(k in offers(r) for r in some), count[k], str(k)))
    for r in rows:
        if r['kept'] or r['f'] == ('anodised', 'black'):
            continue
        fam = r['f'][0]
        want = plan.get('carbon inside') if fam == 'carbon' and r['in'] and plan.get('carbon inside') else plan.get(fam)
        if r['f'] == want:
            continue
        w = offers(r).get(want) if want else None
        if not w and fam == 'anodised':
            w = offers(r).get(('anodised', 'black'))
        if not w and fam == 'carbon':
            w = next((o['w'] for o in r['x']['options'] if re.fullmatch(r'(painted|body colou?r)(?: · default)?', o['name'].lower())), None)
        stock = r['x'].get('stock') or [r['x'].get('factory')]
        if w and w not in stock:
            r['bag'][r['key']] = w
        else:
            r['bag'].pop(r['key'], None)
    # front and rear bumper in the same finish
    f, b = 'respray_ext_bumper_f', 'respray_ext_bumper_r'
    by = {x['slot']: x for x in slots}
    if f in by and b in by and b not in have and pick.get(f) != pick.get(b):
        name = next((o['name'] for o in by[f]['options'] if o['w'] == (have.get(f) or pick.get(f))), None)
        same = next((o['w'] for o in by[b]['options'] if o['name'] == name), None)
        if same:
            pick[b] = same
        else:
            pick.pop(b, None)
    return plan
