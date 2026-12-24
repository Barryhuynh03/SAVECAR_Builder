# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Facts about the cars (carfacts.json): stock specs, the game's own factory builds, stance setups, parts players have fitted.

By way of RH-J3/vice-versa-app (GPL-3.0): specs decoded by LeonidaPedia (leonidapedia.wiki), factory builds from Florinida
(GPL-3.0-or-later) and Kerosene (github.com/ACDevkit/Kerosene, MIT). Which wheels are driven: DriveBay by ImWeeabooTrash.
Stance setups: Garage Studio (sketchy-mike), from Predatuh's Leoniduh Edituh. Parts of other cars the game kept on a car:
Astra XO by JazzBuzz (github.com/jazzbuzz/astraxo-gta6-save-editor). All GPL-3.0."""
import json
import os

try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'carfacts.json'), encoding='utf-8') as _f:
        ALL = json.load(_f)
except (OSError, ValueError):
    ALL = {'cars': {}, 'builds': {}, 'kits': [], 'seen': {}}
MAX_BUILDS = 30


def factory_builds(name, slots, extra):
    """[{n, set, fit}] the game's own builds of a car as changes to its stock build, the richest first."""
    by = {x['hash']: (x['slot'], {o['w'] for o in x['options']}, set(x.get('zin', x['stock']))) for x in slots}
    more = {x['id']: ({o['w'] for o in x['options']}, {x['factory']}) for x in extra}
    out, seen = [], set()
    for row in ALL['builds'].get(name) or ():
        st, fit = {}, {}
        for cid, w in row.items():
            if cid in by:
                if w in by[cid][1] and w not in by[cid][2]:
                    st[by[cid][0]] = w
            elif cid in more and w in more[cid][0] and w not in more[cid][1]:
                fit[cid] = w
        key = tuple(sorted([*st.items(), *fit.items()]))
        if key and key not in seen:
            seen.add(key)
            out.append({'n': len(key), 'set': st, 'fit': fit})
    out.sort(key=lambda x: -x['n'])
    return out[:MAX_BUILDS]
