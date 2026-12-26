# -*- coding: ascii -*-
"""Checker for Horizons batch CR (round 8, thread "the Wall"): rules of this batch the general validator cannot know.

    python verify_cr.py        -> prints every problem, then "verify_cr: ... N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cr.py), so it also catches a stale or hand-edited output. The plan is read live
(content\\r8\\TECH_PLAN_R8.tsv): if the architect moves a technology, costs and named neighbours are re-checked.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CR))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
PREP = 'PROPERTY_HZ_PREPAREDNESS'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_WALL'
TRADITION = 'PROMOTION_HZ_TRADITION_WALL'
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE')
ADVISORS = ('ADVISOR_ECONOMY', 'ADVISOR_SCIENCE', 'ADVISOR_MILITARY', 'ADVISOR_CULTURE', 'ADVISOR_RELIGION', 'ADVISOR_GROWTH')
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
ALL = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()))
PLAN = dict((t, d) for t, d in ALL.items() if d['thread'] == 'CR')
if len(PLAN) != 7:
    bad('plan holds %d CR technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))


def tech_name(t):
    if t in ALL:
        return ALL[t]['name']
    return R['techs'].get(t, {}).get('desc')


# ------------------------------------------------------------------ texts
tf = os.path.join(CR, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CR_CIV4GameText.xml')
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
    if not s or words(s) > 60 or sentences(s) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # neighbours named in the pedia: the OR prerequisites and every technology that now requires this one
    neigh = [x for x in row['or'].split() if x] + [x.split(':')[0] for x in row['required_by'].split()]
    for nt in neigh:
        nm = tech_name(nt)
        if nt.startswith('TECH_HZ_') and nt not in PLAN and nt in ALL and ALL[nt].get('round') == '8':
            continue        # a round-8 neighbour of another thread: named in the strategy where it matters
        if nm and nm not in pedia:
            bad('%s pedia does not name its neighbour %s (%s)' % (t, nm, nt))
    for x in [x.split(':')[0] for x in row['required_by'].split()]:
        nm = tech_name(x)
        if nm and nm not in s:
            bad('%s strategy does not name the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CR.tsv
head, trows = tsv(os.path.join(CR, 'techs_CR.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CR.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CR.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    if r['advisor'] not in ADVISORS:
        bad('%s advisor %s' % (r['type'], r['advisor']))
    fl = dict((f.split(':')[0], int(f.split(':')[1])) for f in r['flavors'].split(';'))
    if not 2 <= len(fl) <= 4 or any(not 1 <= v <= 10 for v in fl.values()):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if fl.get('FLAVOR_MILITARY', 0) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CR, 'Modules', 'Horizons', 'Horizons_CR_CIV4BuildingInfos.xml')
btext = io.open(bf, encoding='utf-8').read()
use_prep = 'USE_PREPAREDNESS = True' in btext
use_trad = 'USE_TRADITION = True' in btext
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
    m = bi.find(NS + 'MapCategoryTypes')
    return [c.text for c in m] if m is not None else []


def is_space(bi):
    return 'MAPCATEGORY_EARTH' not in cats(bi)


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
prep_amounts = {}
warden = {}
space = []
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CR technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    c = cats(bi)
    if not c:
        bad('%s has no MapCategoryTypes' % t)
    if is_space(bi):
        space.append(t)
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if any(not x.startswith('MAPCATEGORY_') or x in ('MAPCATEGORY_GALACTIC',) for x in c):
            bad('%s odd map category %s' % (t, c))
    else:
        if c != ['MAPCATEGORY_EARTH']:
            bad('%s mixes Earth and space categories %s' % (t, c))
        if g(bi, 'iHurryCostModifier') != '100':
            bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    for tag in ('VictoryPrereq', 'Help', 'VictoryThresholds'):
        if bi.find(NS + tag) is not None:
            bad('%s carries %s' % (t, tag))
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CR' % (t, e.text))
    # properties: one block, Preparedness sources 2 / 5 / 10, no object type on a building source
    pms = bi.findall(NS + 'PropertyManipulators')
    if len(pms) > 1:
        bad('%s has more than one PropertyManipulators block' % t)
    for src in bi.iter(NS + 'PropertySource'):
        if src.find(NS + 'GameObjectType') is not None or src.find(NS + 'RelationType') is not None:
            bad('%s: a building property source names an object type or relation' % t)
        if g(src, 'PropertyType') == PREP:
            a = int(g(src, 'iAmountPerTurn'))
            prep_amounts[t] = a
            if a not in (2, 5, 10):
                bad('%s Preparedness source %d (2, 5 or 10 only)' % (t, a))
            if g(src, 'PropertySourceType') != 'PROPERTYSOURCE_CONSTANT':
                bad('%s Preparedness source is not constant' % t)
    for sc in bi.iter(NS + 'SpecialistCount'):
        if g(sc, 'SpecialistType') == 'SPECIALIST_HZ_WARDEN':
            warden[t] = int(g(sc, 'iSpecialistCount'))
        elif g(sc, 'SpecialistType').startswith('SPECIALIST_HZ_'):
            bad('%s gives slots of %s (the Wall gives Wardens only)' % (t, g(sc, 'SpecialistType')))
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if (is_space(bi) and k == 'REG') else 90
    if not lo <= n <= 160:
        bad('%s pedia has %d words (%d-160)' % (t, n, lo))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if sentences(s) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and g(bi, 'iConquestProb') != '100':
        bad('%s World Wonder needs iConquestProb 100' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if g(bi, 'ObsoleteTech') and g(bi, 'ObsoleteTech') in PLAN:
        if float(PLAN[g(bi, 'ObsoleteTech')]['x_new']) <= float(PLAN[tech]['x_new']):
            bad('%s obsolete no later than it arrives' % t)
    # wonder in-city prerequisites must be reachable before or with the technology (warning-level, informative)

for k, want in (('REG', 9), ('WW', 4), ('NW', 2)):
    if count[k] != want:
        bad('quota: %d %s, the guide asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if len(space) < 2:
    bad('a thread that ends after the Nanotech era needs at least two space buildings (has %d)' % len(space))

# Preparedness (guide 3 item 4, YP block): at least four sources, at most two large, one of them in space
if use_prep:
    if len(prep_amounts) < 4:
        bad('Preparedness: %d sources, the guide asks for at least four' % len(prep_amounts))
    if sum(1 for a in prep_amounts.values() if a == 10) > 2:
        bad('Preparedness: more than two large sources')
    if not any(t in space for t in prep_amounts):
        bad('Preparedness: no source with space map categories')
elif prep_amounts:
    bad('Preparedness sources present although USE_PREPAREDNESS is off')
# Civil Warden: one or two slots in all
if not 1 <= sum(warden.values()) <= 2:
    bad('Civil Warden slots: %d (one or two)' % sum(warden.values()))

# capstone (guide 4.3)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    for tag in ('ObsoleteTech', 'ReplacementBuildings', 'ObsoletesToBuilding'):
        if cap.find(NS + tag) is not None:
            bad('capstone carries %s' % tag)
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if not all(b in BLD and kind(BLD[b]) == 'REG' for b, n in need):
        bad('capstone requires a building that is not an ordinary building of the thread')
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    for b, n in need:
        if b in BLD and float(PLAN[g(BLD[b], 'PrereqTech')]['x_new']) > float(PLAN[g(cap, 'PrereqTech')]['x_new']):
            bad('capstone requires %s, which comes later than the capstone' % b)
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if use_trad:
        if promos != [TRADITION]:
            bad('capstone free promotions %s, want exactly %s' % (promos, TRADITION))
        kids = [c.tag[len(NS):] for c in cap]
        i = kids.index('FreePromoTypes') if 'FreePromoTypes' in kids else -1
        if i < 0 or i + 1 >= len(kids) or kids[i + 1] != 'MapCategoryTypes':
            bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
        if cap.find(NS + 'FreePromotionCondition') is not None or cap.find(NS + 'bApplyFreePromotionOnMove') is not None:
            bad('capstone: no condition and no bApplyFreePromotionOnMove on the tradition')
    elif promos:
        bad('capstone has a free promotion although USE_TRADITION is off')
for t, bi in BLD.items():
    if t != CAPSTONE and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s has free promotions (only the capstone carries the tradition)' % t)

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CR, 'art_CR.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CR.tsv header wrong')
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
        bad('art brief for %s %s is too short' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(CR, 'rehome_CR.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CR.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or not safe' % r['type'])
    live = R['buildings'].get(r['type'])
    if live is None and not r['type'].startswith('BUILDING_HZ_'):
        bad('rehome %s: not a live building' % r['type'])
    if live is not None and live['tech'] != r['old_tech']:
        bad('rehome %s: old tech %s, the game says %s' % (r['type'], r['old_tech'], live['tech']))
    nm = (live or {}).get('name', '')
    if nm and any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CR building has the same name' % r['type'])
head, grows = tsv(os.path.join(CR, 'gp_names_CR.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CR.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s' % (r['name'], r['unit']))
hints = json.load(open(os.path.join(CR, 'hints_CR.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cr: %d buildings (%s), %d space, %d Preparedness sources %s, Warden slots %d, %d technologies, '
      '%d re-homes, %d problems' % (
          len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(space), len(prep_amounts),
          sorted(prep_amounts.values()), sum(warden.values()), len(PLAN), len(rrows), len(P)))
sys.exit(1 if P else 0)
