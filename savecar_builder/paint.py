# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Body paint: which word is which colour, and which colours go together.

paint.json is the game's own table as Save Garage's high-quality car files hold it (game.json, "paint"): 250 colours, 420
highlights and 84 finishes, with their word for each layer. P is the body, S the second and T the third layer; Q and V are read
only. A record holds a finish, a colour and a highlight per layer. As in the game, a colour takes the highlight of its name.
"""
import colorsys
import json
import os
import re

COLOUR, SECOND, FINISH = 'fdb508cb', '96853611', 'paint_finish'       # the first two are the game's own list ids
OWN = {COLOUR, SECOND, 'ace68306', '7f520968', '5a3d8325', '05271c29'}
LABEL = {COLOUR: 'Primary paint colour', SECOND: 'Secondary paint colour', FINISH: 'Body paint finish'}

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'paint.json'), encoding='utf-8') as _f:
    _T = json.load(_f)
COL, SPEC, FIN = _T['col'], _T['spec'], _T['fin']
WORDS = {k + 'fcs'[i]: [ls[j:j + 8] for j in range(0, len(ls), 8)] for k, v in _T['w'].items() for i, ls in enumerate(v)}
WHERE = {w: (k, i) for k, ws in WORDS.items() for i, w in enumerate(ws)}       # word -> ('Pc', number in its table)
_NAMED = {}
for _i, (_h, _n) in enumerate(SPEC):
    if _n:
        _NAMED.setdefault(_n, _i)


def _rgb(h):
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def highlight(i):
    """The number of the highlight that goes with a colour."""
    h, n = COL[i]
    if n in _NAMED:
        return _NAMED[n]
    a = _rgb(h)
    return min((j for j in range(len(SPEC)) if SPEC[j][0]), key=lambda j: sum((x - y) ** 2 for x, y in zip(a, _rgb(SPEC[j][0]))))


def name(i):
    h, n = COL[i]
    return (n or 'Colour %d' % (i + 1)) + ' · #' + h.upper()


def lists(base):
    """The three lists of the page. base: the words of the stock car."""
    fac = {WHERE[w][0]: w for w in base if w in WHERE}
    out = []
    for cid, k in ((COLOUR, 'Pc'), (SECOND, 'Sc'), (FINISH, 'Pf')):
        opts = [{'w': w, 'name': name(i) if k[1] == 'c' else FIN[i][0]} for i, w in enumerate(WORDS[k])]
        out.append({'id': cid, 'label': LABEL[cid], 'group': 'Sơn thân xe', 'raw_group': 'body.paint', 'ui_group': 'paint', 'bumper_role': '', 'source': 'paint',
                    'factory': fac.get(k), 'options': opts})
    return out


def on(words):
    """{'Pc': number, ...} of a car's words."""
    return {WHERE[w][0]: WHERE[w][1] for w in words if w in WHERE}


def swaps(picks, words, own=()):
    """[(new word, 'old+old' or 'none')] that put the picks ({list id: word}) on a car with these words. A second layer painted
    like the body follows it; one of another colour stays unless it is picked itself. own: the words the car started with; a layer
    that gets its first colour again gets the highlight it had with it."""
    now, want, first = on(words), {}, on(own)
    for cid, kind in ((COLOUR, 'Pc'), (SECOND, 'Sc'), (FINISH, 'Pf')):
        w = picks.get(cid)
        if w and (w not in WHERE or WHERE[w][0] != kind):
            raise ValueError('invalid detail option: %s' % cid)
    body, second, finish = (WHERE[picks[c]][1] if picks.get(c) else None for c in (COLOUR, SECOND, FINISH))
    for layer in 'PST':
        i = body if layer == 'P' or now.get(layer + 'c', now.get('Pc')) == now.get('Pc') else None
        if layer == 'S' and second is not None:
            i = second
        if i is not None and now.get(layer + 'c') != i:         # a layer that has the colour already keeps the highlight it has, which may be another
            want[layer + 'c'], want[layer + 's'] = i, first[layer + 's'] if first.get(layer + 'c') == i and layer + 's' in first else highlight(i)
        if finish is not None and (layer == 'P' or now.get(layer + 'f', now.get('Pf')) == now.get('Pf')):
            want[layer + 'f'] = finish
    return [(new, '+'.join(old) or 'none') for new, old in _change({k: WORDS[k][i] for k, i in want.items()}, words)]


def _change(want, words):
    for k, new in want.items():
        old = [w for w in words if w in WHERE and WHERE[w][0] == k and w != new]
        if new not in words:
            yield new, old


def back(cids, words, stock):
    """The same for picks that are taken off again: those layers as the stock car has them."""
    kinds = {k for c in cids for k in {COLOUR: ('Pc', 'Ps', 'Sc', 'Ss', 'Tc', 'Ts'), SECOND: ('Sc', 'Ss'), FINISH: ('Pf', 'Sf', 'Tf')}[c]}
    want = {WHERE[w][0]: w for w in stock if w in WHERE and WHERE[w][0] in kinds}
    out = [(new, '+'.join(old) or 'none') for new, old in _change(want, words)]
    return out + [('', w) for w in words if w in WHERE and WHERE[w][0] in kinds - set(want)]


def picks(words, stock):
    """What a car has picked of the three lists."""
    now, zin, out = on(words), on(stock), {}
    for cid, k in ((COLOUR, 'Pc'), (FINISH, 'Pf')):
        if k in now and now[k] != zin.get(k):
            out[cid] = WORDS[k][now[k]]
    # where it would be without a pick of its own: with the body's new colour if the stock car has both in one colour (swaps)
    follows = COLOUR in out and zin.get('Sc', zin.get('Pc')) == zin.get('Pc')
    if 'Sc' in now and now['Sc'] != (now.get('Pc') if follows else zin.get('Sc')):
        out[SECOND] = WORDS['Sc'][now['Sc']]
    return out


# ---------- which colours go together

DARK, LIGHT = ['black', 'onyx', 'graphite', 'dark grey'], ['white', 'silver']
RIMS = {'black': DARK, 'white': ['white'], 'grey': ['silver', 'grey', 'gray'], 'orange': ['bronze', 'copper'], 'brown': ['bronze', 'gold']}
SHEEN = {'gloss': ['Gloss'], 'metallic': ['Metallic Premium', 'Metallic'], 'satin': ['Satin Metallic', 'Satin Solid'], 'matte': ['Matte Solid', 'Matte Metallic'],
         'pearl': ['Pearlescent', 'Pearl shift 1', 'Pearl shift 1.5, small flake'], 'flake': ['Metallic Small Flake', 'Metallic Medium Flake']}
STYLE_SHEEN = {'street': 'gloss metallic', 'drift': 'gloss metallic', 'track': 'gloss', 'drag': 'gloss metallic', 'offroad': 'gloss matte', 'rally': 'gloss',
               'luxury': 'metallic gloss', 'lowrider': 'flake pearl', 'donk': 'flake pearl metallic', 'retro': 'gloss metallic', 'showcar': 'metallic pearl satin',
               'murdered': 'matte satin', 'ratrod': 'matte satin'}
BRIGHT = ('street', 'drift', 'drag', 'track', 'showcar', 'lowrider', 'donk')       # styles that wear a glaring colour
TWO_TONE = {'retro': 0.25, 'lowrider': 0.2, 'donk': 0.15, 'rally': 0.2}


def family(h):
    """'black', 'white', 'grey' or the hue of a hex colour, as one would call it."""
    hue, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in _rgb(h.lstrip('#').lower())))
    if v < 0.22:
        return 'black'
    if s < 0.15:
        return 'white' if v > 0.74 else 'grey'
    hue *= 360
    if hue < 48 and v < 0.55 and hue > 12 or (s < 0.35 and 12 < hue < 60):
        return 'brown'
    return next(n for top, n in ((12, 'red'), (42, 'orange'), (68, 'yellow'), (165, 'green'), (248, 'blue'), (300, 'purple'), (342, 'pink'), (361, 'red')) if hue < top)


def sheen(n):
    n = n.lower()
    return next((k for k, r in (('pearl', 'pearl'), ('flake', 'flake'), ('matte', 'matte'), ('satin', 'satin'), ('metallic', 'metallic'), ('gloss', '^gloss')) if re.search(r, n)), '')


FAMILY = [family(h) for h, _ in COL]
# worn paint and unnamed colours are for picking by hand
NICE = [i for i, (_, n) in enumerate(COL) if n and not re.search(r'worn|tanker|util|rust|choco', n, re.I)]


def _roll(rng, counts):
    names = sorted(counts)
    return rng.choices(names, [counts[n] for n in names])[0] if names else ''


def choose(rng, style, theme, known, pooled, body=None):
    """({list id: word}, rim colour words or None) of a random build. known: the style's counts in taste.json ('body', 'sheen');
    pooled: 'body>rim' counts of all styles; body: the number of a colour that is kept."""
    trust = lambda c: (lambda n: n / (n + 4))(sum(c.values()))
    asked = theme.get('paint_colors') or []
    if body is None:
        fits = [i for i in NICE if any(re.search(r'\b%s' % re.escape(a), COL[i][1].lower()) for a in asked)] or NICE
        if known.get('body') and rng.random() < trust(known['body']) * 0.6:       # the theme keeps a say, so that builds stay different
            fam = _roll(rng, known['body'])
            fits = [i for i in NICE if FAMILY[i] == fam] or fits
        if style not in BRIGHT:
            fits = [i for i in fits if not glaring(name(i)) or FAMILY[i] == 'red'] or fits
        body = rng.choice(fits)
    seen = known.get('sheen') or {}
    kind = _roll(rng, seen) if seen and rng.random() < trust(seen) * 0.6 else rng.choice(STYLE_SHEEN.get(style, 'gloss').split())
    fin = rng.choice(SHEEN[kind])
    second = body
    if rng.random() < TWO_TONE.get(style, 0):
        second = next(i for i, (_, n) in enumerate(COL) if n == ('Black' if FAMILY[body] == 'white' else 'Pure White'))
    out = {COLOUR: WORDS['Pc'][body], SECOND: WORDS['Sc'][second], FINISH: WORDS['Pf'][next(i for i, f in enumerate(FIN) if f[0] == fin)]}
    pairs = {k.split('>')[1]: n for k, n in pooled.items() if k.split('>')[0] == FAMILY[body]}
    if not pairs:       # a colour not seen yet: as any painted car
        grey = ('black', 'white', 'grey')
        for k, n in pooled.items():
            a, b = k.split('>')
            if (a in grey) == (FAMILY[body] in grey):
                pairs[b] = pairs.get(b, 0) + n
    rim = _roll(rng, pairs) if pairs and rng.random() < trust(pairs) else ''
    return out, RIMS.get(rim)


# ---------- one colour, one finish: what nearly every car sent by players keeps to

RIM = [re.compile(r'^wheel rim %d %s$' % (i, w)) for w in ('colour', 'paint type') for i in (1, 2, 3)]
SHINE = [re.compile(r'^wheel rim %d specular colour$' % i) for i in (1, 2, 3)]
CLOTH = [re.compile(r'^interior %s textile colour$' % w) for w in ('primary', 'secondary', 'tertiary', 'quaternary')]
LOUD = ('donk', 'lowrider')


# colours the game lists by name only, with the codes its files give them on every car (as HUES in web/hqspec.js); chrome is our own
PLAIN = {'black': '1F1F1F', 'gray': '646464', 'white': 'E6E6E6', 'beige': 'BAB4A4', 'taupe': '9E8C77', 'brown': '826D58', 'yellow': 'D9A600', 'orange': 'E05707', 'red': 'BF0606',
         'pink': 'DB2C7B', 'blue': '006CAB', 'lime': '6EB800', 'green': '0D5713', 'chrome': 'C8C8C8'}


def _hex(n):
    m = re.search(r'#([0-9A-F]{6})', n)
    return m[1] if m else PLAIN.get(n.split(' (')[0].lower())


def _near(options, name):
    """The option that is this colour or finish, or the nearest colour; None when there is none."""
    plain = lambda n: re.sub(r'\s*\(Mẫu #?\d+\)$', '', n)
    same = [o for o in options if plain(o['name']) == plain(name)]
    if same:
        return same[0]
    h = _hex(name)
    far = lambda o: sum((a - b) ** 2 for a, b in zip(_rgb(h), _rgb(_hex(o['name']))))
    near = [o for o in options if _hex(o['name'])] if h else []
    best = min(near, key=far, default=None)
    return best if best and far(best) < 3600 else None


def glaring(name):
    """A plain bright yellow, green, pink...: on rims it looks like a toy, unless the style wants it."""
    h = _hex(name)
    if not h:
        return False
    _, s, v = colorsys.rgb_to_hsv(*(x / 255 for x in _rgb(h)))
    return s > 0.7 and v > 0.7


def tidy(extra, fit, keep=(), have=None):
    """The three layers of a rim take one colour and one finish, the four cloths of a cabin one colour: that of the first one
    picked, or of a locked one (have: {id: word}). A list that can't follow goes back to stock."""
    have = have or {}
    for group in (RIM[:3], RIM[3:], SHINE, CLOTH):
        lists = [c for p in group for c in extra if p.match(c['label'].lower())]
        lead = next((c for c in lists if c['id'] in have), None) or next((c for c in lists if c['id'] in fit), None)
        if not lead:
            continue
        name = next((o['name'] for o in lead['options'] if o['w'] == (have.get(lead['id']) or fit.get(lead['id']))), '')
        for c in lists:
            if c is lead or c['id'] in keep:
                continue
            o = _near(c['options'], name)
            if o and o['w'] != c.get('factory'):
                fit[c['id']] = o['w']
            else:
                fit.pop(c['id'], None)
