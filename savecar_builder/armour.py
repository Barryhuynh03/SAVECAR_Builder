# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Bulletproof parts: the game's own armour, a part each for the glass, the tyres and the body.

What they are and what they do comes from Save Garage (engine/garage.py, BULLETPROOF; found and tried on an Xbox Series X by
LeeXDA21, pull request #397, and RH-J3, #395). Bullets go through the body grades 01 and 02, and through 04 alone: only
03 stops them, so 03 takes the place of a car's 01 or 02 and is added beside a 04. The words travel in an SGV2 code like
any other part. They are picked by hand only, never by a random build."""
GLASS, TYRES, BODY = 'armour_glass', 'armour_tyres', 'armour_body'
LOW = {'cdfb47ab': 'Grade 1 (bullets go through)', 'db37e224': 'Grade 2 (bullets go through)'}
KINDS = [(GLASS, 'Bulletproof glass', {'b8f23806': 'Bulletproof'}), (TYRES, 'Run-flat tyres', {'814a5969': 'Run-flat 1', '701436fd': 'Run-flat 2'}),
         (BODY, 'Body armour', {'f9951ee2': 'Bulletproof (grade 3)', **LOW})]
SET = {GLASS: 'b8f23806', TYRES: '814a5969', BODY: 'f9951ee2'}        # what the page's button fits
ALL = {w for _, _, d in KINDS for w in d} | {'06f8b9a9'}
OF = {k: set(d) for k, _, d in KINDS}
# vehicles on four wheels or more that one drives
CLASSES = {'Muscle Cars', 'Sedans', 'SUVs', 'Coupes', 'Pickups', 'Sports', 'Supercars', 'Vans', 'Trucks', 'Off-Road Vehicles', 'Military',
           'Transport Vehicles', 'Emergency', 'Sports Classics', 'Compacts', 'Service', 'Commercial'}


def lists(cls, base):
    """The three lists of a car, as extra parts of the page. cls: its class; base: the words of its stock build."""
    if cls not in CLASSES:
        return []
    out = []
    for cid, label, names in KINDS:
        fac = next((w for w in names if w in base), None)
        opts = [{'w': w, 'name': n} for w, n in names.items() if w not in LOW or w in base]
        out.append(dict(id=cid, label=label, options=opts, factory=fac, none=not fac, group='Khác', raw_group='armour', ui_group='body', bumper_role='',
                        source='armour', manual=True))
    return out
