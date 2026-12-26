# -*- coding: ascii -*-
"""Checker for Horizons batch CD (round 8, thread "the Seal"): rules of this batch the general validator cannot know.

    python verify_cd.py        -> prints every problem, then "verify_cd: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cd.py), so it also catches a stale or hand-edited output. Pattern: verify_tk.py.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CD = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CD))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
EARTH = ['MAPCATEGORY_EARTH']
SOL_WIDE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
CAPSTONE = 'BUILDING_HZ_CAPSTONE_SEAL'
TRADITION = 'PROMOTION_HZ_TRADITION_SEAL'
ENVOY = 'SPECIALIST_HZ_ENVOY'
NEW_SPECIALISTS = ('SPECIALIST_HZ_ENVOY', 'SPECIALIST_HZ_ATHLETE', 'SPECIALIST_HZ_WARDEN')
QUOTA = {'REG': 10, 'WW': 5, 'NW': 1}          # guide 4.1 for T = 8: round(1.3 T), round(0.6 T), the capstone
P = []
INFO = []


def bad(msg):
    P.append(msg)


def tsv(path):
    lines = io.open(path, encoding='ascii').read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def words(s):
    return len(s.split())


# ------------------------------------------------------------------ the plan
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip())
            if d['thread'] == 'CD' and d.get('round') == '8')
if len(PLAN) != 8:
    bad('plan holds %d CD technologies, expected 8' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))

# ------------------------------------------------------------------ texts
tf = os.path.join(CD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CD_CIV4GameText.xml')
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
    pedia = TXT.get(b + '_PEDIA', '')
    n = words(pedia)
    if not 120 <= n <= 200:
        bad('%s pedia has %d words (120-200)' % (t, n))
    q = TXT.get(b + '_QUOTE', '')
    if not (q.startswith('"') and '" - ' in q and len(q) <= 220 and '(' not in q):
        bad('%s quote malformed or longer than 220 characters (%d)' % (t, len(q)))
    s = TXT.get(b + '_STRATEGY', '')
    if not s or words(s) > 60 or len(re.findall(r'[.!?](\s|$)', s)) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # the technologies it leads to (live ones) are named; the prerequisites are NOT (DECISIONS_R8 rule 6: the plan's
    # arrow sources may still move, so no text may depend on them)
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        nm = R['techs'].get(rt, {}).get('desc')
        if rt.startswith('TECH_HZ_'):
            continue
        if nm and nm not in pedia:
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))
    for pre in (row['or'] + ' ' + row['and']).split():
        nm = R['techs'].get(pre, {}).get('desc')
        # a proper name that merely contains the word (the International Telegraph Union) is history, not the arrow
        if nm and re.search(r'\b%s\b(?! [A-Z])' % re.escape(nm), pedia):
            bad('%s pedia names its prerequisite %s (the arrow may move: rule 6)' % (t, nm))

# ------------------------------------------------------------------ techs_CD.tsv
head, trows = tsv(os.path.join(CD, 'techs_CD.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CD.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CD.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
WHITELIST = ('iTradeRoutes', 'iHealth', 'iHappiness', 'iWorkerSpeedModifier', 'iFeatureProductionModifier',
             'iGlobalTradeModifier', 'iGlobalForeignTradeModifier', 'iTradeMissionModifier', 'bGoodyTech', 'iPower')
for r in trows:
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if r['effects'] and r['effects'].split(':')[0] not in WHITELIST:
        bad('%s effect %s is not on the whitelist' % (r['type'], r['effects']))
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CD, 'Modules', 'Horizons', 'Horizons_CD_CIV4BuildingInfos.xml')
root = ET.parse(bf).getroot()
BLD = {}
for bi in root.iter(NS + 'BuildingInfo'):
    BLD[bi.find(NS + 'Type').text] = bi
FIXED = set([CAPSTONE, 'BUILDING_HZ_SOL_ASSEMBLY'])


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
space = 0
envoy_buildings = []
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CD technology' % (t, tech))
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
    elif c == SOL_WIDE:
        space += 1
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s iHurryCostModifier must be 10000 (space)' % t)
        if PLAN[tech]['era'] not in ('NANOTECH', 'TRANSHUMAN', 'STELLAR'):
            bad('%s is a space building on a technology before Nanotech' % t)
    else:
        bad('%s map categories %s: neither Earth nor all of Sol' % (t, c))
    if g(bi, 'VictoryPrereq') is not None or bi.find(NS + 'VictoryThresholds') is not None:
        bad('%s carries a victory tag (no VictoryPrereq / thresholds on thread buildings)' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    # references to other new buildings: own batch or the fixed Types of guide 1.3 / 5.2 only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD and e.text not in FIXED:
            bad('%s names %s, which is not a building of batch CD' % (t, e.text))
    # new specialists: only the Envoy (the Seal's specialist), one or two slots
    for sc in bi.iter(NS + 'SpecialistCount'):
        st = sc.find(NS + 'SpecialistType').text
        n = int(sc.find(NS + 'iSpecialistCount').text)
        if st in NEW_SPECIALISTS and st != ENVOY:
            bad('%s gives slots of %s, which is not the Seal\'s specialist' % (t, st))
        if st == ENVOY:
            envoy_buildings.append(t)
            if not 1 <= n <= 2:
                bad('%s gives %d Envoy slots (one or two)' % (t, n))
    if bi.find(NS + 'PropertyManipulators') is not None:
        for pt in bi.iter(NS + 'PropertyType'):
            if pt.text == 'PROPERTY_HZ_PREPAREDNESS':
                bad('%s is a Preparedness source; the Seal is not one of the five Preparedness threads' % t)
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if c == SOL_WIDE else 90                 # extrapolated space buildings: ROUND3_GUIDE 60-110
    if not lo <= n <= 160:
        bad('%s pedia has %d words (%d-160)' % (t, n, lo))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if len(re.findall(r'[.!?](\s|$)', s)) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and g(bi, 'iConquestProb') != '100':
        bad('%s World Wonder needs iConquestProb 100' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, the guide asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if space < 2:
    bad('only %d buildings for space cities; a thread ending in Nanotech or later needs at least two' % space)
if not 2 <= len(set(envoy_buildings)) <= 3:
    bad('Envoy slots on %d buildings (two or three)' % len(set(envoy_buildings)))

# ------------------------------------------------------------------ the capstone (guide 4.3 and 3 item 1)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('the capstone %s is missing' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('the capstone must be a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('the capstone must never obsolete')
    if cap.find(NS + 'ReplacementBuildings') is not None:
        bad('the capstone must have no replacement')
    kids = [e.tag[len(NS):] for e in cap]
    fp = cap.find(NS + 'FreePromoTypes')
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if fp is None or promos != [TRADITION]:
        bad('the capstone must carry exactly %s' % TRADITION)
    elif kids.index('FreePromoTypes') + 1 != kids.index('MapCategoryTypes'):
        bad('FreePromoTypes must stand immediately before MapCategoryTypes')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if not all(b in BLD and kind(BLD[b]) == 'REG' for b, n in need):
        bad('capstone requires a building that is not an ordinary building of the thread')
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    tech = g(cap, 'PrereqTech')
    if tech in ORDER:
        i = ORDER.index(tech)
        if i < 2:
            bad('capstone sits on an early technology of the thread (%s)' % tech)
        # the Concord's first station needs the capstone at Commons Governance: the capstone must come no later
        if i > ORDER.index('TECH_HZ_COMMONS_GOVERNANCE'):
            bad('capstone sits later than Commons Governance, the Concord station\'s technology')
        # and every building it requires must be available by its technology
        for b, n in need:
            bt = g(BLD[b], 'PrereqTech') if b in BLD else None
            if bt in ORDER and ORDER.index(bt) > i:
                bad('capstone requires %s, which arrives later (%s)' % (b, bt))

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CD, 'art_CD.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CD.tsv header wrong')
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
    if len(r['brief'].split()) < 15:
        bad('art brief for %s %s is too short' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(CD, 'rehome_CD.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or not safe' % r['type'])
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CD building has the same name' % r['type'])
head, grows = tsv(os.path.join(CD, 'gp_names_CD.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CD.tsv: header or count wrong')
hints = json.load(open(os.path.join(CD, 'hints_CD.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cd: %d buildings (%s; %d for space cities; Envoy slots on %d), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), space, len(set(envoy_buildings)), len(PLAN),
    len(P)))
sys.exit(1 if P else 0)
