# -*- coding: ascii -*-
"""Checker for Horizons batch CV (round 8, thread "the Wing"): rules of this batch the general validator cannot know.

    python verify_cv.py        -> prints every problem, then "verify_cv: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cv.py), so it also catches a stale or hand-edited output.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CV = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CV))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
EARTH = ['MAPCATEGORY_EARTH']
SPACE_CATS = set(['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'])
CAPSTONE = 'BUILDING_HZ_CAPSTONE_WING'
TRADITION = 'PROMOTION_HZ_TRADITION_WING'
QUOTA = {'REG': 9, 'WW': 4, 'NW': 1}          # ROUND8_GUIDE 4.1 for T = 7: round(9.1), round(4.2), capstone only
EFFECT_WHITELIST = ('iTradeRoutes:1', 'iHealth:1', 'iHappiness:1', 'iWorkerSpeedModifier:', 'iFeatureProductionModifier:',
                    'iGlobalTradeModifier:5', 'iGlobalForeignTradeModifier:', 'iTradeMissionModifier:', 'iPower:')
GP_UNITS = set(['UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
                'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
                'UNIT_GREAT_DETECTIVE'])
P = []


def bad(msg):
    P.append(msg)


def tsv(path, enc='ascii'):
    lines = io.open(path, encoding=enc).read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def words(s):
    return len(s.split())


# ------------------------------------------------------------------ the plan (all round-8 rows, for names)
head, prow = tsv(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), 'utf-8')
ALLPLAN = dict((d['type'], d) for d in prow)
PLAN = dict((t, d) for t, d in ALLPLAN.items() if d['thread'] == 'CV')
if len(PLAN) != 7:
    bad('plan holds %d CV technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))


def tech_name(t):
    if t in ALLPLAN:
        return ALLPLAN[t]['name']
    return R['techs'].get(t, {}).get('desc')


# ------------------------------------------------------------------ existing names (any kind)
EXIST = {}
LIVEB = {}                                     # live buildings of the mod AND of the pack: Type -> (tech, name)
for d in tsv(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), 'utf-8')[1]:
    EXIST.setdefault(d.get('name', '').strip().lower(), []).append(d.get('type'))
    if d.get('kind') == 'building' and not d.get('dead'):
        LIVEB.setdefault(d['type'], (d.get('tech'), d.get('name')))

# ------------------------------------------------------------------ texts
tf = os.path.join(CV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CV_CIV4GameText.xml')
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
    n = words(TXT.get(b + '_PEDIA', ''))
    if not 120 <= n <= 200:
        bad('%s pedia has %d words (120-200)' % (t, n))
    q = TXT.get(b + '_QUOTE', '')
    if not (q.startswith('"') and '" - ' in q and len(q) <= 220 and '(' not in q):
        bad('%s quote malformed or longer than 220 characters (%d)' % (t, len(q)))
    s = TXT.get(b + '_STRATEGY', '')
    if not s or words(s) > 60 or len(re.findall(r'[.!?](\s|$)', s)) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # neighbours named in the pedia: every technology that now requires this one (round-8 rows by their plan name)
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        nm = tech_name(rt)
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CV.tsv
head, trows = tsv(os.path.join(CV, 'techs_CV.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CV.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CV.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    if r['effects'].strip() and not any(r['effects'].startswith(w) for w in EFFECT_WHITELIST):
        bad('%s effect %s is not on the whitelist' % (r['type'], r['effects']))
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    fl = r['flavors'].split(';')
    if not 2 <= len(fl) <= 4 or any(not 1 <= int(f.split(':')[1]) <= 10 for f in fl):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CV, 'Modules', 'Horizons', 'Horizons_CV_CIV4BuildingInfos.xml')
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


FIXED_OK = set([CAPSTONE])
count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
space = 0
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CV technology' % (t, tech))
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
    elif set(c) <= SPACE_CATS:
        space += 1
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if tech in (ORDER[0], ORDER[1], ORDER[2], ORDER[3]):
            bad('%s is a space building on an early technology' % t)
    else:
        bad('%s map categories %s: Earth only, or cislunar / Solar System only' % (t, c))
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if bi.find(NS + 'VictoryPrereq') is not None:
        bad('%s carries VictoryPrereq (forbidden in round 8)' % t)
    for e in bi.iter():
        tag = e.tag.replace(NS, '')
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD and e.text not in FIXED_OK:
            bad('%s names %s, which is not a building of batch CV' % (t, e.text))
        if e.text and (e.text.startswith('SPECIALIST_HZ_') or e.text == 'PROPERTY_HZ_PREPAREDNESS'):
            bad('%s uses %s, which the Wing does not own (guide 3)' % (t, e.text))
        if e.text and e.text.startswith('PROMOTION_HZ_') and t != CAPSTONE:
            bad('%s carries a promotion; only the capstone does' % t)
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    nm = TXT.get('TXT_KEY_' + t, '')
    if nm.strip().lower() in EXIST:
        bad('%s display name %r already exists: %s' % (t, nm, EXIST[nm.strip().lower()]))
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
    if k == 'WW' and g(bi, 'bNukeImmune') != '1':
        bad('%s World Wonder should be bNukeImmune' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, the thread asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if space < 2:
    bad('only %d buildings serve space cities; a thread ending after Nanotech needs at least two' % space)
for t in ORDER[4:]:
    if not any(g(bi, 'PrereqTech') == t and set(cats(bi)) <= SPACE_CATS for bi in BLD.values()):
        bad('late technology %s has no space building (brief)' % t)

# ------------------------------------------------------------------ the capstone (ROUND8_GUIDE 4.3, R8-B7/B8)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('capstone %s missing' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone must never obsolete')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    for b, n in need:
        if b not in BLD or kind(BLD[b]) != 'REG':
            bad('capstone requires %s, which is not an ordinary building of the thread' % b)
        elif ORDER.index(g(BLD[b], 'PrereqTech')) > ORDER.index(g(cap, 'PrereqTech')):
            bad('capstone requires %s, which comes later than the capstone' % b)
    if not any(b in BLD and kind(BLD[b]) == 'REG' and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))
    if cats(cap) != EARTH:
        bad('capstone should be an Earth building (the Voyage station counts it anywhere in the empire)')
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone must carry exactly %s (found %s)' % (TRADITION, promos))
    kids = [c.tag.replace(NS, '') for c in cap]
    if 'FreePromoTypes' in kids and kids[kids.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
        bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
    for c in cap.iter():
        if c.tag.replace(NS, '') in ('FreePromotionCondition', 'bApplyFreePromotionOnMove'):
            bad('capstone: %s is not wanted (capstone_tag_NT.md)' % c.tag.replace(NS, ''))

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CV, 'art_CV.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CV.tsv header wrong')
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
        bad('art %s %s: brief needs two or three sentences' % (r['id'], r['kind']))

head, rrows = tsv(os.path.join(CV, 'rehome_CV.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CV.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or risky / forbidden' % r['type'])
    bt = LIVEB.get(r['type'])
    if bt is None:
        bad('rehome %s: not a live building' % r['type'])
    elif bt[0] != r['old_tech']:
        bad('rehome %s: old_tech %s, the game says %s' % (r['type'], r['old_tech'], bt[0]))
    nm = (bt or ('', ''))[1]
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CV building has the same name' % r['type'])

head, grows = tsv(os.path.join(CV, 'gp_names_CV.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CV.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('great person %s: unit %s not allowed' % (r['name'], r['unit']))
    if r['name'].strip().lower() in EXIST:
        bad('great person %s: name already in the game (%s)' % (r['name'], EXIST[r['name'].strip().lower()]))
    if not re.search(r'\d{4}-\d{4}', r['note']):
        bad('great person %s: note needs life dates (nobody living)' % r['name'])
hints = json.load(open(os.path.join(CV, 'hints_CV.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cv: %d buildings (%s; %d for space cities), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), space, len(PLAN), len(P)))
sys.exit(1 if P else 0)
