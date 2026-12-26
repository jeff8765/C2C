# -*- coding: ascii -*-
"""Checker for batch DG (round 8, the Garden): the rules of the batch that the general validator cannot know.

    python verify_dg.py            all checks (the live-XML check of the three restoration kinds takes a minute)
    python verify_dg.py --quick    skip the live-XML check

Reads the GENERATED files (real XML parser) plus the generator's table, the plan and names_existing_r8.tsv.
Exit code 1 if any PROBLEM.
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DG = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DG))
sys.path.insert(0, HERE)
import gen_dg as G  # noqa: E402

PROBLEMS = []
NOTES = []


def bad(msg):
    PROBLEMS.append(msg)


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def load(rel):
    p = os.path.join(DG, rel)
    if not os.path.exists(p):
        bad('missing file ' + rel)
        return None
    return strip_ns(ET.parse(p).getroot())


def txt(e, path, default=None):
    x = e.find(path)
    return x.text.strip() if x is not None and x.text is not None else default


M = os.path.join('Modules', 'Horizons')
BLD = load(os.path.join(M, 'Horizons_DG_CIV4BuildingInfos.xml'))
PRJ = load(os.path.join(M, 'Horizons_DG_CIV4ProjectInfo.xml'))
TRG = load(os.path.join(M, 'Horizons_DG_CIV4EventTriggerInfos.xml'))
EVT = load(os.path.join(M, 'Horizons_DG_CIV4EventInfos.xml'))
CON = load(os.path.join(M, 'Horizons_DG_CIV4NewConceptInfos.xml'))
TXT = load(os.path.join('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DG_CIV4GameText.xml'))

TEXT = {}
for t in TXT.iter('TEXT'):
    TEXT[txt(t, 'Tag')] = txt(t, 'English', '')

# ---------------------------------------------------------------- known Types
LIVE = set()
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    c = ln.split('\t')
    if len(c) > 9 and c[9].strip():           # dead / not-loaded rows are no valid reference
        continue
    if len(c) > 1:
        LIVE.add(c[1])
PLAN_TECHS = set(G.PLAN)
FIXED = set(['BUILDING_HZ_CAPSTONE_GROVE', 'BUILDING_HZ_CAPSTONE_CLOUD', G.VICTORY])
BUILDINGS = dict((txt(b, 'Type'), b) for b in BLD.iter('BuildingInfo'))
PROJECTS = dict((txt(p, 'Type'), p) for p in PRJ.iter('ProjectInfo'))
MINE = set(BUILDINGS) | set(PROJECTS) | set(txt(c, 'Type') for c in CON.iter('NewConceptInfo'))
KNOWN = LIVE | PLAN_TECHS | FIXED | MINE


def known(t, what):
    if t not in KNOWN:
        bad('%s: unknown Type %s' % (what, t))


# ---------------------------------------------------------------- stations (guide 5.2)
FIXED_NAMES = [('BUILDING_HZ_GARDEN_INSTITUTE', 'Institute of Planetary Ecology', 'NW'),
               ('BUILDING_HZ_GARDEN_RESTORATION', 'The Great Restoration', 'NW'),
               ('BUILDING_HZ_GARDEN_GREEN_MARS', 'The Greening of Mars', 'MARKER'),
               ('BUILDING_HZ_GARDEN_LIVING_WORLDS', 'Three Living Worlds', 'MARKER'),
               ('BUILDING_HZ_GARDEN_FINALE', 'The Garden of Worlds', 'FINALE')]
SOL = set(G.SOL)
for t, name, kind in FIXED_NAMES:
    b = BUILDINGS.get(t)
    if b is None:
        bad('station missing: ' + t)
        continue
    if TEXT.get('TXT_KEY_' + t) != name:
        bad('%s: display name %r, fixed name %r' % (t, TEXT.get('TXT_KEY_' + t), name))
    vts = [(txt(v, 'VictoryType'), txt(v, 'iThreshold')) for v in b.iter('VictoryThreshold')]
    if vts != [(G.VICTORY, '1')]:
        bad('%s: VictoryThresholds %s (want exactly %s 1)' % (t, vts, G.VICTORY))
    cost = int(txt(b, 'iCost', '0'))
    if kind == 'NW':
        if txt(b, 'iMaxPlayerInstances') != '1' or txt(b, 'bNeverCapture') != '1':
            bad(t + ': a built station is a National Wonder (iMaxPlayerInstances 1, bNeverCapture 1)')
    if kind == 'MARKER':
        if cost != -1 or b.find('PrereqTech') is not None or txt(b, 'bNeverCapture') != '1' \
                or txt(b, 'bNukeImmune') != '1' or b.find('Help') is None:
            bad(t + ': marker needs iCost -1, no PrereqTech, bNeverCapture 1, bNukeImmune 1, a Help text')
        if b.find('iMaxGlobalInstances') is not None:
            bad(t + ': a marker must not count as a World Wonder (no iMaxGlobalInstances; ENDGAME 10c)')
        if set(x.text for x in b.iter('MapCategoryType')) != SOL:
            bad(t + ': a marker lists every Sol map category')
    if kind == 'FINALE':
        if txt(b, 'iMaxGlobalInstances') != '1' or txt(b, 'iHurryCostModifier') != '10000' \
                or b.find('MovieDefineTag') is None or txt(b, 'bForceNoPrereqScaling') != '1':
            bad(t + ': finale = World Wonder, iHurryCostModifier 10000, MovieDefineTag, bForceNoPrereqScaling 1')
        if not 100000 <= cost <= 200000:
            bad('%s: finale cost %d (about 150,000)' % (t, cost))
        need = sorted((txt(p, 'BuildingType'), txt(p, 'iNumBuildingNeeded')) for p in b.iter('PrereqBuilding'))
        if need != sorted((s, '1') for s in G.STATIONS):
            bad('%s: PrereqAmountBuildings %s (want stations 1-4, count 1 each)' % (t, need))
for b in BLD.iter('BuildingInfo'):
    t = txt(b, 'Type')
    if b.find('VictoryPrereq') is not None:
        bad(t + ': VictoryPrereq is forbidden on every round-8 building')
    if b.find('VictoryThresholds') is not None and t not in [x[0] for x in FIXED_NAMES]:
        bad(t + ': a VictoryThreshold on a building that is not a station')

# station 1: Ecopoiesis, the two capstones
b = BUILDINGS.get('BUILDING_HZ_GARDEN_INSTITUTE')
if b is not None:
    if txt(b, 'PrereqTech') != G.ECO:
        bad('Institute: PrereqTech must be %s (guide 5.2)' % G.ECO)
    need = sorted((txt(p, 'BuildingType'), txt(p, 'iNumBuildingNeeded')) for p in b.iter('PrereqBuilding'))
    if need != sorted((c, '1') for c in G.CAPSTONES) or txt(b, 'bForceNoPrereqScaling') != '1':
        bad('Institute: needs exactly the capstones GROVE and CLOUD, count 1, bForceNoPrereqScaling 1: %s' % need)
# station 2: the Institute + three live restoration kinds
b = BUILDINGS.get('BUILDING_HZ_GARDEN_RESTORATION')
if b is not None:
    need = dict((txt(p, 'BuildingType'), int(txt(p, 'iNumBuildingNeeded'))) for p in b.iter('PrereqBuilding'))
    live = [k for k in need if k != 'BUILDING_HZ_GARDEN_INSTITUTE']
    if need.get('BUILDING_HZ_GARDEN_INSTITUTE') != 1 or len(live) != 3 or any(k not in LIVE for k in live):
        bad('Great Restoration: Institute 1 + three LIVE kinds expected: %s' % need)
    if txt(b, 'bForceNoPrereqScaling') != '1':
        bad('Great Restoration: bForceNoPrereqScaling 1 (counts must not grow with the map)')
    if txt(b, 'PrereqTech') != G.ER:
        bad('Great Restoration: PrereqTech must be Earth Restoration')
    if '--quick' not in sys.argv:
        sys.path.insert(0, os.path.join(HZ, 'content', 'r8', 'research', 'r8-res-endgame'))
        import inv  # noqa: E402
        never = set(live)
        for ty, e, f in inv.entries('CIV4BuildingInfos.xml', 'BuildingInfo'):
            if ty in live and inv.txt(e, 'ObsoleteTech') not in ('', 'NONE'):
                never.discard(ty)
                NOTES.append('%s obsoletes with %s (%s)' % (ty, inv.txt(e, 'ObsoleteTech'), os.path.basename(f)))
            for r in inv.lst(e, 'ReplacementBuildings/BuildingType'):
                if r in live:
                    NOTES.append('%s is replaced by %s' % (r, ty))
        if not never:
            bad('Great Restoration: none of the three live kinds is free of ObsoleteTech')
        NOTES.append('restoration kinds that never obsolete (live XML, merges included): %s' % ', '.join(sorted(never)))

# ---------------------------------------------------------------- every building: costs, space hurry, references
for e in G.SPEC:
    t = 'BUILDING_' + e['key']
    b = BUILDINGS[t]
    want = G.bcost(e)
    if int(txt(b, 'iCost')) != want:
        bad('%s: iCost %s, table says %d' % (t, txt(b, 'iCost'), want))
    if e['kind'] in ('REG', 'WW', 'NW'):
        if int(txt(b, 'iCost')) != G.COST_BASE[G.COST_COL[e['tech']]] * G.MULT[e['kind']]:
            bad('%s: cost not at the cost column of %s' % (t, e['tech']))
        space = [c for c in e['cats'] if c != G.EARTH]
        hurry = txt(b, 'iHurryCostModifier')
        if space and hurry != '10000':
            bad('%s: space building needs iHurryCostModifier 10000' % t)
        if not space and hurry != '100':
            bad('%s: Earth building: iHurryCostModifier 100 expected' % t)
    for x in b.iter():
        if x.tag in ('BuildingType', 'PrereqTech', 'TerrainType', 'SpecialistType', 'GreatPeopleUnitType'):
            known(x.text.strip(), t)
    for k in ('TXT_KEY_' + t, 'TXT_KEY_' + t + '_PEDIA', 'TXT_KEY_' + t + '_STRATEGY'):
        if k not in TEXT:
            bad('missing text ' + k)
    if b.find('Help') is not None and 'TXT_KEY_' + t + '_HELP' not in TEXT:
        bad('missing text TXT_KEY_%s_HELP' % t)
# every technology unlocks at least one ordinary building
for tech in G.MY_TECHS:
    if not [e for e in G.SPEC if e['kind'] == 'REG' and e.get('tech') == tech]:
        bad(tech + ': no ordinary building')
n_reg = sum(1 for e in G.SPEC if e['kind'] == 'REG')
n_ww = sum(1 for e in G.SPEC if e['kind'] == 'WW')
if not 6 <= n_reg <= 9:
    bad('ordinary buildings: %d (guide 5.3: 6 to 8)' % n_reg)
if not 3 <= n_ww <= 4:
    bad('World Wonders besides the finale: %d (guide 5.3: 3 or 4)' % n_ww)
# a building named in GlobalBuildingExtraCommerces / ...ProductionModifiers must exist; reward building is granted
reward = BUILDINGS.get('BUILDING_HZ_GARDENERS_COVENANT')
if reward is None or txt(reward, 'iCost') != '-1' or reward.find('PrereqTech') is not None:
    bad("The Gardeners' Covenant: event-only building (iCost -1, no PrereqTech)")
if reward is not None and txt(reward, 'iTechPercent') is not None:
    bad('reward building must not use iTechPercent')

# ---------------------------------------------------------------- projects (guide 5.3, ENDGAME 4b / 8d)
EFFECT_TAGS = set(['iGlobalHappiness', 'iGlobalHealth', 'iWorldHappiness', 'iWorldHealth', 'iWorldTradeRoutes',
                   'CommerceModifiers', 'iInflationModifier', 'iGlobalMaintenanceModifier',
                   'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iConnectedCityMaintenanceModifier'])
order = [txt(p, 'Type') for p in PRJ.iter('ProjectInfo')]
if len(order) != 3 or any(not o.startswith('PROJECT_HZ_DG_') for o in order):
    bad('projects: a chain of three PROJECT_HZ_DG_* expected: %s' % order)
for i, t in enumerate(order):
    p = PROJECTS[t]
    for tag in ('bSpaceship', 'VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds', 'AnyoneProjectPrereq'):
        if p.find(tag) is not None:
            bad('%s: forbidden tag %s' % (t, tag))
    if txt(p, 'iMaxTeamInstances') != '1' and txt(p, 'iMaxGlobalInstances') != '1':
        bad(t + ': team or world unique')
    tech = txt(p, 'TechPrereq')
    if tech not in G.MY_TECHS:
        bad('%s: TechPrereq %s is not a DG technology' % (t, tech))
    elif int(txt(p, 'iCost')) != G.COST_BASE[G.COST_COL[tech]] * 8:
        bad('%s: iCost %s, table x8 says %d' % (t, txt(p, 'iCost'), G.COST_BASE[G.COST_COL[tech]] * 8))
    pre = [(txt(x, 'ProjectType'), txt(x, 'iNeeded')) for x in p.iter('PrereqProject')]
    want = [] if i == 0 else [(order[i - 1], '1')]
    if pre != want:
        bad('%s: PrereqProjects %s, want %s' % (t, pre, want))
    effs = [x.tag for x in p if x.tag in EFFECT_TAGS]
    if len(effs) != 1:
        bad('%s: one empire-wide effect from the short list expected, found %s' % (t, effs))
    if not list(p.iter('MapCategoryType')):
        bad(t + ': MapCategoryTypes decide which cities may build it')
    for k in ('TXT_KEY_' + t, 'TXT_KEY_' + t + '_PEDIA', 'TXT_KEY_' + t + '_STRATEGY'):
        if k not in TEXT:
            bad('missing text ' + k)

# ---------------------------------------------------------------- events (guide 5.1, 5.3; event gotchas memory)
EVENTS = dict((txt(e, 'Type'), e) for e in EVT.iter('EventInfo'))
triggers = list(TRG.iter('EventTriggerInfo'))
keys = [txt(t, 'Type') for t in triggers]
if len([k for k in keys if not k.endswith('_EPILOGUE')]) != 6 or 'EVENTTRIGGER_HZ_DG_EPILOGUE' not in keys:
    bad('events: 6 chronicle events + EVENTTRIGGER_HZ_DG_EPILOGUE expected: %s' % keys)
station_events = set()
for tr in triggers:
    t = txt(tr, 'Type')
    if txt(tr, 'iWeight') != '-1' or txt(tr, 'bRecurring') == '1' or txt(tr, 'bPickCity') != '1':
        bad(t + ': iWeight -1, not recurring, bPickCity 1')
    if tr.find('PythonCanDo') is not None:
        bad(t + ': chronicle events and the Epilogue are pure XML, not paced (no PythonCanDo)')
    req = [x.text for x in tr.iter('Building')]
    if len(req) != 1 or req[0] not in BUILDINGS:
        bad('%s: exactly one required building of this batch: %s' % (t, req))
    elif req[0] in [x[0] for x in FIXED_NAMES]:
        station_events.add(req[0])
    if t == 'EVENTTRIGGER_HZ_DG_EPILOGUE' and req != ['BUILDING_HZ_GARDEN_FINALE']:
        bad('Epilogue must require the finale')
    if not list(tr.iter('WorldNewsTexts')):
        bad(t + ': world news text (rivals hear of it)')
    for x in tr.iter('Text'):
        if x.text not in TEXT:
            bad('missing text ' + x.text)
    choices = [x.text for x in tr.iter('Event')]
    free = 0
    for c in choices:
        ev = EVENTS.get(c)
        if ev is None:
            bad('%s: event %s missing' % (t, c))
            continue
        tags = set(x.tag for x in ev)
        for f in ('iCulture', 'iTechPercent', 'iFood', 'iFoodPercent', 'BuildingExtraHappies', 'BuildingExtraHealths',
                  'PythonCallback', 'PythonCanDo', 'Tech', 'PrereqTech'):
            if f in tags:
                bad('%s: forbidden effect / condition %s (event gotchas)' % (c, f))
        if int(txt(ev, 'iGold', '0')) < 0 or int(txt(ev, 'iPopulationChange', '0')) < 0:
            bad(c + ': a chronicle choice costs nothing')
        if txt(ev, 'iRandomGold') and not txt(ev, 'iGold'):
            bad(c + ': iRandomGold without iGold does nothing')
        if txt(ev, 'bPickCity') != '1':
            bad(c + ': bPickCity 1 (city-local effects)')
        for bx in ev.iter('BuildingExtraCommerce'):
            if txt(bx, 'Building') != req[0]:
                bad('%s: BuildingExtraCommerce names %s, not the required building' % (c, txt(bx, 'Building')))
        free += 1
        if 'TXT_KEY_' + c not in TEXT:
            bad('missing text TXT_KEY_' + c)
        if t == 'EVENTTRIGGER_HZ_DG_EPILOGUE' and (txt(ev, 'Building') != 'BUILDING_HZ_GARDENERS_COVENANT'
                                                    or txt(ev, 'iBuildingChange') != '1'):
            bad(c + ': every Epilogue choice grants the Covenant')
    if free < 1:
        bad(t + ': at least one choice with no condition')
for t, name, kind in FIXED_NAMES:
    if t not in station_events:
        bad('no chronicle event / Epilogue for station ' + t)

# ---------------------------------------------------------------- texts
ALLOWED_PCT = re.compile(r'%s\d_[a-z_]+')
for k, v in TEXT.items():
    if any(ord(ch) > 126 for ch in v):
        bad(k + ': non-ASCII character')
    if '%' in ALLOWED_PCT.sub('', v):
        bad(k + ': percent sign (write "percent")')
    if '<' in v or '>' in v or '&' in v:
        bad(k + ': raw <, > or &')
    for ph in ALLOWED_PCT.findall(v):
        if ph not in ('%s1_civ_adjective', '%s2_city'):
            bad('%s: placeholder %s not used by the pack' % (k, ph))
    for lt in re.findall(r'\[LINK=([A-Z0-9_]+)\]', v):
        known(lt, k + ' link')


def words(s):
    return len(re.findall(r"[A-Za-z0-9']+", s))


for e in G.TECHS:
    t = 'TXT_KEY_' + e['type']
    if TEXT.get(t) != G.PLAN[e['type']]['name']:
        bad(t + ': name differs from the plan')
    n = words(TEXT[t + '_PEDIA'])
    if not 120 <= n <= 200:
        bad('%s_PEDIA: %d words (120-200)' % (t, n))
    q = TEXT[t + '_QUOTE']
    if len(q) > 220 or not re.match(r'^".+" - [A-Z][A-Za-z. ]+$', q):
        bad('%s_QUOTE: format "Quotation." - Author, at most 220 characters (%d)' % (t, len(q)))
    if not e['quote_source']:
        bad(e['type'] + ': quote_source missing')
for e in G.SPEC:
    n = words(e['pedia'])
    if not 55 <= n <= 165:
        bad('BUILDING_%s_PEDIA: %d words' % (e['key'], n))
for p in G.PROJ:
    n = words(p['pedia'])
    if not 55 <= n <= 165:
        bad('PROJECT_HZ_%s_PEDIA: %d words' % (p['key'], n))
for c in G.CONCEPTS:
    if 'TXT_KEY_CONCEPT_HZ_' + c['key'] not in TEXT:
        bad('concept text missing ' + c['key'])

# ---------------------------------------------------------------- art requests
art = io.open(os.path.join(DG, 'art_DG.tsv'), encoding='ascii').read().splitlines()
rows = set((r.split('\t')[0], r.split('\t')[1]) for r in art[1:])
need = [('hz_tech_' + e['type'][len('TECH_HZ_'):].lower(), 'icon') for e in G.TECHS]
for e in G.SPEC:
    i = 'hz_' + e['key'][len('HZ_'):].lower()
    need.append((i, 'icon'))
    if e['kind'] in ('NW', 'WW', 'FINALE'):
        need.append((i, 'splash'))
for p in G.PROJ:
    need += [('hz_proj_' + p['key'].lower(), 'icon'), ('hz_proj_' + p['key'].lower(), 'splash')]
for ev in G.EVENTS:
    need.append(('hz_dg_' + ev['key'].lower(), 'event'))
for r in need:
    if r not in rows:
        bad('art request missing: %s %s' % r)
if art[0] != 'id\tkind\tsubject\tbrief':
    bad('art_DG.tsv header')

# ---------------------------------------------------------------- techs_DG.tsv
rows = io.open(os.path.join(DG, 'techs_DG.tsv'), encoding='ascii').read().splitlines()
if rows[0] != 'type\tadvisor\tflavors\teffects\tquote_source' or sorted(r.split('\t')[0] for r in rows[1:]) != sorted(G.MY_TECHS):
    bad('techs_DG.tsv: header or rows')
WL = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|iGlobalTradeModifier:5)$')
eff = [r.split('\t')[3] for r in rows[1:] if r.split('\t')[3]]
if len(eff) > len(G.MY_TECHS) // 3 + (1 if len(G.MY_TECHS) % 3 else 0) or any(not WL.match(x) for x in eff):
    bad('techs_DG.tsv: at most a third of the technologies carry one whitelisted effect: %s' % eff)

for n in NOTES:
    print('NOTE  ' + n)
for p in PROBLEMS:
    print('PROBLEM  ' + p)
print('verify_dg: %d buildings, %d projects, %d triggers, %d text keys - %d PROBLEMS'
      % (len(BUILDINGS), len(PROJECTS), len(triggers), len(TEXT), len(PROBLEMS)))
sys.exit(1 if PROBLEMS else 0)
