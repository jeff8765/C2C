# -*- coding: ascii -*-
"""Checker for Horizons batch CI (round 8, thread "the Inn"): rules of this batch the general validator cannot know.

    python verify_ci.py        -> prints every problem, then "verify_ci: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_ci.py), so it also catches a stale or hand-edited output.
Rules: ROUND8_GUIDE 3 (hooks), 4 (threads), 14 (art); ROUND7_GUIDE "Your technologies" .. "Small things".
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CI = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CI))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_INN'
TRADITION = 'PROMOTION_HZ_TRADITION_INN'
ATHLETE = 'SPECIALIST_HZ_ATHLETE'
QUOTA = {'REG': 9, 'WW': 4, 'NW': 2}           # T = 7: round(1.3 T) = 9, round(0.6 T) = 4; capstone + 1 institution
EFFECT_WHITELIST = ('iTradeRoutes:1', 'iHealth:1', 'iHappiness:1', 'iWorkerSpeedModifier:', 'iFeatureProductionModifier:',
                    'iGlobalTradeModifier:5', 'iGlobalForeignTradeModifier:', 'iTradeMissionModifier:', 'bGoodyTech:1')
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE')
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
ALLPLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()))
PLAN = dict((t, d) for t, d in ALLPLAN.items() if d['thread'] == 'CI' and d.get('round') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CI technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))


def tech_name(t):
    if t in ALLPLAN:
        return ALLPLAN[t]['name']
    return R['techs'].get(t, {}).get('desc')


# ------------------------------------------------------------------ texts
tf = os.path.join(CI, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CI_CIV4GameText.xml')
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
    pedia = TXT.get(b + '_PEDIA', '')
    if TXT.get(b) != row['name']:
        bad('%s name %r != plan %r' % (t, TXT.get(b), row['name']))
    n = words(pedia)
    if not 120 <= n <= 200:
        bad('%s pedia has %d words (120-200)' % (t, n))
    q = TXT.get(b + '_QUOTE', '')
    if not (q.startswith('"') and '" - ' in q and len(q) <= 220 and '(' not in q):
        bad('%s quote malformed or longer than 220 characters (%d)' % (t, len(q)))
    s = TXT.get(b + '_STRATEGY', '')
    if not s or words(s) > 60 or len(re.findall(r'[.!?](\s|$)', s)) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # neighbours named in the pedia: every live technology that now requires this one, and what it grew out of
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        if rt.startswith('TECH_HZ_'):
            continue
        nm = tech_name(rt)
        if nm and nm not in pedia:
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))
    for pre in (row['or'] + ' ' + row['and']).split():
        nm = tech_name(pre)
        if nm and nm not in pedia:
            bad('%s pedia does not mention the technology it grew out of, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CI.tsv
head, trows = tsv(os.path.join(CI, 'techs_CI.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CI.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CI.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    e = r['effects'].strip()
    if e and (';' in e or not any(e.startswith(w) for w in EFFECT_WHITELIST)):
        bad('%s effect %r is not one whitelisted effect' % (r['type'], e))
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    fl = r['flavors'].split(';')
    if not 2 <= len(fl) <= 4 or any(not 1 <= int(f.split(':')[1]) <= 10 for f in fl):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CI, 'Modules', 'Horizons', 'Horizons_CI_CIV4BuildingInfos.xml')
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


def tourism(bi):
    tot = 0
    for ps in bi.iter(NS + 'PropertySource'):
        if ps.find(NS + 'PropertyType').text == 'PROPERTY_TOURISM':
            tot += int(ps.find(NS + 'iAmountPerTurn').text)
    return tot


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
athlete = {}
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CI technology' % (t, tech))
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
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CI' % (t, e.text))
        if e.text in ('SPECIALIST_HZ_ENVOY', 'SPECIALIST_HZ_WARDEN', 'PROPERTY_HZ_PREPAREDNESS'):
            bad('%s uses %s, which belongs to other threads' % (t, e.text))
    for sc in bi.iter(NS + 'SpecialistCount'):
        if sc.find(NS + 'SpecialistType').text == ATHLETE:
            athlete[t] = int(sc.find(NS + 'iSpecialistCount').text)
    tour = tourism(bi)
    lo, hi = (0, 3) if k == 'REG' else (2, 10)
    if not lo <= tour <= hi:
        bad('%s tourism %d outside %d-%d for its class' % (t, tour, lo, hi))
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
    if k != 'REG' and g(bi, 'GreatPeopleUnitType') is None:
        bad('%s wonder without great-people points' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, the thread asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)

# Athlete slots (ROUND8_GUIDE 3 item 3): one or two slots on two or three fitting buildings
if not 2 <= len(athlete) <= 3 or any(not 1 <= v <= 2 for v in athlete.values()):
    bad('Athlete slots must be 1-2 on two or three buildings: %s' % athlete)

# capstone (ROUND8_GUIDE 4.3, ROUND7_GUIDE rule 7)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('capstone %s missing' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone must never obsolete')
    if cap.find(NS + 'ReplacementBuildings') is not None:
        bad('capstone must have no replacement')
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone must carry exactly %s (found %s)' % (TRADITION, promos))
    tags = [c.tag[len(NS):] for c in cap]
    if 'FreePromoTypes' in tags and tags[tags.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
        bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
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
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CI, 'art_CI.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CI.tsv header wrong')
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
head, rrows = tsv(os.path.join(CI, 'rehome_CI.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or forbidden / risky' % r['type'])
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CI building has the same name' % r['type'])
head, grows = tsv(os.path.join(CI, 'gp_names_CI.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CI.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('great person %s: unit %s not allowed' % (r['name'], r['unit']))
hints = json.load(open(os.path.join(CI, 'hints_CI.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_ci: %d buildings (%s), %d technologies, Athlete slots %s, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN),
    ', '.join('%s=%d' % (k[12:], v) for k, v in sorted(athlete.items())), len(P)))
sys.exit(1 if P else 0)
