# -*- coding: utf-8 -*-
"""Round 13 "Deep Time" validator (tools, 2026-12-05): round 11's validator with round 13's facts, plus R13-*.

    python tools\\validate_r13.py HZ\\staging\\<B> [HZ\\staging\\<B2> ...]
    python tools\\validate_r13.py --rules          the rule table (R11-* and R13-*)

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR, 2 on bad usage.

What it is: tools\\validate_r11.py (the validator stack of rounds 1-11, judged against the game AS INSTALLED -
tools\\hz_refs_r11_installed.json, rebuilt after the round-12 install) run after tools\\r13_as_r11.py has given it
round 13's facts: registry content\\r13\\BATCHES_R13.tsv, cut-off column 34 (R11-CUT reads "column 35 or later"), no
technologies of its own. Round 13 adds the rules R13-* (DECISIONS_R13 5, 7, 11, 14): the Ice Age gate of Act I, the
epoch markers of Act II, stories through PythonCanDo on DT's API and never through plots, the one new terrain and its
art define, ASCII texts, the pack files, imports across batches, the story-pacer shift, the census name list.
Proof-only switches: HZ_STAGING (another staging root), HZ_R13_DIR (another content\\r13).
"""
import collections
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r13_as_r11   # noqa: E402  (first: hz_r11 carries round 13's registry and cut-off)
import hz_r11       # noqa: E402
import hz_r13       # noqa: E402
import validate_r11 as V11   # noqa: E402

HV, V7 = V11.HV, V11.V7
E, W, I = 'ERROR', 'WARN', 'INFO'
RULES13 = collections.OrderedDict()
RUN13 = {'notes': [], 'ice': 0, 'marks': 0, 'hooks': 0}
ICE = hz_r13.ICE_AGE_MARKER
EPOCH = hz_r13.EPOCH_MARKER_PREFIX
SEEN = 'BUILDING_HZ_MARK_SEEN_'         # decisions 11 + 15: "because it happened" - a YA gate as good as an epoch marker
CENSUS_NAMES = os.path.join(hz_r13.R13_DIR, 'research', 'candidate_names_r13.tsv')
CORE_OVERRIDES = {'EVENTTRIGGER_GLOBALWARMING': ('EventTriggerInfo', ('Assets', 'XML', 'Events', 'CIV4EventTriggerInfos.xml'))}
BUILDABLE = ('BuildingInfo', 'UnitInfo', 'ProjectInfo', 'BuildInfo', 'ImprovementInfo', 'CivicInfo', 'PromotionInfo',
             'SpecialistInfo', 'CorporationInfo', 'ReligionInfo')
PLOT_TRIGGER_TAGS = ('TerrainsRequired', 'FeaturesRequired', 'ImprovementsRequired', 'BonusesRequired', 'RoutesRequired',
                     'PlotType')


def rule(rid, level, text):
    RULES13[rid] = (level, text)
    V11.RULES[rid] = (level, text)


rule('R13-BASE', I, 'round 11\'s rules R11-* judge round 13 (tools/r13_as_r11.py): registry BATCHES_R13.tsv, cut-off '
     'column %d (R11-CUT: column %d or later), no round-13 technologies' % (hz_r13.CUTOFF_COLUMN, hz_r13.CUTOFF_COLUMN + 1))
rule('R13-ICE', E, 'DECISIONS_R13 11: every buildable entry of batch FD (building, unit, project, build, improvement, '
     'civic, promotion ...) is gated by %s (named in an AND-type Prereq list, or a Prereq OR list of nothing else) - the gate that keeps Act I inert in a game without the Ice Age '
     'record. Its R11-CUT / R11-GLOBAL lines are then not counted (the gate holds instead of the column)' % ICE)
rule('R13-EPOCH', E, 'DECISIONS_R13 11 + 15: every buildable entry of batch YA is gated by an epoch marker %s<id> or '
     '%s<id>: named in an AND-type Prereq list (PrereqInCityBuildings), or a Prereq OR list (PrereqOrBuildings) of such '
     'markers only; its technology is at column %d or later (R11-CUT)' % (EPOCH, SEEN, hz_r13.CUTOFF_COLUMN + 1))
rule('R13-STORY', E, 'DECISIONS_R13 11: every event trigger of round 13 has <PythonCanDo> naming a function DT adds '
     '(staging/DT/Python/wrappers_DT.py or _work/blocks) or the game already has; never bPickPlot 1 and no plot '
     'conditions (%s). A FD trigger with such a hook is not judged by R11-CUT (its hook reads the Ice Age record)'
     % ', '.join(PLOT_TRIGGER_TAGS))
rule('R13-TERR', E, 'DECISIONS_R13 7: TERRAIN_HZ_SHELF is the ONLY new terrain, staged by DT; its ArtDefineTag is a '
     'TerrainArtInfo DT stages; every texture path of that art define exists under Assets/art or is used by a live '
     'terrain art define (packed art); its LayerOrder is reported (WARN when another terrain has the same)')
rule('R13-ASCII', E, 'AGENT_RULES_R13 11: every byte of a staged XML file is ASCII; no "%" in a text except the '
     'game\'s own format codes (%s1, %d2, %D1, %F1 ... - CvWString::format arguments)')
rule('R13-OVR', E, 'DECISIONS_R13 12: the ONLY core entry a round-13 batch restates is %s, by DT: the live entry tag for '
     'tag plus a <PythonCanDo> naming a DT hook (a full copy, so merge or replace give the same). The base\'s lines on '
     'that entry (Type exists, prefix, defaults the live entry has too) are not counted' % ', '.join(sorted(CORE_OVERRIDES)))
rule('R13-PY', E, 'a Python file a round-13 batch stages is a pack file of tools/hz_r13.PACK_FILES (or a payload file '
     'of DT\'s core patch next to Python/), staged once')
rule('R13-IMP', W, 'a round-13 Python file imports a module that is a pack file of ANOTHER batch that is not in its '
     'hz_r13.NEEDS (e.g. DT importing DM\'s HzDeepTimeRules.py: Act II alone would lack it)')
rule('R13-SHIFT', E, 'a STORY_SHIFT = n in round-13 Python is not a shift an earlier round\'s story pacer takes (%s)'
     % ', '.join('%d %s' % kv for kv in sorted(hz_r13.STORY_SHIFTS_TAKEN.items())))
rule('R13-NEEDS', W, 'a staged round-13 batch whose hz_r13.NEEDS batch is not staged (gather / install refuse it)')
rule('R13-MARK', I, 'DT\'s marker buildings BUILDING_HZ_MARK_* (granted by HzDeepTime.py) have no technology: the '
     'base\'s "no <PrereqTech>" is not counted for them')
rule('R13-SPAWN', E, 'DECISIONS_R13 17: DT\'s zDepend_Horizons_DT_CIV4SpawnInfos.xml is exactly WA\'s Woolly Rhinoceros and '
     'Irish Elk rules restated whole + TERRAIN_HZ_SHELF (tools/r13_shelf_spawns.py check; a sparse or stale copy would '
     'replace WA\'s rule)')
rule('R13-COLON', E, 'DECISIONS_R13 34 c + 35, EVERY batch given (rounds 1-12 too): no ":" in a text the engine reads as a NAME - the <Description> (and '
     '<ShortDescription>, <Adjective>) of every info entry, which includes the option buttons of events: '
     'CvInfoBase::getDescription reads it through getObjectText (engine/c2c/Sources/CvInfos.cpp 116-125), which '
     'splits a text into forms at each ":", so the game shows only the part before it. Hints are read with getText '
     '(CvGameTextMgr.cpp 31361) and are not judged')
rule('R13-NAME', W, 'a staged display name equals a name of the census list content/r13/research/candidate_names_r13.tsv '
     'whose row lists live items (the census found near names in the game: compare by hand)')

_BaseReport = HV.Report
_hooks = []
_gates = {}
ROOTS = []          # the staged folders on the command line (main)
FORMAT_CODE = re.compile(rb'%[sdDfFSc]\d')


def resolve(f):
    """the real path of a file a message names (the base may pass a relative name)"""
    if f and os.path.isfile(f):
        return f
    base = os.path.basename(f or '')
    for r in ROOTS + [os.path.join(hz_r11.STAGING, b) for b in hz_r13.CODES]:
        for q in glob.glob(os.path.join(r, '**', base), recursive=True):
            return q
    return f


def dt_hooks():
    """function names DT's core patch adds (wrappers_DT.py in staging/DT/Python or staging/DT/_work/blocks)"""
    if not _hooks:
        out = set()
        for d in (os.path.join(hz_r11.STAGING, 'DT', 'Python'), os.path.join(hz_r11.STAGING, 'DT', '_work', 'blocks')):
            p = os.path.join(d, 'wrappers_DT.py')
            if os.path.isfile(p):
                out |= set(re.findall(r'(?m)^def\s+(\w+)\s*\(', io.open(p, encoding='latin-1').read()))
        _hooks.append(out)
    return _hooks[0]


def live_rei_defs():
    p = os.path.join(hz_r11.MOD, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
    return set(re.findall(r'(?m)^def\s+(\w+)\s*\(', io.open(p, encoding='latin-1').read())) if os.path.isfile(p) else set()


def marker_gated(e, prefixes):
    """True when entry e is gated by a marker whose Type starts with one of `prefixes`: named in an AND-type Prereq list
    (PrereqInCityBuildings ...), or a Prereq OR list (PrereqOrBuildings ...) whose EVERY value is such a marker (an OR
    with any other building would open the gate without the marker)"""
    groups = collections.OrderedDict()
    for pth, v in V11.leaves(e):
        if 'prereq' in pth.lower() and v:
            groups.setdefault(pth.split('/')[0], []).append(v)
    for key, vals in groups.items():
        hit = [v for v in vals if v.startswith(prefixes)]
        if 'prereqor' in key.lower().replace('_', ''):
            if vals and len(hit) == len(vals):
                return True
        elif hit:
            return True
    return False


def prereq_values(e):
    """values of every leaf whose path names a Prereq tag"""
    return set(v for pth, v in V11.leaves(e) if 'prereq' in pth.lower() and v)


def gate_of(f, t):
    """'ice' when the entry (file f, Type t) of a FD file names the Ice Age marker in a Prereq tag, 'hook' for a FD trigger
    with a DT hook in PythonCanDo, else None (cached per file)"""
    if f not in _gates:
        g = {}
        rf = resolve(f)
        b = V11.batch_of_file(f)
        if b in hz_r13.CODES and os.path.isfile(rf):
            for kind, t_, e in V11.entries_of(rf):
                if b == 'FD' and marker_gated(e, (ICE,)):
                    g[t_] = 'ice'
                elif kind == 'EventTriggerInfo' and V11.ctext(e, 'PythonCanDo') in dt_hooks():
                    g[t_] = 'hook'
        _gates[f] = g
    return _gates[f].get(t)


class Report13(_BaseReport):
    def _keep(self, level, f, entry, msg):
        k = super(Report13, self)._keep(level, f, entry, msg)
        if k is None:
            return None
        code = V11.batch_of_file(f)
        if code in hz_r13.CODES and not msg.startswith('R13-'):
            # R13-ICE: an Ice-Age-gated FD entry is exempt from the cut-off (the gate holds instead)
            if (msg.startswith('R11-CUT') or msg.startswith('R11-GLOBAL')) and gate_of(f, entry or ''):
                RUN13['ice'] += 1
                return None
            # R13-OVR: DT's restated core trigger is judged by R13-OVR (a copy of the live entry + its hook)
            if code == hz_r13.CORE_BATCH and (entry or '') in CORE_OVERRIDES:
                RUN13['ovr'] = RUN13.get('ovr', 0) + 1
                return None
            # R13-MARK: DT's hidden markers have no technology on purpose
            if msg == 'no <PrereqTech>' and (entry or '').startswith('BUILDING_HZ_MARK_'):
                RUN13['marks'] += 1
                return None
            m = re.match(r'^Python function (\w+) \(in <\w+>\) is neither', msg)
            if m and m.group(1) in dt_hooks():
                RUN13['hooks'] += 1
                return None
            # DT's Types (the shelf terrain, the markers) are shared by every round-13 batch BY DESIGN (decision 14:
            # FD / YA / NC ship only with DT - hz_r13.NEEDS); round 11's "only fixed Types are shared" does not apply
            if msg.startswith('R11-F4') and ('of round-11 batch %s:' % hz_r13.CORE_BATCH) in msg:
                RUN13['shared'] = RUN13.get('shared', 0) + 1
                return None
            # a module terrain art define IS loaded: CvXMLLoadUtilitySet.cpp 630 loads "CIV4ArtDefines_Terrain" through
            # LoadGlobalClassInfo, whose module search is modules\*_<root>.xml / the MLF list (1816-1875); R13-TERR
            # judges the file and the ArtDefineTag instead of the base
            if os.path.basename(f or '').lower().endswith('_civ4artdefines_terrain.xml') and \
                    msg.startswith('file name does not match any known kind'):
                RUN13['terrart'] = RUN13.get('terrart', 0) + 1
                return None
            if msg.startswith('unknown identifier ART_DEF_TERRAIN_') and 'in <ArtDefineTag>' in msg:
                RUN13['terrart'] = RUN13.get('terrart', 0) + 1
                return None
        return k


HV.Report = Report13
_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R13(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r13.py', '', 'TOOL FAULT in the round-13 checks (report to the tools agent): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all


def _norm(s):
    s = re.sub(r'<[^>]*>', '', s or '').strip().lower()
    return re.sub(r'[^a-z0-9]+', '', re.sub(r'^the\s+', '', s))


class R13(object):
    def __init__(self, ctx):
        self.ctx, self.rep = ctx, ctx.rep
        self.relname = getattr(ctx, 'relname', None) or (lambda p: p)
        self.roots = [os.path.abspath(r) for r in ctx.roots]
        self.codes = [os.path.basename(os.path.normpath(r)).upper() for r in self.roots]

    def err(self, path, t, msg):
        self.rep.err(self.relname(path), t, msg)

    def warn(self, path, t, msg):
        self.rep.warn(self.relname(path), t, msg)

    def run(self):
        for root, code in zip(self.roots, self.codes):
            # decision 35: R13-COLON is the general rule for EVERY batch on the command line (rounds 1-12 too - the
            # guard against a generator of an old batch writing a colon back), not only round 13's
            self.colon(root, code)
            if code not in hz_r13.CODES:
                continue
            self.needs(root, code)
            self.ascii(root, code)
            self.gates(root, code)
            self.terrain(root, code)
            self.python(root, code)
            if code == hz_r13.CORE_BATCH:
                self.spawns(root)
            self.names(root, code)

    def needs(self, root, code):
        for n in hz_r13.NEEDS.get(code, ()):
            if n not in self.codes and not hz_r13.staged(n):
                self.warn(root, code, 'R13-NEEDS %s needs %s, which is not staged (gather and install refuse %s alone)'
                          % (code, n, code))

    def ascii(self, root, code):
        for p in V11.game_files(root):
            raw = open(p, 'rb').read()
            bad = [i for i, c in enumerate(raw) if c > 127]
            if bad:
                line = raw[:bad[0]].count(b'\n') + 1
                self.err(p, '', 'R13-ASCII %d non-ASCII bytes, the first in line %d (write accented letters as '
                                '&#NNN; entities, plain quotes and dashes)' % (len(bad), line))
            if 'gametext' in os.path.basename(p).lower():
                for kind, t, e in V11.entries_of(p) or []:
                    pass
                for m in re.finditer(rb'<English>(.*?)</English>', raw, re.S):
                    if b'%' in FORMAT_CODE.sub(b'', m.group(1)):
                        self.err(p, '', 'R13-ASCII a "%%" in an English text (line %d): write "percent"'
                                 % (raw[:m.start()].count(b'\n') + 1))

    def gates(self, root, code):
        hooks = dt_hooks() | live_rei_defs()
        for p in V11.game_files(root):
            if 'gametext' in os.path.basename(p).lower():
                continue
            for kind, t, e in V11.entries_of(p):
                pv = prereq_values(e)
                marker = t.startswith('BUILDING_HZ_MARK_')
                if kind in BUILDABLE and not marker and not os.path.basename(p).lower().startswith('zdepend_'):
                    if code == 'FD' and not marker_gated(e, (ICE,)):
                        self.err(p, t, 'R13-ICE a FD %s is not gated by %s (an AND-type Prereq list, or an OR list of '
                                       'nothing else): Act I content must be inert in a game without the Ice Age record'
                                 % (kind, ICE))
                    if code == 'YA' and not marker_gated(e, (EPOCH, SEEN)):
                        self.err(p, t, 'R13-EPOCH a YA %s is not gated by an epoch marker %s<id> / %s<id> (an AND-type '
                                       'Prereq list, or an OR list of such markers only)' % (kind, EPOCH, SEEN))
                if t in CORE_OVERRIDES:
                    self.override(p, t, kind, e, code, hooks)
                    continue
                if kind == 'EventTriggerInfo':
                    pc = V11.ctext(e, 'PythonCanDo')
                    if not pc:
                        self.err(p, t, 'R13-STORY no <PythonCanDo>: a round-13 story is gated on DT\'s cached state')
                    elif pc not in hooks:
                        self.err(p, t, 'R13-STORY <PythonCanDo>%s</PythonCanDo> is neither a function of DT\'s '
                                       'wrappers_DT.py nor of the live CvRandomEventInterface.py' % pc)
                    if V11.ctext(e, 'bPickPlot') == '1':
                        self.err(p, t, 'R13-STORY bPickPlot 1: round-13 stories never pick plots (DECISIONS_R13 11)')
                    for tag in PLOT_TRIGGER_TAGS:
                        c = V11.child(e, tag)
                        if c is not None and (V11.kids(c) or V11.txt(c) not in ('', 'NONE', '-1')):
                            self.err(p, t, 'R13-STORY <%s> is a plot condition: round-13 stories never test terrain or '
                                           'plots (the module decides in PythonCanDo)' % tag)

    def override(self, p, t, kind, e, code, hooks):
        want_kind, rel = CORE_OVERRIDES[t]
        if code != hz_r13.CORE_BATCH or kind != want_kind:
            self.err(p, t, 'R13-OVR only DT restates the core %s %s' % (want_kind, t))
            return
        live = [x for x in V11.entries_of(os.path.join(hz_r11.MOD, *rel)) if x[1] == t]
        if not live:
            self.err(p, t, 'R13-OVR %s is not in the live %s any more' % (t, '/'.join(rel)))
            return
        ours = sorted((pth, v) for pth, v in V11.leaves(e) if not pth.endswith('PythonCanDo'))
        theirs = sorted((pth, v) for pth, v in V11.leaves(live[0][2]) if not pth.endswith('PythonCanDo'))
        if ours != theirs:
            extra = [x for x in ours if x not in theirs][:3]
            gone = [x for x in theirs if x not in ours][:3]
            self.err(p, t, 'R13-OVR differs from the live entry beyond <PythonCanDo>: added %s; missing %s' % (extra, gone))
        if V11.ctext(e, 'PythonCanDo') not in hooks:
            self.err(p, t, 'R13-OVR <PythonCanDo>%s</PythonCanDo> is not a DT hook' % V11.ctext(e, 'PythonCanDo'))
        RUN13['notes'].append('R13-OVR %s: the live entry + <PythonCanDo>%s</PythonCanDo>%s' % (
            t, V11.ctext(e, 'PythonCanDo'), '' if ours == theirs else ' - BUT it differs (error above)'))

    def spawns(self, root):
        import r13_shelf_spawns as SS
        mine = os.path.join(root, 'Modules', 'Horizons', os.path.basename(SS.OUT))
        if os.path.normcase(os.path.abspath(mine)) != os.path.normcase(os.path.abspath(SS.OUT)):
            return                      # a stand-in DT elsewhere: nothing to compare
        try:
            want = SS.expected()
        except SystemExit as e:
            self.err(mine, '', 'R13-SPAWN %s' % e)
            return
        have = io.open(mine, encoding='utf-8', newline='').read() if os.path.isfile(mine) else None
        if have != want:
            self.err(mine, '', 'R13-SPAWN %s - run python tools\\r13_shelf_spawns.py write'
                     % ('missing' if have is None else 'not WA\'s two rules + the shelf any more'))
        else:
            RUN13['notes'].append('R13-SPAWN DT restates WA\'s %s + TERRAIN_HZ_SHELF (current)' % ' '.join(SS.RULES))

    def terrain(self, root, code):
        arts = {}
        for p in V11.game_files(root):
            if p.lower().endswith('_civ4artdefines_terrain.xml'):
                for kind, t, e in V11.entries_of(p):
                    if kind == 'TerrainArtInfo':
                        arts[t] = (p, e)
        for p in V11.game_files(root):
            if not p.lower().endswith('_civ4terraininfos.xml'):
                continue
            for kind, t, e in V11.entries_of(p):
                if kind != 'TerrainInfo':
                    continue
                if t != hz_r13.SHELF_TERRAIN or code != hz_r13.CORE_BATCH:
                    self.err(p, t, 'R13-TERR a new terrain other than %s (or staged by %s, not DT): decision 7 allows one'
                             % (hz_r13.SHELF_TERRAIN, code))
                    continue
                tag = V11.ctext(e, 'ArtDefineTag')
                if tag not in arts:
                    self.err(p, t, 'R13-TERR ArtDefineTag %s is not a TerrainArtInfo staged by DT' % (tag or '(none)'))
                    continue
                self.terrain_art(arts[tag][0], tag, arts[tag][1])

    def terrain_art(self, p, t, e):
        live = os.path.join(hz_r11.MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Terrain.xml')
        live_txt = open(live, 'rb').read().decode('latin-1').lower() if os.path.isfile(live) else ''
        orders = re.findall(r'<layerorder>\s*(-?\d+)\s*</layerorder>', re.sub(r'<!--.*?-->', '', live_txt, flags=re.S))
        for pth, v in V11.leaves(e):
            if not v or not re.search(r'\.(dds|tga|bmp|nif)$', v, re.I):
                continue
            rp = v.replace('\\', '/')
            loose = os.path.isfile(os.path.join(hz_r11.MOD, 'Assets', *rp.split('/')))
            packed = None       # round 13 art (2026-12-05): a button build_art pack writes from DT's request table
            m = re.match(r'^art/interface/buttons/horizons/([a-z0-9_]+)\.dds$', rp.lower())
            if m and not loose:
                req = os.path.join(hz_r11.MOD, 'HorizonsDev', 'staging', hz_r13.CORE_BATCH, 'art_%s.tsv' % hz_r13.CORE_BATCH)
                rows = open(req, encoding='utf-8').read().splitlines() if os.path.isfile(req) else []
                packed = any(r.split('\t')[:2] == [m.group(1), 'icon'] for r in rows)
                if packed and not os.path.isfile(os.path.join(hz_r11.MOD, 'HorizonsDev', 'art', 'prod', 'icon', m.group(1) + '.png')):
                    self.warn(p, t, 'R13-TERR <%s>%s: requested in art_%s.tsv, master not promoted yet (pack --standins '
                              'only)' % (pth, v, hz_r13.CORE_BATCH))
            if not loose and not packed and rp.lower() not in live_txt.replace('\\', '/'):
                self.err(p, t, 'R13-TERR <%s>%s: neither a file under Assets, a picture of art_%s.tsv nor used by a live '
                         'terrain art define' % (pth, v, hz_r13.CORE_BATCH))
        lo = V11.ctext(e, 'LayerOrder')
        if lo and lo in orders:
            self.warn(p, t, 'R13-TERR LayerOrder %s is also a live terrain\'s (blend order ties): picture probe' % lo)
        RUN13['notes'].append('R13-TERR %s: LayerOrder %s; live LayerOrders %s' % (t, lo or '(none)', ' '.join(sorted(set(orders), key=int))))

    def python(self, root, code):
        owner = dict((rel.split('/')[-1][:-3], b) for rel, b in hz_r13.PACK_FILES.items())
        for sub in (('Python',), ('Assets', 'Python')):
            d = os.path.join(root, *sub)
            for base, dirs, files in os.walk(d):
                dirs[:] = [x for x in dirs if x != '__pycache__']
                for f in files:
                    if not f.lower().endswith('.py'):
                        continue
                    full = os.path.join(base, f)
                    src = io.open(full, encoding='latin-1').read()
                    payload = sub == ('Python',) and os.path.normcase(base) == os.path.normcase(d)
                    rel = 'Python/' + os.path.relpath(full, d).replace(os.sep, '/')
                    if not payload:
                        if hz_r13.PACK_FILES.get(rel) != code and hz_r13.SOURCE_OF.get(rel) != code:
                            self.err(full, '', 'R13-PY %s is not a pack file of %s in tools/hz_r13.PACK_FILES' % (rel, code))
                        try:
                            hz_r13.pack_source(code, rel)
                        except SystemExit as e:
                            self.err(full, '', 'R13-PY %s' % e)
                    lines = src.splitlines()
                    for li, ln_ in enumerate(lines):
                        mm = re.match(r'^(\s*)(?:import|from)\s+(Hz\w+)', ln_)
                        if not mm:
                            continue
                        mod, ind = mm.group(2), len(mm.group(1).expandtabs(4))
                        b = owner.get(mod)
                        if not b or b == code or b in hz_r13.NEEDS.get(code, ()):
                            continue
                        guarded = False
                        for k in range(li - 1, max(-1, li - 6), -1):
                            prev = lines[k]
                            if not prev.strip():
                                continue
                            if prev.strip() == 'try:' and len(prev.expandtabs(4)) - len(prev.expandtabs(4).lstrip()) < ind:
                                guarded = True
                                break
                            if len(prev.expandtabs(4)) - len(prev.expandtabs(4).lstrip()) < ind:
                                break
                        if guarded:
                            RUN13['notes'].append('R13-IMP %s (%s) imports %s of %s inside try: - without %s it must '
                                                  'degrade, not fail (read the except branch)' % (
                                                      os.path.basename(full), code, mod, b, b))
                            continue
                        if True:
                            self.warn(full, '', 'R13-IMP imports %s, a pack file of %s - %s does not need %s '
                                                '(hz_r13.NEEDS): an act without %s lacks it' % (mod, b, code, b, b))
                    for m in re.finditer(r'(?m)^\s*STORY_SHIFT\s*=\s*(\d+)', src):
                        n = int(m.group(1))
                        if n in hz_r13.STORY_SHIFTS_TAKEN:
                            self.err(full, '', 'R13-SHIFT STORY_SHIFT = %d is taken by %s (free: %s)' % (
                                n, hz_r13.STORY_SHIFTS_TAKEN[n],
                                ' '.join(str(x) for x in range(8) if x not in hz_r13.STORY_SHIFTS_TAKEN)))

    NAME_TAGS = ('Description', 'ShortDescription', 'Adjective')
    _texts = None

    def all_texts(self):
        """{TXT_KEY: English} of every staged round-13 batch and of the folders on the command line."""
        if R13._texts is None:
            R13._texts = {}
            dirs = [os.path.join(hz_r13.S, 'staging', b) for b in hz_r13.CODES] + list(self.roots)
            for d in dirs:
                for f in glob.glob(os.path.join(d, '**', '*.xml'), recursive=True):
                    if 'gametext' not in os.path.basename(f).lower() or os.sep + '_' in os.path.relpath(f, d):
                        continue
                    raw = open(f, 'rb').read().decode('latin-1')
                    for m in re.finditer(r'<Tag>\s*(\w+)\s*</Tag>\s*<English>(.*?)</English>', raw, re.S):
                        R13._texts[m.group(1)] = m.group(2)
        return R13._texts

    def colon(self, root, code):
        for p, t, msg in colon_hits(root, self.all_texts()):
            self.err(p, t, msg)

    def names(self, root, code):
        rows = hz_r11.read_tsv(CENSUS_NAMES) or []
        cand = dict((_norm(r.get('candidate')), r) for r in rows if (r.get('items') or '').strip())
        if not cand:
            return
        for p in V11.game_files(root):
            if 'gametext' not in os.path.basename(p).lower():
                continue
            raw = open(p, 'rb').read().decode('latin-1')
            for m in re.finditer(r'<Tag>\s*(\w+)\s*</Tag>\s*<English>(.*?)</English>', raw, re.S):
                key, en = m.group(1), m.group(2)
                if re.search(r'_(PEDIA|HELP|STRATEGY|TEXT|QUOTE)$', key):
                    continue
                r = cand.get(_norm(en))
                if r:
                    self.warn(p, key, 'R13-NAME "%s" is a census candidate with near live items: %s'
                              % (en.strip(), (r.get('items') or '')[:160]))


def colon_hits(root, tx):
    """R13-COLON over one batch folder: [(file, Type, message)] (tx: {TXT_KEY: English})"""
    out = []
    for p in V11.game_files(root):
        if 'gametext' in os.path.basename(p).lower():
            continue
        for kind, t, e in V11.entries_of(p):
            if kind == 'HintInfo':
                continue
            for c in V11.kids(e):
                tag = V11.ln(c)
                if tag not in R13.NAME_TAGS:
                    continue
                key = (c.text or '').strip()
                en = tx.get(key, key if not key.startswith('TXT_KEY_') else '')
                # a colon inside a markup tag ([PARAGRAPH:1]) is not judged: the core's own quest events carry
                # it in 18 Descriptions (Assets/XML/Events) - whether getObjectText splits there is UNVERIFIED
                if ':' in re.sub(r'\[[^\]]*\]', '', en):
                    out.append((p, t, 'R13-COLON <%s>%s reads "%s": the game shows only "%s" (use a dash)'
                                % (tag, key, en.strip()[:90], en.split(':')[0].strip())))
    return out


def colon_all(roots):
    """decision 35: R13-COLON alone over EVERY staged batch (rounds 1-13; the other rules judge a batch only against
    its own round). The guard against an old batch's generator writing a colon back when re-run."""
    if not roots:
        st = os.path.join(hz_r13.S, 'staging')
        roots = [os.path.join(st, b) for b in sorted(os.listdir(st)) if os.path.isdir(os.path.join(st, b, 'XML')) or
                 os.path.isdir(os.path.join(st, b, 'Assets'))]
    tx = {}
    for d in roots:
        for f in glob.glob(os.path.join(d, '**', '*.xml'), recursive=True):
            if 'gametext' not in os.path.basename(f).lower() or os.sep + '_' in os.path.relpath(f, d):
                continue
            raw = open(f, 'rb').read().decode('latin-1')
            for m in re.finditer(r'<Tag>\s*(\w+)\s*</Tag>\s*<English>(.*?)</English>', raw, re.S):
                tx[m.group(1)] = m.group(2)
    n = 0
    for d in roots:
        for p, t, msg in colon_hits(d, tx):
            n += 1
            print('  ERROR [%s] %s %s' % (os.path.basename(d), t, msg))
    print('== R13-COLON over %d staged batches: %d name texts with a colon outside markup' % (len(roots), n))
    print('ERRORS: %d' % n)
    return 1 if n else 0


def main(argv):
    if '--colon-all' in argv:
        return colon_all([os.path.abspath(a) for a in argv if not a.startswith('--')])
    if '--rules' in argv:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        print(V11.rules_text())
        return 0
    print('== round 13: validate_r11.py with round 13\'s facts (tools/r13_as_r11.py: %s, cut-off column %d, no '
          'technologies of its own) + the R13-* rules' % (os.path.relpath(hz_r13.REGISTRY, hz_r11.HZ), hz_r11.CUTOFF))
    ROOTS[:] = [os.path.abspath(a) for a in argv if not a.startswith('--')]
    rc = V11.main(argv)
    for n in RUN13['notes']:
        print('round 13 note: ' + n)
    if RUN13['ice']:
        print('round 13 note: R13-ICE / R13-STORY %d cut-off lines not counted: FD entries gated by the Ice Age marker, triggers gated by a DT hook' % RUN13['ice'])
    if RUN13['marks']:
        print('round 13 note: R13-MARK %d marker buildings without a technology not counted' % RUN13['marks'])
    if RUN13.get('ovr'):
        print('round 13 note: %d base lines on the restated core trigger not counted (R13-OVR judges it)' % RUN13['ovr'])
    if RUN13.get('shared'):
        print('round 13 note: %d R11-F4 lines on the shared Types (terrain, markers) not counted' % RUN13['shared'])
    if RUN13.get('terrart'):
        print('round 13 note: %d base lines on the module terrain art define not counted (loaded: CvXMLLoadUtilitySet.cpp '
              '630; R13-TERR judges it)' % RUN13['terrart'])
    if RUN13['hooks']:
        print('round 13 note: %d Python hooks are added by DT\'s core patch (wrappers_DT.py) - known' % RUN13['hooks'])
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
