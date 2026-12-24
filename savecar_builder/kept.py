# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""3D models that Save Garage itself has kept on this PC.

An official Save Garage with "models3d": {"cache": true} in its config.json keeps every model the player opens, in its data
folder's assets3d-cache. That folder is only read: nothing is asked of savegarage.dev, and no key or grant of Save Garage is
used. A car the player never opened in 3D there has no files here. Cars that can be shown are also kept in the user's own
SAVECAR_builder folder (Store), so they stay when Save Garage's cache is emptied or its list of files changes.
The whole car is one of the game's configurations: ui/garage3d.js puts it together from manifest.json (its FORMAT note).
"""
import json
import os
import re
import shutil
import sys
import threading

import files
import saves

FOLDER = 'assets3d-cache'
REL = re.compile(r'(?:[A-Za-z0-9_][A-Za-z0-9._@-]{0,160}/){0,10}[A-Za-z0-9_][A-Za-z0-9._@-]{0,160}\.glb')


def folders(app):
    """Where Save Garage may keep them: the folder it runs from, or the desktop app's own data folder."""
    home = os.path.expanduser('~')
    base = (os.environ.get('LOCALAPPDATA') or home if os.name == 'nt' else os.path.join(home, 'Library', 'Application Support') if sys.platform == 'darwin'
            else os.environ.get('XDG_DATA_HOME') or os.path.join(home, '.local', 'share'))
    own = os.environ.get('SAVEGARAGE_DATA')
    return [os.path.join(d, FOLDER) for d in ([own] if own else []) + [os.path.join(app, 'data'), os.path.join(base, 'SaveGarage')]]


class Kept:
    def __init__(self, app):
        self.app, self._at, self._cars, self._roots = app, None, {}, []

    def cars(self):
        """{model hash: its entry in manifest.json}, read again when a file changes. With several folders that hold models
        (the tool's own copy of Save Garage and the desktop app) the newest list counts, and the files of all."""
        found = []
        for root in folders(self.app):
            p = os.path.join(root, 'manifest.json')
            try:
                st = os.stat(p)
            except OSError:
                continue
            found.append((st.st_mtime_ns, st.st_size, p, root))
        found.sort(reverse=True)
        if found != self._at:
            cars = {}
            for _, _, p, _ in found:
                try:
                    with open(p, encoding='utf-8') as f:
                        j = json.load(f)
                    if str(j.get('format', '')).startswith('save-garage-web3d/') and isinstance(j.get('vehicles'), dict):
                        cars = {k.lower(): v for k, v in j['vehicles'].items() if isinstance(v, dict)}
                        break
                except (OSError, ValueError, AttributeError):
                    continue
            self._cars, self._roots, self._at = cars, [f[3] for f in found], found      # last: another request may ask meanwhile
        return self._cars

    def file(self, rel):
        """The path of a kept model file, or None."""
        if not self._roots:
            self.cars()
        if not REL.fullmatch(rel or '') or '..' in rel:
            return None
        for root in self._roots:
            p = os.path.join(root, *rel.split('/'))
            if os.path.isfile(p):
                return p
        return None

    def _bodies(self, car):
        """Whether the body is here: (as the web body, as the high-detail one an edited car is shown on)."""
        hc = car.get('hdcar') if isinstance(car.get('hdcar'), dict) else {}
        return tuple(isinstance(b, list) and bool(b) and all(self._has(x) for x in b) for b in (car.get('body'), hc.get('body')))

    def report(self):
        """Why cars opened in Save Garage may not be here: its settings files with whether each keeps models (None: can't be
        read), whether there is a list of models, how many cars can be shown, and the cars kept without enough of their pieces."""
        places = []
        for root in folders(self.app):
            p = os.path.join(os.path.dirname(root), 'config.json')
            if not os.path.isfile(p):
                continue
            c = self._config(p)
            m = c.get('models3d') if c is not None else None
            places.append({'path': p, 'cache': None if c is None else isinstance(m, dict) and m.get('cache') is True})
        cars = self.cars()
        ways = {h: self.way(h) for h in cars}
        # zema's unofficial build: it has no access to Save Garage's models, only the pack of 184 cars
        dev = any(os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(r)), 'GarageDevBuild')) for r in folders(self.app)[-1:])
        return {'dev': dev, 'places': places, 'list': bool(cars), 'shown': sum(w is not None for w in ways.values()),
                'part': [h for h, w in ways.items() if w is None and any(self._bodies(cars[h]))]}

    @staticmethod
    def _config(p):
        try:
            with open(p, encoding='utf-8') as f:
                c = json.load(f)
            return c if isinstance(c, dict) else None
        except (OSError, ValueError):
            return None

    def turn_on(self):
        """Sets "models3d": {"cache": true} in Save Garage's settings, all else as it was. Only at the user's press of the
        button, with Save Garage closed (it writes its settings from memory). -> how many files were changed"""
        n = 0
        for p in [x['path'] for x in self.report()['places'] if x['cache'] is False]:
            c = self._config(p)
            if c is None:
                continue
            m = c.get('models3d')
            c['models3d'] = dict(m if isinstance(m, dict) else {}, cache=True)
            try:                                        # it can hold the sign-in: no one else reads the new file either
                files.write_whole(p, json.dumps(c, indent=1, ensure_ascii=False), mode=0o600)
            except (OSError, ValueError) as e:          # open in Save Garage, or no rights: it stays as it was
                print('Save Garage config: %s' % type(e).__name__, file=sys.stderr)
                continue
            n += 1
        return n

    def _has(self, x):
        return isinstance(x, dict) and isinstance(x.get('file'), str) and self.file(x['file']) is not None

    def way(self, h):
        """(configuration, 'hd' | 'web' | 'mix') that can be shown from the files here, or None. A whole-car file is best, then the
        configuration most of whose pieces were kept; without the body and three in four of its pieces there is no car.
        mix: some of it is in high detail, as Save Garage loads an edited car at High."""
        car = self.cars().get(h)
        if not car:
            return None
        configs = car.get('configurations') if isinstance(car.get('configurations'), dict) else {}
        for n, c in configs.items():
            if isinstance(c, dict) and self._has(c.get('hd')):
                return n, 'hd'
        web, hd = self._bodies(car)
        if not web and not hd:
            return None
        pieces, best = car.get('pieces') if isinstance(car.get('pieces'), dict) else {}, None
        for n, c in configs.items():
            ks = [k for k in (c.get('pieces') if isinstance(c, dict) else None) or [] if k in pieces]
            part = sum(self._has(pieces[k]) or self._has(pieces[k].get('hd')) for k in ks if isinstance(pieces[k], dict)) / len(ks) if ks else 1
            if part >= 0.75 and (best is None or part > best[0]):
                best = (part, n)
        if not best:
            return None
        return best[1], 'web' if web and all(self._has(pieces[k]) for k in configs[best[1]].get('pieces') or [] if k in pieces and (self._has(pieces[k]) or self._has(pieces[k].get('hd')))) else 'mix'

    def car(self, h):
        """What the page needs to show the car: a manifest of this one car, how to show it, and which of its files are here."""
        way, car = self.way(h), self.cars().get(h)
        if not way:
            return None
        files = set()

        def look(x):
            if isinstance(x, dict):
                if self._has(x):
                    files.add(x['file'])
                for v in x.values():
                    look(v)
            elif isinstance(x, list):
                for v in x:
                    look(v)
        look(car)
        return {'config': way[0], 'tier': way[1], 'files': sorted(files), 'manifest': {'format': 'save-garage-web3d/1', 'vehicles': {h: car}}}


class Store:
    """SAVECAR_builder's own copies: <user folder>/models3d/<model hash>/ with car.json and the car's files."""
    def __init__(self, live):
        self.live, self.lock = live, threading.Lock()

    def folder(self, h):
        return os.path.join(saves.folder(), 'models3d', h) if re.fullmatch('[0-9a-f]{8}', h or '') else ''

    def has(self, h):
        d = self.folder(h)
        return bool(d) and os.path.isfile(os.path.join(d, 'car.json'))

    def car(self, h):
        """As Kept.car, from the own copy; None without one or when a file of it is gone."""
        try:
            with open(os.path.join(self.folder(h), 'car.json'), encoding='utf-8') as f:
                c = json.load(f)
            return c if c['files'] and all(self.file(h, x) for x in c['files']) else None
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def file(self, h, rel):
        if not self.folder(h) or not REL.fullmatch(rel or '') or '..' in rel:
            return None
        p = os.path.join(self.folder(h), *rel.split('/'))
        return p if os.path.isfile(p) else None

    def keep(self, h):
        """Copies one car, when Save Garage's cache has it and has something the copy lacks. True: copied."""
        c = self.live.car(h)
        if not c:
            return False
        with self.lock:
            had = self.car(h)
            if had and had['manifest'] == c['manifest'] and set(had['files']) >= set(c['files']):
                return False
            for rel in c['files']:
                src, to = self.live.file(rel), os.path.join(self.folder(h), *rel.split('/'))
                if not src or os.path.isfile(to) and os.path.getsize(to) == os.path.getsize(src):
                    continue
                os.makedirs(os.path.dirname(to), exist_ok=True)
                shutil.copyfile(src, to + '.new')
                os.replace(to + '.new', to)
            p = os.path.join(self.folder(h), 'car.json')
            with open(p + '.new', 'w', encoding='utf-8') as f:      # last: a copy that stopped half way is no car
                json.dump(c, f, ensure_ascii=False)
            os.replace(p + '.new', p)
        return True

    def keep_all(self, skip=()):
        """Every car that can be shown now, but for those in skip. -> how many were copied"""
        n = 0
        for h in [h for h in self.live.cars() if h not in skip]:
            try:
                n += self.live.way(h) is not None and self.keep(h)
            except OSError as e:        # a full disk, a file in use: tried again the next time
                print('[3D] %s: %s' % (h, e), file=sys.stderr)
        return n
