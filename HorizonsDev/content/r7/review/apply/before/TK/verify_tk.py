# -*- coding: ascii -*-
"""Checker for Horizons batch TK (round 7, thread "the Hour"): rules of this batch the general validator cannot know.

    python verify_tk.py        -> prints every problem, then "verify_tk: N problems"; exit code 1 if any

Reads the GENERATED files (not gen_tk.py), so it also catches a stale or hand-edited output.
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TK = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TK))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
GNS = '{http://www.firaxis.com}'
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
lines = io.open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8').read().splitlines()
ph = lines[0].split('\t')
PLAN = dict((d['type'], d) for d in (dict(zip(ph, l.split('\t'))) for l in lines[1:] if l.strip()) if d['thread'] == 'TK')
if len(PLAN) != 5:
    bad('plan holds %d TK technologies, expected 5' % len(PLAN))

# ------------------------------------------------------------------ texts
tf = os.path.join(TK, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TK_CIV4GameText.xml')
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
    # neighbours named in the pedia: every technology that now requires this one
    for req in row['required_by'].split():
        rt = req.split(':')[0]
        nm = R['techs'].get(rt, {}).get('desc')
        if rt.startswith('TECH_HZ_'):
            continue
        if nm and nm not in TXT.get(b + '_PEDIA', ''):
            bad('%s pedia does not mention the technology it leads to, %s' % (t, nm))

# ------------------------------------------------------------------ techs_TK.tsv
head, trows = tsv(os.path.join(TK, 'techs_TK.tsv'))
if head != ['type', 'advisor', 'flavors', 'effects', 'quote_source']:
    bad('techs_TK.tsv header wrong')
if set(r['type'] for r in trows) != set(PLAN):
    bad('techs_TK.tsv rows do not match the plan')
if sum(1 for r in trows if r['effects'].strip()) > len(PLAN) // 3:
    bad('more than a third of the technologies carry a direct effect')
for r in trows:
    if 'FLAVOR_MILITARY' in r['flavors'] and int(re.search(r'FLAVOR_MILITARY:(\d+)', r['flavors']).group(1)) > 3:
        bad('%s FLAVOR_MILITARY above 3' % r['type'])

# ------------------------------------------------------------------ buildings
bf = os.path.join(TK, 'Modules', 'Horizons', 'Horizons_TK_CIV4BuildingInfos.xml')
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
    tech = g(bi, 'PrereqTech')
    if tech not in PLAN:
        bad('%s PrereqTech %s is not a TK technology' % (t, tech))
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
    # references to other new buildings: own batch only
    for e in bi.iter():
        if e.text and e.text.startswith('BUILDING_HZ_') and e.text not in BLD:
            bad('%s names %s, which is not a building of batch TK' % (t, e.text))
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

for k, want in (('REG', 6), ('WW', 4), ('NW', 1)):
    if count[k] != want:
        bad('quota: %d %s, the thread row asks for %d' % (count[k], k, want))
for t, n in unlock.items():
    if not n:
        bad('%s unlocks no ordinary building' % t)

# capstone: requires own ordinary buildings (one never obsolete), strengthens exactly those
caps = [b for t, b in BLD.items() if kind(b) == 'NW']
for cap in caps:
    need = [(pb.find(NS + 'BuildingType').text, int(pb.find(NS + 'iNumBuildingNeeded').text))
            for pb in cap.iter(NS + 'PrereqBuilding')]
    if not 2 <= len(need) <= 3:
        bad('capstone needs two or three of the thread\'s ordinary buildings (found %d)' % len(need))
    if not any(b in BLD and kind(BLD[b]) == 'REG' and g(BLD[b], 'ObsoleteTech') is None for b, n in need):
        bad('capstone: no required building that never obsoletes')
    strong = set(e.find(NS + 'BuildingType').text for e in cap.iter(NS + 'BuildingExtraCommerce'))
    if strong != set(b for b, n in need):
        bad('capstone strengthens %s but requires %s' % (sorted(strong), sorted(b for b, n in need)))
    tech = g(cap, 'PrereqTech')
    order = sorted(PLAN, key=lambda x: float(PLAN[x]['x_new']))
    if order.index(tech) < 2:
        bad('capstone sits on an early technology of the thread (%s)' % tech)

# ------------------------------------------------------------------ art, re-homes, great people, hints
head, arows = tsv(os.path.join(TK, 'art_TK.tsv'))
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
head, rrows = tsv(os.path.join(TK, 'rehome_TK.tsv'))
for r in rrows:
    if r['new_tech'] not in PLAN:
        bad('rehome %s to a technology outside the thread' % r['type'])
    if 'VERDICT' not in r['why'] or 'FORBIDDEN' in r['why']:
        bad('rehome %s: no verdict, or forbidden' % r['type'])
    # no new building of the same subject: a re-homed type's name must not reappear as one of ours
    nm = R['buildings'].get(r['type'], {}).get('name', '')
    if any(TXT.get('TXT_KEY_' + t) == nm for t in BLD):
        bad('rehome %s: a TK building has the same name' % r['type'])
head, grows = tsv(os.path.join(TK, 'gp_names_TK.tsv'))
if head != ['unit', 'name', 'note'] or not 8 <= len(grows) <= 12:
    bad('gp_names_TK.tsv: header or count wrong')
hints = json.load(open(os.path.join(TK, 'hints_TK.json'), encoding='ascii'))
if len(hints) != 2:
    bad('hints: need two')

for p in P:
    print('PROBLEM: ' + p)
print('verify_tk: %d buildings (%s), %d technologies, %d problems' % (
    len(BLD), ', '.join('%s %d' % kv for kv in sorted(count.items())), len(PLAN), len(P)))
sys.exit(1 if P else 0)
