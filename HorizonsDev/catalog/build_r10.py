# -*- coding: utf-8 -*-
# Round 10 "Strata" for the Horizons catalogue: read by build_data.py (which passes its globals as G), as rounds 7-9.
#   build(G)   after every shared list is read: data['strata'] - every complementary improvement (the round's own and the
#              live ones the round re-tags) with its effective entry (the live definition, then the round's merge
#              entries in load order; a bForceOverwrite entry replaces it), its family (the upgrade / pillage chains among
#              complementaries), land-use marks carried and refused, the primaries that carry marks, its home on the tile,
#              model and button, build and workers; the solar ladder against the wind turbine; the measured results, the
#              engine note, the known gaps and the remove command, each read from the round's papers.
#   sheets(G)  the round's own picture sheets: img/ig/3.webp (real game frames of the bench run rc3_gfx8) and
#              img/bt/0.webp (the buttons the game shows for the round's improvements, from the game's own art).
# The round's guide pages (batch GK) and hints are pages of the Guide view (shared reader). The game's help text of round
# 10 is not in help_dump.tsv: every line is worded from the files (data['strata']['pending'] says so on the page).
# Like build_data.py it stops on anything it cannot place; tags it does not word are listed in FINDINGS (CHECK_R10.md).
import os, re, io, glob, json, collections
import xml.etree.ElementTree as ET

FINDINGS = []
BATCHES = ('GX', 'GW', 'GS', 'GL', 'GO', 'GE', 'GU', 'GK')
# the DLL's own list, in its order (content\r10\engine\dll\rebuilt8-rc3\scripts\apply_patches8core1.py, s_aszLandUseMarkNames)
MARKS = ('CROPLAND', 'PASTURE', 'WOODLAND', 'PRESERVE', 'SOLAR', 'WIND', 'WIND_SEA', 'WATERWORKS', 'MINING', 'INDUSTRY',
         'SETTLEMENT', 'MILITARY', 'WATER_SURFACE', 'SEABED', 'AIRSPACE', 'SPACE_COLLECTOR')
HOME_XY = {'NE': (4, 4), 'NW': (-4, 4), 'CN': (0, 4), 'CW': (-5, 0), 'CE': (5, 0), 'BAND': (0, 0)}
HOME_WORDS = {'NE': 'back right corner', 'NW': 'back left corner', 'CN': 'back middle', 'CW': 'left of the centre',
              'CE': 'right of the centre', 'BAND': 'band across the front'}
# the real game pictures (bench\out\rc3_gfx8, ENGINE_RC3_RUN.md "F9b-1"; files d1_a|b|c hold sites A / B / C): file, caption
SHOTS = [('d1_l_close', 'Solar Panels alone: an unbroken field of panels across the front half of the tile'),
         ('d1_m_close', 'Rung 1, Solar Panels, in front of a mine'),
         ('d1_n_close', 'Rung 2, Photovoltaic Park: tracker rows and an inverter box, in front of a mine'),
         ('d1_o_close', 'Rung 3, Tandem-Cell Solar Park: two tiers of dark panels with storage boxes, in front of a mine'),
         ('d1_i_close', 'A farm with a Wind Turbine at its back right corner'),
         ('d1_j_close', 'A farm with a Groundwater Well (left) and a Bee Yard (right, stand-in model)'),
         ('d1_k_close', 'A mine with a Pumpjack (right) and a Qanat (left, stand-in model)'),
         ('d1_s_close', 'A farm with a Wayside Inn and a Broadcast Mast, both in the back left corner'),
         ('d1_z_close', 'A pasture with a Shelterbelt (three stand-in pieces along the front)'),
         ('d1_c_close', 'Floating Solar on a lake (three stand-in pieces along the front)')]   # d1_c = site C
SHOT_CROP = (340, 40, 1240, 546)   # of a 1600 x 900 frame: the tile and its neighbours, without the game's interface bars
LIVE_MODEL_WORDS = ('live model kept',)


def _die(msg): raise SystemExit('round 10: ' + msg)
def _strip(t): return t.split('}')[-1]
def _kids(e): return [(_strip(c.tag), c) for c in e]
def _val(e): return (e.text or '').strip() if e is not None else ''
def _rd(p): return io.open(p, encoding='utf-8').read()


def _entries(path, node):
    out = []
    for e in ET.parse(path).getroot().iter():
        if _strip(e.tag) != node: continue
        d = collections.OrderedDict(_kids(e))
        out.append((_val(d['Type']), d))
    return out


def _yarr(e):
    v = [int(_val(c)) for c in e] if e is not None else []
    return (v + [0, 0, 0])[:3]


def _tiles(n): return '%d tile%s' % (n, '' if n == 1 else 's')
def _flag(d, k): return k in d and _val(d[k]) == '1'
def _int(d, k): return int(_val(d[k])) if k in d and _val(d[k]) not in ('', None) else 0


def _tsv(path):
    rows = []; head = None
    for line in io.open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or line.startswith('#'): continue
        p = line.split('\t')
        if head is None: head = p; continue
        rows.append(dict(zip(head, p + [''] * (len(head) - len(p)))))
    return rows


def _papers(G):
    """The measured results and fixed facts, each read from the round's papers by a pattern (it stops if one is gone)."""
    dev = G['DEV']; r10 = os.path.join(dev, 'content', 'r10')
    dec = _rd(os.path.join(r10, 'DECISIONS_R10.md')).replace('\r\n', '\n')
    run = _rd(os.path.join(r10, 'ENGINE_RC3_RUN.md')).replace('\r\n', '\n')
    tools = _rd(os.path.join(dev, 'tools', 'R10_TOOLS.md')).replace('\r\n', '\n')
    guide = _rd(os.path.join(dev, 'content', 'ROUND10_GUIDE.md')).replace('\r\n', '\n')
    # sentences run over line breaks and indents: every run of white space counts as one space
    dec, run, tools, guide = [re.sub(r'\s+', ' ', x) for x in (dec, run, tools, guide)]
    def need(pat, text, what, flags=0):
        m = re.search(pat, text, flags)
        if not m: _die('the papers no longer say %s (pattern %r)' % (what, pat))
        return m
    m = need(r'pop (\d+), (\d+) worked land tiles, every technology, option on\): production ([\d,]+) -> ([\d,]+)\s*\(\+([\d.]+) %\), commerce yield ([\d,]+) -> ([\d,]+) \(\+([\d.]+) %\)', dec, 'measure M1')
    m1 = {'pop': int(m.group(1)), 'tiles': int(m.group(2)), 'prod': [int(m.group(3).replace(',', '')), int(m.group(4).replace(',', ''))],
          'prodPct': m.group(5), 'comm': [int(m.group(6).replace(',', '')), int(m.group(7).replace(',', ''))], 'commPct': m.group(8)}
    m = need(r'turbine on (\d+) tiles, Tandem park on (\d+)\s*\(refused on (\d+) Hybrid Forests and (\d+) Wildlife Sanctuaries; the (\d+) Vertical Farms take it', dec, 'M1 placements')
    m1.update({'turbine': int(m.group(1)), 'park': int(m.group(2)), 'forests': int(m.group(3)), 'sanct': int(m.group(4)), 'vfarms': int(m.group(5))})
    m = need(r'still gains about \+(\d+) %', dec, 'the gain after the cut'); m1['after'] = int(m.group(1))
    m = need(r'SOAK CLEAN: (\d+) turns \(T (\d+)-(\d+)\).*?no\s+dump; ([\d,]+) complementaries on AI land', dec, 'the soak', re.S)
    soak = {'turns': int(m.group(1)), 'from': int(m.group(2)), 'to': int(m.group(3)), 'impr': int(m.group(4).replace(',', ''))}
    m = need(r'Complementaries on AI land, every 50 turns: ([\d ,/]+)\.', run, 'the soak curve')
    soak['curve'] = [int(x.replace(',', '')) for x in m.group(1).split(' / ')]
    if soak['curve'][-1] != soak['impr']: _die('the soak curve does not end at the soak count')
    m = need(r'is (\d+) % slower at equal size \(([\d.]+) s against ([\d.]+) s, T (\d+)-(\d+)\)', dec, 'turn time')
    turn = {'pct': int(m.group(1)), 'on': m.group(2), 'off': m.group(3), 'from': int(m.group(4)), 'to': int(m.group(5))}
    m = need(r'`rebuilt8-rc3` IS THE FINAL `rebuilt8`\*\* \(sha1 ([0-9a-f]+)\)', dec, 'the final engine')
    engine = {'sha1': m.group(1)}
    m = need(r'(\d+) improvement types, (\d+) complementary in (\d+) families, (\d+) land-use', run, 'the game log line')
    engine.update({'types': int(m.group(1)), 'compl': int(m.group(2)), 'families': int(m.group(3)), 'marks': int(m.group(4))})
    m = need(r'python tools\\integrate\.py remove (G[A-Z](?: G[A-Z])+)', tools, 'the remove command')
    if tuple(m.group(1).split()) != BATCHES: _die('the remove command names %s' % m.group(1))
    remove = 'python tools\\integrate.py remove ' + m.group(1)
    m = need(r'\*\*Removal of round 10\*\* \(=\s*the round-9 state byte for byte', tools, 'the removal proof', re.S)
    need(r'Saves made with round 10: not loadable after a removal \(untested\)', tools, 'the save note of the removal')
    need(r'default ON\*\* in this mod', guide, 'the option default')
    need(r'Saves made before `rebuilt8` still load; in such a game the option is off', guide, 'the old-save rule')
    need(r'Hedgerows shows dark specks only: its stand-in model is unsuitable', dec, 'the Hedgerows finding')
    need(r'Archaeological site on a farm \(w\): model not visible, the farmhouse stands at its home', dec, 'the dig-site finding')
    need(r'Wind turbine at the farm\'s NE corner accepted \(static blades, known\)', dec, 'the static blades')
    need(r'The \+22 % figure\s+\(debugger, equal size\) goes into the guide as a note', dec, 'the turn-time ruling', re.S)
    return {'m1': m1, 'soak': soak, 'turn': turn, 'engine': engine, 'remove': remove}


def build(G):
    TXT, name, inline, rich = G['TXT'], G['name'], G['inline'], G['rich']
    ERAS, ERA_NAME = G['ERAS'], G['ERA_NAME']
    dev = G['DEV']; r10 = os.path.join(dev, 'content', 'r10')
    refs = json.load(io.open(os.path.join(dev, 'tools', 'hz_refs_r9_installed.json'), encoding='utf-8'))['techs']
    def tech(t):
        if not t: return None
        x = refs.get(t) or _die('unknown technology %s' % t)
        return {'id': t, 'n': x['desc'], 'col': x['gx'], 'era': ERAS.index(x['era'])}
    # ---- the round's files (staged with --r10-staged, else final\ or the installed module)
    def files(pattern):
        fs = [f for f in G['hz_glob'](pattern) if re.search(r'Horizons_(G[A-Z])_', os.path.basename(f)).group(1) in BATCHES]
        G['files_read'].update(fs); return fs
    new_imp = collections.OrderedDict(); merges = []
    for f in files('Horizons_G?_CIV4ImprovementInfos.xml'):
        b = re.search(r'_(G[A-Z])_', os.path.basename(f)).group(1)
        for T, d in _entries(f, 'ImprovementInfo'):
            if T in new_imp: _die('%s defined twice' % T)
            new_imp[T] = (b, d)
    for f in files('zDepend_Horizons_G?_*CIV4ImprovementInfos.xml'):
        b = re.search(r'_(G[A-Z])_', os.path.basename(f)).group(1)
        for T, d in _entries(f, 'ImprovementInfo'): merges.append((b, os.path.basename(f), T, d))
    if not new_imp and not merges: _die('no round-10 improvement file: build with --r10-staged before the install')
    G['files_read'].update(files('Horizons_G?_*CIV4ArtDefines_Improvement.xml'))
    # the live definitions: the pack's own earlier rounds (not G?), else the core and the other loaded modules
    hz_live = {}
    for f in G['hz_glob']('Horizons_*_CIV4ImprovementInfos.xml'):
        b = re.search(r'Horizons_([A-Z]{2})_', os.path.basename(f)).group(1)
        if b in BATCHES: continue
        for T, d in _entries(f, 'ImprovementInfo'): hz_live[T] = d
    eff = collections.OrderedDict(); src = {}
    for b, fn, T, d in merges:
        if T not in eff:
            if T in new_imp: base = collections.OrderedDict(new_imp[T][1]); src[T] = 'round 10 (%s)' % new_imp[T][0]
            else:
                try: core = G['live_info']('improvementinfo', T)
                except SystemExit: core = None
                if core is None and T not in hz_live: _die('no live definition of %s' % T)
                if core is None: base = collections.OrderedDict(hz_live[T]); src[T] = 'live (Horizons)'
                else:
                    # a live improvement that an earlier round of the pack merged into (round 7's TR names resources it
                    # works): the core entry, then the pack's entry over it
                    base = collections.OrderedDict(core); src[T] = 'live'
                    if T in hz_live:
                        for k, v in hz_live[T].items():
                            if k != 'Type': base[k] = v
                        src[T] += ' + an earlier round'
            eff[T] = base
        if _flag(d, 'bForceOverwrite'):
            eff[T] = collections.OrderedDict((k, v) for k, v in d.items() if k != 'bForceOverwrite'); src[T] += ', replaced by ' + b
        else:
            for k, v in d.items():
                if k != 'Type': eff[T][k] = v
            src[T] += ', + ' + b
    for T, (b, d) in new_imp.items():
        if T not in eff: eff[T] = collections.OrderedDict(d); src[T] = 'round 10 (%s)' % b
    batch_of = {}
    for b, fn, T, d in merges: batch_of.setdefault(T, b)
    for T, (b, d) in new_imp.items(): batch_of[T] = b
    # ---- builds: the round's own, the live solar build it retimes, and the live builds of the live complementaries
    blds = collections.OrderedDict()
    for f in files('Horizons_G?_CIV4BuildInfos.xml') + files('zDepend_Horizons_G?_*CIV4BuildInfos.xml'):
        for T, d in _entries(f, 'BuildInfo'):
            d = collections.OrderedDict((k, v) for k, v in d.items() if k != 'bForceOverwrite')
            blds[T] = d
    live_blds = collections.defaultdict(list)
    hz_b = [f for f in G['hz_glob']('Horizons_*_CIV4BuildInfos.xml') if re.search(r'Horizons_([A-Z]{2})_', os.path.basename(f)).group(1) not in BATCHES]
    for p in [p for p in G['loaded_xml']('buildinfo') if os.sep + 'Horizons' + os.sep not in p] + hz_b:
        s = G['nocomment'](p)
        for m in re.finditer(r'<BuildInfo>(.*?)</BuildInfo>', s, re.S):
            t = re.search(r'<Type>(\w+)</Type>', m.group(1)); it = re.search(r'<ImprovementType>(\w+)</ImprovementType>', m.group(1))
            if t and it and t.group(1) not in blds:
                tt = re.search(r'<PrereqTech>(\w+)</PrereqTech>', m.group(1)); ti = re.search(r'<iTime>(-?\d+)</iTime>', m.group(1)); co = re.search(r'<iCost>(-?\d+)</iCost>', m.group(1))
                live_blds[it.group(1)].append({'id': t.group(1), 'tech': tt.group(1) if tt else None, 'work': int(ti.group(1)) if ti else 0, 'gold': int(co.group(1)) if co else 0, 'new': False})
    for T, d in blds.items():
        live_blds[_val(d['ImprovementType'])].insert(0, {'id': T, 'tech': _val(d.get('PrereqTech')) or None, 'work': _int(d, 'iTime'), 'gold': _int(d, 'iCost'), 'new': True})
    by = collections.defaultdict(list)
    for f in files('zDepend_Horizons_G?_CIV4UnitInfos.xml'):
        for U, d in _entries(f, 'UnitInfo'):
            if set(d) - {'Type', 'Builds', 'FormationType'}: _die('unhandled tags in the merge entry %s' % U)
            for c in d['Builds']:
                if name(U) not in by[_val(c)]: by[_val(c)].append(name(U))
    # ---- art: the art defines (round 10's own, the overrides, then the live ones) -> button, model
    art = {}
    for f in files('Horizons_G?_*CIV4ArtDefines_Improvement.xml'):
        for T, d in _entries(f, 'ImprovementArtInfo'): art[T] = d
    def live_art(T):
        if T in art: return art[T]
        for p in G['loaded_xml']('artdefines_improvement'):
            s = G['nocomment'](p)
            m = re.search(r'<ImprovementArtInfo>\s*<Type>%s</Type>(.*?)</ImprovementArtInfo>' % re.escape(T), s, re.S)
            if m: return collections.OrderedDict(_kids(ET.fromstring('<x><Type>%s</Type>%s</x>' % (T, m.group(1)))))
        for f in G['hz_glob']('Horizons_*_CIV4ArtDefines_Improvement.xml'):
            for t, d in _entries(f, 'ImprovementArtInfo'):
                if t == T: return d
        return None
    lm = {}
    for line in io.open(os.path.join(r10, 'engine', 'gfx', 'layer_models.tsv'), encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if line.startswith('#') or len(p) < 6 or p[0] == 'type': continue
        lm['IMPROVEMENT_' + p[0]] = {'nif': p[2], 'translate': p[5]}
    designed_live = set()
    for b in ('GL', 'GW', 'GO'):
        for row in _tsv(os.path.join(dev, 'staging', b, 'art_%s.tsv' % b)):
            if row.get('kind') == 'model' and any(w in row.get('subject', '') for w in LIVE_MODEL_WORDS):
                designed_live.add(row['subject'].split(' (')[0])
    # ---- homes (CONTENT_R10.tsv for the round's rows, LAYERS_R10.tsv for the live ones)
    home = {}
    for row in _tsv(os.path.join(r10, 'LAYERS_R10.tsv')):
        if row['layer'] == 'C': home['IMPROVEMENT_' + row['type']] = row['home']
    content = {r['type']: r for r in _tsv(os.path.join(r10, 'CONTENT_R10.tsv'))}
    for T, r in content.items():
        if r['layer'] == 'C' and r['home'] not in ('', '-'): home[T] = r['home']
    # ---- the complementaries and the marked primaries
    def marks(d, k):
        if k not in d: return []
        out = [_val(c)[len('LANDUSE_'):] for c in d[k]]
        bad = [x for x in out if x not in MARKS]
        if bad: _die('unknown land-use marks %s' % bad)
        return out
    comp = [T for T, d in eff.items() if _flag(d, 'bSecondaryLayer')]
    prim = [T for T, d in eff.items() if not _flag(d, 'bSecondaryLayer')]
    edges = collections.defaultdict(set)
    for T in comp:
        for k in ('ImprovementUpgrade', 'ImprovementPillage'):
            if k in eff[T]:
                o = _val(eff[T][k])
                if o in comp: edges[T].add(o); edges[o].add(T)
    fam_of = {}; families = []
    for T in comp:
        if T in fam_of: continue
        stack = [T]; grp = []
        while stack:
            x = stack.pop()
            if x in fam_of: continue
            fam_of[x] = len(families); grp.append(x); stack.extend(edges[x])
        families.append(grp)
    WATER = re.compile(r'^TERRAIN_(COAST|SEA|OCEAN|LAKE|TRENCH)')
    SPACE = re.compile(r'^TERRAIN_(CISLUNAR_SPACE|INNER_SOLAR_SYSTEM|OUTER_SOLAR_SYSTEM|TRANSNEPTUNIAN_SPACE|.*_ORBIT|SOLAR_|ASTEROID|KUIPER|OORT)')
    COLONY = re.compile(r'^TERRAIN_(LUNAR_|MARTIAN_|VENUS|GREEN_MOON|GREEN_MARS|MERCUR|TITAN|EUROPA|GANYMEDE|CALLISTO|IO_|ENCELADUS|TRITON|PLUTO|CERES)')
    def domains(d):
        ts = [_val(dict(_kids(c))['TerrainType']) for c in d.get('TerrainMakesValids', []) if _val(dict(_kids(c)).get('bMakesValid')) == '1']
        dom = set()
        for t in ts:
            dom.add('water' if WATER.match(t) else 'space' if SPACE.match(t) else 'colony' if COLONY.match(t) else 'land')
        if not dom: dom.add('water' if _flag(d, 'bWaterImprovement') else 'space' if _flag(d, 'bExtraterresial') else 'land')
        return ts, dom
    WORDED = set('Type Description Civilopedia Help ArtDefineTag YieldChanges TechYieldChanges RouteYieldChanges PrereqTech iAdvancedStartCost '
                 'iPillageGold TerrainMakesValids FeatureMakesValids ImprovementUpgrade iUpgradeTime ImprovementPillage bSecondaryLayer '
                 'LandUseMarks RefusedLandUseMarks iCulture iCultureRange iDefenseModifier iHealthPercent iAirBombDefense iVisibilityChange '
                 'PropertyManipulators BonusTypeStructs IrrigatedYieldChange bCarriesIrrigation bRequiresIrrigation bNoFreshWater '
                 'bRequiresFlatlands bHillsMakesValid bWaterImprovement bExtraterresial iUniqueRange PrereqNatureYields bFreshWaterMakesValid '
                 'bRiverSideMakesValid bRequiresRiverSide bRequiresFeature bOutsideBorders iHappiness iSeeFrom bPeakMakesValid bNoFeature '
                 'iDeferredUpgrade bNotOnAnyBonus bBombardable'.split())   # bBombardable: worded by the game's help text ("Can be bombarded")
    SILENT = set('bGraphicalOnly bGoody bPermanent bImpassable bActsAsCity bZOC bMilitaryStructure bCanMoveSeaUnits bChangeRemove '
                 'bPeakImprovement bUpgradeRequiresFortify bNotOnAnyBonus iWorldSoundscapeScriptId iHealth iMinimumDistance '
                 'iFeatureGrowth iImprovementGrowth iAirBombDefense bForceOverwrite FeatureChangeTypes TerrainYieldChanges '
                 'AlternativeImprovementUpgradeTypes iBarbarianSpawn ImprovementPlaceUnit'.split())
    def techyields(d):
        out = []
        for c in d.get('TechYieldChanges', []):
            x = dict(_kids(c)); t = _val(x['PrereqTech'])
            out.append({'tech': tech(t), 'y': _yarr(x.get('TechYields'))})
        out.sort(key=lambda r: r['tech']['col'])
        return out
    def prop_words(d):
        out = []
        for pm in d.get('PropertyManipulators', []):
            for s in pm.iter():
                if _strip(s.tag) not in ('PropertySource', 'PropertySourceConstant'): continue
                x = dict(_kids(s))
                p = _val(x.get('PropertyType'))
                amt = None
                for q in s.iter():
                    if _strip(q.tag) in ('iAmountPerTurn', 'iAmount'): amt = q.text and q.text.strip()
                    if _strip(q.tag) == 'Constant' and amt is None: amt = q.text and q.text.strip()
                if p and amt not in (None, ''):
                    out.append('%s %s per turn on the tile and beside it' % (name(p) if p in G['need'] else p.replace('PROPERTY_', '').replace('_', ' ').lower(), ('+' if int(amt) > 0 else '−') + str(abs(int(amt)))))
        return out
    rows = []; unworded = collections.Counter()
    for T in comp:
        d = eff[T]
        for k in d:
            if k not in WORDED and k not in SILENT: unworded[k] += 1
        ts, dom = domains(d)
        base = _yarr(d.get('YieldChanges')); ty = techyields(d)
        full = [base[i] + sum(r['y'][i] for r in ty) for i in range(3)]
        bl = live_blds.get(T, [])
        t_imp = _val(d.get('PrereqTech')) or (bl[0]['tech'] if bl else None)
        fx = []
        if _int(d, 'iCulture'): fx.append('+%d culture per turn%s' % (_int(d, 'iCulture'), ', spreading %s' % _tiles(_int(d, 'iCultureRange')) if _int(d, 'iCultureRange') else ''))
        if _int(d, 'iDefenseModifier'): fx.append('+%d %% defence for units on the tile' % _int(d, 'iDefenseModifier'))
        if _int(d, 'iHealthPercent'): fx.append('%+.2f health for the city whose area holds it' % (_int(d, 'iHealthPercent') / 100.0))
        if _int(d, 'iHappiness'): fx.append('%+d happiness' % _int(d, 'iHappiness'))
        if _int(d, 'iVisibilityChange'): fx.append('+%d sight for a unit on the tile' % _int(d, 'iVisibilityChange'))
        if _int(d, 'iSeeFrom'): fx.append('+%d vision height' % _int(d, 'iSeeFrom'))
        fx += prop_words(d)
        if 'IrrigatedYieldChange' in d:
            iy = _yarr(d['IrrigatedYieldChange'])
            if any(iy): fx.append('when irrigated: ' + ', '.join('%+d %s' % (v, w) for v, w in zip(iy, ('food', 'production', 'commerce')) if v))
        if _flag(d, 'bCarriesIrrigation'): fx.append('carries irrigation on to the next tiles')
        route = []
        for c in d.get('RouteYieldChanges', []):
            x = dict(_kids(c)); y = _yarr(x.get('RouteYields') if 'RouteYields' in x else x.get('YieldChanges'))
            rt = _val(x['RouteType']); route.append({'route': name(rt) if rt in G['need'] else inline(TXT['TXT_KEY_' + rt]) if 'TXT_KEY_' + rt in TXT else rt.replace('ROUTE_', '').replace('_', ' ').title(), 'y': y})
        bonus = []
        for c in d.get('BonusTypeStructs', []):
            x = dict(_kids(c)); bt = _val(x['BonusType'])
            bonus.append({'id': bt, 'n': name(bt), 'valid': _val(x.get('bBonusMakesValid')) == '1', 'trade': _val(x.get('bBonusTrade')) == '1',
                          'find': int(_val(x['iDiscoverRand'])) if 'iDiscoverRand' in x else 0, 'y': _yarr(x.get('YieldChanges'))})
        if _int(d, 'iUniqueRange'): fx.append('no other of its kind within %s' % _tiles(_int(d, 'iUniqueRange')))
        if _int(d, 'iAirBombDefense'): fx.append('%+d defence against air bombing' % _int(d, 'iAirBombDefense'))
        where = []
        if _flag(d, 'bHillsMakesValid') and not ts: where.append('hills only')
        elif _flag(d, 'bHillsMakesValid'): where.append('hills too')
        if _flag(d, 'bRequiresFlatlands'): where.append('flat land only')
        if _flag(d, 'bRequiresIrrigation'): where.append('needs irrigation')
        if _flag(d, 'bNoFreshWater'): where.append('no fresh water beside it')
        if _flag(d, 'bRequiresRiverSide') or _flag(d, 'bRiverSideMakesValid'): where.append('beside a river')
        if _flag(d, 'bFreshWaterMakesValid'): where.append('beside fresh water')
        if 'PrereqNatureYields' in d and any(_yarr(d['PrereqNatureYields'])):
            where.append('the bare tile must yield ' + ', '.join('%d %s' % (v, w) for v, w in zip(_yarr(d['PrereqNatureYields']), ('food', 'production', 'commerce')) if v))
        if bonus and all(b['valid'] for b in bonus) and not ts: where.append('only on ' + ', '.join(b['n'] for b in bonus))
        feats = [name(_val(dict(_kids(c))['FeatureType'])) for c in d.get('FeatureMakesValids', []) if _val(dict(_kids(c)).get('bMakesValid')) == '1']
        h = home.get(T) or _die('%s has no home on the tile' % T)
        if T in lm and lm[T]['translate'] not in ('-', '0,0'):
            tx = tuple(float(v) for v in lm[T]['translate'].split(','))
            hx = HOME_XY[h]
            if abs(tx[0] - hx[0]) > 1 or abs(tx[1] - hx[1]) > 1: FINDINGS.append('%s: home %s, but its model stands at %s' % (T, h, lm[T]['translate']))
        n = name(T)
        if T in lm and lm[T]['nif'].startswith('Art/Terrain/Horizons/'): model = 'new'
        elif T in lm or not T.startswith('IMPROVEMENT_HZ_') or src[T].startswith('live') or n in designed_live: model = 'live'
        else: model = 'stand-in'
        a = live_art(_val(d.get('ArtDefineTag'))) if 'ArtDefineTag' in d else None
        btn = _val(a.get('Button')) if a else ''
        btn1 = next((x for x in btn.split(',') if x.strip()), '') if btn else ''
        up = _val(d.get('ImprovementUpgrade')) or None; down = _val(d.get('ImprovementPillage')) or None
        bnew = [b for b in bl if b['new']]
        rec = {
            'id': T, 'n': n, 'batch': batch_of.get(T), 'own': T in new_imp, 'src': src[T], 'home': h,
            'fam': fam_of[T], 'carries': marks(d, 'LandUseMarks'), 'refuses': marks(d, 'RefusedLandUseMarks'),
            'tech': tech(t_imp), 'y': base, 'techy': [{'t': r['tech']['n'], 'col': r['tech']['col'], 'y': r['y']} for r in ty], 'full': full,
            'route': route, 'bonus': bonus, 'fx': fx, 'where': where, 'terr': [name(t) for t in ts], 'feat': feats, 'dom': sorted(dom),
            'up': {'id': up, 'turns': _int(d, 'iUpgradeTime')} if up else None, 'down': down,
            'pgold': _int(d, 'iPillageGold'), 'model': model, 'btn': btn1,
            'build': [{'id': b['id'], 'tech': tech(b['tech']), 'work': b['work'], 'gold': b['gold'], 'by': by.get(b['id'], [])} for b in (bnew or bl[:1])],
            'pedia': rich(TXT[_val(d['Civilopedia'])]) if T in new_imp and _val(d.get('Civilopedia')) in TXT else None,
        }
        rows.append(rec)
    for k, n in sorted(unworded.items()): FINDINGS.append('tag %s (on %d complementaries) is not worded on the page' % (k, n))
    RX = {r['id']: r for r in rows}
    for r in rows:
        for k in ('up', ):
            if r[k] and r[k]['id'] not in RX: _die('%s upgrades to %s, not a complementary' % (r['id'], r[k]['id']))
        if r['down'] and r['down'] not in RX: FINDINGS.append('%s is pillaged to %s, which is not complementary' % (r['id'], r['down']))
    # family names: the chain in tech order
    fams = []
    for i, grp in enumerate(families):
        mem = sorted(grp, key=lambda T: (RX[T]['tech']['col'] if RX[T]['tech'] else 0, RX[T]['n']))
        fams.append({'i': i, 'm': mem})
        for T in mem: RX[T]['famn'] = len(mem)
    # marks of the primaries
    carriers = collections.defaultdict(list); prim_refuse = collections.defaultdict(list)
    for T in prim:
        for mk in marks(eff[T], 'LandUseMarks'): carriers[mk].append({'id': T, 'n': name(T)})
        for mk in marks(eff[T], 'RefusedLandUseMarks'): prim_refuse[mk].append({'id': T, 'n': name(T)})
    for mk in carriers: carriers[mk].sort(key=lambda x: x['n'])
    # who shares with whom among the complementaries: another family, the same kind of ground, no mark conflict
    def conflict(a, b): return bool(set(a['carries']) & set(b['refuses']) or set(b['carries']) & set(a['refuses']))
    for r in rows:
        r['with'] = [o['id'] for o in rows if o['fam'] != r['fam'] and set(o['dom']) & set(r['dom']) and not conflict(r, o)]
        r['not'] = [o['id'] for o in rows if o['fam'] != r['fam'] and set(o['dom']) & set(r['dom']) and conflict(r, o)]
        r['refByPrim'] = sorted(set(p['n'] for mk in r['carries'] for p in prim_refuse.get(mk, [])))
    rows.sort(key=lambda r: (r['tech']['col'] if r['tech'] else 999, r['n']))
    # ---- the solar ladder against the wind turbine
    def at(r, col): return [r['y'][i] + sum(t['y'][i] for t in r['techy'] if t['col'] <= col) for i in range(3)]
    ladder = ['IMPROVEMENT_SOLAR_PANELS']
    while RX[ladder[-1]]['up']: ladder.append(RX[ladder[-1]]['up']['id'])
    turb = RX.get('IMPROVEMENT_MODERN_WINDMILL') or _die('the Wind Turbine is not complementary')
    def energy(y): return y[1] + y[2]
    lad = []
    for T in ladder + ['IMPROVEMENT_COLONY_SOLAR_ARRAY', 'IMPROVEMENT_HZ_RECTENNA_FIELD', 'IMPROVEMENT_HZ_FLOATING_SOLAR', 'IMPROVEMENT_HZ_AIRBORNE_WIND', 'IMPROVEMENT_HZ_OFFSHORE_WIND_FARM']:
        r = RX.get(T) or _die('%s is not a complementary improvement' % T)
        c = r['tech']['col']; tw = at(turb, c)
        lad.append({'id': T, 'rung': ladder.index(T) + 1 if T in ladder else None, 'col': c, 'y': r['y'], 'full': r['full'], 'turbAt': tw,
                    'ratioAt': round(energy(r['y']) / float(energy(tw)), 2) if energy(tw) else None,
                    'ratioAll': round(energy(r['full']) / float(energy(turb['full'])), 2)})
    sfa = eff.get('IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY')
    solar = {'ladder': lad, 'turbine': {'id': turb['id'], 'col': turb['tech']['col'], 'y': turb['y'], 'full': turb['full']},
             'refuses': RX['IMPROVEMENT_SOLAR_PANELS']['refuses'],
             'sfa': {'n': name('IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY'), 'y': _yarr(sfa.get('YieldChanges')), 'refuses': marks(sfa, 'RefusedLandUseMarks')} if sfa else None}
    # a late mine with a turbine and the top rung (the guide's example): the Core Mine's own figures from its live entry
    cm = eff.get('IMPROVEMENT_CORE_MINE') or G['live_info']('improvementinfo', 'IMPROVEMENT_CORE_MINE')
    cmy = _yarr(cm.get('YieldChanges')); cmf = [cmy[i] + sum(_yarr(dict(_kids(c)).get('TechYields'))[i] for c in cm.get('TechYieldChanges', [])) for i in range(3)]
    top = RX[ladder[-1]]
    solar['example'] = {'mine': name('IMPROVEMENT_CORE_MINE'), 'mineY': cmf, 'tile': [cmf[i] + turb['full'][i] + top['full'][i] for i in range(3)]}
    # ---- mark names, counts, buttons
    for mk in MARKS:
        if 'TXT_KEY_LANDUSE_' + mk not in TXT: _die('no name text for LANDUSE_%s' % mk)
    marklist = [{'k': mk, 'n': inline(TXT['TXT_KEY_LANDUSE_' + mk]), 'carriers': carriers.get(mk, []),
                 'comp': [r['id'] for r in rows if mk in r['carries']], 'refusedBy': [r['id'] for r in rows if mk in r['refuses']]} for mk in MARKS]
    G['R10_BUTTONS'] = {r['id']: r['btn'] for r in rows}
    papers = _papers(G)
    opt = _game(G, rows, eff, marklist)
    gk = [p for p in G['pages'] if p['grp'] == 'GK']
    counts = {'comp': len(rows), 'own': sum(1 for r in rows if r['own']), 'live': sum(1 for r in rows if not r['own']), 'families': len(fams),
              'marks': len(MARKS), 'primMarked': len(prim), 'byBatch': dict(collections.Counter(r['batch'] for r in rows)),
              'models': dict(collections.Counter(r['model'] for r in rows)), 'home': dict(collections.Counter(r['home'] for r in rows))}
    if (counts['comp'], counts['families'], counts['marks']) != (papers['engine']['compl'], papers['engine']['families'], papers['engine']['marks']):
        FINDINGS.append('the files give %d complementaries in %d families with %d marks; the game log said %d in %d with %d'
                        % (counts['comp'], counts['families'], counts['marks'], papers['engine']['compl'], papers['engine']['families'], papers['engine']['marks']))
    data = {'installed': G['R10_INSTALLED'], 'rows': rows, 'fams': fams, 'marks': marklist, 'counts': counts, 'solar': solar,
            'option': opt, 'papers': papers, 'guide': gk[0]['id'] if gk else None, 'homes': HOME_WORDS,
            'pending': [r['id'] for r in rows if not r.get('game')],
            'standins': [r['n'] for r in rows if r['model'] == 'stand-in'],
            'buttonsLive': sum(1 for r in rows if r['btn'] and '/Horizons/' not in r['btn'])}
    G['strata'] = data
    return data


GAME_VS_FILES = []   # every place where the game's own help text and the files disagree (r10_game_vs_files.txt, CHECK_R10.md)


def _game(G, rows, eff, marklist):
    """The game's own help text of round 10 (help_dump_r10.tsv, written by merge_dump_r10.py from the installed game's dump):
    each complementary improvement's text and its build's, the game option's name and help. Every number and rule the text
    states is compared with the files; each disagreement is recorded in GAME_VS_FILES. Returns the option box."""
    import html as _h
    p = os.path.join(G['HERE'], 'help_dump_r10.tsv')
    if not os.path.exists(p): _die('help_dump_r10.tsv is missing: run merge_dump_r10.py')
    dump = {}
    for line in io.open(p, encoding='utf-8'):
        f = line.rstrip('\r\n').split('\t')
        if len(f) >= 3: dump[f[1]] = (f[0], f[2], '\t'.join(f[3:]))
    # the resources' font characters (several resources share one): code point -> resource Types, from the published dumps
    sym = collections.defaultdict(set)
    for q in ('help_dump.tsv', 'help_dump_more.tsv'):
        for line in io.open(os.path.join(G['HERE'], q), encoding='utf-8'):
            f = line.rstrip('\r\n').split('\t')
            if len(f) == 3 and f[0] == 'symbol' and f[1].strip().isdigit() and f[2].strip().startswith('BONUS_'): sym[int(f[1])].add(f[2].strip())
    mname = {m['k']: m['n'].lower() for m in marklist}
    def diff(r, what, game, files): GAME_VS_FILES.append('%s (%s): %s - the game says %s, the files %s' % (r['n'], r['id'], what, game, files))
    for r in rows:
        if r['id'] not in dump: FINDINGS.append('no game help text for %s' % r['id']); r['game'] = None; continue
        kind, gname, text = dump[r['id']]
        if kind != 'improvement': _die('%s is a %s row' % (r['id'], kind))
        if gname != r['n']:
            FINDINGS.append('the game names %s "%s"; the text lookup of the files gave "%s" (the page uses the game\'s name)' % (r['id'], gname, r['n']))
            r['n'] = gname
        d = eff[r['id']]
        lines = [l.lstrip()[1:].strip() if l.lstrip()[:1] == 'ɵ' else l.strip() for l in text.split('\\n') if l.strip()]
        # resources found: the characters of a "Small chance of discovering" line -> the resources of the files that use them
        found = set(b['id'] for b in r['bonus'] if b['find'])
        def names_for(line):
            ids = [x for ch in line.split('discovering', 1)[1] if ord(ch) > 255 for x in sorted(sym.get(ord(ch), set()) & found)]
            return [G['name'](x) for x in dict.fromkeys(ids)]
        out = []
        for l in text.split('\\n'):
            if 'Small chance of discovering' in l:
                nm = names_for(l)
                l = l.split('discovering', 1)[0] + 'discovering ' + (', '.join(nm) if nm else 'a resource')
            out.append(l)
        r['game'] = G['items_html'](G['game_items']('\\n'.join(out)))
        b = r['build'][0]['id'] if r['build'] else None
        bt = dump.get(b, (None, None, ''))[2] if b else ''
        r['gameBuild'] = G['items_html'](G['game_items'](bt)) if bt.strip() else None
        # the comparison
        def one(pat):
            m = [re.search(pat, l) for l in lines]; m = [x for x in m if x]
            return m[0] if m else None
        m = one(r'Pillage yields (\d+)')
        if (int(m.group(1)) if m else 0) != r['pgold']: diff(r, 'pillage gold', m.group(1) if m else 'nothing', r['pgold'])
        m = one(r'Upgrade time: (\d+) Turns')
        if (int(m.group(1)) if m else None) != (r['up']['turns'] if r['up'] else None): diff(r, 'upgrade time', (m.group(1) + ' turns') if m else 'nothing', ('%d turns (iUpgradeTime)' % r['up']['turns']) if r['up'] else 'none')
        m = one(r"Upgrades: <link='(\w+)'>")
        if (m.group(1) if m else None) != (r['up']['id'] if r['up'] else None): diff(r, 'upgrade', m.group(1) if m else 'nothing', r['up']['id'] if r['up'] else 'none')
        for pat, tag, what in ((r'Cannot build another within a distance of (\d+)', 'iUniqueRange', 'distance to the next of its kind'),
                               (r'\+(\d+)% Tile Defense', 'iDefenseModifier', 'tile defence'), (r'\+(\d+) Vision Range', 'iVisibilityChange', 'vision range'),
                               (r'\+(\d+) Vision Height', 'iSeeFrom', 'vision height'), (r'\+(\d+)\S* for owner in plot', 'iCulture', 'culture'),
                               (r'Influences plots within a distance of (\d+)', 'iCultureRange', 'culture range')):
            m = one(pat); g = int(m.group(1)) if m else 0; fv = _int(d, tag)
            if g != fv: diff(r, what, g, '%d (%s)' % (fv, tag))
        m = one(r'\+([\d.]+)\S* in nearby cities')
        if (float(m.group(1)) if m else 0) != _int(d, 'iHealthPercent') / 100.0: diff(r, 'health', m.group(1) if m else 'nothing', '%.2f (iHealthPercent %d)' % (_int(d, 'iHealthPercent') / 100.0, _int(d, 'iHealthPercent')))
        m = one(r'^Land use: (.*)$'); g = set(x.strip() for x in m.group(1).split(',')) if m else set()
        if g != set(mname[k] for k in r['carries']): diff(r, 'land use carried', sorted(g), sorted(mname[k] for k in r['carries']))
        m = one(r'^Cannot share a tile with: (.*)$'); g = set(x.strip() for x in m.group(1).split(',')) if m else set()
        if g != set(mname[k] for k in r['refuses']): diff(r, 'land use refused', sorted(g), sorted(mname[k] for k in r['refuses']))
        if not any(l.startswith('Complementary:') for l in lines): diff(r, 'layer', 'no "Complementary" line', 'bSecondaryLayer 1')
        pol = sorted(int(x.group(1)) for x in [re.search(r'^([+-]\d+) \S+ / Turn', l) for l in lines] if x)
        fpol = []
        for pm in d.get('PropertyManipulators', []):
            for q in pm.iter():
                if _strip(q.tag) == 'iAmountPerTurn': fpol.append(int(q.text))
        if pol != sorted(fpol): diff(r, 'pollution per turn', pol, sorted(fpol))
        for word, tags in (('Requires River', ('bRequiresRiverSide', 'bRiverSideMakesValid')), ('Can only be built on Flatlands', ('bRequiresFlatlands',)),
                           ('Requires peak', ('bPeakMakesValid', 'bRequiresPeak')), ('Cannot be built near Fresh Water', ('bNoFreshWater',)),
                           ('Carries', ('bCarriesIrrigation',)), ('Can be bombarded', ('bBombardable',))):
            g = any(l.startswith(word) for l in lines); fv = any(_flag(d, t) for t in tags)
            if g != fv: diff(r, '"%s"' % word, 'yes' if g else 'no', '%s %s' % ('/'.join(tags), 'set' if fv else 'not set'))
    o = dump.get('GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS') or _die('no option row in the dump')
    io.open(os.path.join(G['HERE'], 'r10_game_vs_files.txt'), 'w', encoding='utf-8', newline='\n').write(''.join(x + '\n' for x in GAME_VS_FILES) or 'none\n')
    return {'n': _h.escape(o[1]), 'help': ''.join('<p>%s</p>' % _h.escape(x.strip()) for x in o[2].split('\\n') if x.strip()), 'game': True}


def _button_png(G, path, out):
    """The game's own picture for a button path: the staged round-10 art, the mod's loose files, its FPKs, then BtS'."""
    if os.path.exists(out): return True
    import sys
    sys.path.insert(0, os.path.join(G['DEV'], 'art'))
    import fpk, ddsio
    rel = path.replace('\\', '/').strip()
    cand = [os.path.join(G['DEV'], 'staging', b, 'Assets', *rel.split('/')) for b in BATCHES] + [os.path.join(G['A'], *rel.split('/'))]
    data = None
    for c in cand:
        if os.path.isfile(c): data = open(c, 'rb').read(); break
    if data is None:
        if '_FPK' not in G:
            idx = {}
            for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK'):
                a = os.path.join(G['A'], n)
                if os.path.isfile(a):
                    for k, v in fpk.read_index(a).items(): idx[k] = (a, v)
            bts = os.path.dirname(os.path.dirname(G['MOD']))
            for a in (os.path.join(os.path.dirname(bts), 'Assets', 'Art0.FPK'),):
                if os.path.isfile(a):
                    for k, v in fpk.read_index(a).items(): idx.setdefault(k, (a, v))
            G['_FPK'] = idx
        hit = G['_FPK'].get(rel.lower())
        if hit: data = fpk.extract(hit[0], hit[1])
    if data is None:
        bts = os.path.dirname(os.path.dirname(G['MOD']))
        for base in (os.path.join(bts, 'Assets'), os.path.join(os.path.dirname(bts), 'Assets')):
            c = os.path.join(base, *rel.split('/'))
            if os.path.isfile(c): data = open(c, 'rb').read(); break
    if data is None: return False
    im, h = ddsio.load(data)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.convert('RGBA').resize((64, 64)).save(out)
    return True


def sheets(G):
    dev = G['DEV']; out = collections.OrderedDict(); S = G['strata']
    src = collections.OrderedDict()
    for a, cap in SHOTS:
        p = G['bench_out']('rc3_gfx8', 'shots', a + '.png')
        if not os.path.exists(p): _die('the game picture %s is missing' % p)
        src['r10_' + a] = p
    out['ig3'] = {'file': 'img/ig/3.webp', 'cell': [720, 405], 'cols': 2, 'ids': list(src), 'kind': 'ingame', 'q': 80, 'src': src, 'crop': list(SHOT_CROP)}
    S['shots'] = [{'id': 'r10_' + a, 'cap': cap} for a, cap in SHOTS]
    bsrc = collections.OrderedDict(); seen = {}
    cache = os.path.join(G['HERE'], 'r10_buttons')
    for r in S['rows']:
        if not r['btn']: FINDINGS.append('%s has no button in its art define' % r['id']); r['bt'] = None; continue
        key = re.sub(r'[^a-z0-9]+', '_', r['btn'].lower()).strip('_')
        if key not in seen:
            png = os.path.join(cache, key + '.png')
            if _button_png(G, r['btn'], png): seen[key] = png; bsrc['r10_' + key] = png
            else: seen[key] = None; FINDINGS.append('the button %s of %s was not found in the game\'s files' % (r['btn'], r['id']))
        r['bt'] = ('r10_' + key) if seen[key] else None
    out['bt0'] = {'file': 'img/bt/0.webp', 'cell': [64, 64], 'cols': 8, 'ids': list(bsrc), 'kind': 'button', 'src': bsrc}
    # what the page does not word, for CHECK_R10.md (check_r10.py quotes the file)
    io.open(os.path.join(G['HERE'], 'r10_findings.txt'), 'w', encoding='utf-8', newline='\n').write(
        ''.join(sorted(set(f + '\n' for f in FINDINGS))) or 'none\n')
    print('round 10: %d complementaries in %d families, %d marks; %d findings (r10_findings.txt)' % (S['counts']['comp'], S['counts']['families'], S['counts']['marks'], len(set(FINDINGS))))
    return out
