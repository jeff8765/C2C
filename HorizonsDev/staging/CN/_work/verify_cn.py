# -*- coding: ascii -*-
"""Checker for Horizons batch CN (round 8, thread "the Mind"): rules of this batch the general validator cannot know.

    python verify_cn.py        -> prints every problem, then "verify_cn: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_cn.py), so it also catches a stale or hand-edited output.
Rules: ROUND8_GUIDE 1.2-1.4, 3, 4.1-4.6, 14, 15; ROUND7_GUIDE "Your technologies" / "Buildings and wonders";
content\\r8\\DECISIONS_R8.md (texts independent of the plan's arrows; accented letters as numeric entities).
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CN = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CN))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
LIVE_TYPES = set(R['types'])
# hz_refs.json is the core game; the installed pack (rounds 1-7) lives in Assets\Modules\Horizons
_HZMOD = os.path.join(os.path.dirname(HZ), 'Assets', 'Modules', 'Horizons')
for _f in os.listdir(_HZMOD):
    if _f.endswith('BuildingInfos.xml'):
        _s = io.open(os.path.join(_HZMOD, _f), encoding='utf-8', errors='replace').read()
        LIVE_TYPES.update(re.findall(r'<Type>(BUILDING_HZ_\w+)</Type>', re.sub(r'<!--.*?-->', '', _s, flags=re.S)))
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
SPACE = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
         'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']
CAPSTONE = 'BUILDING_HZ_CAPSTONE_MIND'
TRADITION = 'PROMOTION_HZ_TRADITION_MIND'
GP_UNITS = {'UNIT_SCIENTIST', 'UNIT_MERCHANT', 'UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_PROPHET', 'UNIT_GREAT_ENGINEER',
            'UNIT_GREAT_GENERAL', 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_ADMIRAL', 'UNIT_GREAT_HUNTER', 'UNIT_GREAT_SPY',
            'UNIT_GREAT_DETECTIVE'}
# subjects other batches own (guide 4.6, plan): a CN building must not take them
FOREIGN = re.compile(r'\b(chess|go board|backgammon|deep blue|alphago|translat|dictionar|museum of|archive|bioethic|'
                     r'existential risk|alignment|asilomar conference|zoo|kennel|guide dog|paralympic|kindergarten)\b', re.I)
# anecdotes told by batch ZG's stories of this thread (DECISIONS_R8 5: a thread's pedia drops them)
STORY_MARKS = re.compile(r'(Hannah Mills|banquet hall|crushed|talking cure|Pappenheim|Anna O|confided|secretary|'
                         r'Great Gatsby|37 percent|electrodes implanted)', re.I)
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
            if d['thread'] == 'CN' and d.get('round') == '8')
T = len(PLAN)
if T != 9:
    bad('plan holds %d CN technologies, expected 9' % T)
ORDER = sorted(PLAN, key=lambda x: (float(PLAN[x]['x_new']), float(PLAN[x]['y'])))

# ------------------------------------------------------------------ texts
tf = os.path.join(CN, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CN_CIV4GameText.xml')
raw = open(tf, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    bad('GameText holds a non-ASCII byte')
if re.search(rb'&(?!#[0-9]+;)', raw):
    bad('GameText holds an ampersand that is not a numeric entity')
TXT = {}
for t in ET.fromstring(raw).iter(GNS + 'TEXT'):
    k = t.find(GNS + 'Tag').text
    if k in TXT:
        bad('text key %s defined twice' % k)
    TXT[k] = t.find(GNS + 'English').text or ''
for k, v in TXT.items():
    for ch in '%<>&[]':
        if ch in v:
            bad('%s holds %r' % (k, ch))
    if '--' in v:
        bad('%s holds a double hyphen (long dash)' % k)
    if '  ' in v:
        bad('%s holds a double space' % k)
    if any(ord(c) > 255 for c in v):
        bad('%s holds a character outside Latin-1' % k)
    if STORY_MARKS.search(v):
        bad('%s tells an anecdote of a ZG story (%s)' % (k, STORY_MARKS.search(v).group(0)))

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
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        if rt.startswith('TECH_HZ_'):
            continue
        nm = R['techs'].get(rt, {}).get('desc')
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            # DECISIONS_R8 6: texts must not depend on the arrows of the plan - information only
            print('info: %s pedia does not name the technology it now leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_CN.tsv
head, trows = tsv(os.path.join(CN, 'techs_CN.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_CN.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_CN.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > T // 3:
    bad('more than a third of the technologies carry a direct effect')
WHITELIST = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|iFeatureProductionModifier:'
                       r'(1\d|2[0-5])|iGlobalTradeModifier:5|iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:'
                       r'(1\d|2[0-5])|bGoodyTech:1)$')
for r in trows:
    if r['effects'] and not WHITELIST.match(r['effects']):
        bad('%s effect %s not on the whitelist' % (r['type'], r['effects']))
    if r['effects'] == 'bGoodyTech:1' and PLAN[r['type']]['era'] not in ('PREHISTORIC', 'ANCIENT', 'CLASSICAL'):
        bad('%s bGoodyTech only for Prehistoric to Classical' % r['type'])
    fl = dict(x.split(':') for x in r['flavors'].split(';'))
    if not 2 <= len(fl) <= 4 or any(not 1 <= int(v) <= 10 for v in fl.values()):
        bad('%s flavours: two to four, values 1-10' % r['type'])
    if int(fl.get('FLAVOR_MILITARY', 0)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s has no quote source' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(CN, 'Modules', 'Horizons', 'Horizons_CN_CIV4BuildingInfos.xml')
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


def is_space(bi):
    return [c.text for c in bi.find(NS + 'MapCategoryTypes')] == SPACE


count = {'REG': 0, 'WW': 0, 'NW': 0}
unlock = dict((t, 0) for t in PLAN)
names = {}
nspace = 0
for t, bi in BLD.items():
    k = kind(bi)
    count[k] += 1
    nm = TXT.get('TXT_KEY_' + t, '')
    if nm in names:
        bad('%s and %s share the name %r' % (t, names[nm], nm))
    names[nm] = t
    m = FOREIGN.search(nm + ' ' + TXT.get('TXT_KEY_' + t + '_STRATEGY', ''))
    if m:
        bad('%s touches a subject another batch owns (%s)' % (t, m.group(0)))
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a CN technology' % (t, tech))
        continue
    if k == 'REG':
        unlock[tech] += 1
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * {'REG': 1, 'NW': 2, 'WW': 6}[k]
    if int(g(bi, 'iCost')) != want:
        bad('%s iCost %s, cost table at cost column %s says %d' % (t, g(bi, 'iCost'), PLAN[tech]['cost_col'], want))
    cats = [c.text for c in bi.find(NS + 'MapCategoryTypes')]
    if is_space(bi):
        nspace += 1
        if g(bi, 'iHurryCostModifier') != '10000':
            bad('%s space building needs iHurryCostModifier 10000' % t)
        if k == 'REG' and g(bi, 'iConquestProb') != '66':
            bad('%s space building: iConquestProb 66' % t)
        if PLAN[tech]['era'] not in ('INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'STELLAR'):
            bad('%s space building on an early technology' % t)
    else:
        if cats != ['MAPCATEGORY_EARTH']:
            bad('%s must be an Earth building or a Sol-wide space building' % t)
        if g(bi, 'iHurryCostModifier') != '100':
            bad('%s iHurryCostModifier must be 100 (Earth)' % t)
    if (k != 'REG') != (bi.find(NS + 'MovieDefineTag') is not None):
        bad('%s MovieDefineTag only (and always) on wonders' % t)
    # references to other new buildings: own batch, or live (installed rounds 1-7)
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD and e.text not in LIVE_TYPES:
            bad('%s names %s, which is neither a CN building nor a live one' % (t, e.text))
        if e.text and e.text.startswith('SPECIALIST_HZ_'):
            bad('%s uses a new specialist (only Seal/Altar/Tale/Arena/Stage/Inn/Bell/Wall/Shadow may)' % t)
        if e.text == 'PROPERTY_HZ_PREPAREDNESS':
            bad('%s is a Preparedness source (only Bell/Wall/Shadow/Cloud/Home may)' % t)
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
    # population gate: iPrereqPopulation, or (reviewer 2026-11-15, round-7 finding 9) the one-time ConstructCondition
    # Greater ATTRIBUTE_POPULATION form for wonders that heal or feed
    cc = bi.find(NS + 'ConstructCondition')
    if k == 'WW' and g(bi, 'iPrereqPopulation') is None and (cc is None or 'ATTRIBUTE_POPULATION' not in
                                                             ''.join(cc.itertext())):
        bad('%s World Wonder without a population gate' % t)
    if t != CAPSTONE and bi.find(NS + 'FreePromoTypes') is not None:
        bad('%s carries a free promotion (only the capstone may)' % t)
    if bi.find(NS + 'VictoryPrereq') is not None or bi.find(NS + 'VictoryThresholds') is not None:
        bad('%s carries a victory tag' % t)

quota = {'REG': int(round(1.3 * T)), 'WW': int(round(0.6 * T)), 'NW': 2}
for k, want in sorted(quota.items()):
    if count[k] != want:
        bad('quota: %d %s, guide 4.1 asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)
if nspace < 2:
    bad('only %d buildings for space cities; a thread ending in Nanotech needs at least two (guide 4.4)' % nspace)

# capstone (guide 4.3, ROUND7 rule 7)
cap = BLD.get(CAPSTONE)
if cap is None:
    bad('the capstone %s is missing' % CAPSTONE)
else:
    if kind(cap) != 'NW':
        bad('capstone must be a National Wonder')
    if g(cap, 'ObsoleteTech') is not None:
        bad('capstone must never obsolete')
    kids = [c.tag.replace(NS, '') for c in cap]
    promos = [p.text for p in cap.iter(NS + 'PromotionType')]
    if promos and promos != [TRADITION]:
        bad('capstone promotions %s, must be exactly %s' % (promos, TRADITION))
    if promos and kids.index('FreePromoTypes') + 1 != kids.index('MapCategoryTypes'):
        bad('FreePromoTypes must stand immediately before MapCategoryTypes')
    if not promos:
        bad('capstone without the tradition promotion (USE_TRADITION off?)')
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if any(b not in BLD or kind(BLD[b]) != 'REG' for b, n in need):
        bad('capstone requires something that is not an ordinary CN building')
    if not any(b in BLD and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    if ORDER.index(g(cap, 'PrereqTech')) < 3:
        bad('capstone sits on an early technology of the thread (%s)' % g(cap, 'PrereqTech'))

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(CN, 'art_CN.tsv'))
if head != ['id', 'kind', 'subject', 'brief']:
    bad('art_CN.tsv header wrong')
have = set((r['id'], r['kind']) for r in arows)
for r in arows:
    if words(r['brief']) < 20:
        bad('art %s %s: brief too short for a painter' % (r['id'], r['kind']))
    if '&' in r['subject'] or '&' in r['brief']:
        bad('art %s %s: write accented names plain in the art table' % (r['id'], r['kind']))
for t in PLAN:
    if ('hz_tech_' + t[8:].lower(), 'icon') not in have:
        bad('art: no icon for %s' % t)
for t, bi in BLD.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in have:
        bad('art: no icon for %s' % t)
    if kind(bi) != 'REG' and (i, 'splash') not in have:
        bad('art: no splash for %s' % t)
head, rrows = tsv(os.path.join(CN, 'rehome_CN.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why'] or 'RISKY' in r['why']:
        bad('rehome %s: no verdict, or not safe' % r['type'])
    if r['type'] == 'BUILDING_HZ_ALPHAGO_MATCH':
        bad('the AlphaGo Match is re-homed by batch CA')
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a CN building has the same name' % r['type'])
head, grows = tsv(os.path.join(CN, 'gp_names_CN.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_CN.tsv: header or count wrong')
for r in grows:
    if r['unit'] not in GP_UNITS:
        bad('great person %s: unit %s not allowed' % (r['name'], r['unit']))
    if not re.search(r'\d{4}-\d{4}', r['note']):
        bad('great person %s: life dates missing (nobody living)' % r['name'])
hints = json.load(open(os.path.join(CN, 'hints_CN.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_cn: %d buildings (%s; %d for space cities), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), nspace, T, len(P)))
sys.exit(1 if P else 0)
