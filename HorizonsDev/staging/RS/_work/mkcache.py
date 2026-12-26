# -*- coding: utf-8 -*-
"""Build a picklable cache of all loaded buildings (merged, bForceOverwrite honoured), techs, bonuses."""
import sys, os, pickle
sys.path.insert(0, r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\survey")
import c2c_model as M
from lxml import etree

def conv(el):
    """element -> text (leaf) or list of (name, conv(child))"""
    ch = [c for c in el if isinstance(c.tag, str)]
    if not ch:
        return (el.text or '').strip()
    return [(M.ln(c), conv(c)) for c in ch]

m = M.build()
B = {}
for t, e in m.buildings.items():
    d = {}
    for k, v in e.tags.items():
        d[k] = conv(v)
    d['_file'] = M.rel(e.defined_in)
    d['_patched'] = [M.rel(p) for p in e.patched_by]
    B[t] = d
T = {}
for t, e in m.techs.items():
    T[t] = dict(era=e.get('Era'), x=int(e.get('iGridX') or 0), y=int(e.get('iGridY') or 0), disabled=(e.get('bDisable') == '1'), desc=M.english(m, e.get('Description')))
# bonuses
bonus_files = [os.path.join(M.XML, 'Terrain', f) for f in os.listdir(os.path.join(M.XML, 'Terrain')) if f.endswith('CIV4BonusInfos.xml')]
for d in m.leaves:
    bonus_files += M.files_matching(d, '_CIV4BonusInfos.xml')
bon, _ = M.load_infos(bonus_files, 'BonusInfo')
BO = {}
for t, e in bon.items():
    d = {}
    for k, v in e.tags.items():
        d[k] = conv(v)
    d['_file'] = M.rel(e.defined_in)
    d['_name'] = M.english(m, e.get('Description'))
    BO[t] = d
names = dict((t, M.english(m, B[t].get('Description'))) for t in B)
pickle.dump(dict(B=B, T=T, BO=BO, names=names, text=dict(m.text)), open('cache.pkl', 'wb'), protocol=4)
print(len(B), len(T), len(BO))
