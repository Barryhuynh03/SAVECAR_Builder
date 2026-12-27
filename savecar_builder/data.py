# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The data of the cars and their parts, all from data.json, read once.

  vehicles, kits, model_parts, part_cats_meta, bumpers_db    what each car is and has
  slot_groups    group of a Mod Shop slot, by its name or hash
  names          part word -> name
  part_tags, part_soft_tags    what a part suits, for random builds
  standouts      special versions of a car
  more           parts from zemabinks/save-garage's tables (GPL-3.0)
  details        parts per car: each list of parts is kept once, however many cars share it

names.json: better names for parts whose name here says nothing ("Paint Wear 141" is Red · #8A0B00), and CODES, the codes of colours that
are listed by name only; COATS, the parts called "Black Metal" that in truth take the body's first, second or third coat (P, S, T).
WAS: the names before that: what sits in the place of what, and which parts are wear, is still told by them.
"""
import json
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data.json'), encoding='utf-8') as _f:
    ALL = json.load(_f)
try:        # your own police cars, if you make this file (it is not part of SAVECAR_builder): {model: [[name, code]]}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'community_looks.json'), encoding='utf-8') as _f:
        LOOKS = json.load(_f)
except (OSError, ValueError):
    LOOKS = {}
_D = ALL['details']
CODES, COATS = {}, {}
try:
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'names.json'), encoding='utf-8') as _f:
        _N = json.load(_f)
    CODES, COATS, _N = _N['codes'], _N['coats'], _N['names']
except (OSError, ValueError, KeyError):
    _N = {}
WAS = {_w: _n for _l in ALL['model_parts'].values() for _p in _l.values() for _w, _n in _p if _w in _N}
for _t in (ALL['more']['names'], _D['names'], ALL['names']):
    WAS.update((_w, _t[_w]) for _w in _N if _t.get(_w))
for _w, _n in _N.items():
    ALL['names'][_w] = _n
    if _w in _D['names']:
        _D['names'][_w] = _n
    if _w in ALL['more']['names']:
        ALL['more']['names'][_w] = _n
for _car in ALL['model_parts'].values():
    for _c, _l in _car.items():
        _car[_c] = [[_w, _N.get(_w.lower(), _n)] for _w, _n in _l]
MODELS = sorted(_D['models'])


def details(model):
    """[{id, label, group, factory, opts: [(word, name)]}] of a car; [] when there are none."""
    out = []
    for cid, at, *factory in _D['models'].get(model) or ():
        label, group = _D['cats'][cid]
        out.append({'id': cid, 'label': label, 'group': group, 'factory': factory[0] if factory else None,
                    'opts': [(w, _D['names'][w]) for w in _D['lists'][at].split(' ') if w]})
    return out
