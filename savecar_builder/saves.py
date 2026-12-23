# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""Saved builds and pinned parts, in one file of the user's own data folder.

The browser's storage belongs to one address: it looked empty whenever SAVECAR_builder started on another port, in another
browser, or after the browsing data was cleared. (Idea: zemabinks/save-garage keeps its Studio presets this way.)
"""
import json
import os
import shutil
import re
import sys
import threading
import time
import uuid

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
    return os.path.join(os.environ.get('XDG_DATA_HOME') or os.path.join(home, '.local', 'share'), 'savesavecar_builder')


def move_in():
    """The first start under this name: the saved builds and learned cars of Car Builder, the tool's first name, are copied over."""
    if os.environ.get('SAVECAR_BUILDER_DATA') or os.path.isdir(folder()):
        return
    old = os.path.join(os.path.dirname(folder()), 'CarBuilder' if sys.platform in ('win32', 'darwin') else 'car-builder')
    for name in ('saved.json', 'learned.json'):
        p = os.path.join(old, name)
        if os.path.isfile(p):
            os.makedirs(folder(), exist_ok=True)
            shutil.copyfile(p, os.path.join(folder(), name))


def path():
    return os.path.join(folder(), 'saved.json')


def _load(p):
    with open(p, encoding='utf-8') as f:
        d = json.load(f)
    if not isinstance(d, dict) or not isinstance(d.get('items'), list):
        raise ValueError('not a list of saved builds')
    return {'items': [x for x in d['items'] if _fine(x)], 'favs': [w for w in d.get('favs') or [] if _word(w)]}


def _word(w):
    return isinstance(w, str) and re.fullmatch('[0-9a-f]{8}', w) is not None


def _fine(x):
    return (isinstance(x, dict) and isinstance(x.get('name'), str) and isinstance(x.get('model'), str) and re.fullmatch(r'\w{1,60}', x['model']) is not None
            and isinstance(x.get('code', ''), str) and all(isinstance(x.get(k) or {}, dict) for k in ('set', 'fit', 'swap')))


def read():
    """{'items', 'favs'}. A damaged file is put aside and the copy before the last change is used."""
    p = path()
    for f in (p, p + '.bak'):
        try:
            return _load(f)
        except FileNotFoundError:
            continue
        except (ValueError, OSError) as e:
            if isinstance(e, OSError):
                raise SaveError(str(e))
            os.replace(f, '%s.damaged-%d' % (f, time.time()))
    return {'items': [], 'favs': []}


def _write(d):
    text = json.dumps(d, ensure_ascii=False)
    if len(d['items']) > MAX_ITEMS or len(text) > MAX_BYTES:
        raise SaveError('too many saved builds')
    p = path()
    os.makedirs(folder(), exist_ok=True)
    tmp = p + '.new'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    if os.path.exists(p):
        os.replace(p, p + '.bak')
    os.replace(tmp, p)


def _same(x):
    return json.dumps([x.get(k) for k in ('name', 'model', 'plate', 'set', 'fit', 'code')] + [x.get('swap') or {}], sort_keys=True)


def change(req):
    """req: {'add': [builds]} | {'remove': id} | {'favs': [words]}, or several of them. -> read(), and how many were added"""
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
        for x in d['items']:
            x.setdefault('id', uuid.uuid4().hex)
        _write(d)
        return dict(d, added=n)
