# -*- coding: utf-8 -*-
"""Batch UC: the batch's own rules (read-only).  python verify_uc.py   -> last line VERIFY UC: n errors, m warnings"""
import csv, io, os, re, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
BB = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(BB, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HZ, 'content', 'r11', 'units', '_work'))
from livexml_uc import load, child, ln  # noqa: E402
import common as PL  # noqa: E402
import cols_uc as C  # noqa: E402

E, W = [], []
BATCH, OTHER = 'UC', 'UB'       # the other batch of the same author (cross-batch upgrade edges)
CHANGED = {'UNIT_HZ_PETARDIERS', 'UNIT_HZ_SEA_SOLDIERS', 'UNIT_HZ_ROCKET_TROOP'}   # notes 3: costs raised above the plan (strength per hammer)
DROPPED = {'UNIT_HZ_BOOTLEGGERS'}   # review r11-rev-u1: a weaker copy of the live Mobster Car one column later, no role of its own
NPLAN = 14 - len(DROPPED)
UNITS, ARTS, _ = load()
TCOL = dict((t, r['col']) for t, r in PL.T.items() if r['live'])
P = lambda *a: os.path.join(BB, *a)
PARSER = etree.XMLParser(remove_comments=True)
uroot = etree.parse(P('Modules', 'Horizons', 'Horizons_UC_CIV4UnitInfos.xml'), PARSER).getroot()
mroot = etree.parse(P('Modules', 'Horizons', 'zDepend_Horizons_UC_CIV4UnitInfos.xml'), PARSER).getroot()
aroot = etree.parse(P('Modules', 'Horizons', 'Horizons_UC_CIV4ArtDefines_Unit.xml'), PARSER).getroot()
troot = etree.parse(P('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_UC_CIV4GameText.xml'), PARSER).getroot()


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
                                                            encoding='utf-8'), delimiter='\t') if r['batch'] == BATCH)
summ = dict((r['type'], r) for r in csv.DictReader(io.open(os.path.join(HERE, 'units_UC.tsv'), encoding='utf-8'), delimiter='\t'))
artreq = [l.split('\t')[0] for l in io.open(P('art_UC.tsv'), encoding='ascii').read().splitlines()[1:] if l]
notes = io.open(P('notes_UC.md'), encoding='utf-8').read()

if len(NEW) != NPLAN:
    W.append('%d units (plan %d)' % (len(NEW), NPLAN))

# the other batch: staged units if staged, else its plan rows (strength / cost from strength_note, column from tech)
_allplan = list(csv.DictReader(io.open(os.path.join(HZ, 'content', 'r11', 'units', 'UNITS_PLAN_R11.tsv'), encoding='utf-8'), delimiter='	'))
OPLAN = dict((r['type'], r) for r in _allplan if r['batch'] == OTHER)
_op = os.path.join(HZ, 'staging', OTHER, 'Modules', 'Horizons', 'Horizons_%s_CIV4UnitInfos.xml' % OTHER)
OSTAGED = dict((v(e, 'Type'), e) for e in etree.parse(_op, PARSER).getroot().iter() if ln(e) == 'UnitInfo') if os.path.exists(_op) else {}
if not OSTAGED:
    W.append('batch %s not staged: its units judged from the plan rows' % OTHER)


def _pnum(t, i):
    m = re.match(r's(\d+) c(\d+)', OPLAN[t]['strength_note'])
    return int(m.group(i))
for t in plan:
    if t not in NEW and t not in DROPPED:
        W.append('planned %s not staged' % t)
    if t in NEW and t in DROPPED:
        E.append('%s is dropped in review but still staged' % t)


def _el(t):
    if t in NEW:
        return NEW[t]
    if t in OSTAGED:
        return OSTAGED[t]
    return UNITS.get(t)


def col(t):
    e = NEW.get(t) if t in NEW else OSTAGED.get(t)
    if e is not None:
        return max(C.newcol(x) for x in [v(e, 'PrereqTech')] + L(e, 'TechTypes'))
    if t in OPLAN:
        return C.newcol(OPLAN[t]['tech'])
    return C.ucol_new(t)


def strength(t):
    e = _el(t)
    if e is None:
        return _pnum(t, 1)
    return int(v(e, 'iAirCombat', '0') or 0) or int(v(e, 'iCombat', '0') or 0)


def cost(t):
    e = _el(t)
    if e is None:
        return _pnum(t, 2)
    return int(v(e, 'iCost', '0'))


def tech(t):
    if t in NEW:
        return v(NEW[t], 'PrereqTech')
    if t in OSTAGED:
        return v(OSTAGED[t], 'PrereqTech')
    if t in OPLAN:
        return OPLAN[t]['tech']
    return PL.U[t]['_tech']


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
    if L(e, 'MapCategoryTypes') != ['MAPCATEGORY_EARTH']:
        E.append('%s: MapCategoryTypes %s' % (t, L(e, 'MapCategoryTypes')))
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
        if x not in NEW and x not in OPLAN and (x not in PL.U or PL.U[x]['_status'] != 'ok'):
            E.append('%s: upgrade target %s unknown / dead' % (t, x))
        elif not col(x) > c:
            E.append('%s: upgrade target %s not later' % (t, x))
    ot = v(e, 'ObsoleteTech')
    if ups and ot != tech(ups[0]):
        E.append('%s: ObsoleteTech %s, first target tech %s' % (t, ot, tech(ups[0])))
    if not ups and ot:
        E.append('%s: line end with ObsoleteTech %s' % (t, ot))
    # numbers = plan, between the line neighbours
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
    # strength per hammer: at most 5 percent above the better of its line neighbours (sources and targets;
    # ENGINE_FACTS_R8_UNITS 10.2 and the review fix of MC's Motor Torpedo Boat: never out-value the line)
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
    pedia = texts.get(v(e, 'Civilopedia'), '')
    n = len(pedia.split())
    if not 90 <= n <= 160:
        W.append('%s: pedia %d words' % (t, n))
    if re.search(r'[%<>&]', pedia) or any(ord(ch) > 127 for ch in pedia):
        E.append('%s: forbidden character in pedia' % t)
    if ('`%s`' % t) not in notes.split('## 4. Sources')[-1]:
        E.append('%s: no source line in notes section 4' % t)
    for tag in ('CivilizationNames', 'ExtraHoverText'):
        if child(e, tag) is not None:
            E.append('%s: carries %s of its clone' % (t, tag))
    if set(L(e, 'UnitAIs')) - {'1'} == {'UNITAI_SPY'} and not v(e, 'Help'):
        E.append('%s: human-only spy without a Help text saying so (brief notes 1.8)' % t)
    if v(e, 'Help') and v(e, 'Help') not in texts:
        E.append('%s: Help key without text' % t)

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
        if x not in NEW:
            E.append('merge %s: target %s is not a %s unit' % (t, x, BATCH))
expect = sorted(set(x for t, r in plan.items() if t not in DROPPED for x in r['upgrades_from'].split() if x in PL.U))
got = sorted(v(m, 'Type') for m in mroot.iter() if ln(m) == 'UnitInfo')
if expect != got:
    E.append('merge entries %s differ from the plan sources %s' % (got, expect))

# role scan
rs = io.open(os.path.join(HERE, 'role_scan_uc.txt'), encoding='utf-8').read().strip().splitlines()[-1]
mm = re.search(r'(\d+) with a role lost, (\d+) with a target not later, (\d+) hidden-line faults.*?, (\d+) windows under', rs)
if not mm or any(int(x) for x in mm.groups()):
    E.append('role scan: ' + rs)
if os.path.getmtime(os.path.join(HERE, 'role_scan_uc.txt')) < os.path.getmtime(P('Modules', 'Horizons', 'Horizons_UC_CIV4UnitInfos.xml')):
    E.append('role scan older than the staged XML - run role_scan_uc.py')

for x in W:
    print('WARN  ' + x)
for x in E:
    print('ERROR ' + x)
print('units %d, art defines %d, merge entries %d, text keys %d' % (len(NEW), len(arts), nm, len(texts)))
print('VERIFY UC: %d errors, %d warnings' % (len(E), len(W)))
