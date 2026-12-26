# -*- coding: ascii -*-
"""Checker for Horizons batch CM (round 8, thread "the Mine"): rules of this batch the general validator cannot know.

    python verify_cm.py        -> prints every problem, then "verify_cm: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cm.py), so it also catches a stale or hand-edited output.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CM))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_MINE'
TRADITION = 'PROMOTION_HZ_TRADITION_MINE'
LAST = 'TECH_HZ_MERCURY_DISASSEMBLY'
NEAR_SUN = {'TERRAIN_SUN', 'TERRAIN_MERCURY', 'TERRAIN_INNER_SOLAR_SYSTEM'}
QUOTA = {'REG': 9, 'WW': 4, 'NW': 1}          # T = 7: round(1.3 T), round(0.6 T), the capstone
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
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip())
            if d['thread'] == 'CM' and d.get('round') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CM technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))

# ------------------------------------------------------------------ texts
tf = os.path.join(CM, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CM_CIV4GameText.xml')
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

# ------------------------------------------------------------------ techs_CM.tsv
head, trows = tsv(os.path.join(CM, 'techs_CM.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CM.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CM.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
WHITE = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|iFeatureProductionModifier:(1\d|2[0-5])|'
                   r'iGlobalTradeModifier:5|iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:(1\d|2[0-5])|'
                   r'bGoodyTech:1|)$')
for r in trows:
    if not WHITE.match(r['effects'].strip()):
        bad('%s effect %r not on the whitelist' % (r['type'], r['effects']))
    if r['effects'].startswith('bGoodyTech') and PLAN.get(r['type'], {}).get('era') not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CM, 'Modules', 'Horizons', 'Horizons_CM_CIV4BuildingInfos.xml')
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
space_last = 0
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CM technology' % (t, tech))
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
    else:
        if c != ['MAPCATEGORY_SOLAR_SYSTEM']:
            bad('%s space building must list exactly MAPCATEGORY_SOLAR_SYSTEM (got %s)' % (t, c))
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        terr = set(e.text for e in bi.iter(NS + 'TerrainType'))
        if not terr or not terr <= NEAR_SUN:
            bad('%s space building must be gated to the Sun / Mercury / inner system (got %s)' % (t, sorted(terr)))
        if 'BUILDING_SPACE_COLONY_DEEP_SPACE' not in [e.text for e in bi.iter(NS + 'BuildingType')]:
            bad('%s space building must require the deep-space colony core' % t)
        if tech == LAST:
            space_last += 1
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD and e.text != 'BUILDING_HZ_MINT_OF_POTOSI':
            bad('%s names %s, which is not a building of batch CM' % (t, e.text))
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
    if bi.find(NS + 'VictoryPrereq') is not None:
        bad('%s VictoryPrereq is forbidden in round 8' % t)
    if bi.find(NS + 'FreePromoTypes') is not None and t != CAPSTONE:
        bad('%s FreePromoTypes only on the capstone' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, the thread asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if space_last < 2:
    bad('the last technology (Mercury Disassembly) needs at least two buildings for space cities near the Sun (has %d)'
        % space_last)

# capstone: guide 4.3 / R8-B7 / R8-B8
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no capstone %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone must be a National Wonder')
    if cap.find(NS + 'ObsoleteTech') is not None or cap.find(NS + 'ReplacementBuildings') is not None:
        bad('capstone must never obsolete nor be replaced')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if not any(b in BLD and kind(BLD[b]) == 'REG' and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    tech = g(cap, 'PrereqTech')
    if ORDER.index(tech) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % tech)
    if cats(cap) != ['MAPCATEGORY_EARTH']:
        bad('capstone must be an Earth building')
    kids = [c.tag[len(NS):] for c in cap]
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone must carry exactly %s (has %s)' % (TRADITION, promos))
    elif kids.index('FreePromoTypes') + 1 != kids.index('MapCategoryTypes'):
        bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
    for c in cap.iter(NS + 'FreePromoType'):
        if [x.tag[len(NS):] for x in c] != ['PromotionType']:
            bad('capstone: the tradition block must hold PromotionType only (no condition)')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CM, 'art_CM.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CM.tsv header wrong')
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
head, rrows = tsv(os.path.join(CM, 'rehome_CM.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CM.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or not safe' % r['type'])
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CM building has the same name' % r['type'])
head, grows = tsv(os.path.join(CM, 'gp_names_CM.tsv'))
UNITS = {'UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
         'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
         'UNIT_GREAT_DETECTIVE'}
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CM.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in UNITS:
        bad('gp name %s: unit %s not allowed' % (r['name'], r['unit']))
hints = json.load(open(os.path.join(CM, 'hints_CM.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cm: %d buildings (%s), %d technologies, %d space buildings on the last technology, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN), space_last, len(P)))
sys.exit(1 if P else 0)
