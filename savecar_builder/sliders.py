# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The even steps the game has for ride height, wheel spacing, camber and tyre width, for the page's sliders.

A step is a part like any other, cmn_statmod_<what>[_front|_rear]_<direction>_NN, so it travels in a share code. One step is
1 cm of ride height, 1 cm of spacing, 0.03 rad of camber (more tucks the top of the wheel in) or 3 cm of tyre width. Of the
spacing parts, every other one is a whole centimetre; those above 20 only move the second wheel of twin wheels."""
import re

LISTS = {'ride': ('e6de018f', '5dabd1fe', 'd2ba6a19'), 'spacing': ('2709d15c', '45331854', '7c20a488'),
         'camber': ('22102152', 'f75a745a', '96c92330'), 'width': ('aff34718', '5b3d6626', '3e67c803')}
OF = {i: (what, k) for what, ids in LISTS.items() for i, k in zip(ids, ('all', 'f', 'r'))}
UNIT = {'ride': 0.01, 'spacing': 0.01, 'camber': 0.03, 'width': 0.03}
AXLE = {'all': '', 'f': '_front', 'r': '_rear'}
RANGE = {'ride': (-30, 30), 'spacing': (-4, 10), 'camber': (-10, 10), 'width': (-6, 10)}

NUMBER = re.compile(r'[+-]?\d+(\.\d+)?')


def _part(what, axle, n):
    a, up = AXLE[axle], n >= 0
    if what == 'ride':
        return 'cmn_statmod_suspension%s_%s_%02d' % (a, 'raise' if up else 'lower', abs(n))
    if what == 'spacing':
        return 'cmn_statmod_wheel_spacing%s_%s_%02d' % (a, 'increase' if up else 'decrease', 2 * abs(n))
    return 'cmn_statmod_wheel_%s%s_%s_%02d' % (what, a, 'increase' if up else 'decrease', abs(n))


def steps(cid, options, joaat):
    """({word: step} a slider can set, {word: nearest step} of the list's other parts) for the options [{'w', 'name'}] of a list."""
    what, axle = OF[cid]
    have, (lo, hi) = {o['w'] for o in options}, RANGE[what]
    out = {}
    for n in range(lo, hi + 1):
        w = '%08x' % (joaat(_part(what, axle, n)) & 0xffffffff)
        if w in have:
            out[w] = n
    size = {}                   # some tyre widths of one axle have a name of their own: known by their size, where only one has it
    for o in options:
        m = NUMBER.search(o['name'])
        if m and o['w'] not in out:
            size.setdefault(round(float(m[0]), 3), []).append(o['w'])
    for n in range(lo, hi + 1):
        ws = size.get(round(n * UNIT[what], 3)) or ()
        if n and n not in out.values() and len(ws) == 1:
            out[ws[0]] = n
    near = {}
    for o in options:
        m = NUMBER.search(o['name'])
        if o['w'] not in out:
            n = round(float(m[0]) / UNIT[what]) if m else 0
            near[o['w']] = max(lo, min(hi, n))
    return out, near
