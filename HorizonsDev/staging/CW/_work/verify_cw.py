# -*- coding: ascii -*-
"""Checker for Horizons batch CW (round 8, thread "the Wheel"): rules of this batch the general validator cannot know.

    python verify_cw.py        -> prints every problem, then "verify_cw: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cw.py), so it also catches a stale or hand-edited output.
"""
import glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CW = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CW))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_WHEEL'
TRADITION = 'PROMOTION_HZ_TRADITION_WHEEL'
SPACE_CATS = set(['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN'])
EFFECT_WHITELIST = ('iTradeRoutes', 'iHealth', 'iHappiness', 'iWorkerSpeedModifier', 'iFeatureProductionModifier',
                    'iGlobalTradeModifier', 'iGlobalForeignTradeModifier', 'iTradeMissionModifier', 'bGoodyTech', 'iPower')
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


def sentences(s):
    return len(re.findall(r'[.!?](\s|$)', s))


# ------------------------------------------------------------------ the plan (round-8 rows of thread CW)
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip())
            if d.get('thread') == 'CW' and d.get('round', '8') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CW technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
LAST = ORDER[-1]

# ------------------------------------------------------------------ texts
tf = os.path.join(CW, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CW_CIV4GameText.xml')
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
    if '  ' in v or v != v.strip():
        bad('%s holds a double space or stray blank' % k)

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

# a quotation must not be used by another staged batch (round 7's TA already had Smith's "Good roads")
own_quotes = dict((k, v.split('" - ')[0].strip('".')) for k, v in TXT.items() if k.endswith('_QUOTE'))
for f in glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    if os.path.normcase(os.path.abspath(f)) == os.path.normcase(os.path.abspath(tf)):
        continue
    other = io.open(f, encoding='utf-8', errors='replace').read()
    for k, q in own_quotes.items():
        core = q[:60]
        if core and core in other:
            bad('%s: the quotation is also used in %s' % (k, os.path.relpath(f, HZ)))

# ------------------------------------------------------------------ techs_CW.tsv
head, trows = tsv(os.path.join(CW, 'techs_CW.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CW.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CW.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not 2 <= len(r['flavors'].split(';')) <= 4:
        bad('%s needs two to four flavours' % r['type'])
    for eff in [x for x in r['effects'].split(';') if x.strip()]:
        if eff.split(':')[0] not in EFFECT_WHITELIST:
            bad('%s effect %s is not on the whitelist' % (r['type'], eff))
        if eff.startswith('bGoodyTech') and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
            bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote_source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CW, 'Modules', 'Horizons', 'Horizons_CW_CIV4BuildingInfos.xml')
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
space = 0
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CW technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    c = cats(bi)
    is_space = c != ['MAPCATEGORY_EARTH']
    if is_space:
        space += 1
        if not set(c) <= SPACE_CATS:
            bad('%s map categories %s: Earth, or the Moon / Mars surface only' % (t, c))
        if tech != LAST:
            bad('%s is a space building on %s; only the last technology serves the Moon and Mars' % (t, tech))
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
    elif g(bi, 'iHurryCostModifier') != '100':
        bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch CW' % (t, e.text))
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if is_space else 90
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
    if k != 'REG' and g(bi, 'iCostCountModifier') != '0':
        bad('%s wonder needs iCostCountModifier 0' % t)
    if bi.find(NS + 'FreePromoTypes') is not None and t != CAPSTONE:
        bad('%s carries FreePromoTypes; only the capstone does' % t)

techs = len(PLAN)
for k, want in (('REG', int(round(1.3 * techs))), ('WW', int(round(0.6 * techs))), ('NW', 1)):
    if count[k] < want:
        bad('quota: %d %s, the guide asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if PLAN[LAST]['era'] in ('NANOTECH', 'TRANSHUMAN', 'STELLAR') and space < 2:
    bad('the thread ends in %s: at least two buildings for space cities (guide 4.4)' % PLAN[LAST]['era'])

# capstone (guide 4.3)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone must never obsolete')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad("capstone needs two or three of the thread's ordinary buildings (found %d)" % len(need))
    if not all(b in BLD and kind(BLD[b]) == 'REG' for b, n in need):
        bad('capstone requires something that is not an ordinary building of the thread')
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone must carry exactly %s (found %s)' % (TRADITION, promos))
    tags = [c.tag[len(NS):] for c in cap]
    if 'FreePromoTypes' in tags and tags[tags.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
        bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
    for b, n in need:
        if b in BLD and g(BLD[b], 'ObsoleteTech') is None:
            pass
    # a capstone prerequisite must be reachable by the capstone's technology
    for b, n in need:
        if b in BLD and ORDER.index(g(BLD[b], 'PrereqTech')) > ORDER.index(g(cap, 'PrereqTech')):
            bad('capstone requires %s, which comes later than the capstone' % b)

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CW, 'art_CW.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CW.tsv header wrong')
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
    if sentences(r['brief']) < 2:
        bad('art %s %s: the brief needs two or three sentences' % (r['id'], r['kind']))

head, rrows = tsv(os.path.join(CW, 'rehome_CW.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CW.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why']:
        bad('rehome %s: no verdict, or forbidden' % r['type'])
    live = R['buildings'].get(r['type'])
    if live is None:
        bad('rehome %s: not a live building' % r['type'])
    elif live.get('tech') != r['old_tech']:
        bad('rehome %s: old_tech %s, the game has %s' % (r['type'], r['old_tech'], live.get('tech')))
    nm = (live or {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CW building has the same name' % r['type'])

head, grows = tsv(os.path.join(CW, 'gp_names_CW.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CW.tsv: header or count wrong')
existing = set()
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 2 and p[0] == 'greatperson-name':
        existing.add(p[2].lower())
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s not allowed' % (r['name'], r['unit']))
    if r['name'].lower() in existing:
        bad('gp name %s is in the game already' % r['name'])
hints = json.load(open(os.path.join(CW, 'hints_CW.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cw: %d buildings (%s; %d for the Moon / Mars), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), space, len(PLAN), len(P)))
sys.exit(1 if P else 0)
