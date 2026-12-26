# Round 8 "Crescendo" for the Horizons catalogue, part 2 of build() (part 1: build_r8x.py, which hands over its locals as L):
# animals, native cultures, improvements and routes, the round's events, the five destinies, the Great Filters, re-homes,
# stories, the groups of technologies, the placement of buildings no city builds, and data['crescendo'] itself.
import os, re, csv, copy, collections
from build_r8 import (text, _die, _strip, _kids, _val, _cap, _sg, _ints, _per, _pl, _join, _literals, _import_gen, YN, CN, FINDINGS)
import xml.etree.ElementTree as ET


def build(G, L):
    TXT, name, inline, rich = G['TXT'], G['name'], G['inline'], G['rich']
    TX = lambda k: text(G, k)
    ERAS, TECHS, BIX = G['ERAS'], G['TECHS'], G['BIX']
    T8 = G['R8_TECHS']; byk = L['byk']; techs = L['techs']; UX = L['UX']; units8 = L['units8']
    game, txt, lname, tech_of, r8b, pre_of = L['game'], L['txt'], L['lname'], L['tech_of'], L['r8b'], L['pre_of']
    era_ix = lambda e: ERAS.index(e)
    hzr8 = __import__('hz_r8')

    # ------------------------------------------------------------ the Python of batch DA: its constants and tables
    CPY = G['py_file'](os.path.join('Contrib', 'HzCrescendo.py')); DPY = G['py_file'](os.path.join('Contrib', 'HzCrescendoData.py'))
    if not CPY or not DPY: _die('HzCrescendo.py / HzCrescendoData.py are not installed')
    G['files_read_extra'] = G.get('files_read_extra', set()) | {CPY, DPY}
    C = _literals(CPY, ['FLEET_NEEDED', 'LANDFALL_TURNS', 'GREEN_MIN', 'GREEN_SHARE', 'LIVING_NEEDED', 'CHARTER_NEEDED', 'CRAFTS_NEEDED',
                        'WONDERS_NEEDED', 'WONDER_ERAS', 'WONDER_PER_ERA', 'HEAVY_PERIOD', 'FILTER_GAP', 'TRIAL_DELAY', 'STORY_SPACING',
                        'STORY_SHIFT', 'MIN_GAPS'])
    D = _literals(DPY, ['VICTORIES', 'DESTINIES', 'EXTRA_DESTINIES', 'MARKERS', 'CAPSTONES_R7', 'CAPSTONES_R8', 'DEPARTURE_HALLS',
                        'TERRAFORMED_WONDERS', 'CHARTER_VOTES', 'ERA_GATEWAYS', 'FILTER_OFFER_TRIGGER', 'FILTER_ACCEPTED', 'FILTER_DECLINED',
                        'FILTER_OFFER_ERA', 'FILTERS', 'PREPARED_LEVEL', 'SWARM_COORDINATOR', 'SWARM_EPILOGUE_TRIGGER', 'SWARM_EPILOGUE_TURNS',
                        'STORY_BATCHES', 'PULSE_TRIGGER', 'BOOKS_TRIGGER', 'ASSEMBLY_SOURCE', 'ASSEMBLY_BUILDING', 'SECRETARY_VOTE'])
    gate_era = {sE: i for i, (sE, sT) in enumerate(D['ERA_GATEWAYS'])}
    gate_tech = dict(D['ERA_GATEWAYS'])

    # ------------------------------------------------------------ animals, heritage, native cultures (WA, WC)
    animals = []
    for T, d, e, b in byk['CIV4SpawnInfos']:
        u = _val(d['UnitType'])
        if u not in UX: _die('%s spawns %s, which is not a unit of the round' % (T, u))
        sfx = u.split('_HZ_')[1]
        g = lambda k: int(_val(d[k])) if k in d else 0
        where = []
        if 'TerrainTypes' in d: where.append('on ' + _join([name(_val(c)) for c in d['TerrainTypes']], 'or'))
        if 'FeatureTypes' in d: where.append('in ' + _join([name(_val(c)) for c in d['FeatureTypes']], 'or'))
        if 'BonusTypes' in d: where.append('near ' + _join([name(_val(c)) for c in d['BonusTypes']], 'or'))
        if g('bHills'): where.append('on hills')
        if g('bFreshWaterOnly'): where.append('beside fresh water')
        lat = 'latitudes %d to %d%s' % (g('iMinLatitude'), g('iMaxLatitude'), ' north or south' if g('bLatitudeAbs') else '')
        lon = ('longitudes %d to %d' % (g('iMinLongitude'), g('iMaxLongitude'))) if ('iMinLongitude' in d or 'iMaxLongitude' in d) else None
        rules = []
        # CvGame::doSpawns: a random check per valid plot, 1 in iTurns, adjusted for game speed and the define named in
        # rateOverrideDefineName; no spawn where iMaxLocalDensity are already near, nor in an area with fewer than
        # iMinAreaPlotsPerPlayerUnit plots per animal of its owner there
        rules.append('On each plot where it may appear: a chance of 1 in %s per turn, before the game\'s adjustments for game speed and the mod\'s animal spawn setting' % format(g('iTurns'), ','))
        if g('iMaxLocalDensity'): rules.append('Not where %d of its kind %s already near' % (g('iMaxLocalDensity'), 'is' if g('iMaxLocalDensity') == 1 else 'are'))
        if g('iMinAreaPlotsPerPlayerUnit'): rules.append('Only in a land mass or sea with at least %d plots for every animal of its owner already there' % g('iMinAreaPlotsPerPlayerUnit'))
        if g('iMinAreaPlotsPerUnitType'): rules.append('and at least %d plots for every animal of its own kind' % g('iMinAreaPlotsPerUnitType'))
        if 'iStartDate' in d: rules.append('From the year %s' % (('%d BC' % -g('iStartDate')) if g('iStartDate') < 0 else ('AD %d' % g('iStartDate'))))
        if 'PrereqTech' in d: rules.append('Once someone knows %s' % name(_val(d['PrereqTech'])))
        if 'ObsoleteTech' in d: rules.append('No more once %s is known' % name(_val(d['ObsoleteTech'])))
        sub = 'UNIT_SUBDUED_HZ_' + sfx; tales = 'UNIT_HZ_TALESOF_' + sfx
        builds = [lname(_val(c)) for c in UX[sub]['_d'].get('Buildings', [])] if sub in UX else []
        # the mod's three animal players, worded after their Types
        owner = {'PREDATOR_PLAYER': 'predators', 'PREY_PLAYER': 'prey animals', 'BEAST_PLAYER': 'beasts'}.get(_val(d.get('PlayerType'))) if 'PlayerType' in d else None
        if 'PlayerType' in d and not owner: _die('%s: unknown animal player %s' % (T, _val(d['PlayerType'])))
        animals.append({'id': u, 'spawn': T, 'n': UX[u]['n'], 'ic': UX[u]['ic'], 'owner': owner,
                        'where': where, 'lat': lat, 'lon': lon, 'rules': rules, 'sub': sub if sub in UX else None, 'tales': tales if tales in UX else None,
                        'subBuilds': builds, 'folk': ('BUILDING_HZ_FOLKLORE_' + sfx) if ('BUILDING_HZ_FOLKLORE_' + sfx) in BIX else None,
                        'remains': ('BUILDING_HZ_REMAINS_' + sfx) if ('BUILDING_HZ_REMAINS_' + sfx) in BIX else None,
                        'heritage': ('HERITAGE_HZ_FOLKLORE_' + sfx) if ('HERITAGE_HZ_FOLKLORE_' + sfx) in G['R8_NAMES'] else None, 'r': 8})
    heritage = []
    for T, d, e, b in byk['HeritageInfos']:
        if 'Description' not in d:   # a merge entry of a live heritage: the folklore of round 8 joins its list
            heritage.append({'id': T, 'n': lname(T), 'live': True, 'adds': [name(_val(c)) for c in d.get('PrereqOrHeritage', [])]}); continue
        ecc = []
        for c in d.get('EraCommerceChanges', []):
            x = dict(_kids(c)); v = [int(_val(z)) for z in x['CentiCommerce']]
            ecc.append({'era': G['ERA_NAME'][_val(x['EraType'])], 'v': [z / 100.0 for z in (v + [0, 0, 0, 0])[:4]]})
        btn = os.path.splitext(os.path.basename(_val(d['Button'])))[0].lower() if 'Button' in d else None
        heritage.append({'id': T, 'n': name(T), 'live': False, 'ic': G['ic'](btn) if btn else -1, 'lang': _val(d.get('bNeedLanguage')) == '1',
                         'era': ecc, 'units': [u['id'] for u in units8 if T in [_val(c) for c in (u['_d'].get('Heritage') or [])] or _val(u['_d'].get('Heritage')) == T],
                         'pedia': txt(d, 'Civilopedia', rich), 'game': game(T, 'heritage'), 'r': 8})
    cbon = collections.OrderedDict((T, d) for T, d, e, b in byk['CIV4BonusInfos'])
    L['bdict'] = {T: d for T, d, e, b in byk['CIV4BuildingInfos']}
    BKNOWN = {'Type', 'Description', 'Civilopedia', 'BonusClassType', 'ArtDefineTag', 'TechReveal', 'TechCityTrade'}
    cultures = []
    for T, d, e, b in byk['CIV4UnitCombatInfos']:
        if 'CultureType' not in d: continue
        bt = _val(d['CultureType'])
        if bt not in cbon: _die('%s names the culture %s, which is not a resource of the round' % (T, bt))
        bd = cbon[bt]
        if set(bd) - BKNOWN or _val(bd['BonusClassType']) != 'BONUSCLASS_CULTURE': _die('unhandled culture resource %s' % bt)
        wb = [bb['id'] for bb in r8b if bb['batch'] == 'WC' and bt in [_val(dict(_kids(c))['FreeBonus']) for c in L['bdict'][bb['id']].get('ExtraFreeBonuses', [])]]
        us = [u['id'] for u in units8 if u['batch'] == 'WC' and (T in [_val(c) for c in u['_d'].get('SubCombatTypes', [])] or
                                                                  bt in [_val(c) for c in u['_d'].get('PrereqBonuses', [])] or _val(u['_d'].get('BonusType')) == bt)]
        if len(wb) != 1: _die('the culture %s is given by %d buildings' % (bt, len(wb)))
        cultures.append({'id': bt, 'n': name(bt), 'combat': T, 'combatN': name(T), 'ic': G['ic'](G['art_id'](T)) if G['ic'](G['art_id'](T)) >= 0 else BIX[wb[0]]['ic'],
                         'b': wb[0], 'u': us, 'game': game(bt, 'bonus'), 'era': BIX[wb[0]]['era'], 'r': 8})
    if len(cultures) != len(cbon): _die('%d culture resources, %d cultures' % (len(cbon), len(cultures)))

    # ------------------------------------------------------------ improvements, routes, builds (WI, WT)
    IMP_KNOWN = set('Type Description Civilopedia ArtDefineTag YieldChanges PrereqTech iAdvancedStartCost iUpgradeTime iPillageGold TerrainMakesValids '
                    'ImprovementUpgrade TechYieldChanges ImprovementPillage bExtraterresial bRequiresFlatlands bWaterImprovement iAirBombDefense '
                    'iHealthPercent PropertyManipulators'.split())
    impr = []; IMX = {}
    for T, d, e, b in byk['CIV4ImprovementInfos']:
        extra = set(d) - IMP_KNOWN
        if extra: _die('unhandled improvement tags %s in %s' % (sorted(extra), T))
        tk = _val(d['PrereqTech']); ti = TECHS[tk]
        rungs = []
        for c in d.get('TechYieldChanges', []):
            x = dict(_kids(c)); t2 = _val(x['PrereqTech'])
            rungs.append({'tech': name(t2), 'era': era_ix(TECHS[t2]['era']), 'y': (_ints(x['TechYields']) + [0, 0, 0])[:3], '_x': TECHS[t2]['x']})
        rungs.sort(key=lambda r: r.pop('_x'))
        props = []
        for ps in d.get('PropertyManipulators', []):
            pd = dict(_kids(ps))
            if _val(pd['PropertySourceType']) != 'PROPERTYSOURCE_CONSTANT' or len(pd['iAmountPerTurn']): _die('%s: unhandled property source' % T)
            props.append('%s %s per turn in the city that works it' % (_sg(int(_val(pd['iAmountPerTurn']))), name(_val(pd['PropertyType']))))
        rec = {'id': T, 'n': name(T), 'batch': b, 'ic': G['ic'](G['art_id'](T)), 'tech': ti['desc'], 'era': era_ix(ti['era']), 'tx': ti['x'],
               'y': (_ints(d['YieldChanges']) + [0, 0, 0])[:3] if 'YieldChanges' in d else [0, 0, 0], 'rungs': rungs,
               'terr': [name(_val(dict(_kids(c))['TerrainType'])) for c in d.get('TerrainMakesValids', []) if _val(dict(_kids(c)).get('bMakesValid')) == '1'],
               'water': _val(d.get('bWaterImprovement')) == '1', 'flat': _val(d.get('bRequiresFlatlands')) == '1',
               'space': _val(d.get('bExtraterresial')) == '1', 'health': int(_val(d['iHealthPercent'])) if 'iHealthPercent' in d else 0,
               'airdef': int(_val(d['iAirBombDefense'])) if 'iAirBombDefense' in d else 0, 'pgold': int(_val(d['iPillageGold'])) if 'iPillageGold' in d else 0,
               'props': props, '_up': _val(d['ImprovementUpgrade']) if 'ImprovementUpgrade' in d else None,
               '_time': int(_val(d['iUpgradeTime'])) if 'iUpgradeTime' in d else 0, '_down': _val(d['ImprovementPillage']) if 'ImprovementPillage' in d else None,
               'builds': [], 'pedia': txt(d, 'Civilopedia', rich), 'game': game(T, 'improvement'), 'r': 8}
        if rec['ic'] < 0: _die('%s has no icon' % T)
        impr.append(rec); IMX[T] = rec
        if tk in techs: techs[tk]['tiles'].append(T)
    for r in impr:
        up, down, t_ = r.pop('_up'), r.pop('_down'), r.pop('_time')
        if (up is None) != (t_ == 0): _die('%s: ImprovementUpgrade and iUpgradeTime do not go together' % r['id'])
        r['up'] = {'id': up, 'n': lname(up), 'turns': t_} if up else None
        r['down'] = {'id': down, 'n': lname(down)} if down else None
    for r in impr:
        r['from'] = [{'id': o['id'], 'n': o['n']} for o in impr if o['up'] and o['up']['id'] == r['id']]
    ROUTE_KNOWN = set('Type Description iValue iAdvancedStartCost iMovement iFlatMovement BonusType PrereqOrBonuses Yields TechMovementChanges Button'.split())
    routes = []; RTX = {}
    for T, d, e, b in byk['CIV4RouteInfos']:
        if set(d) - ROUTE_KNOWN: _die('unhandled route tags %s in %s' % (sorted(set(d) - ROUTE_KNOWN), T))
        btn = os.path.splitext(os.path.basename(_val(d['Button'])))[0].lower()
        bon = _val(d.get('BonusType'))
        rec = {'id': T, 'n': name(T), 'batch': b, 'ic': G['ic'](btn), 'value': int(_val(d['iValue'])), 'move': int(_val(d['iMovement'])),
               'flat': int(_val(d['iFlatMovement'])), 'y': (_ints(d['Yields']) + [0, 0, 0])[:3] if 'Yields' in d else [0, 0, 0],
               'needs': ([name(bon)] if bon not in ('', 'NONE') else []) + [name(_val(c)) for c in d.get('PrereqOrBonuses', [])],
               'techMoves': [{'tech': name(_val(dict(_kids(c))['PrereqTech'])), 'v': int(_val(dict(_kids(c))['iMovementChange']))} for c in d.get('TechMovementChanges', [])],
               'builds': [], 'game': game(T, 'route'), 'r': 8}
        if rec['ic'] < 0: _die('%s has no icon' % T)
        routes.append(rec); RTX[T] = rec
    BUILD_KNOWN = set('Type Description Help PrereqTech iTime iCost bKill ImprovementType RouteType EntityEvent HotKey iHotKeyPriority Button'.split())
    builds = []
    for T, d, e, b in byk['CIV4BuildInfos']:
        if set(d) - BUILD_KNOWN: _die('unhandled build tags %s in %s' % (sorted(set(d) - BUILD_KNOWN), T))
        it = _val(d['ImprovementType']) if 'ImprovementType' in d else None; rt = _val(d['RouteType']) if 'RouteType' in d else None
        if bool(it) == bool(rt): _die('%s places %s and %s' % (T, it, rt))
        if (it and it not in IMX) or (rt and rt not in RTX): _die('%s places %s, which is not of the round' % (T, it or rt))
        if _val(d['bKill']) != '0': _die('%s uses up the worker: unhandled' % T)
        tk = _val(d['PrereqTech'])
        by = sorted(set([u['n'] for u in units8 if T in [_val(c) for c in u['_d'].get('Builds', [])]] + [lname(x) for x in L['builds_live'].get(T, [])]))
        if not by: _die('no unit can perform %s' % T)
        rec = {'id': T, 'n': inline(TX(_val(d['Description']))), 'imp': it, 'route': rt, 'tech': name(tk), 'era': era_ix(TECHS[tk]['era']),
               'work': int(_val(d['iTime'])), 'gold': int(_val(d['iCost'])), 'by': by, 'help': txt(d, 'Help')}
        builds.append(rec)
        (IMX[it] if it else RTX[rt])['builds'].append(T)
    for r in impr + routes:
        if not r['builds']: _die('%s has no build: nothing could place it' % r['id'])

    # ------------------------------------------------------------ the round's events (stories, destinies, Filters, DA)
    EV = G['EV']; TRIG_KNOWN = G['TRIG_KNOWN']
    PY_EV_HOOKS = {'hzFilterCanReady', 'hzFilterCanDecline', 'hzCrescendoPrepared', 'hzCrescendoCanDefer', 'hzFilterRecord',
                   'hzCrescendoDoOldBooks', 'hzCrescendoOldBooksHelp'}
    # titles: the stories' generators (the source of their XML), the Filters' generator; other triggers by their Type
    st_title = {}
    for sb in D['STORY_BATCHES']:
        m = _import_gen(G, sb)
        for s in m.STORIES: st_title[m.ttype(s)] = {'title': s['title'], 'thread': s['thread'], 'tech': s['tech']}
    mdf = _import_gen(G, 'DF')
    f_title = {f['key']: f['title'] for f in mdf.FILTERS}
    # the story pacer (HzCrescendo._stories): per era n stories, period STORY_SPACING x n, slot STORY_SPACING x rank + STORY_SHIFT
    story_trigs = [d_ for b_, e_ in G['TRIG8'] for d_ in [dict(_kids(e_))] if b_ in D['STORY_BATCHES']]
    by_era = collections.OrderedDict()
    for d_ in story_trigs:
        Ty = _val(d_['Type']); m = re.match(r'^EVENTTRIGGER_HZ_Z[A-Z]_E(\d\d)_', Ty)
        if not m: _die('%s: a story Type without its era number' % Ty)
        by_era.setdefault(int(m.group(1)), []).append(Ty)
    pace8 = {}
    for en, lst in by_era.items():
        per = C['STORY_SPACING'] * len(lst)
        for r, Ty in enumerate(lst):
            pace8[Ty] = {'k': 'crescendo', 'n': len(lst), 'period': per, 'slot': (C['STORY_SPACING'] * r + C['STORY_SHIFT']) % per,
                         'spacing': C['STORY_SPACING'], 'eraNo': en}
    filt_by_trig = {}
    for row in D['FILTERS']:
        k, sEra, sWarn, sTrial, lw, sReady, sPrice, sEndure, alts = row
        filt_by_trig[sWarn] = (row, 'warn'); filt_by_trig[sTrial] = (row, 'trial')
    KIND8 = {'ZD': 'tale8', 'ZE': 'tale8', 'ZF': 'tale8', 'ZG': 'tale8', 'DF': 'filter', 'DA': 'core',
             'DS': 'destiny', 'DV': 'destiny', 'DG': 'destiny', 'DC': 'destiny', 'DK': 'destiny'}
    SMALL = set('a an and at by for in of on or the to with'.split())
    def title_of(T, b):
        t = re.sub(r'^EVENTTRIGGER_HZ_%s_' % b, '', T).replace('_', ' ').lower().split()
        return ' '.join(x if (i and x in SMALL) else x[:1].upper() + x[1:] for i, x in enumerate(t))
    GRANT8 = collections.defaultdict(list)
    events8 = []; EVX8 = {}
    def nl(t):   # an event text of several paragraphs: [NEWLINE] becomes a line break inside the card's quote
        return inline(re.sub(r'\[PARAGRAPH:\d+\]|\[NEWLINE\]', '\x00', t)).replace('\x00', '<br>')
    for b, e in G['TRIG8']:
        d = dict(_kids(e)); T = _val(d['Type'])
        extra = set(d) - TRIG_KNOWN
        if extra: _die('unhandled trigger tags %s in %s' % (sorted(extra), T))
        if b not in KIND8: _die('%s: an event of batch %s, which has no kind on the page' % (T, b))
        g = lambda k: int(_val(d[k])) if k in d else 0
        art = os.path.splitext(os.path.basename(_val(d['EventArt'])))[0] if 'EventArt' in d else None
        if art: G['art_want']['event'].add(art)
        reqb = [_val(c) for c in d.get('BuildingsRequired', [])]
        tks = [_val(c) for c in d.get('AndPreReqs', [])]
        if 'OrPreReqs' in d: _die('%s: OrPreReqs unhandled in round 8' % T)
        obs = [_val(c) for c in d.get('ObsoleteTechs', [])]
        hook = _val(d['PythonCanDo']) if 'PythonCanDo' in d else None
        cond = []; pace = None
        if reqb: cond.append(('A city with one of: ' if len(reqb) > 1 else 'A city with: ') + ', '.join(lname(x) for x in reqb))
        if g('iMinPopulation'): cond.append('City population %d or more' % g('iMinPopulation'))
        if 'TerrainsRequired' in d or g('iNumPlotsRequired'):
            cond.append('A plot of %s in the city\'s radius' % (' or '.join(name(_val(c)) for c in d.get('TerrainsRequired', [])) or 'any kind'))
        if tks: cond.append('You know ' + ' and '.join(name(t) for t in tks))
        if hook == 'hzCrescendoStoryTurn':
            pace = pace8.get(T) or _die('%s calls the story pacer but is not a story' % T)
            cond.append('Paced: the %d stories of round 8 in its era take turns, each on its own turn in a round of %d turns (turn number divided by %d leaves %d), so that at most one of them can begin every %d turns and never on a turn of round 7\'s stories'
                        % (pace['n'], pace['period'], pace['period'], pace['slot'], pace['spacing']))
        elif hook == 'hzFilterOffer':
            cond.append('You have neither accepted nor declined the Great Filters before, and your team knows %s (the gateway of the %s era)'
                        % (name(gate_tech[D['FILTER_OFFER_ERA']]), G['ERA_NAME'][D['FILTER_OFFER_ERA']]))
        elif hook == 'hzFilterWarn':
            row = filt_by_trig[T][0]; i = gate_era[row[1]]
            cond.append('You accepted the Great Filters; your team knows %s but not yet %s; every earlier filter has had its trial or lies two eras behind; and %d turns have passed since the latest trial (or since you accepted)'
                        % (name(gate_tech[row[1]]), name(D['ERA_GATEWAYS'][i + 2][1]) if i + 2 < len(D['ERA_GATEWAYS']) else 'the gateway two eras later', C['FILTER_GAP']))
        elif hook == 'hzFilterTrial':
            cond.append('%d turns after its warning, once' % C['TRIAL_DELAY'])
        elif hook == 'hzSwarmEpilogue':
            cond.append('%d turns (at Normal speed, scaled by game speed) after the game first sees you own the %s' % (D['SWARM_EPILOGUE_TURNS'], lname(D['SWARM_COORDINATOR'])))
        elif hook in ('hzCrescendoPulse', 'hzCrescendoCanOldBooks'): pass
        elif hook: _die('%s: unhandled PythonCanDo %s' % (T, hook))
        if g('bGlobal'): cond.append('Happens only once in the whole world')
        if 'iPercentGamesActive' in d and g('iPercentGamesActive') != 100: cond.append('Active in %d%% of games' % g('iPercentGamesActive'))
        ttext = None
        for c in d['TriggerTexts'].iter():
            if _strip(c.tag) == 'Text': ttext = TX(_val(c))
        news = TX(_val(list(d['WorldNewsTexts'])[0])) if 'WorldNewsTexts' in d else ''
        choices = []
        for c in d['Events']:
            ev = EV[_val(c)]; ed = dict(_kids(ev)); side = {}
            py = {k: _val(ed[k]) for k in ('PythonCanDo', 'PythonCallback', 'PythonHelp') if k in ed}
            for v in py.values():
                if v not in PY_EV_HOOKS: _die('%s: unhandled event Python %s' % (_val(c), v))
            bare = copy.deepcopy(ev)
            for ch_ in list(bare):
                if _strip(ch_.tag) in ('PythonCanDo', 'PythonCallback', 'PythonHelp'): bare.remove(ch_)
            eff = G['ev_effects'](bare, 0, side)
            if py.get('PythonCanDo') == 'hzFilterCanReady': eff.insert(0, 'Offered only if you were ready for this filter (see the Great Filters)')
            if py.get('PythonCanDo') == 'hzFilterCanDecline': eff.insert(0, 'Offered to human players only: a computer player always accepts')
            if py.get('PythonCanDo') == 'hzCrescendoPrepared': eff.insert(0, 'Offered only in a city whose Preparedness is at least %d' % D['PREPARED_LEVEL'])
            if py.get('PythonCanDo') == 'hzCrescendoCanDefer': eff.insert(0, 'Offered only while the question may be deferred')
            ch = {'t': inline(TX(_val(ed['Description']))), 'eff': eff, '_py': py}
            if side.get('grant'):
                ch['grant'] = side['grant']
                for gb in side['grant']: GRANT8[gb].append((T, len(choices)))
            choices.append(ch)
        cand = [TECHS[t] for t in tks]
        for x in reqb:
            if x in BIX and BIX[x]['era'] is not None: cand.append({'x': BIX[x]['tx'], 'era': ERAS[BIX[x]['era']]})
        if T in filt_by_trig: cand.append(TECHS[gate_tech[filt_by_trig[T][0][1]]])
        if hook == 'hzFilterOffer': cand.append(TECHS[gate_tech[D['FILTER_OFFER_ERA']]])
        if cand: ev_era = era_ix(max(cand, key=lambda x: x['x'])['era']); ev_x = max(cand, key=lambda x: x['x'])['x']
        elif obs: ev_era = max(0, era_ix(min((TECHS[t] for t in obs), key=lambda x: x['x'])['era']) - 1); ev_x = None
        else: ev_era = None; ev_x = None
        kind = KIND8[b]
        if kind == 'tale8': title = (st_title.get(T) or _die('%s is not in its batch\'s story table' % T))['title']
        elif T in filt_by_trig: title = f_title[re.sub(r'^EVENTTRIGGER_HZ_DF_(WARN|TRIAL)_', '', T)] + (': the warning' if filt_by_trig[T][1] == 'warn' else ': the trial')
        else: title = title_of(T, b)
        rec = {'id': T, 'title': title, 'art': art if art and G['has_art'](art, 'event') else None, 'kind': kind, 'batch': b, 'r': 8,
               'era': ev_era, '_x': ev_x, 'text': nl(ttext) if ttext else '', 'news': nl(news) if news else '', 'weight': g('iWeight'),
               'recurring': bool(g('bRecurring')), 'obs': [name(t) for t in obs], 'cond': cond, 'choices': choices, 'hook': hook}
        if pace: rec['pace'] = pace
        if T in st_title: rec['pace'] = dict(rec.get('pace') or {}, tech=st_title[T]['tech'], thread=st_title[T]['thread'])
        events8.append(rec); EVX8[T] = rec
    # technical triggers of DA: the pulse (no popup) and the Old Books' second volume
    pulse = EVX8.pop(D['PULSE_TRIGGER'], None)
    events8 = [e for e in events8 if e['id'] != D['PULSE_TRIGGER']]
    for e in events8:
        for ch in e['choices']: ch.pop('_py')
    for e in events8:
        if e['kind'] == 'tale8' and e['pace']['tech'] in techs: techs[e['pace']['tech']]['st'].append(e['id'])

    # ------------------------------------------------------------ the buildings no city builds: who puts them where
    marker_rule = {}
    for mT, rule, gate, often in D['MARKERS']:
        w = {'fleet': 'Your team owns Departure Halls of at least %d different worldships or seedships' % C['FLEET_NEEDED'],
             'landfall': '%d turns (at Normal speed, scaled by game speed) after The Fleet Is Away arrived' % C['LANDFALL_TURNS'],
             'green': 'Your team knows the technology of the Mars terraforming build and owns at least %d Green Mars plots, and at least a quarter (rounded up) of all Martian land plots of the map' % C['GREEN_MIN'],
             'living': 'Your team owns at least %d of the Terraformed World Wonders (%d exist)' % (C['LIVING_NEEDED'], len(D['TERRAFORMED_WONDERS'])),
             'speaker': 'The Sol Assembly is in session and your team holds its elected office, %s' % name(D['SECRETARY_VOTE']),
             'charter': 'Your team holds the Assembly\'s elected office and at least %d of its %d Charter resolutions are in force' % (C['CHARTER_NEEDED'], len(D['CHARTER_VOTES'])),
             'skies': 'Your team is at war with no living major civilization and has open borders with at least half (and at least one) of those it has met',
             'crafts': 'Your team owns at least %d different thread capstones (rounds 7 and 8 have %d)' % (C['CRAFTS_NEEDED'], len(D['CAPSTONES_R7']) + len(D['CAPSTONES_R8'])),
             'wonders': 'Your team owns at least %d World Wonders, among them at least %d from each of at least %d eras' % (C['WONDERS_NEEDED'], C['WONDER_PER_ERA'], C['WONDER_ERAS'])}.get(rule) or _die('unknown marker rule %s' % rule)
        when = {'turn': 'checked every turn', 'fifth': 'checked every %dth turn' % C['HEAVY_PERIOD'], 'scan': 'checked every %dth turn (a scan of the map)' % C['HEAVY_PERIOD']}[often]
        marker_rule[mT] = {'rule': w, 'when': when, 'gate': gate}
    stations = {}
    for key, vic, sts in D['DESTINIES']:
        for no, sT, kind in sts: stations[sT] = (key, no, kind)
    for bb in r8b:
        gr = GRANT8.get(bb['id'], [])
        if bb['id'] in marker_rule:
            mr = marker_rule[bb['id']]
            bb['grant'] = {'how': 'marker', 'rule': mr['rule'], 'when': mr['when'], 'gate': mr['gate']}
            if gr: _die('%s is a marker and also granted by %s' % (bb['id'], gr))
            continue
        if bb.get('grant'):
            if gr: _die('%s is placed twice (%s, %s)' % (bb['id'], bb['grant']['how'], gr))
            continue
        if bb['tech'] is None and bb.get('via') is None:
            if len(gr) == 1:
                tid, ci = gr[0]; ev = EVX8[tid]
                bb['grant'] = {'ev': tid, 'title': ev['title'], 'c': ev['choices'][ci]['t'],
                               'how': 'lesson' if bb['id'].startswith('BUILDING_HZ_LESSON_') else 'epilogue' if tid.endswith('_EPILOGUE') else 'offer' if tid == D['FILTER_OFFER_TRIGGER'] else 'event8'}
                if ev['era'] is not None: bb['era'], bb['tx'] = ev['era'], ev['_x']
            elif gr:
                bb['grant'] = {'how': 'events', 'evs': [{'ev': t, 'title': EVX8[t]['title'], 'c': EVX8[t]['choices'][i]['t']} for t, i in gr]}
                eras = [EVX8[t]['era'] for t, i in gr if EVX8[t]['era'] is not None]
                if eras: bb['era'] = min(eras); bb['tx'] = min(EVX8[t]['_x'] for t, i in gr if EVX8[t]['_x'] is not None)
            else:
                by = [u['n'] for u in units8 if bb['id'] in [_val(c) for c in u['_d'].get('Buildings', [])]]
                if by: bb['grant'] = {'how': 'unit', 'by': by}
                else: _die('%s: no city builds it, and nothing of round 8 puts it into a city' % bb['id'])
        elif gr: _die('%s can be built and is also granted by %s: unhandled' % (bb['id'], gr))
    # a marker takes the era of the station it waits for (its gate), else of its destiny's first station
    for bb in r8b:
        gt = bb.get('grant') or {}
        if gt.get('how') == 'marker' and bb['era'] is None:
            key = stations.get(bb['id'], (None,))[0]
            ref = gt['gate'] or next((s for s, v in stations.items() if v[0] == key and v[1] == 1), None)
            if ref and BIX[ref]['era'] is not None: bb['era'], bb['tx'] = BIX[ref]['era'], BIX[ref]['tx']
    for e in events8: e.pop('_x', None)

    # ------------------------------------------------------------ the five destinies
    BATCH_OF = {'VOYAGE': 'DV', 'GARDEN': 'DG', 'CONCORD': 'DC', 'CHRONICLE': 'DK', 'SWARM': 'DS'}
    vic = {T: d for T, d, e, b in byk['CIV4VictoryInfo']}
    if list(vic) != list(D['VICTORIES']): _die('the installed victories %s are not HzCrescendoData\'s %s' % (list(vic), D['VICTORIES']))
    thresh = collections.defaultdict(list)
    for bb in r8b:
        for vT, n_ in bb['_r8']['vt']: thresh[vT].append({'id': bb['id'], 'k': n_})
    destinies = []
    for key, vT, sts in [('SWARM', D['EXTRA_DESTINIES'][0][1], D['EXTRA_DESTINIES'][0][2])] + list(D['DESTINIES']):
        b = BATCH_OF[key]
        st = []
        for no, sT, kind in sts:
            if sT not in BIX and key != 'SWARM': _die('station %s is not a building of the pack' % sT)
            rec = {'no': no, 'id': sT, 'kind': kind, 'own': sT in BIX, 'n': BIX[sT]['n'] if sT in BIX else lname(sT)}
            if sT in marker_rule: rec['rule'] = marker_rule[sT]['rule']; rec['when'] = marker_rule[sT]['when']
            if sT in BIX: rec['need'] = [{'id': x, 'n': lname(x), 'k': k} for x, k in BIX[sT]['_r8']['need']] if BIX[sT]['r'] == 8 else []
            st.append(rec)
        vd = vic.get(vT)
        v = {'id': vT, 'n': name(vT) if vd is not None else lname(vT), 'own': vd is not None,
             'pedia': txt(vd, 'Civilopedia', rich) if vd is not None else '', 'th': thresh.get(vT, [])}
        if vd is not None and 'CityCulture' in vd:
            v['culture'] = {'level': lname(_val(vd['CityCulture'])), 'cities': int(_val(vd['iNumCultureCities']))}
        if vd is not None and not v['th']: _die('%s has no threshold building: every team would win it at once' % vT)
        epi = 'EVENTTRIGGER_HZ_%s_EPILOGUE' % b
        if epi not in EVX8: _die('no Epilogue %s' % epi)
        gp = [p['id'] for p in G['pages'] if p['batch'] == b]
        destinies.append({'id': b, 'key': key, 'n': hzr8.DESTINIES[b][0].upper() + hzr8.DESTINIES[b][1:], 'stations': st, 'victory': v,
                          'epilogue': epi, 'techs': [t for t in techs if techs[t]['th'] == b],
                          'b': [bb['id'] for bb in r8b if bb['batch'] == b and bb['id'] not in [s['id'] for s in st]],
                          'pj': [p['id'] for p in G['projects'] if p['batch'] == b], 'u': [u['id'] for u in units8 if u['batch'] == b],
                          'ev': [e['id'] for e in events8 if e['batch'] == b and e['id'] != epi], 'pages': gp,
                          'caps': [bb['id'] for bb in r8b if bb['id'].startswith('BUILDING_HZ_CAPSTONE_') and BIX.get(bb['id'])]})
    # ------------------------------------------------------------ the Sol Assembly (DC): its vote source and resolutions
    VOTE_FLAG = (('bSecretaryGeneral', 'elects the head of the Assembly'), ('bOpenBorders', 'open borders between all members'),
                 ('bFreeTrade', 'free trade between all members'), ('bNoNukes', 'no member may build nuclear weapons'),
                 ('bDefensivePact', 'a defensive pact between all members'), ('bForcePeace', 'peace between all members'),
                 ('bForceNoTrade', 'an embargo'), ('bForceWar', 'war on a target'), ('bAssignCity', 'assigns a city'), ('bVictory', 'a diplomatic victory'))
    VKNOWN = set('Type Description iPopulationThreshold bCityVoting bCivVoting iMinVoters iStateReligionVotePercent iTradeRoutes ForceCivics DiploVotes'.split()) | set(k for k, w in VOTE_FLAG)
    assembly = []
    for T, d, e, b in byk['CIV4VoteSourceInfos']:
        votes = []
        for vT, vd, ve, vb in byk['CIV4VoteInfo']:
            if set(vd) - VKNOWN: _die('unhandled vote tags %s in %s' % (sorted(set(vd) - VKNOWN), vT))
            if T not in [_val(dict(_kids(c))['DiploVoteType']) for c in vd.get('DiploVotes', []) if _val(dict(_kids(c)).get('bValid')) == '1']: continue
            gv = lambda k: int(_val(vd[k])) if k in vd else 0
            what = [w for k, w in VOTE_FLAG if gv(k)]
            if gv('iTradeRoutes'): what.append('%s trade route%s in every city of every member' % (_sg(gv('iTradeRoutes')), '' if gv('iTradeRoutes') == 1 else 's'))
            what += ['every member runs the civic %s' % name(_val(dict(_kids(c))['CivicType'])) for c in vd.get('ForceCivics', [])]
            if not what: _die('%s: a resolution without an effect' % vT)
            votes.append({'id': vT, 'n': name(vT), 'what': [_cap(w) for w in what], 'pct': gv('iPopulationThreshold'), 'min': gv('iMinVoters'),
                          'charter': vT in D['CHARTER_VOTES'], 'speaker': vT == D['SECRETARY_VOTE']})
        assembly.append({'id': T, 'n': name(T), 'every': int(_val(d['iVoteInterval'])), 'building': D['ASSEMBLY_BUILDING'] if D['ASSEMBLY_BUILDING'] in BIX else None, 'votes': votes})
    if sorted(v['id'] for a in assembly for v in a['votes']) != sorted(T for T, d, e, b in byk['CIV4VoteInfo']): _die('resolutions of no assembly')
    for d_ in destinies:
        if d_['id'] == 'DC': d_['assembly'] = assembly

    # ------------------------------------------------------------ the Great Filters
    def alt_words(a):
        if a[0] == 'tech': return 'your team knows %s' % name(a[1])
        if a[0] == 'building': return 'your team owns %s%s' % ('' if a[2] == 1 else '%d × ' % a[2], lname(a[1]))
        if a[0] == 'prep': return 'the mean Preparedness of your five most populous cities is at least %d' % a[1]
        _die('unknown alternative %s' % (a,))
    filters = []
    for row in D['FILTERS']:
        k, sEra, sWarn, sTrial, lw, sReady, sPrice, sEndure, alts = row
        key = re.sub(r'^EVENTTRIGGER_HZ_DF_WARN_', '', sWarn)
        wr, tr = EVX8.get(sWarn), EVX8.get(sTrial)
        if not wr or not tr: _die('filter %d: its triggers are not installed' % k)
        ev_ids = [_val(c) for c in dict(_kids([e for b_, e in G['TRIG8'] if _val(dict(_kids(e))['Type']) == sTrial][0]))['Events']]
        if ev_ids != [sReady, sPrice, sEndure]: _die('filter %d: the trial\'s choices %s are not the table\'s' % (k, ev_ids))
        lessons = sorted(set(gb for ch in tr['choices'] for gb in ch.get('grant', [])))
        filters.append({'k': k, 'key': key, 'n': f_title[key], 'era': gate_era[sEra], 'eraN': G['ERA_NAME'][sEra], 'gate': name(gate_tech[sEra]),
                        'warn': sWarn, 'trial': sTrial, 'alts': [alt_words(a) for a in alts], 'lessons': lessons})
    offer = EVX8.get(D['FILTER_OFFER_TRIGGER']) or _die('no offer trigger')
    vigil = [bb['id'] for bb in r8b if bb['id'] == 'BUILDING_HZ_FILTERS_VIGIL']
    fdata = {'offer': offer['id'], 'era': G['ERA_NAME'][D['FILTER_OFFER_ERA']], 'gap': C['FILTER_GAP'], 'delay': C['TRIAL_DELAY'],
             'acc': D['FILTER_ACCEPTED'], 'dec': D['FILTER_DECLINED'], 'vigil': vigil[0] if vigil else None, 'list': filters,
             'techs': [t for t in techs if techs[t]['th'] == 'DF'], 'prep': D['PREPARED_LEVEL']}

    # ------------------------------------------------------------ re-homes (content\r8\tools_wip\rehome_all_r8.tsv, accepted = yes)
    RH = os.path.join(G['DEV'], 'content', 'r8', 'tools_wip', 'rehome_all_r8.tsv')
    G['files_read_extra'].add(RH)
    with open(RH, encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f, delimiter='\t') if r.get('accepted', '').strip() == 'yes']
    zda = {T: d for T, d, e, b in byk['z:CIV4BuildingInfos']}
    own_pre = {}
    for f in G['bfiles'] + G['hz_glob']('Horizons_*_CIV4UnitInfos.xml'):
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) in ('BuildingInfo', 'UnitInfo'):
                d = dict(_kids(e)); own_pre[_val(d['Type'])] = _val(d['PrereqTech']) if 'PrereqTech' in d else None
    tx_merge = {}
    for f in G['hz_glob']('zDepend_Horizons_TX_CIV4BuildingInfos.xml'):
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) == 'BuildingInfo':
                d = dict(_kids(e)); tx_merge[_val(d['Type'])] = _val(d['PrereqTech'])
    used = set(); rehomes = []
    for r in rows:
        T, kind, old, new = r['type'], r['kind'], r['old_tech'], r['new_tech']
        if new not in TECHS: _die('re-home %s onto the unknown %s' % (T, new))
        if '_HZ_' in T:
            if own_pre.get(T) != new: _die('re-home %s: the pack file has PrereqTech %s, not %s' % (T, own_pre.get(T), new))
            how = 'own'
        elif T in zda:
            if _val(zda[T]['PrereqTech']) != new: _die('re-home %s: DA\'s merge entry has %s, not %s' % (T, _val(zda[T]['PrereqTech']), new))
            used.add(T); how = 'merge'
        elif tx_merge.get(T) == new: how = 'replaces-r7'
        else: _die('re-home %s (%s): no installed entry with PrereqTech %s' % (T, kind, new))
        m = {'id': T, 'n': lname(T), 'k': kind, 'old': name(old), 'own': '_HZ_' in T, 'how': how, 'ic': BIX[T]['ic'] if T in BIX else -1,
             'd': int(r['d_col']) if r.get('d_col', '').lstrip('+-').isdigit() else None}
        rehomes.append(dict(m, new=new, newN=name(new)))
        if new in techs: techs[new]['moved'].append(m)
    if set(zda) - used: _die('DA merge entries without an accepted re-home: %s' % sorted(set(zda) - used))
    refused = []
    with open(RH, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r.get('accepted', '').strip() != 'yes': refused.append({'n': lname(r['type']), 'why': r['accepted'].strip()})

    # ------------------------------------------------------------ the groups: 20 threads, the roads of the destinies and the Filters, faith
    scope = {}
    gd = open(os.path.join(G['DEV'], 'content', 'ROUND8_GUIDE.md'), encoding='utf-8').read()
    G['files_read_extra'].add(os.path.join(G['DEV'], 'content', 'ROUND8_GUIDE.md'))
    for m in re.finditer(r'^\| ([A-Z]{2}) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|$', gd, re.M):
        if m.group(1) in hzr8.THREADS or m.group(1) in hzr8.DESTINIES: scope[m.group(1)] = (m.group(3).strip(), m.group(4).strip())
    ttv = collections.defaultdict(list)
    for t in techs.values(): ttv[t['th']].append(t['id'])
    groups = []
    for code in list(hzr8.THREADS) + list(hzr8.DESTINIES) + ['FA']:
        ts = ttv.get(code, []) + (ttv.get('FB', []) if code == 'FA' else [])
        if not ts: _die('no technology of %s' % code)
        ts.sort(key=lambda t: (techs[t]['col'], techs[t]['row']))
        kind = 'thread' if code in hzr8.THREADS else 'road' if code in hzr8.DESTINIES else 'faith'
        nm = (hzr8.THREADS[code][1] if kind == 'thread' else hzr8.DESTINIES[code] if kind == 'road' else 'the founding of six religions')
        bs = [bb for bb in r8b if bb['batch'] == code] if kind != 'faith' else []
        cap = ('BUILDING_HZ_CAPSTONE_' + hzr8.THREADS[code][0]) if kind == 'thread' else None
        if cap and cap not in BIX: _die('thread %s has no capstone %s' % (code, cap))
        gp = 'CONCEPT_HZ_CRESCENDO_T_' + code
        mv = collections.Counter(m['k'] for t in ts for m in techs[t]['moved'])
        sc = scope.get(code, ('', ''))
        groups.append({'id': code, 'kind': kind, 'n': nm[:1].upper() + nm[1:], 'scope': sc[0] if kind != 'faith' else 'religions that are practised today or were practised in history',
                       'feeds': sc[1] if kind == 'thread' else None, 'techs': ts, 'cap': cap,
                       'nB': sum(1 for bb in bs if bb['cls'] == 'B'), 'nNW': sum(1 for bb in bs if bb['cls'] == 'NW'), 'nWW': sum(1 for bb in bs if bb['cls'] == 'WW'),
                       'era0': techs[ts[0]]['era'], 'era1': max(techs[t]['era'] for t in ts), 'moved': dict(mv),
                       'guide': gp if any(p['id'] == gp for p in G['pages']) else None})
    # every technology in exactly one group
    allg = [t for g_ in groups for t in g_['techs']]
    if sorted(allg) != sorted(techs): _die('technologies outside the groups: %s' % sorted(set(techs) ^ set(allg)))

    # ------------------------------------------------------------ the Old Books, second volume (DA): its constants
    books = None
    bk = EVX8.get(D['BOOKS_TRIGGER'])
    if bk: books = {'id': bk['id'], 'gaps': C['MIN_GAPS']}

    # ------------------------------------------------------------ into the shared lists, checks, the record
    by_art = collections.defaultdict(list)
    for e in G['events'] + events8:
        if e['art']: by_art[e['art']].append(e['id'])
    for e in events8:
        e['share'] = [x for x in by_art.get(e['art'], []) if x != e['id']] if e['art'] else []
    G['events'].extend(events8)
    G['buildings'].sort(key=G['bsort_key'])
    for u in units8: u.pop('_d', None)
    pending = sorted(L['S']['missing'])
    flags = G['FLAGS']
    if pending and '--r8-help-pending' not in flags and '--allow-missing-help' not in flags:
        _die('help_dump has no row for %d round-8 items, e.g. %s (pass --r8-help-pending to build with these shown from the files)' % (len(pending), pending[:6]))
    nb = collections.Counter(bb['cls'] for bb in r8b)
    data = {'groups': groups, 'techs': list(techs.values()), 'civics': L['civics'], 'cats': L['cats'], 'ulines': L['ulines'],
            'plines': list(L['plines'].values()), 'promos': L['promos'], 'combats': L['combats'], 'rels': L['rels'], 'corps': L['corps'],
            'props': L['props'], 'specs': L['specs'], 'esp': L['esp'], 'animals': animals, 'heritage': heritage, 'cultures': cultures,
            'impr': impr, 'routes': routes, 'builds': builds, 'destinies': destinies, 'filters': fdata, 'rehomes': rehomes, 'refused': refused,
            'books': books, 'stories': [{'era': en, 'ids': lst} for en, lst in by_era.items()],
            'weave': {'n': len(techs), 'changed': len(L['changed_live']), 'groups': len(groups), 'rehomes': len(rehomes),
                      'movedB': sum(1 for r in rehomes if r['k'] == 'building'), 'movedU': sum(1 for r in rehomes if r['k'] == 'unit')},
            'counts': {'buildings': len(r8b), 'B': nb['B'], 'NW': nb['NW'], 'WW': nb['WW'], 'units': len(units8), 'events': len(events8),
                       'projects': sum(1 for p in G['projects'] if p['r'] == 8), 'pages': sum(1 for p in G['pages'] if p['r'] == 8),
                       'hints': sum(1 for h in G['hints'] if h['r'] == 8)},
            'help': {k: G['DUMP_KINDS'].get(k, 0) > 0 for k in ('building', 'unit', 'project', 'bonus', 'tech', 'civic', 'promotion', 'unitcombat',
                                                                 'religion', 'corporation', 'specialist', 'improvement', 'route', 'heritage')},
            'pending': pending, 'guide': 'CONCEPT_HZ_CRESCENDO_OVERVIEW' if any(p['id'] == 'CONCEPT_HZ_CRESCENDO_OVERVIEW' for p in G['pages']) else None,
            'superseded': [{'id': t, 'n': lname(t), 'r7': name(a), 'r8': name(b_)} for t, a, b_ in G.get('R7_SUPERSEDED', [])]}
    G['R8_PENDING'] = pending
    return data
