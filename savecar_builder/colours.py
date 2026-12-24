# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""One colour scheme for a random build: the body's colour first, everything else follows it.

What follows what was read off the 213 differently coloured builds the game itself has (165 cars): rims are black, grey or white on
nearly all, calipers stock, red or like the body, cloth black, brown or like the body, a cabin is never painted like the body, and
nine in ten cars have one colour. Which body colours suit which style (BODY, SHADES) is our own judgment.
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


def scheme(rng, fam, theme, style, pooled):
    """{'accent': colour family or '', 'cloth': ..., 'rims': ...} that go with a body of this family."""
    own = '' if fam in GREYS else 'gold' if fam == 'brown' else fam
    # a coloured car is set off with its own colour or with nothing; two colours that have nothing to do with each other never meet
    accent = own if own and rng.random() < 0.6 else '' if own else ACCENT.get(theme, '') if rng.random() < 0.75 else ''
    if fam == 'black' and style == 'murdered':
        accent = ''
    soft = style in ('luxury', 'retro', 'lowrider', 'donk')
    cloth = rng.choices(['black', 'brown', accent if accent != 'gold' else ''], [5, 3 if soft and fam not in ('purple', 'pink', 'blue') else 1.5 if fam not in ('purple', 'pink') else 0, 2 if soft else 1])[0] or 'black'
    seen = dict(RIMS.get(fam) or RIMS[''])
    for k, n in pooled.items():
        a, b = k.split('>')
        if a == fam and b in seen:
            seen[b] += 2 * n
    if theme == 'gold_bronze':
        seen['brown'] += 14
    if theme == 'white_blue':
        seen['white'] += 8
    if theme in ('chrome_vip', 'candy_gold'):
        seen['chrome'] = 30 if style in paint.LOUD else 14
    if style == 'murdered':
        seen = {'black': 1}
    names = sorted(seen)
    return {'body': fam, 'accent': accent, 'cloth': cloth, 'rims': rng.choices(names, [seen[n] for n in names])[0]}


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


# ---------- what was picked all the same

COLOURED = re.compile(r'respray|finish|textile colour|stitching|caliper|tint|neon|seat belt|damper|trim|accent', re.I)
NOT_OURS = re.compile(r'livery|sticker|plate|wheel rim \d (colour|paint type)|textile material|lettering', re.I)
FOLLOWS = re.compile(r'^(body colou?r|painted|apply )|no tint|black tint', re.I)
METAL = re.compile(r'\b(gold|brass|copper|bronze)\b', re.I)
PLAIN = re.compile(r'\b(black|carbon|chrome|steel|silver|titanium|alumin\w+|metal|plastic|white|gr[ae]y|smoke|charcoal|anthracite|gunmetal)\b', re.I)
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


def settle(slots, extra, pick, fit, s, keep=(), fancy=False):
    """Takes off or changes every picked colour that is not of the scheme. fancy: gold may be anywhere (a donk, a lowrider)."""
    allowed = {'', s['accent']} | ({s['body']} if s['body'] not in GREYS else set())
    if s['rims'] == 'brown' or fancy:
        allowed.add('gold')
    for bag, lists, key in ((pick, slots, 'slot'), (fit, extra, 'id')):
        for c in lists:
            k, label = c[key], c['label'].lower()
            w = bag.get(k)
            if not w or k in keep or k in paint.LABEL or NOT_OURS.search(label):
                continue
            o = next((o for o in c['options'] if o['w'] == w), None)
            if not o or not COLOURED.search(label + ' ' + str(k)) and not palette.finish(o['name']):
                continue
            inside = label.startswith('interior')
            lit = 'specular' in label
            ok = {'', 'brown', s['cloth']} | (allowed if 'stitch' in label or 'cloth' not in label and 'textile' not in label else set()) if inside else allowed
            coat = inside and 'respray' in label and re.match(r'painted\b', o['name'], re.I)       # no cabin of the game is painted like its body
            if tone(o['name']) in ok and not coat:
                continue
            new = None
            if s['accent'] and not lit and not coat and 'tint' not in label:
                new = next((x for x in c['options'] if tone(x['name']) == s['accent'] and x['name'].split()[0].lower() == o['name'].split()[0].lower()), None)
            if not new and not lit:
                new = next((x for want in ('anodized black', 'shiny black plastic', 'black plastic', 'black') for x in c['options'] if x['name'].lower().startswith(want) and not tone(x['name'])), None)
            if new and new['w'] != c.get('factory') and new['w'] not in (c.get('stock') or ()):
                bag[k] = new['w']
            else:
                bag.pop(k, None)
