# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Parts lent by other cars, picked so that they belong together and on this car.

A part may be lent only when ALL of this holds:
  1. this car has the slot (Save Garage leaves anything else out when the code is imported),
  2. every bone the part is mounted on is a bone this car has (Save Garage's own grade "fits"),
  3. the lender is a car of a like shape: SHAPED parts (they follow the body's lines) only from the same class,
     era and a similar skeleton; the others from the same size of vehicle,
  4. it lands in its place: by the 3D files of both cars the bone sits at the same spot of both bodies, which are about
     equally wide. Without the files, only a part hung on the chassis itself counts,
  5. its name is one the style asks for (WANTS), and it passes the style's own rules (style_rules.score).
Panels (bumpers, hoods, fenders, doors) are never lent at random: they are cut for one body. They can be picked by hand.
At most two or three lenders per build, so the parts look like one set.
"""
import functools
import os
import json
import re
import struct

import fits
import kinds
import style_rules as rules

# hung on their own mounts and cut for no one body, but only right where they were made: lent when the 3D files say so
MEASURED = {'towing', 'truckbed_accessories', 'snorkel'}
SHAPED = {'splitter', 'skirt_splitter', 'diffuser', 'spoiler'}
LOOSE = {'exhaust', 'bullbars', 'skidplate', 'roof_attachments', 'lights_roof'}
PANELS = {'bumper_f', 'bumper_r', 'bonnet', 'roof', 'grill', 'intakes', 'skirts', 'wings', 'wing_mirrors',
          'roof_spoiler', 'roof_accessories', 'aerial_mounts', 'livery'}   # by hand only
SLOTS = SHAPED | LOOSE | MEASURED | PANELS
LIMIT = {'few': 4, 'more': 8}         # parts per build
LENDERS = {'few': 2, 'more': 3}       # cars they come from
# a lent part goes on the factory bumper: a custom one can stand in its way
NEEDS_STOCK = {'splitter': 'bumper_f', 'bullbars': 'bumper_f', 'skidplate': 'bumper_f', 'diffuser': 'bumper_r'}
OFF_LIMIT = {True: (0.05, 0.10, 0.12), False: (0.08, 0.15, 0.20)}      # metres off its place a part may land: SHAPED parts, others
ON_ROOF = {'roof_attachments', 'lights_roof', 'roof_scoops', 'roof_accessories'}      # one of these at a time

# per style: slot -> part names, best first. A slot not listed is never filled from another car.
WANTS = {
    'street': {'spoiler': ['small ducktail', 'ducktail', 'lipped wing', 'street spoiler'], 'splitter': ['street splitter', 'simple splitter', 'standard splitter'],
               'skirt_splitter': ['street skirts', 'small skirts', 'curved skirt'], 'diffuser': ['street diffuser', 'simple diffuser'], 'exhaust': ['street exhaust', 'tuner exhaust', 'small bore']},
    'drift': {'spoiler': ['custom wing', 'angled wing', 'gt wing', 'top mounted wing'], 'splitter': ['aggressive splitter', 'custom splitter'],
              'skirt_splitter': ['dual winged skirts', 'custom skirts', 'extruded skirts'], 'diffuser': ['angular diffuser', 'custom diffuser', 'finned diffuser'], 'exhaust': ['tuner exhaust', 'large bore', 'stadium']},
    'track': {'spoiler': ['race wing', 'track wing', 'gt wing', 'performance wing'], 'splitter': ['race splitter', 'competition splitter', 'performance splitter'],
              'diffuser': ['race diffuser', 'performance diffuser', 'adjustable diffuser'], 'skirt_splitter': ['race skirts', 'winged skirts'], 'exhaust': ['hex bore', 'large bore', 'carbon wrapped']},
    'drag': {'spoiler': ['drag wing', 'drag spoiler'], 'exhaust': ['side pipe', 'muscle pipe', 'side facing', 'downfacing']},
    'offroad': {'roof_attachments': ['rugged roof rack', 'rugged retro rack', 'meshed roof rack', 'bolted roof rack', 'off-road roof rail'], 'bullbars': ['cutout bull bar', 'custom bull bar', 'bull bar'],
                'skidplate': ['rugged', 'off-road skid', 'heavy duty', 'trail skid'], 'lights_roof': ['rugged spotlight', 'sport roof light', 'spotlight'], 'exhaust': ['rugged']},
    'rally': {'lights_roof': ['sport roof light', 'spotlight'], 'spoiler': ['retro race wing', 'race wing', 'performance wing'], 'splitter': ['simple splitter', 'flat splitter'], 'exhaust': ['hex bore', 'small bore']},
    'luxury': {'exhaust': ['dual square', 'oval exhaust', 'square'], 'diffuser': ['simple diffuser', 'flat diffuser'], 'skirt_splitter': ['small skirts', 'curved skirt']},
    'lowrider': {},
    'donk': {'exhaust': ['dual exit', 'dual square', 'dual pipe']},
    'retro': {'spoiler': ['retro wing', 'retro race wing', 'ducktail'], 'roof_attachments': ['retro roof rack', 'retro rack', 'classic roof rack', 'retro roof bar'],
              'splitter': ['retro splitter', 'retro street splitter', 'simple splitter'], 'diffuser': ['retro diffuser', 'simple retro'], 'exhaust': ['small bore']},
    'showcar': {'spoiler': ['gt wing', 'modern tall wing', 'top mounted wing', 'custom wing'], 'splitter': ['splitter w/ winglet', 'winged splitter', 'winglet', 'aggressive splitter'],
                'skirt_splitter': ['dual winged skirts', 'high winged skirts', 'triangular winged'], 'diffuser': ['strake', 'winglet', 'multi-part', 'bolt-on diffuser'], 'exhaust': ['slanted tall', 'hex bore', 'large bore']},
    'murdered': {'spoiler': ['ducktail', 'lipped wing', 'flat wing'], 'splitter': ['simple splitter', 'standard splitter', 'street splitter'], 'skirt_splitter': ['curved skirt', 'small skirts'],
                 'diffuser': ['flat diffuser', 'angular diffuser'], 'exhaust': ['oval exhaust', 'dual square']},
    'police': {'bullbars': ['bull bar', 'cutout bull bar'], 'lights_roof': ['triple emergency', 'five emergency']},
    'ratrod': {'exhaust': ['side pipe', 'muscle pipe', 'downfacing', 'perforated']},
}


def joaat(text):
    h = 0
    for c in str(text).lower().encode():
        h = (h + c) & 0xffffffff
        h = (h + (h << 10)) & 0xffffffff
        h ^= h >> 6
    h = (h + (h << 3)) & 0xffffffff
    h ^= h >> 11
    return (h + (h << 15)) & 0xffffffff


def bone_of(name):
    """A node's bone hash. Bones whose real name nobody knows are written as the hash itself."""
    m = re.fullmatch(r'(?:0x|hash_)?([0-9a-f]{8})', name.lower())
    return int(m.group(1), 16) if m else joaat(name)


CHASSIS = joaat('chassis')
WHEELS = {k: joaat('wheel_' + k) for k in ('lf', 'rf', 'lr', 'rr')}


def glb_facts(read):
    """What a car's .glb says of its shape: {'size', 'box', 'at'}. read(start, count) -> bytes of the file.
    size: (width, height, length) in metres, None when it makes no sense. box: (low corner, high corner).
    at: name hash of every node -> its 4x4 matrix in the car's own space (column by column). None for no .glb."""
    try:
        head = read(0, 20)
        if head[:4] != b'glTF':
            return None
        n = struct.unpack_from('<I', head, 12)[0]
        G = json.loads(read(20, n))
        nodes = G['nodes']
    except (struct.error, ValueError, IndexError, TypeError, KeyError):
        return None
    lo, hi = [1e9] * 3, [-1e9] * 3
    div = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}

    def mul(a, b):
        return [sum(a[k * 4 + r] * b[c * 4 + k] for k in range(4)) for c in range(4) for r in range(4)]

    def local(x):
        if 'matrix' in x:
            return x['matrix']
        t, q, s = x.get('translation') or (0, 0, 0), x.get('rotation') or (0, 0, 0, 1), x.get('scale') or (1, 1, 1)
        a, b, c, w = q
        return [(1 - 2 * (b * b + c * c)) * s[0], 2 * (a * b + c * w) * s[0], 2 * (a * c - b * w) * s[0], 0,
                2 * (a * b - c * w) * s[1], (1 - 2 * (a * a + c * c)) * s[1], 2 * (b * c + a * w) * s[1], 0,
                2 * (a * c + b * w) * s[2], 2 * (b * c - a * w) * s[2], (1 - 2 * (a * a + b * b)) * s[2], 0, t[0], t[1], t[2], 1]

    def unbind(skin):
        """the first bone's inverse bind matrix: a skinned mesh is placed by its bones, not by its own node"""
        acc = G['accessors'][skin['inverseBindMatrices']]
        view = G['bufferViews'][acc['bufferView']]
        if 'extensions' in view or acc['componentType'] != 5126:
            raise ValueError
        return list(struct.unpack('<16f', read(28 + n + view.get('byteOffset', 0) + acc.get('byteOffset', 0), 64)))

    try:
        world, stack = {}, [(i, None) for i in G['scenes'][G.get('scene', 0)]['nodes']]
        while stack:
            i, m = stack.pop()
            if i in world:
                continue
            world[i] = mul(m, local(nodes[i])) if m else [float(v) for v in local(nodes[i])]
            stack += [(c, world[i]) for c in nodes[i].get('children', ())]
        binds = {}
        for i, m in world.items():
            x = nodes[i]
            if 'mesh' not in x:
                continue
            if 'skin' in x:
                if x['skin'] not in binds:
                    skin = G['skins'][x['skin']]
                    try:
                        binds[x['skin']] = mul(world[skin['joints'][0]], unbind(skin))
                    except (KeyError, IndexError, ValueError, struct.error):
                        binds[x['skin']] = None
                m = binds[x['skin']]
                if m is None:
                    continue
            for p in G['meshes'][x['mesh']]['primitives']:
                acc = G['accessors'][p['attributes']['POSITION']]
                k = div.get(acc['componentType'], 1) if acc.get('normalized') else 1
                for c in range(8):
                    v = [(acc['max'] if c >> j & 1 else acc['min'])[j] / k for j in range(3)]
                    for r in range(3):
                        y = m[r] * v[0] + m[4 + r] * v[1] + m[8 + r] * v[2] + m[12 + r]
                        lo[r], hi[r] = min(lo[r], y), max(hi[r], y)
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    at = {}
    for i in sorted(world):
        if nodes[i].get('name'):
            at.setdefault(bone_of(str(nodes[i]['name'])), world[i])
    d = tuple(b - a for a, b in zip(lo, hi))
    ok = 1.2 < d[0] < 3.2 and 0.8 < d[1] < 4 and 2.4 < d[2] < 9
    return {'size': d if ok else None, 'box': (tuple(lo), tuple(hi)) if ok else None, 'at': at}


REAR = {'diffuser', 'bumper_r', 'spoiler', 'exhaust', 'towing', 'truckbed_accessories'}
FRONT = {'splitter', 'bumper_f', 'bullbars', 'skidplate', 'grill', 'bonnet', 'intakes', 'snorkel'}
TOP = {'roof', 'roof_spoiler', 'roof_attachments', 'roof_accessories', 'lights_roof', 'aerial_mounts'}


@functools.lru_cache(maxsize=1)
def _floats():
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'floats.json'), encoding='utf-8') as f:
            d = json.load(f)
        return {m: i for i, m in enumerate(d['cars'])}, {(int(w, 16), m): set(v) for m, ws in d['floats'].items() for w, v in ws.items()}
    except (OSError, ValueError, KeyError):
        return {}, {}


def floats(model, word, lender):
    """Whether a lent part whose bone is in the right spot still hangs in the air, as the bodies differ in shape. Measured once on
    the game's own models (all 157 cars with files): 4 cm or more further from this body than from its own car's."""
    cars, bad = _floats()
    return cars.get(model, -1) in bad.get((int(word) & 0xffffffff, lender), ())


def misplaced(slot, bones, car, lender):
    """How far from its right place a lent part lands: (sideways, up, along) in metres, or None when the files don't say.

    The game hangs a part on the bone of the same name, with no offset. The part was modelled around that bone on ITS
    car, so it lands right only when the bone sits at the same spot of both bodies. Two cars can have it at opposite
    ends of the bumper: the part then hangs beside the car."""
    if not car or not lender or not bones:
        return None
    worst = [0.0, 0.0, 0.0]
    for b in bones:
        spot = []
        for f in (car, lender):
            m, w = f['at'].get(b), {k: f['at'].get(h) for k, h in WHEELS.items()}
            if b == CHASSIS and m is None:
                m = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
            if m is None or not all(w.values()):
                return None
            ahead = 1 if w['lf'][14] > w['lr'][14] else -1          # which way the car points
            end = 1 if slot in FRONT else -1 if slot in REAR else 0
            axle = sum(w[k][14] for k in (('lf', 'rf') if end > 0 else ('lr', 'rr') if end < 0 else WHEELS)) / (2 if end else 4)
            ground, z = sum(x[13] for x in w.values()) / 4, axle
            if f['box']:
                ground = f['box'][1][1] if slot in TOP else ground
                z = f['box'][1 if end * ahead > 0 else 0][2] if end else axle
            mid = sum(x[12] for x in w.values()) / 4
            spot.append((m[12] - mid, m[13] - ground, (m[14] - z) * ahead, m[:3] + m[4:7] + m[8:11]))
        A, B = spot
        if max(abs(p - q) for p, q in zip(A[3], B[3])) > 0.15:      # the bone is turned or scaled: so is the part
            return (9.0, 9.0, 9.0)
        worst = [max(v, abs(A[i] - B[i])) for i, v in enumerate(worst)]
    return tuple(worst)


class Lender:
    """garage: Save Garage's engine module. name_of(word) -> part name. read_glb(model) -> a read(start, count) of its .glb, or None."""

    def __init__(self, garage, name_of, read_glb=None):
        self.g, self.name_of, self.read_glb = garage, name_of, read_glb or (lambda m: None)
        self.shapes, self._stock = {}, None
        self.likeness = functools.lru_cache(maxsize=60000)(self._likeness)      # its own, so that it goes with this Lender
        self.chute_sits = lambda model, _: False       # set by server.py, which has the chutes' data

    def ready(self):
        return hasattr(self.g, 'partswap_grade') and hasattr(self.g, 'gps')

    def models(self):
        return [m for m in rules.VEHICLES if self.g.J(m) in self.g.gmods.MODS and rules.profile(m)['road']]

    def stock(self):
        """slot -> [(word, name, lender)]: every car's own parts"""
        if self._stock is None:
            out, slot_of = {}, self.g._swap_slot_of()
            for m in self.models():
                for slot, x in self.g.gmods.slots(self.g.J(m)).items():
                    if slot in SLOTS:
                        for w in x['options']:
                            if slot_of.get(w) == slot:
                                out.setdefault(slot, []).append((w, self.name_of('%08x' % w), m))
            self._stock = out
        return self._stock

    def files_changed(self):
        self.shapes = {}

    def shape(self, model):
        if model not in self.shapes:
            try:
                read = self.read_glb(model)
                self.shapes[model] = glb_facts(read) if read else None
            except Exception:           # a damaged or missing file only means: shape not known
                self.shapes[model] = None
        return self.shapes[model]

    def size(self, model):
        return (self.shape(model) or {}).get('size')

    def off(self, model, slot, word, lender):
        """How far off its place the part lands, (sideways, up, along) in metres; None: not known."""
        bones = {b & 0xffffffff for b in self.g.gps.MOUNT.get(word) or ()}
        return misplaced(slot, bones, self.shape(model), self.shape(lender))

    def in_place(self, model, slot, word, lender):
        if floats(model, word, lender):
            return False
        d = self.off(model, slot, word, lender)
        if d is None and slot in MEASURED:
            return False
        if d is None:
            return {b & 0xffffffff for b in self.g.gps.MOUNT.get(word) or ()} == {CHASSIS}
        x, y, z = OFF_LIMIT[slot in SHAPED]
        return d[0] <= x and d[1] <= y and d[2] <= z

    def _likeness(self, a, b):
        """0..100: how alike two bodies are. Below 0: not the same kind of vehicle at all."""
        p, q = rules.profile(a), rules.profile(b)
        big = lambda x: x['class'] in rules.BIG
        if big(p) != big(q) or not q['road'] or (q['class'] == rules.EMERG) != (p['class'] == rules.EMERG):
            return -1
        A, B = self.g.gps.known(self.g.J(a)), self.g.gps.known(self.g.J(b))
        s = 45 * len(A & B) / max(1, len(A | B))
        s += 30 * (p['class'] == q['class']) + 15 * (p['archive'] == q['archive'])
        s += 10 * (a.rstrip('0123456789') == b.rstrip('0123456789'))
        if p['year'] and q['year']:
            s -= max(0, abs(p['year'] - q['year']) - 8) * 1.2
        elif p['old'] != q['old']:
            s -= 20
        return max(0, s)

    def same_width(self, a, b, slot):
        A, B = self.size(a), self.size(b)
        return not A or not B or abs(A[0] - B[0]) <= (0.10 if slot in SHAPED else 0.18)

    def suits(self, model, slot, lender):
        k = self.likeness(model, lender)
        if k < 0 or not self.same_width(model, lender, slot):
            return False
        if slot in SHAPED | PANELS or slot == 'truckbed_accessories':
            return rules.profile(model)['class'] == rules.profile(lender)['class'] and k >= 60
        return k >= 40

    def offers(self, model, slot, unsure=False):
        """Every part of slot that has its mounts on this car: [{w, name, from, near, like}], the most alike car first.
        unsure: also those whose mounts aren't known (sure: False), for a pick made by hand."""
        if not self.ready() or slot not in SLOTS or slot not in self.g.gmods.slots(self.g.J(model)):
            return []
        mh = self.g.J(model)
        out = []
        for w, name, m in self.stock().get(slot, ()):
            if m == model or not name:
                continue
            grade = self.g.partswap_grade(mh, w)[0]
            if grade != 'fits' and not (unsure and grade == 'mayNotShow'):
                continue
            k = self.likeness(model, m)
            if k >= 0 or unsure:
                sure = grade == 'fits'
                near = sure and k >= 0 and self.suits(model, slot, m) and self.in_place(model, slot, w, m)
                o = {'w': '%08x' % w, 'name': name, 'from': m, 'near': near, 'like': round(k), 'sure': sure}
                d = None if near or not unsure else self.off(model, slot, w, m)
                if d and max(d) >= 0.2:
                    o['off'] = round(min(max(d), 9), 1)
                got = fits.of(model, w, m) if unsure else None
                if got:
                    o['cm'], o['hid'] = got
                out.append(o)
        out.sort(key=lambda o: (not o['near'], not o['sure'], -o['like'], o['name']))
        return out

    def check(self, names, tell=lambda i, n: None):
        """Which lent parts sit right, over every car whose 3D file is here, as a text report to read or send on."""
        cars = [m for m in self.models() if self.shape(m)]
        whole = [m for m in cars if self.shape(m)['size'] and all(self.shape(m)['at'].get(h) for h in WHEELS.values())]
        lines, total, blind = [], {}, {}
        for i, m in enumerate(cars):
            tell(i, len(cars))
            row = []
            for slot in sorted(SHAPED | LOOSE | MEASURED):
                right = wrong = unknown = 0
                worst = ''
                for o in self.offers(m, slot):
                    if o['from'] not in whole and self.shape(o['from']) is None:
                        continue                    # the lender has no file here: nothing to measure
                    w = int(o['w'], 16)
                    d = self.off(m, slot, w, o['from'])
                    if d is None:
                        unknown += 1
                        for b in self.g.gps.MOUNT.get(w) or ():
                            if b & 0xffffffff != CHASSIS and (b & 0xffffffff not in self.shape(m)['at'] or b & 0xffffffff not in self.shape(o['from'])['at']):
                                blind[b & 0xffffffff] = blind.get(b & 0xffffffff, 0) + 1
                    elif self.in_place(m, slot, w, o['from']):
                        right += 1
                    else:
                        wrong += 1
                        worst = worst or '%s of %s: %s m' % (o['name'], o['from'], '/'.join('%.2f' % x for x in d))
                if right + wrong + unknown:
                    t = total.setdefault(slot, [0, 0, 0])
                    for k, n in enumerate((right, wrong, unknown)):
                        t[k] += n
                    row.append('  %-22s right %4d  off %4d  unknown %4d%s' % (slot, right, wrong, unknown, '   e.g. ' + worst if worst else ''))
            s = self.shape(m)
            lines.append('%s (%s)  size %s  wheels %d/4  bones %d' % (m, names(m), 'x'.join('%.2f' % x for x in s['size']) if s['size'] else 'unclear',
                                                                      sum(h in s['at'] for h in WHEELS.values()), len(s['at'])))
            lines += row
        head = ['Cars with a 3D file: %d of %d. Read whole (size and wheels): %d.' % (len(cars), len(self.models()), len(whole)), '',
                'Parts of other cars, all pairs with files for both cars. off is sideways/up/along in metres.']
        head += ['  %-22s right %6d  off %6d  unknown %6d' % (k, *v) for k, v in sorted(total.items())]
        if blind:
            head += ['', 'Mounts not found in the files: ' + ', '.join('%08x (%d)' % x for x in sorted(blind.items(), key=lambda x: -x[1])[:20])]
        return '\n'.join(head + [''] + lines) + '\n', {'cars': len(cars), 'whole': len(whole), 'right': sum(v[0] for v in total.values()),
                                                        'off': sum(v[1] for v in total.values()), 'unknown': sum(v[2] for v in total.values())}

    def lenders(self, model):
        """Every car with parts this one can take: [{model, like, parts, near}], the most alike first."""
        n = {}
        for slot in self.g.gmods.slots(self.g.J(model)):
            for o in self.offers(model, slot, True):
                x = n.setdefault(o['from'], {'model': o['from'], 'like': max(0, o['like']), 'parts': 0, 'near': 0})
                x['parts'] += 1
                x['near'] += o['near']
        return sorted(n.values(), key=lambda x: (-x['like'], -x['parts'], x['model']))

    def from_car(self, model, lender):
        """The parts one car can lend to this one: {slot: [offers]}"""
        out = {}
        for slot in self.g.gmods.slots(self.g.J(model)):
            got = [o for o in self.offers(model, slot, True) if o['from'] == lender]
            if got:
                out[slot] = got
        return out


def wishes(style):
    """slot -> part names, best first, that a style asks for; a kind of build ('street:jdm') puts its own first."""
    s, _, k = style.partition(':')
    out = {slot: list(names) for slot, names in (WANTS.get(s) or {}).items()}
    for slot, names in ((kinds.KINDS.get(s, {}).get(k) or {}).get('wants') or {}).items():
        out[slot] = names + [n for n in out.get(slot, []) if n not in names]
    skip = (kinds.KINDS.get(s, {}).get(k) or {}).get('skip') or ()
    return {slot: names for slot, names in out.items() if not any(x in slot for x in skip)}


def candidates(lender, model, style, slots, pick, keep=(), ok=lambda o: True):
    """(need, cand): slot -> 'gap' (the car has nothing of this style there), 'better' or 'variety'; slot -> [(rank, offer)]."""
    wants, prof = wishes(style), rules.profile(model)
    if not wants or not prof['road'] or not lender.ready():
        return {}, {}
    by, need, cand = {s['slot']: s for s in slots}, {}, {}
    for slot, names in wants.items():
        s = by.get(slot)
        if not s or slot in keep or NEEDS_STOCK.get(slot) in keep or (slot in ON_ROOF and ON_ROOF & set(keep)):
            continue
        mine = [rules.rank(o['name'], names) for o in s['options'] if ok(o)]
        mine = min((r for r in mine if r is not None), default=None)
        got = []
        for o in lender.offers(model, slot):
            r = rules.rank(o['name'], names)
            if r is not None and o['near'] and ok(o) and rules.score(style, prof, s.get('label') or slot, 'body', o['name']) is not None:
                got.append((r, o))
        if got:
            need[slot] = 'gap' if mine is None else 'better' if min(r for r, _ in got) < mine else 'variety'
            cand[slot] = got
    return need, cand


def clears(slot, other):
    """True when two parts can't be on a car together."""
    return slot in ON_ROOF and other in ON_ROOF or NEEDS_STOCK.get(slot) == other


def choose(lender, model, style, slots, pick, rng, level='few', keep=(), ok=lambda o: True):
    """{slot: {w, name, from, why}} to lend for this build. slots: this car's own Mod shop slots; pick: what is on it so far."""
    limit = LIMIT.get(level, 0)
    if not limit:
        return {}
    need, cand = candidates(lender, model, style, slots, pick, keep, ok)
    # what the car itself has for the style stays in most builds; asked for more, another car's part takes its place more often
    need = {s: w for s, w in need.items() if w != 'variety' or rng.random() < (0.75 if level == 'more' else 0.3)}
    if not need:
        return {}
    # the lender that can fill most of it well comes first; others may complete the set
    worth = {}
    for slot, w in need.items():
        for r, o in cand[slot]:
            v = {'gap': 40, 'better': 25, 'variety': 15}[w] - 4 * r + 0.5 * o['like']
            x = worth.setdefault(o['from'], {})
            x[slot] = max(x.get(slot, 0), v)
    ranked = sorted(worth, key=lambda m: (-sum(worth[m].values()), m))
    lenders = [rng.choice(ranked[:5])]
    while len(lenders) < LENDERS[level]:
        left = [s for s in need if not any(s in worth[m] for m in lenders)]
        more = sorted((m for m in ranked if any(s in worth[m] for s in left)),
                      key=lambda m: (-sum(worth[m][s] for s in left if s in worth[m]) - 0.3 * lender.likeness(lenders[0], m), m))
        if not more:
            break
        lenders.append(rng.choice(more[:4]))
    out, order = {}, list(wishes(style))
    for slot in sorted(need, key=lambda s: ({'gap': 0, 'better': 1, 'variety': 2}[need[s]], order.index(s))):
        if len(out) >= limit:
            break
        if any(clears(slot, x) or clears(x, slot) for x in out):
            continue
        for m in lenders:
            mine = [(r, o) for r, o in cand[slot] if o['from'] == m]
            if mine:
                low = min(r for r, _ in mine)
                o = rng.choice([o for r, o in mine if r <= low + 1])        # the best name or the next one
                out[slot] = {'w': o['w'], 'name': o['name'], 'from': m, 'why': need[slot]}
                break
    return out
