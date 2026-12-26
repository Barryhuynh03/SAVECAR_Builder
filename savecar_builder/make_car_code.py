#!/usr/bin/env python3
# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
# Helpers copied from Save Garage, Copyright (C) 2026 NotHGM.
r"""Make a Save Garage SGV2 car share code from a model and a list of mod parts, with Save Garage's own engine.

Runs Save Garage's real pipeline on a throw-away synthetic save: the game's stock build of the model is parked in a
garage, the Mod shop edit is applied (the engine refuses any part that isn't an option of that slot for that model),
the car is exported as a share code and the code is decoded again as a check. Nothing touches a real
save.

Needs a Save Garage install or source with its `engine` folder (1.65.0 tested). On the Windows zip build, use its own
Python:   python\python.exe make_car_code.py --engine engine --model elegy --set spoiler=be2a836b --set rims=2554f857
Options: --plate "JDM 90EL" (8 chars A-Z 0-9 space), --set slot=word (repeat; word = 8 hex from
the model's block in references/vehicles/parts/, or "none" for stock/empty),
--fit new=old (repeat; wheel fitment / suspension by PART SWAP: camber, ride height, tyre size... from
references/vehicles/wheels.md; old = the factory word or none. EXPERIMENTAL).

The synthetic-save helpers below are copied from Save Garage's tests (synth.py, test_garage_plates.py,
test_garage_upgrades.py), GNU GPL v3, Copyright (C) 2026 NotHGM.
"""
import argparse
import json
import os
import struct
import sys
import zlib

ap = argparse.ArgumentParser()
ap.add_argument('--engine', required=True, help='path to Save Garage engine folder')
ap.add_argument('--model', required=True, help='model name, e.g. elegy (column "model" in models.tsv)')
ap.add_argument('--set', action='append', default=[], help='slot=word8hex or slot=none')
ap.add_argument('--plate', default='SG CUSTM')
ap.add_argument('--fit', action='append', default=[], help='new=old: put word new, take out word old (camber, ride height, tyre size... via PART SWAP; old = the factory word or none)')
ap.add_argument('--swap', action='append', default=[], help="slot=word8hex: a part of another car, in a slot this car has")
ap.add_argument('--base-code', default='', help='start from the car of this code (its parts, rows and preset) and not from the stock build')
A = ap.parse_args()
sys.path.insert(0, os.path.abspath(A.engine))
import featurelib as fl  # noqa: E402
import garage  # noqa: E402
import money  # noqa: E402
import vehicleshare as vs  # noqa: E402
M32 = 0xffffffff
PREFIX = 0x1122334400000000


GROUP_KEYS = {'int32': '$0x085ee24c', 'float': '$0x0d49085d', 'bool': '$0x77096582', 'u8': '$0x456ae73c',
              'int16': '$0xa17a2c2b', 'u32': '$0x40ee3695', 'int64': '$0x97232209'}


def container(sections):
    """JSAV bytes from [(section hash, section text)], in that order, padded to 16 bytes."""
    head = bytearray(b'JSAV' + struct.pack('<III', 3, len(sections), 0) + b'\0' * (20 * len(sections)))
    entries = []
    for h, text in sections:
        entries.append([h, 1, 0, len(head), len(text)])
        head += text
    out = bytearray(head)
    for i, e in enumerate(entries):
        struct.pack_into('<IIIII', out, 16 + 20 * i, *e)
    out += b'\0' * ((-len(out)) % 16)
    return bytes(out)


def code_section(sec_hash, payload):
    """A code-block section {"$0x7a47cb05": {"$0x<hash>": payload}} as compact JSON bytes."""
    return json.dumps({fl.CODE: {fl.key(sec_hash): payload}}, separators=(',', ':')).encode()


def _tok(kind, v):
    if kind == 'bool':
        return 'true' if v else 'false'
    if kind == 'float':
        return '%.6f' % v
    return '%d' % v


def stats_section(rows):
    """Stats section 0635cbd9 from [(kind, base, qualifier or 0, owner, value)]; names or hashes as in featurelib."""
    bases, quals, owners = [], [0], []
    idx = {}

    def index(table, x):
        h = fl.h(x) if x else 0
        if (id(table), h) not in idx:
            idx[(id(table), h)] = len(table)
            table.append(h)
        return idx[(id(table), h)]
    idx[(id(quals), 0)] = 0
    groups = {}
    for kind, base, qual, owner, value in rows:
        g = groups.setdefault(kind, ([], [], [], []))
        g[0].append(index(bases, base))
        g[1].append(index(quals, qual))
        g[2].append(index(owners, owner))
        g[3].append(_tok(kind, value))
    parts = []
    for kind, (b, q, o, v) in groups.items():
        parts.append('"%s":{"$0x92f37a48":[%s],"$0x4d20ff5b":[%s],"$0x46be9d78":[%s],"$0x450ce2f0":[%s]}' % (
            GROUP_KEYS[kind], ','.join(map(str, b)), ','.join(map(str, q)), ','.join(map(str, o)), ','.join(v)))
    parts.append('"$0x50983a95":[%s]' % ','.join(map(str, bases)))
    parts.append('"$0x592f1d24":[%s]' % ','.join(map(str, quals)))
    parts.append('"$0xe93457ea":[%s]' % ','.join(map(str, owners)))
    return ('{"%s":{"$0x0635cbd9":{%s}}}' % (fl.CODE, ','.join(parts))).encode()


def record(plate=b'EN4  76T', street=False, words=(0x11111111, 0x22222222), end=0x00a10000, spec='chavosxs'):
    """A vehicle record in the game's layout: header, the parts words, the plate TLV alone (the garage form) or tags 2-9
    (the street form, tags 3, 4 and 5 flagged as the game writes them), and the end marker."""
    body = bytearray(42 + 4 * len(words))
    struct.pack_into('<IIII', body, 4, 0, 10, 1, garage.J(spec + '_base_spec'))
    struct.pack_into('<I', body, 20, garage.J(spec))
    struct.pack_into('<HHHH', body, 24, 0x1234, 1, 0, 4 * len(words) + 4)
    struct.pack_into('<H', body, 38, len(words))
    for i, w in enumerate(words):
        struct.pack_into('<I', body, 42 + 4 * i, w)
    tags = [(7, plate)] if not street else [(t, plate if t == 7 else bytes(4 * t)) for t in range(2, 10)]
    for t, data in tags:
        body += struct.pack('<III', t, len(data), int(t in (3, 4, 5))) + data
    body += struct.pack('<III', M32, end, 0)
    struct.pack_into('<I', body, 0, len(body))
    return bytes(body)


def section(recs):
    """A Vehicles section (7e56d644) holding these records, compact as the game writes it."""
    rows = [{garage.K_REC_ID: rid, garage.K_REC_VER: 1, garage.K_REC_CRC: crc, garage.K_REC_BYTES: {'$content': 'char_array', '$data': list(raw)}}
            for rid, crc, raw in recs]
    return code_section(garage.SEC_VEH, {garage.K_RECORDS: rows})


def _col(content, vals):
    return {'$content': content, '$data': list(vals)}


def _make_garage_save(cars_spec):
    """Build a minimal synthetic JSAV save with one 3-spot garage holding cars_spec.

    Each entry in cars_spec is a dict:
      model: str (e.g. 'chavosxs')
      spot: int (0..2)
      key: int (SaveKey / record id)
      plate: bytes (8 bytes, default b'EN4  76T')
      street: bool (default False)
      words: tuple of u32 (default (0x11111111, 0x22222222))
      kids: list of (slot_hash, item_hash) direct children under the vehicle
      signed_crc: bool (write CRC as signed int32)
    """
    # Pick one 2-spot garage and one 1-spot garage from garagedata.PROPERTIES (3 spots total)
    prop2 = next(p for p in garage.PROPERTIES.values()
                 if p['kind'] == 'garage' and len(p['containers']) == 1 and p['containers'][0][3] == garage.J('garage_02'))
    prop1 = next(p for p in garage.PROPERTIES.values()
                 if p['kind'] == 'garage' and len(p['containers']) == 1 and p['containers'][0][3] == garage.J('garage_01'))

    main_rows = []
    veh_rows = []
    parents = []
    items = []

    def p_idx(pg):
        if pg not in parents:
            parents.append(pg)
        return parents.index(pg)

    def add_main(guid, pg, item, slot, qty=1, eq=False):
        idx = len(main_rows)
        main_rows.append((guid, p_idx(pg), item & M32, slot & M32, qty, eq))
        items.append((idx << 4) | 1)

    def add_veh(guid, pg, item, slot, park, serial, key, bits, pid):
        idx = len(veh_rows)
        veh_rows.append((guid, p_idx(pg), item & M32, slot & M32, 1, False,
                         0, garage._s32(park), garage._s32(serial), 0, 0, garage._s32(key),
                         bits, 0, garage._s32(pid), 0, 0, True, 0))
        items.append((idx << 4) | 2)

    g_root = PREFIX | 1
    g_prop_store = PREFIX | 2
    g_impound = PREFIX | 3
    g_excl = PREFIX | 4

    add_main(g_root, g_root, garage.J('character'), garage.J('slotid_root'))
    add_main(g_prop_store, g_root, garage.PROPERTY_STORAGE, garage.J('slotid_storage'))
    add_main(g_impound, g_root, garage.IMPOUND_STORAGE, garage.J('slotid_storage'))
    add_main(g_excl, g_root, garage.EXCLUSIVE, garage.J('slotid_storage'))

    def mount_prop(p, base):
        ci, cs, co, gi, go = p['containers'][0]
        gp_id, gc_id, gg_id = PREFIX | base, PREFIX | (base + co), PREFIX | (base + go)
        add_main(gp_id, g_prop_store, p['id'], garage.S_PROPERTY)
        add_main(gc_id, gp_id, ci, cs)
        add_main(gg_id, gc_id, gi, garage.S_GARAGE)
        return gg_id, p['id']

    g_gar2, pid2 = mount_prop(prop2, 10)
    g_gar1, pid1 = mount_prop(prop1, 20)
    spot_map = {0: (g_gar2, pid2, 0), 1: (g_gar2, pid2, 1), 2: (g_gar1, pid1, 0)}

    recs = []
    next_g = 100
    for i, c in enumerate(cars_spec):
        m = next(x for x in garage.MODELS.values() if x['name'] == c['model'])
        vg = PREFIX | next_g
        next_g += 1
        gar_guid, pid, k_spot = spot_map[c['spot']]
        spot_h = garage.SPOT[k_spot]
        key = c['key']
        add_veh(vg, gar_guid, m['item'], spot_h, spot_h, 0x5000 + i, key, garage.PARKED_BITS if key else 0, pid)
        for sl, it, *eq in c.get('kids', ()):
            kg = PREFIX | next_g
            next_g += 1
            add_main(kg, vg, it, sl, qty=1, eq=bool(eq and eq[0]))
        if key:
            raw = record(plate=c.get('plate', b'EN4  76T'), street=c.get('street', False),
                            words=c.get('words', (0x11111111, 0x22222222)), spec=c['model'])
            crc = zlib.crc32(raw) & M32
            if c.get('signed_crc'):
                crc = garage._s32(crc)
            recs.append((key, crc, raw))

    main_obj = {
        garage.G: _col('int64_array', [r[0] for r in main_rows]),
        garage.P: _col('int_array', [r[1] for r in main_rows]),
        garage.I: _col('uint_array', [r[2] for r in main_rows]),
        garage.S: _col('uint_array', [r[3] for r in main_rows]),
        garage.Q: _col('int_array', [r[4] for r in main_rows]),
        garage.F: [r[5] for r in main_rows],
    }
    veh_types = ('int64_array', 'int_array', 'uint_array', 'uint_array', 'int_array', None,
                 'int_array', 'int_array', 'int_array', 'int_array', 'int_array', 'int_array',
                 'uint_array', 'int_array', 'int_array', 'int_array', 'int_array', None, 'int_array')
    veh_obj = {}
    for ci, col_key in enumerate(garage.VEH_COLUMNS):
        vals = [r[ci] for r in veh_rows]
        veh_obj[col_key] = vals if veh_types[ci] is None else _col(veh_types[ci], vals)

    empty_sub = {k: ([] if k == garage.F else _col('int_array', [])) for k in garage.MAIN_COLUMNS}
    inv0 = {
        garage.K_INV_ID: garage.LUCIA,
        money.K_MAIN: main_obj,
        garage.K_VEH: veh_obj,
        money.K_SUBLISTS[1]: dict(empty_sub),
        money.K_SUBLISTS[2]: dict(empty_sub),
        money.K_SUBLISTS[3]: dict(empty_sub),
        money.K_ITEMS: _col('int_array', items),
        money.K_PARENTS: _col('int64_array', parents),
    }
    sec_inv = code_section(money.SEC_INV, {garage.K_INVS: [inv0]})
    sec_veh = section(recs)
    sec_stats = stats_section([('int32', 'propertiesowned', 0, fl.STORY, 1)])
    return container([(money.SEC_INV, sec_inv), (garage.SEC_VEH, sec_veh), (fl.STATS, sec_stats)])


def main():
    mh = garage.J(A.model)
    if mh not in garage.MODELS:
        sys.exit('unknown model: %s' % A.model)
    cat = {s['slot']: s for s in garage._mod_catalogue(mh)}
    want = {}
    for x in A.set:
        k, _, v = x.partition('=')
        v = v.strip().lower().replace('0x', '')
        if k not in cat:
            sys.exit('model %s has no slot %s' % (A.model, k))
        want[k] = None if v in ('none', '') else v
    base = vs.decode(A.base_code) if A.base_code else None
    if base:
        if int(base['model'], 16) != mh & M32:
            sys.exit('the base code is of another model')
        donor = [int(w, 16) for w in base['words']]
    else:
        import garagestock      # read here and not by vs.bases, which has the words of a stock build backwards (stock.py)
        bases = vs.bases(mh)
        if not bases:
            sys.exit('no stock build known for this model')
        donor = bases[0][2]
        if bases[0][0] == vs.BASE_STOCK:
            raw = bytes.fromhex(garagestock.STOCK[mh]['parts_hex'])
            donor = [w for w in struct.unpack('<%dI' % (len(raw) // 4), raw) if w not in garage.TRACKER_WORDS]
        try:                    # the ordinary build where Save Garage's only one is a one-off (stock.py)
            sys.path.append(os.path.dirname(os.path.abspath(__file__)))
            import plainstock
            donor = [int(w, 16) for w in plainstock.PLAIN[A.model].split()]
        except (ImportError, KeyError):
            pass
    trunk = garage.MODELS[mh].get('trunk') or 4
    key = 0x1001
    kids = [(garage.J('slotid_trunk'), garage.J('vehicle_trunk_storage_%d' % trunk))]
    if base:
        rows = [(int(sl, 16), int(it, 16), eq) for it, sl, eq, _ in base['rows']]
        kids = rows + ([] if any(r[0] == kids[0][0] & M32 for r in rows) else kids)
    plate = A.plate.upper().encode()
    b = _make_garage_save([{'model': A.model, 'spot': 0, 'key': key, 'plate': plate, 'words': tuple(donor), 'kids': kids}])
    if want:
        b, _ = garage.apply(b, {'mods': [{'key': fl.hexid(key), 'set': want}], 'experimental': True})
    # the base's own part of every slot that is set anew goes out
    after = {int(w, 16) if isinstance(w, str) else w for c in garage.read(b)['vehicles'] if c.get('key') in (fl.hexid(key), key) for w in (c['mods'].get('words') or [])} if base and want else None
    replaced = {w & M32 for w in donor} - after if after is not None else set()
    put, drop = [], []
    for x in A.fit:
        n, _, o = x.partition('=')
        if n.strip():
            put.append(n.strip().lower().replace('0x', ''))
        o = o.strip().lower().replace('0x', '')
        if o and o != 'none':
            drop += o.split('+')
    if put or drop:
        b, _ = garage.apply(b, {'mmSwaps': [{'key': fl.hexid(key), 'put': put, 'drop': drop}], 'experimental': True})
    swap = dict(x.split('=', 1) for x in A.swap)
    if swap:
        held = {w & M32 if not isinstance(w, str) else int(w, 16) for c in garage.read(b)['vehicles'] if c.get('key') in (fl.hexid(key), key) for w in (c['mods'].get('words') or [])}
        b, _ = garage.apply(b, {'partSwaps': [{'key': fl.hexid(key), 'set': swap}], 'experimental': True})
    car = next(c for c in garage.read(b)['vehicles'] if c.get('key') in (fl.hexid(key), key))
    if swap:            # the parts the lent ones took the place of
        replaced |= held - {w & M32 if not isinstance(w, str) else int(w, 16) for w in (car['mods'].get('words') or [])}
    have = set(fl.hexid(w) if not isinstance(w, str) else w.lower() for w in (car['mods'].get('words') or []))
    miss = [w for w in put if w not in have] + [w for w in drop if w in have]
    if miss:
        sys.exit('fitment not applied: %s' % miss)
    got = {k: v['part'] for k, v in car['mods']['slots'].items() if k in want}
    if got != want:
        sys.exit('mods not applied as asked: %s' % got)
    code = vs.export(b, car['key'])['code']
    if base:            # what the save doesn't hold comes from the base: its preset, name and spec
        car0 = vs.decode(code)
        code = vs.encode(dict(base, plate=car0['plate'], words=car0['words'], rows=car0['rows']))
        import garageplates         # words printed on the base's own plate: the plate asked for takes their place
        replaced |= {w & M32 for w in garageplates.PLATE_TEXT_WORDS}
        gone = set(base['words']) - set(car0['words']) - set(drop) - {w for w in base['words'] if int(w, 16) in replaced}
        if gone:
            sys.exit('parts of the base lost: %s' % sorted(gone)[:5])
    # round trip: decode, then import into a second synthetic save and read it back
    car2 = vs.decode(code)
    left = {fl.hexid(w) if not isinstance(w, str) else w.lower() for w in [*put, *(v for v in want.values() if v)]} - {w.lower() for w in car2['words']}
    if left:            # never a code without something the page shows
        sys.exit('fitment not applied: %s' % sorted(left))
    if swap:
        lost = [w for w in swap.values() if w.lower() not in {x.lower() for x in car2['words']}]
        if hasattr(vs, 'other_parts'):      # what an import would leave out
            mine = {w.lower() for w in swap.values()}
            lost += [x['word'] for x in vs.other_parts(car2)[1] if x['word'].lower() in mine]
        if lost:
            sys.exit('lent part lost: %s' % lost)
    print(json.dumps({'model': A.model, 'plate': car['plate'], 'perf': car.get('perf'), 'mods': got, 'fit': put, 'swap': swap, 'code': code}, indent=1))


if __name__ == '__main__':
    try:
        main()
    except fl.FeatureError as e:
        sys.exit('Save Garage refused it: %s (a part not offered for that slot?)' % e)
