# -*- coding: ascii -*-
"""Checker for Horizons batch DS (round 8, destiny "the Swarm"). Reads the GENERATED files (not the generator's
table) and the round-8 plan / cost tables, and checks the rules of this batch that the general validator cannot know:

  R1  plan sync: exactly the plan's DS technologies, names as planned, four texts each, a techs_DS.tsv row each
  R2  text lengths: technology pedia 120-200 words; building / project pedia 55-160; unit pedia 45-120; strategy and
      help present; event bodies 40-140 words, the Epilogue 200-330 ("a page of prose")
  R3  quotations: "Quotation." - Author, ASCII, at most 220 characters
  R4  hygiene: ASCII only; no <, >, & in any English text; no percent sign except the event placeholders %s1 / %s2
  R5  costs: ordinary / National / World = cost table at the technology's cost_col x1 / x2 / x6, projects x8; the
      event-only building iCost -1 without PrereqTech
  R6  space: every building, project and unit lists map categories; buildings are never Earth-only; every buildable
      building has iHurryCostModifier 10000
  R7  the helper: BUILDING_HZ_SWARM_FOUNDRY is a National Wonder "Foundry of the Swarm" needing exactly the capstones
      FLASK and MINE (count 1, bForceNoPrereqScaling 1)
  R8  quotas: 6-10 ordinary buildings (target 6-8, decision 3), 3-4 World Wonders, every DS technology unlocks an
      ordinary building
  R9  never: VictoryPrereq, VictoryThresholds, VictoryMinThresholds, iTechPercent, bSpaceship, setWinner
  R10 projects: three, team-unique, each requiring the one before (iNeeded 1), technologies in plan order, an effect each
  R11 events: six triggers, iWeight -1, not recurring, bPickCity, one required building; every trigger has a choice
      that can always be applied (no culture, no gold cost, no tech, no population loss, no building grant) - except the
      Epilogue, whose every choice grants the event-only reward (granted by nothing else, so never present already)
  R12 the Epilogue: EVENTTRIGGER_HZ_DS_EPILOGUE requires BUILDING_DYSON_SWARM_COORDINATOR; every choice grants
      BUILDING_HZ_KEPT_SUN, which is iCost -1, has no PrereqTech and is granted by no other event
  R13 building bonuses of events name the trigger's own required building (picked city only)
  R14 units: unit cost within half to twice the median unit cost of the technology's cost column; no GALACTIC
      category; FormationType; Description / Civilopedia / Help texts
  R15 text keys: every key the XML names exists, and every text key is used
  R16 art: an icon for every technology, building, project and unit; a splash for every World / National Wonder and
      project; an event picture for every trigger; briefs of two sentences or more
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DS))
if '--root' in sys.argv:                       # break tests: check a planted copy of the batch
    DS = sys.argv[sys.argv.index('--root') + 1]
MOD = os.path.join(DS, 'Modules', 'Horizons')
ERR = []


def err(rule, msg):
    ERR.append('%s %s' % (rule, msg))


def strip_ns(tree):
    for el in tree.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return tree


def load(name):
    p = os.path.join(MOD, name)
    return strip_ns(ET.parse(p).getroot())


def txt(el, tag):
    x = el.find(tag)
    return None if x is None else (x.text or '').strip()


def words(s):
    s = re.sub(r'\[[^\]]*\]', ' ', s)
    return len(s.split())


# ------------------------------------------------------------------ inputs
plan = {}
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
head = lines[0].split('\t')
for ln in lines[1:]:
    d = dict(zip(head, ln.split('\t')))
    if d.get('thread') == 'DS':
        plan[d['type']] = d
refs = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
cost_base = dict((int(k), v) for k, v in refs['cost_base'].items())
unit_median = {}
cl = io.open(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv'), encoding='utf-8').read().splitlines()
ch = cl[0].split('\t')
for ln in cl[1:]:
    d = dict(zip(ch, ln.split('\t')))
    if d.get('cost_col') and d.get('median_unit'):
        unit_median[int(d['cost_col'])] = float(d['median_unit'])

texts = {}
gt = strip_ns(ET.parse(os.path.join(DS, 'XML', 'GameText', 'Modules', 'Horizons',
                                    'Horizons_DS_CIV4GameText.xml')).getroot())
for t in gt.findall('TEXT'):
    texts[txt(t, 'Tag')] = t.find('English').text or ''
raw_files = {}
for fn in os.listdir(MOD):
    raw_files[fn] = io.open(os.path.join(MOD, fn), encoding='utf-8').read()
raw_files['GameText'] = io.open(os.path.join(DS, 'XML', 'GameText', 'Modules', 'Horizons',
                                             'Horizons_DS_CIV4GameText.xml'), encoding='utf-8').read()

blds = load('Horizons_DS_CIV4BuildingInfos.xml').findall('BuildingInfos/BuildingInfo')
projs = load('Horizons_DS_CIV4ProjectInfo.xml').findall('ProjectInfos/ProjectInfo')
trigs = load('Horizons_DS_CIV4EventTriggerInfos.xml').findall('EventTriggerInfos/EventTriggerInfo')
evs = dict((txt(e, 'Type'), e) for e in load('Horizons_DS_CIV4EventInfos.xml').findall('EventInfos/EventInfo'))
units = load('Horizons_DS_CIV4UnitInfos.xml').findall('UnitInfos/UnitInfo')
arts = load('Horizons_DS_CIV4ArtDefines_Unit.xml').findall('UnitArtInfos/UnitArtInfo')
concepts = load('Horizons_DS_CIV4NewConceptInfos.xml').findall('NewConceptInfos/NewConceptInfo')


def col(tech):
    return int(plan[tech]['cost_col'])


# ------------------------------------------------------------------ R1 plan sync
tsv = io.open(os.path.join(DS, 'techs_DS.tsv'), encoding='ascii').read().splitlines()
tsv_types = [ln.split('\t')[0] for ln in tsv[1:] if ln.strip()]
if sorted(tsv_types) != sorted(plan):
    err('R1', 'techs_DS.tsv rows %s differ from the plan %s' % (tsv_types, sorted(plan)))
for t, d in plan.items():
    if texts.get('TXT_KEY_' + t) != d['name']:
        err('R1', '%s name %r is not the plan name %r' % (t, texts.get('TXT_KEY_' + t), d['name']))
    for suf in ('_PEDIA', '_QUOTE', '_STRATEGY'):
        if not texts.get('TXT_KEY_' + t + suf):
            err('R1', '%s lacks %s' % (t, suf))
    n = words(texts.get('TXT_KEY_' + t + '_PEDIA', ''))
    if not 120 <= n <= 200:
        err('R2', '%s pedia has %d words (120-200)' % (t, n))
    q = texts.get('TXT_KEY_' + t + '_QUOTE', '')
    if not re.match(r'^"[^"]+[.!?]" - [A-Z][^"]+$', q) or len(q) > 220:
        err('R3', '%s quotation format / length (%d): %s' % (t, len(q), q[:60]))

# ------------------------------------------------------------------ R2 / R4 text hygiene
for k, v in texts.items():
    try:
        v.encode('ascii')
    except UnicodeEncodeError:
        err('R4', '%s is not ASCII' % k)
    if re.search(r'[<>&]', v):
        err('R4', '%s holds <, > or &' % k)
    if re.search(r'%(?!s\d)', v):
        err('R4', '%s holds a percent sign' % k)
for fn, s in raw_files.items():
    try:
        s.encode('ascii')
    except UnicodeEncodeError:
        err('R4', '%s is not ASCII' % fn)

# ------------------------------------------------------------------ buildings
kinds = {}
unlock = dict((t, 0) for t in plan)
granted_by_events = {}
for e in evs.values():
    if txt(e, 'Building'):
        granted_by_events.setdefault(txt(e, 'Building'), []).append(txt(e, 'Type'))
for b in blds:
    ty = txt(b, 'Type')
    tech = txt(b, 'PrereqTech')
    c = int(txt(b, 'iCost'))
    kind = 'WW' if txt(b, 'iMaxGlobalInstances') == '1' else 'NW' if txt(b, 'iMaxPlayerInstances') == '1' else \
        'EVT' if c == -1 else 'REG'
    kinds[ty] = kind
    cats = [x.text for x in b.findall('MapCategoryTypes/MapCategoryType')]
    if not cats or cats == ['MAPCATEGORY_EARTH']:
        err('R6', '%s map categories %s' % (ty, cats))
    if kind == 'EVT':
        if tech:
            err('R5', '%s event-only building has a PrereqTech' % ty)
    else:
        mult = {'REG': 1, 'NW': 2, 'WW': 6}[kind]
        if tech not in plan:
            err('R5', '%s technology %s is not a DS technology' % (ty, tech))
        elif c != cost_base[col(tech)] * mult:
            err('R5', '%s iCost %d, table says %d' % (ty, c, cost_base[col(tech)] * mult))
        if txt(b, 'iHurryCostModifier') != '10000':
            err('R6', '%s iHurryCostModifier %s' % (ty, txt(b, 'iHurryCostModifier')))
        if kind == 'REG' and tech in unlock:
            unlock[tech] += 1
    n = words(texts.get('TXT_KEY_' + ty + '_PEDIA', ''))
    if not 55 <= n <= 160:
        err('R2', '%s pedia has %d words (55-160)' % (ty, n))
    if not texts.get('TXT_KEY_' + ty + '_STRATEGY'):
        err('R2', '%s lacks a strategy text' % ty)
n_reg = sum(1 for k in kinds.values() if k == 'REG')
n_ww = sum(1 for k in kinds.values() if k == 'WW')
if not 6 <= n_reg <= 10:
    err('R8', '%d ordinary buildings (6-8, at most two over)' % n_reg)
if not 3 <= n_ww <= 4:
    err('R8', '%d World Wonders (3-4)' % n_ww)
for t, n in unlock.items():
    if n < 1:
        err('R8', '%s unlocks no ordinary building' % t)

# R7 the Foundry
f = [b for b in blds if txt(b, 'Type') == 'BUILDING_HZ_SWARM_FOUNDRY']
if len(f) != 1:
    err('R7', 'BUILDING_HZ_SWARM_FOUNDRY missing')
else:
    f = f[0]
    if kinds['BUILDING_HZ_SWARM_FOUNDRY'] != 'NW':
        err('R7', 'the Foundry is not a National Wonder')
    if texts.get('TXT_KEY_BUILDING_HZ_SWARM_FOUNDRY') != 'Foundry of the Swarm':
        err('R7', 'the Foundry display name')
    pa = sorted((txt(p, 'BuildingType'), txt(p, 'iNumBuildingNeeded'))
                for p in f.findall('PrereqAmountBuildings/PrereqBuilding'))
    if pa != [('BUILDING_HZ_CAPSTONE_FLASK', '1'), ('BUILDING_HZ_CAPSTONE_MINE', '1')]:
        err('R7', 'the Foundry capstones %s' % pa)
    if txt(f, 'bForceNoPrereqScaling') != '1':
        err('R7', 'the Foundry lacks bForceNoPrereqScaling 1')

# ------------------------------------------------------------------ R9 never
for fn, s in raw_files.items():
    for bad in ('VictoryPrereq', 'VictoryThreshold', 'VictoryMinThreshold', 'iTechPercent', 'bSpaceship',
                'setWinner'):
        if '<%s' % bad in s or (bad == 'setWinner' and bad in s):
            err('R9', '%s uses %s' % (fn, bad))

# ------------------------------------------------------------------ R10 projects
order = sorted(plan, key=lambda t: float(plan[t]['x_new']))
if len(projs) != 3:
    err('R10', '%d projects (3)' % len(projs))
prev = None
for p in projs:
    ty = txt(p, 'Type')
    tech = txt(p, 'TechPrereq')
    if txt(p, 'iMaxTeamInstances') != '1':
        err('R10', '%s is not team-unique' % ty)
    if tech not in plan:
        err('R10', '%s technology %s' % (ty, tech))
    elif int(txt(p, 'iCost')) != cost_base[col(tech)] * 8:
        err('R5', '%s iCost %s, table x8 = %d' % (ty, txt(p, 'iCost'), cost_base[col(tech)] * 8))
    pp = [(txt(x, 'ProjectType'), txt(x, 'iNeeded')) for x in p.findall('PrereqProjects/PrereqProject')]
    want = [] if prev is None else [(prev[0], '1')]
    if pp != want:
        err('R10', '%s PrereqProjects %s, expected %s' % (ty, pp, want))
    if prev is not None and order.index(tech) < order.index(prev[1]):
        err('R10', '%s technology comes before its predecessor\'s' % ty)
    if not any(p.find(t) is not None for t in ('iGlobalHappiness', 'iGlobalHealth', 'iWorldHappiness',
                                               'iWorldHealth', 'CommerceModifiers', 'iGlobalMaintenanceModifier',
                                               'iInflationModifier', 'iWorldTradeRoutes')):
        err('R10', '%s has no effect of the engine list' % ty)
    if not p.findall('MapCategoryTypes/MapCategoryType'):
        err('R6', '%s has no map categories' % ty)
    n = words(texts.get('TXT_KEY_' + ty + '_PEDIA', ''))
    if not 55 <= n <= 160:
        err('R2', '%s pedia has %d words' % (ty, n))
    prev = (ty, tech)

# ------------------------------------------------------------------ R11 - R13 events
if len(trigs) != 6:
    err('R11', '%d triggers (6)' % len(trigs))


def unconditional(e):
    if txt(e, 'Building') or txt(e, 'Tech') or e.find('iCulture') is not None:
        return False
    if int(txt(e, 'iGold') or 0) < 0 or int(txt(e, 'iPopulationChange') or 0) < 0:
        return False
    return True


for tr in trigs:
    ty = txt(tr, 'Type')
    if txt(tr, 'iWeight') != '-1' or txt(tr, 'bRecurring') == '1' or txt(tr, 'bPickCity') != '1':
        err('R11', '%s: iWeight -1, not recurring, bPickCity 1' % ty)
    if txt(tr, 'iPercentGamesActive') != '100':
        err('R11', '%s iPercentGamesActive' % ty)
    req = [x.text for x in tr.findall('BuildingsRequired/Building')]
    if len(req) != 1:
        err('R11', '%s needs exactly one required building, has %s' % (ty, req))
    req = req[0] if req else None
    choices = [evs.get(x.text) for x in tr.findall('Events/Event')]
    if None in choices or not 2 <= len(choices) <= 3:
        err('R11', '%s choices missing or not 2-3' % ty)
        continue
    for e in choices:
        if txt(e, 'bPickCity') != '1':
            err('R11', '%s is not a city event' % txt(e, 'Type'))
        for sub in e.findall('BuildingExtraYields/BuildingExtraYield') + e.findall(
                'BuildingExtraCommerces/BuildingExtraCommerce'):
            if txt(sub, 'Building') != req:
                err('R13', '%s gives a bonus to %s, not to the required %s' % (txt(e, 'Type'), txt(sub, 'Building'), req))
        if int(txt(e, 'iRandomGold') or 0) and not int(txt(e, 'iGold') or 0):
            err('R11', '%s iRandomGold without iGold' % txt(e, 'Type'))
    for k in ('TXT_KEY_' + ty, 'TXT_KEY_EVENT_TRIGGER_' + ty[len('EVENTTRIGGER_'):] + '_1'):
        if k not in texts:
            err('R15', 'missing %s' % k)
    body = texts.get('TXT_KEY_EVENT_TRIGGER_' + ty[len('EVENTTRIGGER_'):] + '_1', '')
    if ty.endswith('_EPILOGUE'):
        if req != 'BUILDING_DYSON_SWARM_COORDINATOR':
            err('R12', 'the Epilogue requires %s' % req)
        for e in choices:
            if txt(e, 'Building') != 'BUILDING_HZ_KEPT_SUN' or txt(e, 'iBuildingChange') != '1':
                err('R12', '%s does not grant BUILDING_HZ_KEPT_SUN' % txt(e, 'Type'))
        if sorted(granted_by_events.get('BUILDING_HZ_KEPT_SUN', [])) != sorted(txt(e, 'Type') for e in choices):
            err('R12', 'BUILDING_HZ_KEPT_SUN is granted by other events too')
        if kinds.get('BUILDING_HZ_KEPT_SUN') != 'EVT':
            err('R12', 'BUILDING_HZ_KEPT_SUN is not an event-only building')
        if not 200 <= words(body) <= 330:
            err('R2', 'the Epilogue has %d words (200-330)' % words(body))
    else:
        if req not in kinds:
            err('R11', '%s requires %s, not a building of this batch' % (ty, req))
        if not any(unconditional(e) for e in choices):
            err('R11', '%s has no choice that can always be applied' % ty)
        if not 40 <= words(body) <= 140:
            err('R2', '%s body has %d words (40-140)' % (ty, words(body)))
    if '%s2_city' not in body:
        err('R2', '%s body does not name the city' % ty)

# ------------------------------------------------------------------ R14 units
art_types = set(txt(a, 'Type') for a in arts)
for u in units:
    ty = txt(u, 'Type')
    tech = txt(u, 'PrereqTech')
    cats = [x.text for x in u.findall('MapCategoryTypes/MapCategoryType')]
    if not cats or any('GALACTIC' in c for c in cats):
        err('R14', '%s map categories %s' % (ty, cats))
    if txt(u, 'FormationType') != 'FORMATION_TYPE_DEFAULT':
        err('R14', '%s FormationType' % ty)
    if tech in plan:
        med = unit_median.get(col(tech))
        c = int(txt(u, 'iCost'))
        if med and not med / 2 <= c <= med * 2:
            err('R14', '%s iCost %d outside half to twice the column median %d' % (ty, c, med))
    else:
        err('R14', '%s technology %s is not a DS technology' % (ty, tech))
    for suf in ('', '_PEDIA', '_HELP'):
        if not texts.get('TXT_KEY_' + ty + suf):
            err('R14', '%s lacks text %s' % (ty, suf or 'name'))
    for a in u.findall('UnitMeshGroups/UnitMeshGroup/EarlyArtDefineTag'):
        if a.text not in art_types:
            err('R14', '%s art define %s is not in the batch' % (ty, a.text))
    n = words(texts.get('TXT_KEY_' + ty + '_PEDIA', ''))
    if not 45 <= n <= 120:
        err('R2', '%s pedia has %d words (45-120)' % (ty, n))

# ------------------------------------------------------------------ R15 text keys
used = set()
for fn, s in raw_files.items():
    if fn == 'GameText':
        continue
    used |= set(re.findall(r'>(TXT_KEY_[A-Z0-9_]+)<', s))
for k in used:
    if k not in texts:
        err('R15', 'text key %s is named but not written' % k)
derived = set()
for t in plan:
    derived |= set(['TXT_KEY_' + t + s for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY')])
for k in texts:
    if k not in used and k not in derived:
        err('R15', 'text key %s is never used' % k)

# ------------------------------------------------------------------ R16 art
art_rows = io.open(os.path.join(DS, 'art_DS.tsv'), encoding='ascii').read().splitlines()
have = set()
for ln in art_rows[1:]:
    i, kind, subject, brief = ln.split('\t')
    have.add((i, kind))
    if len(re.findall(r'[.!?](\s|$)', brief)) < 2:
        err('R16', '%s %s brief is shorter than two sentences' % (i, kind))
need = set()
for t in plan:
    need.add(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon'))
for b in blds:
    i = 'hz_' + txt(b, 'Type')[len('BUILDING_HZ_'):].lower()
    need.add((i, 'icon'))
    if kinds[txt(b, 'Type')] in ('WW', 'NW'):
        need.add((i, 'splash'))
for p in projs:
    i = 'hz_proj_' + txt(p, 'Type')[len('PROJECT_HZ_'):].lower()
    need |= set([(i, 'icon'), (i, 'splash')])
    if txt(p, 'Button') != 'Art/Interface/Buttons/Horizons/%s.dds' % i:
        err('R16', '%s button %s' % (txt(p, 'Type'), txt(p, 'Button')))
for u in units:
    need.add(('hz_' + txt(u, 'Type')[len('UNIT_HZ_'):].lower(), 'icon'))
for tr in trigs:
    i = 'hz_ds_' + txt(tr, 'Type')[len('EVENTTRIGGER_HZ_DS_'):].lower()
    need.add((i, 'event'))
    if txt(tr, 'EventArt') != 'Art/Event_Images/Horizons/%s.dds' % i:
        err('R16', '%s EventArt %s' % (txt(tr, 'Type'), txt(tr, 'EventArt')))
for x in sorted(need - have):
    err('R16', 'no art row %s %s' % x)
for x in sorted(have - need):
    err('R16', 'art row %s %s has no subject in the batch' % x)
if len(concepts) != 2:
    err('R2', '%d concept pages (2)' % len(concepts))

print('verify_ds: %d buildings (%d REG, %d WW, %d NW, %d event-only), %d projects, %d triggers / %d events, %d units, '
      '%d concepts, %d text keys, %d art rows' % (len(blds), n_reg, n_ww,
                                                 sum(1 for k in kinds.values() if k == 'NW'),
                                                 sum(1 for k in kinds.values() if k == 'EVT'), len(projs), len(trigs),
                                                 len(evs), len(units), len(concepts), len(texts), len(art_rows) - 1))
for e in ERR:
    print('  ERROR ' + e)
print('verify_ds: %d errors' % len(ERR))
sys.exit(1 if ERR else 0)
