# Round 8 ("Crescendo") part of the cross-check: re-derives from the installed XML, the game text, the round's plan files and
# the destinies' data module (HzCrescendoData.py, read with the Python parser), WITHOUT any code of build_data.py or
# build_r8*.py, what the page states about round 8, and compares it with data.json:
#   every round-8 item of the installed XML is on the page exactly once (technologies, buildings, units, projects, civics,
#   promotions and their lines, unit combats, religions, corporations, Preparedness and its levels, specialists, espionage
#   missions, animals, native cultures, improvements, routes, builds, events, guide pages, hints), with the numbers of the
#   XML; technologies in their groups and tree order with what they need, what needs them and what they unlock; the five
#   destinies' stations in order and their victories' threshold buildings; the twelve Great Filters; every accepted re-home
#   against the installed entries; the game's help text where the dump has a row; every picture on a sheet cell.
#   python crosscheck_r8.py <mod root>     (also run at the end of crosscheck.py)
import os, re, sys, io, ast, json, glob, html, csv, collections
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')

def _strip(t): return t.split('}')[-1]
def _val(e): return (e.text or '').strip() if e is not None else ''
def _kids(e): return dict((_strip(c.tag), c) for c in e)
R8 = set('CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN DS DV DG DC DK DF DA VP VA VB ZD ZE ZF ZG MA MB MC MD MS MU NS NT NV FA FB FC YP YS YE WA WC WI WT JA XA KY'.split())
ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE', 'C2C_ERA_INDUSTRIAL',
        'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC']


def run(MOD):
    A = os.path.join(MOD, 'Assets'); DEV = os.path.join(MOD, 'HorizonsDev'); HZ = os.path.join(A, 'Modules', 'Horizons')
    D = json.load(io.open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
    C8 = D.get('crescendo')
    if not C8:
        print('ROUND 8 ("Crescendo"): data.json has no Crescendo part - nothing to compare'); return 1
    TXT = {}
    for f in glob.glob(os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
        for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', io.open(f, encoding='utf-8').read(), re.S): TXT[k] = html.unescape(v.strip())
    problems = []; checked = collections.Counter()
    def cmp(what, page, xml):
        checked[what.split(':')[0]] += 1
        if page != xml: problems.append('%s: page %r, files %r' % (what, page, xml))
    def once(what, ids, want):
        c = collections.Counter(ids)
        cmp(what + ': count', len(ids), len(want))
        for t in want:
            checked[what + ' once'] += 1
            if c[t] != 1: problems.append('%s: %s is on the page %d times' % (what, t, c[t]))
        extra = sorted(set(ids) - set(want))
        if extra: problems.append('%s: on the page but not installed: %s' % (what, extra[:8]))
    def plain(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()
    def txtplain(t): return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', t)).strip()
    def g(d, k): return int(_val(d[k])) if k in d and re.match(r'^-?\d+$', _val(d[k])) else 0
    def lst(d, k): return [_val(c) for c in d[k]] if k in d else []
    # every round-8 module file, by kind
    K = collections.defaultdict(collections.OrderedDict)    # kind -> {Type: (batch, dict)}
    for f in sorted(glob.glob(os.path.join(HZ, '*.xml'))):
        n = os.path.basename(f)
        m = re.match(r'^(zDepend_)?Horizons_([A-Z]{2})_CIV4([A-Za-z]+?)\.xml$', n)
        if n == 'HeritageInfos.xml': b, k = 'WA', 'HeritageInfos'
        elif m and m.group(2) in R8 and 'ArtDefines' not in n: b, k = m.group(2), ('z:' if m.group(1) else '') + m.group(3)
        else: continue
        for e in ET.parse(f).getroot().iter():
            d = _kids(e)
            if _strip(e.tag).endswith('Info') and 'Type' in d: K[k][_val(d['Type'])] = (b, d)
    def tsv(p):
        with io.open(p, encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f, delimiter='\t'))
    plan = {r['type']: r for r in tsv(os.path.join(DEV, 'content', 'r8', 'TECH_PLAN_R8.tsv')) if r.get('type')}
    techs = collections.OrderedDict((_val(_kids(e)['Type']), _kids(e)) for e in ET.parse(os.path.join(HZ, 'Horizons_TX_CIV4TechInfos.xml')).getroot().iter()
                                    if _strip(e.tag) == 'TechInfo' and plan.get(_val(_kids(e)['Type']), {}).get('round') == '8')
    IMG = json.load(io.open(os.path.join(HERE, 'images.json'), encoding='utf-8'))
    def icon_of(ix): return IMG['icons'][ix] if 0 <= ix < len(IMG['icons']) else None
    def btn(d): return os.path.splitext(os.path.basename(_val(d['Button']).replace('\\', '/')))[0].lower() if 'Button' in d else None
    BIX = {b['id']: b for b in D['buildings']}; UIX = {u['id']: u for u in D['units']}; EVX = {e['id']: e for e in D['events']}
    PJX = {p['id']: p for p in D['projects']}
    # the installed tree: every loaded technology file
    mlf = ET.parse(os.path.join(A, 'Modules', 'MLF_CIV4ModularLoadingControls.xml')).getroot()
    loaded = [_val(_kids(m)['Directory']) for m in mlf.iter() if _strip(m.tag) == 'Module' and _val(_kids(m)['bLoad']) == '1']
    tfiles = [os.path.join(A, 'XML', 'Technologies', 'CIV4TechInfos.xml')]
    for d_ in loaded:
        for dp, dn, fn in os.walk(os.path.join(A, 'Modules', d_)): tfiles += [os.path.join(dp, x) for x in fn if 'techinfos' in x.lower() and x.lower().endswith('.xml')]
    by = collections.defaultdict(set)
    for f in tfiles:
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) != 'TechInfo': continue
            d = _kids(e)
            for p in lst(d, 'OrPreReqs') + lst(d, 'AndPreReqs'): by[p].add(_val(d['Type']))

    # ---------------------------------------------------------------- technologies and their groups
    PT = {t['id']: t for t in C8['techs']}
    once('technologies', [t['id'] for t in C8['techs']], list(techs))
    once('technologies in groups', [t for g_ in C8['groups'] for t in g_['techs']], list(techs))
    b8 = {t: v for t, v in K['BuildingInfos'].items()}
    for t, d in techs.items():
        p = PT.get(t)
        if not p: continue
        cmp('technologies: name: ' + t, p['n'], TXT[_val(d['Description'])])
        cmp('technologies: era: ' + t, p['era'], ERAS.index(_val(d['Era'])))
        cmp('technologies: column: ' + t, p['col'], g(d, 'iGridX'))
        cmp('technologies: row: ' + t, p['row'], g(d, 'iGridY'))
        cmp('technologies: cost: ' + t, p['cost'], g(d, 'iCost'))
        cmp('technologies: group: ' + t, p['th'], plan[t]['thread'])
        cmp('technologies: needs one of: ' + t, [x['id'] for x in p['or']], lst(d, 'OrPreReqs'))
        cmp('technologies: needs all of: ' + t, [x['id'] for x in p['and']], lst(d, 'AndPreReqs'))
        cmp('technologies: required by: ' + t, sorted(x['id'] for x in p['by']), sorted(by[t]))
        cmp('technologies: quotation: ' + t, plain(p['quote']), txtplain(TXT[_val(d['Quote'])]))
        cmp('technologies: strategy: ' + t, plain(p['strat']), txtplain(TXT[_val(d['Strategy'])]))
        cmp('technologies: emblem: ' + t, icon_of(p['ic']), btn(d))
        cmp('technologies: unlocks buildings: ' + t, sorted(p['b']), sorted(x for x, (bt, bd) in b8.items() if _val(bd.get('PrereqTech')) == t))
        cmp('technologies: unlocks units: ' + t, sorted(p['u']), sorted(x for x, (bt, ud) in K['UnitInfos'].items() if _val(ud.get('PrereqTech')) == t))
        cmp('technologies: projects: ' + t, sorted(p['pj']), sorted(x for x, (bt, pd) in K['ProjectInfo'].items() if _val(pd.get('TechPrereq')) == t))
        cmp('technologies: civics: ' + t, sorted(p['civ']), sorted(x for x, (bt, cd) in K['CivicInfos'].items() if _val(cd.get('TechPrereq')) == t))
        cmp('technologies: promotions: ' + t, sorted(p['promo']), sorted(x for x, (bt, pd) in K['PromotionInfos'].items() if _val(pd.get('TechPrereq')) == t))
        cmp('technologies: religions: ' + t, sorted(p['rel']), sorted(x for x, (bt, rd) in K['ReligionInfo'].items() if _val(rd.get('TechPrereq')) == t))
        cmp('technologies: improvements: ' + t, sorted(p['tiles']), sorted(x for x, (bt, idd) in K['ImprovementInfos'].items() if _val(idd.get('PrereqTech')) == t))
        if g(d, 'bGlobal'): cmp('technologies: only one discoverer: ' + t, any('nobody else' in x for x in p['eff']), True)
        for k in ('iHappiness', 'iHealth', 'iWorkerSpeedModifier', 'iGlobalTradeModifier', 'iGlobalForeignTradeModifier'):
            if g(d, k): cmp('technologies: effect %s: %s' % (k, t), any(format(abs(g(d, k)), ',') in x for x in p['eff']), True)
    for gr in C8['groups']:
        want = sorted((t for t in techs if plan[t]['thread'] == gr['id'] or (gr['id'] == 'FA' and plan[t]['thread'] == 'FB')), key=lambda t: (g(techs[t], 'iGridX'), g(techs[t], 'iGridY')))
        cmp('groups: technologies in tree order: ' + gr['id'], gr['techs'], want)
        if gr['kind'] == 'thread':
            mine = [x for x, (bt, bd) in b8.items() if bt == gr['id']]
            ww = [x for x in mine if g(b8[x][1], 'iMaxGlobalInstances') > 0]; nw = [x for x in mine if x not in ww and g(b8[x][1], 'iMaxPlayerInstances') > 0]
            cmp('groups: World Wonders: ' + gr['id'], gr['nWW'], len(ww)); cmp('groups: National Wonders: ' + gr['id'], gr['nNW'], len(nw))
            cmp('groups: buildings: ' + gr['id'], gr['nB'], len(mine) - len(ww) - len(nw))
            cmp('groups: capstone among its National Wonders: ' + gr['id'], gr['cap'] in nw, True)
    live_req = set(x for t in techs for x in by[t] if not x.startswith('TECH_HZ_'))
    cmp('weave: existing technologies with a new prerequisite', C8['weave']['changed'], len(live_req))

    # ---------------------------------------------------------------- buildings (every one on the page once, with its numbers)
    once('buildings', [b['id'] for b in D['buildings'] if b['r'] == 8], list(b8))
    COLL = dict([(x, 'crescendo') for x in 'CA CB CS CT CI CL CF CM CW CV CD CH CR CU CP CZ CG CC CO CN'.split()] +
                [('DS', 'destiny'), ('DV', 'destiny'), ('DG', 'destiny'), ('DC', 'destiny'), ('DK', 'destiny'), ('DA', 'destiny'), ('DF', 'filter'),
                 ('FA', 'faith'), ('FB', 'faith'), ('FC', 'firm'), ('YP', 'prepared'), ('WA', 'animal'), ('WC', 'culture'), ('WT', 'living'), ('XA', 'almanac')])
    for t, (bt, d) in b8.items():
        p = BIX.get(t)
        if not p: continue
        cmp('buildings: name: ' + t, p['n'], TXT[_val(d['Description'])])
        cmp('buildings: cost: ' + t, p['cost'], g(d, 'iCost') if 'iCost' in d else -1)
        cls = 'WW' if g(d, 'iMaxGlobalInstances') > 0 else 'NW' if g(d, 'iMaxPlayerInstances') > 0 else 'B'
        cmp('buildings: class: ' + t, p['cls'], cls)
        cmp('buildings: collection: ' + t, p['coll'], COLL[bt])
        tk = _val(d.get('PrereqTech'))
        if tk and tk in techs: cmp('buildings: technology: ' + t, p['tech'], TXT[_val(techs[tk]['Description'])])
        if tk: cmp('buildings: era: ' + t, p['era'] is not None, True)
        if 'iCost' not in d or g(d, 'iCost') < 0: cmp('buildings: placed (who puts it into a city): ' + t, bool(p.get('grant')) or bool(p.get('via')), True)
        if p.get('sp'): cmp('buildings: painting on a sheet: ' + t, ('p:' + p['sp']) in D['pics'], True)
        if p['ic'] >= 0: checked['buildings: icon'] += 1
        else: problems.append('buildings: %s has no icon' % t)

    # ---------------------------------------------------------------- units
    once('units', [u['id'] for u in D['units'] if u['r'] == 8], list(K['UnitInfos']))
    for t, (bt, d) in K['UnitInfos'].items():
        p = UIX.get(t)
        if not p: continue
        cmp('units: name: ' + t, p['n'], TXT[_val(d['Description'])])
        st = dict((s[0], s[1]) for s in p['stats'])
        if g(d, 'iCombat'): cmp('units: strength: ' + t, st.get('Strength'), str(g(d, 'iCombat')))
        cmp('units: moves: ' + t, st.get('Moves'), str(g(d, 'iMoves')))
        if g(d, 'iCost') > 0: cmp('units: cost: ' + t, st.get('Cost'), format(g(d, 'iCost'), ','))
        tk = _val(d.get('PrereqTech'))
        if tk in techs: cmp('units: technology: ' + t, p['tech'], TXT[_val(techs[tk]['Description'])])
        ups = [(_val(c) if not len(c) else _val(_kids(c)['UnitType'])) for c in d['UnitUpgrades']] if 'UnitUpgrades' in d else []
        cmp('units: upgrades: ' + t, len(p['up']), len(ups))
    edges = set(tuple(e) for l in C8['ulines'] for e in l['edges'])
    want_e = set()
    # every file of its own: several batches carry a merge entry for the same live unit
    for f in sorted(glob.glob(os.path.join(HZ, '*Horizons_*_CIV4UnitInfos.xml'))):
        m = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(f))
        if not m or m.group(1) not in R8: continue
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) != 'UnitInfo': continue
            d = _kids(e)
            for c in (d['UnitUpgrades'] if 'UnitUpgrades' in d else []): want_e.add((_val(d['Type']), _val(c) if not len(c) else _val(_kids(c)['UnitType'])))
    cmp('upgrade lines: every upgrade edge of the round', sorted(edges), sorted(want_e))

    # ---------------------------------------------------------------- projects, civics
    once('projects', [p['id'] for p in D['projects'] if p['r'] == 8], list(K['ProjectInfo']))
    for t, (bt, d) in K['ProjectInfo'].items():
        p = PJX.get(t)
        if not p: continue
        cmp('projects: name: ' + t, p['n'], TXT[_val(d['Description'])]); cmp('projects: cost: ' + t, p['cost'], g(d, 'iCost'))
        cmp('projects: needs projects: ' + t, sorted(x['id'] for x in p.get('pre', [])), sorted(_val(_kids(c)['ProjectType']) for c in d.get('PrereqProjects', [])))
    PC = {c['id']: c for c in C8['civics']}
    once('civics', [c['id'] for c in C8['civics']], list(K['CivicInfos']))
    for t, (bt, d) in K['CivicInfos'].items():
        p = PC.get(t)
        if not p: continue
        tk = _val(d.get('TechPrereq')) or 'NONE'
        cmp('civics: name: ' + t, p['n'], TXT[_val(d['Description'])]); cmp('civics: category: ' + t, p['cat'], _val(d['CivicOptionType']))
        cmp('civics: technology: ' + t, p['tech'], None if tk == 'NONE' else tk); cmp('civics: anarchy: ' + t, p['anarchy'], g(d, 'iAnarchyLength'))
        cmp('civics: upkeep: ' + t, p['up'] is not None, 'Upkeep' in d and _val(d['Upkeep']) != 'NONE')
        cmp('civics: icon: ' + t, icon_of(p['ic']), btn(d))
        effs = ' | '.join(p['eff'])
        for k, e in d.items():
            if k in ('Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'CivicOptionType', 'TechPrereq', 'Flavors', 'WeLoveTheKing', 'iAIWeight',
                     'Upkeep', 'iAnarchyLength', 'CivicAttitudeChanges') or k.startswith('iRev') or k in ('bCanDoElection',): continue
            vals = [g(d, k)] if len(e) == 0 and not k.startswith('b') else [int(_val(x)) for x in e.iter() if len(x) == 0 and re.match(r'^-?\d+$', _val(x)) and _strip(x.tag) not in ('bValid', 'bHurry')]
            for v in vals:
                if v: cmp('civics: XML %s %d in the effect lines: %s' % (k, v, t), format(abs(v), ',') in effs, True)
    newcat = [c for c in C8['cats'] if c['new']]
    cmp('civics: new categories', sorted(c['id'] for c in newcat), sorted(K['CivicOptionInfos']))

    # ---------------------------------------------------------------- promotions, lines, unit combats
    PP = {p['id']: p for p in C8['promos']}
    once('promotions', list(PP), list(K['PromotionInfos']))
    for t, (bt, d) in K['PromotionInfos'].items():
        p = PP.get(t)
        if not p: continue
        cmp('promotions: name: ' + t, p['n'], TXT[_val(d['Description'])]); cmp('promotions: line: ' + t, p['line'], _val(d.get('PromotionLine')) or None)
        cmp('promotions: icon: ' + t, icon_of(p['ic']), btn(d))
        for k in ('iCombatPercent', 'iCityAttack', 'iCityDefense', 'iMovesChange', 'iWithdrawalChange', 'iVisibilityChange'):
            if g(d, k): cmp('promotions: XML %s in the effect lines: %s' % (k, t), any(format(abs(g(d, k)), ',') in x for x in p['eff']), True)
    PL = {l['id']: l for l in C8['plines']}
    once('promotion lines', list(PL), list(K['PromotionLineInfos']))
    for l in PL.values():
        want = sorted((t for t, (bt, d) in K['PromotionInfos'].items() if _val(d.get('PromotionLine')) == l['id']), key=lambda t: (g(K['PromotionInfos'][t][1], 'iLinePriority'), t))
        cmp('promotion lines: steps in order: ' + l['id'], l['promos'], want)
    once('unit combats', [c['id'] for c in C8['combats']], list(K['UnitCombatInfos']))

    # ---------------------------------------------------------------- religions, corporations, Preparedness, specialists, espionage
    RL = {r['id']: r for r in C8['rels']}
    once('religions', list(RL), list(K['ReligionInfo']))
    for t, (bt, d) in K['ReligionInfo'].items():
        p = RL.get(t)
        if not p: continue
        cmp('religions: name: ' + t, p['n'], TXT[_val(d['Description'])]); cmp('religions: founded with: ' + t, p['tech'], _val(d['TechPrereq']))
        for k, pk in (('HolyCityCommerces', 'holy'), ('GlobalReligionCommerces', 'glob'), ('StateReligionCommerces', 'state')):
            cmp('religions: %s: %s' % (k, t), p[pk], [int(_val(c)) for c in d[k]])
        cmp('religions: shrine: ' + t, sorted(p['shrine']), sorted(x for x, (bt2, bd) in b8.items() if _val(bd.get('HolyCity')) == t))
    CO = {c['id']: c for c in C8['corps']}
    once('corporations', list(CO), list(K['CorporationInfo']))
    for t, (bt, d) in K['CorporationInfo'].items():
        p = CO.get(t)
        if not p: continue
        cmp('corporations: name: ' + t, p['n'], TXT[_val(d['Description'])])
        for k, pk in (('CommercesProduced', 'com'), ('YieldsProduced', 'yld'), ('HeadquarterCommerces', 'hqc')): cmp('corporations: %s: %s' % (k, t), p[pk], [int(_val(c)) for c in d[k]])
        cmp('corporations: maintenance: ' + t, p['maint'], g(d, 'iMaintenance')); cmp('corporations: consumes: ' + t, len(p['needs']), len(lst(d, 'PrereqBonuses')))
        cmp('corporations: headquarters: ' + t, sorted(p['hq']), sorted(x for x, (bt2, bd) in b8.items() if _val(bd.get('FoundsCorporation')) == t))
    PR = {p['id']: p for p in C8['props']}
    once('properties', list(PR), list(K['PropertyInfos']))
    for t, (bt, d) in K['PropertyInfos'].items():
        p = PR.get(t)
        if not p: continue
        lv = [(_val(_kids(c)['BuildingType']), int(_val(_kids(c)['iMinValue'])), int(_val(_kids(c)['iMaxValue']))) for c in d['PropertyBuildings']]
        cmp('properties: levels: ' + t, sorted((l['id'], l['min'], l['max']) for l in p['levels']), sorted(lv))
        cmp('properties: range: ' + t, p['range'], [g(d, 'iOperationalRangeMin'), g(d, 'iOperationalRangeMax')])
        src = sorted(x for x, (bt2, bd) in b8.items() if any(_val(_kids(c).get('PropertyType')) == t for tg in ('PropertyManipulators', 'Properties', 'PropertiesAllCities') for c in bd.get(tg, [])))
        cmp('properties: round-8 buildings that change it: ' + t, sorted(x for v in p['src'].values() for x in v if x in b8), src)
    SP = {s['id']: s for s in C8['specs']}
    once('specialists', list(SP), list(K['SpecialistInfos']))
    for t, (bt, d) in K['SpecialistInfos'].items():
        p = SP.get(t)
        if not p: continue
        cmp('specialists: name: ' + t, p['n'], TXT[_val(d['Description'])]); cmp('specialists: great-people points: ' + t, p['gpr'], g(d, 'iGreatPeopleRateChange'))
        cmp('specialists: slots in round-8 buildings: ' + t, sorted(x['id'] for x in p['slots'] if x['id'] in b8),
            sorted(x for x, (bt2, bd) in b8.items() if any(_val(_kids(c)['SpecialistType']) == t for c in bd.get('SpecialistCounts', []))))
    ES = {m['id']: m for m in C8['esp']}
    once('espionage missions', list(ES), list(K['EspionageMissionInfo']))
    for t, (bt, d) in K['EspionageMissionInfo'].items():
        if t in ES: cmp('espionage missions: cost: ' + t, ES[t]['cost'], g(d, 'iCost')); cmp('espionage missions: name: ' + t, ES[t]['n'], TXT[_val(d['Description'])])

    # ---------------------------------------------------------------- animals, cultures, improvements, routes, builds
    AN = {a['spawn']: a for a in C8['animals']}
    once('animals (spawns)', list(AN), list(K['SpawnInfos']))
    for t, (bt, d) in K['SpawnInfos'].items():
        if t in AN: cmp('animals: unit: ' + t, AN[t]['id'], _val(d['UnitType'])); cmp('animals: latitudes: ' + t, '%d to %d' % (g(d, 'iMinLatitude'), g(d, 'iMaxLatitude')) in AN[t]['lat'], True)
    CU = {c['id']: c for c in C8['cultures']}
    once('native cultures', list(CU), list(K['BonusInfos']))
    for t, (bt, d) in K['UnitCombatInfos'].items():
        if 'CultureType' in d: cmp('native cultures: combat: ' + t, CU.get(_val(d['CultureType']), {}).get('combat'), t)
    IM = {i['id']: i for i in C8['impr']}
    once('improvements', list(IM), list(K['ImprovementInfos']))
    for t, (bt, d) in K['ImprovementInfos'].items():
        if t in IM: cmp('improvements: yield: ' + t, IM[t]['y'], ([int(_val(c)) for c in d['YieldChanges']] + [0, 0, 0])[:3] if 'YieldChanges' in d else [0, 0, 0]); cmp('improvements: name: ' + t, IM[t]['n'], TXT[_val(d['Description'])])
    RT = {r['id']: r for r in C8['routes']}
    once('routes', list(RT), list(K['RouteInfos']))
    for t, (bt, d) in K['RouteInfos'].items():
        if t in RT: cmp('routes: movement: ' + t, (RT[t]['move'], RT[t]['flat']), (g(d, 'iMovement'), g(d, 'iFlatMovement')))
    BD = {b['id']: b for b in C8['builds']}
    once('builds', list(BD), list(K['BuildInfos']))
    for t, (bt, d) in K['BuildInfos'].items():
        if t in BD: cmp('builds: work and gold: ' + t, (BD[t]['work'], BD[t]['gold']), (g(d, 'iTime'), g(d, 'iCost')))

    # ---------------------------------------------------------------- events, destinies, Great Filters
    DPY = os.path.join(A, 'Python', 'Contrib', 'HzCrescendoData.py')
    DT = {}
    for node in ast.parse(io.open(DPY, encoding='latin-1').read()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try: DT[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError: pass
    trig = {t: v for t, v in K['EventTriggerInfos'].items() if t != DT['PULSE_TRIGGER']}
    once('events', [e['id'] for e in D['events'] if e['r'] == 8], list(trig))
    KIND = {'Z': 'tale8', 'DF': 'filter', 'DA': 'core'}
    for t, (bt, d) in trig.items():
        e = EVX.get(t)
        if not e: continue
        cmp('events: kind: ' + t, e['kind'], KIND.get(bt[0]) or KIND.get(bt) or 'destiny')
        cmp('events: choices: ' + t, len(e['choices']), len(lst(d, 'Events')))
        art = os.path.splitext(os.path.basename(_val(d['EventArt']).replace('\\', '/')))[0] if 'EventArt' in d else None
        cmp('events: picture: ' + t, e['art'], art if art and os.path.exists(os.path.join(DEV, 'art', 'prod', 'event', art + '.png')) else None)
        if e['art']: cmp('events: picture on a sheet: ' + t, ('e:' + e['art']) in D['pics'], True)
        grants = [_val(K['EventInfos'][x][1]['Building']) for x in lst(d, 'Events') if x in K['EventInfos'] and 'Building' in K['EventInfos'][x][1]]
        for gb in grants: cmp('events: grants a building of the pack: %s %s' % (t, gb), gb in BIX, True)
    vic = {t: d for t, (bt, d) in K['VictoryInfo'].items()}
    DS = {d_['key']: d_ for d_ in C8['destinies']}
    for key, vT, sts in list(DT['DESTINIES']) + list(DT['EXTRA_DESTINIES']):
        p = DS.get(key)
        if not p: problems.append('destinies: %s has no section' % key); continue
        cmp('destinies: stations in order: ' + key, [(s['no'], s['id'], s['kind']) for s in p['stations']], [tuple(x) for x in sts])
        cmp('destinies: victory: ' + key, p['victory']['id'], vT)
        if vT in vic:
            th = sorted(x for x, (bt, bd) in b8.items() for c in bd.get('VictoryThresholds', []) if _val(_kids(c)['VictoryType']) == vT)
            cmp('destinies: threshold buildings: ' + key, sorted(x['id'] for x in p['victory']['th']), th)
            cmp('destinies: victory name: ' + key, p['victory']['n'], TXT[_val(vic[vT]['Description'])])
        cmp('destinies: Epilogue installed: ' + key, p['epilogue'] in trig, True)
    cmp('destinies: count', len(C8['destinies']), len(DT['DESTINIES']) + len(DT['EXTRA_DESTINIES']))
    # the Sol Assembly (DC): its vote source and every resolution, with the share of the votes it needs
    AV = {v['id']: v for d_ in C8['destinies'] for a in d_.get('assembly', []) for v in a['votes']}
    once('assembly resolutions', list(AV), list(K['VoteInfo']))
    for t, (bt, d) in K['VoteInfo'].items():
        if t in AV: cmp('assembly resolutions: votes needed: ' + t, (AV[t]['pct'], AV[t]['min']), (g(d, 'iPopulationThreshold'), g(d, 'iMinVoters')))
    once('assembly', [a['id'] for d_ in C8['destinies'] for a in d_.get('assembly', [])], list(K['VoteSourceInfos']))
    F = C8['filters']
    cmp('filters: count', len(F['list']), len(DT['FILTERS']))
    for row, f in zip(DT['FILTERS'], F['list']):
        cmp('filters: order and triggers: %d' % row[0], (f['k'], f['warn'], f['trial']), (row[0], row[2], row[3]))
        cmp('filters: ways to be ready: %d' % row[0], len(f['alts']), len(row[8]))
        les = sorted(set(_val(K['EventInfos'][x][1]['Building']) for x in (row[5], row[6], row[7]) if x in K['EventInfos'] and 'Building' in K['EventInfos'][x][1]))
        cmp('filters: lessons: %d' % row[0], sorted(f['lessons']), les)

    # ---------------------------------------------------------------- re-homes against the installed entries
    rows = [r for r in tsv(os.path.join(DEV, 'content', 'r8', 'tools_wip', 'rehome_all_r8.tsv')) if r.get('accepted', '').strip() == 'yes']
    own_pre = {}
    for f in glob.glob(os.path.join(HZ, 'Horizons_*_CIV4BuildingInfos.xml')) + glob.glob(os.path.join(HZ, 'Horizons_*_CIV4UnitInfos.xml')):
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) in ('BuildingInfo', 'UnitInfo'): d = _kids(e); own_pre[_val(d['Type'])] = _val(d.get('PrereqTech'))
    merge = {}
    for f in glob.glob(os.path.join(HZ, 'zDepend_Horizons_*_CIV4BuildingInfos.xml')):
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) == 'BuildingInfo': d = _kids(e); merge[_val(d['Type'])] = _val(d.get('PrereqTech'))
    cmp('re-homes: rows', len(C8['rehomes']), len(rows))
    for r in rows:
        T, new = r['type'], r['new_tech']
        cmp('re-homes: installed technology: ' + T, own_pre.get(T) if '_HZ_' in T else merge.get(T), new)
        if new in PT: cmp('re-homes: listed under its technology: ' + T, sum(1 for m in PT[new]['moved'] if m['id'] == T), 1)

    # ---------------------------------------------------------------- guide pages, hints, the game's help text
    pages = [t for t, (bt, d) in K['NewConceptInfos'].items()]
    once('guide pages', [p['id'] for p in D['pages'] if p['r'] == 8], pages)
    nh = 0
    for f in glob.glob(os.path.join(HZ, 'Horizons_KY_CIV4Hints.xml')):
        nh += len([e for e in ET.parse(f).getroot().iter() if _strip(e.tag) == 'GameText' or _strip(e.tag) == 'Hint' or _strip(e.tag) == 'HintInfo'])
    cmp('hints: count', len([h for h in D['hints'] if h['r'] == 8]), nh)
    dump = {}
    for fn in ('help_dump.tsv', 'help_dump_more.tsv'):
        p_ = os.path.join(HERE, fn)
        if not os.path.exists(p_): continue
        for line in io.open(p_, encoding='utf-8'):
            f = line.rstrip('\r\n').split('\t')
            if len(f) >= 3 and f[0] != 'symbol': dump[f[1]] = '\t'.join(f[3:]) if len(f) > 3 else ''
    SHOWN = {}
    for x in D['buildings'] + D['units'] + D['projects'] + C8['techs'] + C8['civics'] + C8['promos'] + C8['rels'] + C8['corps'] + C8['specs'] + C8['impr'] + C8['routes'] + C8['combats'] + C8['heritage']:
        if 'game' in x: SHOWN[x['id']] = x['game']
    r8types = set(b8) | set(K['UnitInfos']) | set(K['ProjectInfo']) | set(techs) | set(K['CivicInfos']) | set(K['PromotionInfos']) | set(K['ReligionInfo']) | \
        set(K['CorporationInfo']) | set(K['SpecialistInfos']) | set(K['ImprovementInfos']) | set(K['RouteInfos']) | set(K['UnitCombatInfos'])
    with_row = [t for t in r8types if t in dump]
    no_row = sorted(t for t in r8types if t not in dump)
    for t in with_row:
        pg = SHOWN.get(t)
        cmp('help text: shown on the page: ' + t, pg is not None, True)
        if pg is not None and dump[t]:
            n_lines = len([x for x in dump[t].split('\\n') if x.strip()])
            checked['help text: lines'] += 1
            if pg.count('<li') > n_lines: problems.append('help text: %s shows %d lines, the dump has %d' % (t, pg.count('<li'), n_lines))
    # an item the page names as pending must really lack a row (the builder lists those of kinds the dump has rows of)
    cmp('help text: items listed as pending lack a row', sorted(t for t in C8['pending'] if t in dump), [])

    print('\nROUND 8 ("Crescendo")')
    print('  items of the installed XML, by kind:', {k: len(v) for k, v in sorted(K.items())})
    print('  facts compared, by kind:', dict(sorted(collections.Counter(k.split(' once')[0] for k in checked.elements()).items())))
    print('  facts compared in all:', sum(checked.values()))
    print('  round-8 items with a row of the game\'s help text: %d; without: %d (shown from the files)' % (len(with_row), len(no_row)))
    print('  DISAGREEMENTS:', len(problems))
    for x in problems[:200]: print('    ' + x)
    return len(problems)


if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit('usage: python crosscheck_r8.py <mod root>')
    sys.exit(1 if run(sys.argv[1]) else 0)
