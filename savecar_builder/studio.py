# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The codes of Save Garage's high-quality studio: SGT1, SGT2 and SGT3 are read, SGT3 is written.

Such a code names a car, the parts put on it, each with the car it is from, and the lists left empty. It has no plate and
says nothing about parts that stay as they were. The layout is that of stPreReadHq and stPreCodeHq in Save Garage's ui/app.js
(expcodes' fork, GPL-3.0).
"""
import base64
import json
import re
import struct
import zlib

MOST, HEX = 2000, re.compile(r'[0-9a-f]{8}')


def _b64(t):
    return base64.b64decode(t + '=' * (-len(t) % 4), altchars=b'-_', validate=True)


def _read3(b):
    at = 0

    def take(n):
        nonlocal at
        if at + n > len(b):
            raise ValueError
        at += n
        return b[at - n:at]
    word = lambda: take(4).hex()
    many = lambda: struct.unpack('>H', take(2))[0]
    if take(1) != b'\x03':
        raise ValueError
    name = take(take(1)[0]).decode('utf-8', 'replace')
    model, items = word(), []
    for _ in range(take(1)[0]):
        frm = word()
        items += [(None, word(), frm) for _ in range(many())]
    items += [(word(), None, model) for _ in range(many())]
    if at != len(b):
        raise ValueError
    return name, model, items


def _read1(b):
    j = json.loads(b)
    if j.get('v') != 1 or not HEX.fullmatch(j['m']) or not all(HEX.fullmatch(x) for x in j['f']) or len(j['i']) > MOST:
        raise ValueError
    h = lambda x: '%08x' % (int(str(x), 36) & 0xffffffff)
    items = [(h(c), h(w), j['f'][f]) for c, w, f in j['i']]
    zero = '0' * 8
    return str(j.get('n') or ''), j['m'], [(None if c == zero else c, None if w == zero else w, f) for c, w, f in items]


def read(code):
    """{'name', 'model', 'items': [(list or None, word or None for an empty list, model it is from)]}. ValueError: not whole."""
    m = re.fullmatch(r'(?i:SGT)(\d{1,3})\.([A-Za-z0-9_-]+)', code)
    if not m:
        raise ValueError('share_not_code')
    if m[1] not in '123':
        raise ValueError('share_version')
    try:
        b = _b64(m[2])
        if m[1] == '2':
            z = zlib.decompressobj(-15)
            b = z.decompress(b, 1 << 20)
            if not z.eof:
                raise ValueError
        name, model, items = _read3(b) if m[1] == '3' else _read1(b)
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, struct.error, zlib.error, RecursionError):
        raise ValueError('share_bad_code') from None
    if not items or len(items) > MOST:
        raise ValueError('share_bad_code')
    return {'name': ''.join(c for c in name if c.isprintable())[:40], 'model': model, 'items': items}


def write(name, model, parts, none=()):
    """parts: [(word, model it is from)]; none: lists left empty."""
    by = {}
    for w, frm in parts:
        by.setdefault(frm, []).append(w)
    n = name[:40].encode()[:120]
    out = bytes([3, len(n)]) + n + bytes.fromhex(model) + bytes([len(by)])
    for frm, ws in by.items():
        out += bytes.fromhex(frm) + struct.pack('>H', len(ws)) + bytes.fromhex(''.join(ws))
    out += struct.pack('>H', len(none)) + bytes.fromhex(''.join(none))
    return 'SGT3.' + base64.urlsafe_b64encode(out).decode().rstrip('=')
