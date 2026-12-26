# -*- coding: utf-8 -*-
"""Per page: every [LINK=...] target with the mod file that defines it (read-only on the mod).

    python pd_sources.py            -> markdown list, one block per page (used for notes_PD.md)
"""
import os, re, sys, collections
from pd_lib import *
import pd_build as PB

P2K = os.path.join(M.MODULES, 'Pepper2000')


def load(files, tag):
    merged, log = M.load_infos([f for f in files if os.path.isfile(f)], tag)
    return merged


unit_files = M.files_matching(os.path.join(M.XML, 'Units'), 'CIV4UnitInfos.xml', recursive=False)
imp_files = M.files_matching(os.path.join(M.XML, 'Terrain'), 'CIV4ImprovementInfos.xml', recursive=False)
for d in m.leaves:
    unit_files += M.files_matching(d, '_CIV4UnitInfos.xml')
    imp_files += M.files_matching(d, '_CIV4ImprovementInfos.xml')
UNITS = load(unit_files, 'UnitInfo')
IMPS = load(imp_files, 'ImprovementInfo')
CIVICS = load([os.path.join(M.XML, 'Civilizations', 'CIV4CivicInfos.xml')], 'CivicInfo')
BS = chr(92)
LINK_RE = re.compile(r'\[LINK=([A-Za-z0-9_]+)\](.*?)\[' + BS + BS + r'LINK\]')


def src(tgt):
    pre = tgt.split('_')[0]
    if pre == 'BUILDING':
        r = BYT.get(tgt)
        return os.path.basename(r['e'].defined_in) if r else '?'
    if pre == 'TECH':
        return 'CIV4TechInfos.xml'
    if pre == 'UNIT':
        return os.path.basename(UNITS[tgt].defined_in)
    if pre == 'IMPROVEMENT':
        return os.path.basename(IMPS[tgt].defined_in)
    if pre == 'CIVIC':
        return 'CIV4CivicInfos.xml'
    if pre == 'CONCEPT':
        return 'Horizons_PD_CIV4NewConceptInfos.xml (this batch)'
    return '?'


for name, title, body in PB.PAGES:
    by = collections.OrderedDict()
    for tgt, txt_ in LINK_RE.findall(body):
        by.setdefault(src(tgt), [])
        if tgt not in by[src(tgt)]:
            by[src(tgt)].append(tgt)
    print('**%s** - link targets (%d distinct):' % (title, sum(len(v) for v in by.values())))
    print()
    for f, ts in by.items():
        short = [t.replace('BUILDING_', '').replace('TECH_', '').replace('UNIT_', '').replace('IMPROVEMENT_', '').replace('CIVIC_', '').replace('CONCEPT_HZ_', '')
                 for t in ts]
        kind = ts[0].split('_')[0]
        print('- `%s` (%s_): %s' % (f, kind if len(set(t.split('_')[0] for t in ts)) == 1 else 'mixed', ', '.join(short)))
    print()
