# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Wide bodies: the three the game has, and the cars that can borrow one.

A kit is one part word in the Body Kit list. The game hangs its pieces on the bones of the same name (chassis, front wings, front
bumper), so on another car the arches are over the wheels only when those bones and the wheels sit at the same spots. HOSTS was
measured on the game's own models and looked at one by one in 3D; it holds names only. Not tried in the game yet.
"""
SLOT = '9bbfb64c'       # the list "Body Kit"
KITS = {'elegy': ('dd804ee6', "Body Kit Widearch ('90 Elegy)"), 'cometretro': ('6840fec1', "Body Kit Widearch ('88 Comet)"), 'dubsta': ('f4649856', 'Dre Bodywork (Dubsta)')}
HOSTS = {       # random builds and the page
    'elegy': 'growler animus lowline vstr carbonizzare'.split(),
    'cometretro': 'growler coquette4 vectre zion2 feroci woodland'.split(),
    'dubsta': 'hellion aleutian granger'.split(),       # this kit is a whole lower body with window frames: on most others they stick out
}
BY_HAND = {     # the arches are about right, but a piece shows where it shouldn't: only for a pick made by hand
    'elegy': 'tempesta vitello stanierg2 buffalo neon'.split(),
    'cometretro': 'tulip2 elegy carbonizzare akane'.split(),
    'dubsta': 'cavalcade3 reblagts dorado mesa baller8'.split(),
}


def lent(model):
    """[{w, name, from, x}] of the wide bodies other cars lend to this one; x: not for random builds."""
    return [dict({'w': KITS[m][0], 'name': KITS[m][1], 'from': m}, **({'x': True} if by is BY_HAND else {}))
            for by in (HOSTS, BY_HAND) for m, cars in by.items() if model in cars]
