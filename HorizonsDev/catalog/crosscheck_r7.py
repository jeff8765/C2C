# Round 7 ("Tapestry") part of the cross-check: re-derives from the installed XML, the game text and the round's plan
# files, WITHOUT any code of build_data.py, build_r7.py or tools\gen_ty.py, what the Tapestry tab states, and compares it
# with data.json:
#   technologies  name, era, tree column and row, cost, prerequisites (or / and), the technologies that now require each
#                 (every technology file the game loads), quotation, strategy, direct effects, emblem, thread and order,
#                 and what each unlocks: round-7 buildings and wonders, civics, map resources, re-homes, stories
#   threads       order, technologies, counts of buildings and World Wonders, the capstone National Wonder
#   civics        name, category, technology, upkeep present, anarchy, every number of the XML in the effect lines
#   resources     name, reveal and trade technology, plot yield, health, happiness, its buildings, the improvements that
#                 work it and their yields, the map symbol on the glyph sheet
#   re-homes      every accepted row: the installed entry (merge entry or the pack's own file) moves it onto the new
#                 technology, and the page lists it there with the old technology
#   stories       every trigger of ZA, ZB, ZC: a card of kind 'tale', its technology, number of choices, picture
# The round-7 buildings themselves go through crosscheck.py's building check (XML, game help text, page).
#   python crosscheck_r7.py <mod root>     (also run at the end of crosscheck.py)
import os, re, sys, io, json, glob, html, csv, collections
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8', errors='replace')

def _strip(t): return t.split('}')[-1]
def _val(e): return (e.text or '').strip()
def _kids(e): return dict((_strip(c.tag), c) for c in e)


def add_r7_techs(refs, hz_dir, txt):
    """The pack's own technologies are not in tools\\hz_refs.json (written before they were installed): add their names,
    eras and columns from the installed technology file of batch TX and the game text."""
    f = os.path.join(hz_dir, 'Horizons_TX_CIV4TechInfos.xml')
    if not os.path.exists(f): return 0
    n = 0
    for e in ET.parse(f).getroot().iter():
        if _strip(e.tag) != 'TechInfo': continue
        d = _kids(e); t = _val(d['Type'])
        if t in refs['techs']: continue
        refs['techs'][t] = {'desc': txt[_val(d['Description'])], 'era': _val(d['Era']), 'x': int(_val(d['iGridX']))}
        n += 1
    return n


def run(MOD):
    A = os.path.join(MOD, 'Assets'); DEV = os.path.join(MOD, 'HorizonsDev'); HZ = os.path.join(A, 'Modules', 'Horizons')
    R7D = os.path.join(DEV, 'content', 'r7')
    D = json.load(io.open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
    T7 = D.get('tapestry')
    if not T7:
        print('ROUND 7 ("Tapestry"): data.json has no Tapestry part - nothing to compare'); return 1
    TXT = {}
    for f in glob.glob(os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
        for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', io.open(f, encoding='utf-8').read(), re.S): TXT[k] = html.unescape(v.strip())
    problems = []; checked = collections.Counter()
    def cmp(what, page, xml):
        checked[what.split(':')[0]] += 1
        if page != xml: problems.append('%s: page %r, files %r' % (what, page, xml))
    def plain(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()
    def txtplain(t): return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', ' ', t)).strip()
    def infos(path, node):
        out = collections.OrderedDict()
        for e in ET.parse(path).getroot().iter():
            if _strip(e.tag) == node: out[_val(_kids(e)['Type'])] = _kids(e)
        return out
    def lst(d, k): return [_val(c) for c in d[k]] if k in d else []
    def tsv(p):
        with io.open(p, encoding='utf-8-sig', newline='') as f:
            rows = [l for l in f.read().splitlines() if l.strip() and not l.lstrip().startswith('#')]
        head = rows[0].split('\t')
        return [dict(zip(head, [x.strip() for x in r.split('\t')])) for r in rows[1:]]
    ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
            'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN', 'C2C_ERA_GALACTIC']
    PAGE_T = {t['id']: t for t in T7['techs']}; PAGE_C = {c['id']: c for c in T7['civics']}; PAGE_R = {r['id']: r for r in T7['res']}
    BIX = {b['id']: b for b in D['buildings']}; EVX = {e['id']: e for e in D['events']}
    IMG = json.load(io.open(os.path.join(HERE, 'images.json'), encoding='utf-8'))
    MAN = json.load(io.open(os.path.join(DEV, 'art', 'prod', 'manifest.json'), encoding='utf-8'))
    ICON_OF = {}
    for e in MAN:
        if e.get('icon') and e.get('type') and e.get('kind') in ('tech', 'civic', 'resource'): ICON_OF[e['type']] = e['id']

    # ---------------------------------------------------------------- the installed tree (every loaded technology file)
    mlf = ET.parse(os.path.join(A, 'Modules', 'MLF_CIV4ModularLoadingControls.xml')).getroot()
    loaded = [_val(_kids(m)['Directory']) for m in mlf.iter() if _strip(m.tag) == 'Module' and _val(_kids(m)['bLoad']) == '1']
    tech_files = [os.path.join(A, 'XML', 'Technologies', 'CIV4TechInfos.xml')]
    for d_ in loaded:
        for dp, dn, fn in os.walk(os.path.join(A, 'Modules', d_)):
            tech_files += [os.path.join(dp, n) for n in fn if 'techinfos' in n.lower() and n.lower().endswith('.xml')]
    TREE = {}
    for f in tech_files:
        for t, d in infos(f, 'TechInfo').items(): TREE[t] = d
    by = collections.defaultdict(set)
    for t, d in TREE.items():
        for p in lst(d, 'OrPreReqs') + lst(d, 'AndPreReqs'): by[p].add(t)
    alltechs = infos(os.path.join(HZ, 'Horizons_TX_CIV4TechInfos.xml'), 'TechInfo')
    # round 8: the pack's technology file holds both rounds; round 7's are the rows of its own plan (read below)
    plan = {r['type']: r for r in tsv(os.path.join(R7D, 'TECH_PLAN_R7.tsv'))}
    techs = collections.OrderedDict((t, d) for t, d in alltechs.items() if t in plan)
    cmp('technologies: count', len(T7['techs']), len(techs))
    # names of older technologies: the core game text (only those the page names)
    core_desc = {t: _val(TREE[t]['Description']) for t in TREE if not t.startswith('TECH_HZ_') and 'Description' in TREE[t]}
    core_txt = {}
    keys = set(core_desc.values())
    for dp, dn, fn in os.walk(os.path.join(A, 'XML', 'GameText')):
        for n in fn:
            if not n.lower().endswith('.xml'): continue
            s = io.open(os.path.join(dp, n), encoding='utf-8', errors='replace').read()
            for k, v in re.findall(r'<Tag>(TXT_KEY_TECH_[A-Z0-9_]+)</Tag>\s*<English>(.*?)</English>', s, re.S):
                if k in keys and k not in core_txt: core_txt[k] = html.unescape(v.strip())
    def tname(t):
        if t in alltechs: return TXT[_val(alltechs[t]['Description'])]
        return core_txt.get(core_desc.get(t))
    thread_rows = [r for r in tsv(os.path.join(R7D, 'THREADS_R7.tsv'))]
    EFF = {'iHappiness': 'happiness', 'iHealth': 'health', 'iTradeRoutes': 'trade route', 'iWorkerSpeedModifier': 'Workers',
           'iFeatureProductionModifier': 'clearing forests', 'iGlobalTradeModifier': 'all trade routes', 'iGlobalForeignTradeModifier': 'foreign trade routes'}
    # the round's buildings by technology (installed thread files), civics, resources, stories
    TH = [r['batch'] for r in thread_rows]
    b7 = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(HZ, 'Horizons_T?_CIV4BuildingInfos.xml'))):
        bt = re.search(r'Horizons_([A-Z]{2})_', f).group(1)
        for t, d in infos(f, 'BuildingInfo').items(): b7[t] = (bt, d)
    civ = collections.OrderedDict(); opts = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(HZ, 'Horizons_T?_CIV4CivicInfos.xml'))): civ.update(infos(f, 'CivicInfo'))
    for f in sorted(glob.glob(os.path.join(HZ, 'Horizons_T?_CIV4CivicOptionInfos.xml'))): opts.update(infos(f, 'CivicOptionInfo'))
    bon = infos(os.path.join(HZ, 'Horizons_TR_CIV4BonusInfos.xml'), 'BonusInfo')
    trig = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(HZ, 'Horizons_Z[ABC]_CIV4EventTriggerInfos.xml'))): trig.update(infos(f, 'EventTriggerInfo'))   # round 8's stories are ZD-ZG
    rh = tsv(os.path.join(R7D, 'rehome_accepted.tsv'))
    merges = {}
    for f, node in (('zDepend_Horizons_TX_CIV4BuildingInfos.xml', 'BuildingInfo'), ('zDepend_Horizons_TX_CIV4UnitInfos.xml', 'UnitInfo'), ('zDepend_Horizons_TX_CIV4BonusInfos.xml', 'BonusInfo')):
        merges.update(infos(os.path.join(HZ, f), node))
    own_pre = {}
    for f in glob.glob(os.path.join(HZ, 'Horizons_*_CIV4BuildingInfos.xml')) + glob.glob(os.path.join(HZ, 'Horizons_*_CIV4UnitInfos.xml')):
        for t, d in list(infos(f, 'BuildingInfo').items()) + list(infos(f, 'UnitInfo').items()): own_pre[t] = _val(d['PrereqTech']) if 'PrereqTech' in d else None

    # ---------------------------------------------------------------- threads
    cmp('threads: order', [t['id'] for t in T7['threads']], TH)
    for th in T7['threads']:
        ts = sorted((t for t in plan if plan[t]['thread'] == th['id']), key=lambda t: (int(plan[t]['x_new']), int(plan[t]['y'])))
        cmp('threads: technologies in tree order: ' + th['id'], th['techs'], ts)
        mine = [t for t, (bt, d) in b7.items() if bt == th['id']]
        ww = [t for t in mine if 'iMaxGlobalInstances' in b7[t][1] and int(_val(b7[t][1]['iMaxGlobalInstances'])) > 0]
        nw = [t for t in mine if t not in ww and 'iMaxPlayerInstances' in b7[t][1] and int(_val(b7[t][1]['iMaxPlayerInstances'])) > 0]
        cmp('threads: World Wonders: ' + th['id'], th['nWW'], len(ww))
        cmp('threads: buildings: ' + th['id'], th['nB'], len(mine) - len(ww) - len(nw))
        cmp('threads: capstone: ' + th['id'], [th['cap']], nw)
        row = [r for r in thread_rows if r['batch'] == th['id']][0]
        cmp('threads: scope: ' + th['id'], th['scope'], row['scope'])
        cmp('threads: name: ' + th['id'], th['n'].lower(), row['thread'].lower())

    # round 8: a round-7 re-home whose merge entry now names a round-8 technology was replaced by round 8 (Svalbard)
    sup = [r['type'] for r in rh if r['kind'] in ('building', 'unit') and '_HZ_' not in r['type'] and r['type'] in merges
           and _val(merges[r['type']].get('PrereqTech')) in alltechs and _val(merges[r['type']].get('PrereqTech')) not in techs]
    # ---------------------------------------------------------------- technologies
    for t, d in techs.items():
        p = PAGE_T.get(t)
        if not p: problems.append('technologies: %s has no card' % t); continue
        g = lambda k: int(_val(d[k])) if k in d else 0
        cmp('technologies: name: ' + t, p['n'], TXT[_val(d['Description'])])
        cmp('technologies: era: ' + t, p['era'], ERAS.index(_val(d['Era'])))
        cmp('technologies: column: ' + t, p['col'], g('iGridX'))
        cmp('technologies: row: ' + t, p['row'], g('iGridY'))
        cmp('technologies: cost: ' + t, p['cost'], g('iCost'))
        cmp('technologies: thread: ' + t, p['th'], plan[t]['thread'])
        cmp('technologies: needs one of: ' + t, [x['id'] for x in p['or']], lst(d, 'OrPreReqs'))
        cmp('technologies: needs all of: ' + t, [x['id'] for x in p['and']], lst(d, 'AndPreReqs'))
        cmp('technologies: prerequisite names: ' + t, [x['n'] for x in p['or'] + p['and']], [tname(x) for x in lst(d, 'OrPreReqs') + lst(d, 'AndPreReqs')])
        cmp('technologies: required by: ' + t, sorted(x['id'] for x in p['by']), sorted(by[t]))
        cmp('technologies: required-by names: ' + t, sorted(x['n'] for x in p['by']), sorted(tname(x) for x in by[t]))
        cmp('technologies: quotation: ' + t, plain(p['quote']), txtplain(TXT[_val(d['Quote'])]))
        cmp('technologies: strategy: ' + t, plain(p['strat']), txtplain(TXT[_val(d['Strategy'])]))
        effs = [(k, g(k)) for k in EFF if g(k)]
        cmp('technologies: effects: ' + t, len(p['eff']), len(effs) + (1 if g('bGoodyTech') else 0))
        for k, v in effs:
            cmp('technologies: effect %s: %s' % (k, t), any(EFF[k] in x and format(abs(v), ',') in x for x in p['eff']), True)
        cmp('technologies: goody hut: ' + t, any('goody hut' in x for x in p['eff']), bool(g('bGoodyTech')))
        icon = os.path.splitext(os.path.basename(_val(d['Button']).replace('\\', '/')))[0]
        cmp('technologies: emblem: ' + t, IMG['icons'][p['ic']] if 0 <= p['ic'] < len(IMG['icons']) else None, icon)
        cmp('technologies: emblem in the art manifest: ' + t, ICON_OF.get(t), icon)
        cmp('technologies: unlocks: ' + t, sorted(p['b']), sorted(x for x, (bt, bd) in b7.items() if _val(bd.get('PrereqTech')) == t and bt != 'TR'))
        cmp('technologies: civics: ' + t, sorted(p['civ']), sorted(c for c, cd in civ.items() if _val(cd['TechPrereq']) == t))
        cmp('technologies: resources: ' + t, sorted(r['id'] for r in p['res']), sorted(set(b for b, bd in bon.items() if t in (_val(bd['TechReveal']), _val(bd['TechCityTrade'])))))
        cmp('technologies: stories: ' + t, sorted(p['st']), sorted(x for x, td in trig.items() if t in lst(td, 'AndPreReqs')))
        cmp('technologies: re-homes: ' + t, sorted(set(m['id'] for m in p['moved'])), sorted(set(r['type'] for r in rh if r['new_tech'] == t and r['type'] not in sup)))
    # round 8 wove more technologies into the same tree: round 7's own count is that of its archived core patch
    cp7 = json.load(io.open(os.path.join(DEV, 'tools', 'tech_units', 'r7', 'core_patch_techs.json'), encoding='utf-8'))
    cmp('weave: older technologies with a new prerequisite', T7['weave']['changed'], sum(1 for v in cp7['techs'].values() if 'or' in v or 'and' in v))
    cmp('weave: technologies', T7['weave']['n'], len(techs))

    # ---------------------------------------------------------------- re-homes against the installed entries
    rh = [r for r in rh if r['type'] not in sup]
    for r in rh:
        T, k, new, old = r['type'], r['kind'], r['new_tech'], r['old_tech']
        if k in ('building', 'unit'):
            got = own_pre.get(T) if '_HZ_' in T else (_val(merges[T]['PrereqTech']) if T in merges and 'PrereqTech' in merges[T] else None)
            cmp('re-homes: installed technology: ' + T, got, new)
        else:
            tag = 'TechReveal' if k == 'bonus-reveal' else 'TechCityTrade'
            cmp('re-homes: installed %s: %s' % (tag, T), _val(merges[T][tag]) if T in merges and tag in merges[T] else None, new)
        m = [x for x in PAGE_T[new]['moved'] if x['id'] == T]
        cmp('re-homes: listed under its technology: ' + T, len(m), 1)
        if m and k in ('building', 'unit'): cmp('re-homes: old technology named: ' + T, m[0]['old'], tname(old))
        if m and k.startswith('bonus'): cmp('re-homes: old technology named: %s %s' % (T, k), tname(old) in m[0]['old'], True)
    cmp('re-homes: rows', T7['weave']['rehomes'], len(rh))

    # ---------------------------------------------------------------- civics
    NOT_EFF = {'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'CivicOptionType', 'TechPrereq', 'Flavors', 'WeLoveTheKing',
               'iAIWeight', 'Upkeep', 'iAnarchyLength', 'iRevIdxLocal', 'iRevIdxNational', 'iRevIdxSwitchTo', 'iRevDemocracyLevel',
               'iRevLaborFreedom', 'iRevReligiousFreedom', 'iRevEnvironmentalProtection', 'bCanDoElection', 'bCommunism'}
    cmp('civics: count', len(T7['civics']), len(civ))
    cmp('civics: new categories', sorted(c['id'] for c in T7['cats'] if c['new']), sorted(opts))
    for c, d in civ.items():
        p = PAGE_C.get(c)
        if not p: problems.append('civics: %s has no card' % c); continue
        cmp('civics: name: ' + c, p['n'], TXT[_val(d['Description'])])
        cmp('civics: category: ' + c, p['cat'], _val(d['CivicOptionType']))
        tech = _val(d['TechPrereq']) if 'TechPrereq' in d else 'NONE'
        cmp('civics: technology: ' + c, p['tech'], None if tech in ('', 'NONE') else tech)
        if p['tech']: cmp('civics: technology name: ' + c, p['techN'], tname(tech))
        cmp('civics: upkeep: ' + c, p['up'] is not None, 'Upkeep' in d)
        cmp('civics: anarchy: ' + c, p['anarchy'], int(_val(d['iAnarchyLength'])) if 'iAnarchyLength' in d else 0)
        cmp('civics: default of its category: ' + c, p['def'], tech in ('', 'NONE'))
        cmp('civics: listed in its category: ' + c, c in [x for k in T7['cats'] if k['id'] == p['cat'] for x in k['civics']], True)
        cmp('civics: icon: ' + c, IMG['icons'][p['ic']] if 0 <= p['ic'] < len(IMG['icons']) else None, ICON_OF.get(c))
        effs = ' | '.join(p['eff'])
        for k, e in d.items():
            if k in NOT_EFF: continue
            vals = []
            if len(e) == 0:
                if k.startswith('b'): continue
                vals = [int(_val(e))]
            else:
                for x in e.iter():
                    if len(x) == 0 and re.match(r'^-?\d+$', _val(x)) and _strip(x.tag) not in ('bValid', 'bHurry'): vals.append(int(_val(x)))
            for v in vals:
                if v == 0: continue
                cmp('civics: %s %d in the effect lines: %s' % (k, v, c), format(abs(v), ',') in effs, True)
        if tech in ('', 'NONE'): cmp('civics: the default has no effect: ' + c, p['eff'], [])

    # ---------------------------------------------------------------- map resources
    imp = infos(os.path.join(HZ, 'Horizons_TR_CIV4ImprovementInfos.xml'), 'ImprovementInfo')
    glyph_sheet = [s for s in IMG['sheets'].values() if s['kind'] == 'glyph']
    cmp('resources: count', len(T7['res']), len(bon))
    for b, d in bon.items():
        p = PAGE_R.get(b)
        if not p: problems.append('resources: %s has no card' % b); continue
        g = lambda k: int(_val(d[k])) if k in d else 0
        cmp('resources: name: ' + b, p['n'], TXT[_val(d['Description'])])
        cmp('resources: seen with: ' + b, (p['reveal'], p['revealN']), (_val(d['TechReveal']), tname(_val(d['TechReveal']))))
        cmp('resources: traded with: ' + b, (p['trade'], p['tradeN']), (_val(d['TechCityTrade']), tname(_val(d['TechCityTrade']))))
        cmp('resources: plot yield: ' + b, p['y'], [int(_val(x)) for x in d['YieldChanges']][:3] if 'YieldChanges' in d else [0, 0, 0])
        cmp('resources: health: ' + b, p['health'], g('iHealth'))
        cmp('resources: happiness: ' + b, p['happy'], g('iHappiness'))
        cmp('resources: sea: ' + b, p['sea'], _val(d['BonusClassType']) == 'BONUSCLASS_SEAFOOD')
        cmp('resources: its buildings: ' + b, sorted(p['b']), sorted(t for t, (bt, bd) in b7.items() if bt == 'TR' and _val(bd.get('RawVicinityBonus')) == b))
        w = []
        for it, idd in imp.items():
            for s in idd['BonusTypeStructs']:
                x = _kids(s)
                if _val(x['BonusType']) == b: w.append((it, ([int(_val(y)) for y in x['YieldChanges']] + [0, 0, 0])[:3] if 'YieldChanges' in x else [0, 0, 0]))
        cmp('resources: improvements that work it: ' + b, sorted((x['id'], x['y']) for x in p['works']), sorted(w))
        cmp('resources: map symbol: ' + b, bool(glyph_sheet) and p['gl'] in glyph_sheet[0]['ids'] and os.path.exists(os.path.join(DEV, 'art', 'prod', 'glyph', p['gl'] + '.png')), True)
        cmp('resources: icon: ' + b, IMG['icons'][p['ic']] if 0 <= p['ic'] < len(IMG['icons']) else None, ICON_OF.get(b))

    # ---------------------------------------------------------------- stories
    cmp('stories: count', sum(len(s['ids']) for s in T7['stories']), len(trig))
    for t, d in trig.items():
        e = EVX.get(t)
        if not e: problems.append('stories: %s has no card' % t); continue
        cmp('stories: kind: ' + t, (e['kind'], e['r']), ('tale', 7))
        hz = [x for x in lst(d, 'AndPreReqs') if x.startswith('TECH_HZ_')]
        cmp('stories: technology: ' + t, [e['pace']['tech']], hz)
        cmp('stories: thread: ' + t, e['pace']['thread'], plan[hz[0]]['thread'] if hz else None)
        cmp('stories: choices: ' + t, len(e['choices']), len(lst(d, 'Events')))
        cmp('stories: era: ' + t, e['era'], ERAS.index(_val(techs[hz[0]]['Era'])) if hz else None)
        art = os.path.splitext(os.path.basename(_val(d['EventArt']).replace('\\', '/')))[0] if 'EventArt' in d else None
        cmp('stories: picture: ' + t, e['art'], art if art and os.path.exists(os.path.join(DEV, 'art', 'prod', 'event', art + '.png')) else None)
        cmp('stories: minimum city size stated: ' + t, any(('%d or more' % int(_val(d['iMinPopulation']))) in c for c in e['cond']), True)

    # ---------------------------------------------------------------- the game's help text of technologies and civics
    # help_dump_techs_civics.tsv (written by the game run): every round-7 technology and civic has a row; the page shows
    # the row (same lines, same link names); and the numbers of the XML and the civics a technology enables are in it
    dump = {}
    # round 8: help_dump_more.tsv (catalog\dump_r8.py) replaces round 7's file once it exists; only round 7's rows count here
    p_tc = os.path.join(HERE, 'help_dump_more.tsv')
    if not os.path.exists(p_tc): p_tc = os.path.join(HERE, 'help_dump_techs_civics.tsv')
    if not os.path.exists(p_tc): problems.append('help text: %s is missing' % p_tc)
    else:
        for line in io.open(p_tc, encoding='utf-8'):
            f = line.rstrip('\r\n').split('\t')
            if len(f) >= 3 and f[0] in ('tech', 'civic') and (f[1] in techs or f[1] in civ): dump[f[1]] = (f[0], '\t'.join(f[3:]) if len(f) > 3 else '')
    cmp('help text: rows for technologies and civics', sorted(dump), sorted(list(techs) + list(civ)))
    def dlines(s): return [x for x in s.split('\\n') if x.strip()]
    def links(s): return re.findall(r"<link=[^>]*>([^<]*)</link>", s)
    for T_, (kind, s) in dump.items():
        p = PAGE_T.get(T_) if kind == 'tech' else PAGE_C.get(T_)
        if not p: continue
        pg = p.get('game')
        cmp('help text: shown on the page: ' + T_, pg is not None, True)
        pl = plain(pg)
        cmp('help text: lines on the page: ' + T_, (pg or '').count('<li'), len(dlines(s)))
        for n in links(s): cmp('help text: link name on the page: %s %s' % (T_, n), n in pl, True)
        if kind == 'civic':
            d = civ[T_]
            for k, e in d.items():
                # CivicAttitudeChanges: CvGameTextMgr::parseCivicInfo (Civilopedia text) lists the attitudes OTHER civics
                # hold towards this one, so a civic's own values appear in the help text of the civics it names, not its own
                if k in NOT_EFF or k.startswith('iRev') or k in ('PropertyManipulators', 'CivicAttitudeChanges'): continue
                vals = [int(_val(e))] if len(e) == 0 and not k.startswith('b') else [int(_val(x)) for x in e.iter() if len(x) == 0 and re.match(r'^-?\d+$', _val(x)) and _strip(x.tag) not in ('bValid', 'bHurry')]
                for v in vals:
                    if v: cmp('help text: XML %s %d in the game text: %s' % (k, v, T_), str(abs(v)) in s, True)
        else:
            d = techs[T_]
            for k in EFF:
                if k in d and int(_val(d[k])): cmp('help text: XML %s in the game text: %s' % (k, T_), str(abs(int(_val(d[k])))) in s, True)
            for c, cd in civ.items():
                if _val(cd['TechPrereq']) == T_: cmp('help text: names the civic it enables: %s %s' % (T_, c), TXT[_val(cd['Description'])] in s, True)

    # ---------------------------------------------------------------- the round-7 buildings: every one has its card, in its collection
    for t, (bt, d) in b7.items():
        cmp('buildings: card in its collection: ' + t, (BIX[t]['coll'], BIX[t]['r']) if t in BIX else None, ('reswork' if bt == 'TR' else 'thread', 7))

    print('\nROUND 7 ("Tapestry")')
    print('  facts compared, by kind:', dict(sorted(checked.items())))
    print('  facts compared in all:', sum(checked.values()))
    print('  DISAGREEMENTS:', len(problems))
    for x in problems[:200]: print('    ' + x)
    return len(problems)


if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit('usage: python crosscheck_r7.py <mod root>')
    sys.exit(1 if run(sys.argv[1]) else 0)
