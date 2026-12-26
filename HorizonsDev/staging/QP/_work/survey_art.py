# -*- coding: utf-8 -*-
"""Read-only survey helper for batch QP: dump live unit art defines (core + module art files) whose Type or NIF path
matches the arguments, and list which live UnitInfos / art styles reference each define.
python survey_art.py PATTERN [PATTERN ...]   (case-insensitive regular expressions)"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
A = os.path.join(MOD, 'Assets')
pats = [re.compile(p, re.I) for p in sys.argv[1:]]
art_files, info_files = [], []
for r, d, fs in os.walk(A):
    for f in fs:
        fl = f.lower()
        if fl.endswith('.bak') or 'horizons' in r.lower():
            continue
        if fl.endswith('_unit.xml') and 'artdefines' in fl:
            art_files.append(os.path.join(r, f))
        elif fl.endswith('unitinfos.xml') or fl.endswith('unitartstyletypeinfos.xml'):
            info_files.append(os.path.join(r, f))
refs = {}
for p in info_files:
    t = io.open(p, encoding='latin-1').read()
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    for m in re.finditer(r'(ART_DEF_UNIT_[A-Z0-9_]+)', t):
        refs.setdefault(m.group(1), set()).add(os.path.basename(p))
for p in art_files:
    t = io.open(p, encoding='latin-1').read()
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    for m in re.finditer(r'<UnitArtInfo>(.*?)</UnitArtInfo>', t, re.S):
        b = m.group(1)
        ty = re.search(r'<Type>\s*(.*?)\s*</Type>', b).group(1)
        nif = (re.search(r'<NIF>\s*(.*?)\s*</NIF>', b) or [None, ''])[1]
        if any(x.search(ty) or x.search(nif) for x in pats):
            print('==== %s   (%s)   used by: %s' % (ty, os.path.relpath(p, A), ', '.join(sorted(refs.get(ty, []))) or 'NOTHING'))
            print('\n'.join('    ' + l.strip() for l in b.strip().split('\n') if l.strip()))
