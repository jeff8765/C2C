# -*- coding: ascii -*-
"""Checker for Horizons batch CO (round 8, thread "the Home"): rules of this batch the general validator cannot know.

    python verify_co.py        -> prints every problem, then "verify_co: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_co.py), so it also catches a stale or hand-edited output.
Rules: ROUND8_GUIDE 1.3, 2, 3, 4.1-4.5, 14, 15; ROUND7_GUIDE "Your technologies" .. "Small things";
staging\\YP\\preparedness_block.md; staging\\NT\\capstone_tag_NT.md.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CO))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_HOME'
TRADITION = 'PROMOTION_HZ_TRADITION_HOME'
PREP = 'PROPERTY_HZ_PREPAREDNESS'
EARTH = ['MAPCATEGORY_EARTH']
SPACE_SETS = (['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN'], ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'])
EFFECT_WHITELIST = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|'
                              r'iFeatureProductionModifier:(1[0-9]|2[0-5])|iGlobalTradeModifier:5|'
                              r'iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:(1[0-9]|2[0-5])|'
                              r'DomainExtraMoves:DOMAIN_SEA=1|bGoodyTech:1)$')
GP_UNITS = set('UNIT_SCIENTIST UNIT_MERCHANT UNIT_ARTIST UNIT_DOCTOR UNIT_PROPHET UNIT_GREAT_ENGINEER '
               'UNIT_GREAT_GENERAL UNIT_GREAT_STATESMAN UNIT_GREAT_ADMIRAL UNIT_GREAT_HUNTER UNIT_GREAT_SPY '
               'UNIT_GREAT_DETECTIVE'.split())
P = []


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
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()) if d['thread'] == 'CO')
if len(PLAN) != 7:
    bad('plan holds %d CO technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
ERA = dict((t, PLAN[t]['era']) for t in PLAN)

# ------------------------------------------------------------------ texts
tf = os.path.join(CO, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CO_CIV4GameText.xml')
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
    if '  ' in v:
        bad('%s holds a double space' % k)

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
    if not s or words(s) > 60 or len(re.findall(r'[.!?](\s|$)', s)) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # neighbours named in the pedia: every live technology that now requires this one
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        if rt.startswith('TECH_HZ_'):
            continue
        nm = R['techs'].get(rt, {}).get('desc')
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CO.tsv
head, trows = tsv(os.path.join(CO, 'techs_CO.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CO.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CO.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    if r['effects'].strip() and not EFFECT_WHITELIST.match(r['effects'].strip()):
        bad('%s effect %r is not on the whitelist' % (r['type'], r['effects']))
    if r['effects'].strip().startswith('bGoodyTech') and ERA[r['type']] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    fl = dict(x.split(':') for x in r['flavors'].split(';') if x)
    if not 2 <= len(fl) <= 4 or any(not 1 <= int(v) <= 10 for v in fl.values()):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if int(fl.get('FLAVOR_MILITARY', 0)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CO, 'Modules', 'Horizons', 'Horizons_CO_CIV4BuildingInfos.xml')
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
prep = {}
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CO technology' % (t, tech))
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
    elif c in SPACE_SETS:
        space.append(t)
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s iHurryCostModifier must be 10000 (space)' % t)
        if k == 'REG' and g(bi, 'iConquestProb') != '66':
            bad('%s space ordinary building needs iConquestProb 66' % t)
        if ERA[tech] not in ('NANOTECH', 'TRANSHUMAN', 'GALACTIC', 'STELLAR'):
            bad('%s space building on an early technology' % t)
    else:
        bad('%s map categories %s: Earth only, Moon + Mars, or cislunar + solar system' % (t, c))
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if g(bi, 'ObsoleteTech'):
        bad('%s has an ObsoleteTech (the thread keeps its buildings)' % t)
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CO' % (t, e.text))
    # property manipulators: one block, Preparedness sources 2 / 5 / 10, no object type on a building
    pms = bi.findall(NS + 'PropertyManipulators')
    if len(pms) > 1:
        bad('%s has more than one PropertyManipulators block' % t)
    for src in bi.iter(NS + 'PropertySource'):
        if src.find(NS + 'PropertyType').text == PREP:
            a = int(src.find(NS + 'iAmountPerTurn').text)
            prep[t] = a
            if a not in (2, 5, 10):
                bad('%s Preparedness %d (only 2, 5 or 10)' % (t, a))
            if src.find(NS + 'GameObjectType') is not None or src.find(NS + 'RelationType') is not None:
                bad('%s Preparedness source must not name an object type or relation' % t)
            if src.find(NS + 'PropertySourceType').text != 'PROPERTYSOURCE_CONSTANT':
                bad('%s Preparedness source must be constant' % t)
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    if not 90 <= n <= 160:
        bad('%s pedia has %d words (90-160)' % (t, n))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if len(re.findall(r'[.!?](\s|$)', s)) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and g(bi, 'iConquestProb') != '100':
        bad('%s World Wonder needs iConquestProb 100' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if k != 'NW' and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s carries a free promotion; only the capstone does' % t)

# quotas (guide 4.1: T = 7 -> ordinary round(1.3 T) = 9, at least one per technology; WW round(0.6 T) = 4; NW 1-2)
if count['REG'] < 9:
    bad('quota: %d ordinary buildings, at least 9' % count['REG'])
if count['WW'] != 4:
    bad('quota: %d World Wonders, the thread asks for 4' % count['WW'])
if not 1 <= count['NW'] <= 2:
    bad('quota: %d National Wonders, 1 or 2' % count['NW'])
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if len(space) < 2:
    bad('a thread ending in Nanotech needs at least two buildings for space cities (guide 4.4)')

# Preparedness (guide 3.4, preparedness_block.md): at least four sources, at most two large, one late source in space
if len(prep) < 4:
    bad('Preparedness: %d sources, at least four' % len(prep))
if sum(1 for a in prep.values() if a == 10) > 2:
    bad('Preparedness: more than two large sources')
if not any(t in space for t in prep):
    bad('Preparedness: no source with space map categories')

# capstone (guide 4.3 + ROUND7 rule 7)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('capstone %s missing' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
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
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread')
    if g(cap, 'bNeverCapture') != '1' or g(cap, 'ObsoleteTech'):
        bad('capstone needs bNeverCapture and no ObsoleteTech')
    kids = [c.tag[len(NS):] for c in cap]
    if 'FreePromoTypes' in kids:
        promos = [p.text for p in cap.iter(NS + 'PromotionType')]
        if promos != [TRADITION]:
            bad('capstone free promotions %s, expected exactly %s' % (promos, TRADITION))
        if kids.index('MapCategoryTypes') != kids.index('FreePromoTypes') + 1:
            bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
        if cap.find('.//' + NS + 'FreePromotionCondition') is not None or g(cap, 'bApplyFreePromotionOnMove'):
            bad('capstone: no FreePromotionCondition, no bApplyFreePromotionOnMove')
    else:
        print('note: capstone carries no tradition (USE_TRADITION off)')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CO, 'art_CO.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CO.tsv header wrong')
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
    if len(r['brief'].split('.')) < 3:
        bad('art %s %s: brief shorter than two sentences' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(CO, 'rehome_CO.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CO.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or not safe' % r['type'])
    live = R['buildings'].get(r['type'], {})
    if not live.get('live') or live.get('tech') != r['old_tech']:
        bad('rehome %s: not a live building on %s' % (r['type'], r['old_tech']))
    nm = live.get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CO building has the same name' % r['type'])
head, grows = tsv(os.path.join(CO, 'gp_names_CO.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CO.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s not allowed' % (r['name'], r['unit']))
    if not re.search(r'\d{4}-\d{4}', r['note']):
        bad('gp name %s: life dates missing (nobody living)' % r['name'])
hints = json.load(open(os.path.join(CO, 'hints_CO.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_co: %d buildings (%s; %d for space; %d Preparedness sources %s), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(space), len(prep),
    sorted(prep.values()), len(PLAN), len(P)))
sys.exit(1 if P else 0)
