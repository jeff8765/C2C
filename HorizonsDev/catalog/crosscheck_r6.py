# Round 6 ("Atlas") part of the cross-check: re-derives from the XML, the game text and HzAtlas.py, WITHOUT any code of
# build_data.py, the facts that the Atlas tab and the round-6 cards state, and compares them with data.json.
#   python crosscheck_r6.py <mod root> [--staging=AN,AS,...]     (also run at the end of crosscheck.py)
# With --staging the staged batches are read as build_data.py --staging reads them (before an install).
import os, re, sys, io, json, glob, html, collections
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')

def run(MOD, STAGED=()):
    A = os.path.join(MOD, 'Assets'); DEV = os.path.join(MOD, 'HorizonsDev'); STG = os.path.join(DEV, 'staging')
    HZD = [os.path.join(A, 'Modules', 'Horizons')] + [os.path.join(STG, b, 'Modules', 'Horizons') for b in STAGED]
    TXD = [os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons')] + [os.path.join(STG, b, 'XML', 'GameText', 'Modules', 'Horizons') for b in STAGED]
    def files(dirs, pat):
        by = {}
        for d in dirs:
            for f in glob.glob(os.path.join(d, pat)): by[os.path.basename(f)] = f
        return [by[k] for k in sorted(by)]
    def strip(t): return t.split('}')[-1]
    def val(e): return (e.text or '').strip()
    def kids(e): return dict((strip(c.tag), c) for c in e)
    def lst(d, k): return [val(c) for c in d[k]] if k in d else []
    TXT = {}
    for f in files(TXD, '*.xml'):
        for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', io.open(f, encoding='utf-8').read(), re.S): TXT[k] = html.unescape(v.strip())
    REFS = json.load(io.open(os.path.join(DEV, 'tools', 'hz_refs.json'), encoding='utf-8'))
    # round 7: re-homed round-6 buildings and units now need technologies of the pack (crosscheck.add_r7_techs)
    import crosscheck_r7
    crosscheck_r7.add_r7_techs(REFS, HZD[0], TXT)
    def tech(t): return REFS['techs'][t]['desc']
    D = json.load(io.open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
    AT = D.get('atlas')
    problems = []; checked = collections.Counter()
    def cmp(what, page, xml):
        checked[what.split(':')[0]] += 1
        if page != xml: problems.append('%s: page %r, files %r' % (what, page, xml))
    def plain(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()
    def txtplain(t): return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', t)).strip()
    if not AT:
        print('ROUND 6 ("Atlas"): data.json has no Atlas part - nothing to compare'); return 1
    def entries(kind, tag):
        out = []
        for f in files(HZD, 'Horizons_A?_CIV4%s.xml' % kind):
            b = re.search(r'Horizons_([A-Z]{2})_', f).group(1)
            for e in ET.parse(f).getroot().iter():
                if strip(e.tag) == tag: out.append((b, kids(e)))
        return out
    BLD = {val(d['Type']): (b, d) for b, d in entries('BuildingInfos', 'BuildingInfo')}
    EVT = {val(d['Type']): d for b, d in entries('EventInfos', 'EventInfo')}
    TRG = [(b, d) for b, d in entries('EventTriggerInfos', 'EventTriggerInfo')]
    UNT = {val(d['Type']): (b, d) for b, d in entries('UnitInfos', 'UnitInfo')}
    PB = {b['id']: b for b in D['buildings']}; PE = {e['id']: e for e in D['events']}; PU = {u['id']: u for u in D['units']}
    PL = {l['id']: l for l in D['leaders']}; PC = {c['id']: c for c in D['civs']}
    # ---- HzAtlas.py, read with regular expressions (independently of the builder's parser)
    py = [p for p in [os.path.join(STG, b, 'Python', 'Contrib', 'HzAtlas.py') for b in STAGED] + [os.path.join(A, 'Python', 'Contrib', 'HzAtlas.py')] if os.path.exists(p)][0]
    src = io.open(py, encoding='latin-1').read()
    def tup(name): return re.findall(r'"([A-Z0-9_]+)"', re.search(r'^%s = \((.*?)\)' % name, src, re.S | re.M).group(1))
    earth_names, space_names = tup('EARTH_NAMES'), tup('SPACE_NAMES')
    quota = dict((k, int(v)) for k, v in re.findall(r'"WORLDSIZE_([A-Z]+)": (\d+)', re.search(r'^EARTH_QUOTA = \{(.*?)\}', src, re.S | re.M).group(1)))
    all_sizes = [x.replace('WORLDSIZE_', '') for x in tup('EARTH_ALL_SIZES')]
    spacing = int(re.search(r'^SPACING = (\d+)', src, re.M).group(1))
    pace = [(p, int(a), int(b)) for p, a, b in re.findall(r'\("(EVENTTRIGGER_HZ_[A-Z]+_)", (\d+), (\d+)\)', re.search(r'^STORY_PACE = \((.*?)\n\)', src, re.S | re.M).group(1))]
    letters = tup('AX_LETTERS'); ax_spacing = int(re.search(r'^AX_SPACING = (\d+)', src, re.M).group(1))
    # ---- 1. natural wonders: one card each, with the facts of its FeatureInfo
    feats = entries('FeatureInfos', 'FeatureInfo')
    NW = {x['id']: x for x in AT['nw']}
    cmp('natural wonders: number (Earth, space)', (sum(1 for x in AT['nw'] if x['where'] == 'earth'), sum(1 for x in AT['nw'] if x['where'] == 'space')),
        (sum(1 for b, d in feats if b == 'AN'), sum(1 for b, d in feats if b == 'AS')))
    cmp('natural wonders: HzAtlas.py names = the features', sorted(['FEATURE_PLATY_HZ_NW_' + n for n in earth_names + space_names]), sorted(val(d['Type']) for b, d in feats))
    TERR = {}
    for f in glob.glob(os.path.join(A, 'XML', 'Terrain', '*TerrainInfos.xml')) + glob.glob(os.path.join(A, 'Modules', '**', '*TerrainInfos.xml'), recursive=True):
        for T, k in re.findall(r'<Type>(TERRAIN_[A-Z0-9_]+)</Type>.*?<Description>(TXT_KEY_[A-Z0-9_]+)</Description>', io.open(f, encoding='utf-8', errors='replace').read(), re.S):
            TERR.setdefault(T, k)
    for b, d in feats:
        T = val(d['Type']); x = NW.get(T)
        if not x: problems.append('%s: no card on the Atlas tab' % T); continue
        cmp('natural wonders: name: ' + T, x['n'], TXT[val(d['Description'])])
        cmp('natural wonders: plot yield: ' + T, x['y'], [int(val(c)) for c in d['YieldChanges']])
        cmp('natural wonders: number of terrains: ' + T, len(x['terr']), len(list(d['TerrainBooleans'])))
        g = lambda k: int(val(d[k])) if k in d else 0
        r = ' '.join(x['rules']).lower()
        cmp('natural wonders: peak rule: ' + T, 'counts as a peak' in r, bool(g('bCountsAsPeak')))
        cmp('natural wonders: defence: ' + T, re.findall(r'\+(\d+)% defence', r), [str(g('iDefense'))] if g('iDefense') else [])
        cmp('natural wonders: movement: ' + T, re.findall(r'costs (\d+) more movement', r), [str(g('iMovement'))] if g('iMovement') else [])
        cmp('natural wonders: damage: ' + T, re.findall(r'lose (\d+)% of their health', r), [str(g('iTurnDamage'))] if g('iTurnDamage') else [])
        cmp('natural wonders: health: ' + T, bool(re.search(r'health in every city', r)), bool(g('iHealthPercent')))
        cmp('natural wonders: flat land only: ' + T, 'flat land only' in r, bool(g('bRequiresFlatlands')))
        cmp('natural wonders: coastal rule: ' + T, 'only on a plot next to' in r, bool(g('bCoastalOnly')))
        cmp('natural wonders: popup text: ' + T, plain(x['pedia'])[:60], txtplain(TXT[val(d['Civilopedia'])])[:60])
        won = [k for k, (bb, bd) in BLD.items() if [val(c.find('{*}FeatureType') if c.find('{*}FeatureType') is not None else c.find('FeatureType')) for c in bd.get('PrereqOrFeature', [])] == [T]]
        cmp('natural wonders: Wonder of Nature: ' + T, [x['won']], won)
        story = [val(td['Type']) for tb, td in TRG if lst(td, 'FeaturesRequired') == [T]]
        cmp('natural wonders: story: ' + T, [x['story']], story)
        cmp('natural wonders: Earth or space: ' + T, x['where'], 'earth' if b == 'AN' else 'space')
    # ---- 2. every round-6 building: cost, technology, kind, obsolete
    for T, (b, d) in BLD.items():
        p = PB.get(T)
        if not p: problems.append('%s: no building card' % T); continue
        cmp('buildings: cost: ' + T, p['cost'], int(val(d['iCost'])))
        cmp('buildings: technology: ' + T, p['tech'], tech(val(d['PrereqTech'])) if 'PrereqTech' in d else None)
        cmp('buildings: obsolete: ' + T, p['obs'], tech(val(d['ObsoleteTech'])) if 'ObsoleteTech' in d else None)
        gi = int(val(d['iMaxGlobalInstances'])) if 'iMaxGlobalInstances' in d else 0
        pi = int(val(d['iMaxPlayerInstances'])) if 'iMaxPlayerInstances' in d else 0
        kind = 'WW' if gi > 0 else 'NW' if pi > 0 else 'B'
        cmp('buildings: kind: ' + T, p['cls'], kind)
        cmp('buildings: name: ' + T, p['n'], TXT[val(d['Description'])])
        for tag, word in (('iHappiness', 'happiness'), ('iHealth', 'health')):
            if tag in d and int(val(d[tag])):
                n = int(val(d[tag])); cmp('buildings: flat %s: %s' % (word, T), any(re.sub(r'<[^>]+>', '', s) == ('%+d %s' % (n, word)).replace('-', '−') for s in p['base']), True)
    # ---- 3. every round-6 event: choices (text and number), technology gate, pacing slot
    rank = collections.Counter()
    for b, d in TRG:
        T = val(d['Type'])
        if b == 'AY': continue
        e = PE.get(T)
        if not e: problems.append('%s: no event card' % T); continue
        evs = lst(d, 'Events')
        cmp('events: number of choices: ' + T, len(e['choices']), len(evs))
        for i, (c, E) in enumerate(zip(e['choices'], evs)):
            cmp('events: choice text: %s %d' % (T, i + 1), plain(c['t']), txtplain(TXT[val(EVT[E]['Description'])]))
            if 'Building' in EVT[E]: cmp('events: building granted: %s %d' % (T, i + 1), c.get('grant'), [val(EVT[E]['Building'])])
        tkey = [val(c) for c in d['TriggerTexts'].iter() if strip(c.tag) == 'Text'][0]
        def norm(s): return re.sub(r'\s+', ' ', re.sub(r'%s\d_\w+|\b(the city|the building)\b|\((your|foreign)\)', '', s)).strip()
        cmp('events: popup text: ' + T, norm(plain(e['text'])), norm(txtplain(TXT[tkey])))
        want = None
        if 'PythonCanDo' in d:
            if T in letters: want = {'k': 'letter', 'rank': letters.index(T) + 1, 'after': ax_spacing * (letters.index(T) + 1)}
            else:
                for p, per, st in pace:
                    if T.startswith(p): want = {'k': 'cycle', 'period': per, 'slot': (rank[p] * st) % per}; rank[p] += 1; break
        cmp('events: pacing: ' + T, e.get('pace'), want)
        cmp('events: not recurring: ' + T, e['recurring'], False)
        techs = lst(d, 'AndPreReqs') + lst(d, 'OrPreReqs')
        for t in techs: cmp('events: technology named: %s %s' % (T, t), any(tech(t) in c for c in e['cond']), True)
    # ---- 4. Spirit of the Age: era gateway, end, three spirits
    for a in AT['ages']:
        d = [td for tb, td in TRG if val(td['Type']) == a['ev']][0]
        cmp('spirit: gateway: ' + a['ev'], a['gate'], [tech(t) for t in lst(d, 'OrPreReqs')])
        cmp('spirit: no longer asked: ' + a['ev'], a['obs'], [tech(t) for t in lst(d, 'ObsoleteTechs')])
        cmp('spirit: capital: ' + a['ev'], lst(d, 'BuildingsRequired'), ['BUILDING_PALACE'])
        for c, E in zip(a['choices'], lst(d, 'Events')):
            bd = BLD[c['b']][1]
            cmp('spirit: event only: ' + c['b'], (int(val(bd['iCost'])), 'PrereqTech' in bd), (-1, False))
            cmp('spirit: the choice grants it: ' + c['b'], val(EVT[E]['Building']), c['b'])
    cmp('spirit: number of eras', len(AT['ages']), sum(1 for tb, td in TRG if tb == 'AA'))
    # ---- 5. the Great Survey
    S = AT['survey']
    cmp('survey: quota', dict((k.upper(), v) for k, v in S['quota']), quota)
    cmp('survey: all wonders on', [x.upper() for x in S['all']], all_sizes)
    cmp('survey: spacing', S['spacing'], spacing)
    cmp('survey: numbers of wonders', (S['earth'], S['space']), (len(earth_names), len(space_names)))
    sd = [td for tb, td in TRG if tb == 'AY']
    cmp('survey: one trigger', len(sd), 1)
    sd = sd[0]
    cmp('survey: choices', [c['id'] for c in S['choices']], lst(sd, 'Events'))
    for c in S['choices']: cmp('survey: choice text: ' + c['id'], plain(c['t']), txtplain(TXT[val(EVT[c['id']]['Description'])]))
    cmp('survey: once in the world', (val(sd['bGlobal']), val(sd['bRecurring']), val(sd['iWeight'])), ('1', '0', '-1'))
    cmp('survey: human players only', bool(re.search(r'return GC\.getPlayer\(ePlayer\)\.isHuman\(\)', src)), True)
    # every placement rule the page states, against the code (regular expressions here, independent of the builder's pins)
    rules = [plain(r) for r in S['rules']]
    allr = ' '.join(rules)
    def fn(nm):
        m = re.search(r'\ndef %s\(.*?(?=\ndef |\Z)' % nm, src, re.S); return m.group(0) if m else ''
    space_res = re.search(r'^RESERVE_SPACE = (True|False)', src, re.M).group(1) == 'True'
    impr = re.search(r'^RESERVE_IMPROVED = (True|False)', src, re.M).group(1) == 'True'
    personal = 'GAMEOPTION_MAP_PERSONALIZED' in fn('_personalised') and '_personalised()' in fn('_reserveScan')
    cmp('survey rules: space wonders may take reserves', ('of the Earth or of the Solar System' in allr, 'Space wonders never take reserves' in allr), (space_res, not space_res))
    cmp('survey rules: reserves on improved plots', ('an improvement and / or a road' in allr, 'plots without an improvement are used first' in allr), (impr, impr))
    cmp('survey rules: personalised maps', 'With the game option' in allr and 'no plot with vegetation is used' in allr, personal)
    cmp('survey rules: forts and goody huts', ('acts as a city' in allr and 'goody hut' in allr), bool(re.search(r'isActsAsCity\(\) and not info\.isGoody\(\)', src)))
    cmp('survey rules: never resource, city, peak, units', all(w in allr for w in ('a resource', 'a city', 'a peak', 'a plot with units')),
        bool(re.search(r'getBonusType\(-1\) >= 0 or pPlot\.isCity\(\) or pPlot\.getNumUnits\(\) > 0 or pPlot\.isPeak\(\)', fn('_reserveScan'))))
    vegs = tup('RESERVE_VEGETATION')
    cmp('survey rules: vegetation kinds named', len(re.search(r'plain vegetation \((.*?)\)', allr).group(1).replace(' or ', ', ').split(', ')), len(vegs))
    cmp('survey rules: spacing', ('within %d plots' % spacing) in rules[0], True)
    cmp('survey rules: Earth share', ('Of the %d wonders of the Earth' % len(earth_names)) in allr, True)
    cmp('survey rules: all space wonders', ('All %d wonders of the Solar System' % len(space_names)) in allr, True)
    cmp('survey rules: roads stay', 'roads stay' in allr, 'setRouteType' not in src)
    cmp('survey rules: any owner\'s land', "in your land or another nation's" in allr, 'getOwner()' not in fn('_reserveScan') and 'another nation' in TXT.get('TXT_KEY_EVENT_HZ_GREAT_SURVEY_3_HELP', ''))
    # the in-game guide (Atlas 7) states the same reserve rules
    g7 = re.sub(r'\[[^\]]*\]', '', TXT.get('TXT_KEY_CONCEPT_HZ_ATLAS_LANDMARKS_2_PEDIA', ''))
    cmp('survey rules: the guide also lets space wonders take reserves', 'Space wonders never take reserves' not in g7, space_res)
    cmp('survey rules: the guide names the personalised rule', 'no wooded plot is used' in g7, personal)
    cmp('survey: the guide says No Events switches the round\'s events off', bool(re.search(r'No Events', ' '.join(v for k, v in TXT.items() if k.startswith('TXT_KEY_CONCEPT_HZ_ATLAS')))), True)
    # the guide's own sentence about the quota (page Atlas 2) against HzAtlas.py
    g2 = ' '.join(v for k, v in TXT.items() if k.startswith('TXT_KEY_CONCEPT_HZ_ATLAS') and k.endswith('_PEDIA'))
    for k, v in quota.items(): cmp('survey: guide page says %s %d' % (k.title(), v), ('%s %d' % (k.title(), v)) in g2, True)
    # ---- 5b. names of the stories, reports and letters: the page must show the names the in-game guide (batch AG) uses
    guide = re.sub(r'\[[^\]]*\]', '', ' '.join(v for k, v in TXT.items() if k.startswith('TXT_KEY_CONCEPT_HZ_ATLAS')))
    guide_l = guide.lower()
    for e in D['events']:
        if e['r'] != 6: continue
        if e['kind'] in ('report', 'letter'):
            cmp('names: in the guide: ' + e['id'], e['title'].lower() in guide_l and not e['title'].endswith('…'), True)
        if e['kind'] == 'story':
            cmp('names: story in the guide: ' + e['id'], ('%s - %s' % (e['title'], e.get('sub', ''))) in guide, True)
    # ---- 6. outbound: worldships from their XML and Python
    O = AT['outbound']
    for T in O['ships']:
        b, d = UNT[T]; u = PU[T]; m = u['mission']
        code = val(d['Actions'].find('.//{*}Python') if d['Actions'].find('.//{*}Python') is not None else d['Actions'].find('.//Python'))
        n = int(re.search(r'changePopulation\(-(\d+)\)', code).group(1))
        cmp('worldships: citizens taken: ' + T, m['pop'], n)
        cmp('worldships: city keeps: ' + T, m['stay'], int(re.search(r'>= (\d+)', code).group(1)))
        cmp('worldships: hall: ' + T, m['hall'], re.search(r"'(BUILDING_HZ_DEPARTURE_[A-Z0-9_]+)'", code).group(1))
        cmp('worldships: culture: ' + T, m['culture'], int([val(c) for c in d['Actions'].iter() if strip(c.tag) == 'Constant'][0]))
        cmp('worldships: cost: ' + T, [s[1] for s in u['stats'] if s[0] == 'Cost'], [format(int(val(d['iCost'])), ',')])
        cmp('worldships: one in the world: ' + T, u['gmax'], int(val(d['iMaxGlobalInstances'])))
        cmp('worldships: technology: ' + T, u['tech'], tech(val(d['PrereqTech'])))
        cmp('worldships: star in the help text: ' + T, m['star'] in TXT[val(d['Help'])], True)
    cmp('worldships: number', len(O['ships']), len(UNT))
    cmp('letters: order', O['letters'], letters)
    for r in O['reports']:
        d = [td for tb, td in TRG if val(td['Type']) == r['ev']][0]
        cmp('reports: wonder needed: ' + r['ev'], r['b'], lst(d, 'BuildingsRequired'))
    cmp('reports: number', len(O['reports']), sum(1 for tb, td in TRG if tb == 'AO'))
    # ---- 7. peoples: leaders, traits, cities, culture-link places
    civs = entries('CivilizationInfos', 'CivilizationInfo'); lds = entries('LeaderHeadInfos', 'LeaderHeadInfo')
    cmp('peoples: numbers', (sum(1 for c in D['civs'] if c['r'] == 6), sum(1 for l in D['leaders'] if l['r'] == 6)), (len(civs), len(lds)))
    geo = {}
    for b in STAGED:
        p = os.path.join(STG, b, 'core_patch_%s.tsv' % b)
        if os.path.exists(p):
            for line in io.open(p, encoding='utf-8').read().splitlines():
                q = line.split('\t')
                if q[0] == 'coord': geo[q[1]] = [float(q[2]), float(q[3])]
    for f in glob.glob(os.path.join(A, 'Python', '**', 'CvCultureLinkInterface.py'), recursive=True):
        for T, la, lo in re.findall(r'GeographicalCoordinate\("(CIVILIZATION_HZ_[A-Z0-9_]+)",\s*(-?[\d.]+),\s*(-?[\d.]+)\)', io.open(f, encoding='latin-1').read()):
            geo[T] = [float(la), float(lo)]
    for b, d in civs:
        T = val(d['Type']); c = PC.get(T)
        if not c: problems.append('%s: no civilization card' % T); continue
        cmp('peoples: name: ' + T, c['n'], TXT[val(d['Description'])])
        cmp('peoples: leaders: ' + T, c['leaders'], [val(x.find('{*}LeaderName') if x.find('{*}LeaderName') is not None else x.find('LeaderName')) for x in d['Leaders']])
        cmp('peoples: number of city names: ' + T, len(c['cities']), len(list(d['Cities'])))
        cmp('peoples: culture link: ' + T, c.get('geo'), geo.get(T))
        cmp('peoples: flag on a sheet: ' + T, ('f:' + c['fl']) in D['pics'] if c['fl'] else False, True)
    for b, d in lds:
        T = val(d['Type']); l = PL.get(T)
        if not l: problems.append('%s: no leader card' % T); continue
        tl = [val(x.find('{*}TraitType') if x.find('{*}TraitType') is not None else x.find('TraitType')) for x in d['Traits']]
        cmp('peoples: traits: ' + T, [t['id'] for t in l['traits']], [t for t in tl if not (t.endswith('1') and t[:-1] in tl)])
        cmp('peoples: portrait on a sheet: ' + T, ('pt:' + l['pt']) in D['pics'] if l['pt'] else False, True)
    # ---- 8. pictures: every sheet exists with the size data.json gives, and every cell lies inside its sheet
    try:
        from PIL import Image
        for k, (f, w, h) in D['sheets'].items():
            p = os.path.join(HERE, 'site', *f.split('/'))
            cmp('pictures: sheet size: ' + k, list(Image.open(p).size) if os.path.exists(p) else None, [w, h])
    except ImportError:
        problems.append('pictures: Pillow is missing, sheet sizes not compared')
    # the in-game screenshots: with the sheet of in-game screenshots on the page, every wonder shows its own, and no
    # sentence of the page may still say that the models were not seen in the game (or talk about toolkit renders)
    if any(f.endswith('/ingame.webp') for f, w, h in D['sheets'].values()):
        for x in AT['nw']:
            cmp('pictures: in-game screenshot: ' + x['id'], ('g:' + (x.get('shot') or '')) in D['pics'], True)
        pg = io.open(os.path.join(HERE, 'horizons-catalogue.html'), encoding='utf-8').read()
        for phrase in ('not been seen on screen', 'not a screenshot', 'not a game screenshot', 'white square', 'renders.webp', 'render of the', 'previewer'):
            cmp('pictures: the page no longer says "%s"' % phrase, phrase in pg, False)
    for key, (s, x, y, w, h) in D['pics'].items():
        W, H = D['sheets'][s][1:]
        cmp('pictures: cell inside its sheet: ' + key, 0 <= x and 0 <= y and x + w <= W and y + h <= H, True)
    print('\nROUND 6 ("Atlas")%s' % (' - staged batches %s' % ','.join(STAGED) if STAGED else ''))
    print('  facts compared, by kind:', dict(sorted(checked.items())))
    print('  facts compared in all:', sum(checked.values()))
    print('  DISAGREEMENTS:', len(problems))
    for p in problems: print('    ' + p)
    return len(problems)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    staged = [x for a in sys.argv[1:] if a.startswith('--staging=') for x in a.split('=', 1)[1].split(',') if x]
    sys.exit(1 if run(args[0], staged) else 0)
