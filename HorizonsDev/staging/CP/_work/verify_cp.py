# -*- coding: ascii -*-
"""Checker for Horizons batch CP (round 8, thread "the Altar"): rules of this batch the general validator cannot know.

    python verify_cp.py        -> prints every problem, then "verify_cp: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cp.py), so it also catches a stale or hand-edited output. Rules: ROUND8_GUIDE 1-4
(quotas, capstone, Envoy hook, space buildings), ROUND7_GUIDE "Your technologies" .. "Art requests", AUTHOR_GUIDE.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CP = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CP))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
SOL_WIDE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
            'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
CAPSTONE = 'BUILDING_HZ_CAPSTONE_ALTAR'
TRADITION = 'PROMOTION_HZ_TRADITION_ALTAR'
ENVOY = 'SPECIALIST_HZ_ENVOY'
GP_UNITS = set('UNIT_SCIENTIST UNIT_MERCHANT UNIT_ARTIST UNIT_DOCTOR UNIT_PROPHET UNIT_GREAT_ENGINEER UNIT_GREAT_GENERAL '
               'UNIT_GREAT_STATESMAN UNIT_GREAT_ADMIRAL UNIT_GREAT_HUNTER UNIT_GREAT_SPY UNIT_GREAT_DETECTIVE'.split())
EFFECT_WHITELIST = ('iTradeRoutes:1', 'iHealth:1', 'iHappiness:1', 'iWorkerSpeedModifier:', 'iFeatureProductionModifier:',
                    'iGlobalTradeModifier:5', 'iGlobalForeignTradeModifier:', 'iTradeMissionModifier:',
                    'DomainExtraMoves:DOMAIN_SEA=1', 'bGoodyTech:1', 'iPower:')
RELIGION_GATES = ('PrereqReligion', 'bNeedStateReligionInCity', 'ReligionType', 'StateReligion', 'PrereqAndCivics',
                  'PrereqOrCivics', 'VictoryPrereq', 'VictoryThresholds')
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


# ------------------------------------------------------------------ the plan
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
ALL = [dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()]
PLAN = dict((d['type'], d) for d in ALL if d['thread'] == 'CP' and d.get('round') == '8')
PLAN_NAMES = dict((d['type'], d['name']) for d in ALL)
if len(PLAN) != 7:
    bad('plan holds %d CP technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))


def tech_name(t):
    return PLAN_NAMES.get(t) or R['techs'].get(t, {}).get('desc')


# ------------------------------------------------------------------ texts
tf = os.path.join(CP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CP_CIV4GameText.xml')
raw = open(tf, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    bad('GameText holds a non-ASCII byte')
TXT = {}
for t in ET.fromstring(raw).iter(GNS + 'TEXT'):
    k = t.find(GNS + 'Tag').text
    if k in TXT:
        bad('text key %s twice' % k)
    TXT[k] = t.find(GNS + 'English').text or ''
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
    if not s or words(s) > 60 or sentences(s) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # neighbours named in the pedia: what it grew out of and what it leads to
    neigh = [x.split(':')[0] for x in row['required_by'].split()] + row['or'].split() + row['and'].split()
    for rt in neigh:
        if rt in PLAN:
            continue                      # a thread neighbour: the other pedia names it
        nm = tech_name(rt)
        if nm and nm not in pedia:
            bad('%s pedia does not name its neighbour %s (%s)' % (t, nm, rt))

# ------------------------------------------------------------------ techs_CP.tsv
head, trows = tsv(os.path.join(CP, 'techs_CP.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CP.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CP.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    fl = r['flavors'].split(';')
    if not 2 <= len(fl) <= 4 or any(not re.match(r'^FLAVOR_[A-Z]+:([1-9]|10)$', f) for f in fl):
        bad('%s flavors malformed: %s' % (r['type'], r['flavors']))
    e = r['effects'].strip()
    if e and (';' in e or not any(e.startswith(w) for w in EFFECT_WHITELIST)):
        bad('%s effect %r is not one whitelisted effect' % (r['type'], e))
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CP, 'Modules', 'Horizons', 'Horizons_CP_CIV4BuildingInfos.xml')
root = ET.parse(bf).getroot()
BLD = {}
for bi in root.iter(NS + 'BuildingInfo'):
    t = bi.find(NS + 'Type').text
    if t in BLD:
        bad('%s defined twice' % t)
    BLD[t] = bi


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
    e = bi.find(NS + 'MapCategoryTypes')
    return [c.text for c in e] if e is not None else []


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
space, envoy_bld, names = [], [], {}
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CP technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    c = cats(bi)
    if c == ['MAPCATEGORY_EARTH']:
        if g(bi, 'iHurryCostModifier') != '100':
            bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    elif c == SOL_WIDE:
        space.append(t)
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if PLAN[tech]['era'] not in ('NANOTECH', 'TRANSHUMAN', 'STELLAR'):
            bad('%s space building on an early technology' % t)
    else:
        bad('%s map categories %s: Earth only or every Sol world' % (t, c))
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if g(bi, 'ArtDefineTag') != 'ART_DEF_' + t:
        bad('%s ArtDefineTag' % t)
    for tag in RELIGION_GATES:
        if bi.find(NS + tag) is not None:
            bad('%s carries %s (no religion, civic or victory gates)' % (t, tag))
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CP' % (t, e.text))
        if e.text and 'PREPAREDNESS' in e.text:
            bad('%s: Preparedness is not this thread\'s hook' % t)
    # Envoy slots: one or two per building
    for sc in bi.iter(NS + 'SpecialistCount'):
        if sc.find(NS + 'SpecialistType').text == ENVOY:
            n = int(sc.find(NS + 'iSpecialistCount').text)
            if not 1 <= n <= 2:
                bad('%s Envoy slots %d (one or two)' % (t, n))
            envoy_bld.append(t)
        elif sc.find(NS + 'SpecialistType').text.startswith('SPECIALIST_HZ_'):
            bad('%s gives a slot of %s (not this thread\'s)' % (t, sc.find(NS + 'SpecialistType').text))
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    nm = TXT.get('TXT_KEY_' + t, '')
    if nm in names:
        bad('%s and %s share the name %r' % (t, names[nm], nm))
    names[nm] = t
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if t in space else 90
    if not lo <= n <= 160:
        bad('%s pedia has %d words (%d-160)' % (t, n, lo))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if sentences(s) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and (g(bi, 'iConquestProb') != '100' or g(bi, 'bNukeImmune') != '1'):
        bad('%s World Wonder needs iConquestProb 100 and bNukeImmune' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if k == 'WW' and g(bi, 'iPrereqPopulation') is None:
        bad('%s World Wonder without a population gate' % t)
    if t != CAPSTONE and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s carries FreePromoTypes (only the capstone does)' % t)

for k, want in (('REG', 9), ('WW', 4), ('NW', 2)):
    if count[k] != want:
        bad('quota: %d %s, the thread asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if len(space) < 2:
    bad('only %d buildings for space cities (the thread ends in the Stellar era: at least two)' % len(space))
if not 2 <= len(set(envoy_bld)) <= 3:
    bad('Envoy slots on %d buildings (two or three)' % len(set(envoy_bld)))

# capstone: guide 4.3 and ROUND7 rule 7
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no capstone %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if g(cap, 'ObsoleteTech') is not None or cap.find(NS + 'ReplacementBuildings') is not None:
        bad('capstone obsoletes or is replaced')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    for b, n in need:
        if b not in BLD or kind(BLD[b]) != 'REG':
            bad('capstone requires %s, not an ordinary building of the thread' % b)
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    if any(b in BLD and ORDER.index(g(BLD[b], 'PrereqTech')) > ORDER.index(g(cap, 'PrereqTech')) for b, n in need):
        bad('capstone requires a building of a later technology')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread')
    promos = [p.text for p in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone FreePromoTypes %s, expected exactly %s' % (promos, TRADITION))
    if cap.find(NS + 'FreePromotionCondition') is not None or cap.find(NS + 'bApplyFreePromotionOnMove') is not None:
        bad('capstone: no condition and no bApplyFreePromotionOnMove (guide 4.3)')
    kids = [c.tag.replace(NS, '') for c in cap]
    if 'FreePromoTypes' in kids and kids[kids.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
        bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
    if cats(cap) != ['MAPCATEGORY_EARTH']:
        bad('capstone must be an Earth building')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CP, 'art_CP.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CP.tsv header wrong')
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
    if words(r['brief']) < 15:
        bad('art brief of %s %s is too short' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(CP, 'rehome_CP.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CP.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why']:
        bad('rehome %s: no verdict, or forbidden' % r['type'])
head, grows = tsv(os.path.join(CP, 'gp_names_CP.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CP.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('great person %s: unit %s not allowed' % (r['name'], r['unit']))
hints = json.load(open(os.path.join(CP, 'hints_CP.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cp: %d buildings (%s; %d for space cities, Envoy slots on %d), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(space), len(set(envoy_bld)), len(PLAN), len(P)))
sys.exit(1 if P else 0)
