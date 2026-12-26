# Round 7 "Tapestry" for the Horizons catalogue: read by build_data.py (which passes its globals as G).
#   early(G)  right after the pack's texts are read: proves that the staged round-7 files are the installed ones, loads
#             the round's tables and renderers (tools\gen_ty.py, the generator of the in-game guide, which reads the
#             staged copies), reads the 141 installed technologies and adds them to G['TECHS'] and their names, and those
#             of the civics, to G['R7_NAMES'].
#   build(G)  after every shared list is read (buildings, events, pages): data['tapestry'] - the threads in the guide's
#             order, each technology in tree order with what it needs, what now needs it, its quotation, its emblem and
#             what it unlocks (the round's buildings and wonders and the existing things moved onto it), the civics by
#             category, the map resources and the stories; every fact checked against the installed XML.
# Like build_data.py it stops on anything it does not know.
import os, re, sys, glob, hashlib, collections
import xml.etree.ElementTree as ET

R7_BATCHES = None
FINDINGS = []   # things of the installed round that the page does not state but the coordinator should know (printed)
GT = None   # tools\gen_ty.py, imported once the staged files are proven to be the installed ones


def _die(msg): raise SystemExit('round 7: ' + msg)
def _strip(t): return t.split('}')[-1]
def _kids(e): return [(_strip(c.tag), c) for c in e]
def _val(e): return (e.text or '').strip()
def _sha(p):
    with open(p, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()


def _r8_patched_only(p, q, G):
    """Round 8 (batch DA) patches round 7's HzTapestry.py with fenced blocks "# horizons-crescendo begin ... end"
    (tools\\apply_core_patch_da.py, payload final\\patches\\DA). The installed copy counts as round 7's when it is final\\'s
    copy byte for byte and DA's own patch function, applied to the staged copy, gives exactly its bytes."""
    if os.path.basename(q) != 'HzTapestry.py': return False
    fin = os.path.join(G['DEV'], 'final', 'Assets', 'Python', 'Contrib', 'HzTapestry.py')
    if not os.path.exists(fin) or _sha(fin) != _sha(q): return False
    tools = os.path.join(G['DEV'], 'tools')
    if tools not in sys.path: sys.path.insert(0, tools)
    import apply_core_patch_da as PDA
    with open(q, 'rb') as f: live = f.read()
    with open(p, 'rb') as f: staged = f.read()
    patched = PDA.patch_text(PDA.TAPESTRY, staged, os.path.join(G['DEV'], 'final', 'patches', 'DA'))
    G['R7_PATCHED_BY_R8'] = live.count(b'# horizons-crescendo begin')
    # round 9 (batch BA) patches the same file after DA, with fenced blocks "# horizons-firmament begin ... end" (its own
    # patch function, staging\BA\_work\apply_core_patch_ba.py, payload final\patches\BA; integrate.py applies DA, then BA)
    if b'# horizons-firmament begin' in live:
        import importlib.util
        spec = importlib.util.spec_from_file_location('apply_core_patch_ba', os.path.join(G['DEV'], 'staging', 'BA', '_work', 'apply_core_patch_ba.py'))
        PBA = importlib.util.module_from_spec(spec); spec.loader.exec_module(PBA)
        patched = PBA.patch_text(PBA.TAPESTRY, patched, os.path.join(G['DEV'], 'final', 'patches', 'BA'))
    return G['R7_PATCHED_BY_R8'] > 0 and patched == live


def check_staged(G):
    """Every file a round-7 batch stages (module XML, game text, Python) must be byte-identical to the installed copy, and
    every installed module or text file of a round-7 batch must be staged: gen_ty.py reads the staged copies, the page
    describes the installed game."""
    A, ST = G['CHECK_A'], G['STAGING']   # round 9: final\ when the page is read from final\ (build_data.py --r9-final)
    places = (('Modules\\Horizons', os.path.join(A, 'Modules', 'Horizons')),
              ('XML\\GameText\\Modules\\Horizons', os.path.join(A, 'XML', 'GameText', 'Modules', 'Horizons')),
              ('Python', os.path.join(A, 'Python')))
    n = 0
    for b in sorted(G['ROUND7']):
        for sub, live in places:
            base = os.path.join(ST, b, sub)
            for p in glob.glob(os.path.join(base, '**', '*'), recursive=True):
                if os.path.isdir(p): continue
                rel = os.path.relpath(p, base); q = os.path.join(live, rel)
                if not os.path.exists(q): _die('the staged file %s\\%s\\%s is not installed' % (b, sub, rel))
                if _sha(p) != _sha(q) and not _r8_patched_only(p, q, G): _die('the staged file %s\\%s\\%s differs from the installed one' % (b, sub, rel))
                n += 1
    for live in (places[0][1], places[1][1]):
        for q in glob.glob(os.path.join(live, '*.xml')):
            m = re.match(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', os.path.basename(q))
            if m and m.group(1) in G['ROUND7']:
                sub = places[0][0] if live == places[0][1] else places[1][0]
                # the technologies are written by the weave tool straight into final\ and read here, not by gen_ty.py
                if os.path.basename(q) in NOT_STAGED: continue
                if not os.path.exists(os.path.join(ST, m.group(1), sub, os.path.basename(q))):
                    _die('the installed file %s has no staged copy' % os.path.basename(q))
    return n


NOT_STAGED = {'Horizons_TX_CIV4TechInfos.xml'}
def check_final(G):
    """final\\ is exactly what was installed: every round-7 module and text file must be byte-identical there."""
    n = 0
    for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
        for q in glob.glob(os.path.join(G['CHECK_A'], *sub, '*.xml')):
            m = re.match(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', os.path.basename(q))
            if not m or m.group(1) not in G['ROUND7']: continue
            p = os.path.join(G['DEV'], 'final', 'Assets', *sub, os.path.basename(q))
            if not os.path.exists(p) or _sha(p) != _sha(q): _die('%s is not the copy in final\\' % os.path.basename(q))
            n += 1
    return n
    return n


# ---------------------------------------------------------------- technologies
TECH_KNOWN = set('Type Description Civilopedia Strategy Advisor iCost Era iAsset bTrade bGoodyTech iGridX iGridY Flavors '
                 'OrPreReqs AndPreReqs Quote Sound SoundMP Button'.split())
TECH_EFFECT = {   # direct effects of a technology (CvTeam::processTech applies them to the whole team)
    'iHappiness': '%s happiness in every city',
    'iHealth': '%s health in every city',
    'iTradeRoutes': '%s trade route in every city',
    'iWorkerSpeedModifier': 'Workers work %s%% faster',
    'iFeatureProductionModifier': '%s%% production from clearing forests and jungles',
    'iGlobalTradeModifier': '%s%% yield of all trade routes',
    'iGlobalForeignTradeModifier': '%s%% yield of foreign trade routes',
}


def read_techs(G, mine=None):
    """The round-7 technologies of the pack's technology file. Since round 8 the file holds both rounds (the weave tool
    writes it): a technology that is not in round 7's plan (mine) is left to build_r8.py (G['R8_TECH_ENTRIES'])."""
    f = os.path.join(G['HZ'], 'Horizons_TX_CIV4TechInfos.xml')
    G['files_read'].add(f)
    out = collections.OrderedDict()
    G['R8_TECH_ENTRIES'] = collections.OrderedDict()
    for e in ET.parse(f).getroot().iter():
        if _strip(e.tag) != 'TechInfo': continue
        d = dict(_kids(e)); T = _val(d['Type'])
        if mine is not None and T not in mine:
            if T in G['R8_TECH_ENTRIES']: _die('%s is declared twice in the technology file' % T)
            G['R8_TECH_ENTRIES'][T] = e; continue
        extra = set(d) - TECH_KNOWN - set(TECH_EFFECT)
        if extra: _die('unhandled technology tags %s in %s' % (sorted(extra), T))
        if not T.startswith('TECH_HZ_'): _die('the technology %s of batch TX is not a technology of the pack' % T)
        g = lambda k: int(_val(d[k])) if k in d else 0
        eff = []
        for k, w in TECH_EFFECT.items():
            if g(k): eff.append(w % (('+' if g(k) > 0 else '−') + format(abs(g(k)), ',')))
        if g('bGoodyTech'): eff.append('Can be found in a goody hut')
        out[T] = {'d': d, 'desc': _val(d['Description']), 'era': _val(d['Era']), 'gx': g('iGridX'), 'gy': g('iGridY'),
                  'cost': g('iCost'), 'or': [_val(c) for c in d['OrPreReqs']] if 'OrPreReqs' in d else [],
                  'and': [_val(c) for c in d['AndPreReqs']] if 'AndPreReqs' in d else [], 'eff': eff}
    return out


def era_type(s):
    s = (s or '').strip().upper()
    return s if s.startswith('C2C_ERA_') else ('C2C_ERA_GALACTIC' if s == 'STELLAR' else 'C2C_ERA_' + s)


def read_plan_r8(G):
    """content\\r8\\TECH_PLAN_R8.tsv: every technology of the pack (rounds 7 and 8) as installed by the round-8 weave."""
    if 'R8PLAN' in G: return G['R8PLAN']
    import csv
    p = os.path.join(G['DEV'], 'content', 'r8', 'TECH_PLAN_R8.tsv')
    G['files_read_extra'] = G.get('files_read_extra', set()) | {p}
    with open(p, encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f, delimiter='\t') if r.get('type')]
    out = collections.OrderedDict()
    for r in rows:
        if r['type'] in out: _die('%s is twice in TECH_PLAN_R8.tsv' % r['type'])
        out[r['type']] = {k: (v or '').strip() for k, v in r.items() if k}
    G['R8PLAN'] = out
    return out


def r7_archive(G):
    """Round 7's own weave, from the archived round-7 tech unit (tools\\tech_units\\r7, every file checked against the
    hashes of its unit.json): the numbers the Tapestry tab states about round 7's weave stay round 7's after round 8."""
    import json
    d = os.path.join(G['DEV'], 'tools', 'tech_units', 'r7')
    unit = json.load(open(os.path.join(d, 'unit.json'), encoding='utf-8'))
    for fn, h in unit['files'].items():
        if _sha(os.path.join(d, fn)) != h: _die('the archived round-7 tech unit is damaged: %s' % fn)
    cp = json.load(open(os.path.join(d, 'core_patch_techs.json'), encoding='utf-8'))
    moved = {t: v['x'] for t, v in cp['techs'].items() if 'x' in v}
    changed = [t for t, v in cp['techs'].items() if 'or' in v or 'and' in v]
    if len(moved) != cp['n_moved']: _die('the archived round-7 core patch counts %d moved technologies, its list %d' % (cp['n_moved'], len(moved)))
    gx = [int(_val(dict(_kids(e))['iGridX'])) for e in ET.parse(os.path.join(d, unit['module'])).getroot().iter() if _strip(e.tag) == 'TechInfo']
    if len(gx) != unit['n_techs']: _die('the archived round-7 module file has %d technologies, unit.json %d' % (len(gx), unit['n_techs']))
    return moved, changed, gx


def early(G):
    global GT, R7_BATCHES
    R7_BATCHES = G['ROUND7']
    if G['STAGED']: _die('--staging is not supported with round 7 installed')
    G['R7_STAGED_FILES'] = check_staged(G)
    G['R7_FINAL_FILES'] = check_final(G)
    tools = os.path.join(G['DEV'], 'tools')
    if tools not in sys.path: sys.path.insert(0, tools)
    import gen_ty
    GT = gen_ty
    if list(GT.THREADS) != list(G['R7_THREADS']): _die('the thread order of gen_ty.py %s is not the builder\'s' % GT.THREADS)
    TXT = G['TXT']
    T7 = read_techs(G, set(GT.PLAN))
    if set(T7) != set(GT.PLAN): _die('installed technologies and the plan differ: %s' % sorted(set(T7) ^ set(GT.PLAN)))
    # Round 8 wove 175 more technologies into the tree: the cells and prerequisites of round 7's technologies are those of
    # the round-8 plan (content\r8\TECH_PLAN_R8.tsv, all 316), which the installed file must match exactly
    R8P = read_plan_r8(G)
    for t, x in T7.items():
        p = R8P.get(t) or _die('%s is not in the round-8 plan' % t)
        if p['round'] != '7': _die('%s is a round-%s technology in the round-8 plan' % (t, p['round']))
        got = (x['era'], x['gx'], x['gy'], x['cost'], x['or'], x['and'])
        want = (era_type(p['era']), int(p['x_new']), int(p['y']), int(p['cost']), p['or'].split(), p['and'].split())
        if got != want: _die('%s: installed (era, column, row, cost, or, and) %s, plan %s' % (t, got, want))
        q = GT.PLAN[t]
        if (q['era'], q['cost']) != (x['era'], x['cost']): _die('%s: era or cost changed since round 7 (%s, %s)' % (t, q['era'], q['cost']))
        nm = TXT.get(x['desc']) or _die('no text %s' % x['desc'])
        G['TECHS'][t] = {'era': x['era'], 'x': GT.pos_of(t), 'y': x['gy'], 'desc': nm, 'enabled': True}
        G['R7_NAMES'][t] = nm
    G['R7_TECHS'] = T7
    for t, (b, el) in list(GT.CIVICS.items()) + list(GT.OPTIONS.items()):
        G['R7_NAMES'][t] = TXT.get('TXT_KEY_' + t) or _die('no text TXT_KEY_%s' % t)
    # the stories: HzTapestry.storyTurn paces the stories of one era by their rank among the story triggers of that era
    global STORY_BY_TYPE
    STORY_BY_TYPE = {}
    for era, lst in GT.STORY_ERA.items():
        for b, e in lst:
            T = GT.kidtxt(e, 'Type'); tech = GT.story_thread(e)
            STORY_BY_TYPE[T] = {'k': 'tapestry', 'n': len(lst), 'spacing': GT.STORY_SPACING, 'period': GT.STORY_SPACING * len(lst),
                                'title': GT.story_title(b, e), 'tech': tech, 'thread': GT.PLAN[tech]['thread'], 'era7': era}
    if len(STORY_BY_TYPE) != len(GT.STORIES): _die('%d stories, %d paced' % (len(GT.STORIES), len(STORY_BY_TYPE)))


STORY_BY_TYPE = {}


# ================================================================ build: data['tapestry']
def _parse_infos(G, path, node):
    G['files_read'].add(path)
    out = collections.OrderedDict()
    for e in ET.parse(path).getroot().iter():
        if _strip(e.tag) == node:
            d = dict(_kids(e)); T = _val(d['Type'])
            if T in out: _die('%s is declared twice in %s' % (T, os.path.basename(path)))
            out[T] = d
    return out


def _md(G, s):
    """gen_ty.py's game markup ([LINK=..]name[\\LINK], [BOLD]) -> page HTML (links become plain names)."""
    return G['inline'](s)


def _cap(s): return s[:1].upper() + s[1:] if s else s


def required_by(G):
    """{technology: [(technology that requires it, 'or' | 'and')]} over every technology file the game loads."""
    req = collections.defaultdict(list); seen = {}
    global GRID_X
    GRID_X = {}
    for p in G['loaded_xml']('techinfos'):
        for e in ET.parse(p).getroot().iter():
            if _strip(e.tag) != 'TechInfo': continue
            d = dict(_kids(e)); T = _val(d['Type'])
            if T in seen: _die('the technology %s is declared in %s and %s' % (T, seen[T], p))
            seen[T] = p
            if 'iGridX' in d: GRID_X[T] = int(_val(d['iGridX']))
            for tag, k in (('OrPreReqs', 'or'), ('AndPreReqs', 'and')):
                if tag in d:
                    for c in d[tag]: req[_val(c)].append((T, k))
    return req, seen


def build(G):
    TXT, name, inline, rich = G['TXT'], G['name'], G['inline'], G['rich']
    ERAS, TECHS, BIX = G['ERAS'], G['TECHS'], G['BIX']
    T7, PLAN = G['R7_TECHS'], GT.PLAN
    A = G['A']; HZD = G['HZ']
    era_ix = lambda e: ERAS.index(e)
    pending = '--r7-help-pending' in G['FLAGS']
    help_rows = {'tech': G['DUMP_KINDS'].get('tech', 0) > 0, 'civic': G['DUMP_KINDS'].get('civic', 0) > 0}
    missing_help = []
    def game(T, kind):
        """The game's help text of a round-7 Type: expected for map resources (the game writes bonus rows) and for
        technologies and civics once the dump has rows of that kind; without a row it is shown from the files."""
        expect = kind == 'bonus' or help_rows.get(kind)
        if expect: G['help_expected'].append(T)
        if T not in G['DUMP']:
            if expect: missing_help.append(T)
            return None
        G['dump_used'].add(T)
        # a row without text: the game's help says nothing beyond the name (most technologies that only unlock buildings)
        return G['game_html'](T) or ''

    # ---- the round's buildings, as read into the shared list (cards in the Buildings view)
    r7b = [b for b in G['buildings'] if b['r'] == 7]
    by_batch = collections.defaultdict(list)
    for b in r7b: by_batch[b['batch']].append(b)
    for t, (bt, el) in GT.BLD.items():
        if t not in BIX or BIX[t]['batch'] != bt: _die('the building %s of batch %s has no card' % (t, bt))
    if set(b['id'] for b in r7b) != set(GT.BLD): _die('round-7 buildings and gen_ty.py differ: %s' % sorted(set(b['id'] for b in r7b) ^ set(GT.BLD)))
    # PrereqTech of every pack building and unit as installed (for the re-homes and the tech lists)
    hz_pre = {}
    for f in G['bfiles']:
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) == 'BuildingInfo':
                d = dict(_kids(e)); hz_pre[_val(d['Type'])] = _val(d['PrereqTech']) if 'PrereqTech' in d else None
    for f in G['hz_glob']('Horizons_*_CIV4UnitInfos.xml'):
        for e in ET.parse(f).getroot().iter():
            if _strip(e.tag) == 'UnitInfo':
                d = dict(_kids(e)); hz_pre[_val(d['Type'])] = _val(d['PrereqTech']) if 'PrereqTech' in d else None

    # ---- technologies: what requires each, in the installed tree
    req, tech_file = required_by(G)
    R8P = G['R8PLAN']
    for t in T7:
        if not tech_file.get(t, '').endswith('Horizons_TX_CIV4TechInfos.xml'): _die('%s is not loaded from the pack\'s technology file' % t)
        got = set(x for x, k in req.get(t, []))
        # round 8: the installed tree is the round-8 plan's (its required_by names the live technologies; the plan's own
        # rows of both rounds name it in their or / and lists)
        old = set(s.split(':')[0] for s in R8P[t]['required_by'].split())
        new = set(x for x in R8P if t in R8P[x]['or'].split() + R8P[x]['and'].split())
        if got != old | new: _die('%s: the installed tree has it required by %s, the plan by %s' % (t, sorted(got), sorted(old | new)))
    # the numbers of round 7's own weave (the round-7 tree, before round 8 widened it again), from the archived round-7 unit
    moved7, changed7, gx7 = r7_archive(G)
    old_changed = sorted(changed7)
    shifted = sorted(moved7)
    if any(v[1] < v[0] for v in moved7.values()): _die('an old technology moved to the left in round 7: %s' % [t for t, v in moved7.items() if v[1] < v[0]])
    # the woven tree's width in round 7: its last column against the snapshot of the unwoven tree
    w7 = max([max(gx7)] + [v[1] for v in moved7.values()] + [int(g['x']) for t, g in GT.GRAPH.items() if t not in moved7])
    width = (w7, max(int(g['x']) for g in GT.GRAPH.values()))

    # ---- re-homes: every accepted row, against the installed files
    merges = {}
    for kind, f, node in (('building', 'zDepend_Horizons_TX_CIV4BuildingInfos.xml', 'BuildingInfo'),
                          ('unit', 'zDepend_Horizons_TX_CIV4UnitInfos.xml', 'UnitInfo'),
                          ('bonus', 'zDepend_Horizons_TX_CIV4BonusInfos.xml', 'BonusInfo')):
        for T, d in _parse_infos(G, os.path.join(HZD, f), node).items():
            if '_HZ_' in T: _die('the merge file %s re-declares %s of the pack itself' % (f, T))
            restated = set(d) - {'Type', 'PrereqTech', 'TechReveal', 'TechCityTrade'}
            allowed = {'building': {'iDCMAirbombMission', 'GreatPeopleUnitType'}, 'unit': {'FormationType'}, 'bonus': set()}[kind]
            if restated - allowed: _die('unhandled tags %s in the merge entry %s' % (sorted(restated - allowed), T))
            # a restated tag must carry the value the entry has today (it only keeps the merge from clearing it)
            if restated:
                live = G['live_info']({'building': 'buildinginfo', 'unit': 'unitinfo'}[kind], T)
                for k in restated:
                    # FormationType only decides how a stack of the unit is drawn; the page states nothing about it, so a
                    # merge entry that changes it is reported (a finding of the round), not a reason to stop
                    if k == 'FormationType' and k in live and _val(live[k]) != _val(d[k]):
                        FINDINGS.append('%s: the re-home merge entry sets FormationType %s, the unit has %s (the merge changes how its stack is drawn)' % (T, _val(d[k]), _val(live[k])))
                        continue
                    if k not in live or _val(live[k]) != _val(d[k]): _die('the merge entry %s restates %s = %s, the live entry has %s' % (T, k, _val(d[k]), _val(live[k]) if k in live else None))
            merges[T] = (kind, d)
    rh_rows = GT.REHOMES
    if os.path.normcase(GT.REHOME_SRC) != os.path.normcase(os.path.join(G['DEV'], 'content', 'r7', 'rehome_accepted.tsv')): _die('re-homes read from %s' % GT.REHOME_SRC)
    used_merge = set(); moved = collections.defaultdict(list)
    G['R7_SUPERSEDED'] = []   # round-7 re-homes that a round-8 re-home replaced (DECISIONS_R8 09:10: "REPLACES round 7's")
    for r in rh_rows:
        T, kind, old, new = r['type'], r['kind'], r['old_tech'], r['new_tech']
        if new not in T7: _die('re-home %s onto %s, which is not a technology of the round' % (T, new))
        if kind in ('building', 'unit'):
            if '_HZ_' in T:
                if hz_pre.get(T) != new: _die('re-home %s: the pack file has PrereqTech %s, not %s' % (T, hz_pre.get(T), new))
            else:
                m = merges.get(T)
                # round 8: round 7's merge entry now carries the technology of a round-8 re-home (marked in place)
                if m and m[0] == kind and _val(m[1]['PrereqTech']) in G.get('R8_TECHS', {}):
                    used_merge.add(T); G['R7_SUPERSEDED'].append((T, new, _val(m[1]['PrereqTech']))); continue
                if not m or m[0] != kind or _val(m[1]['PrereqTech']) != new: _die('re-home %s (%s): no merge entry with PrereqTech %s' % (T, kind, new))
                used_merge.add(T)
            ic = BIX[T]['ic'] if T in BIX else -1
            moved[new].append({'id': T, 'n': name(T), 'k': kind, 'old': name(old), 'own': '_HZ_' in T, 'ic': ic})
        elif kind in ('bonus-reveal', 'bonus-trade'):
            tag = 'TechReveal' if kind == 'bonus-reveal' else 'TechCityTrade'
            m = merges.get(T)
            if not m or m[0] != 'bonus' or tag not in m[1] or _val(m[1][tag]) != new: _die('re-home %s (%s): no merge entry with %s %s' % (T, kind, tag, new))
            used_merge.add(T)
            ex = [x for x in moved[new] if x['id'] == T and x['k'] == 'resource']
            how = 'revealed' if kind == 'bonus-reveal' else 'traded'
            if ex: ex[0]['how'].append(how); ex[0]['olds'].append(name(old))
            else: moved[new].append({'id': T, 'n': name(T), 'k': 'resource', 'how': [how], 'olds': [name(old)], 'own': False, 'ic': -1})
        else: _die('re-home %s has the unknown kind %s' % (T, kind))
    if set(merges) - used_merge: _die('merge entries without an accepted re-home: %s' % sorted(set(merges) - used_merge))
    sup = set(t for t, a, b in G['R7_SUPERSEDED'])
    rh_rows = [r for r in rh_rows if r['type'] not in sup]   # the re-homes of round 7 that are still installed
    for v in moved.values():
        for x in v:
            if x['k'] == 'resource':
                if len(set(x['olds'])) == 1: x['old'] = x['olds'][0]
                else: x['old'] = '; '.join('%s with %s' % (h, o) for h, o in zip(x['how'], x['olds']))
                del x['olds']

    # ---- civics and their categories
    civ_inst = collections.OrderedDict(); opt_inst = collections.OrderedDict()
    for b in GT.hz_r7.CIVIC_BATCHES:
        civ_inst.update(_parse_infos(G, os.path.join(HZD, 'Horizons_%s_CIV4CivicInfos.xml' % b), 'CivicInfo'))
        opt_inst.update(_parse_infos(G, os.path.join(HZD, 'Horizons_%s_CIV4CivicOptionInfos.xml' % b), 'CivicOptionInfo'))
    if list(civ_inst) != list(GT.CIVICS) or list(opt_inst) != list(GT.OPTIONS): _die('installed civics differ from gen_ty.py')
    cat_order = []
    for t, (b, el) in GT.CIVICS.items():
        o = GT.kidtxt(el, 'CivicOptionType')
        if o not in cat_order: cat_order.append(o)
    cat_order = [o for o in cat_order if o not in GT.NEW_OPTIONS] + [o for o in cat_order if o in GT.NEW_OPTIONS]
    civics = []; civ_by_tech = collections.defaultdict(list)
    for t, (b, el) in GT.CIVICS.items():
        d = civ_inst[t]
        tech = _val(d['TechPrereq']) if 'TechPrereq' in d else 'NONE'
        if tech not in ('', 'NONE') and tech not in TECHS: _die('%s needs the unknown technology %s' % (t, tech))
        eff = [_cap(_md(G, x)) for x in GT.c_effects(el)]
        up = _val(d['Upkeep']) if 'Upkeep' in d else ''
        rec = {'id': t, 'n': name(t), 'batch': b, 'cat': _val(d['CivicOptionType']), 'ic': G['ic'](G['art_id'](t)),
               'tech': tech if tech not in ('', 'NONE') else None, 'techN': name(tech) if tech not in ('', 'NONE') else None,
               'era': era_ix(TECHS[tech]['era']) if tech not in ('', 'NONE') else None,
               'up': GT.name(up) if up else None, 'anarchy': int(_val(d['iAnarchyLength'])) if 'iAnarchyLength' in d else 0,
               'eff': eff, 'def': t in GT.DEFAULT_CIVIC.values(),
               'strat': inline(TXT[_val(d['Strategy'])]), 'pedia': rich(TXT[_val(d['Civilopedia'])]), 'game': game(t, 'civic'), 'r': 7}
        if rec['ic'] < 0: _die('%s has no icon' % t)
        rev = sorted(k for k in d if k in GT.C_REVOLUTION)
        if rev: rec['rev'] = True    # carries values for the Revolution game option (not shown)
        civics.append(rec)
        if rec['tech']: civ_by_tech[tech].append(t)
    pos = lambda c: (GT.pos_of(c['tech']) if c['tech'] else -1, c['id'])
    cats = []
    for o in cat_order:
        cs = sorted((c for c in civics if c['cat'] == o), key=pos)
        cats.append({'id': o, 'n': GT.name(o), 'new': o in GT.NEW_OPTIONS, 'civics': [c['id'] for c in cs],
                     'def': GT.DEFAULT_CIVIC.get(o)})

    # ---- map resources, the improvements that work them, the buildings that use them
    bon = _parse_infos(G, os.path.join(HZD, 'Horizons_TR_CIV4BonusInfos.xml'), 'BonusInfo')
    if list(bon) != list(GT.BONUSES): _die('installed resources differ from gen_ty.py')
    BONUS_KNOWN = set('Type Description Civilopedia BonusClassType ArtDefineTag TechReveal TechCityTrade YieldChanges MapCategoryTypes '
                      'iHealth iHappiness iPlacementOrder iConstAppearance iMinAreaSize Rands iTilesPer iUniqueRange bHills bFlatlands '
                      'iMinLatitude iMaxLatitude FeatureBooleans FeatureTerrainBooleans TerrainBooleans bBonusCoastalOnly'.split())
    imp = _parse_infos(G, os.path.join(HZD, 'Horizons_TR_CIV4ImprovementInfos.xml'), 'ImprovementInfo')
    works = collections.defaultdict(list)
    for T, d in imp.items():
        if set(d) - {'Type', 'BonusTypeStructs', 'PropertyManipulators'}: _die('unhandled tags in the improvement merge %s' % T)
        if '_HZ_' in T: _die('%s: TR re-declares an improvement of the pack' % T)
        for s in d['BonusTypeStructs']:
            x = dict(_kids(s))
            if set(x) - {'BonusType', 'bBonusMakesValid', 'bBonusTrade', 'YieldChanges'}: _die('unhandled BonusTypeStruct tags in %s' % T)
            bt = _val(x['BonusType'])
            if bt not in bon: _die('%s: the improvement entry names %s, which is not a new resource' % (T, bt))
            ys = [int(_val(c)) for c in x['YieldChanges']] if 'YieldChanges' in x else [0, 0, 0]
            works[bt].append({'id': T, 'n': name(T), 'y': (ys + [0, 0, 0])[:3],
                              'valid': 'bBonusMakesValid' in x and _val(x['bBonusMakesValid']) == '1',
                              'trade': 'bBonusTrade' in x and _val(x['bBonusTrade']) == '1'})
    resources = []
    for T, d in bon.items():
        extra = set(d) - BONUS_KNOWN
        if extra: _die('unhandled resource tags %s in %s' % (sorted(extra), T))
        if [_val(c) for c in d['MapCategoryTypes']] != ['MAPCATEGORY_EARTH']: _die('%s is not an Earth resource' % T)
        cls = _val(d['BonusClassType'])
        el = GT.BONUSES[T]
        rv, tr = _val(d['TechReveal']), _val(d['TechCityTrade'])
        # the buildings of batch TR that need it on a plot (RawVicinityBonus), and every other building of the round
        # that names it anywhere in its entry (as a requirement or for an effect)
        tr_b = [t for t, (b, e) in GT.BLD.items() if b == 'TR' and GT.kidtxt(e, 'RawVicinityBonus') == T]
        for t in tr_b:
            if BIX[t]['batch'] != 'TR': _die('%s is not a card of batch TR' % t)
        users = [t for t, (b, e) in GT.BLD.items() if b != 'TR' and any((x.text or '').strip() == T for x in e.iter())]
        if not tr_b: _die('%s has no building of batch TR' % T)
        g = lambda k: int(_val(d[k])) if k in d else 0
        x = T.split('_HZ_')[1].lower()
        icon_id = 'hz_bonus_' + x; glyph_id = 'hz_glyph_' + x
        if not G['has_art'](icon_id, 'icon'): _die('%s: no icon %s' % (T, icon_id))
        if not os.path.exists(os.path.join(G['PROD'], 'glyph', glyph_id + '.png')): _die('%s: no glyph %s' % (T, glyph_id))
        resources.append({
            'id': T, 'n': name(T), 'ic': G['ic'](icon_id), 'gl': glyph_id, 'sea': cls == 'BONUSCLASS_SEAFOOD',
            'where': _cap(GT.where_words(el)), 'reveal': rv, 'revealN': name(rv), 'trade': tr, 'tradeN': name(tr),
            'era': era_ix(TECHS[rv]['era']), 'y': [int(_val(c)) for c in d['YieldChanges']][:3] if 'YieldChanges' in d else [0, 0, 0],
            'health': g('iHealth'), 'happy': g('iHappiness'), 'per': g('iTilesPer'), 'works': works.get(T, []),
            'b': tr_b, 'users': [u for u in users if u not in tr_b], 'pedia': rich(TXT[_val(d['Civilopedia'])]),
            'game': game(T, 'bonus'), 'r': 7})
    # ---- technologies, thread by thread, in the order of the tree
    bonus_by_tech = collections.defaultdict(list)
    for x in resources:
        bonus_by_tech[x['reveal']].append({'id': x['id'], 'how': 'reveal' if x['reveal'] != x['trade'] else 'both'})
        if x['trade'] != x['reveal']: bonus_by_tech[x['trade']].append({'id': x['id'], 'how': 'trade'})
    stories_by_tech = collections.defaultdict(list)
    for e in G['events']:
        if e['r'] == 7:
            if e['kind'] != 'tale': _die('%s: an event of round 7 that is not a story' % e['id'])
            stories_by_tech[e['pace']['tech']].append(e['id'])
    bld_by_tech = collections.defaultdict(list)
    for b in r7b:
        if b['batch'] in G['R7_THREADS']: bld_by_tech[hz_pre[b['id']]].append(b['id'])
    order = {'B': 0, 'NW': 1, 'WW': 2}
    techs = []; threads = []
    for th in GT.THREADS:
        ts = GT.THREAD_TECHS[th]
        for t in ts:
            x = T7[t]; d = x['d']
            gtb = list(GT.BLD_BY_TECH.get(t, []))
            mine = sorted(bld_by_tech.get(t, []), key=lambda i: (order[BIX[i]['cls']], BIX[i]['cost']))
            if sorted(mine) != sorted(gtb): _die('%s: buildings %s, gen_ty.py %s' % (t, mine, gtb))
            for i in mine:
                if PLAN[t]['thread'] != BIX[i]['batch']: _die('%s of batch %s is unlocked by %s of thread %s' % (i, BIX[i]['batch'], t, PLAN[t]['thread']))
            qk = _val(d['Quote'])
            techs.append({
                'id': t, 'n': name(t), 'th': th, 'era': era_ix(x['era']), 'col': x['gx'], 'row': x['gy'], 'cost': x['cost'],
                'ic': G['ic'](G['art_id'](t)),
                'or': [{'id': p, 'n': name(p)} for p in x['or']], 'and': [{'id': p, 'n': name(p)} for p in x['and']],
                'by': [{'id': p, 'n': name(p), 'k': k} for p, k in sorted(req.get(t, []), key=lambda pk: (TECHS[pk[0]]['x'], pk[0]))],
                'eff': x['eff'], 'quote': inline(TXT[qk]), 'strat': inline(TXT[_val(d['Strategy'])]), 'pedia': rich(TXT[_val(d['Civilopedia'])]),
                'b': mine, 'civ': civ_by_tech.get(t, []), 'res': bonus_by_tech.get(t, []), 'moved': moved.get(t, []),
                'st': stories_by_tech.get(t, []), 'game': game(t, 'tech'), 'r': 7})
            if techs[-1]['ic'] < 0: _die('%s has no emblem' % t)
        nb = [i for t in ts for i in bld_by_tech.get(t, [])]
        cap = [i for i in nb if BIX[i]['cls'] == 'NW']
        if cap != [GT.CAPSTONE[th]]: _die('thread %s: National Wonders %s, gen_ty.py names %s the capstone' % (th, cap, GT.CAPSTONE[th]))
        mv = collections.Counter(m['k'] for t in ts for m in moved.get(t, []))
        nm = GT.hz_r7.THREADS[th]
        threads.append({'id': th, 'n': nm[0].upper() + nm[1:], 'scope': GT.THREAD_ROW[th]['scope'], 'techs': ts, 'cap': cap[0],
                        'nB': sum(1 for i in nb if BIX[i]['cls'] == 'B'), 'nWW': sum(1 for i in nb if BIX[i]['cls'] == 'WW'),
                        'moved': dict(mv), 'era0': era_ix(PLAN[ts[0]]['era']), 'era1': era_ix(PLAN[ts[-1]]['era'])})
    if sorted(t['id'] for t in techs) != sorted(T7): _die('technologies outside the threads')
    for t in civ_by_tech:
        if t not in T7: pass   # a civic on an older technology: listed under its category only
    # ---- stories by era (the pacer's eras)
    stories = []
    for era, lst in GT.STORY_ERA.items():
        stories.append({'era': era, 'ids': [GT.kidtxt(e, 'Type') for b, e in lst]})
    # ---- the Old Books and the Prospectors (batch TX): what HzTapestry.py does, in the words of the guide (gen_ty.py
    # checks every one of these statements against the installed Python with py_has)
    G['files_read'].update(G['hz_glob']('Horizons_TX_CIV4Event*.xml'))
    if sorted(_val(dict(_kids(e))['Type']) for b, e in G['TRIG_TX']) != ['EVENTTRIGGER_HZ_OLD_BOOKS', 'EVENTTRIGGER_HZ_PROSPECTORS']: _die('batch TX has other triggers than the Old Books and the Prospectors')
    share = {(2, 3): 'two thirds', (1, 2): 'half', (1, 1): 'all'}.get(tuple(GT.SHARE)) or _die('PROSPECT_SHARE %r' % (GT.SHARE,))
    old = {'minGaps': GT.MIN_GAPS, 'ob1': inline(GT.OB1), 'ob2': inline(GT.OB2), 'obTime': inline(GT.OB_TIME),
           'pr1': inline(GT.PR1), 'pr2': inline(GT.PR2), 'share': share, 'spacing': GT.STORY_SPACING, 'nMap': len(GT.MAP_BONUSES)}
    # ---- guide pages of the round
    ty = [p for p in G['pages'] if p['grp'] == 'TY']
    guide = {}
    for p in ty:   # gen_ty.py names a thread's first page CONCEPT_HZ_TAPESTRY_<thread code>
        m = re.match(r'^CONCEPT_HZ_TAPESTRY_([A-Z]{2})$', p['id'])
        if m and m.group(1) in GT.THREADS: guide[m.group(1)] = p['id']
    for th in threads:
        th['guide'] = guide.get(th['id'])
        if not th['guide']: _die('no guide page for thread %s' % th['n'])
    data = {'threads': threads, 'techs': techs, 'civics': civics, 'cats': cats, 'res': resources, 'stories': stories,
            'weave': {'n': len(T7), 'cols': len(GT.INSERTED), 'changed': len(old_changed), 'costRule': bool(GT.COST_RULE),
                      'shifted': len(shifted), 'width': width[0], 'width0': width[1],
                      'rehomes': len(rh_rows), 'movedB': sum(1 for r in rh_rows if r['kind'] == 'building'),
                      'movedU': sum(1 for r in rh_rows if r['kind'] == 'unit'),
                      'movedR': len(set(r['type'] for r in rh_rows if r['kind'].startswith('bonus')))},
            'old': old, 'guide': ty[0]['id'] if ty else None, 'help': {'tech': help_rows['tech'], 'civic': help_rows['civic']}}
    if missing_help and not pending and '--allow-missing-help' not in G['FLAGS']:
        _die('help_dump.tsv has no row for %s (pass --r7-help-pending to build with these shown from the files)' % missing_help)
    data['pending'] = sorted(missing_help)
    return data


def story_pace(T, hook):
    """The pacing of a round-7 story trigger (its PythonCanDo must be the story hook of HzTapestry.py)."""
    if hook != GT.hz_r7.STORY_HOOK: _die('%s: unhandled PythonCanDo %s' % (T, hook))
    if T not in STORY_BY_TYPE: _die('%s calls the story pacer but is not a story of batches %s' % (T, list(GT.STORY_BATCHES)))
    return dict(STORY_BY_TYPE[T])
