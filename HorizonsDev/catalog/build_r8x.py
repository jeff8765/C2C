# Round 8 "Crescendo" for the Horizons catalogue, part 1 of build(): units with their upgrade lines, the 175 technologies,
# civics, promotions with their lines and unit combats, religions, corporations, Preparedness, specialists, espionage
# missions. Part 2 (build_r8y.py): animals, native cultures, improvements and routes, events, destinies, Great Filters,
# re-homes, stories and the placement of the buildings no city builds. Helpers live in build_r8.py.
import os, re, csv, collections
from build_r8 import (text, _die, _strip, _kids, _val, _cap, _sg, _ints, _per, _pl, _join, entries, check_staged, YN, CN,
                      TECH_KNOWN, TECH_EFFECT, FINDINGS)


def build(G):
    import build_r7 as B7
    TXT, name, inline, rich = G['TXT'], G['name'], G['inline'], G['rich']
    TX = lambda k: text(G, k)
    ERAS, TECHS, BIX = G['ERAS'], G['TECHS'], G['BIX']
    T8 = G['R8_TECHS']; R8P = G['R8PLAN']
    era_ix = lambda e: ERAS.index(e)
    icon = lambda T: G['ic'](G['art_id'](T))
    G['R8_STAGED_FILES'] = check_staged(G)
    files = G['R8_FILES']
    for f, b, k in files: G['files_read'].add(f)
    byk = collections.defaultdict(list)       # kind -> [(Type, dict, element, batch)]
    for f, b, k in files:
        for T, d, e in entries(f): byk[k].append((T, d, e, b))
    S = {'missing': []}
    def game(T, kind):
        """The game's help text: expected once the dump has rows of that kind; without a row shown from the files."""
        expect = G['DUMP_KINDS'].get(kind, 0) > 0
        if expect: G['help_expected'].append(T)
        if T not in G['DUMP']:
            if expect: S['missing'].append(T)
            return None
        G['dump_used'].add(T)
        return G['game_html'](T) or ''
    def txt(d, k, f=None):
        if k not in d: return ''
        key = _val(d[k])
        return (f or inline)(text(G, key))
    def tech_of(t):
        return t if t and t not in ('NONE', 'TECH_DUMMY') and t in TECHS else None
    NAMES_EX = {}; TECH_EX = {}   # the survey of the live game (content\r8\names_existing_r8.tsv): names and technologies
    with open(os.path.join(G['DEV'], 'content', 'r8', 'names_existing_r8.tsv'), encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r.get('type') and r.get('name'): NAMES_EX.setdefault(r['type'], r['name'])
            if r.get('type') and r.get('tech'): TECH_EX.setdefault(r['type'], r['tech'])
    def lname(t):
        """name of a live entry: the builder's own lookup; the survey's table of every live name when that fails"""
        n_ = name(t)
        if t in G['unresolved'] and t in NAMES_EX:
            while t in G['unresolved']: G['unresolved'].remove(t)
            return NAMES_EX[t]
        return n_
    r8b = [b for b in G['buildings'] if b['r'] == 8]
    pre_of = {}                                 # the technology of every round-8 building, unit, project, improvement, build
    for T, d, e, b in byk['CIV4BuildingInfos'] + byk['CIV4UnitInfos'] + byk['CIV4ImprovementInfos'] + byk['CIV4BuildInfos']:
        pre_of[T] = _val(d['PrereqTech']) if 'PrereqTech' in d else None
    for T, d, e, b in byk['CIV4ProjectInfo']: pre_of[T] = _val(d['TechPrereq'])

    # ------------------------------------------------------------ merge entries of live units (zDepend files of round 8)
    MERGE_OK = {'Type', 'FormationType', 'UnitUpgrades', 'SubCombatTypes', 'Builds', 'ReligionSpreads', 'Buildings', 'UniqueNames'}
    upg_live = collections.defaultdict(list); subc_live = collections.defaultdict(list); builds_live = collections.defaultdict(list)
    spreads_live = collections.defaultdict(list); gp_builds = collections.defaultdict(list)
    for T, d, e, b in byk['z:CIV4UnitInfos']:
        if set(d) - MERGE_OK: _die('unhandled tags %s in the merge entry %s (%s)' % (sorted(set(d) - MERGE_OK), T, b))
        if 'UniqueNames' in d:
            if b != 'KY': _die('great-people names outside batch KY: %s' % T)
            continue
        for c in d.get('UnitUpgrades', []): upg_live[T].append((_val(c) if not len(c) else _val(dict(_kids(c))['UnitType']), b))
        for c in d.get('SubCombatTypes', []): subc_live[_val(c)].append(T)
        for c in d.get('Builds', []): builds_live[_val(c)].append(T)
        for c in d.get('ReligionSpreads', []): spreads_live[_val(dict(_kids(c))['ReligionType'])].append(T)
        for c in d.get('Buildings', []): gp_builds[_val(c)].append(T)

    # ------------------------------------------------------------ units
    U_FLAG = {'bOnlyDefensive': 'Can only defend', 'bIgnoreBuildingDefense': 'Ignores building defences', 'bCanMoveImpassable': 'Crosses impassable plots',
              'bRivalTerritory': 'May enter rival territory', 'bPillage': 'Can pillage', 'bNoCapture': 'Cannot capture cities',
              'bMilitaryHappiness': 'Counts for military happiness', 'bAlwaysHostile': 'Always hostile', 'bAssassin': 'Assassin',
              'bBlendIntoCity': 'Blends into a city', 'bCounterSpy': 'Counter-spy', 'bFirstStrikeImmune': 'Immune to first strikes',
              'bHiddenNationality': 'Hidden nationality', 'bInvisible': 'Invisible', 'bSpy': 'Spy', 'bSabotage': 'Can sabotage',
              'bStealPlans': 'Can steal plans', 'bDestroy': 'Can destroy buildings', 'bInvestigate': 'Can investigate',
              'bNoDefensiveBonus': 'No defensive bonus from terrain', 'bIgnoreZoneofControl': 'Ignores zones of control',
              'bCanMoveAllTerrain': 'Can move on any terrain', 'bIgnoreTerrainCost': 'Ignores terrain movement costs'}
    def gom(x):
        t = _strip(x.tag)
        if t == 'Has': return name(_val(dict(_kids(x))['ID']))
        if t in ('And', 'Or'): return (' and ' if t == 'And' else ' or ').join(gom(c) for c in x)
        if t == 'Not': return 'not ' + ' '.join(gom(c) for c in x)
        _die('unhandled TrainCondition node %s' % t)
    units8 = []; UX = {}
    tpl_saved = dict(G['DEPART_TEMPLATE']); tpl_dv = {}
    for T, d, e, b in byk['CIV4UnitInfos']:
        g = lambda k, dflt=0: int(_val(d[k])) if k in d and re.match(r'^-?\d+$', _val(d[k])) else dflt
        tk = pre_of.get(T)
        ti = TECHS[tk] if tk and tk in TECHS else None
        stats = []
        if g('iCombat'): stats.append(['Strength', str(g('iCombat'))])
        stats.append(['Moves', str(g('iMoves'))])
        stats.append(['Cost', format(g('iCost'), ',') if g('iCost') > 0 else 'none: no city builds it'])
        for k_, lab in (('iCityAttack', 'City attack'), ('iCityDefense', 'City defence')):
            if g(k_): stats.append([lab, _sg(g(k_)) + '%'])
        if g('iFirstStrikes'): stats.append(['First strikes', str(g('iFirstStrikes'))])
        if g('iChanceFirstStrikes'): stats.append(['First-strike chances', str(g('iChanceFirstStrikes'))])
        if g('iCollateralDamage'): stats.append(['Collateral damage', '%d%% (max %d%%, %d units)' % (g('iCollateralDamage'), g('iCollateralDamageLimit'), g('iCollateralDamageMaxUnits'))])
        for k_, lab in (('iWithdrawalProb', 'Withdrawal'), ('iEarlyWithdraw', 'Early withdrawal'), ('iPursuit', 'Pursuit'),
                        ('iInterceptionProbability', 'Interception'), ('iEvasionProbability', 'Evasion')):
            if g(k_): stats.append([lab, '%d%%' % g(k_)])
        if g('iCombatLimit') and g('iCombatLimit') != 100: stats.append(['Damage limit', '%d%%' % g('iCombatLimit')])
        for k_, lab in (('iAirCombat', 'Air strength'), ('iAirRange', 'Air range'), ('iBombardRate', 'Bombard'), ('iBombRate', 'Bomb rate'),
                        ('iCargo', 'Cargo'), ('iEspionagePoints', 'Espionage points'), ('iInvestigation', 'Investigation'), ('iWorkRate', 'Work rate')):
            if g(k_): stats.append([lab, str(g(k_))])
        for c in d.get('UnitCombatMods', []):
            x = dict(_kids(c)); stats.append(['vs ' + G['ucname'](_val(x['UnitCombatType'])), _sg(int(_val(x['iUnitCombatMod']))) + '%'])
        if 'FreePromotions' in d:
            stats.append(['Starts with', ', '.join(name(_val(dict(_kids(c))['PromotionType'])) for c in d['FreePromotions'])])
        missions = []; extra_lines = []
        for act in d.get('Actions', []):
            ms = _val(dict(_kids(act))['MissionType'])
            if ms == 'MISSION_HZ_DEPART':
                # the seedships of DV act like round 6's worldships: round 6's reader checks every statement of each ship's
                # Python on its own (the comparison of whole code between ships is round 6's; the DV ships carry their
                # numbers in more places, so each is compared only with itself)
                G['DEPART_TEMPLATE'].clear()
                rows, mrec = G['read_action'](act, T, d)
                G['DEPART_TEMPLATE'].clear(); G['DEPART_TEMPLATE'].update(tpl_saved)
                stats += rows; missions.append(mrec)
            elif ms == 'MISSION_ANIMAL_COMBAT':
                outs = []
                for o in act.iter():
                    if _strip(o.tag) != 'Outcome': continue
                    od = dict(_kids(o)); com = []
                    for c in od.get('Commerces', []):
                        k_ = [int(_val(x)) for x in c.iter() if _strip(x.tag) == 'Constant']
                        com.append(k_[0] if k_ else int(_val(c) or 0))
                    outs.append((com + [0, 0, 0, 0])[:4] + [int(_val(od['iHappinessTimer'])) if 'iHappinessTimer' in od else 0])
                gold = sorted(set(o[0] for o in outs)); cult = sorted(set(o[2] for o in outs)); hap = sorted(set(o[4] for o in outs))
                extra_lines.append('Its action, Animal Combat (an action the mod gives its subdued animals), stages a show in a city: one of %d '
                                   'outcomes of %s gold and %s culture (amounts the game adapts to the unit) and %s turns of festival.'
                                   % (len(outs), _join([str(x) for x in gold], 'or'), _join([str(x) for x in cult], 'or'), _join([str(x) for x in hap], 'or')))
            else:
                rows, mrec = G['read_action'](act, T, d)
                stats += rows
                if mrec: missions.append(mrec)
        built = []
        if 'PrereqAndBuildings' in d: built.append('needs ' + ', '.join(name(_val(c)) for c in d['PrereqAndBuildings']))
        if 'PrereqOrBuildings' in d: built.append('one of ' + ', '.join(name(_val(c)) for c in d['PrereqOrBuildings']))
        res = []
        if 'BonusType' in d: res.append(name(_val(d['BonusType'])))
        if 'PrereqBonuses' in d: res.append('one of ' + ', '.join(name(_val(c)) for c in d['PrereqBonuses']))
        if 'TrainCondition' in d: res.append(' '.join(gom(c) for c in d['TrainCondition']))
        if 'PrereqReligion' in d: res.append(name(_val(d['PrereqReligion'])) + ' in the city')
        if 'PrereqCorporation' in d: res.append(name(_val(d['PrereqCorporation'])) + ' in the city')
        ups = [(_val(c) if not len(c) else _val(dict(_kids(c))['UnitType'])) for c in d.get('UnitUpgrades', [])]
        rec = {'id': T, 'n': name(T), 'ic': icon(T), 'batch': b, 'r': 8,
               'tech': ti['desc'] if ti else None, 'era': era_ix(ti['era']) if ti else None, 'tx': ti['x'] if ti else None,
               'kind': G['ucname'](_val(d['Combat'])), 'stats': stats, 'flags': [w for k_, w in U_FLAG.items() if g(k_)], 'built': built, 'res': res,
               'where': [name(_val(c)) for c in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else [],
               'obs': name(_val(d['ObsoleteTech'])) if 'ObsoleteTech' in d else None, 'up': [lname(u) for u in ups],
               'max': g('iMaxPlayerInstances') if g('iMaxPlayerInstances') > 0 else 0,
               'gmax': g('iMaxGlobalInstances') if g('iMaxGlobalInstances') > 0 else 0,
               'help': rich(TX(_val(d['Help']))) if 'Help' in d else '', 'game': game(T, 'unit'),
               'strat': inline(TXT.get('TXT_KEY_' + T + '_STRATEGY', '')), 'pedia': rich(TX(_val(d['Civilopedia']))),
               'mission': missions[0] if missions else None, 'food': bool(g('bFood'))}
        if extra_lines: rec['lines'] = extra_lines
        rec['_d'] = d; rec['_up'] = ups
        units8.append(rec); UX[T] = rec
    G['DEPART_TEMPLATE'].clear(); G['DEPART_TEMPLATE'].update(tpl_saved)
    # upgrade edges: a round-8 unit's own list, and the lists merge entries add to live units (united with theirs)
    edges = [(u['id'], t, u['batch']) for u in units8 for t in u['_up']] + [(L, t, b) for L, ts in upg_live.items() for t, b in ts]
    older = set(u['id'] for u in G['units'])   # the pack's units of rounds 1-7
    for a, t, b in edges:
        if '_HZ_' in t and t not in UX and t not in older: _die('%s upgrades to %s, which is not a unit of the pack' % (a, t))
    came = collections.defaultdict(list)
    for a, t, b in edges: came[t].append(a)
    older_u = {u['id']: u for u in G['units']}
    def unit_era(t):
        """for the order of an upgrade line only: a unit's era (the pack's records, else the survey's technology)"""
        if t in UX: return UX[t]['era'] if UX[t]['era'] is not None else 99
        if t in older_u: return older_u[t]['era']
        tk = TECH_EX.get(t)
        return era_ix(TECHS[tk]['era']) if tk in TECHS else 99
    adj = collections.defaultdict(set)
    for a, t, b in edges: adj[a].add(t); adj[t].add(a)
    seen = set(); ulines = []
    for u in units8:
        u['from'] = [lname(a) if a not in UX else UX[a]['n'] for a in came.get(u['id'], [])]
    # every edge of the round belongs to one line: start from the round's units, then from any other unit an edge names
    # (a merge entry may lead a live unit to a unit of an earlier round of the pack)
    for start in [u['id'] for u in units8] + sorted(adj):
        if start in seen or start not in adj: continue
        comp = set(); stack = [start]
        while stack:
            x = stack.pop()
            if x in comp: continue
            comp.add(x); stack.extend(adj[x] - comp)
        seen |= comp
        es = sorted(set((a, t) for a, t, b in edges if a in comp), key=lambda at: (unit_era(at[0]), unit_era(at[1]), at))
        ulines.append({'edges': [[a, t] for a, t in es], 'names': {x: (UX[x]['n'] if x in UX else lname(x)) for x in comp},
                       'own': sorted(x for x in comp if x in UX), 'era': min(unit_era(x) for x in comp)})
    ulines.sort(key=lambda l: (l['era'], (l['own'] or sorted(l['names']))[0]))
    G['units'].extend(units8)
    G['units'].sort(key=lambda u: (u['r'], u['era'] if u['era'] is not None else 99, u['tx'] if u['tx'] is not None else 0, u['n']))
    # the halls of the seedships (DV): no city builds them; the Depart action puts one into the city the ship left
    for u in units8:
        m = u['mission']
        if m and m['kind'] == 'depart':
            h = BIX[m['hall']]
            if h['cost'] != -1: _die('%s: the hall of %s can be built' % (h['id'], u['id']))
            h['era'] = u['era']; h['tx'] = u['tx']; h['grant'] = {'how': 'depart', 'unit': u['id'], 'un': u['n'], 'star': m['star'], 'pop': m['pop']}

    # ------------------------------------------------------------ technologies
    req, tech_file = B7.required_by(G)
    for t in T8:
        if not tech_file.get(t, '').endswith('Horizons_TX_CIV4TechInfos.xml'): _die('%s is not loaded from the pack\'s technology file' % t)
        got = set(x for x, k in req.get(t, []))
        old = set(s.split(':')[0] for s in R8P[t]['required_by'].split())
        new = set(x for x in R8P if t in R8P[x]['or'].split() + R8P[x]['and'].split())
        if got != old | new: _die('%s: the installed tree has it required by %s, the plan by %s' % (t, sorted(got), sorted(old | new)))
    changed_live = sorted(set(x for t in T8 for x, k in req.get(t, []) if not x.startswith('TECH_HZ_')))
    by_tech = collections.defaultdict(lambda: collections.defaultdict(list))
    for b in r8b:
        if pre_of.get(b['id']) in T8: by_tech[pre_of[b['id']]]['b'].append(b['id'])
    for u in units8:
        if pre_of.get(u['id']) in T8: by_tech[pre_of[u['id']]]['u'].append(u['id'])
    for p in G['projects']:
        if p['r'] == 8 and pre_of.get(p['id']) in T8: by_tech[pre_of[p['id']]]['p'].append(p['id'])
    order = {'B': 0, 'NW': 1, 'WW': 2}
    techs = collections.OrderedDict()
    for t in sorted(T8, key=lambda t: (T8[t]['gx'], T8[t]['gy'], t)):
        x = T8[t]; d = x['d']
        extra = set(d) - TECH_KNOWN - set(TECH_EFFECT)
        if extra: _die('unhandled technology tags %s in %s' % (sorted(extra), t))
        g = lambda k: int(_val(d[k])) if k in d else 0
        eff = [w % _sg(g(k)) for k, w in TECH_EFFECT.items() if g(k)]
        if g('bGoodyTech'): eff.append('Can be found in a goody hut')
        # CvPlayer::canResearch: a global technology can be researched only while no team knows it
        if g('bGlobal'): eff.append('Only one civilization discovers it: once a team knows it, nobody else can research it')
        if 'FirstFreeProphet' in d: eff.append('The first civilization to discover it receives a free %s' % name(_val(d['FirstFreeProphet'])))
        bt = by_tech[t]
        techs[t] = {'id': t, 'n': name(t), 'th': x['thread'], 'era': era_ix(x['era']), 'col': x['gx'], 'row': x['gy'], 'cost': x['cost'],
                    'ic': icon(t), 'or': [{'id': p, 'n': name(p)} for p in x['or']], 'and': [{'id': p, 'n': name(p)} for p in x['and']],
                    'by': [{'id': p, 'n': name(p), 'k': k} for p, k in sorted(req.get(t, []), key=lambda pk: (TECHS[pk[0]]['x'], pk[0]))],
                    'eff': eff, 'quote': inline(TX(_val(d['Quote']))), 'strat': inline(TX(_val(d['Strategy']))),
                    'pedia': rich(TX(_val(d['Civilopedia']))),
                    'b': sorted(bt['b'], key=lambda i: (order[BIX[i]['cls']], BIX[i]['cost'], i)), 'u': bt['u'], 'pj': bt['p'],
                    'civ': [], 'promo': [], 'rel': [], 'corp': [], 'esp': [], 'tiles': [], 'moved': [], 'st': [], 'res': [],
                    'game': game(t, 'tech'), 'r': 8}
        if techs[t]['ic'] < 0: _die('%s has no emblem' % t)

    # ------------------------------------------------------------ civics
    def civic_effects(T, d):
        GT = B7.GT
        out = []
        for t, c in d.items():
            if t in GT.C_NOT_EFFECTS or t in GT.C_REVOLUTION: continue
            v = int(_val(c)) if re.match(r'^-?\d+$', _val(c)) else None
            if t in GT.C_SCALAR: out.append(GT.C_SCALAR[t] % _sg(v))
            elif t == 'iWorkerSpeedModifier': out.append('workers %d percent %s' % (abs(v), 'faster' if v >= 0 else 'slower'))
            elif t == 'iTradeRoutes': out.append('%s trade route%s in every city' % (_sg(v), '' if abs(v) == 1 else 's'))
            elif t in ('YieldModifiers', 'CommerceModifiers'): out += _per(_ints(c), YN if t == 'YieldModifiers' else CN, '%s percent %s')
            elif t in ('CapitalYieldModifiers', 'CapitalCommerceModifiers'): out += _per(_ints(c), YN if t == 'CapitalYieldModifiers' else CN, '%s percent %s in the capital')
            elif t == 'TradeYieldModifiers': out += _per(_ints(c), YN, '%s percent %s from trade routes')
            elif t == 'iPopulationgrowthratepercentage': out.append('cities need %d percent %s food to grow' % (abs(v), 'less' if v < 0 else 'more'))
            elif t == 'iCivicPercentAnger': out.append('anger %s percent of the population' % _sg(v))
            elif t == 'bStateReligion':
                if v: out.append('allows a state religion')
            elif t == 'iAttitudeShareMod': out.append('computer rulers who also run it: attitude %s' % _sg(v))
            elif t in ('BuildingHappinessChanges', 'BuildingHealthChanges', 'BuildingProductionModifiers', 'UnitProductionModifiers', 'UnitCombatProductionModifiers'):
                key = {'BuildingHappinessChanges': ('iHappinessChange', 'BuildingType', '%s happiness from each %s'),
                       'BuildingHealthChanges': ('iHealthChange', 'BuildingType', '%s health from each %s'),
                       'BuildingProductionModifiers': ('iProductionModifier', 'BuildingType', '%s percent production of %s'),
                       'UnitProductionModifiers': ('iProductionModifier', 'UnitType', '%s percent production of %s'),
                       'UnitCombatProductionModifiers': ('iProductionModifier', 'UnitCombatType', '%s percent production of %s units')}[t]
                grp = collections.OrderedDict()
                for x in c:
                    xd = dict(_kids(x))
                    grp.setdefault(int(_val(xd[key[0]])), []).append(G['ucname'](_val(xd[key[1]])) if t == 'UnitCombatProductionModifiers' else lname(_val(xd[key[1]])))
                for v2, ns in grp.items(): out.append(key[2] % (_sg(v2), _join(ns)))
            elif t == 'FreeSpecialistCounts':
                for x in c:
                    xd = dict(_kids(x)); out.append('%s free %s in every city' % (_val(xd['iFreeSpecialistCount']), name(_val(xd['SpecialistType']))))
            elif t == 'SpecialistValids':
                out.append('unlimited %s' % _join(name(_val(dict(_kids(x))['SpecialistType'])) + 's' for x in c if _val(dict(_kids(x))['bValid']) == '1'))
            elif t == 'Hurrys':
                for x in c:
                    xd = dict(_kids(x))
                    if _val(xd['bHurry']) == '1': out.append('allows %s' % (GT.HURRY_WORD.get(_val(xd['HurryType'])) or _die('%s: hurry %s' % (T, _val(xd['HurryType'])))))
            elif t == 'ImprovementYieldChanges':
                for x in c:
                    xd = dict(_kids(x)); out.append('%s on every %s' % (_join(_per(_ints(xd['ImprovementYields']), YN, '%s %s')), lname(_val(xd['ImprovementType']))))
            elif t == 'PropertyManipulators':
                for ps in c:
                    pd = dict(_kids(ps))
                    if _strip(ps.tag) != 'PropertySource' or _val(pd['PropertySourceType']) != 'PROPERTYSOURCE_CONSTANT' or 'Active' in pd or len(pd['iAmountPerTurn']):
                        _die('%s: property manipulator not put into words' % T)
                    # round 7's rule (gen_ty.prop_sources): the cities associated with the civic are every city of its player
                    if _val(pd.get('GameObjectType')) not in ('', 'GAMEOBJECT_CITY') or 'iDistance' in pd or _val(pd.get('RelationType')) not in ('', 'RELATION_ASSOCIATED'):
                        _die('%s: property source not put into words' % T)
                    out.append('%s %s a turn in every city' % (_sg(int(_val(pd['iAmountPerTurn']))), name(_val(pd['PropertyType']))))
            elif t == 'CivicAttitudeChanges':
                out.append('a computer ruler who runs it judges others by their civic: %s' % ', '.join(
                    '%s (%s)' % (lname(_val(dict(_kids(x))['CivicType'])), _sg(int(_val(dict(_kids(x))['iAttitudeChange'])))) for x in c))
            # CvCity::totalFreeSpecialists: every city may employ that many specialists on top of its citizens
            elif t == 'iFreeSpecialist': out.append('%s free specialist%s in every city' % (_sg(v), '' if abs(v) == 1 else 's'))
            elif t == 'iHomeAreaMaintenanceModifier': out.append('%s percent maintenance of cities on the capital\'s land mass' % _sg(v))
            elif t == 'iOtherAreaMaintenanceModifier': out.append('%s percent maintenance of cities on other land masses' % _sg(v))
            else: _die('%s: civic tag %s is not put into words' % (T, t))
        return [_cap(x) for x in out]
    opts = collections.OrderedDict((T, d) for T, d, e, b in byk['CIV4CivicOptionInfos'])
    civics = []; CVX = {}
    for T, d, e, b in byk['CIV4CivicInfos']:
        tk = _val(d['TechPrereq']) if 'TechPrereq' in d else 'NONE'
        if tk not in ('', 'NONE') and tk not in TECHS: _die('%s needs the unknown technology %s' % (T, tk))
        tk = tk if tk not in ('', 'NONE') else None
        up = _val(d['Upkeep']) if 'Upkeep' in d else ''
        rec = {'id': T, 'n': name(T), 'batch': b, 'cat': _val(d['CivicOptionType']), 'ic': icon(T),
               'tech': tk, 'techN': name(tk) if tk else None, 'era': era_ix(TECHS[tk]['era']) if tk else None,
               'up': (NAMES_EX.get(up) or lname(up)) if up and up != 'NONE' else None,
               'anarchy': int(_val(d['iAnarchyLength'])) if 'iAnarchyLength' in d else 0,
               'eff': civic_effects(T, d), 'def': False, 'strat': txt(d, 'Strategy'), 'pedia': txt(d, 'Civilopedia', rich), 'game': game(T, 'civic'), 'r': 8}
        if rec['ic'] < 0: _die('%s has no icon' % T)
        if any(k in d for k in B7.GT.C_REVOLUTION): rec['rev'] = True
        civics.append(rec); CVX[T] = rec
        if tk in techs: techs[tk]['civ'].append(T)
    cat_order = []
    for c in civics:
        if c['cat'] not in cat_order: cat_order.append(c['cat'])
    cat_order = [o for o in cat_order if o not in opts] + [o for o in cat_order if o in opts]
    cats = []
    for o in cat_order:
        cs = sorted((c for c in civics if c['cat'] == o), key=lambda c: (TECHS[c['tech']]['x'] if c['tech'] else -1, c['id']))
        dflt = [c['id'] for c in cs if c['tech'] is None]
        if o in opts and len(dflt) != 1: _die('the new category %s has %d civics without a technology (its default)' % (o, len(dflt)))
        if o not in opts and dflt: _die('%s: a civic without a technology in the live category %s' % (dflt, o))
        for c in cs: c['def'] = c['id'] in dflt
        cats.append({'id': o, 'n': name(o) if o in opts else (NAMES_EX.get(o) or lname(o)), 'new': o in opts, 'civics': [c['id'] for c in cs],
                     'def': dflt[0] if dflt else None})

    # ------------------------------------------------------------ promotions, their lines, unit combats
    PROMO_SKIP = {'Type', 'Description', 'Help', 'Sound', 'Button', 'AIWeightbyUnitCombatTypes', 'PromotionLine', 'iLinePriority',
                  'PromotionPrereq', 'TechPrereq', 'UnitCombats', 'NotOnUnitCombatTypes', 'MinEraType'}
    PROMO_NUM = {'iCombatPercent': '%s%% strength', 'iCityAttack': '%s%% city attack', 'iCityDefense': '%s%% city defence',
                 'iMovesChange': '%s movement', 'iVisibilityChange': '%s visibility range', 'iWithdrawalChange': '%s%% withdrawal chance',
                 'iFirstStrikesChange': '%s first strikes', 'iChanceFirstStrikesChange': '%s first-strike chances',
                 'iCollateralDamageChange': '%s%% collateral damage', 'iCollateralDamageProtection': '%s%% protection from collateral damage',
                 'iEnemyHealChange': '%s%% healing in enemy lands', 'iNeutralHealChange': '%s%% healing in neutral lands',
                 'iFriendlyHealChange': '%s%% healing in friendly lands', 'iSameTileHealChange': '%s%% healing for units on the same tile',
                 'iAdjacentTileHealChange': '%s%% healing for units on adjacent tiles', 'iAttackCombatModifierChange': '%s%% strength when attacking',
                 'iDefenseCombatModifierChange': '%s%% strength when defending', 'iExperiencePercent': '%s%% experience',
                 'iUpkeepModifier': '%s%% upkeep', 'iEvasionChange': '%s%% evasion', 'iCaptureProbabilityModifierChange': '%s%% chance to capture',
                 'iCaptureResistanceModifierChange': '%s%% resistance to capture', 'iInvestigationChange': '%s investigation',
                 'iWorkRateModifier': '%s%% work rate', 'iHillsWorkModifier': '%s%% work rate on hills', 'iRevoltProtection': '%s%% protection from revolt',
                 'iCelebrityHappy': '%s happiness in the city it stands in', 'iNumHealSupport': '%s units it can heal at once',
                 'iSelfHealModifier': '%s%% healing of itself', 'iVictoryHeal': '%s%% healing after a victory'}
    PROMO_BOOL = {'bAlwaysHeal': 'Heals even after moving', 'bEnemyRoute': 'Uses enemy roads'}
    def promo_effects(T, d):
        out = []
        for t, c in d.items():
            if t in PROMO_SKIP: continue
            if t in PROMO_NUM: out.append(PROMO_NUM[t] % _sg(int(_val(c))))
            elif t in PROMO_BOOL:
                if _val(c) == '1': out.append(PROMO_BOOL[t])
            elif t in ('TerrainDefenses', 'FeatureDefenses', 'TerrainDoubleMoves', 'FeatureDoubleMoves', 'TerrainWorks', 'FeatureWorks'):
                for x in c:
                    xd = dict(_kids(x)); nums = [k for k in xd if k.startswith('i')]; tt = [k for k in xd if k.endswith('Type')]
                    if len(tt) != 1: _die('unhandled %s in %s' % (t, T))
                    nm = name(_val(xd[tt[0]]))
                    if 'Defenses' in t: out.append('%s%% defence on %s' % (_sg(int(_val(xd[nums[0]]))), nm))
                    elif 'DoubleMoves' in t: out.append('Double movement on %s' % nm)
                    else: out.append(('%s%% work rate on %s' % (_sg(int(_val(xd[nums[0]]))), nm)) if nums else 'Works faster on %s' % nm)
            elif t == 'UnitCombatMods':
                for x in c:
                    xd = dict(_kids(x)); out.append('%s%% against %s units' % (_sg(int(_val(xd['iUnitCombatMod']))), G['ucname'](_val(xd['UnitCombatType']))))
            elif t == 'PropertyManipulators':
                for ps in c:
                    pd = dict(_kids(ps))
                    if _val(pd['PropertySourceType']) != 'PROPERTYSOURCE_CONSTANT' or 'Active' in pd or len(pd['iAmountPerTurn']): _die('%s: property source not put into words' % T)
                    out.append('%s %s per turn where it stands' % (_sg(int(_val(pd['iAmountPerTurn']))), name(_val(pd['PropertyType']))))
            else: _die('unhandled promotion tag %s in %s' % (t, T))
        return out
    plines = collections.OrderedDict()
    for T, d, e, b in byk['CIV4PromotionLineInfos']:
        btn = os.path.splitext(os.path.basename(_val(d['Button'])))[0].lower() if 'Button' in d else None
        plines[T] = {'id': T, 'n': name(T), 'batch': b, 'ic': G['ic'](btn) if btn else -1,
                     'combats': [G['ucname'](_val(c)) for c in d.get('UnitCombatPrereqTypes', [])],
                     'notOn': [G['ucname'](_val(c)) for c in d.get('NotOnUnitCombatTypes', [])],
                     'notDom': [name(_val(c)) for c in d.get('NotOnDomainTypes', [])], 'promos': []}
    promos = []; PRX = {}
    for T, d, e, b in byk['CIV4PromotionInfos']:
        tk = _val(d['TechPrereq']) if 'TechPrereq' in d else None
        ln_ = _val(d['PromotionLine']) if 'PromotionLine' in d else None
        if ln_ and '_HZ_' in ln_ and ln_ not in plines: _die('%s names the unknown line %s' % (T, ln_))
        pre = d.get('PromotionPrereq')
        pre = [] if pre is None else ([_val(pre)] if not len(pre) else [_val(c) for c in pre])
        rec = {'id': T, 'n': name(T), 'batch': b, 'ic': icon(T), 'line': ln_, 'lineN': (plines[ln_]['n'] if ln_ in plines else lname(ln_)) if ln_ else None,
               'prio': int(_val(d['iLinePriority'])) if 'iLinePriority' in d else 0, 'pre': [lname(p) for p in pre],
               'tech': name(tk) if tech_of(tk) else None, 'era': era_ix(TECHS[tk]['era']) if tech_of(tk) else None,
               'dummy': tk == 'TECH_DUMMY', 'minEra': G['ERA_NAME'][_val(d['MinEraType'])] if 'MinEraType' in d else None,
               'combats': [G['ucname'](_val(dict(_kids(c))['UnitCombatType'])) for c in d.get('UnitCombats', []) if _val(dict(_kids(c)).get('bUnitCombat')) != '0'],
               'notOn': [G['ucname'](_val(c)) for c in d.get('NotOnUnitCombatTypes', [])],
               'help': rich(TX(_val(d['Help']))) if 'Help' in d else '', 'eff': promo_effects(T, d), 'game': game(T, 'promotion'), 'r': 8}
        if rec['ic'] < 0: _die('%s has no icon' % T)
        promos.append(rec); PRX[T] = rec
        if ln_ in plines: plines[ln_]['promos'].append(T)
        if tech_of(tk) in techs: techs[tk]['promo'].append(T)
    for l in plines.values():
        l['promos'].sort(key=lambda t: (PRX[t]['prio'], t))
        if l['ic'] < 0 and l['promos']: l['ic'] = PRX[l['promos'][0]]['ic']
    # the traditions: a capstone's FreePromoTypes gives one to the units trained in its city
    trad_by = collections.defaultdict(list)
    for T, d, e, b in byk['CIV4BuildingInfos']:
        for c in d.get('FreePromoTypes', []): trad_by[_val(dict(_kids(c))['PromotionType'])].append(T)
    for p in promos:
        p['by'] = trad_by.get(p['id'], [])
        if p['dummy'] and not p['by']: _die('%s can be learnt by no unit (TECH_DUMMY) and no building gives it' % p['id'])
    combats = []
    for T, d, e, b in byk['CIV4UnitCombatInfos']:
        btn = os.path.splitext(os.path.basename(_val(d['Button'])))[0].lower() if 'Button' in d else None
        own = [u['id'] for u in units8 if _val(u['_d']['Combat']) == T or T in [_val(c) for c in u['_d'].get('SubCombatTypes', [])]]
        combats.append({'id': T, 'n': name(T), 'batch': b, 'ic': G['ic'](btn) if btn else -1,
                        'culture': _val(d['CultureType']) if 'CultureType' in d else None,
                        'live': sorted(set(lname(u) for u in subc_live.get(T, []))), 'own': own, 'game': game(T, 'unitcombat'), 'r': 8})

    # ------------------------------------------------------------ religions and corporations
    holy = {bb['id']: bb['_r8']['holy'] for bb in r8b if bb['_r8']['holy']}
    rels = []
    for T, d, e, b in byk['CIV4ReligionInfo']:
        tk = _val(d['TechPrereq']); gl = 'hz_rel_' + T.split('_HZ_')[1].lower()
        shrine = [i for i, r in holy.items() if r == T]
        rec = {'id': T, 'n': name(T), 'adj': txt(d, 'Adjective'), 'batch': b, 'ic': G['ic'](gl),
               'gl': gl if os.path.exists(os.path.join(G['PROD'], 'glyph', gl + '.png')) else None,
               'tech': tk, 'techN': name(tk), 'era': era_ix(TECHS[tk]['era']),
               'free': {'id': _val(d['FreeUnit']), 'n': name(_val(d['FreeUnit'])), 'k': int(_val(d['iFreeUnits']))} if 'FreeUnit' in d else None,
               'spread': int(_val(d['iSpreadFactor'])), 'holy': _ints(d['HolyCityCommerces']), 'glob': _ints(d['GlobalReligionCommerces']),
               'state': _ints(d['StateReligionCommerces']), 'shrine': shrine,
               'b': [bb['id'] for bb in r8b if bb['_r8']['rel'] == T and bb['id'] not in shrine],
               'u': [u['id'] for u in units8 if _val(u['_d'].get('PrereqReligion')) == T or any(_val(dict(_kids(c))['ReligionType']) == T for c in u['_d'].get('ReligionSpreads', []))],
               'spreaders': sorted(set(lname(u) for u in spreads_live.get(T, []))),
               'pedia': txt(d, 'Civilopedia', rich), 'game': game(T, 'religion'), 'r': 8}
        if rec['ic'] < 0: _die('%s has no icon' % T)
        rels.append(rec)
        if tk in techs: techs[tk]['rel'].append(T)
    corps = []
    for T, d, e, b in byk['CIV4CorporationInfo']:
        tk = tech_of(_val(d['TechPrereq'])); gl = 'hz_corp_' + T.split('_HZ_')[1].lower()
        hq = [bb['id'] for bb in r8b if bb['_r8']['founds'] == T]
        rec = {'id': T, 'n': name(T), 'batch': b, 'ic': G['ic'](gl), 'gl': gl if os.path.exists(os.path.join(G['PROD'], 'glyph', gl + '.png')) else None,
               'tech': tk, 'techN': name(tk) if tk else None, 'era': era_ix(TECHS[tk]['era']) if tk else (BIX[hq[0]]['era'] if hq else None),
               'needs': [name(_val(c)) for c in d.get('PrereqBonuses', [])],
               'makes': name(_val(d['BonusProduced'])) if _val(d.get('BonusProduced')) not in ('', 'NONE') else None,
               'com': _ints(d['CommercesProduced']), 'yld': _ints(d['YieldsProduced']), 'hqc': _ints(d['HeadquarterCommerces']),
               'happy': int(_val(d['iHappiness'])), 'health': int(_val(d['iHealth'])), 'maint': int(_val(d['iMaintenance'])),
               'spread': int(_val(d['iSpreadFactor'])), 'cost': int(_val(d['iSpreadCost'])), 'hq': hq,
               'founders': sorted(set(lname(u) for h in hq for u in gp_builds.get(h, []))),
               'b': [bb['id'] for bb in r8b if bb['_r8']['corp'] == T],
               'u': [u['id'] for u in units8 if _val(u['_d'].get('PrereqCorporation')) == T or any(_val(dict(_kids(c))['CorporationType']) == T for c in u['_d'].get('CorporationSpreads', []))],
               'pedia': txt(d, 'Civilopedia', rich), 'game': game(T, 'corporation'), 'r': 8}
        if rec['ic'] < 0: _die('%s has no icon' % T)
        corps.append(rec)
        if tk in techs: techs[tk]['corp'].append(T)
    for b_ in r8b:   # shrines and headquarters: no city builds them, a great person does (the merge entries' Buildings lists)
        if b_['cost'] == -1 and b_['id'] in gp_builds:
            b_['grant'] = {'how': 'gp', 'by': sorted(set(lname(u) for u in gp_builds[b_['id']]))}
            if b_['era'] is None and b_['id'] in holy:
                rt = G['G_REL_TECH'][holy[b_['id']]]; b_['era'] = era_ix(TECHS[rt]['era']); b_['tx'] = TECHS[rt]['x']
            if b_['id'] in holy: b_['grant']['holy'] = name(holy[b_['id']])

    # ------------------------------------------------------------ Preparedness, specialists, espionage
    props = []
    for T, d, e, b in byk['CIV4PropertyInfos']:
        mans = []
        for ps in d.get('PropertyManipulators', []):
            pd = dict(_kids(ps)); st = _val(pd['PropertySourceType'])
            if st == 'PROPERTYSOURCE_DECAY': mans.append('Every turn a city loses %s percent of its value, towards zero' % _val(pd['iPercent']))
            elif st == 'PROPERTYSOURCE_CONSTANT' and len(pd['iAmountPerTurn']) and _strip(list(pd['iAmountPerTurn'])[0].tag) == 'Div':
                dv = dict(_kids(list(pd['iAmountPerTurn'])[0]))
                if _val(dv['AttributeType']) != 'ATTRIBUTE_POPULATION': _die('%s: unhandled drain' % T)
                k_ = int(_val(dv['Constant']))
                mans.append('%s per turn for every %d citizens of a city (an integer division)' % ('−1' if k_ < 0 else '+1', abs(k_)))
            else: _die('%s: unhandled manipulator %s' % (T, st))
        levels = []
        for pb in d.get('PropertyBuildings', []):
            x = dict(_kids(pb)); bt = _val(x['BuildingType'])
            lo, hi = int(_val(x['iMinValue'])), int(_val(x['iMaxValue']))
            levels.append({'id': bt, 'n': name(bt), 'min': lo, 'max': hi})
            bb = BIX[bt]
            if bb['cost'] != -1: _die('%s: the level building %s can be built' % (T, bt))
            bb['grant'] = {'how': 'level', 'prop': name(T), 'min': lo, 'max': hi}
        src = collections.defaultdict(list)
        for bb in G['buildings']:
            if T in bb['_pm']: src[bb['batch']].append(bb['id'])
        props.append({'id': T, 'n': name(T), 'batch': b, 'decay': mans, 'range': [int(_val(d['iOperationalRangeMin'])), int(_val(d['iOperationalRangeMax']))],
                      'levels': sorted(levels, key=lambda l: l['min']), 'src': dict(src),
                      'gl': 'hz_glyph_preparedness' if os.path.exists(os.path.join(G['PROD'], 'glyph', 'hz_glyph_preparedness.png')) else None,
                      'civ': [c['id'] for c in civics if any(name(T) in z for z in c['eff'])],
                      'units': [u['id'] for u in units8 if any(_val(dict(_kids(ps)).get('PropertyType')) == T for ps in u['_d'].get('PropertyManipulators', []))],
                      'r': 8})
    specs = []
    for T, d, e, b in byk['CIV4SpecialistInfos']:
        eff = _per(_ints(d['Yields']), YN, '%s %s') + _per(_ints(d['Commerces']), CN, '%s %s')
        if 'iHappinessPercent' in d: eff.append('%s happiness for every 100 of these specialists' % _sg(int(_val(d['iHappinessPercent']))))
        if 'iHealthPercent' in d: eff.append('%s health for every 100 of these specialists' % _sg(int(_val(d['iHealthPercent']))))
        for ps in d.get('PropertyManipulators', []):
            pd = dict(_kids(ps))
            if _val(pd['PropertySourceType']) != 'PROPERTYSOURCE_CONSTANT' or len(pd['iAmountPerTurn']): _die('%s: unhandled property source' % T)
            eff.append('%s %s per turn in its city' % (_sg(int(_val(pd['iAmountPerTurn']))), name(_val(pd['PropertyType']))))
        specs.append({'id': T, 'n': name(T), 'batch': b, 'ic': G['ic']('hz_spec_' + T.split('_HZ_')[1].lower()), 'eff': [_cap(z) for z in eff],
                      'gp': name(_val(d['GreatPeopleUnitType'])) if 'GreatPeopleUnitType' in d else None,
                      'gpr': int(_val(d['iGreatPeopleRateChange'])) if 'iGreatPeopleRateChange' in d else 0,
                      'xp': ['%s units: +%s experience' % (G['ucname'](_val(dict(_kids(z))['UnitCombatType'])), _val(dict(_kids(z))['iModifier'])) for z in d.get('UnitCombatExperienceTypes', [])],
                      'slots': [{'id': bb['id'], 'k': k_} for bb in G['buildings'] for s_, k_ in bb['_slots'] if s_ == T],
                      'frees': [{'id': bb['id'], 'k': k_} for bb in G['buildings'] for s_, k_ in bb['_frees'] if s_ == T],
                      'civ': [c['id'] for c in civics if any(name(T) in z for z in c['eff'])],
                      'help': rich(TX(_val(d['Help']))) if 'Help' in d else '', 'pedia': txt(d, 'Civilopedia', rich), 'game': game(T, 'specialist'), 'r': 8})
        if specs[-1]['ic'] < 0: _die('%s has no icon' % T)
    ESP_KNOWN = set('Type Description iCost bIsPassive bIsTwoPhases bTargetsCity bSelectPlot TechPrereq iVisibilityLevel bInvestigateCity bSeeDemographics '
                    'bNoActiveMissions bSeeResearch bDestroyImprovement iDifficultyMod iDestroyBuildingCostFactor iDestroyUnitCostFactor '
                    'iDestroyProjectCostFactor iDestroyProductionCostFactor iBuyUnitCostFactor iBuyCityCostFactor iStealTreasuryTypes '
                    'iCityInsertCultureAmountFactor iCityInsertCultureCostFactor iCityPoisonWaterCounter iCityUnhappinessCounter iCityRevoltCounter '
                    'iBuyTechCostFactor iSwitchCivicCostFactor iSwitchReligionCostFactor iPlayerAnarchyCounter iCounterespionageNumTurns '
                    'iCounterespionageMod iWarWearinessCounter bNuke bRevolt bDisablePower PrereqGameOption'.split())
    ESP_WORD = (('iCityUnhappinessCounter', 'unhappiness in the target city for %s turns'), ('iCityRevoltCounter', 'disorder in the target city for %s turns'),
                ('iCityPoisonWaterCounter', 'poisoned water in the target city for %s turns'), ('iPlayerAnarchyCounter', 'anarchy for the target civilization for %s turns'),
                ('iWarWearinessCounter', 'war weariness of the target for %s turns'), ('iCounterespionageNumTurns', 'counter-espionage for %s turns'),
                ('iCounterespionageMod', 'counter-espionage strength %s percent'), ('iVisibilityLevel', 'shows the target at visibility level %s'),
                ('iStealTreasuryTypes', 'steals %s percent of the treasury'), ('iDestroyBuildingCostFactor', 'destroys a building (cost factor %s)'),
                ('iDestroyUnitCostFactor', 'destroys a unit (cost factor %s)'), ('iDestroyProjectCostFactor', 'destroys a project (cost factor %s)'),
                ('iDestroyProductionCostFactor', 'destroys production (cost factor %s)'), ('iBuyUnitCostFactor', 'bribes a unit (cost factor %s)'),
                ('iBuyCityCostFactor', 'incites the city to revolt (cost factor %s)'), ('iCityInsertCultureAmountFactor', 'inserts culture (%s percent)'),
                ('iBuyTechCostFactor', 'steals a technology (cost factor %s)'), ('iSwitchCivicCostFactor', 'forces a civic change (cost factor %s)'),
                ('iSwitchReligionCostFactor', 'forces a religion change (cost factor %s)'))
    ESP_FLAG = (('bInvestigateCity', 'investigates the city'), ('bSeeDemographics', 'shows the demographics'), ('bSeeResearch', 'shows the research'),
                ('bDestroyImprovement', 'destroys an improvement'), ('bNoActiveMissions', 'blocks active missions'), ('bNuke', 'nuclear sabotage'),
                ('bRevolt', 'starts a revolt'), ('bDisablePower', 'cuts the power'))
    esp = []
    for T, d, e, b in byk['CIV4EspionageMissionInfo']:
        extra = set(d) - ESP_KNOWN
        if extra: _die('unhandled espionage tags %s in %s' % (sorted(extra), T))
        g = lambda k: int(_val(d[k])) if k in d else 0
        does = [w for k, w in ESP_FLAG if g(k)] + [w % format(g(k), ',') for k, w in ESP_WORD if g(k)]
        tk = tech_of(_val(d.get('TechPrereq')))
        esp.append({'id': T, 'n': name(T), 'batch': b, 'cost': g('iCost'), 'passive': bool(g('bIsPassive')), 'two': bool(g('bIsTwoPhases')),
                    'city': bool(g('bTargetsCity')), 'plot': bool(g('bSelectPlot')), 'diff': g('iDifficultyMod'), 'does': [_cap(x) for x in does],
                    'tech': tk, 'techN': name(tk) if tk else None, 'era': era_ix(TECHS[tk]['era']) if tk else None,
                    'option': lname(_val(d['PrereqGameOption'])) if 'PrereqGameOption' in d else None, 'r': 8})
        if tk in techs: techs[tk]['esp'].append(T)
    import build_r8y
    return build_r8y.build(G, dict(locals()))
