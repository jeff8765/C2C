# -*- coding: ascii -*-
"""Checker for Horizons batch CF (round 8, thread "the Flask"): rules of this batch the general validator cannot know.

    python verify_cf.py        -> prints every problem, then "verify_cf: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cf.py), so it also catches a stale or hand-edited output. Read-only.
"""
import glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CF = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CF))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
EARTH = ['MAPCATEGORY_EARTH']
SPACE_CATS = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
              'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM'}
GP_UNITS = {'UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE'}
TECH_EFFECTS = {'iTradeRoutes', 'iHealth', 'iHappiness', 'iWorkerSpeedModifier', 'iFeatureProductionModifier',
                'iGlobalTradeModifier', 'iGlobalForeignTradeModifier', 'iTradeMissionModifier', 'DomainExtraMoves',
                'bGoodyTech', 'iPower'}
QUOTA = {'REG': 9, 'WW': 4, 'NW': 2}
CAPSTONE = 'BUILDING_HZ_CAPSTONE_FLASK'
TRADITION = 'PROMOTION_HZ_TRADITION_FLASK'
P = []


def bad(msg):
    P.append(msg)


def tsv(path):
    lines = io.open(path, encoding='ascii').read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def words(s):
    return len(s.split())


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


# ------------------------------------------------------------------ the plan and the frozen cost columns
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
ALLPLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()))
PLAN = dict((t, d) for t, d in ALLPLAN.items() if d['thread'] == 'CF')
if len(PLAN) != 7:
    bad('plan holds %d CF technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
COL = {}
for ln in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    try:
        COL[p[0]] = float(p[2])
    except (IndexError, ValueError):
        pass
for t, d in ALLPLAN.items():
    if d.get('cost_col'):
        COL.setdefault(t, float(d['cost_col']))

# ------------------------------------------------------------------ live bonuses: TechCityTrade (comment-blanked)
TRADE = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', '**', '*BonusInfos.xml'), recursive=True) + \
         glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True):
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), io.open(f, encoding='utf-8', errors='replace').read(), flags=re.S)
    for m in re.finditer(r'<BonusInfo>(.*?)</BonusInfo>', s, flags=re.S):
        t = re.search(r'<Type>(.*?)</Type>', m.group(1))
        c = re.search(r'<TechCityTrade>(.*?)</TechCityTrade>', m.group(1))
        if t and c and c.group(1):
            TRADE[t.group(1)] = c.group(1)      # module merge entries (zDepend) come later and win

# ------------------------------------------------------------------ texts
tf = os.path.join(CF, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CF_CIV4GameText.xml')
raw = open(tf, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    bad('GameText holds a non-ASCII byte')
TXT = {}
for t in ET.fromstring(raw).iter(GNS + 'TEXT'):
    TXT[t.find(GNS + 'Tag').text] = t.find(GNS + 'English').text or ''
for k, v in TXT.items():
    for ch in '%<>&[]':
        if ch in v:
            bad('%s holds %r' % (k, ch))
    if '--' in v:
        bad('%s holds a double hyphen (long dash)' % k)

for t, row in PLAN.items():
    b = 'TXT_KEY_' + t
    if TXT.get(b) != row['name']:
        bad('%s name %r != plan %r' % (t, TXT.get(b), row['name']))
    n = words(TXT.get(b + '_PEDIA', ''))
    if not 120 <= n <= 200:
        bad('%s pedia has %d words (120-200)' % (t, n))
    q = TXT.get(b + '_QUOTE', '')
    if not (q.startswith('"') and '" - ' in q and len(q) <= 220 and '(' not in q):
        bad('%s quote malformed or longer than 220 characters (%d)' % (t, len(q)))
    s = TXT.get(b + '_STRATEGY', '')
    if not s or words(s) > 60 or sentences(s) > 2:
        bad('%s strategy must be one or two sentences' % t)
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        nm = R['techs'].get(rt, {}).get('desc') or (ALLPLAN.get(rt, {}).get('name'))
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CF.tsv
head, trows = tsv(os.path.join(CF, 'techs_CF.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CF.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CF.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    if r['effects'].strip() and r['effects'].split(':')[0] not in TECH_EFFECTS:
        bad('%s effect %s is not on the whitelist' % (r['type'], r['effects']))
    fl = dict((x.split(':')[0], int(x.split(':')[1])) for x in r['flavors'].split(';'))
    if not 2 <= len(fl) <= 4 or any(not 1 <= v <= 10 for v in fl.values()):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if fl.get('FLAVOR_MILITARY', 0) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CF, 'Modules', 'Horizons', 'Horizons_CF_CIV4BuildingInfos.xml')
root = ET.parse(bf).getroot()
BLD = {}
for bi in root.iter(NS + 'BuildingInfo'):
    BLD[bi.find(NS + 'Type').text] = bi


def g(bi, tag):
    e = bi.find(NS + tag)
    return e.text if e is not None else None


def kind(bi):
    if g(bi, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if g(bi, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


def cats(bi):
    return [c.text for c in bi.find(NS + 'MapCategoryTypes')]


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
space = []
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CF technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    c = cats(bi)
    if c == EARTH:
        if g(bi, 'iHurryCostModifier') != '100':
            bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    else:
        space.append(t)
        if not set(c) <= SPACE_CATS or 'MAPCATEGORY_EARTH' in c:
            bad('%s mixes Earth and space categories or names an unknown one: %s' % (t, c))
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if COL.get(tech, 0) < 99:
            bad('%s space building on a technology before Nanotech' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CF' % (t, e.text))
        if e.tag in (NS + 'ObsoleteTech', NS + 'ReplacementBuildings', NS + 'ObsoletesToBuilding'):
            bad('%s carries %s: nothing in the Flask obsoletes or is replaced (the capstone chain must stay buildable)'
                % (t, e.tag[len(NS):]))
    # bonuses must trade no later than the building's technology (TechCityTrade, frozen columns)
    mycol = COL.get(tech, 999)
    need = [e.text for e in bi.findall(NS + 'Bonus')]
    ors = [e.text for pb in bi.findall(NS + 'PrereqBonuses') for e in pb]
    for b in need:
        if COL.get(TRADE.get(b), 999) > mycol:
            bad('%s needs %s, which trades only from %s' % (t, b, TRADE.get(b)))
    if ors and min(COL.get(TRADE.get(b), 999) for b in ors) > mycol:
        bad('%s: none of %s trades by its technology' % (t, ors))
    for e in bi.iter(NS + 'FreeBonus'):
        # reviewer r8-rev-threads-2 (REVIEW_CF.md 2): the plan of 08:50 moved Petrochemicals before Plastics, so the
        # Steam Cracker's Plastic waits one technology (Petrochemicals leads straight to Plastics); its texts say so
        if (t, e.text) == ('BUILDING_HZ_STEAM_CRACKER', 'BONUS_PLASTIC'):
            continue
        if COL.get(TRADE.get(e.text), 999) > mycol:
            bad('%s gives %s, which works only from %s' % (t, e.text, TRADE.get(e.text)))
    for e in bi.iter(NS + 'BonusType'):
        if COL.get(TRADE.get(e.text), 999) > mycol:
            bad('%s uses %s, which trades only from %s' % (t, e.text, TRADE.get(e.text)))
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if c != EARTH else 90
    if not lo <= n <= 160:
        bad('%s pedia has %d words (%d-160)' % (t, n, lo))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if sentences(s) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and g(bi, 'iConquestProb') != '100':
        bad('%s World Wonder needs iConquestProb 100' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if k == 'WW' and g(bi, 'GreatPeopleUnitType') is None:
        bad('%s World Wonder without great-people points' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, this batch plans %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if len(space) < 2:
    bad('a thread ending in Nanotech needs at least two buildings for space cities (found %d)' % len(space))

# ------------------------------------------------------------------ capstone
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if cats(cap) != EARTH:
        bad('capstone must be an Earth building')
    if cap.find(NS + 'Bonus') is not None or cap.find(NS + 'PrereqBonuses') is not None or g(cap, 'iPrereqPopulation'):
        bad('capstone has a bonus or population gate (it must stay buildable in any era)')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    for b, n in need:
        if b not in BLD or kind(BLD[b]) != 'REG' or cats(BLD[b]) != EARTH:
            bad('capstone requires %s, which is not an Earth ordinary building of CF' % b)
        elif ORDER.index(g(BLD[b], 'PrereqTech')) > ORDER.index(g(cap, 'PrereqTech')):
            bad('capstone requires %s, which comes after it' % b)
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone must carry exactly %s (found %s)' % (TRADITION, promos))
    tags = [c.tag[len(NS):] for c in cap]
    if 'FreePromoTypes' in tags and tags[tags.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
        bad('FreePromoTypes must stand immediately before MapCategoryTypes')
    if cap.find(NS + 'FreePromotionCondition') is not None or cap.find(NS + 'bApplyFreePromotionOnMove') is not None:
        bad('capstone: no FreePromotionCondition, no bApplyFreePromotionOnMove')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CF, 'art_CF.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CF.tsv header wrong')
have = set((r['id'], r['kind']) for r in arows)
for t in PLAN:
    if ('hz_tech_' + t[8:].lower(), 'icon') not in have:
        bad('art: no icon for %s' % t)
for t, bi in BLD.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % t)
    if kind(bi) != 'REG' and (i, 'splash') not in have:
        bad('art: no splash for %s' % t)
for r in arows:
    if sentences(r['brief']) < 2:
        bad('art %s %s: brief too short' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(CF, 'rehome_CF.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no safe verdict' % r['type'])
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CF building has the same name' % r['type'])
head, grows = tsv(os.path.join(CF, 'gp_names_CF.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CF.tsv: header or count wrong')
existing = set()
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 2 and p[0] == 'greatperson-name':
        existing.add(p[2].lower())
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s is not a great-person unit' % (r['name'], r['unit']))
    if r['name'].lower() in existing:
        bad('gp name %s is in the game already' % r['name'])
hints = json.load(open(os.path.join(CF, 'hints_CF.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cf: %d buildings (%s; %d for space cities), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(space), len(PLAN), len(P)))
sys.exit(1 if P else 0)
