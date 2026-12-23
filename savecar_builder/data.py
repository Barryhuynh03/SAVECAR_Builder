# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The data of the cars and their parts, all from data.json, read once.

  vehicles, kits, model_parts, part_cats_meta, bumpers_db    what each car is and has
  slot_groups    group of a Mod Shop slot, by its name or hash
  names          part word -> name
  part_tags, part_soft_tags    what a part suits, for random builds
  standouts      special versions of a car
  more           parts from zemabinks/save-garage's tables (GPL-3.0)
  details        parts per car: each list of parts is kept once, however many cars share it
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
MODELS = sorted(_D['models'])


def details(model):
    """[{id, label, group, factory, opts: [(word, name)]}] of a car; [] when there are none."""
    out = []
    for cid, at, *factory in _D['models'].get(model) or ():
        label, group = _D['cats'][cid]
        out.append({'id': cid, 'label': label, 'group': group, 'factory': factory[0] if factory else None,
                    'opts': [(w, _D['names'][w]) for w in _D['lists'][at].split(' ') if w]})
    return out
