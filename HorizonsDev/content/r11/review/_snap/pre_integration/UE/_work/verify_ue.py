# -*- coding: utf-8 -*-
"""Batch UE: the batch's own rules (read-only).  python verify_ue.py   -> last line VERIFY UE: n errors, m warnings"""
import csv, io, os, re, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
UE = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(UE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, 'content', 'r11', 'units', '_work'))
from livexml_ue import load, child, ln  # noqa: E402
import common as PL  # noqa: E402
import cols_ue as C  # noqa: E402

E, W = [], []
# numbers changed from the plan (notes_UE.md 3)
CHANGED = {'UNIT_HZ_COILGUN_MARKSMEN', 'UNIT_HZ_VACUUM_ASSAULT_INFANTRY', 'UNIT_HZ_COILGUN_BATTERY'}   # Coilgun Battery: review r11-rev-u2
# merge-only edges between live units (notes_UE.md 2): source -> target
MERGE_ONLY = {'UNIT_PLASMA_ARMOR': 'UNIT_DREADNOUGHT', 'UNIT_STEALTH_ARMOR': 'UNIT_DREADNOUGHT',
              'UNIT_DROID_TANK': 'UNIT_DREADNOUGHT', 'UNIT_FUTURE_ARMOR': 'UNIT_DREADNOUGHT'}
SPACE_CATS = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN',
              'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_TITANIC'}
UNITS, ARTS, _ = load()
P = lambda *a: os.path.join(UE, *a)
PARSER = etree.XMLParser(remove_comments=True)
uroot = etree.parse(P('Modules', 'Horizons', 'Horizons_UE_CIV4UnitInfos.xml'), PARSER).getroot()
mroot = etree.parse(P('Modules', 'Horizons', 'zDepend_Horizons_UE_CIV4UnitInfos.xml'), PARSER).getroot()
aroot = etree.parse(P('Modules', 'Horizons', 'Horizons_UE_CIV4ArtDefines_Unit.xml'), PARSER).getroot()
troot = etree.parse(P('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UE_CIV4GameText.xml'), PARSER).getroot()


def L(el, tag):
    c = child(el, tag)
    return [(x.text or '').strip() for x in c.iter() if ln(x) and x is not c and not [k for k in x if ln(k)]] if c is not None else []


def v(el, tag, d=''):
    c = child(el, tag)
    return (c.text or '').strip() if c is not None else d


units = [e for e in uroot.iter() if ln(e) == 'UnitInfo']
NEW = dict((v(e, 'Type'), e) for e in units)
arts = dict((v(e, 'Type'), e) for e in aroot.iter() if ln(e) == 'UnitArtInfo')
texts = dict((v(e, 'Tag'), v(e, 'English')) for e in troot.iter() if ln(e) == 'TEXT')
plan = dict((r['type'], r) for r in csv.DictReader(io.open(os.path.join(HZ, 'content', 'r11', 'units', 'UNITS_PLAN_R11.tsv'),
                                                            encoding='utf-8'), delimiter='\t') if r['batch'] == 'UE')
artreq = [l.split('\t')[0] for l in io.open(P('art_UE.tsv'), encoding='ascii').read().splitlines()[1:] if l]
notes = io.open(P('notes_UE.md'), encoding='utf-8').read()

if len(NEW) != 18:
    W.append('%d units (plan 18)' % len(NEW))
for t in plan:
    if t not in NEW:
        W.append('planned %s not staged' % t)


def rec(t):
    return NEW[t] if t in NEW else UNITS[t]


def col(t):
    if t in NEW:
        return max(C.newcol(x) for x in [v(NEW[t], 'PrereqTech')] + L(NEW[t], 'TechTypes'))
    return C.ucol_new(t)


def strength(t):
    return int(v(rec(t), 'iCombat', '0') or 0)


def cost(t):
    return int(v(rec(t), 'iCost', '0'))


def tech(t):
    return v(NEW[t], 'PrereqTech') if t in NEW else PL.U[t]['_tech']


def ais(t):
    return [x for x in L(rec(t), 'UnitAIs') if x.startswith('UNITAI_')]


FROM = {}
for m in mroot.iter():
    if ln(m) == 'UnitInfo':
        for x in L(m, 'UnitUpgrades'):
            FROM.setdefault(x, []).append(v(m, 'Type'))
for t, e in NEW.items():
    for x in L(e, 'UnitUpgrades'):
        FROM.setdefault(x, []).append(t)

for t, e in NEW.items():
    p = plan.get(t)
    if not t.startswith('UNIT_HZ_'):
        E.append('%s: Type prefix' % t)
    cats = L(e, 'MapCategoryTypes')
    if not cats or 'MAPCATEGORY_GALACTIC' in cats:
        E.append('%s: MapCategoryTypes %s' % (t, cats))
    if p and cats != p['map_categories'].split():
        E.append('%s: MapCategoryTypes %s differ from the plan %s' % (t, cats, p['map_categories']))
    if 'MAPCATEGORY_EARTH' not in cats and v(e, 'iHurryCostModifier') != '10000':
        E.append('%s: space unit without iHurryCostModifier 10000' % t)
    if set(cats) - SPACE_CATS - {'MAPCATEGORY_EARTH'}:
        E.append('%s: unknown map category %s' % (t, set(cats) - SPACE_CATS - {'MAPCATEGORY_EARTH'}))
    c = col(t)
    if c < 25:
        E.append('%s: technology at column %d (cut-off 24)' % (t, c))
    for x in L(e, 'TechTypes'):
        if C.newcol(x) >= C.newcol(v(e, 'PrereqTech')):
            E.append('%s: TechTypes %s not earlier than PrereqTech' % (t, x))
    ups = L(e, 'UnitUpgrades')
    if p and ups != [x for x in p['upgrades_to'].split() if x != '-']:
        E.append('%s: UnitUpgrades %s differ from the plan' % (t, ups))
    for x in ups:
        if x not in NEW and (x not in PL.U or PL.U[x]['_status'] != 'ok'):
            E.append('%s: upgrade target %s unknown / dead' % (t, x))
        elif not col(x) > c:
            E.append('%s: upgrade target %s not later' % (t, x))
    ot = v(e, 'ObsoleteTech')
    if ups and ot != tech(ups[0]):
        E.append('%s: ObsoleteTech %s, first target tech %s' % (t, ot, tech(ups[0])))
    if not ups and ot:
        E.append('%s: line end with ObsoleteTech %s' % (t, ot))
    if p:
        m = re.match(r's(\d+) c(\d+)', p['strength_note'])
        if m and (int(m.group(1)) != strength(t) or int(m.group(2)) != cost(t)) and t not in CHANGED:
            E.append('%s: s%d c%d differ from the plan %s' % (t, strength(t), cost(t), m.group(0)))
    frm = FROM.get(t, [])
    for x in frm:
        if strength(x) > 1 and strength(t) > 1 and strength(x) >= strength(t):
            W.append('%s: not stronger than its source %s' % (t, x))
        if cost(x) >= cost(t):
            W.append('%s: not dearer than its source %s' % (t, x))
    # strength per hammer: at most 5 percent above the better of its line neighbours (ENGINE_FACTS_R8_UNITS 10.2)
    nb = [x for x in frm + ups if strength(x) > 1]
    if strength(t) > 1 and nb:
        best = max(float(strength(x)) / cost(x) for x in nb)
        if float(strength(t)) / cost(t) > 1.05 * best:
            E.append('%s: %.4f strength per hammer, above its best line neighbour (%.4f)' % (t, float(strength(t)) / cost(t), best))
    for x in ups:
        if strength(x) > 1 and strength(t) > 1 and strength(x) <= strength(t):
            W.append('%s: target %s not stronger' % (t, x))
        if cost(x) <= cost(t):
            W.append('%s: target %s not dearer' % (t, x))
    # art: group 0 = own define = button
    mg = child(e, 'UnitMeshGroups')
    g0 = [g for g in mg if ln(g) == 'UnitMeshGroup'][0]
    a = v(g0, 'EarlyArtDefineTag')
    if a != 'ART_DEF_UNIT_' + t[5:]:
        E.append('%s: mesh group 0 art %s' % (t, a))
    if a not in arts:
        E.append('%s: art define %s missing' % (t, a))
    else:
        if v(arts[a], 'Button') != 'Art/Interface/Buttons/Horizons/%s.dds' % t[5:].lower():
            E.append('%s: button %s' % (t, v(arts[a], 'Button')))
        if not v(arts[a], 'NIF'):
            E.append('%s: art define without NIF' % t)
    if t[5:].lower() not in artreq:
        E.append('%s: no art request row' % t)
    # texts
    for tag in ('Description', 'Civilopedia', 'Help', 'Strategy'):
        k = v(e, tag)
        if k and k not in texts:
            E.append('%s: %s key %s has no text' % (t, tag, k))
        if k and not k.startswith('TXT_KEY_' + t):
            E.append('%s: %s key %s is not the unit own key' % (t, tag, k))
    pedia = texts.get(v(e, 'Civilopedia'), '')
    n = len(pedia.split())
    if not 90 <= n <= 160:
        W.append('%s: pedia %d words' % (t, n))
    for k in (v(e, 'Civilopedia'), v(e, 'Help'), v(e, 'Description')):
        s = texts.get(k, '')
        if re.search(r'[%<>&]', s) or any(ord(ch) > 127 for ch in s):
            E.append('%s: forbidden character in %s' % (t, k))
    if ('`%s`' % t) not in notes.split('## 4. Sources')[-1]:
        E.append('%s: no source line in notes section 4' % t)
    for tag in ('CivilizationNames', 'ExtraHoverText'):
        if child(e, tag) is not None:
            E.append('%s: carries %s of its clone' % (t, tag))

# every upgrade edge (own and merged): the target lists the source's DefaultUnitAI, else the AI never upgrades
# (CvUnitAI::AI_upgrade, CvUnitAI.cpp 778-820: the target's AI_unitValue for the unit's CURRENT UnitAI must be >= its own)
edges = []
for m in mroot.iter():
    if ln(m) == 'UnitInfo':
        edges += [(v(m, 'Type'), x) for x in L(m, 'UnitUpgrades')]
for t, e in NEW.items():
    edges += [(t, x) for x in L(e, 'UnitUpgrades')]
for s, tg in edges:
    da = v(rec(s), 'DefaultUnitAI')
    if da and da not in ais(tg):
        E.append('edge %s -> %s: target lacks the source default %s' % (s, tg, da))
    sc, tc = set(L(rec(s), 'MapCategoryTypes')), set(L(rec(tg), 'MapCategoryTypes'))
    if sc and tc and not sc & tc:
        E.append('edge %s -> %s: no shared map category' % (s, tg))

# merge entries
REST = ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier')
nm = 0
for m in mroot.iter():
    if ln(m) != 'UnitInfo':
        continue
    nm += 1
    t = v(m, 'Type')
    tags = [ln(c) for c in m if ln(c)]
    extra = [x for x in tags if x not in ('Type', 'UnitUpgrades', 'FormationType') + REST]
    if extra:
        E.append('merge %s: tags %s beyond the upgrade edge' % (t, extra))
    if v(m, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        E.append('merge %s: FormationType not restated' % t)
    for x in REST:
        if child(UNITS[t], x) is not None and child(m, x) is None:
            E.append('merge %s: %s not restated' % (t, x))
    for x in L(m, 'UnitUpgrades'):
        if x not in NEW and MERGE_ONLY.get(t) != x:
            E.append('merge %s: target %s is neither a UE unit nor a merge-only edge' % (t, x))
        if x in L(UNITS[t], 'UnitUpgrades'):
            E.append('merge %s: target %s already live' % (t, x))
WITHDRAWN = set(['UNIT_LEVITATION_ARTILLERY'])   # review r11-rev-u2: edge withdrawn under the 8-column rule (review_UE.md)
expect = sorted(set([x for r in plan.values() for x in r['upgrades_from'].split() if x in PL.U and x not in WITHDRAWN] + list(MERGE_ONLY)))
got = sorted(v(m, 'Type') for m in mroot.iter() if ln(m) == 'UnitInfo')
if expect != got:
    E.append('merge entries %s differ from the plan sources %s' % (got, expect))

# role scan
rs = io.open(os.path.join(HERE, 'role_scan_ue.txt'), encoding='utf-8').read().strip().splitlines()[-1]
mm = re.search(r'(\d+) with a role lost, (\d+) with a target not later, (\d+) hidden-line faults', rs)
if not mm or any(int(x) for x in mm.groups()):
    E.append('role scan: ' + rs)
if os.path.getmtime(os.path.join(HERE, 'role_scan_ue.txt')) < os.path.getmtime(P('Modules', 'Horizons', 'zDepend_Horizons_UE_CIV4UnitInfos.xml')):
    E.append('role scan older than the staged XML - run role_scan_ue.py')

for x in W:
    print('WARN  ' + x)
for x in E:
    print('ERROR ' + x)
print('units %d, art defines %d, merge entries %d, text keys %d, upgrade edges %d' % (len(NEW), len(arts), nm, len(texts), len(edges)))
print('VERIFY UE: %d errors, %d warnings' % (len(E), len(W)))
