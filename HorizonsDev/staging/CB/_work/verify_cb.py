# -*- coding: ascii -*-
"""Checker for Horizons batch CB (round 8, thread "the Brush"): rules of this batch the general validator cannot know.

    python verify_cb.py        -> prints every problem, then "verify_cb: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cb.py), so it also catches a stale or hand-edited output.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CB))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
CAPSTONE = 'BUILDING_HZ_CAPSTONE_BRUSH'
TRADITION = 'PROMOTION_HZ_TRADITION_BRUSH'
QUOTA = {'REG': (9, 11), 'WW': (4, 5), 'NW': (1, 2)}     # targets round(1.3 T), round(0.6 T), capstone (+1); one or two over is fine
P = []
# live buildings of the game INCLUDING rounds 1-7 of the pack (hz_refs.json covers the mod without the Horizons module)
LIVE = {}
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = ln.split('\t')
    if len(c) >= 10 and c[0] == 'building' and not c[9].strip():
        LIVE.setdefault(c[1], c[2])


def bad(msg):
    P.append(msg)


def tsv(path):
    lines = io.open(path, encoding='ascii').read().splitlines()
    head = lines[0].split('\t')
    return head, [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


def words(s):
    return len(s.split())


# ------------------------------------------------------------------ the plan (round-8 rows of thread CB)
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip())
            if d.get('thread') == 'CB' and d.get('round', '8') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CB technologies, expected 7' % len(PLAN))
ORDER_X = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
PLAN_NAMES = dict((t, d['name']) for t, d in PLAN.items())

# ------------------------------------------------------------------ schema order of BuildingInfo
raw = io.open(os.path.join(MOD, 'Assets', 'XML', 'Schema', 'C2C_CIV4BuildingsSchema.xml'), encoding='utf-8',
              errors='replace').read()
raw = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), raw, flags=re.S)
SCHEMA = re.findall(r'<element type="([A-Za-z0-9_]+)"',
                    re.search(r'<ElementType name="BuildingInfo".*?</ElementType>', raw, re.S).group(0))
SPOS = dict((t, i) for i, t in enumerate(SCHEMA))
# reviewer 2026-11-15: ConstructCondition is read by the DLL but missing from the schema's BuildingInfo list; the
# generator places it right after PrereqTech (as installed round-7 batches do)
SPOS.setdefault('ConstructCondition', SPOS['PrereqTech'] + 0.5)

# ------------------------------------------------------------------ texts
tf = os.path.join(CB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CB_CIV4GameText.xml')
rawt = open(tf, 'rb').read()
try:
    rawt.decode('ascii')
except UnicodeDecodeError:
    bad('GameText holds a non-ASCII byte')
TXT = {}
for t in ET.fromstring(rawt).iter(GNS + 'TEXT'):
    TXT[t.find(GNS + 'Tag').text] = t.find(GNS + 'English').text or ''
for k, v in TXT.items():
    for ch in '%<>&[]':
        if ch in v:
            bad('%s holds %r' % (k, ch))
    if '--' in v:
        bad('%s holds a double hyphen (long dash)' % k)
    if 'Ars Electronica' in v or 'laundry' in v.lower():
        bad('%s names a living organisation or tells the ZD story\'s anecdote' % k)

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
    # the technologies it leads to (live ones) are named in the pedia
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        if rt.startswith('TECH_HZ_'):
            continue
        nm = R['techs'].get(rt, {}).get('desc')
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CB.tsv
head, trows = tsv(os.path.join(CB, 'techs_CB.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CB.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CB.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if r['effects'].startswith('bGoodyTech') and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    if not r['quote_source'].strip():
        bad('%s quote without a source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CB, 'Modules', 'Horizons', 'Horizons_CB_CIV4BuildingInfos.xml')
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


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    # schema order of the top-level elements
    tags = [c.tag[len(NS):] for c in bi]
    for a, b2 in zip(tags, tags[1:]):
        if a not in SPOS or b2 not in SPOS:
            bad('%s: tag %s not in the BuildingInfo schema' % (t, a if a not in SPOS else b2))
        elif SPOS[a] >= SPOS[b2]:
            bad('%s: %s comes before %s against the schema order' % (t, a, b2))
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CB technology' % (t, tech))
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
    if bi.find(NS + 'VictoryPrereq') is not None or bi.find(NS + 'VictoryThresholds') is not None:
        bad('%s: no victory tags on a thread building' % t)
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            # live buildings of earlier rounds of the pack may be named; other round-8 batches may not
            if e.text not in LIVE:
                bad('%s names %s, which is neither a CB building nor a live building' % (t, e.text))
        if e.text and e.text.startswith('SPECIALIST_HZ_'):
            bad('%s uses a new specialist (only the Seal, Altar, Tale, Arena, Stage, Inn, Bell, Wall, Shadow threads)' % t)
        if e.text and e.text == 'PROPERTY_HZ_PREPAREDNESS':
            bad('%s carries Preparedness (not a Brush building)' % t)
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
    if k != 'NW' and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s: only the capstone carries the tradition promotion' % t)

for k, (lo, hi) in QUOTA.items():
    if not lo <= count[k] <= hi:
        bad('quota: %d %s, the thread asks for %d to %d' % (count[k], k, lo, hi))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)

# ------------------------------------------------------------------ the capstone (ROUND8_GUIDE 4.3)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('the capstone %s is missing' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone must never obsolete')
    if g(cap, 'bNeverCapture') != '1':
        bad('capstone needs bNeverCapture')
    for tag in ('ReplacementBuildings', 'ObsoletesToBuilding'):
        if cap.find(NS + tag) is not None:
            bad('capstone must not be replaced (%s)' % tag)
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    for b, n in need:
        if b not in BLD or kind(BLD[b]) != 'REG':
            bad('capstone requires %s, which is not an ordinary CB building' % b)
    if not any(b in BLD and kind(BLD[b]) == 'REG' and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    tech = g(cap, 'PrereqTech')
    if tech in ORDER_X and ORDER_X.index(tech) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % tech)
    promos = [e.text for e in cap.iter(NS + 'PromotionType')]
    if promos != [TRADITION]:
        bad('capstone must carry exactly %s (found %s)' % (TRADITION, promos))
    tags = [c.tag[len(NS):] for c in cap]
    if 'FreePromoTypes' in tags and tags[tags.index('FreePromoTypes') + 1:tags.index('FreePromoTypes') + 2] != ['MapCategoryTypes']:
        bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
    for t2 in PLAN:
        pass

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CB, 'art_CB.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CB.tsv header wrong')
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
        bad('art %s %s: brief of one sentence' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(CB, 'rehome_CB.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CB.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or not safe' % r['type'])
    if r['type'] not in LIVE:
        bad('rehome %s: not a live building' % r['type'])
    nm = LIVE.get(r['type'], '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CB building has the same name' % r['type'])
head, grows = tsv(os.path.join(CB, 'gp_names_CB.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CB.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET',
                         'UNIT_GREAT_ENGINEER', 'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL',
                         'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY', 'UNIT_GREAT_DETECTIVE'):
        bad('gp %s: unit %s not allowed' % (r['name'], r['unit']))
    if not re.search(r'1\d{3}|\d{3}', r['note']):
        bad('gp %s: note without dates' % r['name'])
hints = json.load(open(os.path.join(CB, 'hints_CB.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cb: %d buildings (%s), %d technologies, %d text keys, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN), len(TXT), len(P)))
sys.exit(1 if P else 0)
