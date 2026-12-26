# -*- coding: utf-8 -*-
"""Which building Types are named by game Python (Assets\\Python, not the screens / world builder / BUG option code) or by
event XML (EventInfos / EventTriggerInfos of core and loaded modules).  Such buildings may have effects the value model
cannot see.  Cached in _work\\cache\\refs.json."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inventory as INV  # noqa: E402

PAT = re.compile(r'BUILDING_[A-Z0-9_]+')
SKIP_PY = ('screens', 'pywb', 'bug', 'pyhelper', 'contrib', 'debug')
CACHE = os.path.join(HERE, 'cache', 'refs.json')


def build():
    refs = {}
    py_root = os.path.join(INV.ASSETS, 'Python')
    for base, dirs, files in os.walk(py_root):
        dirs[:] = [d for d in dirs if d.lower() not in SKIP_PY]
        for f in files:
            if not f.endswith('.py'):
                continue
            p = os.path.join(base, f)
            s = io.open(p, encoding='latin-1').read()
            for t in set(PAT.findall(s)):
                refs.setdefault(t, []).append('py:' + os.path.relpath(p, py_root).replace('\\', '/'))
    inv = INV.load()
    for p in inv['core'] + inv['modules']:
        b = os.path.basename(p).lower()
        if 'event' not in b or 'text' in b:
            continue
        s = io.open(p, encoding='utf-8', errors='replace').read()
        for t in set(PAT.findall(s)):
            refs.setdefault(t, []).append('event:' + os.path.basename(p))
    json.dump(refs, io.open(CACHE, 'w', encoding='utf-8'), indent=0)
    return refs


def load(rebuild=False):
    if rebuild or not os.path.isfile(CACHE):
        return build()
    return json.load(io.open(CACHE, encoding='utf-8'))


if __name__ == '__main__':
    r = build()
    print(len(r), 'building Types named by Python / events')
