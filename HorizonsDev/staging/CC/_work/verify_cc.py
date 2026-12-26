# -*- coding: ascii -*-
"""Checker for Horizons batch CC (round 8, thread "the Cloud"): rules of this batch the general validator cannot know.

    python verify_cc.py        -> prints every problem, then "verify_cc: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cc.py), so it also catches a stale or hand-edited output.
Rules: ROUND8_GUIDE 2-4 (quotas, capstone, tradition, Preparedness, space buildings), ROUND7_GUIDE "Your technologies",
"Buildings and wonders", "Re-homes", "Small things", "Art requests"; staging\\YP\\preparedness_block.md.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BD = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BD))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_CLOUD'
TRADITION = 'PROMOTION_HZ_TRADITION_CLOUD'
PREP = 'PROPERTY_HZ_PREPAREDNESS'
SPACE_CATS = set(['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC',
                  'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN'])
# texts of real proposals for space buildings are allowed down to 60 words (ROUND3_GUIDE), Earth buildings 90-160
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
            if d.get('thread') == 'CC' and d.get('round') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CC technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
LATE = set(t for t in PLAN if PLAN[t]['era'] in ('NANOTECH', 'TRANSHUMAN', 'STELLAR'))

# ------------------------------------------------------------------ texts
tf = os.path.join(BD, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CC_CIV4GameText.xml')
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
    # neighbours named in the pedia: every live technology that now requires this one, and the live prerequisites
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        if rt.startswith('TECH_HZ_'):
            continue
        nm = R['techs'].get(rt, {}).get('desc')
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CC.tsv
head, trows = tsv(os.path.join(BD, 'techs_CC.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CC.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CC.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
WHITE = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|iFeatureProductionModifier:\d+|'
                   r'iGlobalTradeModifier:5|iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:\d+|bGoodyTech:1)$')
for r in trows:
    if r['effects'].strip() and not WHITE.match(r['effects'].strip()):
        bad('%s effect %s not on the whitelist' % (r['type'], r['effects']))
    if r['effects'].strip() == 'bGoodyTech:1' and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(BD, 'Modules', 'Horizons', 'Horizons_CC_CIV4BuildingInfos.xml')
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


def prep_sources(bi):
    out = []
    for ps in bi.iter(NS + 'PropertySource'):
        if ps.find(NS + 'PropertyType').text == PREP:
            out.append(ps)
    return out


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
space_bld = []
sources = []
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CC technology' % (t, tech))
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
    elif c and set(c) <= SPACE_CATS:
        space_bld.append(t)
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if tech not in LATE:
            bad('%s space building on a technology before Nanotech' % t)
        if k == 'REG' and g(bi, 'iConquestProb') != '66':
            bad('%s space building: iConquestProb 66 (house style)' % t)
    else:
        bad('%s map categories %s mix Earth and space or are empty' % (t, c))
    if g(bi, 'ObsoleteTech') is not None and k != 'REG':
        bad('%s: wonders of this batch never obsolete' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if g(bi, 'VictoryPrereq') is not None:
        bad('%s carries VictoryPrereq (guide 5.1)' % t)
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CC' % (t, e.text))
    # Preparedness: constant source 2 / 5 / 10, no object type, one PropertyManipulators block
    if len(bi.findall(NS + 'PropertyManipulators')) > 1:
        bad('%s has two PropertyManipulators blocks' % t)
    for ps in prep_sources(bi):
        a = int(ps.find(NS + 'iAmountPerTurn').text)
        if a not in (2, 5, 10):
            bad('%s Preparedness source %d (allowed 2, 5, 10)' % (t, a))
        if ps.find(NS + 'GameObjectType') is not None or ps.find(NS + 'RelationType') is not None:
            bad('%s Preparedness source with GameObjectType / RelationType' % t)
        if ps.find(NS + 'PropertySourceType').text != 'PROPERTYSOURCE_CONSTANT':
            bad('%s Preparedness source not constant' % t)
        sources.append((t, a, c))
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if t in space_bld else 90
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

# quotas (guide 4.1, T = 7): ordinary round(1.3 T) = 9 or more, World Wonders round(0.6 T) = 4, National Wonder 1
n_t = len(PLAN)
if count['REG'] < int(round(1.3 * n_t)):
    bad('quota: %d ordinary buildings, at least %d' % (count['REG'], int(round(1.3 * n_t))))
if count['WW'] != int(round(0.6 * n_t)):
    bad('quota: %d World Wonders, the thread asks for %d' % (count['WW'], int(round(0.6 * n_t))))
if count['NW'] != 1:
    bad('quota: %d National Wonders, expected the capstone only' % count['NW'])
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if len(space_bld) < 2:
    bad('only %d buildings for space cities (guide 4.4: at least two)' % len(space_bld))

# Preparedness (guide 3.4, preparedness_block.md): at least four sources, at most two large, one late one in space
if sources:
    if len(sources) < 4:
        bad('Preparedness on %d buildings, at least four' % len(sources))
    if sum(1 for s in sources if s[1] == 10) > 2:
        bad('more than two large (10) Preparedness sources')
    if not any(set(s[2]) <= SPACE_CATS for s in sources):
        bad('no Preparedness source with space map categories')
    for t, a, c in sources:
        if a == 10 and kind(BLD[t]) == 'REG' and g(BLD[t], 'PrereqTech') not in LATE:
            bad('%s: a large source on an ordinary building before Nanotech' % t)
    gen = io.open(os.path.join(HERE, 'gen_cc.py'), encoding='ascii').read()
    if 'USE_PREPAREDNESS = True' not in gen:
        bad('Preparedness sources written although USE_PREPAREDNESS is not True')

# capstone (guide 4.3): fixed Type, NW, no obsolete, needs 2-3 own ordinary buildings (one never obsolete),
# strengthens exactly those, middle or later technology, tradition block immediately before MapCategoryTypes
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('capstone %s missing' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone has an ObsoleteTech')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    for b, n in need:
        if b not in BLD or kind(BLD[b]) != 'REG':
            bad('capstone requires %s, not an ordinary building of the thread' % b)
        elif ORDER.index(g(BLD[b], 'PrereqTech')) > ORDER.index(g(cap, 'PrereqTech')):
            bad('capstone requires %s, which comes later than the capstone' % b)
    if not any(b in BLD and kind(BLD[b]) == 'REG' and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))
    if cats(cap) != ['MAPCATEGORY_EARTH']:
        bad('capstone must be an Earth building')
    gen = io.open(os.path.join(HERE, 'gen_cc.py'), encoding='ascii').read()
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if 'USE_TRADITION = True' in gen:
        if promos != [TRADITION]:
            bad('capstone carries %s, expected exactly %s' % (promos, TRADITION))
        tags = [c.tag[len(NS):] for c in cap]
        if 'FreePromoTypes' in tags and tags[tags.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
            bad('capstone: FreePromoTypes is not immediately before MapCategoryTypes')
        if 'Tradition of the Cloud' not in TXT.get('TXT_KEY_' + CAPSTONE + '_STRATEGY', ''):
            bad('capstone strategy does not name the Tradition of the Cloud')
    elif promos:
        bad('capstone carries a promotion although USE_TRADITION is off')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(BD, 'art_CC.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CC.tsv header wrong')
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
        bad('art brief for %s %s too short' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(BD, 'rehome_CC.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CC.tsv header wrong')
# the pack's own live buildings are not in hz_refs.json: take them from the round-8 names survey
LIVE_HZ = {}
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = ln.split('\t')
    if len(c) > 7 and c[0] == 'building' and c[1].startswith('BUILDING_HZ_') and not (len(c) > 9 and c[9]):
        LIVE_HZ[c[1]] = {'tech': c[7], 'name': c[2]}
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or forbidden / risky' % r['type'])
    b = R['buildings'].get(r['type']) or LIVE_HZ.get(r['type'])
    if b is None:
        bad('rehome %s is not a live building' % r['type'])
    elif b.get('tech') != r['old_tech']:
        bad('rehome %s: old_tech %s, the game says %s' % (r['type'], r['old_tech'], b.get('tech')))
    nm = (b or {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CC building has the same name' % r['type'])
head, grows = tsv(os.path.join(BD, 'gp_names_CC.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CC.tsv: header or count wrong')
GPU = set(['UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
           'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
           'UNIT_GREAT_DETECTIVE'])
for r in grows:
    if r['unit'] not in GPU:
        bad('gp name %s: unit %s not allowed' % (r['name'], r['unit']))
hints = json.load(open(os.path.join(BD, 'hints_CC.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cc: %d buildings (%s; %d for space cities), %d technologies, %d Preparedness sources (%s), %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(space_bld), len(PLAN), len(sources),
    ' '.join(str(s[1]) for s in sources), len(P)))
sys.exit(1 if P else 0)
