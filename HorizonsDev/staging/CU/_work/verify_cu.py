# -*- coding: ascii -*-
"""Checker for Horizons batch CU (round 8, thread "the Bell"): rules of this batch the general validator cannot know.

    python verify_cu.py        -> prints every problem, then "verify_cu: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cu.py), so it also catches a stale or hand-edited output. It detects from the
building file whether the Preparedness / tradition switches were on and checks the matching rules.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CU = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CU))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
         'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC']
PREP = 'PROPERTY_HZ_PREPAREDNESS'
WARDEN = 'SPECIALIST_HZ_WARDEN'
CAP = 'BUILDING_HZ_CAPSTONE_BELL'
TRADITION = 'PROMOTION_HZ_TRADITION_BELL'
# imagined future buildings: ROUND3_GUIDE allows 60-110 words of plausible description
EXTRAPOLATED = ('BUILDING_HZ_FLARE_WATCH_STATION', 'BUILDING_HZ_DEEP_REFUGE', 'BUILDING_HZ_REFUGE_BIOME')
EFFECT_OK = ('iTradeRoutes:1', 'iHealth:1', 'iHappiness:1', 'iWorkerSpeedModifier:5', 'iWorkerSpeedModifier:10',
             'iGlobalTradeModifier:5', 'iGlobalForeignTradeModifier:5', 'iGlobalForeignTradeModifier:10')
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


# ------------------------------------------------------------------ the plan
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip())
            if d.get('thread') == 'CU' and d.get('round') == '8')
if len(PLAN) != 8:
    bad('plan holds %d CU technologies, expected 8' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))

# ------------------------------------------------------------------ texts
tf = os.path.join(CU, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CU_CIV4GameText.xml')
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
    if not s or words(s) > 60 or sentences(s) > 2:
        bad('%s strategy must be one or two sentences' % t)
    # the pedia names the live technology this one now leads to (round-8 technologies are other threads' business)
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        if rt.startswith('TECH_HZ_'):
            nm = None
            for l2 in lines[1:]:
                d2 = dict(zip(ph, l2.split('\t')))
                if d2.get('type') == rt:
                    nm = d2.get('name')
        else:
            nm = R['techs'].get(rt, {}).get('desc')
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CU.tsv
head, trows = tsv(os.path.join(CU, 'techs_CU.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CU.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CU.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    m = re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors'])
    if m and int(m.group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not 2 <= len(r['flavors'].split(';')) <= 4:
        bad('%s needs two to four flavours' % r['type'])
    if r['effects'].strip() and r['effects'].strip() not in EFFECT_OK:
        bad('%s effect %s is not on the whitelist' % (r['type'], r['effects']))
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CU, 'Modules', 'Horizons', 'Horizons_CU_CIV4BuildingInfos.xml')
root = ET.parse(bf).getroot()
BLD = {}
for bi in root.iter(NS + 'BuildingInfo'):
    BLD[bi.find(NS + 'Type').text] = bi
LIVE = R['buildings']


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


def is_space(bi):
    return cats(bi) == SPACE


prep_on = any(s.find(NS + 'PropertyType').text == PREP for bi in BLD.values() for s in bi.iter(NS + 'PropertySource'))
trad_on = BLD.get(CAP) is not None and BLD[CAP].find(NS + 'FreePromoTypes') is not None

count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
prep_b, warden_b, n_space = {}, {}, 0
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CU technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    space = is_space(bi)
    n_space += space
    if not space and cats(bi) != ['MAPCATEGORY_EARTH']:
        bad('%s map categories are neither Earth nor the space list: %s' % (t, cats(bi)))
    if g(bi, 'iHurryCostModifier') != ('10000' if space else '100'):
        bad('%s iHurryCostModifier must be %s' % (t, '10000 (space)' if space else '100 (Earth)'))
    if space and k != 'REG':
        bad('%s: space wonders are not planned in this batch' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_') and e.tag != NS + 'Type' and e.text not in BLD and e.text not in LIVE:
            bad('%s names %s, which is neither a CU building nor a live one' % (t, e.text))
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD and e.text in LIVE:
            bad('%s names the pack building %s (only own batch or core buildings)' % (t, e.text))
    if g(bi, 'ObsoleteTech') is not None or bi.find(NS + 'ReplacementBuildings') is not None:
        bad('%s: nothing in this batch obsoletes or is replaced' % t)
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo, hi = (60, 110) if t in EXTRAPOLATED else (90, 160)
    if not lo <= n <= hi:
        bad('%s pedia has %d words (%d-%d)' % (t, n, lo, hi))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if sentences(s) > 4:
        bad('%s strategy is too long' % t)
    if k == 'WW' and (g(bi, 'iConquestProb') != '100' or g(bi, 'bNukeImmune') != '1'):
        bad('%s World Wonder needs iConquestProb 100 and bNukeImmune' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if k == 'REG' and g(bi, 'iConquestProb') != ('66' if space else '75'):
        bad('%s ordinary building iConquestProb' % t)
    # Preparedness (preparedness_block.md section 1)
    pms = bi.findall(NS + 'PropertyManipulators')
    if len(pms) > 1:
        bad('%s has more than one PropertyManipulators block' % t)
    for src in bi.iter(NS + 'PropertySource'):
        if src.find(NS + 'PropertyType').text == PREP:
            amt = src.find(NS + 'iAmountPerTurn').text
            if amt not in ('2', '5', '10'):
                bad('%s Preparedness amount %s is not 2 / 5 / 10' % (t, amt))
            if src.find(NS + 'GameObjectType') is not None or src.find(NS + 'RelationType') is not None:
                bad('%s Preparedness source carries an object or relation type' % t)
            if src.find(NS + 'PropertySourceType').text != 'PROPERTYSOURCE_CONSTANT':
                bad('%s Preparedness source is not constant' % t)
            prep_b[t] = int(amt)
    if any(c.tag == NS + 'PropertyPropagator' for c in bi.iter()):
        bad('%s has a property propagator' % t)
    if prep_on and t in prep_b and 'Preparedness' not in s:
        bad('%s is a source but its strategy does not say so' % t)
    if not prep_on and 'Preparedness' in s:
        bad('%s strategy names Preparedness although the switch is off' % t)
    for sc in bi.iter(NS + 'SpecialistCount'):
        if sc.find(NS + 'SpecialistType').text == WARDEN:
            warden_b[t] = int(sc.find(NS + 'iSpecialistCount').text)
    if k == 'WW' and t in prep_b:
        bad('%s: World Wonders carry no Preparedness source in this batch' % t)

for k, want in (('REG', 10), ('WW', 5), ('NW', 2)):
    if count[k] != want:
        bad('quota: %d %s, the guide (4.1, T = 8) asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if n_space < 2:
    bad('only %d space buildings; a thread ending in Nanotech needs at least two (guide 4.4)' % n_space)
if prep_on:
    if len(prep_b) < 6:
        bad('Preparedness sources on %d buildings; the brief asks for at least six' % len(prep_b))
    large = sorted(t for t, a in prep_b.items() if a == 10)
    if any(kind(BLD[t]) != 'NW' for t in large) or len(large) > 2:
        bad('large Preparedness sources only on the great institutions (the two National Wonders): %s' % large)
    if not any(is_space(BLD[t]) for t in prep_b):
        bad('no Preparedness source with space map categories (preparedness_block.md asks for one)')
if not 3 <= len(warden_b) <= 4 or any(not 1 <= n <= 2 for n in warden_b.values()):
    bad('Civil Warden slots: %s (three or four buildings, one or two each)' % warden_b)

# capstone (guide 4.3): requires own ordinary buildings (one never obsolete), strengthens exactly those
cap = BLD.get(CAP)
if cap is None or kind(cap) != 'NW':
    bad('%s missing or not a National Wonder' % CAP)
else:
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3 or any(b not in BLD or kind(BLD[b]) != 'REG' for b, n in need):
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %s)' % need)
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    if any(is_space(BLD[b]) for b, n in need if b in BLD):
        bad('capstone requires a space building (an Earth-only empire could never build it)')
    if any(g(BLD[b], 'bWater') == '1' for b, n in need if b in BLD):
        bad('capstone requires a coastal building (a landlocked empire could never build it)')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingHappinessChange'))
    strong |= set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread')
    if g(cap, 'ObsoleteTech') is not None or cap.find(NS + 'ReplacementBuildings') is not None:
        bad('capstone must never obsolete or be replaced')
    if is_space(cap) or g(cap, 'bWater') == '1':
        bad('capstone must be buildable by every empire')
    kids = [c.tag[len(NS):] for c in cap]
    if trad_on:
        promos = [p.text for p in cap.iter(NS + 'PromotionType')]
        if promos != [TRADITION]:
            bad('capstone FreePromoTypes %s, expected exactly %s' % (promos, TRADITION))
        i = kids.index('FreePromoTypes')
        if kids[i + 1] != 'MapCategoryTypes':
            bad('capstone FreePromoTypes is not immediately before MapCategoryTypes (guide 4.3)')
    if 'FreePromotionCondition' in kids or 'bApplyFreePromotionOnMove' in kids:
        bad('capstone: no promotion condition and no apply-on-move (capstone_tag_NT.md)')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CU, 'art_CU.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CU.tsv header wrong')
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
    if words(r['brief']) < 20:
        bad('art brief for %s %s is too short' % (r['id'], r['kind']))
head, rrows = tsv(os.path.join(CU, 'rehome_CU.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CU.tsv header wrong')


def installed_pack_buildings():
    """Type -> {'tech', 'name'} of the pack's INSTALLED buildings (hz_refs.json holds the core only); read-only."""
    out = {}
    d = os.path.join(os.path.dirname(HZ), 'Assets', 'Modules', 'Horizons')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.endswith('_CIV4BuildingInfos.xml') or f.startswith('zDepend'):
            continue
        try:
            r = ET.parse(os.path.join(d, f)).getroot()
        except ET.ParseError:
            continue
        for bi in r.iter(NS + 'BuildingInfo'):
            ty = bi.find(NS + 'Type')
            pt = bi.find(NS + 'PrereqTech')
            if ty is not None:
                out[ty.text] = {'tech': pt.text if pt is not None else None,
                                'name': {'BUILDING_HZ_LAZZARETTO_VECCHIO': 'Lazzaretto Vecchio',
                                         'BUILDING_HZ_LUNAR_ARK': 'The Lunar Ark'}.get(ty.text, '')}
    return out


PACK = installed_pack_buildings()
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or forbidden / risky' % r['type'])
    lb = LIVE.get(r['type']) or PACK.get(r['type'])
    if lb is None:
        bad('rehome %s is not a live building' % r['type'])
    elif lb.get('tech') != r['old_tech']:
        bad('rehome %s: old_tech %s, live tech %s' % (r['type'], r['old_tech'], lb.get('tech')))
    nm = (lb or {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CU building has the same name' % r['type'])
head, grows = tsv(os.path.join(CU, 'gp_names_CU.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CU.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s not allowed' % (r['name'], r['unit']))
    if not re.search(r'\d{3,4}', r['note']):
        bad('gp name %s: the note gives no dates' % r['name'])
hints = json.load(open(os.path.join(CU, 'hints_CU.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cu: %d buildings (%s), %d space, %d technologies, Preparedness %s on %d buildings, Civil Warden slots on '
      '%d, tradition %s, %d problems' % (
          len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), n_space, len(PLAN),
          'on' if prep_on else 'off', len(prep_b), len(warden_b), 'on' if trad_on else 'off', len(P)))
sys.exit(1 if P else 0)
