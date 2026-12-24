# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Saved builds and pinned parts, in one file of the user's own data folder.

The browser's storage belongs to one address: it looked empty whenever SAVECAR_builder started on another port, in another
browser, or after the browsing data was cleared. (Idea: zemabinks/save-garage keeps its Studio presets this way.)
"""
import json
import os
import re
import shutil
import sys
import threading
import time
import uuid

import files

LOCK = threading.Lock()
MAX_ITEMS, MAX_BYTES = 2000, 24 * 1024 * 1024


class SaveError(Exception):
    pass


def folder():
    own = os.environ.get('SAVECAR_BUILDER_DATA')
    if own:
        return own
    home = os.path.expanduser('~')
    if sys.platform == 'win32':
        return os.path.join(os.environ.get('LOCALAPPDATA') or home, 'SAVECAR_builder')
    if sys.platform == 'darwin':
        return os.path.join(home, 'Library', 'Application Support', 'SAVECAR_builder')
    return os.path.join(os.environ.get('XDG_DATA_HOME') or os.path.join(home, '.local', 'share'), 'savecar_builder')


def move_in():
    """The first start under this name: the saved builds and learned cars of Car Builder, the tool's first name, are copied over."""
    if os.environ.get('SAVECAR_BUILDER_DATA') or os.path.isdir(folder()):
        return
    base, part = os.path.dirname(folder()), folder() + '.moving'
    old = os.path.join(base, 'CarBuilder' if sys.platform in ('win32', 'darwin') else 'car-builder')
    try:
        if os.path.isdir(os.path.join(base, 'savesavecar_builder')):    # the name this folder had on Linux by mistake
            os.rename(os.path.join(base, 'savesavecar_builder'), folder())
            return
        have = [n for n in ('saved.json', 'learned.json') if os.path.isfile(os.path.join(old, n))]
        if have:
            os.makedirs(part, exist_ok=True)
            for name in have:
                shutil.copyfile(os.path.join(old, name), os.path.join(part, name))
            os.rename(part, folder())                   # last: a copy cut short is done again at the next start
    except OSError as e:
        print('Car Builder: %s' % e, file=sys.stderr)


def path():
    return os.path.join(folder(), 'saved.json')


def _load(p):
    """The saved builds and pins in p, or None without such a file. odd: entries this version can't use, kept as they are."""
    d = files.read_json(p, dict)
    if d is None:
        return None
    if not isinstance(d.get('items'), list):
        raise ValueError('not a list of saved builds')
    favs, odd = d.get('favs'), d.get('odd')
    return {'items': [x for x in d['items'] if _fine(x)], 'favs': [w for w in favs if _word(w)] if isinstance(favs, list) else [],
            'odd': [x for x in d['items'] if not _fine(x)] + (odd if isinstance(odd, list) else [])}


def _word(w):
    return isinstance(w, str) and re.fullmatch('[0-9a-f]{8}', w) is not None


def _fine(x):
    return (isinstance(x, dict) and isinstance(x.get('name'), str) and isinstance(x.get('model'), str) and re.fullmatch(r'\w{1,60}', x['model']) is not None
            and isinstance(x.get('code', ''), str) and all(isinstance(x.get(k) or {}, dict) for k in ('set', 'fit', 'swap')))


def read():
    """{'items', 'favs', 'odd', 'damaged'}. A damaged file is put aside and the copy before the last change is used.
    damaged: files put aside just now, for the page to say so."""
    bad = []
    for f in (path(), path() + '.bak'):
        try:
            d = _load(f)
        except ValueError:
            bad.append(os.path.basename(files.put_aside(f)))
            continue
        except OSError as e:
            raise SaveError(str(e)) from None
        if d is not None:
            return dict(d, damaged=bad)
    return {'items': [], 'favs': [], 'odd': [], 'damaged': bad}


def _write(d):
    text = json.dumps({k: d[k] for k in ('items', 'favs', 'odd') if d[k] or k != 'odd'}, ensure_ascii=False)
    if len(d['items']) > MAX_ITEMS or len(text) > MAX_BYTES:
        raise SaveError('too many saved builds')
    p = path()
    os.makedirs(folder(), exist_ok=True)
    if os.path.exists(p):
        with open(p, 'rb') as f:
            files.write_whole(p + '.bak', f.read())
    files.write_whole(p, text)


def _same(x):
    return json.dumps([x.get(k) for k in ('name', 'model', 'plate', 'set', 'fit', 'code')] + [x.get('swap') or {}], sort_keys=True)


def change(req):
    """req: {'add': [builds]} | {'remove': id} | {'favs' | 'addFavs' | 'dropFavs': [words]}, or several of them. -> read(), and how many were added"""
    with LOCK:
        d, n = read(), 0
        if isinstance(req.get('add'), list):
            have, new = {_same(x) for x in d['items']}, []
            for x in req['add']:
                if _fine(x) and _same(x) not in have:
                    have.add(_same(x))
                    new.append(dict(x, name=x['name'][:120], id=uuid.uuid4().hex))
            d['items'], n = new + d['items'], len(new)
        if isinstance(req.get('remove'), str):
            d['items'] = [x for x in d['items'] if x.get('id') != req['remove']]
        if isinstance(req.get('favs'), list):
            d['favs'] = sorted({w for w in req['favs'] if _word(w)})[:5000]
        if isinstance(req.get('addFavs'), list):
            d['favs'] = sorted(set(d['favs']) | {w for w in req['addFavs'] if _word(w)})[:5000]
        if isinstance(req.get('dropFavs'), list):
            d['favs'] = [w for w in d['favs'] if w not in req['dropFavs']]
        for x in d['items']:
            x.setdefault('id', uuid.uuid4().hex)
        _write(d)
        return dict(d, added=n)
