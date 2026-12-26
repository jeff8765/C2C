# -*- coding: ascii -*-
"""Checker for Horizons batch CZ (round 8, thread "the Beast"): rules of this batch the general validator cannot know.

    python verify_cz.py        -> prints every problem, then "verify_cz: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cz.py), so it also catches a stale or hand-edited output.
Rules: ROUND8_GUIDE 4 (quotas 4.1, capstone 4.3, space buildings 4.4), ROUND7_GUIDE "Your technologies" and
"Buildings and wonders" (texts, costs at cost_col, capstone), AUTHOR_BRIEF_R8 (live animals only, no other round-8
batch's Types).
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CZ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CZ))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_BEAST'
TRADITION = 'PROMOTION_HZ_TRADITION_BEAST'
LATE_ERAS = ('NANOTECH', 'TRANSHUMAN', 'STELLAR', 'GALACTIC')
SPACE_CATS = set(['MAPCATEGORY_MARTIAN', 'MAPCATEGORY_LUNAR'])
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
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()) if d['thread'] == 'CZ')
T = len(PLAN)
if T != 7:
    bad('plan holds %d CZ technologies, expected 7' % T)
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
QUOTA = {'REG': int(round(1.3 * T)), 'WW': int(round(0.6 * T)), 'NW': 1}

# ------------------------------------------------------------------ texts
tf = os.path.join(CZ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CZ_CIV4GameText.xml')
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
    # neighbours named in the pedia: every live technology that now requires this one
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        if rt.startswith('TECH_HZ_'):
            continue
        nm = R['techs'].get(rt, {}).get('desc')
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))
        if nm and nm not in s:
            bad('%s strategy does not name the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CZ.tsv
head, trows = tsv(os.path.join(CZ, 'techs_CZ.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CZ.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CZ.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > T // 3:
    bad('more than a third of the technologies carry a direct effect')
WHITE = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|iFeatureProductionModifier:\d+|'
                   r'iGlobalTradeModifier:5|iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:\d+|bGoodyTech:1)$')
for r in trows:
    if r['effects'].strip() and not WHITE.match(r['effects'].strip()):
        bad('%s effect %s is not on the whitelist' % (r['type'], r['effects']))
    if r['effects'].strip() == 'bGoodyTech:1' and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    fl = dict((k, int(v)) for k, v in (x.split(':') for x in r['flavors'].split(';')))
    if not 2 <= len(fl) <= 4 or any(not 1 <= v <= 10 for v in fl.values()):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if fl.get('FLAVOR_MILITARY', 0) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CZ, 'Modules', 'Horizons', 'Horizons_CZ_CIV4BuildingInfos.xml')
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


# live Types that other batches of round 8 stage right now are NOT live: a building may name only its own batch's
# Types and live Types (hz_refs.json; the pack's installed rounds 1-7 are live in names_existing_r8.tsv)
LIVE = set(R['buildings'])
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = ln.split('\t')
    if len(c) > 1 and c[0] == 'building':
        LIVE.add(c[1])

count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
space_late = 0
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CZ technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    c = cats(bi)
    space = c != ['MAPCATEGORY_EARTH']
    if space:
        if not set(c) <= SPACE_CATS:
            bad('%s map categories %s (Earth, or Mars / Moon for the Garden buildings)' % (t, c))
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if PLAN[tech]['era'] in LATE_ERAS:
            space_late += 1
    elif g(bi, 'iHurryCostModifier') != '100':
        bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    # references to other buildings: own batch or live only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_') and e.text not in BLD and e.text not in LIVE:
            bad('%s names %s, which is neither a CZ building nor a live one' % (t, e.text))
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
    if sentences(s) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and g(bi, 'iConquestProb') != '100':
        bad('%s World Wonder needs iConquestProb 100' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if t != CAPSTONE and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s carries FreePromoTypes (only the capstone does)' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, guide 4.1 asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if space_late < 2:
    bad('only %d space buildings on Nanotech-or-later technologies (guide 4.4 asks two)' % space_late)

# ------------------------------------------------------------------ capstone (guide 4.3)
cap = BLD.get(CAPSTONE)
if cap is None or kind(cap) != 'NW':
    bad('no capstone %s as a National Wonder' % CAPSTONE)
else:
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if any(b not in BLD or kind(BLD[b]) != 'REG' for b, n in need):
        bad('capstone requires something that is not an ordinary CZ building')
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread')
    for tag in ('ObsoleteTech', 'ReplacementBuildings'):
        if cap.find(NS + tag) is not None:
            bad('capstone carries %s' % tag)
    for b, n in need:
        if b in BLD and g(BLD[b], 'PrereqTech') not in ORDER[:ORDER.index(g(cap, 'PrereqTech')) + 1]:
            bad('capstone needs %s, which comes after the capstone\'s technology' % b)
    children = [c.tag.replace(NS, '') for c in cap]
    fp = cap.find(NS + 'FreePromoTypes')
    if fp is None:
        bad('capstone without FreePromoTypes (USE_TRADITION)')
    else:
        promos = [p.text for p in fp.iter(NS + 'PromotionType')]
        if promos != [TRADITION]:
            bad('capstone FreePromoTypes %s, expected exactly %s' % (promos, TRADITION))
        if fp.find('.//' + NS + 'FreePromotionCondition') is not None:
            bad('capstone tradition carries a condition (none wanted)')
        i = children.index('FreePromoTypes')
        if i + 1 >= len(children) or children[i + 1] != 'MapCategoryTypes':
            bad('capstone FreePromoTypes is not immediately before MapCategoryTypes')

# ------------------------------------------------------------------ animals: only LIVE animal units / bonuses named
for t, bi in BLD.items():
    for e in bi.iter():
        if e.text and (e.text.startswith('UNIT_HZ_') or e.text.startswith('BONUS_HZ_')):
            bad('%s names a pack unit or bonus %s (round 8 writes animals in batch WA; name live ones only)' % (t, e.text))

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CZ, 'art_CZ.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CZ.tsv header wrong')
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
head, rrows = tsv(os.path.join(CZ, 'rehome_CZ.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or forbidden / risky' % r['type'])
    if r['type'] not in R['buildings']:
        bad('rehome %s is not a live building' % r['type'])
    elif R['buildings'][r['type']].get('tech') != r['old_tech']:
        bad('rehome %s: old_tech %s, live %s' % (r['type'], r['old_tech'], R['buildings'][r['type']].get('tech')))
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CZ building has the same name' % r['type'])
head, grows = tsv(os.path.join(CZ, 'gp_names_CZ.tsv'))
GPU = set(['UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
           'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
           'UNIT_GREAT_DETECTIVE'])
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CZ.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GPU:
        bad('great person %s: unit %s not allowed' % (r['name'], r['unit']))
    if not re.search(r'\d{4}', r['note']):
        bad('great person %s: note without dates' % r['name'])
hints = json.load(open(os.path.join(CZ, 'hints_CZ.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cz: %d buildings (%s), %d technologies, %d space buildings late, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), T, space_late, len(P)))
sys.exit(1 if P else 0)
