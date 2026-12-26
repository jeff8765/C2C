"""Round 16 census: every live / dead item whose name touches the swarm subject or a name round 16 wants.
Loader = HZ/survey/c2c_model.py (lxml, comments dropped, MLF order, sparse merge), as rounds 13-14.  Read only.

    python -I census_r16.py
Outputs in _work_census/out: hits.tsv (all classes), detail.txt (full tag dump of the core swarm items).
"""
import os
import re
import sys
from collections import OrderedDict, Counter

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
W = os.path.join(HZ, r"content\r16\research\_work_census")
OUT = os.path.join(W, 'out')
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as cm  # noqa: E402

leaves, _ = cm.module_leaf_dirs('listed')
TEXT, TSRC = cm.load_gametext()[:2]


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


CLASSES = OrderedDict([
    ('tech', ('CIV4TechInfos.xml', 'TechInfo')),
    ('building', ('CIV4BuildingInfos.xml', 'BuildingInfo')),
    ('unit', ('CIV4UnitInfos.xml', 'UnitInfo')),
    ('project', ('CIV4ProjectInfo.xml', 'ProjectInfo')),
    ('civic', ('CIV4CivicInfos.xml', 'CivicInfo')),
    ('corporation', ('CIV4CorporationInfo.xml', 'CorporationInfo')),
    ('improvement', ('CIV4ImprovementInfos.xml', 'ImprovementInfo')),
    ('build', ('CIV4BuildInfos.xml', 'BuildInfo')),
    ('bonus', ('CIV4BonusInfos.xml', 'BonusInfo')),
    ('specialist', ('CIV4SpecialistInfos.xml', 'SpecialistInfo')),
    ('promotion', ('CIV4PromotionInfos.xml', 'PromotionInfo')),
    ('feature', ('CIV4FeatureInfos.xml', 'FeatureInfo')),
    ('terrain', ('CIV4TerrainInfos.xml', 'TerrainInfo')),
    ('event', ('CIV4EventInfos.xml', 'EventInfo')),
    ('trigger', ('CIV4EventTriggerInfos.xml', 'EventTriggerInfo')),
    ('victory', ('CIV4VictoryInfo.xml', 'VictoryInfo')),
    ('route', ('CIV4RouteInfos.xml', 'RouteInfo')),
    ('mission', ('CIV4MissionInfos.xml', 'MissionInfo')),
])
D = {}
FILES = {}
for k, (suf, tag) in CLASSES.items():
    FILES[k] = files_for(suf)
    D[k], _ = cm.load_infos(FILES[k], tag)

T = {}
for t, e in D['tech'].items():
    try:
        col = int(e.get('iGridX') or 0)
    except ValueError:
        col = 0
    T[t] = dict(col=col, dis=e.get('bDisable') == '1' or t == 'TECH_DUMMY', era=(e.get('Era') or '').replace('C2C_ERA_', ''),
                cost=int(e.get('iCost') or 0))
DIS = set(t for t, v in T.items() if v['dis'])


def lst(e, tag):
    el = e.el(tag)
    return [] if el is None else [cm.txt(c) for c in cm.kids(el)]


def deep_texts(el):
    out = []
    for c in el.iter():
        if isinstance(c.tag, str) and c.text and c.text.strip():
            out.append(c.text.strip())
    return out


def tech_of(cls, e):
    if cls in ('building', 'unit'):
        ts = [e.get('PrereqTech')] + lst(e, 'TechTypes')
    elif cls == 'project':
        ts = [e.get('TechPrereq')]
    elif cls in ('civic', 'build', 'route'):
        ts = [e.get('TechPrereq') or e.get('PrereqTech')]
    elif cls == 'improvement':
        ts = []
    elif cls == 'bonus':
        ts = [e.get('TechReveal'), e.get('TechCityTrade')]
    elif cls == 'trigger':
        ts = lst(e, 'PrereqTechs') if e.el('PrereqTechs') is not None else []
    else:
        ts = []
    return [x for x in ts if x and x != 'NONE']


def src(e):
    p = e.defined_in or ''
    return os.path.relpath(p, cm.ASSETS if hasattr(cm, 'ASSETS') else os.path.dirname(cm.XML))


SUBJECT = re.compile(r'DYSON|SWARM|MATRIOSHKA|STAR.?LIFT|STARLIFT|STATITE|KARDASHEV|SOLETTA|SUNSHADE|SUN.?SHADE|HELIO|SUN.?SCOOP|SUNLIGHT|'
                     r'POWER.?BEAM|LIGHT.?SAIL|LASER.?SAIL|SOLAR.?SAIL|MASS.?DRIVER|MERCUR|GOSSAMER|COLLECTOR|SOLAR.?ORBIT|'
                     r'ORBITAL.?MIRROR|SPACE.?MIRROR|STELLAR.?ENGINE|SHKADOV|SOLAR.?POWER.?SAT|SPACE.?SOLAR|SUNWARD|PHOTON', re.I)
rows = []
for cls, d in D.items():
    for t, e in d.items():
        name = eng(e.get('Description'))
        if not (SUBJECT.search(t) or SUBJECT.search(name)):
            continue
        ts = tech_of(cls, e)
        dead = any(x in DIS or x not in T for x in ts)
        col = max([T[x]['col'] for x in ts if x in T] or [''], key=lambda v: v if v != '' else -1)
        cost = e.get('iCost') or e.get('iProductionCost') or ''
        cats = ','.join(lst(e, 'MapCategoryTypes'))
        rows.append(OrderedDict(cls=cls, type=t, name=name, file=os.path.basename(e.defined_in or ''), patched=len(e.patched_by),
                                tech=','.join(ts), col=col, dead=int(dead), cost=cost, cats=cats))
rows.sort(key=lambda r: (r['cls'], r['type']))
with open(os.path.join(OUT, 'hits.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(rows[0].keys()) + '\n')
    for r in rows:
        f.write('\t'.join(str(v) for v in r.values()) + '\n')
print('hits', len(rows), Counter(r['cls'] for r in rows))

# which items list BUILD_DYSON_SPHERE (units), IMPROVEMENT_DYSON_SPHERE
users = []
for cls in ('unit', 'building', 'build', 'improvement', 'civic', 'event', 'trigger', 'project', 'tech'):
    for t, e in D[cls].items():
        for k, el in e.tags.items():
            if el is None:
                continue
            txts = deep_texts(el)
            for x in txts:
                if x in ('BUILD_DYSON_SPHERE', 'IMPROVEMENT_DYSON_SPHERE', 'BUILDING_SOLAR_DYSON_SPHERE', 'BUILDING_SOLAR_MATRIOSHKA_BRAIN',
                         'BUILDING_DYSON_SWARM_COORDINATOR', 'BUILDING_SWARM_COLLECTOR', 'BUILDING_SWARM_RELAY', 'TECH_KARDASHEV_ASCENSION',
                         'TECH_ASTROENGINEERING', 'TECH_HZ_SWARM_ORCHESTRATION', 'BUILDING_HZ_DYSON_TREE_GROVE', 'TECH_STELLAR_COMPUTING',
                         'TECH_STAR_LIFTING', 'TECH_HZ_STATITES', 'BUILDING_MCKENDREE_CYLINDER', 'TERRAIN_SUN', 'TERRAIN_INNER_SOLAR_SYSTEM',
                         'TERRAIN_MERCURY', 'TERRAIN_ASTEROID_SURFACE', 'VICTORY_DYSON_SWARM'):
                    users.append((x, cls, t, k, os.path.basename(e.defined_in or '')))
with open(os.path.join(OUT, 'refs.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    for u in sorted(set(users)):
        f.write('\t'.join(u) + '\n')
print('refs', len(users))


def dump(el, ind=0):
    out = []
    for c in el:
        if not isinstance(c.tag, str):
            continue
        n = cm.ln(c)
        kids_ = [k for k in c if isinstance(k.tag, str)]
        if kids_:
            out.append('  ' * ind + n + ':')
            out += dump(c, ind + 1)
        else:
            out.append('  ' * ind + '%s=%s' % (n, (c.text or '').strip()))
    return out


KEY = sys.argv[1:] or []
if KEY:
    with open(os.path.join(OUT, 'detail.txt'), 'w', encoding='utf-8') as f:
        for t in KEY:
            for cls, d in D.items():
                if t in d:
                    e = d[t]
                    f.write('=== %s %s  [%s] patched by %s\n' % (cls, t, os.path.relpath(e.defined_in, os.path.dirname(cm.XML)),
                                                                [os.path.basename(p) for p in e.patched_by]))
                    f.write('    name: %s\n' % eng(e.get('Description')))
                    for k, el in e.tags.items():
                        kids_ = [c for c in el if isinstance(c.tag, str)]
                        if kids_:
                            f.write('  %s:\n' % k)
                            for line in dump(el, 2):
                                f.write(line + '\n')
                        else:
                            f.write('  %s=%s\n' % (k, (el.text or '').strip()))
    print('detail written')
