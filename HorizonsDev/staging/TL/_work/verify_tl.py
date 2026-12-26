# -*- coding: ascii -*-
"""verify_tl.py - independent checks of batch TL (thread the Loom) that the general validator cannot know.

    python verify_tl.py

Reads the GENERATED files (not gen_tl.py's table) plus the plan, the cost table, the live bonus XML and hz_refs.json:
  1  every technology of the thread unlocks at least one ordinary building of the batch
  2  iCost = house cost table at the technology's cost_col (x1 ordinary, x2 National, x6 World Wonder)
  3  every building named (PrereqInCity / PrereqOr / PrereqAmount / GlobalBuildingExtraCommerces / Replacement) is
     this batch's own or LIVE - never another round-7 batch's - and is available no later than the naming building
  4  every bonus named is usable (TechCityTrade) no later than the building's technology
  5  ObsoleteTech lies after the PrereqTech
  6  capstone: one National Wonder; PrereqTech in the later half of the thread; PrereqAmountBuildings names 2-3 own
     ordinary buildings, at least one of them never obsolete; it strengthens own buildings (GlobalBuildingExtraCommerces)
  7  wonders carry MovieDefineTag; art_TL.tsv has an icon for every tech / building and a splash for every wonder
  8  texts: every key present, ASCII, no percent / angle brackets / ampersand; tech names = plan names; quotes in the
     form "..." - Author and at most 220 characters; at most a third of the technologies carry a direct effect
"""
import glob, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
MOD = os.path.dirname(HZ)
B = 'TL'
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
ERR = []


def err(msg):
    ERR.append(msg)


def tsv(path):
    rows = [l.rstrip('\n').split('\t') for l in open(path, encoding='utf-8') if l.strip()]
    return rows[0], [dict(zip(rows[0], r)) for r in rows[1:]]


# ---------------------------------------------------------------- reference data
_, plan_rows = tsv(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'))
PLAN = dict((r['type'], r) for r in plan_rows)
MINE = [r['type'] for r in plan_rows if r['thread'] == B]
_, cc_rows = tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'))
POS = dict((r['type'], float(r['pos'])) for r in cc_rows)          # column a tech arrives in after the weave
CC = dict((r['type'], int(r['cost_col'])) for r in cc_rows)
COST = {}
for line in open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if p and p[0].isdigit() and len(p) >= 6:
        COST[int(p[0])] = {'REG': int(p[2]), 'NW': int(p[3]), 'WW': int(p[5])}
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
LIVE_B = R['buildings']

BONUS_TECH = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True):
    s = open(f, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    for m in re.finditer(r'<BonusInfo>(.*?)</BonusInfo>', s, re.S):
        t = re.search(r'<Type>(.*?)</Type>', m.group(1)).group(1)
        c = re.search(r'<TechCityTrade>(.*?)</TechCityTrade>', m.group(1))
        BONUS_TECH[t] = c.group(1) if c else None


def loc(t):
    return t.tag.replace(NS, '')


def text_of(el, tag):
    c = el.find(NS + tag)
    return c.text.strip() if c is not None and c.text else None


# ---------------------------------------------------------------- the generated files
bx = os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % B)
tx = os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)
root = ET.parse(bx).getroot()
BLD = {}
for bi in root.iter(NS + 'BuildingInfo'):
    BLD[text_of(bi, 'Type')] = bi
TEXT = {}
for t in ET.parse(tx).getroot():
    TEXT[t.find('{http://www.firaxis.com}Tag').text] = t.find('{http://www.firaxis.com}English').text or ''


def kind(bi):
    if text_of(bi, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if text_of(bi, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


def tech_of_building(b):
    if b in BLD:
        return text_of(BLD[b], 'PrereqTech')
    return LIVE_B.get(b, {}).get('tech')


def named_buildings(bi):
    out = []
    for path in ('PrereqInCityBuildings/BuildingType', 'PrereqOrBuildings/BuildingType',
                 'PrereqAmountBuildings/PrereqBuilding/BuildingType', 'ReplacementBuildings/BuildingType',
                 'GlobalBuildingExtraCommerces/BuildingExtraCommerce/BuildingType'):
        el_path = '/'.join(NS + p for p in path.split('/'))
        out += [(path.split('/')[0], e.text.strip()) for e in bi.findall(el_path)]
    return out


def named_bonuses(bi):
    out = []
    for path in ('Bonus', 'PrereqBonuses/Bonus', 'BonusCommercePercentChanges/BonusCommercePercentChange/BonusType',
                 'BonusHappinessChanges/BonusHappinessChange/BonusType', 'ExtraFreeBonuses/ExtraFreeBonus/FreeBonus'):
        el_path = '/'.join(NS + p for p in path.split('/'))
        out += [(path.split('/')[0], e.text.strip()) for e in bi.findall(el_path)]
    return out


# 1 every technology unlocks an ordinary building
for t in MINE:
    regs = [b for b, bi in BLD.items() if text_of(bi, 'PrereqTech') == t and kind(bi) == 'REG']
    if not regs:
        err('1: %s unlocks no ordinary building' % t)

for b, bi in BLD.items():
    tech = text_of(bi, 'PrereqTech')
    k = kind(bi)
    if tech not in MINE:
        err('%s: PrereqTech %s is not a technology of thread %s' % (b, tech, B))
        continue
    # 2 cost
    want = COST[int(PLAN[tech]['cost_col'])][k]
    if int(text_of(bi, 'iCost')) != want:
        err('2: %s iCost %s, cost table wants %d (%s at cost_col %s)' % (b, text_of(bi, 'iCost'), want, k, PLAN[tech]['cost_col']))
    # 3 buildings named
    for where, nb in named_buildings(bi):
        if nb in BLD:
            other_tech = text_of(BLD[nb], 'PrereqTech')
        elif nb in LIVE_B and LIVE_B[nb].get('live'):
            other_tech = LIVE_B[nb].get('tech')
        else:
            err('3: %s names %s in %s: neither this batch\'s nor a live building' % (b, nb, where))
            continue
        if nb.startswith('BUILDING_HZ_') and nb not in BLD and not LIVE_B.get(nb, {}).get('live'):
            err('3: %s names another batch\'s building %s' % (b, nb))
        if where == 'PrereqOrBuildings':
            # an OR list (often a live replacement chain) is fine when one member is there in time
            members = [e.text.strip() for e in bi.findall(NS + 'PrereqOrBuildings/' + NS + 'BuildingType')]
            if any(POS.get(tech_of_building(m) or '', 999) <= POS[tech] for m in members):
                continue
        if where != 'ReplacementBuildings' and other_tech and POS.get(other_tech, 0) > POS[tech]:
            err('3: %s (%s, column %.1f) names %s in %s, which arrives later (%s, column %.1f)' % (
                b, tech, POS[tech], nb, where, other_tech, POS.get(other_tech, -1)))
    # 4 bonuses usable in time
    for where, bn in named_bonuses(bi):
        if bn not in BONUS_TECH:
            err('4: %s names unknown bonus %s' % (b, bn))
            continue
        bt = BONUS_TECH[bn]
        if where in ('Bonus', 'PrereqBonuses') and bt and POS.get(bt, 999) > POS[tech]:
            # an OR list is fine as long as one member is usable in time
            if where == 'PrereqBonuses':
                members = [e.text.strip() for e in bi.findall(NS + 'PrereqBonuses/' + NS + 'Bonus')]
                if any(POS.get(BONUS_TECH.get(m) or '', 0) <= POS[tech] for m in members):
                    continue
            err('4: %s needs %s (%s), usable only from column %.1f, after its own tech (column %.1f)' % (
                b, bn, where, POS.get(bt, -1), POS[tech]))
    # 5 obsolete after prereq
    ob = text_of(bi, 'ObsoleteTech')
    if ob and POS.get(ob, 0) <= POS[tech]:
        err('5: %s ObsoleteTech %s (column %s) is not after %s (column %s)' % (b, ob, POS.get(ob), tech, POS[tech]))
    # 7 wonders
    if k != 'REG' and not text_of(bi, 'MovieDefineTag'):
        err('7: wonder %s has no MovieDefineTag' % b)
    # 8 texts of buildings
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + b + suf not in TEXT:
            err('8: text TXT_KEY_%s%s missing' % (b, suf))

# 6 capstone
nws = [b for b, bi in BLD.items() if kind(bi) == 'NW']
if len(nws) != 1:
    err('6: %d National Wonders (one capstone wanted)' % len(nws))
for b in nws:
    bi = BLD[b]
    tech = text_of(bi, 'PrereqTech')
    if MINE.index(tech) < len(MINE) // 2:
        err('6: capstone %s sits on %s, in the early part of the thread' % (b, tech))
    need = [(e.find(NS + 'BuildingType').text, int(e.find(NS + 'iNumBuildingNeeded').text))
            for e in bi.findall(NS + 'PrereqAmountBuildings/' + NS + 'PrereqBuilding')]
    own = [n for n, c in need if n in BLD and kind(BLD[n]) == 'REG']
    if not 2 <= len(own) <= 3 or len(own) != len(need):
        err('6: capstone needs %s; two or three of the thread\'s own ordinary buildings wanted' % need)
    if not any(text_of(BLD[n], 'ObsoleteTech') is None for n in own):
        err('6: every building the capstone requires goes obsolete (and would be waived)')
    targets = [e.text for e in bi.findall(NS + 'GlobalBuildingExtraCommerces/' + NS + 'BuildingExtraCommerce/' + NS + 'BuildingType')]
    if not targets or any(t not in BLD for t in targets):
        err('6: capstone strengthens %s; it should strengthen the thread\'s own buildings' % targets)

# 7 art
_, art = tsv(os.path.join(OUT, 'art_%s.tsv' % B))
have = set((r['id'], r['kind']) for r in art)
for t in MINE:
    if ('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') not in have:
        err('7: no icon row for %s' % t)
for b, bi in BLD.items():
    i = 'hz_' + b[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        err('7: no icon row for %s' % b)
    if kind(bi) != 'REG' and (i, 'splash') not in have:
        err('7: no splash row for wonder %s' % b)

# 8 technology texts and the techs table
_, trows = tsv(os.path.join(OUT, 'techs_%s.tsv' % B))
if sorted(r['type'] for r in trows) != sorted(MINE):
    err('8: techs_%s.tsv rows differ from the plan' % B)
if sum(1 for r in trows if r.get('effects')) * 3 > len(MINE):
    err('8: more than a third of the technologies carry a direct effect')
for t in MINE:
    base = 'TXT_KEY_' + t
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if base + suf not in TEXT:
            err('8: text %s%s missing' % (base, suf))
    if TEXT.get(base) != PLAN[t]['name']:
        err('8: %s name "%s" differs from the plan "%s"' % (t, TEXT.get(base), PLAN[t]['name']))
    q = TEXT.get(base + '_QUOTE', '')
    if not re.match(r'^"[^"]+" - \S.*$', q) or len(q) > 220:
        err('8: %s quote not in the form "..." - Author or too long (%d)' % (t, len(q)))
for k, v in TEXT.items():
    if any(ord(c) > 126 for c in v) or re.search(r'[%<>&\[\]]', v) or '--' in v:
        err('8: text %s holds a forbidden character' % k)

print('verify_tl: %d buildings (%s), %d technologies, %d text keys, %d art rows' % (
    len(BLD), ', '.join('%s %d' % (k, sum(kind(bi) == k for bi in BLD.values())) for k in ('REG', 'WW', 'NW')),
    len(MINE), len(TEXT), len(art)))
for e in ERR:
    print('  ERROR ' + e)
print('verify_tl: %d errors' % len(ERR))
sys.exit(1 if ERR else 0)
