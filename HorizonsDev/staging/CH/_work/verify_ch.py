# -*- coding: ascii -*-
"""Checker for Horizons batch CH (round 8, thread "the Shadow"): rules of this batch the general validator cannot know.

    python verify_ch.py        -> prints every problem, then "verify_ch: ... N problems"; exit code 1 if any

Reads the GENERATED files (not the table of gen_ch.py), so it also catches a stale or hand-edited output. From
gen_ch.py it takes only the two switches (USE_PREPAREDNESS, USE_TRADITION) and the space category list.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CH))
sys.path.insert(0, HERE)
import gen_ch  # noqa: E402  (switches only)

R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
P = []
CAPSTONE = 'BUILDING_HZ_CAPSTONE_SHADOW'
TRADITION = 'PROMOTION_HZ_TRADITION_SHADOW'
PREP = 'PROPERTY_HZ_PREPAREDNESS'
WARDEN = 'SPECIALIST_HZ_WARDEN'
QUOTA = {'REG': 9, 'WW': 4, 'NW': 2}      # round(1.3 x 7), round(0.6 x 7), capstone + one famous institution
ADVISORS = ('ADVISOR_ECONOMY', 'ADVISOR_SCIENCE', 'ADVISOR_MILITARY', 'ADVISOR_CULTURE', 'ADVISOR_RELIGION',
            'ADVISOR_GROWTH')
GP_UNITS = ('UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE')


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
            if d['thread'] == 'CH' and d.get('round') == '8')
if len(PLAN) != 7:
    bad('plan holds %d CH technologies, expected 7' % len(PLAN))
ORDER = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))

# ------------------------------------------------------------------ texts
tf = os.path.join(CH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CH_CIV4GameText.xml')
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
    # neighbours named in the pedia: live technologies it grows from and leads to
    neigh = [x.split(':')[0] for x in (row['or'] + ' ' + row['and'] + ' ' + row['required_by']).replace(';', ' ').split()]
    for rt in neigh:
        if rt.startswith('TECH_HZ_'):
            continue
        nm = R['techs'].get(rt, {}).get('desc')
        if nm and nm not in pedia:
            bad('%s pedia does not name its neighbour %s (%s)' % (t, rt, nm))

# ------------------------------------------------------------------ techs_CH.tsv
head, trows = tsv(os.path.join(CH, 'techs_CH.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CH.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CH.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    if r['advisor'] not in ADVISORS:
        bad('%s advisor %s' % (r['type'], r['advisor']))
    fl = [x.split(':') for x in r['flavors'].split(';') if x]
    if not 2 <= len(fl) <= 4 or any(not 1 <= int(v) <= 10 for k, v in fl):
        bad('%s needs two to four flavours of 1-10' % r['type'])
    if any(k == 'FLAVOR_MILITARY' and int(v) > 3 for k, v in fl):
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if len(r['quote_source']) < 20:
        bad('%s quote_source missing' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CH, 'Modules', 'Horizons', 'Horizons_CH_CIV4BuildingInfos.xml')
root = ET.parse(bf).getroot()
BLD = {}
for bi in root.iter(NS + 'BuildingInfo'):
    t = bi.find(NS + 'Type').text
    if t in BLD:
        bad('%s defined twice' % t)
    BLD[t] = bi


def g(bi, tag):
    e = bi.find(NS + tag)
    return e.text if e is not None else None


# frozen cost columns of live technologies (for AND technologies; reviewer r8-rev-threads-3)
AND_COLS = {}
for _ln in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    _p = _ln.split('\t')
    if len(_p) > 1 and _p[1].isdigit():
        AND_COLS[_p[0]] = int(_p[1])


# pack buildings installed in the live game (rounds 1-7; tools\hz_refs.json lists the mod's own buildings only)
INSTALLED = set()
_hdir = os.path.join(os.path.dirname(HZ), 'Assets', 'Modules', 'Horizons')
for _f in os.listdir(_hdir):
    if _f.endswith('BuildingInfos.xml') and not _f.startswith('zDepend'):
        INSTALLED.update(re.findall(r'<Type>(BUILDING_HZ_\w+)</Type>', io.open(os.path.join(_hdir, _f), encoding='utf-8',
                                                                              errors='replace').read()))


def kind(bi):
    if g(bi, 'iMaxGlobalInstances') == '1':
        return 'WW'
    if g(bi, 'iMaxPlayerInstances') == '1':
        return 'NW'
    return 'REG'


def cats(bi):
    return [c.text for c in bi.find(NS + 'MapCategoryTypes')]


def is_space(bi):
    return cats(bi) != ['MAPCATEGORY_EARTH']


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
names = {}
prep, warden, space = {}, {}, []
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    nm = TXT.get('TXT_KEY_' + t)
    if nm in names:
        bad('%s and %s share the name %r' % (t, names[nm], nm))
    names[nm] = t
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CH technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    col = int(PLAN[tech]['cost_col'])
    tt = bi.find(NS + 'TechTypes')        # an AND technology: priced at the later column (as hz_validate.py does)
    if tt is not None:
        for c in tt:
            col = max(col, AND_COLS.get(c.text, 0))
    want = COST_BASE[col] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), col, want))
    c = cats(bi)
    if c == ['MAPCATEGORY_EARTH']:
        if g(bi, 'iHurryCostModifier') != '100':
            bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    elif c == gen_ch.SPACE:
        space.append(t)
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s iHurryCostModifier must be 10000 (space)' % t)
        if k == 'REG' and g(bi, 'iConquestProb') != '66':
            bad('%s space building: iConquestProb 66' % t)
    else:
        bad('%s map categories must be Earth alone or the seven space categories: %s' % (t, c))
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    if g(bi, 'ArtDefineTag') != 'ART_DEF_' + t:
        bad('%s ArtDefineTag' % t)
    # references to pack buildings: own batch, or a live (installed) one
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD and e.text != t:
            if e.text not in INSTALLED:
                bad('%s names %s, which is neither a CH building nor an installed one' % (t, e.text))
    # property manipulators: one block, Preparedness only as a constant source of 2 / 5 / 10, no object type
    pms = bi.findall(NS + 'PropertyManipulators')
    if len(pms) > 1:
        bad('%s has %d PropertyManipulators blocks (the reader takes the first only)' % (t, len(pms)))
    for src in bi.iter(NS + 'PropertySource'):
        if g(src, 'PropertyType') == PREP:
            if g(src, 'PropertySourceType') != 'PROPERTYSOURCE_CONSTANT' or src.find(NS + 'GameObjectType') is not None \
                    or src.find(NS + 'RelationType') is not None:
                bad('%s Preparedness source not in the block of preparedness_block.md' % t)
            a = int(g(src, 'iAmountPerTurn'))
            if a not in (2, 5, 10):
                bad('%s Preparedness %d (2, 5 or 10 only)' % (t, a))
            prep[t] = a
    for sc in bi.iter(NS + 'SpecialistCount'):
        if g(sc, 'SpecialistType') == WARDEN:
            n = int(g(sc, 'iSpecialistCount'))
            if not 1 <= n <= 2:
                bad('%s Civil Warden slots %d (one or two)' % (t, n))
            warden[t] = n
    # texts
    for suf in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + suf not in TXT:
            bad('%s text %s missing' % (t, suf or 'name'))
    n = words(TXT.get('TXT_KEY_' + t + '_PEDIA', ''))
    lo = 60 if is_space(bi) else 90
    if not lo <= n <= 160:
        bad('%s pedia has %d words (%d-160)' % (t, n, lo))
    s = TXT.get('TXT_KEY_' + t + '_STRATEGY', '')
    if re.search(r'\d', s):
        bad('%s strategy quotes a number' % t)
    if sentences(s) > 3:
        bad('%s strategy is too long' % t)
    if k == 'WW' and (g(bi, 'iConquestProb') != '100' or g(bi, 'bNukeImmune') != '1'):
        bad('%s World Wonder needs iConquestProb 100 and bNukeImmune' % t)
    if k == 'NW' and g(bi, 'bNeverCapture') != '1':
        bad('%s National Wonder needs bNeverCapture' % t)
    if t != CAPSTONE and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s carries FreePromoTypes (only the capstone may)' % t)

for k, want in QUOTA.items():
    if count[k] != want:
        bad('quota: %d %s, the thread asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if len(space) < 2:
    bad('only %d buildings for space cities (guide 4.4: at least two for a thread that reaches Nanotech)' % len(space))
if gen_ch.USE_PREPAREDNESS:
    if len(prep) < 4:
        bad('Preparedness sources on %d buildings (guide 3.4: at least four)' % len(prep))
    if sum(1 for a in prep.values() if a == 10) > 2:
        bad('more than two large Preparedness sources')
    for t, a in prep.items():
        if a == 10 and kind(BLD[t]) == 'REG':
            bad('%s: a large source on an ordinary building' % t)
elif prep:
    bad('USE_PREPAREDNESS is off but %d sources were written' % len(prep))
if not 2 <= len(warden) <= 3:
    bad('Civil Warden slots on %d buildings (guide 3.3: two or three)' % len(warden))

# capstone: fixed Type, requires own ordinary buildings (one never obsolete), strengthens exactly those, tradition
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('no %s' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone is not a National Wonder')
    for tag in ('ObsoleteTech', 'ReplacementBuildings', 'ObsoletesToBuilding'):
        if cap.find(NS + tag) is not None:
            bad('capstone has %s' % tag)
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3 or any(b not in BLD or kind(BLD[b]) != 'REG' for b, n in need):
        bad('capstone needs two or three of the thread\'s own ordinary buildings: %s' % need)
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))
    kids = [c.tag[len(NS):] for c in cap]
    if gen_ch.USE_TRADITION:
        fp = [p.text for p in cap.iter(NS + 'PromotionType')]
        if fp != [TRADITION]:
            bad('capstone FreePromoTypes %s, expected exactly %s' % (fp, TRADITION))
        if 'FreePromoTypes' not in kids or kids[kids.index('FreePromoTypes') + 1] != 'MapCategoryTypes':
            bad('capstone: FreePromoTypes must stand immediately before MapCategoryTypes')
        if cap.find(NS + 'FreePromoTypes/' + NS + 'FreePromoType/' + NS + 'FreePromotionCondition') is not None:
            bad('capstone: no FreePromotionCondition')
    elif 'FreePromoTypes' in kids:
        bad('USE_TRADITION is off but the capstone carries FreePromoTypes')
    if gen_ch.USE_PREPAREDNESS and prep.get(CAPSTONE) != 10:
        bad('capstone should carry the large Preparedness source')

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CH, 'art_CH.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CH.tsv header wrong')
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
head, rrows = tsv(os.path.join(CH, 'rehome_CH.tsv'))
if head != ['type', 'kind', 'old_tech', 'new_tech', 'why']:
    bad('rehome_CH.tsv header wrong')
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or risky / forbidden' % r['type'])
    live = R['buildings'].get(r['type'], {})
    if not live.get('live'):
        bad('rehome %s is not a live building' % r['type'])
    elif live.get('tech') != r['old_tech']:
        bad('rehome %s: old_tech %s, live %s' % (r['type'], r['old_tech'], live.get('tech')))
    nm = live.get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CH building has the same name' % r['type'])
head, grows = tsv(os.path.join(CH, 'gp_names_CH.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CH.tsv: header or count wrong')
taken = set()
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 2 and p[0] == 'greatperson-name':
        taken.add(p[2].lower())
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('gp name %s: unit %s' % (r['name'], r['unit']))
    if r['name'].lower() in taken:
        bad('gp name %s is in the game already' % r['name'])
hints = json.load(open(os.path.join(CH, 'hints_CH.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_ch: %d buildings (%s), %d technologies, %d space, %d Preparedness sources, %d Warden buildings, '
      '%d re-homes, %d problems' % (
          len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN), len(space), len(prep),
          len(warden), len(rrows), len(P)))
sys.exit(1 if P else 0)
