# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Parts told apart by their name in the game's files.

RIMS: rims that no Mod shop sells, so that Save Garage doesn't list them: most come with a car of the game, some are on none. The
names are from gta6-hash-database (NotHGM, MIT); each word is the joaat of its name, which tests/test_unsold.py works out again.
COATS: which coat of the car a "Painted" takes its colour from, read off the part lists of the 3D pack.
"""
RIMS = {
    'industrial': '7:8e1b6a8d 8:9d4708d8 9:07085c59 10:beb3ccc1 11:f786be66 12:db3685c6 15:3db44ac4 16:23fa1750 20:b28fba01',
    'retro': '1:c322a756 2:9bdf58d0 3:ae56fdbf 4:082bb16f 5:1cbada8d 6:d6aace66 7:f94f13b6 8:41e124d9 9:53d648c3 10:985550d4 11:abc7f7b9 12:b4100851 13:c65dacec 14:914442ba 15:a27ae527 16:fda79b87 17:0f213e7a 18:da4dd4cc 19:eb907751 20:15bcca51 21:0407a6e7 22:4b52b57c 23:393c114f 24:dcd7587f 25:cb643599 26:f21f0316 27:eedafc86',
    'serv911': '1:abb1e036 2:9f2e474b 3:ad78e3e0 4:82a28e34',
    'truck': '1:e5bd33d5 2:cff0083b 3:eba7bfa6 4:d559930a',
    'uni_70_classic': '4:89f123d1',
    'uni_80_classic': '3:4372d163',
    'uni_steel': '13:29603537'}
RIMS = {w: (kind, int(n)) for kind, l in RIMS.items() for n, w in (x.split(':') for x in l.split())}
COATS = {
    'P': ('027d2ab0 0c35bd36 0e4732c1 2128be35 2954c7e7 2fc8ffb2 319bfe19 3a5e7f0c 44ef8d15 4611995e 4be023de 4cda6d92 6ca5c600 746c0b7a '
         '7948f9d7 7ca31c5b 7f7a39d1 80f97f6b 8bd0dced 8f6c99f0 946e4477 99b74986 a5890d2d b0ce883c be66ce57 c59a03ab da5552f5 eacc6f2b '
         'fa62e35f fd5ba6ce '),
    'S': ('0094975c 1f241226 3783677c 3986e84b 4477a86f 4595b0dc 5a2bd6fa 5e6cc41f 60b74bbd 74c76571 94cc35b5 9b1d7bb2 a29fe0da d7c871ab '
         'e0047bcc ec1df686 eca347e0 f02bf66e f3538189 f64c3e11 '),
    'T': ('0bfd0d38 1605b65b 202c38ce 597355fc 66a8d96f 687e24d9 74307e6e 79c88f2c 8eafc001 b07a9cb9 cd19b516 ce130ac0 cf5be0d6 d8382c51 ')}
COATS = {w: c for c, l in COATS.items() for w in l.split()}
POLICE = ('Vapid Police Issue', 'Bravado Police Issue', 'Police Issue Rims', 'Police Issue Classic Fives')         # the only ones the game has a name for
KIND = {'retro': 'old', 'serv911': 'serv911', 'uni_70_classic': 'old', 'uni_80_classic': 'old', 'uni_steel': 'steel', 'industrial': 'industrial', 'truck': 'industrial'}
_on = {}


def file_of(word):
    """'rim_retro_005'"""
    kind, n = RIMS[word]
    return 'rim_%s_%s' % (kind, '%02d' % n if kind == 'serv911' else '%03d' % n)


def label(word):
    kind, n = RIMS[word]
    return POLICE[n - 1] if kind == 'serv911' else 'Rim %s %d' % (kind.replace('_', ' ').title(), n)


def worn(cars, catalogue):
    """{word of RIMS: [cars that the game itself has with it]}. catalogue(car): Save Garage's slots of a car."""
    if not _on:
        on = {w: [] for w in RIMS}
        for m in cars:
            for x in catalogue(m):
                for w in x['stock'] if x['slot'] in ('rims', 'rims_rear') else ():
                    if w in on and m not in on[w]:
                        on[w].append(m)
        _on.update(on)
    return _on
