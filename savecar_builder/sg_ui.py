# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""What the page shows from Save Garage's own ui folder: its files, its 3D viewer with small fixes laid over it, and its
pictures. Nothing in that folder is changed.

The viewer fixes are from zemabinks/save-garage, an unofficial version of Save Garage (GPL-3.0 with the additional terms in
Save Garage's NOTICE; commit 53032ec and others), some of them shortened:
  wheels.patch   tilted wheels keep their width at another rim size; ride height keeps each axle's contact with the ground
  livery.patch   liveries of two layers; carbon stays visible under a livery; a body livery stays off the lamps
  loading.patch  bone textures freed with their model; a rim zone file that failed is asked for again
  memory.patch   the copies of tyre and look geometry freed with their car (about 21 MB at every change of a part)
  leaving.patch  a car given up on while it loads: what comes in late is freed, and the next car does not wait for its reads;
                 a borrowed shifter head drawn once
Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

A patch goes in whole or not at all: only when each of its places is in the file exactly once. A later Save Garage that
changed those lines, or has the fix already, is simply shown as it is.

Pictures are for vehicles without a 3D file. First the one Save Garage itself has on this PC (ui/art/vehicles). Else, for
the vehicles in PAGES, the picture on that vehicle's page of GTA VI Explorer (https://six.mics.dev, a fan site by Mic Scripts). Those are not copied into Car
Builder: the page shows them from that site, with its name and a link, and only while such a vehicle is open.
Checked by eye on 22 December 2026. Left out because the picture is broken: rhino, ridgway."""
import os
import re
import sys


def file(ui, rel):
    """The path of a Save Garage page file the 3D view may use (its viewer and vendor/**/*.js), or None."""
    if '\\' in rel or not rel.endswith('.js') or not (rel in ('viewer3d.js', 'quality3d.js', 'garage3d.js') or rel.startswith('vendor/')):
        return None
    if any(p in ('', '.', '..') for p in rel.split('/')):
        return None
    path = os.path.join(ui, *rel.split('/'))
    return path if os.path.isfile(path) else None


def hq_viewer(ui):
    """True when this Save Garage's viewer can put a high-quality car together (1.59.0 or later)."""
    path = file(ui, 'viewer3d.js')
    if not path:
        return False
    with open(path, encoding='utf-8') as f:
        return 'async loadHQ(' in f.read()


# ---- the viewer and its fixes
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web', 'patches')
NAMES = ('wheels', 'livery', 'loading', 'memory', 'leaving')
_seen = {}


def hunks(text):
    """[(old, new)] of a unified diff of one file."""
    out = []
    for part in ('\n' + text).split('\n@@ ')[1:]:
        lines = part.split('\n')[1:]
        if lines and not lines[-1]:
            lines.pop()
        out.append(('\n'.join(x[1:] for x in lines if x[:1] != '+'), '\n'.join(x[1:] for x in lines if x[:1] != '-')))
    return out


def apply(source, names=NAMES, folder=DIR):
    """(patched source, names of the patches that went in)"""
    text, done = source.replace('\r\n', '\n'), []
    for name in names:
        try:
            with open(os.path.join(folder, name + '.patch'), encoding='utf-8') as f:
                edits = hunks(f.read())
        except OSError:
            continue
        t = text
        for old, new in edits:
            if t.count(old) != 1:
                break
            t = t.replace(old, new)
        else:
            text = t
            done.append(name)
    return text, done


def viewer(path):
    st = os.stat(path)
    key = (path, st.st_mtime_ns, st.st_size)
    if key not in _seen:
        with open(path, encoding='utf-8') as f:
            _seen.clear()
            _seen[key] = apply(f.read())
        lost = [n for n in NAMES if n not in _seen[key][1]]
        if lost:
            print('[3D] this Save Garage takes no: %s' % ', '.join(lost), file=sys.stderr)
    return _seen[key]


# ---- pictures
SITE = 'https://six.mics.dev/'
PAGES = {
    'crake': 'crake', '216cstreamer': 'streamer-216-c', 'cliffhanger': '72-cliffhanger', 'crusher': 'crusher', 'scorcher': 'scorcher',
    'schutzen': 'schutzen', 'tractor2': '99-fieldmaster', 'bulldozer': 'bulldozer', 'furrowtc2350': 'furrow-tc-2350', 'hermes': '50-hermes',
    'bfinjection4': '73-injection', 'bandito': '77-bandito', 'parkland': '71-parkland', 'baletrailer': 'bale-trailer', 'quadtrailer': 'quad-trailer',
    'sprayer': 'sprayer', 'metromule': 'metromule', 'spreader': 'spreader', 'voyager': 'voyager', 'wheelchair': 'wheelchair',
    'golfcarthotrod': '32-golfer', 'caddy2': '82-caddy', 'telehandler': 'th42-telehandler', 'cretacean': 'cretacean',
}


def local(ui, model):
    """The path of Save Garage's own picture of a model, or None."""
    if not re.fullmatch(r'[a-z0-9_]{1,60}', model or ''):
        return None
    p = os.path.join(ui, 'art', 'vehicles', model + '-320.webp')
    return p if os.path.isfile(p) else None


def picture(ui, model):
    """{'pic': address} or {'pic', 'page'} for one from the site; {} when there is none."""
    if local(ui, model):
        return {'pic': '/pic/%s.webp' % model}
    slug = PAGES.get(model)
    return {'pic': SITE + 'img/renders/vehicles/%s.webp' % slug, 'page': SITE + 'vehicles/' + slug} if slug else {}


def find(ui, name):
    """The path of a picture asked for as <model>, plates/<design> or standouts/<model>-<preset>, or None."""
    m = re.fullmatch(r'(plates/[0-9a-f]{8}|standouts/[0-9a-f]{8}-[0-9a-f]{8})', name or '')
    if not m:
        return local(ui, name)
    p = os.path.join(ui, 'art', *name.split('/')) + '.webp'
    return p if os.path.isfile(p) else None


def plate(ui, word):
    """{'pic': address} of a plate design's picture; {} when there is none."""
    try:
        import garageplatedesigns as designs
        name = 'plates/' + designs.WORD[int(word, 16)][0]
    except (ImportError, KeyError, AttributeError, ValueError):
        return {}
    return {'pic': '/pic/%s.webp' % name} if find(ui, name) else {}
