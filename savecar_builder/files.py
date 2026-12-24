# SAVECAR_builder - Copyright (C) 2026 Barryhuynh03 - GNU GPL v3 with the additional terms in NOTICE; see LICENSE.
"""The one way this tool writes a file: whole or not at all, and never over something it could not read."""
import json
import os
import shutil
import time
import uuid


def write_whole(p, data, mode=None, check=None):
    """Writes data (bytes or str) to p through a file of its own beside it. A link is followed. On Windows a file another
    program has open can't be replaced: it is tried for half a second. check() is called right before p is replaced.
    Raises OSError; p is then as it was and nothing is left beside it."""
    p = os.path.realpath(p)
    b = data.encode('utf-8') if isinstance(data, str) else data
    tmp = '%s.%s.savecar.tmp' % (p, uuid.uuid4().hex[:8])
    try:
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_BINARY', 0), 0o666 if mode is None else mode), 'wb') as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(p):
            shutil.copymode(p, tmp)
        if check:
            check()
        for wait in (0.05, 0.15, 0.3, None):
            try:
                os.replace(tmp, p)
                return
            except PermissionError:
                if wait is None:
                    raise
                time.sleep(wait)
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def put_aside(p):
    """Renames a damaged file, so that the next write does not take its place."""
    to = '%s.damaged-%d' % (p, time.time())
    os.replace(p, to)
    return to


def read_json(p, kind):
    """The value in p, or None when there is no such file. Raises ValueError when it is damaged or not a `kind`, OSError when
    it can't be read now (open elsewhere, no rights): neither means that it is empty."""
    try:
        with open(p, encoding='utf-8-sig') as f:                # Notepad can put a mark in front
            d = json.load(f)
    except FileNotFoundError:
        return None
    except RecursionError:
        raise ValueError('nested too deep') from None
    if not isinstance(d, kind):
        raise ValueError('not what this file should hold')
    return d
