# -*- coding: ascii -*-
"""Checker for Horizons batch CL (round 8, thread "the Lens"): rules of this batch the general validator cannot know.

    python verify_cl.py        -> prints every problem, then "verify_cl: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cl.py), so it also catches a stale or hand-edited output. It reads the CURRENT
technology plan, so a moved technology (new cost column, new arrows) shows up here until gen_cl.py is re-run and the
texts that name a neighbour are updated.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CL = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CL))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
EARTH = ['MAPCATEGORY_EARTH']
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
GP_UNITS = {'UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE'}
EFFECT_WHITELIST = ('iTradeRoutes', 'iHealth', 'iHappiness', 'iWorkerSpeedModifier', 'iFeatureProductionModifier',
                    'iGlobalTradeModifier', 'iGlobalForeignTradeModifier', 'iTradeMissionModifier', 'DomainExtraMoves',
                    'bGoodyTech', 'iPower')
P = []


def bad(msg):
    P.append(msg)


def tsv(path):
    lines = io.open(path, encoding='ascii').read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def words(s):
    return len(s.split())


# ------------------------------------------------------------------ the plan (round-8 rows of thread CL)
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
ALL = [dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()]
PLAN = dict((d['type'], d) for d in ALL if d.get('thread') == 'CL' and d.get('round') == '8')
NAMES = dict((d['type'], d.get('name', '')) for d in ALL)
if len(PLAN) != 7:
    bad('plan holds %d CL technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
LIVE_COLS = {}
for ln in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 1 and p[1].strip():
        LIVE_COLS[p[0]] = int(float(p[1]))


def ccol(t):
    return int(PLAN[t]['cost_col']) if t in PLAN else LIVE_COLS.get(t)


def tname(t):
    return NAMES.get(t) or R['techs'].get(t, {}).get('desc') or t


# ------------------------------------------------------------------ texts
tf = os.path.join(CL, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CL_CIV4GameText.xml')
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
        bad('%s strategy must be one or two sentences of at most 60 words' % t)
    # the technologies that require this one: named in the pedia (as history) and in the strategy (generated)
    for req in row['required_by'].split():
        nm = tname(req.split(':')[0])
        if nm not in pedia:
            bad('%s pedia does not name the technology it leads to, %s (the plan changed? update the text)' % (t, nm))
        if nm not in s:
            bad('%s strategy does not name %s (re-run gen_cl.py)' % (t, nm))

# ------------------------------------------------------------------ techs_CL.tsv
head, trows = tsv(os.path.join(CL, 'techs_CL.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CL.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CL.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not 2 <= len(r['flavors'].split(';')) <= 4:
        bad('%s needs two to four flavours' % r['type'])
    for eff in [x for x in r['effects'].split(';') if x.strip()]:
        tag = eff.split(':')[0]
        if tag not in EFFECT_WHITELIST:
            bad('%s effect %s is not on the whitelist' % (r['type'], tag))
        if tag == 'bGoodyTech' and PLAN.get(r['type'], {}).get('era') not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
            bad('%s bGoodyTech only for Prehistoric to Classical technologies' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CL, 'Modules', 'Horizons', 'Horizons_CL_CIV4BuildingInfos.xml')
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
space_late = 0
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CL technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    extra = [e.text for e in bi.iter(NS + 'PrereqTech') if e.text != tech]
    cols = [ccol(x) for x in [tech] + extra]
    if None in cols:
        bad('%s: a technology without a cost column (%s)' % (t, [tech] + extra))
        continue
    want = COST_BASE[max(cols)] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %d says %d' % (t, g(bi, 'iCost'), max(cols), want))
    space = cats(bi) == SPACE
    if cats(bi) not in (EARTH, SPACE):
        bad('%s MapCategoryTypes must be exactly Earth or exactly cislunar + deep space: %s' % (t, cats(bi)))
    if g(bi, 'iHurryCostModifier') != ('10000' if space else '100'):
        bad('%s iHurryCostModifier must be %s' % (t, '10000 (space)' if space else '100 (Earth)'))
    if space and k == 'REG' and ORDER.index(tech) >= ORDER.index(ORDER[-1]):
        space_late += 1
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if bi.find(NS + 'VictoryPrereq') is not None:
        bad('%s carries a VictoryPrereq (forbidden in round 8)' % t)
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CL' % (t, e.text))
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if space else 90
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
    if k == 'REG' and g(bi, 'iConquestProb') != ('66' if space else '75'):
        bad('%s ordinary building iConquestProb %s' % (t, g(bi, 'iConquestProb')))
    if bi.find(NS + 'FreePromoTypes') is not None and t != 'BUILDING_HZ_CAPSTONE_LENS':
        bad('%s carries a free promotion; only the capstone may' % t)

quota = {'REG': int(round(1.3 * len(PLAN))), 'WW': int(round(0.6 * len(PLAN))), 'NW': 1}
for k in ('REG', 'WW', 'NW'):
    if not quota[k] <= count[k] <= quota[k] + 2:
        bad('quota: %d %s, the guide asks for %d (one or two over is fine)' % (count[k], k, quota[k]))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if PLAN[ORDER[-1]]['era'] in ('NANOTECH', 'TRANSHUMAN', 'STELLAR') and space_late < 2:
    bad('the thread ends in %s: at least two ordinary buildings for space cities on its last technology (found %d)'
        % (PLAN[ORDER[-1]]['era'], space_late))

# capstone (ROUND8_GUIDE 4.3)
cap = BLD.get('BUILDING_HZ_CAPSTONE_LENS')
if cap is None:
    bad('no BUILDING_HZ_CAPSTONE_LENS')
else:
    if kind(cap) != 'NW':
        bad('capstone must be a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone must never obsolete')
    if cats(cap) != EARTH:
        bad('capstone should stand on Earth')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad("capstone needs two or three of the thread's ordinary buildings (found %d)" % len(need))
    for b, n in need:
        if b not in BLD or kind(BLD[b]) != 'REG':
            bad('capstone requires %s, not an ordinary building of the thread' % b)
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))
    kids = [c.tag.replace(NS, '') for c in cap]
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != ['PROMOTION_HZ_TRADITION_LENS']:
        bad('capstone free promotion must be exactly PROMOTION_HZ_TRADITION_LENS (found %s)' % promos)
    elif kids.index('FreePromoTypes') + 1 != kids.index('MapCategoryTypes'):
        bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
    for tag in ('ReplacementBuildings', 'ObsoletesToBuilding'):
        if cap.find(NS + tag) is not None:
            bad('capstone must have no %s' % tag)

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CL, 'art_CL.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CL.tsv header wrong')
have = set((r['id'], r['kind']) for r in arows)
for r in arows:
    if len(r.get('brief', '').split()) < 15:
        bad('art %s %s: brief too short' % (r['id'], r['kind']))
for t in PLAN:
    if ('hz_tech_' + t[8:].lower(), 'icon') not in have:
        bad('art: no icon for %s' % t)
for t, bi in BLD.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % t)
    if kind(bi) != 'REG' and (i, 'splash') not in have:
        bad('art: no splash for %s' % t)
head, rrows = tsv(os.path.join(CL, 'rehome_CL.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why']:
        bad('rehome %s: no verdict, or forbidden' % r['type'])
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if nm and any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CL building has the same name' % r['type'])
head, grows = tsv(os.path.join(CL, 'gp_names_CL.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CL.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s not allowed' % (r['name'], r['unit']))
hints = json.load(open(os.path.join(CL, 'hints_CL.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cl: %d buildings (%s), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN), len(P)))
sys.exit(1 if P else 0)
