# -*- coding: ascii -*-
"""Checker for Horizons batch TJ (round 7, thread "the Scales"): the rules of this batch that the general validator
cannot know.   python verify_tj.py        (reads only the generated files; exit 1 on any ERROR)

 1. every TJ technology has a row in techs_TJ.tsv, at most a third carry an effect, 2-4 flavours, military <= 3
 2. every TJ technology is the PrereqTech of at least one ORDINARY building of the batch
 3. Earth costs = the mod's table at the technology's cost_col (x1 / x2 / x6); space buildings end in 55, hurry 10000
 4. quotas: ordinary >= number of technologies, World Wonders 5, exactly one National Wonder (the capstone)
 5. capstone: PrereqAmountBuildings and GlobalBuildingExtraCommerces name only this batch's ORDINARY buildings, at least
    one of them never obsoletes and is never replaced; its PrereqTech is in the middle or later part of the thread
 6. building references: BUILDING_* must be this batch's or a LIVE building (never another round-7 batch); a building
    required in the city must be unlocked no later than the building that needs it (plan / live columns)
 7. every bonus required (Bonus, PrereqBonuses) is tradeable (TechCityTrade) no later than the building's cost column
 8. ObsoleteTech later than PrereqTech (woven positions of the plan)
 9. texts: ASCII, no % < > & [ ], no long dashes or curly quotes; strategy without digits; quote form and length
10. art: icon per technology and building, splash per wonder, nothing extra
11. re-homes: each row's new_tech is a TJ technology and its 'why' carries a rehome_check verdict
"""
import collections, csv, glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TJ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TJ))
MOD = os.path.dirname(HZ)
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r7                                                    # noqa: E402

R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
THREAD = hz_r7.thread_techs('TJ')
PLAN = collections.OrderedDict((t['type'], t) for t in THREAD)
ALLPLAN, _ = hz_r7.load_plan()
POS = dict((t, hz_r7.plan_position(r)[0]) for t, r in ALLPLAN.items() if r['state'] == 'final')
ERR, WARN = [], []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


def tech_col(t):
    """cost column / position of a technology: plan for TECH_HZ_*, unwoven grid for live ones."""
    if t in ALLPLAN:
        return float(POS.get(t, ALLPLAN[t].get('cost_col', 0)))
    if t in R['techs']:
        return float(R['techs'][t]['x'])
    return None


def read_tsv(name):
    p = os.path.join(TJ, name)
    if not os.path.exists(p):
        err('%s missing' % name)
        return []
    head, rows = hz_r7.read_tsv(p)
    return rows


def kids(el):
    return list(el)


def txt(el):
    return el.text.strip() if el is not None and el.text else ''


# ------------------------------------------------------------------ load
bx = os.path.join(TJ, 'Modules', 'Horizons', 'Horizons_TJ_CIV4BuildingInfos.xml')
gx = os.path.join(TJ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TJ_CIV4GameText.xml')
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
broot = ET.parse(bx).getroot()
B = collections.OrderedDict()
for bi in broot.iter(NS + 'BuildingInfo'):
    d = dict((c.tag.replace(NS, ''), c) for c in bi)
    B[txt(d['Type'])] = d
TNS = '{http://www.firaxis.com}'
TEXT = {}
for t in ET.parse(gx).getroot().iter(TNS + 'TEXT'):
    TEXT[txt(t.find(TNS + 'Tag'))] = t.find(TNS + 'English').text or ''


def kind_of(d):
    if txt(d.get('iMaxGlobalInstances')) == '1':
        return 'WW'
    if txt(d.get('iMaxPlayerInstances')) == '1':
        return 'NW'
    return 'REG'


def child_types(d, tag, leaf='BuildingType'):
    if tag not in d:
        return []
    return [txt(e) for e in d[tag].iter(NS + leaf)]


# other round-7 batches' Types (never to be named)
OTHER = set()
for b in list(hz_r7.THREADS) + ['TV', 'TI', 'TR', 'TX', 'TY', 'ZA', 'ZB', 'ZC']:
    if b == 'TJ':
        continue
    for f in glob.glob(os.path.join(HZ, 'staging', b, 'Modules', '**', '*.xml'), recursive=True):
        try:
            s = open(f, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        OTHER.update(re.findall(r'<Type>(BUILDING_HZ_\w+)</Type>', s))

# ------------------------------------------------------------------ 1. techs_TJ.tsv
rows = read_tsv('techs_TJ.tsv')
seen = set()
neff = 0
for r in rows:
    t = r['type']
    seen.add(t)
    if t not in PLAN:
        err('techs_TJ.tsv: %s is not a TJ technology' % t)
    fl = [x for x in r['flavors'].split(';') if x]
    if not 2 <= len(fl) <= 4:
        err('%s: %d flavours' % (t, len(fl)))
    for f in fl:
        n, v = f.split(':')
        if n == 'FLAVOR_MILITARY' and int(v) > 3:
            err('%s: FLAVOR_MILITARY %s > 3' % (t, v))
    if r['effects'].strip():
        neff += 1
    if not r['quote_source'].strip():
        err('%s: no quote_source' % t)
for t in PLAN:
    if t not in seen:
        err('techs_TJ.tsv: no row for %s' % t)
if neff * 3 > len(PLAN):
    err('%d technologies carry an effect; at most %d' % (neff, len(PLAN) // 3))

# ------------------------------------------------------------------ 2-8. buildings
kinds = collections.Counter(kind_of(d) for d in B.values())
reg_by_tech = collections.Counter(txt(d['PrereqTech']) for d in B.values() if kind_of(d) == 'REG')
for t in PLAN:
    if not reg_by_tech[t]:
        err('%s unlocks no ordinary building of the batch' % t)
if kinds['REG'] < len(PLAN):
    err('only %d ordinary buildings for %d technologies' % (kinds['REG'], len(PLAN)))
if kinds['WW'] != 5:
    err('%d World Wonders; the thread row asks for 5' % kinds['WW'])
if kinds['NW'] != 1:
    err('%d National Wonders; exactly one capstone expected' % kinds['NW'])

# bonus trade technologies (core + modules' manufactured bonuses)
BONUS_TECH = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*Bonus*.xml')):
    s = open(f, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    for m in re.finditer(r'<BonusInfo>(.*?)</BonusInfo>', s, re.S):
        ty = re.search(r'<Type>(.*?)</Type>', m.group(1))
        tc = re.search(r'<TechCityTrade>(.*?)</TechCityTrade>', m.group(1))
        if ty and tc:
            BONUS_TECH[ty.group(1)] = tc.group(1)

never_obsolete_regs = set()
for name, d in B.items():
    k = kind_of(d)
    pt = txt(d.get('PrereqTech'))
    cats = child_types(d, 'MapCategoryTypes', 'MapCategoryType')
    cost = int(txt(d.get('iCost')) or 0)
    hurry = int(txt(d.get('iHurryCostModifier')) or 0)
    if pt not in PLAN:
        err('%s: PrereqTech %s is not a TJ technology' % (name, pt))
        continue
    if cats == ['MAPCATEGORY_EARTH']:
        exp = COST_BASE[PLAN[pt]['cost_col']] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
        if cost != exp:
            err('%s: iCost %d, table says %d (cost column %d)' % (name, cost, exp, PLAN[pt]['cost_col']))
        if hurry != 100:
            err('%s: iHurryCostModifier %d (Earth: 100)' % (name, hurry))
    else:
        if 'MAPCATEGORY_EARTH' in cats:
            err('%s: mixes Earth and space categories' % name)
        if cost % 100 != 55 or hurry != 10000:
            err('%s: space building must cost ...55 and have iHurryCostModifier 10000' % name)
    if k == 'REG' and 'ObsoleteTech' not in d and 'ReplacementBuildings' not in d:
        never_obsolete_regs.add(name)
    myx = tech_col(pt)
    ot = txt(d.get('ObsoleteTech'))
    if ot:
        ox = tech_col(ot)
        if ox is None or ox <= myx:
            err('%s: ObsoleteTech %s (x%s) not later than %s (x%s)' % (name, ot, ox, pt, myx))
    # building references
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings', 'GlobalBuildingExtraCommerces',
                'BuildingHappinessChanges'):
        for ref in child_types(d, tag):
            if ref in OTHER:
                err('%s: <%s> names %s of another round-7 batch' % (name, tag, ref))
            elif ref in B:
                if tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings'):
                    rx = tech_col(txt(B[ref]['PrereqTech']))
                    if rx > myx:
                        err('%s: requires %s, which comes later (x%s > x%s)' % (name, ref, rx, myx))
            elif ref in R['buildings']:
                if tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings'):
                    lt = R['buildings'][ref]['tech']
                    lx = tech_col(lt) if lt else None
                    if lx is not None and lx > myx:
                        err('%s: requires live %s (%s x%s), later than x%s' % (name, ref, lt, lx, myx))
            else:
                err('%s: <%s> names unknown building %s' % (name, tag, ref))
    # bonuses
    bons = [txt(d['Bonus'])] if 'Bonus' in d else []
    if 'PrereqBonuses' in d:
        bons += [txt(e) for e in d['PrereqBonuses'].iter(NS + 'Bonus')]
    for bn in bons:
        bt = BONUS_TECH.get(bn)
        if bt is None:
            err('%s: bonus %s unknown' % (name, bn))
        elif tech_col(bt) > myx:
            err('%s: bonus %s trades only from %s (x%s), after x%s' % (name, bn, bt, tech_col(bt), myx))
    # wonders
    if k in ('WW', 'NW'):
        if 'MovieDefineTag' not in d:
            err('%s: wonder without MovieDefineTag' % name)
        if k == 'WW' and txt(d.get('iConquestProb')) != '100':
            err('%s: WW without iConquestProb 100' % name)
        if k == 'NW' and txt(d.get('bNeverCapture')) != '1':
            err('%s: NW without bNeverCapture' % name)

# ------------------------------------------------------------------ 5. capstone
caps = [n for n, d in B.items() if kind_of(d) == 'NW']
order = list(PLAN)
for n in caps:
    d = B[n]
    idx = order.index(txt(d['PrereqTech']))
    if idx < (len(order) - 1) // 3:
        err('capstone %s sits on an early technology of the thread' % n)
    need = child_types(d, 'PrereqAmountBuildings')
    if not 2 <= len(need) <= 3:
        err('capstone %s requires %d building types (two or three asked)' % (n, len(need)))
    for x in need + child_types(d, 'GlobalBuildingExtraCommerces'):
        if x not in B or kind_of(B[x]) != 'REG':
            err('capstone %s names %s, not an ordinary building of this batch' % (n, x))
    if not any(x in never_obsolete_regs for x in need):
        err('capstone %s: none of its required buildings is permanent (an obsolete prerequisite is waived)' % n)
    if 'GlobalBuildingExtraCommerces' not in d:
        err('capstone %s does not strengthen the thread\'s buildings' % n)

# ------------------------------------------------------------------ 9. texts
for k, v in TEXT.items():
    if any(ord(ch) > 126 for ch in v) or any(ch in v for ch in '%<>&[]'):
        err('text %s: forbidden character' % k)
    if '--' in v:
        warn('text %s: double hyphen' % k)
    if k.endswith('_STRATEGY') and re.search(r'\d', v):
        err('text %s: strategy holds a digit' % k)
    if k.endswith('_QUOTE') and (len(v) > 220 or not v.startswith('"') or '" - ' not in v):
        err('text %s: quote form or length' % k)
for t in PLAN:
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TEXT:
            err('missing text TXT_KEY_%s%s' % (t, suf))
    if TEXT.get('TXT_KEY_' + t) != PLAN[t]['name']:
        err('%s: name text differs from the plan (%s)' % (t, PLAN[t]['name']))
for n in B:
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + n + suf not in TEXT:
            err('missing text TXT_KEY_%s%s' % (n, suf))
raw = open(bx, 'rb').read() + open(gx, 'rb').read()
if any(b > 126 for b in raw):
    err('non-ASCII byte in the XML')

# ------------------------------------------------------------------ 10. art
need = set()
for t in PLAN:
    need.add(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon'))
for n, d in B.items():
    i = 'hz_' + n[len('BUILDING_HZ_'):].lower()
    need.add((i, 'icon'))
    if kind_of(d) != 'REG':
        need.add((i, 'splash'))
have = set((r['id'], r['kind']) for r in read_tsv('art_TJ.tsv'))
for x in sorted(need - have):
    err('art_TJ.tsv lacks %s %s' % x)
for x in sorted(have - need):
    err('art_TJ.tsv has an extra row %s %s' % x)

# ------------------------------------------------------------------ 11. re-homes, people, hints
for r in read_tsv('rehome_TJ.tsv'):
    if r['new_tech'] not in PLAN:
        err('rehome %s: new_tech %s is not a TJ technology' % (r['type'], r['new_tech']))
    if not re.search(r'SAFE-EARLIER|SAFE-SAME|SAFE-LATER|RISKY', r['why']):
        err('rehome %s: no verdict in why' % r['type'])
gp = read_tsv('gp_names_TJ.tsv')
if not 8 <= len(gp) <= 12:
    err('%d great-person names' % len(gp))
hints = json.load(open(os.path.join(TJ, 'hints_TJ.json')))
if len(hints) != 2:
    err('%d hints' % len(hints))

for w in WARN:
    print('WARN  ' + w)
for e in ERR:
    print('ERROR ' + e)
print('verify_tj: %d technologies, %d buildings (REG %d, WW %d, NW %d), %d text keys -- ERRORS: %d  WARNINGS: %d'
      % (len(PLAN), len(B), kinds['REG'], kinds['WW'], kinds['NW'], len(TEXT), len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
