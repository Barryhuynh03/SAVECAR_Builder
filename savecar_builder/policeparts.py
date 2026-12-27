# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""What makes a car a police car, each kind in a list of its own: light set, roof light bar, siren sound, scanner, plate reader,
cargo partition, and the police spec.

The game keeps each kind in a slot of its own (no police car wears two of one kind), but the part data this tool started from put
them together under names such as "Police 1". What they are comes from Save Garage's own notes (engine/garage.py, LIGHTS AND
SIREN and POLICE SPEC; engine/garagepolice.py, garagepolicekit.py). A car is offered the parts its own police cars wear, the
game's or those players made; light bars and the two common sirens also where only other models have them.
"""
import functools

SPEC, SPEC_WORD = 'police_spec', 'ffffff01'      # not a part: it says the code is on the model's police spec
LIGHTS = 'police_lights'
BARS = {'5d95d924': 'Light bar 1', 'b7ec0dd7': 'Light bar 2', '60199928': 'Light bar 2, tinted', 'e858eeb0': 'Light bar 3', '2d16f82b': 'Light bar 5'}
SOUNDS = {'e98f6ca0': 'Siren, patrol cars', '0e9c0de4': 'Siren, Riot and Stockade', '1c31db84': 'Siren, Ambulance 1', 'aa2305b4': 'Siren, Ambulance 2',
          'df00dd2c': 'Siren, Sovereign 107', 'da316d9e': 'Siren, boats', 'e2ac8285': 'Siren, Verus', '2b131af2': 'Siren 8', '2f9a0694': 'Siren 9'}
COMMON = ('e98f6ca0', '0e9c0de4')
SETS = {w: '' for w in ('eceabcd5', '17d1d9dd', '5603ac09', '7e6c0562', '870403ea', '82972784', '62b94dc3')}
READERS = {'e367c789': 'Plate reader 1', '8d5b9a64': 'Plate reader 2', '02beeeee': 'Plate reader 3'}
PARTITIONS = {'5fa720ac': 'Cargo partition 1', 'ae17f492': 'Cargo partition 1', 'd9610e9b': 'Cargo partition 1',
              '009a9996': 'Cargo partition 2', '76e54f28': 'Cargo partition 2', 'a395a305': 'Cargo partition 2'}
# worn by police cars, purpose not known; several on one car, so each is a list of its own
UNKNOWN = {'105dbed7': 'Police part 4', '342a056c': 'Police part 5', 'f9678be7': 'Sirens part 4',
           '857478c1': 'Sirens part 1', 'f673d53c': 'Sirens part 2', 'e32aaeaa': 'Sirens part 3', '384f43c5': 'Siren part 1'}
KINDS = [(LIGHTS, 'Police light set', SETS), ('police_bar', 'Roof light bar', BARS), ('police_siren', 'Siren sound', SOUNDS),
         ('police_scanner', 'Police scanner', {'bae6a806': 'Police scanner'}), ('police_reader', 'Plate reader', READERS),
         ('police_partition', 'Cargo partition', PARTITIONS),
          # the pillar lamp: Save Garage's one-click look "Police spotlight" (ui/app.js) names the word, its slot is `searchlight`
          ('police_454727a6', 'Police spotlight', {'454727a6': 'Police spotlight'})] + [('police_' + w, n, {w: n}) for w, n in UNKNOWN.items()]
# parts seen on police cars that players shared, besides those of the game's own police cars
WORN = {'stanierg2': '02beeeee 5d95d924', 'montagne': '02beeeee 342a056c', 'buffalo6': '02beeeee 5d95d924 8d5b9a64', 'gauntlet4': 'f9678be7',
        'landstalker2': '454727a6 eceabcd5', 'granger': '454727a6 b7ec0dd7', 'ambulance2': '384f43c5 b7ec0dd7 f673d53c'}
ALL = {w for _, _, d in KINDS for w in d}
OF = {k: set(d) for k, _, d in KINDS}


@functools.lru_cache(maxsize=1)
def sets():
    """{light set: its name}: colours and the departments whose cars flash that way."""
    try:
        import garagepolicekit as gk
    except ImportError:
        return {w: 'Light set ' + w for w in SETS}
    who, colour = {w: [] for w in SETS}, {}
    for k in gk.MODELS.values():
        for w, c, _, ds in k.get('lights', ()):
            w = '%08x' % w
            colour[w] = c
            who.setdefault(w, []).extend([gk.DEPARTMENTS[d].replace(' Police', '').replace(' County Sheriff', '') for d in ds] or ['general'])
    say = {'red_blue': 'Red and blue', 'blue': 'Blue', 'amber': 'Amber'}
    return {w: '%s: %s' % (say.get(colour.get(w), 'Lights'), ', '.join(sorted(set(n))) or 'general') for w, n in who.items()}


def lists(worn, own, base, spec):
    """The lists of a car, as extra parts of the page. worn: the parts its police cars wear; own: those Save Garage's kit
    names for it; base: its stock parts; spec: whether the model has a police spec."""
    out = []
    for cid, label, names in KINDS:
        mine = {w for w in names if w in worn or w in own}
        offer = set(names) if cid == 'police_bar' else mine | set(COMMON) if cid == 'police_siren' else mine
        if not offer or cid == 'police_bar' and not mine:
            continue
        say = sets() if cid == LIGHTS else names
        opts = [{'w': w, 'name': say[w] + ('' if w in mine else ' (from other models)')} for w in names if w in offer]
        out.append(dict(id=cid, label=label, options=opts, factory=next((w for w in names if w in base), None), known=cid[7:] not in UNKNOWN))
    if spec:
        out.append(dict(id=SPEC, label='Police spec', options=[{'w': SPEC_WORD, 'name': 'On'}], factory=None, known=True))
    return [dict(x, group='Khác', raw_group='police', ui_group='police', bumper_role='', source='police', manual=True, none=not x['factory']) for x in out]
