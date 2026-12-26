"""Plan B helper (r14-plan-b): live techs with bGlobal / disabled flags and per-tech ordinary buildings.  Read only.

    python -I techinfo_b.py <out dir>

Writes techs_b.tsv (every tech: col,row,era,type,name,src,batch,global,dis,n_ord,n_ww,n_nw,ord_names)
and bld_b.tsv (every live building: type,name,kind,src,batch,tech,col).
"""
import os
import re
import sys
from collections import defaultdict

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
leaves, _ = cm.module_leaf_dirs('listed')
TEXT = cm.load_gametext()[0]


def eng(key):
    v = TEXT.get(key) if key else None
    return cm.clean_name(v) if v else ''


def files_for(suffix):
    suf = suffix.lower()
    core = []
    for base, dirs, files in os.walk(cm.XML):
        if 'Schema' in base or 'GameText' in base:
            continue
        for f in files:
            if f.lower().endswith(suf):
                core.append(os.path.join(base, f))
    core.sort(key=lambda p: (0 if os.path.basename(p).lower() == suf else 1, p.upper()))
    mods = []
    for d in leaves:
        mods += [p for p in cm.files_matching(d, suffix) if p.lower().endswith(suf)]
    return core + mods


def g(e, tag, d=''):
    v = e.get(tag)
    return d if v is None else v


def gi(e, tag, d=0):
    try:
        return int(e.get(tag))
    except (TypeError, ValueError):
        return d


def lst(e, tag):
    el = e.el(tag)
    return [] if el is None else [cm.txt(c) for c in cm.kids(el)]


def src(e):
    p = (e.defined_in or '').lower()
    return 'pack' if '\\modules\\horizons\\' in p else 'core'


def batch(e):
    m = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(e.defined_in or ''))
    return m.group(1) if m else ''


TD, _ = cm.load_infos(files_for('CIV4TechInfos.xml'), 'TechInfo')
BD, _ = cm.load_infos(files_for('CIV4BuildingInfos.xml'), 'BuildingInfo')
T = {}
for t, e in TD.items():
    T[t] = dict(col=gi(e, 'iGridX'), row=gi(e, 'iGridY'), era=g(e, 'Era').replace('C2C_ERA_', ''), type=t, name=eng(g(e, 'Description')),
                src=src(e), batch=batch(e), glob=int(g(e, 'bGlobal') == '1'), dis=int(g(e, 'bDisable') == '1' or t == 'TECH_DUMMY'))
DIS = set(t for t, v in T.items() if v['dis'])

per = defaultdict(lambda: defaultdict(list))
brows = []
for b, e in BD.items():
    techs = [x for x in [g(e, 'PrereqTech')] + lst(e, 'TechTypes') if x and x != 'NONE']
    if any(x in DIS or x not in T for x in techs) or not techs:
        continue
    tt = max(techs, key=lambda x: T[x]['col'])
    gl, pl, tm = gi(e, 'iMaxGlobalInstances', -1), gi(e, 'iMaxPlayerInstances', -1), gi(e, 'iMaxTeamInstances', -1)
    kind = 'ww' if gl != -1 else ('nw' if pl != -1 or tm != -1 else 'bld')
    if g(e, 'SpecialBuildingType') == 'SPECIALBUILDING_C2C_CULTURE':
        kind = 'cult'
    if g(e, 'bAutoBuild') == '1' or gi(e, 'iCost', 0) <= 0:
        kind = 'auto'
    nm = eng(g(e, 'Description'))
    per[tt][kind].append(nm)
    brows.append([b, nm, kind, src(e), batch(e), tt, T[tt]['col'], g(e, 'ObsoleteTech'), ' '.join(lst(e, 'PrereqOrBuildings'))])

with open(os.path.join(OUT, 'techs_b.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('col\trow\tera\ttype\tname\tsrc\tbatch\tglobal\tdis\tn_ord\tn_ww\tn_nw\tord_names\n')
    for t, v in sorted(T.items(), key=lambda kv: (kv[1]['col'], kv[1]['row'])):
        p = per[t]
        f.write('\t'.join(str(x) for x in [v['col'], v['row'], v['era'], t, v['name'], v['src'], v['batch'], v['glob'], v['dis'],
                                            len(p['bld']), len(p['ww']), len(p['nw']), ' | '.join(p['bld'])]) + '\n')
with open(os.path.join(OUT, 'bld_b.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('type\tname\tkind\tsrc\tbatch\ttech\tcol\tobsolete\tprereq_or\n')
    for r in brows:
        f.write('\t'.join(str(x) for x in r) + '\n')
print('techs', len(T), 'buildings', len(brows))
