# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""One colour scheme for a random build: the body's colour first, then an accent that goes with it, then all the rest.

The accent comes from the usual rules of colour harmony on the painter's wheel (WHEEL): the body's own hue, a neighbour, the opposite
one or its neighbours, a third of the wheel away; gold and bronze count as warm metal. PAIRS holds the pairs that look right on a car
(red with green is a textbook opposite, and is left out). The shares are those of the 60-30-10 rule: the body's paint; black, grey,
metal and carbon; the accent on small parts only (ACCENT parts: calipers, stitching, springs...), in two places at least so that it
looks meant. Beside body and accent there is no third hue.

What follows what was read off the 213 differently coloured builds the game itself has (165 cars): rims are black, grey or white on
nearly all, calipers stock, red or like the body, cloth black, brown or like the body, and a cabin is never painted like the body.
Which body colours suit which style (BODY, SHADES), PAIRS and BOLD are our own judgment.
"""
import re

import paint
import palette

# how often a style wears a colour, by family (paint.family)
BODY = {
    'street': 'black 5 grey 4 white 4 red 4 blue 5 orange 2 yellow 2 green 2 purple 1', 'drift': 'white 4 red 3 blue 4 orange 3 yellow 3 purple 3 black 3 green 2 pink 1 grey 2',
    'track': 'white 5 red 4 blue 4 yellow 3 orange 3 green 3 grey 3 black 2', 'drag': 'black 4 red 4 blue 3 orange 3 yellow 2 purple 2 white 2 green 1 grey 1',
    'offroad': 'black 3 white 3 grey 3 green 4 brown 4 red 3 orange 2 blue 2 yellow 1', 'rally': 'blue 5 white 5 red 4 yellow 2 green 2 grey 1',
    'luxury': 'black 7 grey 4 white 5 blue 2 red 1 green 1 brown 1', 'lowrider': 'purple 4 red 4 green 3 blue 4 orange 2 pink 1 black 2 white 1',
    'donk': 'orange 3 purple 3 green 3 blue 3 red 3 yellow 2 pink 2 white 1 black 1', 'retro': 'red 4 blue 3 green 3 white 3 black 3 brown 2 yellow 1 orange 2 grey 1',
    'showcar': 'purple 3 blue 4 white 3 red 3 grey 3 green 2 orange 2 yellow 2 pink 1 black 2', 'murdered': 'black 1', 'ratrod': 'black 3 brown 4 grey 3 green 1 red 1',
}
BODY = {k: dict(zip(v.split()[::2], map(int, v.split()[1::2]))) for k, v in BODY.items()}
# the colours of a theme's body, by family
THEME = {'carbon_red': 'red black grey', 'stealth_black': 'black', 'gold_bronze': 'black blue green white grey red', 'white_blue': 'white blue grey', 'chrome_vip': 'black grey white blue brown',
         'candy_gold': 'red purple pink green orange', 'midnight_purple': 'purple pink blue', 'emerald_carbon': 'green brown grey', 'police_bw': 'black white blue', 'rust_patina': 'brown orange grey red green'}
THEME = {k: v.split() for k, v in THEME.items()}
# a colour that a black, grey or white car may be set off with
ACCENT = {'carbon_red': 'red', 'gold_bronze': 'gold', 'white_blue': 'blue', 'candy_gold': 'gold', 'midnight_purple': 'purple', 'emerald_carbon': 'green', 'rust_patina': 'red'}
# shades that read as their colour; the washed-out pinks, sands and near-blacks of the table are for picking by hand
SHADES = {
    'black': ['Black', 'Graphite Black', 'Pure Black', 'Onyx Black', 'Ink Black'],
    'grey': ['Midnight Silver', 'Gunmetal', 'Anthracite Grey', 'Diamond Silver', 'Steel Grey', 'Lead Grey', 'Iron Grey', 'Silver', 'Quartz Grey', 'Blue Silver', 'Brilliant Silver', 'Cloud Grey'],
    'white': ['Pure White', 'White', 'Off White', 'Frost White'],
    'red': ['Torino Red', 'Red', 'Formula Red', 'Bright Red', 'Blaze Red', 'Torero Red', 'Candy Red', 'Wine Red', 'Cabernet Red', 'Garnet Red'],
    'orange': ['Orange', 'Bright Orange', 'Fire Orange', 'Sunrise Orange', 'Amber Orange'], 'yellow': ['Race Yellow', 'Canary Yellow', 'Yellow Bird', 'Honey Yellow'],
    'green': ['Racing Green', 'Green', 'Forest Green', 'Sea Green', 'Hunter Green', 'Emerald Green', 'Lime Green', 'Lime', 'Parakeet Green'],
    'blue': ['Blue', 'Ultra Blue', 'Lightning Blue', 'Dark Blue', 'Dark Brilliant Blue', 'Met Blue', 'Brilliant Blue', 'Bright Blue', 'Admiral Blue', 'Azure Blue', 'Spinnaker Blue', 'Electric Blue'],
    'purple': ['Pure Violet', 'Indigo', 'Purple Met', 'Eggplant Purple', 'Purple Blue'], 'pink': ['Hot Pink', 'Medium Pink', 'Atomic Pink', 'Dark Magenta'],
    'brown': ['Golden Brown', 'Mocha Brown', 'Medium Brown', 'Yellow Bronze', 'Champagne', 'Desert Tan']}
CALM = {'offroad': {'green': ['Olive Army Green', 'Olive Green', 'Forest Green', 'Hunter Green', 'Jungle Green'], 'brown': ['Desert Tan', 'Beach Sand', 'Dark Champagne', 'Mocha Brown', 'Golden Brown']},
        'ratrod': {'green': ['Olive Drab', 'Sage Green', 'Moss Brown'], 'red': ['Garnet Red', 'Wine Red', 'Dark Red'], 'brown': ['Rust Orange', 'Medium Brown', 'Umber Brown', 'Cedar Brown']}}
_AT = {n: i for i, (_, n) in enumerate(paint.COL) if n}
GREYS = ('black', 'white', 'grey')
WORDS = {'gold': ['gold', 'bronze'], 'brown': ['brown', 'tan', 'beige'], '': ['black', 'gunmetal', 'dark silver', 'stainless steel']}
# rims by the body's colour, counted on the game's builds (the few coloured ones are left out)
RIMS = {'black': 'black 29 grey 21 white 6 brown 4', 'grey': 'grey 13 black 9 white 3 brown 1', 'white': 'black 7 grey 6 white 4 brown 3', 'red': 'black 10 grey 5 white 3 brown 2',
        '': 'black 24 grey 16 white 8 brown 4'}
RIMS = {k: dict(zip(v.split()[::2], map(int, v.split()[1::2]))) for k, v in RIMS.items()}


def body(rng, style, themes, known=None, asked=False):
    """(family, number of the colour) of the body. themes: those the build may have; asked: the user chose the one there is, so the
    body keeps to it. known: how often players of this style had each family."""
    of = {f for t in themes for f in THEME.get(t, GREYS)}
    w = {f: n * (1 if f in of else 0 if asked or style in ('murdered', 'luxury') else 0.35) for f, n in BODY.get(style, BODY['street']).items()}
    if not any(w.values()):
        w = {f: 1 for f in of}
    for f, n in (known or {}).items():
        if w.get(f):
            w[f] += n
    fams = sorted(f for f in w if w[f])
    f = rng.choices(fams, [w[x] for x in fams])[0]
    names = CALM.get(style, {}).get(f) or SHADES[f]
    if style not in paint.BRIGHT and f != 'red':
        names = [n for n in names if not paint.glaring(paint.name(_AT[n]))] or names
    return f, _AT[rng.choice(names)]


# where a colour stands on the painter's wheel (red, yellow and blue a third apart)
WHEEL = {'red': 0, 'orange': 60, 'yellow': 120, 'green': 180, 'blue': 240, 'purple': 300, 'pink': 330}
# accents by the body's colour, and how often
PAIRS = {
    'red': 'red 5 gold 4 yellow 1 blue 1', 'orange': 'orange 4 blue 4 red 1', 'yellow': 'yellow 4 blue 2 red 2 purple 1', 'green': 'green 4 gold 5 yellow 2 orange 1',
    'blue': 'blue 4 orange 4 gold 4 red 3 yellow 2', 'purple': 'purple 4 gold 4 yellow 2 pink 2 green 1', 'pink': 'pink 4 blue 2 purple 2', 'brown': 'gold 4 orange 2 blue 1 green 1 red 1',
    'black': 'red 5 gold 5 orange 2 yellow 2 blue 2 purple 2 green 1', 'white': 'red 5 blue 5 gold 4 orange 2 green 1', 'grey': 'red 5 gold 4 orange 3 blue 3 yellow 2 green 1'}
PAIRS = {k: dict(zip(v.split()[::2], map(int, v.split()[1::2]))) for k, v in PAIRS.items()}
# how much a style shows off: (share of cars with no accent, what an accent of another hue than the body's weighs)
BOLD = {'murdered': (1, 0), 'luxury': (0.45, 0.3), 'retro': (0.4, 0.5), 'offroad': (0.35, 0.6), 'ratrod': (0.4, 0.5), 'drift': (0.12, 1.4), 'showcar': (0.1, 1.4), 'donk': (0.1, 1.4), 'lowrider': (0.15, 1.2)}
# bronze or gold rims: warm metal against a cool or neutral paint; next to orange or yellow it only looks dull
BRONZE = {'blue': 3, 'white': 2, 'black': 2, 'green': 2, 'purple': 2, 'orange': 0, 'pink': 0, 'yellow': 0.3}
TAN = ('black', 'white', 'grey', 'red', 'green', 'blue', 'brown')       # paints that brown leather goes with


def rule(a, b):
    """The kind of harmony between the body's colour and the accent."""
    if not b:
        return 'neutral' if a in GREYS else 'plain'
    if b == 'gold':
        return 'metal'
    if a in GREYS:
        return 'pop'
    a = 'orange' if a == 'brown' else a             # brown is a dark orange
    d = abs(WHEEL[a] - WHEEL[b])
    d = min(d, 360 - d)
    return 'mono' if d == 0 else 'near' if d <= 60 else 'triad' if d <= 120 else 'contrast'


def scheme(rng, fam, theme, style, pooled, asked=False, lead=''):
    """{'accent': colour family or '', 'cloth': ..., 'rims': ..., 'rule': ...} that go with a body of this family. asked: the user
    chose the theme, whose colour then is the accent if it goes with the body. lead: the accent the kind of build is named for."""
    none, other = BOLD.get(style, (0.25, 1))
    may = {c: n * (1 if c == fam else other) for c, n in PAIRS[fam].items()}
    own = ACCENT.get(theme)
    if own in may:
        may[own] *= 2
    names = sorted(c for c in may if may[c])
    accent = '' if rng.random() < none or not names else rng.choices(names, [may[c] for c in names])[0]
    if asked and own in may and rng.random() < 0.85:
        accent = own
    accent = lead or accent
    soft = style in ('luxury', 'retro', 'lowrider', 'donk')
    cloth = rng.choices(['black', 'brown', accent if accent != 'gold' and (accent == fam or fam in GREYS) else ''], [5, (3 if soft else 1.5) if fam in TAN else 0, 2 if soft else 1])[0] or 'black'
    seen = dict(RIMS.get(fam) or RIMS[''])
    for k, n in pooled.items():
        a, b = k.split('>')
        if a == fam and b in seen:
            seen[b] += 2 * n
    if theme == 'gold_bronze' and accent in ('', 'gold'):
        seen['brown'] += 14
    if accent == 'gold':
        seen['brown'] = max(seen['brown'], 4) * 3
    seen['brown'] *= BRONZE.get(fam, 1) if accent in ('', 'gold', 'orange') else 0          # no third hue
    if fam == 'black':              # black on black is for the stealth look
        seen['black'] *= 0.6
    if theme == 'white_blue':
        seen['white'] += 8
    if theme in ('chrome_vip', 'candy_gold'):
        seen['chrome'] = 30 if style in paint.LOUD else 14
    if style == 'murdered':
        seen = {'black': 1}
    names = sorted(seen)
    rims = rng.choices(names, [seen[n] for n in names])[0]
    return {'body': fam, 'accent': accent, 'cloth': cloth, 'rims': rims, 'rule': rule(fam, accent or ('gold' if rims == 'brown' else ''))}


def tune(cfg, s):
    """The theme with the colours of the scheme in the place of its own."""
    word = lambda f: WORDS.get(f, [f])
    return dict(cfg, accent_colors=word(s['accent']), interior_colors=word(s['cloth']), wheel_colors=['chrome'] if s['rims'] == 'chrome' else paint.RIMS.get(s['rims'], [s['rims']]))


def wrap(name):
    """Whether a livery is a coat of its own over most of the body, so that the car would show two paints that weren't matched."""
    return bool(re.search(r'mystery paint|#[0-9a-f]{6}', name or '', re.I))


SIDES = ('all doors respray', 'wings respray', 'boot respray', 'exterior side skirt respray', 'body shell finish')
ENDS = ('respray_ext_bumper_f', 'respray_ext_bumper_r')


def panels(slots, extra, pick, fit, s, style, keep=()):
    """Doors, wings, boot and bumpers keep the body's paint: 196 of the game's 198 cars have such doors. With each in carbon only the
    middle of the car would show its colour. Bonnet, roof, mirrors and wings of the aero kind may be carbon. A black car may have all."""
    if s['body'] == 'black':
        return
    for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id')):
        for c in lists:
            k, end = c[key], c[key] in ENDS
            if k in keep or not (end or c['label'].lower() in SIDES) or end and style in ('offroad', 'ratrod'):
                continue
            o = next((o for o in c['options'] if o['w'] == bag.get(k)), None)
            if o and not FOLLOWS.search(o['name']) and not (end and 'chrome' in o['name'].lower()):
                bag.pop(k)


SEATS, SEAT_COATS = 'seat left front', ('interior mod seat respray', 'interior mod seat center respray')


def seats(extra, fit, s, keep=()):
    """Sports seats bring a colour of their own (red ones, mostly): they take that of the cloth, or black."""
    c = next((c for c in extra if c['label'].lower() == SEATS), None)
    on = c and next((o['name'] for o in c['options'] if o['w'] == (fit.get(c['id']) or c.get('factory'))), None)
    if not on or re.search('no seat preset', on, re.I):
        return
    for c in extra:
        if c['label'].lower() not in SEAT_COATS or c['id'] in keep:
            continue
        o = next((o for want in (s['cloth'], '') for o in c['options'] if (tone(o['name']) == want if want not in ('', 'black') else re.match(r'onyx black|black', o['name'], re.I))), None)
        if o and o['w'] != c.get('factory'):
            fit[c['id']] = o['w']


CALIPER = 'respray_wheel_brake_caliper'


def echo(slots, extra, pick, fit, s, keep=()):
    """The accent on the calipers and the stitching: seen once it looks like a leftover, seen twice it is meant."""
    if not s['accent']:
        return
    used = {o['name'] for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id')) for c in lists for o in c['options'] if o['w'] == bag.get(c[key])}
    for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id')):
        for c in lists:
            k, label = c[key], c['label'].lower()
            if k in keep or label not in ('brake calipers', 'interior stitching'):
                continue
            have = next((o['name'] for o in c['options'] if o['w'] == bag.get(k)), '')
            want = 'brown' if s['accent'] == 'gold' and 'stitch' in label else s['accent']         # there is no golden thread: a beige one
            if tone(have) == want:
                continue
            may = [o for o in c['options'] if tone(o['name']) == want and o['w'] != (c.get('zin') or c.get('factory'))]
            if may:
                bag[k] = next((o for o in may if o['name'] in used), may[0])['w']        # the same gold as elsewhere on the car


def seen(slots, extra, pick, fit, s):
    """In how many places the accent is; the lists of one rim are one place."""
    on = {'rims' if 'rim' in c['label'].lower().split() else c['label'].lower() for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id'))
          for c in lists if c[key] in bag for o in c['options'] if o['w'] == bag[c[key]] and tone(o['name']) == s['accent']}
    return len(on)


# the one place outside where an accent of another hue than the body's is seen from afar, by style
PLACES = {'drift': 'rims 5 spoiler 3 mirrors 1 trim 1', 'showcar': 'rims 4 mirrors 2 trim 2 spoiler 1', 'donk': 'rims 4 trim 2 mirrors 1', 'lowrider': 'rims 2 trim 2 mirrors 1',
          'street': 'mirrors 3 spoiler 3 rims 2 trim 2', 'track': 'spoiler 4 mirrors 3 rims 1 trim 1', 'rally': 'mirrors 2 spoiler 2 rims 2 trim 1', 'drag': 'spoiler 2 rims 3 mirrors 1 trim 1', '': 'trim 2 mirrors 1'}
PLACES = {k: dict(zip(v.split()[::2], map(int, v.split()[1::2]))) for k, v in PLACES.items()}
WHERE = {'spoiler': 'spoiler finish', 'mirrors': 'mirror finish', 'trim': 'trim finish', 'rims': 'wheel rim 1 colour'}


def show(rng, slots, extra, pick, fit, s, style, keep=()):
    """The accent in one place that is seen from afar. An accent of the body's own hue needs none; bronze rims
    and a light under the car are one."""
    if not s['accent'] or s['accent'] == s['body'] or s['rims'] == 'brown' or s.get('lit') or style in ('luxury', 'retro') and rng.random() < 0.5:
        return
    may = {}
    for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id')):
        for c in lists:
            place = next((p for p, l in WHERE.items() if c['label'].lower() == l), None)
            if not place or c[key] in keep:
                continue
            if place == 'mirrors' and s['accent'] == 'gold' and style not in ('showcar', 'donk'):          # golden mirrors are for show
                continue
            if place == 'spoiler' and not pick.get('spoiler'):          # most cars have none of their own
                continue
            if place == 'rims' and (any(x['id'] in keep for x in extra if paint.RIM[1].match(x['label'].lower()) or paint.RIM[2].match(x['label'].lower()))
                                    or s['body'] not in GREYS and s['rule'] != 'contrast'):         # two strong colours of the same size only as opposites
                continue
            l = [o for o in c['options'] if tone(o['name']) == s['accent'] and o['w'] != (c.get('zin') or c.get('factory'))]
            if l:
                may[place] = (bag, c[key], max(l, key=lambda o: (_strength(o['name']), o['w']))['w'])
    n = PLACES.get(style) or PLACES['']
    names = sorted(p for p in may if n.get(p))
    if not names:
        return
    place = rng.choices(names, [n[p] for p in names])[0]
    bag, k, w = may[place]
    bag[k] = w
    if place == 'rims':
        s['rims'] = s['accent']
        paint.tidy(extra, fit, keep)


def _strength(name):
    """How clear a colour is, by the hex in its name; without one it is a plain, clear colour."""
    h = re.findall(r'#([0-9A-F]{6})', name)
    if not h:
        return 0.75
    v = [int(h[-1][i:i + 2], 16) for i in (0, 2, 4)]
    return (max(v) - min(v)) / 255


# the body kits that put a light under the car, and its colour: the same on all 146 cars that have them (seen in the 3D parts files)
BODY_KIT, GLOW = '9bbfb64c', {'street racing build - standard': 'green', 'street racing build - advanced': 'orange', 'street racing build - elite': 'red'}


def glow(extra, fit, s, style, keep=()):
    """The light a body kit puts under the car goes with the car's colour: another level of the kit, or no kit."""
    c = next((c for c in extra if c['id'] == BODY_KIT), None)
    if not c or BODY_KIT in keep:
        return
    lit = {o['w']: GLOW.get(o['name'].lower()) for o in c['options']}
    if not lit.get(fit.get(BODY_KIT)):
        return
    ok = {s['body'], 'orange' if s['accent'] == 'gold' else s['accent']} - {''}
    if s['body'] in GREYS and not s['accent'] and s['rims'] != 'brown' and style != 'murdered':
        ok.add('red')               # as red calipers: nothing for it to clash with
    if lit[fit[BODY_KIT]] not in ok:
        w = next((o['w'] for o in c['options'] if lit[o['w']] in ok), None)
        if w and w != c.get('factory'):
            fit[BODY_KIT] = w
        else:
            fit.pop(BODY_KIT)
            return
    if not s['accent'] and lit[fit[BODY_KIT]] != s['body']:         # the light is the accent, and calipers and stitching follow it
        s['accent'] = lit[fit[BODY_KIT]]
        s['rule'] = rule(s['body'], s['accent'])
    s['lit'] = True


# ---------- what was picked all the same

COLOURED = re.compile(r'respray|finish|textile colour|stitching|caliper|tint|neon|seat belt|damper|trim|accent', re.I)
NOT_OURS = re.compile(r'livery|sticker|plate|wheel rim \d (colour|paint type)|textile material|lettering', re.I)
FOLLOWS = re.compile(r'^(body colou?r|painted|apply )|no tint|black tint', re.I)
METAL = re.compile(r'\b(gold|brass|copper|bronze)\b', re.I)
HUE = re.compile(r'\b(red|orange|yellow|green|blue|purple|violet|pink|magenta|cyan|teal|turquoise|lime|brown|tan|beige)\b', re.I)
SAME = {'violet': 'purple', 'magenta': 'pink', 'cyan': 'blue', 'teal': 'green', 'turquoise': 'blue', 'lime': 'green', 'tan': 'brown', 'beige': 'brown'}


def tone(name):
    """The colour family a part's option adds to the car: 'red', 'gold'...; '' for black, grey, metal and what follows the body."""
    n = re.sub(r'\s*\(Mẫu #?\d+\)$', '', name or '').strip()
    if FOLLOWS.search(n):
        return ''
    if METAL.search(n) and not re.search(r'#', n):
        return 'gold'
    if re.match(r'(shiny )?black plastic', n, re.I):       # what is named behind it is the coat of the stock car
        return ''
    h = re.findall(r'#([0-9A-F]{6})', n)
    if h:
        f = paint.family(h[-1])
        return '' if f in GREYS else f
    m = HUE.search(n)
    if m:
        return SAME.get(m[1].lower(), m[1].lower())
    return ''


# large or loud enough to upset the balance when they take a colour the body hasn't
LARGE = re.compile(r'^(front bumper|rear bumper|roof|spoiler|mirror|trim|exhaust tip) finish|^(grill|door handle|grill detail|chassis underbody) respray|indicator tint|headlight tint', re.I)


# "Painted" that is not the body's paint but the car's third coat, which has a colour of its own that a random build doesn't set (a red
# sill on a white car). Read off the 3D pack's part lists (region a16130b6) over all its cars
THIRD = set('ce130ac0 cd19b516 79c88f2c 202c38ce 687e24d9 66a8d96f 8eafc001 74307e6e cf5be0d6 597355fc 0bfd0d38 d8382c51 b07a9cb9 1605b65b'.split())


def settle(slots, extra, pick, fit, s, keep=(), fancy=False):
    """Takes off or changes every picked colour that is not of the scheme. fancy: gold may be anywhere (a donk, a lowrider) unless the car has an accent already."""
    allowed = {'', s['accent']} | ({s['body']} if s['body'] not in GREYS else set())
    if s['rims'] == 'brown' or fancy and s['accent'] in ('', s['body']):          # gold is a hue too: not a third one
        allowed.add('gold')
    for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id')):
        for c in lists:
            k, label = c[key], c['label'].lower()
            w = bag.get(k)
            if not w or k in keep or k in paint.LABEL or NOT_OURS.search(label):
                continue
            if w in THIRD:
                own = next((x['w'] for x in c['options'] if x['name'] == 'Painted (Mẫu 1)'), None)
                if own and own != (c.get('zin') or c.get('factory')) and not label.startswith('interior'):
                    bag[k] = own
                else:
                    bag.pop(k)
                continue
            o = next((o for o in c['options'] if o['w'] == w), None)
            if not o or not COLOURED.search(label + ' ' + str(k)) and not palette.finish(o['name']):
                continue
            inside = label.startswith('interior')
            lit = 'specular' in label
            ok = {'', 'brown', s['cloth']} | (allowed if 'stitch' in label or 'cloth' not in label and 'textile' not in label else set()) if inside else allowed
            coat = inside and 'respray' in label and re.match(r'painted\b', o['name'], re.I)       # no cabin of the game is painted like its body
            much = tone(o['name']) == s['accent'] != s['body'] and s['accent'] and LARGE.search(label) and not (fancy and s['accent'] == 'gold')
            if tone(o['name']) in ok and not coat and not much:
                continue
            new = None
            if s['accent'] and not much and not lit and not coat and 'tint' not in label and not (s['accent'] != s['body'] and LARGE.search(label)):
                new = next((x for x in c['options'] if tone(x['name']) == s['accent'] and x['name'].split()[0].lower() == o['name'].split()[0].lower()), None)
            if not new and not lit:
                new = next((x for want in ('anodized black', 'shiny black plastic', 'black plastic', 'black') for x in c['options'] if x['name'].lower().startswith(want) and not tone(x['name'])), None)
            if new and new['w'] != c.get('factory') and new['w'] not in (c.get('stock') or ()):
                bag[k] = new['w']
            else:
                bag.pop(k, None)
