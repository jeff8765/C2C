# -*- coding: ascii -*-
"""Checker for batch TC (round 7, the Chart): the rules of this batch that tools\\hz_validate.py cannot know.

    python verify_tc.py        (run gen_tc.py first)

1  the table of techs matches TECH_PLAN_R7.tsv (types, names, cost columns) and every tech unlocks an ordinary building
2  costs: Earth buildings = house table at the tech's cost_col x (1 ordinary, 2 NW, 6 WW); space buildings: house
   style (ends in 55, Transhuman 5,955-8,855, iHurryCostModifier 10000, both orbital categories)
3  reachability in the WOVEN tree: every tech named by a building (PrereqTech, TechTypes) and the TechCityTrade tech of
   every AND bonus is the building's tech or one of its ancestors; of every OR list (bonuses, buildings) at least one
   member is reachable; required in-city / amount buildings are reachable or of this batch
4  capstone: exactly one National Wonder; it counts at least one never-obsolete building of this batch and strengthens
   only buildings of this batch
5  display names collide with nothing in content\\r7\\names_existing_r7.tsv
6  art: an icon per tech and building, a splash per wonder; re-home rows carry a rehome_check verdict
7  wonders carry iMaxGlobalInstances / MovieDefineTag; no building of another round-7 batch is referenced
"""
import csv, io, json, os, re, sys, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
HZ = os.path.abspath(os.path.join(ROOT, '..', '..'))
MOD = os.path.dirname(HZ)
R7 = os.path.join(HZ, 'content', 'r7')
sys.path.insert(0, HERE)
import gen_tc as G  # noqa: E402

problems = []


def bad(msg):
    problems.append(msg)
    print('PROBLEM', msg)


def tsv(path):
    return list(csv.DictReader(io.open(path, encoding='utf-8'), delimiter='\t'))


# ------------------------------------------------------------------ the woven tree (plan applied to the live graph)
pre, xcol = {}, {}
for r in tsv(os.path.join(R7, 'tech_graph.tsv')):
    pre[r['type']] = set((r['or'] or '').split()) | set((r['and'] or '').split())
    xcol[r['type']] = int(r['x'])
plan = {}
for r in tsv(os.path.join(R7, 'TECH_PLAN_R7.tsv')):
    plan[r['type']] = r
    pre.setdefault(r['type'], set()).update((r['or'] or '').split() + (r['and'] or '').split())
    xcol[r['type']] = int(r['cost_col'])
for t, r in plan.items():
    for item in (r['required_by'] or '').split():
        x, form = item.split(':', 1)
        if '=' in form:
            pre.setdefault(x, set()).discard(form.split('=', 1)[1])
        pre.setdefault(x, set()).add(t)


def ancestors(t):
    seen, st = set([t]), [t]
    while st:
        for p in pre.get(st.pop(), ()):
            if p not in seen:
                seen.add(p)
                st.append(p)
    return seen


# ------------------------------------------------------------------ live references
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
LIVE_B = R['buildings']
bonus_trade = {}
for f in glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Terrain', '*BonusInfos.xml')) + \
        glob.glob(os.path.join(MOD, 'Assets', 'Modules', '**', '*BonusInfos.xml'), recursive=True):
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for e in root.iter('{*}BonusInfo', 'BonusInfo'):
        t = e.find('{*}Type') if e.find('Type') is None else e.find('Type')
        ct = e.find('TechCityTrade') if e.find('TechCityTrade') is not None else e.find('{*}TechCityTrade')
        if t is not None:
            bonus_trade[t.text.strip()] = ct.text.strip() if ct is not None and ct.text else None

cost_rule = {}
for line in io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 6 and p[0].isdigit():
        cost_rule[int(p[0])] = {'REG': int(p[2]), 'NW': int(p[3]), 'WW': int(p[5])}

# ------------------------------------------------------------------ 1 techs
mine = [t['type'] for t in G.TECHS]
thread = sorted(t for t, r in plan.items() if r['thread'] == 'TC')
if sorted(mine) != thread:
    bad('techs of the table %s != plan %s' % (sorted(mine), thread))
for t in G.TECHS:
    p = plan.get(t['type'])
    if p and p['name'] != t['name']:
        bad('%s name %r != plan %r' % (t['type'], t['name'], p['name']))
    if p and int(p['cost_col']) != G.COST_COL[t['type']]:
        bad('%s cost_col %s != plan %s' % (t['type'], G.COST_COL[t['type']], p['cost_col']))
for t in mine:
    if not [b for b in G.B if b['tech'] == t and b['cls'] == 'REG']:
        bad('%s unlocks no ordinary building' % t)
n_eff = sum(1 for t in G.TECHS if t['effects'])
if n_eff * 3 > len(G.TECHS):
    bad('%d techs carry an effect (at most a third)' % n_eff)

# ------------------------------------------------------------------ 2-7 buildings
own = set(b['type'] for b in G.B)
other_r7 = set()
for f in glob.glob(os.path.join(HZ, 'staging', 'T[A-Z]', 'Modules', 'Horizons', '*BuildingInfos.xml')):
    if os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(f)))) == 'TC':
        continue
    other_r7.update(re.findall(r'<Type>(BUILDING_HZ_[A-Z0-9_]+)</Type>', io.open(f, encoding='utf-8', errors='replace').read()))


def nodes_of(b):
    return dict((k, v) for k, v in b['nodes'])


def items(v, tag):
    return [x for k, x in v if k == tag] if isinstance(v, list) else []


def tech_of_building(bt):
    if bt in own:
        return [b['tech'] for b in G.B if b['type'] == bt][0]
    rec = LIVE_B.get(bt)
    return rec.get('tech') if rec else None


names_existing = {}
for r in tsv(os.path.join(R7, 'names_existing_r7.tsv')):
    names_existing.setdefault(re.sub(r'[^a-z0-9]', '', (r['name'] or '').lower()), []).append((r['kind'], r['type']))

nws = []
for b in G.B:
    d = nodes_of(b)
    t, cls, tech = b['type'], b['cls'], b['tech']
    if d.get('PrereqTech') != tech or tech not in mine:
        bad('%s PrereqTech %s' % (t, d.get('PrereqTech')))
    techs = [tech] + items(d.get('TechTypes', []), 'PrereqTech')
    anc = set()
    for x in techs:
        anc |= ancestors(x)
    cats = items(d.get('MapCategoryTypes', []), 'MapCategoryType')
    icost = int(d['iCost'])
    if cats == ['MAPCATEGORY_EARTH']:
        cc = max(xcol[x] for x in techs)
        want = cost_rule[cc][cls]
        if icost != want:
            bad('%s iCost %d, house table at column %d says %d' % (t, icost, cc, want))
        if d.get('iHurryCostModifier') != '100':
            bad('%s Earth building with iHurryCostModifier %s' % (t, d.get('iHurryCostModifier')))
    else:
        if sorted(cats) != ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
            bad('%s space categories %s' % (t, cats))
        if not (icost % 100 == 55 and 5955 <= icost <= 8855) or d.get('iHurryCostModifier') != '10000':
            bad('%s space cost %d / hurry %s' % (t, icost, d.get('iHurryCostModifier')))
    for x in techs:
        if x not in ancestors(tech) and x != tech and xcol[x] > xcol[tech]:
            bad('%s AND tech %s lies after %s' % (t, x, tech))
    ob = d.get('ObsoleteTech')
    if ob and (ob in anc or ob not in xcol):
        bad('%s ObsoleteTech %s is an ancestor or unknown' % (t, ob))
    # bonuses
    if 'Bonus' in d:
        ct = bonus_trade.get(d['Bonus'], 'MISSING')
        if ct not in anc:
            bad('%s AND bonus %s needs %s, not reachable at %s' % (t, d['Bonus'], ct, tech))
    if 'PrereqBonuses' in d:
        bl = items(d['PrereqBonuses'], 'Bonus')
        if not any(bonus_trade.get(x) in anc for x in bl):
            bad('%s no OR bonus reachable: %s' % (t, bl))
    # buildings
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings'):
        if tag in d:
            bl = items(d[tag], 'BuildingType')
            ok = [x for x in bl if x in own or (tech_of_building(x) in anc)]
            if tag == 'PrereqInCityBuildings' and len(ok) != len(bl):
                bad('%s %s not all reachable: %s' % (t, tag, bl))
            if tag == 'PrereqOrBuildings' and not ok:
                bad('%s %s none reachable: %s' % (t, tag, bl))
            for x in bl:
                if x not in own and x not in LIVE_B:
                    bad('%s %s names unknown %s' % (t, tag, x))
                if x in other_r7:
                    bad('%s names another round-7 batch building %s' % (t, x))
    if 'PrereqAmountBuildings' in d:
        for pbn in items(d['PrereqAmountBuildings'], 'PrereqBuilding'):
            pb = dict(pbn)
            if pb['BuildingType'] not in own and tech_of_building(pb['BuildingType']) not in anc:
                bad('%s amount building %s unreachable' % (t, pb['BuildingType']))
    # class shape
    if cls == 'WW' and (d.get('iMaxGlobalInstances') != '1' or 'MovieDefineTag' not in d):
        bad('%s WW shape' % t)
    if cls == 'NW':
        nws.append(b)
        if d.get('iMaxPlayerInstances') != '1' or 'MovieDefineTag' not in d:
            bad('%s NW shape' % t)
    # names
    key = re.sub(r'[^a-z0-9]', '', b['english'].lower())
    if key in names_existing:
        bad('%s display name "%s" exists: %s' % (t, b['english'], names_existing[key][:3]))
    if t in LIVE_B or t in other_r7:
        bad('%s Type exists already' % t)
for t in G.TECHS:
    key = re.sub(r'[^a-z0-9]', '', t['name'].lower())
    hits = [h for h in names_existing.get(key, []) if h[1] != t['type']]
    if hits:
        print('note: tech name "%s" also names %s' % (t['name'], hits[:3]))

# ------------------------------------------------------------------ 4 capstone
if len(nws) != 1:
    bad('%d National Wonders (one capstone expected)' % len(nws))
else:
    d = nodes_of(nws[0])
    counted = [dict(x)['BuildingType'] for x in items(d.get('PrereqAmountBuildings', []), 'PrereqBuilding')]
    forever = [x for x in counted if x in own and 'ObsoleteTech' not in nodes_of([b for b in G.B if b['type'] == x][0])]
    if not forever:
        bad('capstone counts no never-obsolete building of this batch: %s' % counted)
    strengthened = [dict(x)['BuildingType'] for x in items(d.get('GlobalBuildingExtraCommerces', []), 'BuildingExtraCommerce')]
    if not strengthened or [x for x in strengthened if x not in own]:
        bad('capstone strengthens %s' % strengthened)
    if G.COST_COL[nws[0]['tech']] < G.COST_COL['TECH_HZ_MAP_PROJECTION']:
        bad('capstone tech is early in the thread')

# ------------------------------------------------------------------ 6 art and re-homes
art = tsv(os.path.join(ROOT, 'art_TC.tsv'))
have = set((r['id'], r['kind']) for r in art)
for t in G.TECHS:
    if (G.art_id(t['type']), 'icon') not in have:
        bad('no icon for %s' % t['type'])
for b in G.B:
    if (G.art_id(b['type']), 'icon') not in have:
        bad('no icon for %s' % b['type'])
    if b['cls'] in ('WW', 'NW') and (G.art_id(b['type']), 'splash') not in have:
        bad('no splash for %s' % b['type'])
for r in tsv(os.path.join(ROOT, 'rehome_TC.tsv')):
    if r['new_tech'] not in mine or not re.search(r'VERDICT: SAFE-(EARLIER|SAME|LATER)', r['why']):
        bad('re-home row %s' % r['type'])
    if r['type'] not in LIVE_B or LIVE_B[r['type']].get('tech') != r['old_tech']:
        bad('re-home %s: old tech is %s' % (r['type'], (LIVE_B.get(r['type']) or {}).get('tech')))

# ------------------------------------------------------------------ text: ASCII, quote shape, files exist
for path in (G.OUT_B, G.OUT_T):
    raw = open(path, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError:
        bad('%s is not ASCII' % path)
    etree.fromstring(raw)
for k, v in G.text_entries():
    if k.endswith('_QUOTE') and not re.match(r'^"[^"]+" - \S', v):
        bad('quote shape %s' % k)

print('verify_tc: %d technologies, %d buildings, %d art rows, %s'
      % (len(G.TECHS), len(G.B), len(art), 'OK - 0 problems' if not problems else '%d PROBLEMS' % len(problems)))
sys.exit(1 if problems else 0)
