# -*- coding: ascii -*-
"""Checker for Horizons batch CS (round 8 "Crescendo", thread "the Stage"): rules the general validator cannot know.

    python verify_cs.py        -> prints every problem, then "verify_cs: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cs.py), so it also catches a stale or hand-edited output. Model: verify_tk.py.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CS))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
P = []

QUOTA = {'REG': 9, 'WW': 4, 'NW': 2}     # guide 4.1: round(1.3 x 6) = 8 ordinary; 9 by decision (notes_CS.md)
CAPSTONE = 'BUILDING_HZ_CAPSTONE_STAGE'
TRADITION = 'PROMOTION_HZ_TRADITION_STAGE'
ATHLETE = 'SPECIALIST_HZ_ATHLETE'
GP_UNITS = {'UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE'}
EFFECT_WHITELIST = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|'
                              r'iFeatureProductionModifier:(1\d|2[0-5])|iGlobalTradeModifier:5|'
                              r'iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:(1\d|2[0-5])|bGoodyTech:1)$')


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
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()) if d['thread'] == 'CS')
if len(PLAN) != 6:
    bad('plan holds %d CS technologies, expected 6' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))

# ------------------------------------------------------------------ texts
tf = os.path.join(CS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CS_CIV4GameText.xml')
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
    if v != v.strip() or '  ' in v:
        bad('%s has stray spaces' % k)

for t, row in PLAN.items():
    b = 'TXT_KEY_' + t
    if TXT.get(b) != row['name']:
        bad('%s name %r != plan %r' % (t, TXT.get(b), row['name']))
    ped = TXT.get(b + '_PEDIA', '')
    n = words(ped)
    if not 120 <= n <= 200:
        bad('%s pedia has %d words (120-200)' % (t, n))
    q = TXT.get(b + '_QUOTE', '')
    if not (q.startswith('"') and '" - ' in q and len(q) <= 220 and '(' not in q):
        bad('%s quote malformed or longer than 220 characters (%d)' % (t, len(q)))
    s = TXT.get(b + '_STRATEGY', '')
    if not s or words(s) > 60 or len(re.findall(r'[.!?](\s|$)', s)) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # the pedia names the live technologies it grows out of and leads to
    needs = [x.split(':')[0] for x in row['required_by'].split()] + row['or'].split() + row['and'].split()
    for rt in needs:
        if rt.startswith('TECH_HZ_'):
            continue
        nm = R['techs'].get(rt, {}).get('desc')
        if rt in [x.split(':')[0] for x in row['required_by'].split()] and nm and nm not in ped:
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CS.tsv
head, trows = tsv(os.path.join(CS, 'techs_CS.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CS.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CS.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    if r['effects'].strip() and not EFFECT_WHITELIST.match(r['effects'].strip()):
        bad('%s effect %r is not on the whitelist' % (r['type'], r['effects']))
    if r['effects'].strip() == 'bGoodyTech:1' and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech after the Classical era' % r['type'])
    fl = dict((k, int(v)) for k, v in (x.split(':') for x in r['flavors'].split(';')))
    if not 2 <= len(fl) <= 4 or any(not 1 <= v <= 10 for v in fl.values()):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if fl.get('FLAVOR_MILITARY', 0) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CS, 'Modules', 'Horizons', 'Horizons_CS_CIV4BuildingInfos.xml')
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


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
athletes = {}
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CS technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    if g(bi, 'iHurryCostModifier') != '100':
        bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    if [c.text for c in bi.find(NS + 'MapCategoryTypes')] != ['MAPCATEGORY_EARTH']:
        bad('%s must be an Earth building' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if g(bi, 'ObsoleteTech') is not None:
        bad('%s obsoletes; the Stage keeps all its buildings (capstone rule and notes)' % t)
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CS' % (t, e.text))
        if e.text and e.text.startswith('TECH_HZ_') and e.text not in PLAN:
            bad('%s names %s, which is not a CS technology' % (t, e.text))
    for sc in bi.iter(NS + 'SpecialistCount'):
        if sc.find(NS + 'SpecialistType').text == ATHLETE:
            athletes[t] = int(sc.find(NS + 'iSpecialistCount').text)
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
    if k == 'WW':
        if g(bi, 'iConquestProb') != '100':
            bad('%s World Wonder needs iConquestProb 100' % t)
        # reviewer 2026-11-15: the one-time population gate (ConstructCondition Greater ATTRIBUTE_POPULATION) counts too
        popgate = g(bi, 'iPrereqPopulation') is not None or (
            bi.find(NS + 'ConstructCondition') is not None and 'ATTRIBUTE_POPULATION' in ET.tostring(
                bi.find(NS + 'ConstructCondition')).decode('ascii', 'replace'))
        if not popgate or g(bi, 'PrereqInCityBuildings') is None and \
                bi.find(NS + 'PrereqInCityBuildings') is None:
            bad('%s World Wonder needs a population and an in-city building gate' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    # FreePromoTypes: only on the capstone, immediately before MapCategoryTypes
    tags = [c.tag[len(NS):] for c in bi]
    if 'FreePromoTypes' in tags:
        if t != CAPSTONE:
            bad('%s carries FreePromoTypes; only the capstone does' % t)
        if tags.index('MapCategoryTypes') != tags.index('FreePromoTypes') + 1:
            bad('%s FreePromoTypes is not immediately before MapCategoryTypes' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, the batch decision is %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)

# Athlete hook (guide section 3 item 3): one or two slots on two or three fitting buildings
if not 2 <= len(athletes) <= 3 or any(not 1 <= n <= 2 for n in athletes.values()):
    bad('Athlete slots: %s (want 1-2 slots on 2-3 buildings)' % athletes)

# capstone: the fixed Type, a National Wonder on a middle or later technology, needs 2-3 own ordinary buildings (one
# never obsolete), strengthens exactly those, never obsoletes, carries exactly the tradition promotion
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no capstone %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if any(b not in BLD or kind(BLD[b]) != 'REG' for b, n in need):
        bad('capstone requires something that is not an ordinary CS building')
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread')
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone promotions %s, want exactly %s' % (promos, TRADITION))
    if cap.find(NS + 'FreePromoTypes') is not None and cap.find(NS + 'FreePromoTypes').find(NS + 'FreePromoType').find(
            NS + 'FreePromotionCondition') is not None:
        bad('capstone: no FreePromotionCondition (NT capstone_tag_NT.md)')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CS, 'art_CS.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CS.tsv header wrong')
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
if len(arows) != len(PLAN) + len(BLD) + count['WW'] + count['NW']:
    bad('art: %d rows, expected %d' % (len(arows), len(PLAN) + len(BLD) + count['WW'] + count['NW']))
head, rrows = tsv(os.path.join(CS, 'rehome_CS.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or risky / forbidden' % r['type'])
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if nm and any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CS building has the same name' % r['type'])
head, grows = tsv(os.path.join(CS, 'gp_names_CS.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CS.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('great person %s: unit %s not allowed' % (r['name'], r['unit']))
hints = json.load(open(os.path.join(CS, 'hints_CS.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cs: %d buildings (%s), %d technologies, Athlete slots %s, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN),
    ', '.join('%s %d' % (k[12:], v) for k, v in sorted(athletes.items())), len(P)))
sys.exit(1 if P else 0)
