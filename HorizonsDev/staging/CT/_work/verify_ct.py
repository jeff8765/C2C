# -*- coding: ascii -*-
"""Checker for Horizons batch CT (round 8, thread "the Tale"): rules of this batch the general validator cannot know.

    python verify_ct.py        -> prints every problem, then "verify_ct: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_ct.py), so it also catches a stale or hand-edited output.
Rules: ROUND8_GUIDE 1.2-1.4, 3, 4 (quotas, capstone, Envoy slots, space buildings), ROUND7_GUIDE "Your technologies",
"Buildings and wonders", "Re-homes", "Small things", "Art requests"; AUTHOR_GUIDE "Text".
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CT))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_TALE'
TRADITION = 'PROMOTION_HZ_TRADITION_TALE'
ENVOY = 'SPECIALIST_HZ_ENVOY'
SPACE_CATS = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
              'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC'}
EFFECT_WHITELIST = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|'
                              r'iFeatureProductionModifier:(1\d|2[0-5])|iGlobalTradeModifier:5|'
                              r'iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:(1\d|2[0-5])|'
                              r'DomainExtraMoves:DOMAIN_SEA=1|bGoodyTech:1|iPower:\d+)$')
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


# ------------------------------------------------------------------ the plan
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
ALLPLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()))
PLAN = dict((t, d) for t, d in ALLPLAN.items() if d['thread'] == 'CT' and d.get('round') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CT technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))


def tech_name(t):
    if t in ALLPLAN:
        return ALLPLAN[t]['name']
    return R['techs'].get(t, {}).get('desc')


# ------------------------------------------------------------------ texts
tf = os.path.join(CT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CT_CIV4GameText.xml')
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
    # neighbours: the technologies it leads to and the ones it grows out of are named in the pedia
    for col in ('required_by', 'or', 'and'):
        for req in row.get(col, '').split():
            rt = req.split(':')[0]
            nm = tech_name(rt)
            if not nm:
                bad('%s: plan names unknown technology %s' % (t, rt))
                continue
            if col == 'required_by' and nm not in pedia:
                bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))
            if col != 'required_by' and nm not in pedia and nm.lower() not in pedia.lower():
                print('note: %s pedia does not name its prerequisite %s' % (t, nm))

# ------------------------------------------------------------------ techs_CT.tsv
head, trows = tsv(os.path.join(CT, 'techs_CT.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CT.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CT.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    fl = dict(x.split(':') for x in r['flavors'].split(';'))
    if not 2 <= len(fl) <= 4 or any(not 1 <= int(v) <= 10 for v in fl.values()):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if int(fl.get('FLAVOR_MILITARY', 0)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    for ef in filter(None, r['effects'].split(';')):
        if not EFFECT_WHITELIST.match(ef):
            bad('%s effect %s not on the whitelist' % (r['type'], ef))
        if ef.startswith('bGoodyTech') and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
            bad('%s bGoodyTech only before the Medieval era' % r['type'])
    if r['advisor'] not in ('ADVISOR_ECONOMY', 'ADVISOR_SCIENCE', 'ADVISOR_MILITARY', 'ADVISOR_CULTURE',
                            'ADVISOR_RELIGION', 'ADVISOR_GROWTH'):
        bad('%s advisor %s' % (r['type'], r['advisor']))
    if not r['quote_source'].strip():
        bad('%s quote_source empty' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CT, 'Modules', 'Horizons', 'Horizons_CT_CIV4BuildingInfos.xml')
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
envoy = {}
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    if not t.startswith('BUILDING_HZ_'):
        bad('%s: Type prefix' % t)
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CT technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    cs = cats(bi)
    is_space = bool(set(cs) & SPACE_CATS)
    if is_space:
        space.append(t)
        if 'MAPCATEGORY_EARTH' in cs:
            bad('%s mixes Earth and space categories' % t)
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
    else:
        if cs != ['MAPCATEGORY_EARTH']:
            bad('%s map categories %s' % (t, cs))
        if g(bi, 'iHurryCostModifier') != '100':
            bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if bi.find(NS + 'VictoryPrereq') is not None:
        bad('%s VictoryPrereq is forbidden in round 8' % t)
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CT' % (t, e.text))
    # Envoy slots
    for sc in bi.iter(NS + 'SpecialistCount'):
        if sc.find(NS + 'SpecialistType').text == ENVOY:
            envoy[t] = int(sc.find(NS + 'iSpecialistCount').text)
    for sp in ('SPECIALIST_HZ_ATHLETE', 'SPECIALIST_HZ_WARDEN'):
        if sp in ET.tostring(bi, encoding='unicode'):
            bad('%s uses %s, which belongs to other threads' % (t, sp))
    if 'PROPERTY_HZ_PREPAREDNESS' in ET.tostring(bi, encoding='unicode'):
        bad('%s: Preparedness is not a source of the Tale' % t)
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo, hi = (60, 160) if is_space else (90, 160)
    if not lo <= n <= hi:
        bad('%s pedia has %d words (%d-%d)' % (t, n, lo, hi))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if len(re.findall(r'[.!?](\s|$)', s)) > 4:
        bad('%s strategy is too long' % t)
    if k == 'WW' and (g(bi, 'iConquestProb') != '100' or g(bi, 'bNukeImmune') != '1'):
        bad('%s World Wonder needs iConquestProb 100 and bNukeImmune' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if k == 'WW' and not (g(bi, 'iPrereqPopulation') or bi.find(NS + 'PrereqInCityBuildings') is not None
                          or bi.find(NS + 'PrereqOrBuildings') is not None):
        bad('%s World Wonder without a gate' % t)

T = len(PLAN)
if not round(1.3 * T) <= count['REG'] <= round(1.3 * T) + 1:
    bad('quota: %d ordinary buildings, guide 4.1 asks about %d' % (count['REG'], round(1.3 * T)))
if count['WW'] != round(0.6 * T):
    bad('quota: %d World Wonders, guide 4.1 asks %d' % (count['WW'], round(0.6 * T)))
if not 1 <= count['NW'] <= 2:
    bad('quota: %d National Wonders (capstone + at most one)' % count['NW'])
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if len(space) < 2:
    bad('guide 4.4: a thread ending in Nanotech or later needs at least two buildings for space cities (%d)' % len(space))
for t in space:
    if g(BLD[t], 'PrereqTech') != ORDER[-1]:
        bad('%s: space building on an early technology' % t)
if not 2 <= len(envoy) <= 3 or any(not 1 <= n <= 2 for n in envoy.values()):
    bad('guide 3.3: Envoy slots - one or two on two or three buildings (found %s)' % envoy)

# capstone: guide 4.3 and ROUND7 rule 7
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone must be a National Wonder')
    if cap.find(NS + 'ObsoleteTech') is not None:
        bad('capstone must never obsolete')
    for tag in ('ReplacementBuildings', 'ObsoletesToBuilding'):
        if cap.find(NS + tag) is not None:
            bad('capstone has %s' % tag)
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    for b, n in need:
        if b not in BLD or kind(BLD[b]) != 'REG':
            bad('capstone requires %s, not an ordinary building of the thread' % b)
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread')
    kids = [c.tag.replace(NS, '') for c in cap]
    promos = [p.text for p in cap.iter(NS + 'PromotionType')]
    if 'FreePromoTypes' in kids:
        if promos != [TRADITION]:
            bad('capstone FreePromoTypes must be exactly %s (found %s)' % (TRADITION, promos))
        if kids.index('MapCategoryTypes') != kids.index('FreePromoTypes') + 1:
            bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
    else:
        print('note: USE_TRADITION is off - the capstone carries no tradition promotion')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CT, 'art_CT.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CT.tsv header wrong')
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
    if len(r['brief'].split('. ')) < 2:
        bad('art %s: brief should be two or three sentences' % r['id'])
head, rrows = tsv(os.path.join(CT, 'rehome_CT.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CT.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no safe verdict' % r['type'])
    if R['buildings'].get(r['type'], {}).get('tech') not in (r['old_tech'], None):
        bad('rehome %s: old_tech %s, the game says %s' % (r['type'], r['old_tech'], R['buildings'][r['type']]['tech']))
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if nm and any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CT building has the same name' % r['type'])
head, grows = tsv(os.path.join(CT, 'gp_names_CT.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CT.tsv: header or count wrong')
names_file = os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv')
nl = io.open(names_file, encoding='utf-8').read().splitlines()
nh = nl[0].split('\t')
GPN = set(d['name'].lower() for d in (dict(zip(nh, l.split('\t'))) for l in nl[1:]) if d['kind'] == 'greatperson-name')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp %s: unit %s' % (r['name'], r['unit']))
    if r['name'].lower() in GPN:
        bad('gp %s: name already in the game' % r['name'])
hints = json.load(open(os.path.join(CT, 'hints_CT.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_ct: %d buildings (%s), %d technologies, %d space buildings, Envoy slots %s, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN), len(space),
    sum(envoy.values()), len(P)))
sys.exit(1 if P else 0)
