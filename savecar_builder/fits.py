# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""How far off its place a part of one car lands on another, measured once on the game's own models.

fits.bin, packed: a byte for every part (row) on every car (column): 0 to 100 cm, plus 128 when the car's body hides most of it;
255: not known. It holds numbers only, no model, so it works on a PC without any 3D file."""
import functools
import json
import os
import struct
import zlib

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fits.bin')


@functools.lru_cache(maxsize=1)
def _table():
    try:
        with open(FILE, 'rb') as f:
            b = zlib.decompress(f.read())
        n = struct.unpack_from('<I', b)[0]
        h = json.loads(b[4:4 + n])
        cars, parts = {m: i for i, m in enumerate(h['cars'])}, {p: i for i, p in enumerate(h['parts'])}
        if len(b) != 4 + n + len(cars) * len(parts):
            raise ValueError
        return cars, parts, b[4 + n:]
    except (OSError, ValueError, KeyError, struct.error, zlib.error):
        return {}, {}, b''


def of(model, word, lender):
    """(cm off its place, whether the body hides it), or None when not known. word: a number."""
    cars, parts, t = _table()
    j, i = cars.get(model), parts.get('%08x:%s' % (int(word) & 0xffffffff, lender))
    v = 255 if i is None or j is None else t[i * len(cars) + j]
    return None if v == 255 else (v & 127, v > 127)
