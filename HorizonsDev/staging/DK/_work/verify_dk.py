# -*- coding: ascii -*-
"""Checker for Horizons batch DK (round 8 "Crescendo", the Chronicle): the rules of this batch that the general
validator cannot know. Read-only; reads the generated files, never the generator's table.

    python verify_dk.py        -> prints every failure and a last line "verify_dk: N checks, M failures"

Rules: ROUND8_GUIDE 1.3, 1.4, 5.1-5.3, 5.6, 14; ENGINE_FACTS_R8_ENDGAME 1b, 4b, 8a, 8b, 8d, 10; notes_DA.md section 4;
the event traps of memory c2c-event-authoring-gotchas (one plainly free choice, no iTechPercent, bxc on the trigger's
own building, great-person UNITS only in Earth-only cities).
"""
import io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DK = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DK))
MODS = os.path.join(DK, 'Modules', 'Horizons')
TEXT = os.path.join(DK, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DK_CIV4GameText.xml')
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
DA_VICTORY = os.path.join(HZ, 'staging', 'DA', 'Modules', 'Horizons', 'Horizons_DA_CIV4VictoryInfo.xml')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())

CHECKS = [0]
FAILS = []


def ok(cond, msg):
    CHECKS[0] += 1
    if not cond:
        FAILS.append(msg)
    return cond


# ---------------------------------------------------------------- fixed facts of the guide (5.2) and the plan
STATIONS = {   # Type: (number, display name, kind)
    'BUILDING_HZ_CHRONICLE_HALL': (1, 'Hall of the Ages', 'built'),
    'BUILDING_HZ_CHRONICLE_CRAFTS': (2, 'The Crafts Remembered', 'marker'),
    'BUILDING_HZ_CHRONICLE_WONDERS': (3, 'The Wonders Kept', 'marker'),
    'BUILDING_HZ_CHRONICLE_FINALE': (4, 'The Long Chronicle', 'finale'),
}
HALL_TECH = 'TECH_HZ_DEEP_TIME_ARCHIVES'
HALL_CAPSTONES = ['BUILDING_HZ_CAPSTONE_TALE', 'BUILDING_HZ_CAPSTONE_BRUSH']
VICTORY = 'VICTORY_HZ_CHRONICLE'
ALL_SOL = {'MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
           'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC'}
TECH_EFFECT_WHITELIST = re.compile(r'^(iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|'
                                   r'iFeatureProductionModifier:\d+|iGlobalTradeModifier:5|'
                                   r'iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:\d+)$')
PROJECT_EFFECTS = {'iGlobalHappiness', 'iGlobalHealth', 'iWorldHappiness', 'iWorldHealth', 'iWorldTradeRoutes',
                   'iInflationModifier', 'CommerceModifiers', 'iGlobalMaintenanceModifier',
                   'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier', 'iConnectedCityMaintenanceModifier',
                   'iTechShare', 'iNukeInterception'}


def plan():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if ln.strip():
            d = dict(zip(head, ln.split('\t')))
            rows[d['type']] = d
    return rows


PLAN_ALL = plan()
PLAN_DK = dict((t, d) for t, d in PLAN_ALL.items() if d.get('thread') == 'DK')


def table_cost(tech, mult):
    return COST_BASE[int(PLAN_ALL[tech]['cost_col'])] * mult


# ---------------------------------------------------------------- read the generated files
def parse(name):
    p = os.path.join(MODS, name)
    ok(os.path.isfile(p), 'missing file %s' % name)
    raw = io.open(p, encoding='ascii').read()
    for c in re.findall(r'<!--(.*?)-->', raw, re.S):
        ok('--' not in c, '%s: "--" inside a comment' % name)
    return ET.fromstring(raw.encode('ascii'))


def strip_ns(root):
    for el in root.iter():
        if isinstance(el.tag, str) and '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def tx(el, tag, default=None):
    c = el.find(tag)
    return c.text.strip() if c is not None and c.text is not None else default


B_ROOT = strip_ns(parse('Horizons_DK_CIV4BuildingInfos.xml'))
P_ROOT = strip_ns(parse('Horizons_DK_CIV4ProjectInfo.xml'))
T_ROOT = strip_ns(parse('Horizons_DK_CIV4EventTriggerInfos.xml'))
E_ROOT = strip_ns(parse('Horizons_DK_CIV4EventInfos.xml'))
C_ROOT = strip_ns(parse('Horizons_DK_CIV4NewConceptInfos.xml'))
ok(B_ROOT.tag == 'Civ4BuildingInfos' and B_ROOT.find('BuildingInfos') is not None, 'building file root')
ok(P_ROOT.tag == 'Civ4ProjectInfo' and P_ROOT.find('ProjectInfos') is not None, 'project file root')
ok(T_ROOT.tag == 'Civ4EventTriggerInfos' and T_ROOT.find('EventTriggerInfos') is not None, 'trigger file root')
ok(E_ROOT.tag == 'Civ4EventInfos' and E_ROOT.find('EventInfos') is not None, 'event file root')
ok(C_ROOT.tag == 'Civ4NewConceptInfos' and C_ROOT.find('NewConceptInfos') is not None, 'concept file root')
BUILD = dict((tx(b, 'Type'), b) for b in B_ROOT.iter('BuildingInfo'))
PROJ = dict((tx(p, 'Type'), p) for p in P_ROOT.iter('ProjectInfo'))
TRIG = dict((tx(t, 'Type'), t) for t in T_ROOT.iter('EventTriggerInfo'))
EVNT = dict((tx(e, 'Type'), e) for e in E_ROOT.iter('EventInfo'))
CONC = dict((tx(c, 'Type'), c) for c in C_ROOT.iter('NewConceptInfo'))

TXT = {}
traw = io.open(TEXT, encoding='ascii').read()
for k, v in re.findall(r'<Tag>([^<]+)</Tag>\s*<English>([^<]*)</English>', traw):
    ok(k not in TXT, 'duplicate text key %s' % k)
    TXT[k] = v
ok(len(TXT) == traw.count('<TEXT>'), 'every TEXT has Tag + English')


def cats(b):
    return set(c.text for c in b.iter('MapCategoryType'))


def victory_thresholds(el):
    return [(tx(v, 'VictoryType'), tx(v, 'iThreshold')) for v in el.iter('VictoryThreshold')]


def amounts(b):
    return dict((tx(p, 'BuildingType'), int(tx(p, 'iNumBuildingNeeded'))) for p in b.iter('PrereqBuilding'))


def name_of(t):
    return TXT.get('TXT_KEY_' + t)


# ---------------------------------------------------------------- 1. every Type of the pack's form, every text present
for t, b in BUILD.items():
    ok(re.match(r'^BUILDING_HZ_[A-Z0-9_]+$', t), '%s: Type form' % t)
    for tag in ('Description', 'Civilopedia', 'Strategy', 'Help'):
        k = tx(b, tag)
        if k is not None:
            ok(k in TXT, '%s: text key %s missing' % (t, k))
    ok(tx(b, 'ArtDefineTag') == 'ART_DEF_' + t, '%s: ArtDefineTag' % t)
    ok(b.find('VictoryPrereq') is None, '%s: VictoryPrereq is forbidden (guide 5.1)' % t)
    ok(cats(b), '%s: MapCategoryTypes' % t)

# ---------------------------------------------------------------- 2. the stations (guide 5.2)
for t, (num, name, kind) in STATIONS.items():
    if not ok(t in BUILD, 'station %d %s missing' % (num, t)):
        continue
    b = BUILD[t]
    ok(name_of(t) == name, '%s: display name %r, guide says %r' % (t, name_of(t), name))
    ok(victory_thresholds(b) == [(VICTORY, '1')], '%s: VictoryThresholds must be exactly %s 1' % (t, VICTORY))
    if kind == 'built':
        ok(tx(b, 'iMaxPlayerInstances') == '1' and b.find('iMaxGlobalInstances') is None, '%s: a National Wonder' % t)
        ok(tx(b, 'PrereqTech') == HALL_TECH, '%s: technology %s (guide 5.2)' % (t, HALL_TECH))
        ok(amounts(b) == dict((c, 1) for c in HALL_CAPSTONES), '%s: needs exactly the capstones TALE and BRUSH' % t)
        ok(tx(b, 'bForceNoPrereqScaling') == '1', '%s: bForceNoPrereqScaling' % t)
        ok(tx(b, 'bNeverCapture') == '1', '%s: bNeverCapture' % t)
        ok(int(tx(b, 'iCost')) == table_cost(HALL_TECH, 2), '%s: cost = table x2' % t)
        ok(b.find('CommerceChanges') is not None, '%s: real effects (the AI must want it)' % t)
    elif kind == 'marker':
        ok(tx(b, 'iCost') == '-1', '%s: marker iCost -1' % t)
        ok(b.find('PrereqTech') is None, '%s: marker without PrereqTech' % t)
        ok(tx(b, 'bNeverCapture') == '1' and tx(b, 'bNukeImmune') == '1', '%s: bNeverCapture + bNukeImmune' % t)
        ok(b.find('iMaxGlobalInstances') is None and b.find('iMaxPlayerInstances') is None,
           '%s: no instance limits (keeps markers out of the Mastery wonder count)' % t)
        ok(cats(b) == ALL_SOL, '%s: every Sol map category (the capital may be anywhere)' % t)
        h = TXT.get(tx(b, 'Help') or '', '')
        ok(h and 'cannot be built' in h and 'capital' in h, '%s: Help states the rule' % t)
    else:
        ok(tx(b, 'iMaxGlobalInstances') == '1', '%s: finale is a World Wonder' % t)
        ok(tx(b, 'iHurryCostModifier') == '10000', '%s: iHurryCostModifier 10000' % t)
        ok(tx(b, 'MovieDefineTag') == 'ART_DEF_MOVIE_' + t[len('BUILDING_'):], '%s: MovieDefineTag' % t)
        others = sorted(s for s in STATIONS if s != t)
        ok(amounts(b) == dict((s, 1) for s in others), '%s: PrereqAmountBuildings = the other stations, 1 each' % t)
        ok(tx(b, 'bForceNoPrereqScaling') == '1', '%s: bForceNoPrereqScaling' % t)
        ok(100000 <= int(tx(b, 'iCost')) <= 200000, '%s: cost about 150,000' % t)
        ok(tx(b, 'PrereqTech') in PLAN_DK, '%s: on a technology of the Chronicle' % t)
        ok(b.find('iGlobalHappiness') is not None and b.find('GlobalCommerceModifiers') is not None,
           '%s: effects worth its price' % t)
for t, b in BUILD.items():
    if t not in STATIONS:
        ok(not victory_thresholds(b), '%s: VictoryThresholds only on stations' % t)

# ---------------------------------------------------------------- 3. costs, classes, space rules
COUNT = {'REG': 0, 'WW': 0}
for t, b in BUILD.items():
    if t in STATIONS:
        continue
    c = int(tx(b, 'iCost'))
    if c == -1:
        ok(b.find('PrereqTech') is None and tx(b, 'bNeverCapture') == '1', '%s: event-only building' % t)
        continue
    tech = tx(b, 'PrereqTech')
    ok(tech in PLAN_DK, '%s: technology %s is not one of the Chronicle (plan thread DK)' % (t, tech))
    if tx(b, 'iMaxGlobalInstances') == '1':
        COUNT['WW'] += 1
        ok(c == table_cost(tech, 6), '%s: WW cost %d, table says %d' % (t, c, table_cost(tech, 6)))
        ok(tx(b, 'MovieDefineTag') == 'ART_DEF_MOVIE_' + t[len('BUILDING_'):], '%s: MovieDefineTag' % t)
        ok(tx(b, 'iConquestProb') == '100', '%s: iConquestProb 100' % t)
    elif tx(b, 'iMaxPlayerInstances') == '1':
        ok(False, '%s: no National Wonder besides the Hall in this batch' % t)
    else:
        COUNT['REG'] += 1
        ok(c == table_cost(tech, 1), '%s: cost %d, table says %d' % (t, c, table_cost(tech, 1)))
        ok(b.find('MovieDefineTag') is None, '%s: ordinary building without movie' % t)
    if cats(b) - {'MAPCATEGORY_EARTH'}:
        ok(tx(b, 'iHurryCostModifier') == '10000', '%s: space building iHurryCostModifier 10000' % t)
ok(6 <= COUNT['REG'] <= 8, 'ordinary buildings %d, guide 5.3 wants 6-8' % COUNT['REG'])
ok(3 <= COUNT['WW'] <= 4, 'World Wonders %d, guide 5.3 wants 3-4' % COUNT['WW'])
space = sum(1 for t, b in BUILD.items() if t not in STATIONS and int(tx(b, 'iCost')) > 0
            and cats(b) - {'MAPCATEGORY_EARTH'})
ok(space * 2 > COUNT['REG'] + COUNT['WW'], 'most of the working buildings serve space cities (%d)' % space)
techs_used = set(tx(b, 'PrereqTech') for t, b in BUILD.items() if t not in STATIONS and tx(b, 'PrereqTech'))
for t in PLAN_DK:
    ok(t in techs_used, '%s unlocks no building of the batch' % t)

# ---------------------------------------------------------------- 4. the megaproject chain (guide 5.3, template 8d)
ok(len(PROJ) == 3, 'three projects (%d)' % len(PROJ))
prev = None
for t in [tx(p, 'Type') for p in P_ROOT.iter('ProjectInfo')]:
    p = PROJ[t]
    ok(t.startswith('PROJECT_HZ_DK_'), '%s: Type PROJECT_HZ_DK_...' % t)
    ok(tx(p, 'TechPrereq') in PLAN_DK, '%s: technology of the Chronicle' % t)
    ok(tx(p, 'iMaxTeamInstances') == '1' or tx(p, 'iMaxGlobalInstances') == '1', '%s: team or world unique' % t)
    ok(int(tx(p, 'iCost')) == table_cost(tx(p, 'TechPrereq'), 8), '%s: cost = table x8' % t)
    pre = [tx(q, 'ProjectType') for q in p.iter('PrereqProject')]
    ok(pre == ([prev] if prev else []), '%s: requires exactly the project before it (%s)' % (t, pre))
    for q in p.iter('PrereqProject'):
        ok(int(tx(q, 'iNeeded')) >= 1, '%s: iNeeded >= 1' % t)
    eff = [c.tag for c in p if c.tag in PROJECT_EFFECTS]
    ok(len(eff) == 1, '%s: exactly one empire-wide effect (%s)' % (t, eff))
    for bad in ('bSpaceship', 'VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds', 'AnyoneProjectPrereq'):
        ok(p.find(bad) is None, '%s: no %s' % (t, bad))
    ok(tx(p, 'Description') in TXT and tx(p, 'Civilopedia') in TXT, '%s: texts' % t)
    ok(cats(p), '%s: MapCategoryTypes' % t)
    if prev:
        ok(float(PLAN_DK[tx(p, 'TechPrereq')]['x_new']) >= float(PLAN_DK[tx(PROJ[prev], 'TechPrereq')]['x_new']),
           '%s: its technology is not earlier than the stage before' % t)
    prev = t

# ---------------------------------------------------------------- 5. chronicle events and the Epilogue
ok(len(TRIG) == 7, 'six chronicle events + the Epilogue (%d triggers)' % len(TRIG))
req = {}
for t, tr in TRIG.items():
    ok(t.startswith('EVENTTRIGGER_HZ_DK_'), '%s: Type EVENTTRIGGER_HZ_DK_...' % t)
    ok(tx(tr, 'iWeight') == '-1', '%s: iWeight -1' % t)
    ok(tx(tr, 'bRecurring') in (None, '0'), '%s: not recurring' % t)
    ok(tx(tr, 'bPickCity') == '1', '%s: bPickCity' % t)
    ok(tx(tr, 'iPercentGamesActive') == '100', '%s: iPercentGamesActive 100' % t)
    ok(tr.find('PythonCanDo') is None, '%s: not paced (no PythonCanDo)' % t)
    bl = [b.text for b in tr.iter('Building')]
    ok(len(bl) == 1 and bl[0] in BUILD, '%s: requires one building of this batch' % t)
    ok(tx(tr, 'iNumBuildings') == '1', '%s: iNumBuildings 1' % t)
    news = [x.text for x in tr.find('WorldNewsTexts').iter('Text')] if tr.find('WorldNewsTexts') is not None else []
    ok(news and all(k in TXT for k in news), '%s: world news text (rivals hear of it)' % t)
    body = [x.text for x in tr.iter('Text') if x.text not in news]
    ok(body and all(k in TXT for k in body), '%s: popup text' % t)
    ok(tx(tr, 'EventArt') == 'Art/Event_Images/Horizons/hz_%s.dds' % t[len('EVENTTRIGGER_HZ_'):].lower(), '%s: EventArt' % t)
    req[t] = bl[0] if bl else None
    evs = [e.text for e in tr.find('Events').iter('Event')]
    ok(len(evs) == 3, '%s: three choices' % t)
    earth_only = cats(BUILD[bl[0]]) == {'MAPCATEGORY_EARTH'} if bl and bl[0] in BUILD else False
    for i, en in enumerate(evs):
        if not ok(en in EVNT, '%s: event %s missing' % (t, en)):
            continue
        e = EVNT[en]
        ok(tx(e, 'Description') in TXT, '%s: button text' % en)
        ok(tx(e, 'bPickCity') == '1', '%s: bPickCity' % en)
        for bad in ('iTechPercent', 'Tech', 'iCulture', 'iPopulationChange', 'bGlobal'):
            ok(e.find(bad) is None, '%s: no %s' % (en, bad))
        g = tx(e, 'iGold')
        ok(g is None or int(g) >= 0, '%s: no gold price' % en)
        for bx in e.iter('BuildingExtraCommerce'):
            ok(tx(bx, 'Building') == bl[0], '%s: BuildingExtraCommerce on the trigger building only' % en)
        if e.find('FreeUnit') is not None:
            ok(earth_only, '%s: great-person UNIT only where the city is Earth-only (else a great specialist)' % en)
        if i == 0:
            fx = [c.tag for c in e if c.tag not in ('Type', 'Description', 'bPickCity', 'Button', 'iAIValue')]
            if t.endswith('_EPILOGUE'):
                fx = [f for f in fx if f not in ('Building', 'iBuildingChange')]
            ok(fx == ['iHappyTurns'], '%s: choice 1 is the plainly free one (%s)' % (en, fx))
        if t.endswith('_EPILOGUE'):
            ok(tx(e, 'Building') == 'BUILDING_HZ_POSSESSION_FOR_ALL_TIME' and tx(e, 'iBuildingChange') == '1',
               '%s: every Epilogue choice grants the lasting reward' % en)
ok(set(req.values()) >= set(STATIONS), 'one chronicle event per station (the finale\'s is the Epilogue)')
ok(req.get('EVENTTRIGGER_HZ_DK_EPILOGUE') == 'BUILDING_HZ_CHRONICLE_FINALE', 'the Epilogue fires on the finale')
rw = BUILD.get('BUILDING_HZ_POSSESSION_FOR_ALL_TIME')
if ok(rw is not None, 'the Epilogue reward building exists'):
    ok(tx(rw, 'iCost') == '-1' and rw.find('PrereqTech') is None, 'reward: event-only (iCost -1, no technology)')
    ok(cats(rw) >= cats(BUILD['BUILDING_HZ_CHRONICLE_FINALE']), 'reward: buildable wherever the finale stands')
    ok(rw.find('iGlobalHappiness') is not None and rw.find('GlobalCommerceModifiers') is not None,
       'reward: strong empire-wide effects')
ok(len(EVNT) == sum(len(list(tr.find('Events').iter('Event'))) for tr in TRIG.values()), 'no orphan events')

# ---------------------------------------------------------------- 6. technologies: tsv + four texts
rows = io.open(os.path.join(DK, 'techs_DK.tsv'), encoding='ascii').read().splitlines()
ok(rows[0] == 'type\tadvisor\tflavors\teffects\tquote_source', 'techs_DK.tsv header')
seen = set()
n_eff = 0
for r in rows[1:]:
    f = r.split('\t')
    if not ok(len(f) == 5, 'techs_DK.tsv row has 5 fields: %s' % r[:40]):
        continue
    t, adv, fl, effx, qs = f
    seen.add(t)
    ok(t in PLAN_DK, '%s: not a DK row of the plan' % t)
    ok(adv in ('ADVISOR_ECONOMY', 'ADVISOR_SCIENCE', 'ADVISOR_MILITARY', 'ADVISOR_CULTURE', 'ADVISOR_RELIGION',
               'ADVISOR_GROWTH'), '%s: advisor' % t)
    fls = fl.split(';')
    ok(2 <= len(fls) <= 4 and all(re.match(r'^FLAVOR_[A-Z]+:([1-9]|10)$', x) for x in fls), '%s: flavors' % t)
    ok(all(int(x.split(':')[1]) <= 3 for x in fls if x.startswith('FLAVOR_MILITARY')), '%s: military flavour <= 3' % t)
    if effx:
        n_eff += 1
        ok(TECH_EFFECT_WHITELIST.match(effx), '%s: effect %s not on the whitelist' % (t, effx))
    ok(len(qs) > 20, '%s: quote source' % t)
    base = 'TXT_KEY_' + t
    ok(TXT.get(base) == PLAN_DK[t]['name'], '%s: name = plan display name' % t)
    for suf in ('_PEDIA', '_QUOTE', '_STRATEGY'):
        ok(base + suf in TXT, '%s: text %s' % (t, suf))
    q = TXT.get(base + '_QUOTE', '')
    ok(len(q) <= 220 and re.match(r'^".+" - [A-Z][^"]+$', q), '%s: quote format / length %d' % (t, len(q)))
ok(seen == set(PLAN_DK), 'techs_DK.tsv covers exactly the DK rows of the plan')
ok(n_eff <= len(PLAN_DK) // 3, 'at most a third of the technologies carry a direct effect')

# ---------------------------------------------------------------- 7. text rules
for k, v in TXT.items():
    ok(all(ord(ch) < 128 for ch in v), '%s: ASCII only' % k)
    ok(not re.search(r'%(?!s[12]_)', v), '%s: no percent sign' % k)
    ok('--' not in v, '%s: no long dash' % k)
level = re.search(r'<Type>VICTORY_HZ_CHRONICLE</Type>.*?<CityCulture>CULTURELEVEL_(\w+)</CityCulture>.*?'
                  r'<iNumCultureCities>(\d+)</iNumCultureCities>', io.open(DA_VICTORY, encoding='utf-8').read(), re.S)
if ok(level is not None, 'DA victory file readable (culture condition)'):
    word = level.group(1).capitalize()
    for k in ('TXT_KEY_BUILDING_HZ_CHRONICLE_FINALE_HELP', 'TXT_KEY_CONCEPT_HZ_DK_CHRONICLE_PEDIA'):
        ok('%s culture' % word in TXT.get(k, ''), '%s: names the culture level batch DA set (%s)' % (k, word))

# ---------------------------------------------------------------- 8. concept pages: links resolve
known = set(R['types']) | set(PLAN_ALL) | set(BUILD) | set(PROJ) | set(CONC)
known |= set('BUILDING_HZ_CAPSTONE_' + x for x in ('TALE', 'BRUSH'))
LIVE_HZ = os.path.join(os.path.dirname(HZ), 'Assets', 'Modules', 'Horizons')     # the installed pack (rounds 1-7)
for fn in os.listdir(LIVE_HZ):
    if fn.endswith('.xml'):
        known |= set(re.findall(r'<Type>([A-Z0-9_]+)</Type>', io.open(os.path.join(LIVE_HZ, fn), encoding='utf-8',
                                                                         errors='replace').read()))
ok(len(CONC) == 2, 'two concept pages')
for t, c in CONC.items():
    ok(t.startswith('CONCEPT_HZ_DK_'), '%s: Type' % t)
    body = TXT.get(tx(c, 'Civilopedia'), '')
    ok(tx(c, 'Description') in TXT and body, '%s: texts' % t)
    for target in re.findall(r'\[LINK=([A-Z0-9_]+)\]', body):
        ok(target in known, '%s: link to unknown %s' % (t, target))
    ok(body.count('[LINK=') == body.count('[\\LINK]'), '%s: links closed' % t)

# ---------------------------------------------------------------- 9. art requests (guide 14)
art = io.open(os.path.join(DK, 'art_DK.tsv'), encoding='ascii').read().splitlines()
ok(art[0] == 'id\tkind\tsubject\tbrief', 'art_DK.tsv header')
have = set()
for r in art[1:]:
    f = r.split('\t')
    if ok(len(f) == 4, 'art row has 4 fields: %s' % r[:40]):
        ok((f[0], f[1]) not in have, 'art row twice: %s %s' % (f[0], f[1]))
        have.add((f[0], f[1]))
        ok(f[1] in ('icon', 'splash', 'event'), 'art kind %s' % f[1])
        ok(len(f[3].split()) >= 20, 'art brief too short: %s %s' % (f[0], f[1]))
for t in PLAN_DK:
    ok(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon') in have, '%s: tech icon' % t)
for t, b in BUILD.items():
    i = 'hz_' + t[len('BUILDING_HZ_'):].lower()
    ok((i, 'icon') in have, '%s: icon' % t)
    if b.find('MovieDefineTag') is not None:
        ok((i, 'splash') in have, '%s: splash' % t)
for t, p in PROJ.items():
    i = 'hz_proj_' + t[len('PROJECT_HZ_'):].lower()
    ok((i, 'icon') in have and (i, 'splash') in have, '%s: icon + splash' % t)
    ok(tx(p, 'Button') == 'Art/Interface/Buttons/Horizons/%s.dds' % i, '%s: Button path' % t)
for t in TRIG:
    ok(('hz_' + t[len('EVENTTRIGGER_HZ_'):].lower(), 'event') in have, '%s: event picture' % t)

# ---------------------------------------------------------------- 10. display names unique inside the batch
names = [name_of(t) for t in list(BUILD) + list(PROJ)] + [name_of(t) for t in PLAN_DK]
ok(len(names) == len(set(names)), 'display names unique inside the batch')

for f in FAILS:
    print('FAIL ' + f)
print('verify_dk: %d checks, %d failures' % (CHECKS[0], len(FAILS)))
sys.exit(1 if FAILS else 0)
