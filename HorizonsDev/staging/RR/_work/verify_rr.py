# -*- coding: ascii -*-
"""Checker for batch RR (round 11, thread "the Gear"): the rules the general validator does not know.

    python verify_rr.py          last line: VERIFY RR: ERRORS n  WARNINGS m

Checks: quotas of ROUND11_GUIDE 4.1 (T = 8 technologies), one building per technology, prices equal the house rule at
the technology's cost_col (plan, else the provisional era middle - recomputed here independently of gen_rr.py), the
four texts of every technology, all text keys, word windows, art rows, World Wonder value per 1,000 hammers against
the core era median (tools/wonder_rebalance.py's model), the capstone against 1.5 x its investment, the round-9 space
caps (ROUND9_GUIDE 5) by hand, units (clone, cost = column median, upgrades later), a source line per item in
notes_RR.md.
"""
import io, json, os, re, statistics, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
RR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RR))
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as W  # noqa: E402

ERR, WARN = [], []


def err(m):
    ERR.append(m)
    print('  ERROR', m)


def warn(m):
    WARN.append(m)
    print('  WARN ', m)


def local(t):
    return t.split('}')[-1]


def kids(e):
    return dict((local(c.tag), c) for c in e)


def txt(c):
    return (c.text or '').strip() if c is not None else ''


def read_tsv(p):
    L = io.open(p, encoding='utf-8').read().splitlines()
    h = L[0].split('\t')
    return [dict(zip(h, x.split('\t'))) for x in L[1:] if x.strip()]


# ------------------------------------------------------------------ inputs
draft = dict((d['type'], d) for d in read_tsv(os.path.join(R11, 'TECH_DRAFT_R11.tsv'))
             if d.get('batch') == 'RR' and d.get('priority') == 'must')
plan_rows = read_tsv(os.path.join(R11, 'TECH_PLAN_R11.tsv'))
plan = dict((d['type'], d) for d in plan_rows if d.get('round') == '11' and d['type'] in draft)
# review 2026-11-28: the plan is final (TECH_PLAN_R11.final) - the thread's technologies are the plan's rows
FINAL = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
T = sorted(plan) if FINAL else sorted(draft)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
cols = {}
for ln in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 1 and p[1].strip():
        cols[p[0]] = int(float(p[1]))
for d in plan_rows:
    if d.get('cost_col'):
        cols[d['type']] = int(d['cost_col'])
ERA = {'CLASSICAL': 'C2C_ERA_CLASSICAL', 'MEDIEVAL': 'C2C_ERA_MEDIEVAL', 'RENAISSANCE': 'C2C_ERA_RENAISSANCE',
       'INDUSTRIAL': 'C2C_ERA_INDUSTRIAL', 'ATOMIC': 'C2C_ERA_ATOMIC', 'INFORMATION': 'C2C_ERA_INFORMATION',
       'NANOTECH': 'C2C_ERA_NANOTECH', 'TRANSHUMAN': 'C2C_ERA_TRANSHUMAN', 'STELLAR': 'C2C_ERA_GALACTIC'}
by_era = {}
for t, d in R['techs'].items():
    if d.get('enabled') and t in cols:
        by_era.setdefault(d['era'], []).append(cols[t])
mid = dict((e, statistics.median_low(sorted(v))) for e, v in by_era.items())
info = {}
for t in T:
    if t in plan:
        info[t] = (ERA[plan[t]['era'].upper()], int(plan[t]['cost_col']))
    else:
        e = ERA[draft[t]['era'].upper()]
        info[t] = (e, mid[e])
levels = read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'))
LV = dict((d['cost_col'], d) for d in levels)
targets = dict((d['era'], float(d['core_median'])) for d in read_tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))

ns = lambda p: ET.parse(p).getroot()
bfile = os.path.join(RR, 'Modules', 'Horizons', 'Horizons_RR_CIV4BuildingInfos.xml')
ufile = os.path.join(RR, 'Modules', 'Horizons', 'Horizons_RR_CIV4UnitInfos.xml')
tfile = os.path.join(RR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RR_CIV4GameText.xml')
B = [kids(e) for e in ns(bfile).iter() if local(e.tag) == 'BuildingInfo']
U = [kids(e) for e in ns(ufile).iter() if local(e.tag) == 'UnitInfo']
TX = {}
for e in ns(tfile).iter():
    if local(e.tag) == 'TEXT':
        k = kids(e)
        TX[txt(k.get('Tag'))] = txt(k.get('English'))
notes = io.open(os.path.join(RR, 'notes_RR.md'), encoding='utf-8').read()
src_part = notes.split('## 4. Sources', 1)[1] if '## 4. Sources' in notes else ''
art = read_tsv(os.path.join(RR, 'art_RR.tsv'))
art_ids = set((a['id'], a['kind']) for a in art)


def kind(k):
    if txt(k.get('iMaxGlobalInstances')) == '1':
        return 'WW'
    if txt(k.get('iMaxPlayerInstances')) == '1':
        return 'NW'
    return 'REG'


def cats(k):
    c = k.get('MapCategoryTypes')
    return [txt(x) for x in c] if c is not None else []


def space(k):
    return 'MAPCATEGORY_EARTH' not in cats(k)


def ints(c):
    return [int(txt(x)) for x in c] if c is not None else []


def words(s):
    return len(s.split())


# ------------------------------------------------------------------ technologies
print('== technologies (%d must rows; %d in the plan)' % (len(T), len(plan)))
if len(T) != (7 if FINAL else 8):
    err('expected %d technologies, found %d' % (7 if FINAL else 8, len(T)))
for t in T:
    for suf, lo, hi in (('', 0, 0), ('_PEDIA', 120, 200), ('_QUOTE', 0, 0), ('_STRATEGY', 0, 0)):
        key = 'TXT_KEY_' + t + suf
        if key not in TX:
            err('missing text %s' % key)
            continue
        if lo and not lo <= words(TX[key]) <= hi:
            err('%s has %d words (window %d-%d)' % (key, words(TX[key]), lo, hi))
    q = TX.get('TXT_KEY_' + t + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+" - .+$', q):
        err('quote of %s: %d characters or wrong form' % (t, len(q)))
    if TX.get('TXT_KEY_' + t) != (plan.get(t) or draft[t])['name']:
        err('name of %s is not the plan / draft name' % t)
    if re.search(r'\d', TX.get('TXT_KEY_' + t + '_STRATEGY', '')):
        err('strategy of %s contains digits' % t)
    if ('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') not in art_ids:
        err('no icon request for %s' % t)
    if t not in src_part:
        err('no source line for %s in notes_RR.md section 4' % t)
trows = read_tsv(os.path.join(RR, 'techs_RR.tsv'))
neff = sum(1 for d in trows if d['effects'].strip())
if neff > len(T) // 3:
    err('%d technologies carry an effect (at most a third)' % neff)
if set(d['type'] for d in trows) != set(T):
    err('techs_RR.tsv rows differ from the thread technologies')

# ------------------------------------------------------------------ buildings
print('== buildings (%d)' % len(B))
per_tech = dict((t, {'REG': 0, 'WW': 0, 'NW': 0, 'SPACE': 0}) for t in T)
values = []
cost_of = {}
for k in B:
    ty = txt(k['Type'])
    kd = kind(k)
    tech = txt(k.get('PrereqTech'))
    if tech not in info:
        err('%s: technology %s is not one of the thread' % (ty, tech))
        continue
    era, cc = info[tech]
    per_tech[tech][kd] += 1
    if kd == 'REG' and space(k):
        per_tech[tech]['SPACE'] += 1
    want = int(LV[str(cc)]['rule_' + kd])
    cost_of[ty] = int(txt(k['iCost']))
    if cost_of[ty] != want:
        err('%s: iCost %s, the rule at cost column %d says %d' % (ty, txt(k['iCost']), cc, want))
    for suf, lo, hi in (('', 0, 0), ('_PEDIA', 60 if space(k) else 90, 110 if space(k) else 160), ('_STRATEGY', 0, 0)):
        key = 'TXT_KEY_' + ty + suf
        if key not in TX:
            err('missing text %s' % key)
        elif lo and not lo <= words(TX[key]) <= hi:
            err('%s has %d words (window %d-%d)' % (key, words(TX[key]), lo, hi))
    s = TX.get('TXT_KEY_' + ty + '_STRATEGY', '')
    if re.search(r'\d', s) or not 1 <= len(re.findall(r'[.!?](\s|$)', s)) <= 2:
        err('%s: strategy must be 1-2 sentences without digits' % ty)
    aid = 'hz_' + ty[len('BUILDING_HZ_'):].lower()
    if (aid, 'icon') not in art_ids:
        err('%s: no icon request' % ty)
    if kd != 'REG' and (aid, 'splash') not in art_ids:
        err('%s: no splash request' % ty)
    if kd != 'REG' and not txt(k.get('MovieDefineTag')):
        err('%s: wonder without MovieDefineTag' % ty)
    if ty not in src_part:
        err('%s: no source line in notes_RR.md section 4' % ty)
    if txt(k.get('ObsoleteTech')):
        warn('%s obsoletes: it must retire into a core replacement building (XR rule)' % ty)
    if cats(k) not in (['MAPCATEGORY_EARTH'], ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']):
        err('%s: map categories %s' % (ty, cats(k)))
    e = W.ERAS.index(era)
    if kd in ('WW', 'NW'):
        v = W.value(k, e)[0]
        values.append((ty, kd, era, v, cost_of[ty], k))
    # ---- round-9 space caps by hand (ROUND9_GUIDE 5)
    if space(k):
        lim = {'C2C_ERA_NANOTECH': (40, 10, 4), 'C2C_ERA_TRANSHUMAN': (60, 15, 5), 'C2C_ERA_GALACTIC': (90, 25, 5)}.get(era)
        if lim is None:
            err('%s: a space building before the Nanotech era' % ty)
            continue
        f = {'REG': 1, 'NW': 2, 'WW': 4}[kd]
        com = sum(ints(k.get('CommerceChanges')))
        yl = ints(k.get('YieldChanges')) + [0, 0, 0]
        hh = int(txt(k.get('iHappiness')) or 0) + int(txt(k.get('iHealth')) or 0)
        if com > lim[0] * f or yl[1] > lim[1] * f or hh > lim[2] * f:
            err('%s: space cap: commerce %d / production %d / happy+health %d over %s x %d' % (ty, com, yl[1], hh, lim, f))
        if yl[0] > 0:
            err('%s: space building gives food' % ty)
        for tag in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
                    'iHealthPercentPerPopulation', 'iGlobalPopulationChange', 'iFreeTechs', 'bGoldenAge',
                    'VictoryThresholds', 'iPrereqPopulation'):
            if k.get(tag) is not None:
                err('%s: %s is not allowed in a space building' % (ty, tag))
        pct = [(tag, x) for tag in ('YieldModifiers', 'CommerceModifiers') for x in ints(k.get(tag)) if x]
        capp = {'REG': 3, 'NW': 8, 'WW': 15}[kd]
        if len(pct) > 1 or any(abs(x) > capp for _, x in pct):
            err('%s: percent modifiers %s (at most one of %d)' % (ty, pct, capp))
        mm = int(txt(k.get('iMaintenanceModifier')) or 0)
        if mm not in (0, -5, -10, -15):
            err('%s: iMaintenanceModifier %d' % (ty, mm))
        sp = sum(int(txt(x.find('{*}iSpecialistCount') if x.find('{*}iSpecialistCount') is not None else x[1]))
                 for x in k['SpecialistCounts']) if k.get('SpecialistCounts') is not None else 0
        if sp > 2:
            err('%s: %d specialist slots' % (ty, sp))
        if txt(k.get('iHurryCostModifier')) != '10000':
            err('%s: space iHurryCostModifier must be 10000' % ty)
        if kd == 'REG' and ([txt(k.get(x)) for x in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                                                       'iCostComplexityModifier')] != ['1', '1', '1', '1']
                            or txt(k.get('iConquestProb')) != '66'):
            err('%s: space ordinary building needs ratings 1/1/1/1 and iConquestProb 66' % ty)

n_reg = sum(d['REG'] for d in per_tech.values())
if n_reg < len(T) + 1:
    err('%d ordinary buildings, the quota is T + 1 = %d' % (n_reg, len(T) + 1))
for t, d in per_tech.items():
    if d['REG'] + d['WW'] + d['NW'] < 1 or d['REG'] < 1:
        err('%s carries no ordinary building' % t)
    if d['WW'] > 1:
        err('%s carries %d World Wonders (at most one)' % (t, d['WW']))
nww = sum(d['WW'] for d in per_tech.values())
if nww != round(len(T) / 2.0):
    err('%d World Wonders, the quota is round(T / 2) = %d' % (nww, round(len(T) / 2.0)))
late = sorted(T, key=lambda t: info[t][1])[-2:]
if sum(per_tech[t]['SPACE'] for t in late) < 2:
    err('fewer than 2 space buildings on the two latest technologies %s' % late)

caps = [k for k in B if txt(k['Type']) == 'BUILDING_HZ_CAPSTONE_GEAR']
if len(caps) != 1:
    err('exactly one BUILDING_HZ_CAPSTONE_GEAR expected')
else:
    k = caps[0]
    fp = k.get('FreePromoTypes')
    if fp is None or 'PROMOTION_HZ_TRADITION_GEAR' not in ET.tostring(fp, encoding='unicode'):
        (warn if 'USE_TRADITION = False' in io.open(os.path.join(HERE, 'gen_rr.py')).read() else err)(
            'capstone without the tradition promotion (USE_TRADITION is off until batch NA stages it)')
    order = [local(c.tag) for c in ET.parse(bfile).getroot().iter() if False]
    if txt(k.get('ObsoleteTech')):
        err('capstone obsoletes')
    if txt(k.get('bNeverCapture')) != '1':
        err('capstone without bNeverCapture')

print('== wonders: value per 1,000 hammers (tools/wonder_rebalance.py value()) against the core era median')
for ty, kd, era, v, c, k in values:
    tg = targets[era]
    if kd == 'WW':
        need = tg * c / 1000.0
        line = '%-42s %s value %6.1f  per 1000 %5.2f  era median %5.2f' % (ty, era[8:], v, 1000.0 * v / c, tg)
        print('   ', line)
        if v < need:
            err('%s below the era median: %.1f < %.1f' % (ty, v, need))
    else:
        # review: tools/capstone_plan.py / capstone_scan.py model - investment = own iCost + the iCost of prerequisite
        # WONDERS (this capstone's prerequisites are ordinary buildings, so: own iCost); trimmed EXACTLY (<= 1.05 x)
        inv = c
        pa = k.get('PrereqAmountBuildings')
        for pb in (pa if pa is not None else []):
            pk = kids(pb)
            if pk.get('BuildingType') is not None and txt(pk['BuildingType']) in [txt(x['Type']) for x in B if kind(x) != 'REG']:
                inv += cost_of.get(txt(pk['BuildingType']), 0) * int(txt(pk['iNumBuildingNeeded']))
        # integration r11: DECISIONS_R11 23 - investment = own iCost + stated count x each prerequisite's iCost
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'content', 'r11', 'review'))
        import caprule_r11 as CR
        inv = CR.investment(ty)
        need = 1.5 * tg * inv / 1000.0
        if not CR.ok(v, need):
            err('%s capstone value %.1f not within 5 percent of 1.5 x investment x era median = %.1f (decision 23)' % (ty, v, need))
        if v > need * 1.05:
            err('%s above the capstone rule: %.1f > 1.05 x %.1f' % (ty, v, need))
        print('    %-42s %s value %6.1f  investment %d  target 1.5 x %.2f x %.1f = %.1f' % (ty, era[8:], v, inv, tg,
                                                                                         inv / 1000.0, need))
        if v < need * 0.95:
            err('%s below 1.5 x its investment: %.1f < %.1f' % (ty, v, need))

# ------------------------------------------------------------------ units
print('== units (%d)' % len(U))
if not 2 <= len(U) <= 3:
    err('%d units (2 or 3 wanted)' % len(U))
xs = dict((t, int(d.get('x', 0) or 0)) for t, d in R['techs'].items())
for k in U:
    ty = txt(k['Type'])
    tech = txt(k.get('PrereqTech'))
    if tech not in info:
        err('%s: technology %s not of the thread' % (ty, tech))
        continue
    cc = info[tech][1]
    med = None
    for d in range(30):
        for c in (cc - d, cc + d):
            v = LV.get(str(c), {}).get('median_unit', '')
            if v and med is None:
                med = int(float(v))
    if int(txt(k['iCost'])) != med:
        err('%s: iCost %s, the median unit cost near cost column %d is %s' % (ty, txt(k['iCost']), cc, med))
    for suf in ('', '_PEDIA', '_HELP'):
        if 'TXT_KEY_' + ty + suf not in TX:
            err('missing text TXT_KEY_%s%s' % (ty, suf))
    if not cats(k):
        err('%s: no MapCategoryTypes' % ty)
    if (ty[len('UNIT_'):].lower(), 'icon') not in art_ids:
        err('%s: no icon request' % ty)
    if ty not in src_part:
        err('%s: no source line in notes_RR.md section 4' % ty)
    up = k.get('UnitUpgrades')
    for x in (up if up is not None else []):
        tt = R['types'] and txt(x)
        print('    %s upgrades to %s' % (ty, tt))

# ------------------------------------------------------------------ texts
for key, val in TX.items():
    if re.search(r'[^\x20-\x7e]', val) or '%' in val:
        err('%s: non-ASCII or percent sign' % key)
refd = set(re.findall(r'TXT_KEY_[A-Z0-9_]+', io.open(bfile).read() + io.open(ufile).read()))
for r_ in refd:
    if r_ not in TX:
        err('referenced text key %s missing' % r_)

print('VERIFY RR: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
