# -*- coding: ascii -*-
"""Checker for Horizons batch CA (round 8, thread "the Arena"): rules of this batch the general validator cannot know.

    python verify_ca.py        -> prints every problem, then "verify_ca: ... N problems"; exit code 1 if any

Reads the GENERATED files (not gen_ca.py), so it also catches a stale or hand-edited output.
Rules: ROUND8_GUIDE sections 1.3, 1.4, 2, 3, 4 and ROUND7_GUIDE "Your technologies" .. "Art requests" (pattern of
staging\\TK\\_work\\verify_tk.py, extended for round 8: capstone tradition block and its place, Athlete slots,
space buildings, re-homes without a tool verdict).
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CA))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_ARENA'
TRADITION = 'PROMOTION_HZ_TRADITION_ARENA'
ATHLETE = 'SPECIALIST_HZ_ATHLETE'
OTHER_NEW_SPECIALISTS = ('SPECIALIST_HZ_ENVOY', 'SPECIALIST_HZ_WARDEN')
EARTH = ['MAPCATEGORY_EARTH']
SPACE_CATS = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
              'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM'}
QUOTA = {'REG': 9, 'WW': 4, 'NW': 2}          # T = 7: round(1.3 T), round(0.6 T), capstone + the Jockey Club
EFFECT_WHITELIST = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|'
                              r'iFeatureProductionModifier:(1\d|2[0-5])|iGlobalTradeModifier:5|'
                              r'iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:(1\d|2[0-5])|'
                              r'bGoodyTech:1|iPower:\d+)$')
GP_UNITS = {'UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE'}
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


def norm(s):
    s = re.sub(r'[^a-z0-9 ]', '', s.lower()).strip()
    return s[4:] if s.startswith('the ') else s


# ------------------------------------------------------------------ the plan (round 8, thread CA)
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip())
            if d['thread'] == 'CA' and d.get('round') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CA technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))

# ------------------------------------------------------------------ names already in the game (all kinds)
EXIST = {}
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = ln.split('\t')
    if len(c) > 2:
        EXIST.setdefault(norm(c[2]), []).append((c[0], c[1]))

# ------------------------------------------------------------------ texts
tf = os.path.join(CA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CA_CIV4GameText.xml')
raw = open(tf, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    bad('GameText holds a non-ASCII byte')
TXT = {}
for t in ET.fromstring(raw).iter(GNS + 'TEXT'):
    k = t.find(GNS + 'Tag').text
    if k in TXT:
        bad('text key %s defined twice' % k)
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
    if not s or words(s) > 60 or sentences(s) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # neighbours named in the pedia: every live technology that now requires this one, and its live prerequisites
    pedia = TXT.get(b + '_PEDIA', '')
    for col in ('required_by', 'or', 'and'):
        for req in row[col].split():
            rt = req.split(':')[0]
            if rt.startswith('TECH_HZ_'):
                nm = None
                for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()):
                    if d['type'] == rt:
                        nm = d['name']
            else:
                nm = R['techs'].get(rt, {}).get('desc')
            if nm and nm not in pedia:
                bad('%s pedia does not name its neighbour %s (%s)' % (t, nm, col))

# ------------------------------------------------------------------ techs_CA.tsv
head, trows = tsv(os.path.join(CA, 'techs_CA.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CA.tsv header wrong')
if [r['type'] for r in trows] != ORDER:
    bad('techs_CA.tsv rows do not match the plan (or are not in column order)')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    fl = r['flavors'].split(';')
    if not 2 <= len(fl) <= 4 or not all(re.match(r'^FLAVOR_(SCIENCE|GOLD|GROWTH|CULTURE|PRODUCTION|RELIGION|MILITARY|'
                                                  r'ESPIONAGE):([1-9]|10)$', f) for f in fl):
        bad('%s flavours malformed: %s' % (r['type'], r['flavors']))
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if r['effects'].strip() and not EFFECT_WHITELIST.match(r['effects'].strip()):
        bad('%s effect %s is not on the whitelist' % (r['type'], r['effects']))
    if r['effects'].strip() == 'bGoodyTech:1' and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    if r['advisor'] not in ('ADVISOR_ECONOMY', 'ADVISOR_SCIENCE', 'ADVISOR_MILITARY', 'ADVISOR_CULTURE',
                            'ADVISOR_RELIGION', 'ADVISOR_GROWTH'):
        bad('%s advisor %s' % (r['type'], r['advisor']))
    if len(r['quote_source']) < 20:
        bad('%s quote source missing' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CA, 'Modules', 'Horizons', 'Horizons_CA_CIV4BuildingInfos.xml')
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
    e = bi.find(NS + 'MapCategoryTypes')
    return [c.text for c in e] if e is not None else []


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
athlete = {}
space = []
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CA technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    cs = cats(bi)
    if cs == EARTH:
        if g(bi, 'iHurryCostModifier') != '100':
            bad('%s Earth building needs iHurryCostModifier 100' % t)
    elif cs and set(cs) <= SPACE_CATS:
        space.append(t)
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if k == 'REG' and g(bi, 'iConquestProb') != '66':
            bad('%s space building: iConquestProb 66' % t)
        if PLAN[tech]['era'] not in ('NANOTECH', 'TRANSHUMAN', 'STELLAR'):
            bad('%s space building on a technology before the Nanotech era' % t)
    else:
        bad('%s map categories must be Earth only or space only: %s' % (t, cs))
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    for tag in ('VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds', 'Help'):
        if bi.find(NS + tag) is not None:
            bad('%s carries %s' % (t, tag))
    if bi.find(NS + 'PropertyManipulators') is not None and 'PROPERTY_HZ_PREPAREDNESS' in ET.tostring(bi, 'unicode'):
        bad('%s is a Preparedness source; the Arena is not one of the five threads' % t)
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CA' % (t, e.text))
    # new specialists: only the Athlete, as slots of 1 or 2
    for sc in bi.iter(NS + 'SpecialistCount'):
        st = sc.find(NS + 'SpecialistType').text
        n = int(sc.find(NS + 'iSpecialistCount').text)
        if st in OTHER_NEW_SPECIALISTS:
            bad('%s gives slots of %s (not the Arena\'s specialist)' % (t, st))
        if st == ATHLETE:
            athlete[t] = n
            if n not in (1, 2):
                bad('%s Athlete slots %d (one or two)' % (t, n))
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    nm = TXT.get('TXT_KEY_' + t, '')
    for kd, ty in EXIST.get(norm(nm), []):
        if ty != t:
            bad('%s display name %r is taken by %s %s' % (t, nm, kd, ty))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    if not 90 <= n <= 160:
        bad('%s pedia has %d words (90-160)' % (t, n))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if sentences(s) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and g(bi, 'iConquestProb') != '100':
        bad('%s World Wonder needs iConquestProb 100' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if k == 'REG' and g(bi, 'ObsoleteTech') and g(bi, 'ObsoleteTech') in PLAN and \
            ORDER.index(g(bi, 'ObsoleteTech')) <= ORDER.index(tech):
        bad('%s obsoletes no later than it arrives' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, the thread asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if not 2 <= len(athlete) <= 3:
    bad('Athlete slots on %d buildings (two or three): %s' % (len(athlete), sorted(athlete)))
if len(space) < 2:
    bad('a thread ending in the Nanotech era needs at least two buildings for space cities (%d)' % len(space))

# capstone: fixed Type, NW, no obsolete, own ordinary buildings (one never obsolete), strengthens exactly those,
# tradition block immediately before MapCategoryTypes, technology in the middle or later part of the thread
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no capstone %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone has an ObsoleteTech')
    for tag in ('ReplacementBuildings', 'ObsoletesToBuilding'):
        if cap.find(NS + tag) is not None:
            bad('capstone has %s' % tag)
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if not all(b in BLD and kind(BLD[b]) == 'REG' for b, n in need):
        bad('capstone requires something that is not an ordinary building of the thread')
    if not any(b in BLD and kind(BLD[b]) == 'REG' and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread')
    for b, n in need:
        if b in BLD and ORDER.index(g(BLD[b], 'PrereqTech')) > ORDER.index(g(cap, 'PrereqTech')):
            bad('capstone requires %s, which arrives later than the capstone' % b)
    promos = [p.text for p in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone FreePromoTypes %s, want exactly %s' % (promos, TRADITION))
    kids = [c.tag.replace(NS, '') for c in cap]
    if 'FreePromoTypes' in kids and kids[kids.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
        bad('capstone FreePromoTypes is not immediately before MapCategoryTypes')
    if 'FreePromotionCondition' in kids or 'bApplyFreePromotionOnMove' in kids:
        bad('capstone carries a promotion condition or bApplyFreePromotionOnMove')
for t, bi in BLD.items():
    if t != CAPSTONE and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s carries FreePromoTypes (only the capstone does)' % t)

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CA, 'art_CA.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CA.tsv header wrong')
have = set((r['id'], r['kind']) for r in arows)
for r in arows:
    if r['kind'] not in ('icon', 'splash') or len(r['brief'].split()) < 15:
        bad('art row %s %s: kind or brief' % (r['id'], r['kind']))
for t in PLAN:
    if ('hz_tech_' + t[8:].lower(), 'icon') not in have:
        bad('art: no icon for %s' % t)
for t, bi in BLD.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % t)
    if kind(bi) != 'REG' and (i, 'splash') not in have:
        bad('art: no splash for %s' % t)
head, rrows = tsv(os.path.join(CA, 'rehome_CA.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CA.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or not safe' % r['type'])
    live = R['buildings'].get(r['type'])
    if not live:                                  # pack content installed after hz_refs.json was built
        for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'),
                          encoding='utf-8').read().splitlines()[1:]:
            c = ln.split('\t')
            if len(c) > 7 and c[0] == 'building' and c[1] == r['type']:
                live = {'tech': c[7], 'name': c[2]}
    if not live:
        bad('rehome %s: not a live building' % r['type'])
    elif live.get('tech') != r['old_tech']:
        bad('rehome %s: old_tech %s, live %s' % (r['type'], r['old_tech'], live.get('tech')))
    nm = (live or {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CA building has the same name' % r['type'])
head, grows = tsv(os.path.join(CA, 'gp_names_CA.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CA.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s' % (r['name'], r['unit']))
    if any(kd == 'greatperson-name' for kd, ty in EXIST.get(norm(r['name']), [])):
        bad('gp name %s is in the game already' % r['name'])
    if not re.search(r'\d{4}', r['note']):
        bad('gp name %s: note without dates' % r['name'])
hints = json.load(open(os.path.join(CA, 'hints_CA.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_ca: %d buildings (%s), %d technologies, %d Athlete buildings, %d space buildings, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN), len(athlete), len(space), len(P)))
sys.exit(1 if P else 0)
