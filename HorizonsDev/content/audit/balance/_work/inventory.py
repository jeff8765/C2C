# -*- coding: utf-8 -*-
"""Lists the XML files the game LOADS, in load order (core Assets\\XML first, then the module leaf folders in the order
of the module load files, MLF bLoad=1 only), and caches the list in _work\\cache\\files.json.

    python _work\\inventory.py            (re)build the cache
Read-only for the game.  The walk of Assets is slow on this PC (minutes), hence the cache; audit_values.py rebuilds it
when it is missing or when --rescan is given.
"""
import io
import json
import os
import sys
import time
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))          # HorizonsDev
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
XML = os.path.join(ASSETS, 'XML')
MODULES = os.path.join(ASSETS, 'Modules')
MLF = 'MLF_CIV4ModularLoadingControls.xml'
CACHE = os.path.join(HERE, 'cache')


def ln(tag):
    return tag.rsplit('}', 1)[-1] if isinstance(tag, str) else None


def read_mlf(d):
    """[(dir, bLoad)] of the default configuration of the MLF in d, or None"""
    p = os.path.join(d, MLF)
    if not os.path.isfile(p):
        return None
    root = ET.parse(p).getroot()
    default = None
    for e in root.iter():
        if ln(e.tag) == 'DefaultConfiguration':
            default = (e.text or '').strip()
            break
    out = []
    for ci in root.iter():
        if ln(ci.tag) != 'ConfigurationInfo':
            continue
        t = [c for c in ci if ln(c.tag) == 'Type']
        if default is not None and t and (t[0].text or '').strip() != default:
            continue
        for m in ci.iter():
            if ln(m.tag) != 'Module':
                continue
            d_ = b_ = None
            for c in m:
                if ln(c.tag) == 'Directory':
                    d_ = (c.text or '').strip()
                elif ln(c.tag) == 'bLoad':
                    b_ = (c.text or '').strip() == '1'
            if d_:
                out.append((d_, bool(b_)))
    return out


def module_leaves():
    leaves, off = [], []

    def walk(d):
        m = read_mlf(d)
        if m is None:
            leaves.append(d)
            return
        for sub, on in m:
            p = os.path.join(d, sub)
            if not on:
                off.append(p)
                continue
            if os.path.isdir(p):
                walk(p)
    walk(MODULES)
    return leaves, off


def xml_files(d, skip_dirs=()):
    out = []
    for base, dirs, files in os.walk(d):
        dirs[:] = sorted([x for x in dirs if x.lower() not in skip_dirs], key=lambda s: s.upper())
        for f in sorted(files, key=lambda s: s.upper()):
            if f.lower().endswith('.xml') and f != MLF:
                out.append(os.path.join(base, f))
    return out


def build():
    t0 = time.time()
    core = xml_files(XML, skip_dirs=('schema',))
    leaves, off = module_leaves()
    mods = []
    for d in leaves:
        mods += [(d, p) for p in xml_files(d)]
    data = {'core': core, 'modules': [p for d, p in mods], 'module_of': {p: os.path.relpath(d, MODULES).replace('\\', '/')
                                                                         for d, p in mods},
            'leaves': leaves, 'off': off, 'built': time.strftime('%Y-%m-%d %H:%M:%S'), 'seconds': round(time.time() - t0, 1)}
    os.makedirs(CACHE, exist_ok=True)
    json.dump(data, io.open(os.path.join(CACHE, 'files.json'), 'w', encoding='utf-8'), indent=0)
    return data


def load(rescan=False):
    p = os.path.join(CACHE, 'files.json')
    if rescan or not os.path.isfile(p):
        return build()
    return json.load(io.open(p, encoding='utf-8'))


if __name__ == '__main__':
    d = build()
    print('core xml %d, module xml %d, leaves %d, %.0f s' % (len(d['core']), len(d['modules']), len(d['leaves']), d['seconds']))
    for x in d['leaves']:
        print('  leaf', os.path.relpath(x, MODULES))
