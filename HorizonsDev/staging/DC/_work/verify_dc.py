# -*- coding: ascii -*-
"""verify_dc.py - checker of the rules of batch DC (round 8, the Concord) that the general validator cannot know.

    python verify_dc.py

Reads the GENERATED files (not gen_dc.py) with a real XML parser and checks: guide 5.1-5.3 / 5.6, ENGINE_FACTS_R8_ENDGAME
3 and 8a-8d, notes_DA section 4 (exactly one secretary vote, six Charter articles, markers), ROUND3 space rules, the
cost table, the event rules of the destiny chronicle events and the Epilogue, the texts, the art rows and the plan.
Prints every finding and a last line "verify_dc: ERRORS n   WARNINGS m".
"""
import glob, io, json, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DC = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(DC))
if len(sys.argv) > 1:                       # self-test: check a damaged copy of the batch folder
    DC = os.path.abspath(sys.argv[1])
MODS = os.path.join(DC, 'Modules', 'Horizons')
TEXT = os.path.join(DC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DC_CIV4GameText.xml')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())

ERR, WARN = [], []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


def strip(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def load(name):
    p = os.path.join(MODS, name)
    if not os.path.exists(p):
        err('missing file %s' % name)
        return None
    return strip(ET.parse(p).getroot())


def t(el, tag, default=None):
    x = el.find(tag)
    return x.text.strip() if x is not None and x.text is not None else default


def ints(el, tag):
    v = t(el, tag)
    return int(v) if v is not None else None


# ---------------------------------------------------------------------------------------------------- plan and texts
plan = {}
lines = io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()
hd = lines[0].split('\t')
for ln in lines[1:]:
    d = dict(zip(hd, ln.split('\t')))
    if d.get('type'):
        plan[d['type']] = d
DC_TECHS = sorted(x for x, d in plan.items() if d.get('thread') == 'DC')
if len(DC_TECHS) != 4:
    err('plan: %d DC technologies, expected 4' % len(DC_TECHS))


def cost(tech, mult):
    return COST_BASE[int(plan[tech]['cost_col'])] * mult


texts = {}
tr = strip(ET.parse(TEXT).getroot())
for x in tr.findall('TEXT'):
    k = t(x, 'Tag')
    if k in texts:
        err('text key %s twice' % k)
    texts[k] = t(x, 'English', '')
used = set()


def need(k, where):
    used.add(k)
    if k not in texts:
        err('%s: text key %s missing' % (where, k))


for k, v in texts.items():
    if any(ord(c) > 127 for c in v):
        err('%s: non-ASCII' % k)
    if re.search(r'%(?!s[12]_|d1)', v) or any(c in v for c in '<>&') or '--' in v:
        err('%s: forbidden character (percent, angle bracket, ampersand or double dash)' % k)

# techs: four texts each, quote format, techs_DC.tsv
tsv = io.open(os.path.join(DC, 'techs_DC.tsv'), encoding='utf-8').read().splitlines()
if tsv[0] != 'type\tadvisor\tflavors\teffects\tquote_source':
    err('techs_DC.tsv header')
rows = dict((r.split('\t')[0], r.split('\t')) for r in tsv[1:] if r.strip())
if sorted(rows) != DC_TECHS:
    err('techs_DC.tsv rows %s != plan %s' % (sorted(rows), DC_TECHS))
WHITE = re.compile(r'^(|iTradeRoutes:1|iHealth:1|iHappiness:1|iWorkerSpeedModifier:(5|10)|iGlobalTradeModifier:5|'
                   r'iGlobalForeignTradeModifier:(5|10)|iTradeMissionModifier:\d+)$')
n_eff = 0
for tech in DC_TECHS:
    r = rows.get(tech)
    if not r:
        continue
    if r[1] not in ('ADVISOR_ECONOMY', 'ADVISOR_SCIENCE', 'ADVISOR_MILITARY', 'ADVISOR_CULTURE', 'ADVISOR_RELIGION',
                    'ADVISOR_GROWTH'):
        err('%s: advisor %s' % (tech, r[1]))
    fl = r[2].split(';')
    if not 2 <= len(fl) <= 4 or any(not re.match(r'^FLAVOR_[A-Z]+:(10|[1-9])$', f) for f in fl):
        err('%s: flavors %s' % (tech, r[2]))
    if any(f.startswith('FLAVOR_MILITARY:') and int(f.split(':')[1]) > 3 for f in fl):
        err('%s: FLAVOR_MILITARY above 3' % tech)
    if not WHITE.match(r[3]):
        err('%s: effect %s not on the whitelist' % (tech, r[3]))
    n_eff += 1 if r[3] else 0
    if not r[4]:
        err('%s: no quote source' % tech)
    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        need('TXT_KEY_' + tech + suf, tech)
    if texts.get('TXT_KEY_' + tech) != plan[tech]['name']:
        err('%s: name text %r != plan %r' % (tech, texts.get('TXT_KEY_' + tech), plan[tech]['name']))
    q = texts.get('TXT_KEY_' + tech + '_QUOTE', '')
    if len(q) > 220 or not re.match(r'^".+\." - [A-Z][^"]+$', q):
        err('%s: quote format %r' % (tech, q))
if n_eff * 3 > len(DC_TECHS):
    err('more than a third of the technologies carry an effect')

# ---------------------------------------------------------------------------------------------------- buildings
SOL = set(['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
           'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC'])
FIXED = {'BUILDING_HZ_CONCORD_ENVOYS': ('School of Interplanetary Envoys', 'built'),
         'BUILDING_HZ_CONCORD_SPEAKER': ('First Speaker of Sol', 'marker'),
         'BUILDING_HZ_CONCORD_CHARTER': ('The Charter of Sol', 'marker'),
         'BUILDING_HZ_CONCORD_OPEN_SKIES': ('Open Skies', 'marker'),
         'BUILDING_HZ_CONCORD_FINALE': ('The Concord of Sol', 'finale')}
DC_TECH_SET = set(DC_TECHS)
bx = load('Horizons_DC_CIV4BuildingInfos.xml')
B = {}
for e in bx.find('BuildingInfos').findall('BuildingInfo'):
    B[t(e, 'Type')] = e
for k in list(FIXED) + ['BUILDING_HZ_SOL_ASSEMBLY']:
    if k not in B:
        err('fixed Type %s missing' % k)


def cats_of(e):
    m = e.find('MapCategoryTypes')
    return [t(c, '.') or c.text.strip() for c in m.findall('MapCategoryType')] if m is not None else []


def threshold_of(e):
    vt = e.find('VictoryThresholds')
    if vt is None:
        return None
    out = [(t(v, 'VictoryType'), ints(v, 'iThreshold')) for v in vt.findall('VictoryThreshold')]
    return out


def amount_of(e):
    m = e.find('PrereqAmountBuildings')
    return dict((t(p, 'BuildingType'), ints(p, 'iNumBuildingNeeded')) for p in m.findall('PrereqBuilding')) \
        if m is not None else {}


def envoy_slots(e):
    m = e.find('SpecialistCounts')
    if m is None:
        return 0
    return sum(ints(s, 'iSpecialistCount') for s in m.findall('SpecialistCount')
               if t(s, 'SpecialistType') == 'SPECIALIST_HZ_ENVOY')


n = {'REG': 0, 'WW': 0, 'NW': 0}
envoy_buildings = 0
for typ, e in B.items():
    where = typ
    if not typ.startswith('BUILDING_HZ_'):
        err('%s: Type prefix' % typ)
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        if t(e, tag) != 'TXT_KEY_%s%s' % (typ, {'Description': '', 'Civilopedia': '_PEDIA', 'Strategy': '_STRATEGY'}[tag]):
            err('%s: %s key' % (typ, tag))
        need(t(e, tag), where)
    if t(e, 'ArtDefineTag') != 'ART_DEF_' + typ:
        err('%s: ArtDefineTag' % typ)
    if e.find('VictoryPrereq') is not None:
        err('%s: VictoryPrereq is forbidden (guide 5.1)' % typ)
    if t(e, 'DiploVoteType') and typ != 'BUILDING_HZ_SOL_ASSEMBLY':
        err('%s: DiploVoteType only on the Assembly' % typ)
    c = cats_of(e)
    if not c:
        err('%s: no MapCategoryTypes' % typ)
    icost = ints(e, 'iCost')
    glob_ = ints(e, 'iMaxGlobalInstances')
    play = ints(e, 'iMaxPlayerInstances')
    thr = threshold_of(e)
    if envoy_slots(e):
        envoy_buildings += 1
    fixed = FIXED.get(typ)
    if fixed and texts.get(t(e, 'Description')) != fixed[0]:
        err('%s: display name %r, fixed %r' % (typ, texts.get(t(e, 'Description')), fixed[0]))
    if fixed:
        if thr != [('VICTORY_HZ_CONCORD', 1)]:
            err('%s: station without VictoryThreshold VICTORY_HZ_CONCORD 1 (%s)' % (typ, thr))
    elif thr:
        err('%s: VictoryThresholds on a building that is not a station' % typ)
    if icost == -1:                                         # markers and the Epilogue's reward
        if e.find('PrereqTech') is not None:
            err('%s: a granted building has a PrereqTech' % typ)
        for tag in ('bNeverCapture', 'bNukeImmune'):
            if ints(e, tag) != 1:
                err('%s: granted building without %s 1' % (typ, tag))
        if set(c) != SOL:
            err('%s: granted building must list every Sol map category' % typ)
        if not t(e, 'Help'):
            err('%s: granted building without Help' % typ)
        else:
            need(t(e, 'Help'), where)
        if fixed and fixed[1] != 'marker':
            err('%s: the guide makes it %s, not a marker' % (typ, fixed[1]))
        continue
    if fixed and fixed[1] == 'marker':
        err('%s: marker with iCost %s' % (typ, icost))
    tech = t(e, 'PrereqTech')
    hurry = ints(e, 'iHurryCostModifier')
    space = any(x != 'MAPCATEGORY_EARTH' for x in c)
    if space and hurry != 10000:
        err('%s: space building without iHurryCostModifier 10000' % typ)
    if typ == 'BUILDING_HZ_CONCORD_FINALE':
        if glob_ != 1:
            err('finale: not a World Wonder')
        if not 100000 <= icost <= 200000:
            err('finale: iCost %s outside 100,000-200,000' % icost)
        if hurry != 10000 or not t(e, 'MovieDefineTag'):
            err('finale: iHurryCostModifier 10000 and MovieDefineTag')
        want = dict((k, 1) for k in FIXED if k != typ)
        if amount_of(e) != want:
            err('finale: PrereqAmountBuildings %s != the other four stations x1' % amount_of(e))
        if ints(e, 'bForceNoPrereqScaling') != 1:
            err('finale: bForceNoPrereqScaling')
        if tech not in DC_TECH_SET:
            err('finale: technology %s not of the thread' % tech)
        continue
    if typ == 'BUILDING_HZ_CONCORD_ENVOYS':
        if play != 1 or ints(e, 'bNeverCapture') != 1:
            err('station 1: must be a National Wonder with bNeverCapture')
        if tech != 'TECH_HZ_COMMONS_GOVERNANCE':
            err('station 1: technology %s, guide 5.2 says Commons Governance' % tech)
        if amount_of(e) != {'BUILDING_HZ_CAPSTONE_SEAL': 1, 'BUILDING_HZ_CAPSTONE_ALTAR': 1}:
            err('station 1: capstones %s' % amount_of(e))
        if ints(e, 'bForceNoPrereqScaling') != 1:
            err('station 1: bForceNoPrereqScaling')
        if icost != cost(tech, 2):
            err('station 1: iCost %s != table x2 %s' % (icost, cost(tech, 2)))
        n['NW'] += 0
        continue
    if tech not in DC_TECH_SET:
        err('%s: PrereqTech %s is not a technology of the thread' % (typ, tech))
        continue
    kind = 'WW' if glob_ == 1 else ('NW' if play == 1 else 'REG')
    n[kind] += 1
    mult = {'REG': 1, 'NW': 2, 'WW': 6}[kind]
    if icost != cost(tech, mult):
        err('%s: iCost %s != table %s (cost_col %s x%d)' % (typ, icost, cost(tech, mult), plan[tech]['cost_col'], mult))
    if kind in ('WW', 'NW'):
        if not t(e, 'MovieDefineTag'):
            err('%s: wonder without MovieDefineTag' % typ)
    if kind == 'WW' and ints(e, 'iConquestProb') != 100:
        warn('%s: World Wonder iConquestProb %s' % (typ, ints(e, 'iConquestProb')))
    if kind == 'REG' and ints(e, 'iConquestProb') is None:
        warn('%s: no iConquestProb' % typ)
    if e.find('Flavors') is None:
        err('%s: no Flavors' % typ)

asm = B.get('BUILDING_HZ_SOL_ASSEMBLY')
if asm is not None:
    if t(asm, 'DiploVoteType') != 'DIPLOVOTE_HZ_SOL_ASSEMBLY' or ints(asm, 'bForceTeamVoteEligible') != 1:
        err('Assembly: DiploVoteType DIPLOVOTE_HZ_SOL_ASSEMBLY + bForceTeamVoteEligible 1 (template 8c)')
    if ints(asm, 'iMaxGlobalInstances') != 1:
        err('Assembly: must be a World Wonder (guide 5.2)')
ord_n = n['REG']
if not 6 <= ord_n <= 8:
    err('ordinary buildings: %d, guide 5.3 asks 6 to 8' % ord_n)
ww_road = n['WW'] - 1                                        # the Assembly is the helper of 5.2
if not 3 <= ww_road <= 4:
    err('World Wonders of the road: %d, guide 5.3 asks 3 or 4' % ww_road)
space_reg = sum(1 for typ, e in B.items() if ints(e, 'iCost') not in (-1, None) and ints(e, 'iMaxGlobalInstances') is None
                and ints(e, 'iMaxPlayerInstances') is None and any(x != 'MAPCATEGORY_EARTH' for x in cats_of(e)))
if space_reg * 2 <= ord_n:
    err('only %d of %d ordinary buildings serve space cities (guide 5.3: most)' % (space_reg, ord_n))
if envoy_buildings < 3:
    err('Envoy slots on %d buildings, the brief asks for embassies and envoys with slots' % envoy_buildings)
for typ, e in B.items():                                     # building references resolve
    for path in ('PrereqInCityBuildings/BuildingType', 'PrereqAmountBuildings/PrereqBuilding/BuildingType',
                 'GlobalBuildingExtraCommerces/BuildingExtraCommerce/BuildingType'):
        for x in e.findall(path):
            r = x.text.strip()
            if r.startswith('BUILDING_HZ_') and r not in B and r not in ('BUILDING_HZ_CAPSTONE_SEAL',
                                                                          'BUILDING_HZ_CAPSTONE_ALTAR'):
                err('%s: names %s, neither of this batch nor a fixed Type' % (typ, r))

# ---------------------------------------------------------------------------------------------------- votes
vs = load('Horizons_DC_CIV4VoteSourceInfos.xml')
srcs = vs.find('VoteSourceInfos').findall('VoteSourceInfo') if vs is not None else []
if [t(s, 'Type') for s in srcs] != ['DIPLOVOTE_HZ_SOL_ASSEMBLY']:
    err('vote sources: %s' % [t(s, 'Type') for s in srcs])
for s in srcs:
    if (ints(s, 'iVoteInterval') or 0) <= 0:
        err('vote source: iVoteInterval')
    if t(s, 'FreeSpecialist') != 'NONE':
        warn('vote source: FreeSpecialist gives one to EVERY city of every loyal member (CvCity::processVoteSourceBonus)')
    for tag in ('Description', 'PopupText', 'SecretaryGeneralText'):
        need(t(s, tag), 'vote source')
    if t(s, 'Description') != 'TXT_KEY_BUILDING_HZ_SOL_ASSEMBLY':
        err('vote source: Description is not the Assembly building name (UN pattern)')
vo = load('Horizons_DC_CIV4VoteInfo.xml')
votes = vo.find('VoteInfos').findall('VoteInfo') if vo is not None else []
sec, charter, forced = [], [], []
FLAGS = ('iTradeRoutes', 'bFreeTrade', 'bNoNukes', 'bOpenBorders', 'bDefensivePact', 'bForcePeace', 'bForceNoTrade',
         'bForceWar', 'bAssignCity')
for v in votes:
    typ = t(v, 'Type')
    need(t(v, 'Description'), typ)
    if not typ.startswith('VOTE_HZ_'):
        err('%s: Type prefix' % typ)
    if ints(v, 'bVictory'):
        err('%s: bVictory is forbidden (guide 5.3)' % typ)
    dvs = [(t(d, 'DiploVoteType'), ints(d, 'bValid')) for d in v.findall('DiploVotes/DiploVote')]
    if dvs != [('DIPLOVOTE_HZ_SOL_ASSEMBLY', 1)]:
        err('%s: DiploVotes %s' % (typ, dvs))
    th = ints(v, 'iPopulationThreshold')
    if th is None or not 1 <= th <= 100 or ints(v, 'iMinVoters') is None:
        err('%s: threshold / iMinVoters' % typ)
    fc = [(t(f, 'CivicType'), ints(f, 'bForce')) for f in v.findall('ForceCivics/ForceCivic')]
    if ints(v, 'bSecretaryGeneral'):
        sec.append(typ)
        if any(ints(v, f) for f in FLAGS) or fc:
            err('%s: the secretary vote carries a resolution effect' % typ)
        continue
    eff = [f for f in FLAGS if ints(v, f)] + (['ForceCivics'] if fc else [])
    if len(eff) != 1:
        err('%s: %d effect flags, a Charter article has exactly one' % (typ, len(eff)))
    if fc:
        forced += fc
    charter.append(typ)
if len(sec) != 1:
    err('secretary votes: %s, notes_DA 4 asks exactly one' % sec)
if len(charter) != 6:
    err('Charter articles: %d, guide 5.3 asks six' % len(charter))
if forced != [('CIVIC_HZ_SOL_COMMONS', 1)]:
    err('forced civics %s, the guide asks CIVIC_HZ_SOL_COMMONS (batch VB) once' % forced)
want_fx = set(['bOpenBorders', 'bFreeTrade', 'iTradeRoutes', 'bNoNukes', 'bDefensivePact', 'ForceCivics'])
got_fx = set()
for v in votes:
    for f in FLAGS:
        if ints(v, f) and not ints(v, 'bSecretaryGeneral'):
            got_fx.add(f)
    if v.find('ForceCivics/ForceCivic') is not None:
        got_fx.add('ForceCivics')
if got_fx != want_fx:
    err('Charter effects %s != guide 5.3 %s' % (sorted(got_fx), sorted(want_fx)))
vb = os.path.join(HZ, 'staging', 'VB', 'Modules', 'Horizons', 'Horizons_VB_CIV4CivicInfos.xml')
if os.path.exists(vb):
    if 'CIVIC_HZ_SOL_COMMONS' not in io.open(vb, encoding='utf-8', errors='replace').read():
        err('CIVIC_HZ_SOL_COMMONS is not staged by batch VB')
else:
    warn('batch VB not staged: CIVIC_HZ_SOL_COMMONS cannot be checked')

# ---------------------------------------------------------------------------------------------------- projects
pj = load('Horizons_DC_CIV4ProjectInfo.xml')
projects = pj.find('ProjectInfos').findall('ProjectInfo') if pj is not None else []
if len(projects) != 3:
    err('projects: %d, guide 5.3 asks a chain of 3' % len(projects))
prev = None
EFF = ('iGlobalHappiness', 'iGlobalHealth', 'iWorldHappiness', 'iWorldHealth', 'iWorldTradeRoutes',
       'iGlobalMaintenanceModifier', 'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier',
       'iConnectedCityMaintenanceModifier', 'iInflationModifier', 'CommerceModifiers', 'iNukeInterception',
       'iTechShare')
for p in projects:
    typ = t(p, 'Type')
    if not typ.startswith('PROJECT_HZ_DC_'):
        err('%s: Type must be PROJECT_HZ_DC_...' % typ)
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        need(t(p, tag), typ)
    tech = t(p, 'TechPrereq')
    if tech not in DC_TECH_SET:
        err('%s: TechPrereq %s not of the thread' % (typ, tech))
    elif ints(p, 'iCost') != cost(tech, 8):
        err('%s: iCost %s != table x8 %s' % (typ, ints(p, 'iCost'), cost(tech, 8)))
    if not (ints(p, 'iMaxTeamInstances') == 1 or ints(p, 'iMaxGlobalInstances') == 1):
        err('%s: neither team nor world unique' % typ)
    for bad in ('bSpaceship', 'VictoryPrereq', 'VictoryThresholds', 'VictoryMinThresholds', 'AnyoneProjectPrereq'):
        if p.find(bad) is not None:
            err('%s: %s forbidden' % (typ, bad))
    pre = [(t(x, 'ProjectType'), ints(x, 'iNeeded')) for x in p.findall('PrereqProjects/PrereqProject')]
    if (prev is None and pre) or (prev is not None and pre != [(prev, 1)]):
        err('%s: PrereqProjects %s, expected the stage before (%s)' % (typ, pre, prev))
    effs = [x for x in EFF if p.find(x) is not None]
    if len(effs) != 1:
        err('%s: %d effects %s, the guide asks one' % (typ, len(effs), effs))
    if not t(p, 'MovieDefineTag') or not (t(p, 'Button') or '').startswith('Art/Interface/Buttons/Horizons/hz_proj_'):
        err('%s: MovieDefineTag / Button' % typ)
    if p.find('MapCategoryTypes') is None:
        err('%s: no MapCategoryTypes' % typ)
    prev = typ

# ---------------------------------------------------------------------------------------------------- events
tx = load('Horizons_DC_CIV4EventTriggerInfos.xml')
ex = load('Horizons_DC_CIV4EventInfos.xml')
EV = dict((t(e, 'Type'), e) for e in ex.find('EventInfos').findall('EventInfo')) if ex is not None else {}
trigs = tx.find('EventTriggerInfos').findall('EventTriggerInfo') if tx is not None else []
STATIONS_1_4 = [k for k in FIXED if k != 'BUILDING_HZ_CONCORD_FINALE']
covered = set()
epilogue = None
for tg in trigs:
    typ = t(tg, 'Type')
    if not typ.startswith('EVENTTRIGGER_HZ_DC_'):
        err('%s: Type prefix' % typ)
    if ints(tg, 'iWeight') != -1:
        err('%s: iWeight must be -1' % typ)
    if ints(tg, 'bRecurring') or ints(tg, 'bGlobal'):
        err('%s: recurring / global' % typ)
    if ints(tg, 'bPickCity') != 1:
        err('%s: bPickCity' % typ)
    if tg.find('PythonCanDo') is not None:
        err('%s: no wrapper may pace a chronicle event or the Epilogue' % typ)
    news = [x.text.strip() for x in tg.findall('WorldNewsTexts/Text')]
    if not news:
        err('%s: no WorldNewsTexts (rivals must hear of it)' % typ)
    for k in news + [t(x, 'Text') for x in tg.findall('TriggerTexts/TriggerText')]:
        need(k, typ)
    req = [x.text.strip() for x in tg.findall('BuildingsRequired/Building')]
    if len(req) != 1 or req[0] not in B:
        err('%s: BuildingsRequired %s (one building of this batch)' % (typ, req))
    else:
        covered.add(req[0])
    evs = [x.text.strip() for x in tg.findall('Events/Event')]
    if typ == 'EVENTTRIGGER_HZ_DC_EPILOGUE':
        epilogue = tg
        if req != ['BUILDING_HZ_CONCORD_FINALE']:
            err('Epilogue: must require the finale')
        grants = [(t(EV[x], 'Building'), ints(EV[x], 'iBuildingChange')) for x in evs if x in EV]
        if not grants or any(g[0] is None for g in grants):
            err('Epilogue: every choice must grant the reward building')
        for b, c in grants:
            if b and (b not in B or ints(B[b], 'iCost') != -1 or c != 1):
                err('Epilogue: grants %s x%s, an event-only building of this batch is wanted' % (b, c))
            if b and b in FIXED:
                err('Epilogue: the reward must not be a station')
    elif len(evs) != 3:
        err('%s: %d choices' % (typ, len(evs)))
    free = False
    for x in evs:
        e = EV.get(x)
        if e is None:
            err('%s: event %s missing' % (typ, x))
            continue
        need(t(e, 'Description'), x)
        if ints(e, 'bPickCity') != 1:
            err('%s: bPickCity' % x)
        if e.find('iTechPercent') is not None:
            err('%s: iTechPercent is forbidden' % x)
        g = ints(e, 'iGold') or 0
        if g < 0:
            err('%s: a chronicle choice asks a price' % x)
        if g and ints(e, 'bGameSpeedScale') != 1:
            err('%s: gold without bGameSpeedScale' % x)
        for b in e.findall('BuildingExtraCommerces/BuildingExtraCommerce/Building'):
            if b.text.strip() != req[0] if req else True:
                err('%s: BuildingExtraCommerces on %s, not the trigger building' % (x, b.text.strip()))
        if not g and not ints(e, 'iCulture') and e.find('Tech') is None and e.find('PrereqTech') is None:
            free = True
    if not free:
        err('%s: no choice free of gold, culture and technology' % typ)
if len(trigs) != 7:
    err('triggers: %d, expected 6 chronicle events + the Epilogue' % len(trigs))
if epilogue is None:
    err('no EVENTTRIGGER_HZ_DC_EPILOGUE')
for s in STATIONS_1_4:
    if s not in covered:
        err('no chronicle event for station %s' % s)
if len(covered - set(STATIONS_1_4) - set(['BUILDING_HZ_CONCORD_FINALE'])) < 2:
    err('fewer than two chronicle events for the road\'s great moments')
for x in EV:
    if not any(x in [y.text.strip() for y in tg.findall('Events/Event')] for tg in trigs):
        err('%s: event not used by a trigger' % x)

# ---------------------------------------------------------------------------------------------------- concepts
cx = load('Horizons_DC_CIV4NewConceptInfos.xml')
cons = cx.find('NewConceptInfos').findall('NewConceptInfo') if cx is not None else []
if len(cons) != 2:
    err('concept pages: %d, guide 5.3 asks two' % len(cons))
for c in cons:
    for tag in ('Description', 'Civilopedia'):
        need(t(c, tag), t(c, 'Type'))
alltypes = set(B) | set(t(p, 'Type') for p in projects) | set(DC_TECHS) | set(
    ['VICTORY_HZ_CONCORD', 'CIVIC_HZ_SOL_COMMONS', 'BUILDING_HZ_CAPSTONE_SEAL', 'BUILDING_HZ_CAPSTONE_ALTAR',
     'TECH_HZ_COMMONS_GOVERNANCE', 'CIVIC_HZ_LEAGUE_OF_PEACE'])
vp = os.path.join(HZ, 'staging', 'VP', 'Modules', 'Horizons', 'Horizons_VP_CIV4CivicInfos.xml')
if not os.path.exists(vp) or '<Type>CIVIC_HZ_LEAGUE_OF_PEACE</Type>' not in io.open(vp, encoding='utf-8',
                                                                                      errors='replace').read():
    err('CIVIC_HZ_LEAGUE_OF_PEACE (linked from the road page) is not staged by batch VP')
for k, v in texts.items():
    for ln in re.findall(r'\[LINK=([A-Z0-9_]+)\]', v):
        if ln not in alltypes:
            err('%s: [LINK=%s] points nowhere this batch knows' % (k, ln))
    if v.count('[LINK=') != v.count('[\\LINK]'):
        err('%s: unbalanced LINK tags' % k)
    if v.count('[BOLD]') != v.count('[\\BOLD]'):
        err('%s: unbalanced BOLD tags' % k)

# ---------------------------------------------------------------------------------------------------- unused texts, art
for k in texts:
    if k not in used:
        err('text key %s is not referenced' % k)
art = io.open(os.path.join(DC, 'art_DC.tsv'), encoding='utf-8').read().splitlines()
if art[0] != 'id\tkind\tsubject\tbrief':
    err('art_DC.tsv header')
arows = set()
for r in art[1:]:
    c = r.split('\t')
    if len(c) != 4 or not c[3].strip():
        err('art row %r' % r[:60])
        continue
    arows.add((c[0], c[1]))
for tech in DC_TECHS:
    if ('hz_tech_' + tech[8:].lower(), 'icon') not in arows:
        err('art: no icon for %s' % tech)
for typ, e in B.items():
    i = 'hz_' + typ[len('BUILDING_HZ_'):].lower()
    if (i, 'icon') not in arows:
        err('art: no icon for %s' % typ)
    if t(e, 'MovieDefineTag'):
        if (i, 'splash') not in arows:
            err('art: no splash for %s' % typ)
        mv = 'ART_DEF_MOVIE_' + typ[len('BUILDING_'):]
        if t(e, 'MovieDefineTag') not in (mv, mv + '_DC'):     # _DC: the install tools' rule for a taken define
            err('%s: MovieDefineTag does not match its art id' % typ)
for p in projects:
    i = 'hz_proj_' + t(p, 'Type')[len('PROJECT_HZ_'):].lower()
    for k in ('icon', 'splash'):
        if (i, k) not in arows:
            err('art: no %s for %s' % (k, t(p, 'Type')))
    # r8-rev-destiny: art\build_art.py makes ART_DEF_MOVIE_HZ_<NAME> for the splash hz_proj_<name> (never _PROJ_)
    if t(p, 'MovieDefineTag') != 'ART_DEF_MOVIE_' + t(p, 'Type')[len('PROJECT_'):]:
        err('%s: MovieDefineTag does not match its art id' % t(p, 'Type'))
for tg in trigs:
    i = 'hz_' + t(tg, 'Type')[len('EVENTTRIGGER_HZ_'):].lower()
    if (i, 'event') not in arows or t(tg, 'EventArt') != 'Art/Event_Images/Horizons/%s.dds' % i:
        err('art: event picture of %s' % t(tg, 'Type'))
# art defines this batch names must not already be live (two entries with one Type: one item shows the other's art)
live_defs = set()
ASSETS = os.path.join(os.path.dirname(HZ), 'Assets')
for p in glob.glob(os.path.join(ASSETS, '**', '*ArtDefines*.xml'), recursive=True):
    s = io.open(p, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    live_defs.update(re.findall(r'<Type>\s*(ART_DEF_[A-Z0-9_]+)\s*</Type>', s))
if not live_defs:
    warn('no live art define files found under %s' % ASSETS)
mine_defs = [(typ, t(e, tag)) for typ, e in B.items() for tag in ('ArtDefineTag', 'MovieDefineTag') if t(e, tag)]
mine_defs += [(t(p, 'Type'), t(p, 'MovieDefineTag')) for p in projects if t(p, 'MovieDefineTag')]
for typ, d in mine_defs:
    if d in live_defs:
        err('%s: art define %s already exists in the live game (rename it with _DC)' % (typ, d))

extra = set(os.path.basename(p) for p in glob.glob(os.path.join(MODS, '*')))
known = set(['Horizons_DC_CIV4BuildingInfos.xml', 'Horizons_DC_CIV4VoteSourceInfos.xml', 'Horizons_DC_CIV4VoteInfo.xml',
             'Horizons_DC_CIV4ProjectInfo.xml', 'Horizons_DC_CIV4EventTriggerInfos.xml',
             'Horizons_DC_CIV4EventInfos.xml', 'Horizons_DC_CIV4NewConceptInfos.xml'])
for f in sorted(extra - known):
    err('unexpected module file %s' % f)

for m in ERR:
    print('ERROR  ' + m)
for m in WARN:
    print('WARN   ' + m)
print('counts: %d ordinary, %d World Wonders of the road + the Assembly + the finale, 1 National Wonder (station 1), '
      '3 markers, 1 reward; %d votes (%d Charter); %d projects; %d triggers; %d concepts; %d text keys'
      % (ord_n, ww_road, len(votes), len(charter), len(projects), len(trigs), len(cons), len(texts)))
print('verify_dc: ERRORS %d   WARNINGS %d' % (len(ERR), len(WARN)))
sys.exit(1 if ERR else 0)
