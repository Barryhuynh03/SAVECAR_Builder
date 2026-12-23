# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The parts a car leaves the factory with, as Save Garage writes them into a save.

vehicleshare.bases() reads the words of a garagestock entry backwards (big endian; garage._build_words reads them right). Save
Garage only packs codes against them, where it does no harm, but a car made of them has parts the game doesn't know. Every use
of a stock build in SAVECAR_builder goes through here.
"""
import functools
import struct

import garage
import garagestock
import vehicleshare as vs

SEEN = 12       # this many backwards stock words in a code: Car Builder (this tool's first name) 0.3.1 or older made it


def _turn(w):
    return struct.unpack('<I', struct.pack('>I', w & 0xffffffff))[0]


@functools.lru_cache(maxsize=None)
def bases(mh):
    """vehicleshare.bases(mh) with the stock build the right way round."""
    out = []
    for kind, key, words in vs.bases(mh):
        if kind == vs.BASE_STOCK:
            raw = bytes.fromhex(garagestock.STOCK[mh]['parts_hex'])
            words = tuple(w for w in struct.unpack('<%dI' % (len(raw) // 4), raw))
        out.append((kind, key, tuple(w & 0xffffffff for w in words if w & 0xffffffff not in garage.TRACKER_WORDS)))
    return out


def factory(mh):
    """The stock parts as 8-digit words, in the game's order; () for a car without a known stock build."""
    b = bases(mh)
    return tuple('%08x' % w for w in b[0][2]) if b else ()


@functools.lru_cache(maxsize=None)
def _backwards(mh):
    b = bases(mh)
    return {'%08x' % _turn(w): '%08x' % w for w in b[0][2]} if b and b[0][0] == vs.BASE_STOCK else {}


def mend(car, place):
    """(car, whether it was changed): a decoded car with its backwards stock parts turned round. place: word -> its list, so that
    a stock part stays away where the car has another part of the same list."""
    bad = _backwards(int(car['model'], 16))
    if len([w for w in car['words'] if w in bad]) < SEEN:
        return car, False
    good = [w for w in car['words'] if w not in bad]
    held = {place(w) for w in good} - {None}
    out, seen = [], set()
    for w in car['words']:
        if w in bad:
            w = bad[w]
            if place(w) in held:
                continue
        if w not in seen:
            seen.add(w)
            out.append(w)
    return dict(car, words=out), True
