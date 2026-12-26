# -*- coding: utf-8 -*-
# Round 9 "Firmament" for the Horizons catalogue: read by build_data.py (which passes its globals as G), as rounds 7 and 8.
#   build(G)          after every shared list is read: data['firmament'] - the batches with their names and themes, the
#                     counts, the charters and their lines, the map resources of open space with their signs, improvements,
#                     builds and workers, the trade goods of BI (their cards are in data['bonuses']), the Lodes survey (BA),
#                     the parity table, the megacity test, the real game pictures and the status line.
#   ingame_sheets(G)  the two sheets of real game pictures (img/ig/1.webp: five frames; img/ig/2.webp: the 14 resource models)
# The round's buildings are cards of the shared Buildings view (data['buildings'], round 9, collections firmament, charter,
# lodework, fwonder), its trade goods cards of the Trade goods view, its guide pages (batch BK) pages of the Guide view.
# Every fact is read from the files of the round (final\ over the installed files with --r9-final) and from the game's help
# text (help_dump.tsv, merged by merge_dump_r9.py). Like build_data.py it stops on anything it does not know.
import os, re, io, ast, glob, collections
import xml.etree.ElementTree as ET

FINDINGS = []
THEME_BATCHES = ('BS', 'BL', 'BM', 'BI', 'BE', 'BH', 'BC', 'BG', 'BZ', 'BR', 'BX', 'BY', 'BQ')
CHARTERS = ('ACADEMY', 'SHIPYARD', 'GRANARY', 'FREE_PORT', 'RETREAT', 'BASTION', 'FOUNDRY', 'FORUM')
# the bench's real game pictures (bench\FIRMAMENT_TESTS.md, "The five for the player", and the 14 model frames; the three
# bodies moved after the first run were taken again in r9_pictures3)
BENCH = ('bench', 'out')
FIVE = [('city_screen_buildings_mapbonuses', 'A habitat\'s city screen: the new icons in the build list and the signs of the space resources in its resource list'),
        ('survey_popup_b', 'The Lodes survey asks a human player in a running game'),
        ('model_lagrange_point_close', 'A Lagrange Point on the map, bare and worked by a Lagrange Depot'),
        ('splash_glasers_powersat_0s', 'The painting shown when Glaser\'s Powersat is completed'),
        ('pedia_concept_hz_firmament_overview', 'The round\'s guide in the Civilopedia')]
MOVED = ('centaur_planetoid', 'jupiter_family_comet', 'scattered_disc_object')
MODEL_CROP = (440, 0, 1600, 580)    # the bare body (left) and the body worked by its improvement (right) of a 1600 x 900 frame


def _die(msg): raise SystemExit('round 9: ' + msg)
def _strip(t): return t.split('}')[-1]
def _kids(e): return [(_strip(c.tag), c) for c in e]
def _val(e): return (e.text or '').strip() if e is not None else ''


def _entries(path, node):
    out = []
    for e in ET.parse(path).getroot().iter():
        if _strip(e.tag) != node: continue
        d = collections.OrderedDict(_kids(e))
        out.append((_val(d['Type']), d))
    return out


def _file(G, b, kind):
    fs = [f for f in G['hz_glob']('Horizons_%s_CIV4%s.xml' % (b, kind))]
    if len(fs) != 1: _die('batch %s has %d files of kind %s' % (b, len(fs), kind))
    G['files_read'].add(fs[0])
    return fs[0]


def _batches(G):
    """The 13 batches with their names and themes, from section 3 of the round's guide."""
    guide = io.open(os.path.join(G['DEV'], 'content', 'ROUND9_GUIDE.md'), encoding='utf-8').read()
    sec3 = guide.split('## 3. Batches', 1)[1].split('\n## ', 1)[0]
    info = {}
    for line in sec3.splitlines():
        m = re.match(r'^\|\s*([A-Z]{2})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|$', line)
        if m: info[m.group(1)] = (m.group(2), m.group(3))
    miss = [b for b in THEME_BATCHES if b not in info]
    if miss: _die('ROUND9_GUIDE.md section 3 has no row for %s' % miss)
    return [{'k': b, 'n': info[b][0], 'theme': info[b][1]} for b in THEME_BATCHES]


def _parity(G, counts):
    """Section 4 of tools_wip\\slots_check_r9.py, as it was run on the reviewed staging before any install (parity_r9.txt;
    a run with round 9 in the game would count its buildings twice: the "live" side reads the installed game)."""
    rep = io.open(os.path.join(G['HERE'], 'parity_r9.txt'), encoding='utf-8').read().replace('\r\n', '\n')
    s3 = rep.split('## 3.', 1)[1].split('\n## ', 1)[0]
    sc = {m.group(1): [int(m.group(i)) for i in (2, 3, 4, 5)] for m in re.finditer(r'^\| (Nanotech|Transhuman|Stellar|all) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$', s3, re.M)}
    mine = {e: [c['B'], c['NW'], c['WW'], c['all']] for e, c in counts['era'].items()}
    mine['all'] = [counts['all'][k] for k in ('B', 'NW', 'WW', 'all')]
    if sc != mine: _die('parity_r9.txt counts other buildings than the files (section 3 %s, files %s): run tools_wip\\slots_check_r9.py on the staging again' % (sc, mine))
    s4 = rep.split('## 4.', 1)[1].split('\n## ', 1)[0]
    P = {'rows': [], 'wonders': [], 'none': []}
    for line in s4.splitlines():
        m = re.match(r'^\|\s*(Nanotech|Transhuman|Stellar|all three)\s*\|(.*)\|$', line)
        if m:
            row = {'era': m.group(1), 'c': []}
            for c in [c.strip() for c in m.group(2).split('|')]:
                x = re.match(r'^(\d+) / \+(\d+) / (\d+)$', c) or _die('parity_r9.txt: cell %r' % c)
                row['c'].append([int(x.group(1)), int(x.group(2)), int(x.group(3))])
            P['rows'].append(row)
        m = re.match(r'^\* (.*?): NW (\d+) -> (\d+), WW (\d+) -> (\d+)$', line)
        if m: P['wonders'].append({'city': m.group(1), 'nw': [int(m.group(2)), int(m.group(3))], 'ww': [int(m.group(4)), int(m.group(5))]})
        m = re.match(r'^Staged buildings that NO orbital city can build.*?: (\d+)(?: - (.*))?$', line)
        if m: P['none'] = [x.strip() for x in (m.group(2) or '').split(',') if x.strip()] if int(m.group(1)) else []
    if len(P['rows']) != 4 or len(P['wonders']) != 3: _die('parity_r9.txt section 4 has another shape')
    hdr = [c.strip() for c in re.search(r'^\| era \|(.*)\|$', s4, re.M).group(1).split('|')]
    P['cols'] = [re.sub(r':\s*live / \+r9 / after$', '', h) for h in hdr]
    return P


def _tested(G):
    """The megacity before / after round 9 (bench\\r9tools\\runs\\mega_report.md, bench stage 2): the first table (a
    cislunar city of 340 citizens with every live building) and the growth line of round 3's setup."""
    p = os.path.join(G['DEV'], 'bench', 'r9tools', 'runs', 'mega_report.md')
    rows = {}; tables = []; cur = None
    for line in io.open(p, encoding='utf-8'):
        line = line.rstrip('\n')
        if line.startswith('|---'): continue
        if line.startswith('| '):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if cur is None: cur = {'head': cells, 'rows': []}; tables.append(cur)
            else: cur['rows'].append(cells)
        else: cur = None
    t = tables[0]
    if not t['head'][0].startswith('cislunar, 340 citizens'): _die('mega_report.md: the first table is not the cislunar city of 340')
    for r in t['rows']: rows[r[0]] = r
    want = ('research', 'gold', 'production', 'culture', 'espionage', 'happiness', 'health', 'food', 'buildings')
    out = {'city': t['head'][0], 'rows': []}
    for k in want:
        r = rows.get(k) or _die('mega_report.md has no row %s' % k)
        out['rows'].append({'k': k, 'before': int(r[1]), 'after': int(r[2])})
    stage = [x for x in tables if x['head'][0] == 'stage' and any('with the capstone' in r[0] for r in x['rows'])]
    cap = [r for r in stage[0]['rows'] if r[0] == 'with the capstone'][0] if stage else _die('mega_report.md: no stage table')
    m = re.match(r'^(\d+) -> (\d+)', cap[3]) or _die('mega_report.md: food ceiling %r' % cap[3])
    out['ceiling'] = [int(m.group(1)), int(m.group(2))]
    grow = [x for x in tables if x['head'][0] == 'stage' and any('round 3' in r[0] for r in x['rows'])]
    g = []
    for r in (grow[0]['rows'] if grow else []):
        m1 = re.match(r'^(\d+) -> (\d+)', r[3]); m2 = re.match(r'^(\d+) -> (\d+|>= ?\d+)', r[4])
        if m1 and m2: g.append({'stage': re.sub(r'\s*\[.*\]$', '', r[0]), 'food': [int(m1.group(1)), int(m1.group(2))], 'happy': [m2.group(1), m2.group(2)], 'binds': r[5]})
    out['growth'] = g
    return out


def ingame_sheets(G):
    """Two sheets: five real game frames (1600 x 900, whole, 800 x 450 cells) and the 14 resource models (the left
    two thirds of the close frame: the bare body and its worked plot)."""
    dev = G['DEV']; out = collections.OrderedDict()
    src = {}
    for a, cap in FIVE:
        p = G['bench_out']('r9_pictures2', 'shots', a + '.png')
        if not os.path.exists(p): _die('the game picture %s is missing' % p)
        src['r9_' + a] = p
    out['ig1'] = {'file': 'img/ig/1.webp', 'cell': [800, 450], 'cols': 1, 'ids': list(src), 'kind': 'ingame', 'q': 80, 'src': src, 'crop': [0, 0, 1600, 900]}
    src2 = {}
    for x in G['firmament']['res']:
        nm = x['id'][len('BONUS_HZ_'):].lower()
        p = G['bench_out']('r9_pictures3' if nm in MOVED else 'r9_pictures2', 'shots', 'model_%s_close.png' % nm)
        if not os.path.exists(p): _die('the model picture %s is missing' % p)
        src2['r9_model_' + nm] = p
        x['shot'] = 'r9_model_' + nm
    out['ig2'] = {'file': 'img/ig/2.webp', 'cell': [464, 232], 'cols': 4, 'ids': list(src2), 'kind': 'ingame', 'q': 78, 'src': src2, 'crop': list(MODEL_CROP)}
    G['firmament']['shots'] = [{'id': 'r9_' + a, 'cap': cap} for a, cap in FIVE]
    return out


def build(G):
    TXT, name, inline, rich = G['TXT'], G['name'], G['inline'], G['rich']
    ERAS, TECHS, BIX = G['ERAS'], G['TECHS'], G['BIX']
    game_html, ic, art_id = G['game_html'], G['ic'], G['art_id']
    era_ix = lambda t: ERAS.index(TECHS[t]['era'])
    b9 = [b for b in G['buildings'] if b['r'] == 9]
    # ---- the buildings' own facts that the cards do not carry: kind of orbital city, one-time population gate, charter
    raw = collections.OrderedDict()
    for b in THEME_BATCHES:
        for T, d in _entries(_file(G, b, 'BuildingInfos'), 'BuildingInfo'): raw[T] = (b, d)
    if set(raw) != set(x['id'] for x in b9): _die('the round-9 buildings of the shared reader and of the files differ')
    LOC = {('MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM'): 'both', ('MAPCATEGORY_CISLUNAR',): 'cis', ('MAPCATEGORY_SOLAR_SYSTEM',): 'deep'}
    extra = {}
    for T, (bt, d) in raw.items():
        cats = tuple(sorted(_val(c) for c in d['MapCategoryTypes']))
        loc = LOC.get(cats) or _die('%s: map categories %s' % (T, cats))
        gate = None
        if 'ConstructCondition' in d:
            g = [c for c in d['ConstructCondition'].iter() if _strip(c.tag) == 'Constant']
            gate = int(_val(g[0]))
        incity = [_val(c) for c in d['PrereqInCityBuildings']] if 'PrereqInCityBuildings' in d else []
        extra[T] = {'loc': loc, 'gate': gate, 'incity': incity}
    # ---- charters: each with the chain of four steps that need it (each step needs the one before it)
    charters = []
    for k in CHARTERS:
        cid = 'BUILDING_HZ_CHARTER_' + k
        if cid not in raw or raw[cid][0] != 'BG': _die('the charter %s is not in BG' % cid)
        line = [cid]
        while True:
            nxt = [T for T, (bt, d) in raw.items() if bt == 'BG' and line[-1] in extra[T]['incity'] and T not in line
                   and set(x for x in extra[T]['incity'] if x in raw) <= set(line)]
            if not nxt: break
            if len(nxt) > 1: _die('%s leads to several steps %s' % (line[-1], nxt))
            line.append(nxt[0])
        if len(line) != 5: _die('the %s line has %d steps, not 4' % (k, len(line) - 1))
        charters.append({'k': k, 'id': cid, 'line': line})
    rest = [T for T, (bt, d) in raw.items() if bt == 'BG' and not any(T in c['line'] for c in charters)]
    if rest: _die('BG buildings outside the charter lines: %s' % rest)
    # ---- the map resources of open space (BR): resources, improvements, builds, the three workers
    users = collections.defaultdict(list)
    for T, (bt, d) in raw.items():
        if 'RawVicinityBonus' in d: users[_val(d['RawVicinityBonus'])].append(T)
    bon = _entries(_file(G, 'BR', 'BonusInfos'), 'BonusInfo')
    imp = _entries(_file(G, 'BR', 'ImprovementInfos'), 'ImprovementInfo')
    bld = _entries(_file(G, 'BR', 'BuildInfos'), 'BuildInfo')
    zf = [f for f in G['hz_glob']('zDepend_Horizons_BR_CIV4UnitInfos.xml')]
    if len(zf) != 1: _die('no merge file of BR for the workers')
    G['files_read'].add(zf[0])
    by = collections.defaultdict(list)
    for T, d in _entries(zf[0], 'UnitInfo'):
        if set(d) - {'Type', 'Builds', 'FormationType'}: _die('unhandled tags in the merge entry %s' % T)
        for c in d['Builds']: by[_val(c)].append(name(T))
    build_of = {}
    for T, d in bld:
        build_of[_val(d['ImprovementType'])] = {'id': T, 'tech': name(_val(d['PrereqTech'])), 'work': int(_val(d['iTime'])), 'by': by.get(T) or _die('no worker builds %s' % T)}
    imp_of = collections.defaultdict(list); impr = []
    IMP_KNOWN = set('Type Description Civilopedia ArtDefineTag bExtraterresial YieldChanges PrereqTech iAdvancedStartCost iPillageGold BonusTypeStructs TechYieldChanges'.split())
    for T, d in imp:
        if set(d) - IMP_KNOWN: _die('unhandled improvement tags %s in %s' % (sorted(set(d) - IMP_KNOWN), T))
        ty = []
        for c in d.get('TechYieldChanges', []):
            x = dict(_kids(c)); ty.append({'tech': name(_val(x['PrereqTech'])), 'y': [int(_val(v)) for v in x['TechYields']]})
        works = []
        for c in d['BonusTypeStructs']:
            x = dict(_kids(c)); bt = _val(x['BonusType'])
            works.append({'id': bt, 'trade': _val(x.get('bBonusTrade')) == '1'}); imp_of[bt].append(T)
        G['help_expected'].append(T)
        g = game_html(T)
        if g: G['dump_used'].add(T)
        impr.append({'id': T, 'n': name(T), 'ic': ic(art_id(T)), 'tech': name(_val(d['PrereqTech'])), 'era': era_ix(_val(d['PrereqTech'])),
                     'y': [int(_val(v)) for v in d['YieldChanges']], 'techy': ty, 'works': works,
                     'build': build_of.get(T) or _die('no build places %s' % T), 'pillage': int(_val(d['iPillageGold'])) if 'iPillageGold' in d else 0,
                     'pedia': rich(TXT[_val(d['Civilopedia'])]), 'game': g})
    BON_KNOWN = set('Type Description Civilopedia BonusClassType ArtDefineTag TechReveal TechCityTrade YieldChanges MapCategoryTypes iPlacementOrder '
                    'iConstAppearance Rands iTilesPer iUniqueRange bFlatlands TerrainBooleans iHealth iHappiness FeatureBooleans FeatureTerrainBooleans'.split())
    res = []
    for T, d in bon:
        if set(d) - BON_KNOWN: _die('unhandled resource tags %s in %s' % (sorted(set(d) - BON_KNOWN), T))
        terr = [name(_val(dict(_kids(c))['TerrainType'])) for c in d['TerrainBooleans'] if _val(dict(_kids(c))['bTerrain']) == '1']
        feat = [name(_val(dict(_kids(c))['FeatureType'])) for c in d.get('FeatureBooleans', []) if _val(dict(_kids(c)).get('bFeature')) == '1']
        rv, tr = _val(d['TechReveal']), _val(d['TechCityTrade'])
        gl = 'hz_glyph_' + T[len('BONUS_HZ_'):].lower()
        G['help_expected'].append(T)
        g = game_html(T)
        if g: G['dump_used'].add(T)
        if not users.get(T): _die('no building of the round needs %s' % T)
        res.append({'id': T, 'n': name(T), 'ic': ic(art_id(T)), 'gl': gl if os.path.exists(os.path.join(G['PROD'], 'glyph', gl + '.png')) else None,
                    'terr': terr, 'feat': feat, 'cats': [name(_val(c)) for c in d['MapCategoryTypes']],
                    'reveal': name(rv), 'trade': name(tr), 'era': era_ix(rv), 'y': [int(_val(v)) for v in d['YieldChanges']],
                    'health': int(_val(d['iHealth'])) if 'iHealth' in d else 0, 'happy': int(_val(d['iHappiness'])) if 'iHappiness' in d else 0,
                    'impr': imp_of.get(T, []), 'users': users[T], 'pedia': rich(TXT[_val(d['Civilopedia'])]), 'game': g})
    for x in res:
        if not x['gl']: FINDINGS.append('no painted sign for %s' % x['id'])
    # ---- trade goods of BI (their cards: data['bonuses'], round 9) and the live resources BI's buildings make
    goods = [g['id'] for g in G['bonuses'] if g['r'] == 9]
    live = collections.OrderedDict()
    for T, (bt, d) in raw.items():
        if bt != 'BI' or 'ExtraFreeBonuses' not in d: continue
        for c in d['ExtraFreeBonuses']:
            x = _val(dict(_kids(c))['FreeBonus'])
            if x not in goods: live.setdefault(x, []).append(T)
    bi_live = [{'n': name(k), 'by': v} for k, v in live.items()]
    # ---- the Lodes survey (BA): its trigger, the two choices and the help lines; the list of HzFirmament.py
    G['files_read'].update(G['hz_glob']('Horizons_BA_CIV4Event*.xml'))
    trig = G['TRIG9']
    if [_val(dict(_kids(e))['Type']) for b, e in trig] != ['EVENTTRIGGER_HZ_LODES_SURVEY']: _die('batch BA has other triggers than the Lodes survey')
    td = dict(_kids(trig[0][1]))
    evs = [_val(c) for c in td['Events']]
    art = re.search(r'([a-z0-9_]+)\.dds$', _val(td['EventArt'])).group(1) if 'EventArt' in td else None
    if art and not os.path.exists(os.path.join(G['PROD'], 'event', art + '.png')): art = None
    def clean(k): return inline(TXT[k].replace('%d1 kinds', 'The missing kinds'))
    py = G['py_file'](os.path.join('Contrib', 'HzFirmament.py')) or _die('no HzFirmament.py')
    lits = {}
    for node in ast.parse(open(py, encoding='latin-1').read()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try: lits[node.targets[0].id] = ast.literal_eval(node.value)
            except ValueError: pass
    if sorted(lits.get('LODES', ())) != sorted(x['id'] for x in res): _die('HzFirmament.LODES is not the list of BR\'s resources')
    share = {(2, 3): 'two thirds', (1, 2): 'half', (1, 1): 'all'}.get(tuple(lits.get('SURVEY_SHARE', ()))) or _die('SURVEY_SHARE %r' % (lits.get('SURVEY_SHARE'),))
    survey = {'id': 'EVENTTRIGGER_HZ_LODES_SURVEY', 'art': art, 'q': inline(TXT['TXT_KEY_EVENTTRIGGER_HZ_LODES_SURVEY']), 'share': share,
              'c': [{'t': inline(TXT['TXT_KEY_EVENT_HZ_LODES_SURVEY_%d' % i]), 'h': clean('TXT_KEY_EVENT_HZ_LODES_SURVEY_%d_HELP' % i)} for i in (1, 2)],
              'none': inline(TXT['TXT_KEY_EVENT_HZ_LODES_SURVEY_1_HELP_NONE']), 'n': len(evs)}
    # ---- counts (by era and kind, by batch, by kind of orbital city)
    def cnt(lst):
        c = {'B': 0, 'NW': 0, 'WW': 0}
        for b in lst: c[b['cls']] += 1
        c['all'] = len(lst); return c
    eras = sorted(set(b['era'] for b in b9))
    counts = {'all': cnt(b9), 'era': collections.OrderedDict((G['ERA_NAME'][ERAS[e]], cnt([b for b in b9 if b['era'] == e])) for e in eras),
              'batch': {k: cnt([b for b in b9 if b['batch'] == k]) for k in THEME_BATCHES},
              'loc': dict(collections.Counter(extra[b['id']]['loc'] for b in b9))}
    bk = [p for p in G['pages'] if p['grp'] == 'BK']
    data = {
        'installed': G['R9_INSTALLED'], 'batches': _batches(G), 'counts': counts,
        'x': {T: {'loc': v['loc'], 'gate': v['gate']} for T, v in extra.items()},
        'charters': charters, 'res': res, 'impr': impr, 'goods': goods, 'biLive': bi_live,
        'workers': sorted(set(w for v in by.values() for w in v)), 'survey': survey,
        'parity': _parity(G, counts), 'tested': _tested(G), 'guide': bk[0]['id'] if bk else None,
    }
    G['firmament'] = data
    return data
