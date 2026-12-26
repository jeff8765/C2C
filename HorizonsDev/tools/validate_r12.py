# -*- coding: utf-8 -*-
"""Round 12 "Worldwright" validator (r12-tools, 2026-12-01): round 11's validator with round 12's facts, plus R12-*.

    python tools\\validate_r12.py HZ\\staging\\<B> [HZ\\staging\\<B2> ...]
    python tools\\validate_r12.py --rules          the rule table (round 11's R11-* and round 12's R12-*)

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR, 2 on bad usage.

What it is: tools\\validate_r11.py (the whole validator stack of rounds 1-11, judged against the game AS INSTALLED -
tools\\hz_refs_r11_installed.json, rebuilt after the round-11 install) run in this process after tools\\r12_as_r11.py
has given it round 12's facts: the registry content\\r12\\BATCHES_R12.tsv, the cut-off column 26 (DECISIONS_R12 6;
every R11-CUT line therefore reads "column 27 or later"), the technologies of content\\r12\\plan\\techs.tsv (+ the
weave output's bGlobal flags). Its messages keep their R11-* names: they are round 11's rules applied to round 12.
Round 12 adds (table RULES12 below): the build tags of engine rebuilt15, the module GlobalDefines file, the
"no new ordinary per-city building" rule with its waiver line, the model tables of Act II, the Python batches.
Proof-only switches: HZ_STAGING (another staging root), HZ_R12_DIR (another content\\r12).
"""
import collections
import glob
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r12_as_r11   # noqa: E402  (first: hz_r11 carries round 12's registry, plan and cut-off)
import hz_r11       # noqa: E402
import hz_r12       # noqa: E402
import validate_r11 as V11   # noqa: E402

HV, V7 = V11.HV, V11.V7
E, W, I = 'ERROR', 'WARN', 'INFO'
RULES12 = collections.OrderedDict()


def rule(rid, level, text):
    RULES12[rid] = (level, text)
    V11.RULES[rid] = (level, text)


rule('R12-BASE', I, 'round 11\'s rules R11-* judge round 12 (tools/r12_as_r11.py): registry BATCHES_R12.tsv, cut-off '
     'column %d (R11-CUT: column %d or later), technologies of content/r12/plan/techs.tsv' % (hz_r12.CUTOFF_COLUMN,
                                                                                        hz_r12.CUTOFF_COLUMN + 1))
rule('R12-TAG', E, 'ENGINE_BUILD_R15.md 3: <PlotTypeChange> (PLOT_LAND | PLOT_HILLS | PLOT_OCEAN) and <iRiverChannel> (1) '
     'only in a BuildInfo, at most one of them per build, in the schema\'s place (right after FeatureChange: before '
     'PlaceBonusTypes, EntityEvent ...); a PLOT_OCEAN build needs a fresh-water TerrainChange (TERRAIN_LAKE_SHORE); a '
     'build with either tag needs batch KA staged (its schema lines) and engine rebuilt15')
rule('R12-GD', E, 'a module GlobalDefines file (Horizons_<B>_GlobalDefines.xml - no "_CIV4" in the name: the loader '
     'matches "globaldefines.xml", CvXMLLoadUtilitySetMod.cpp 296-303) holds <Civ4Defines><Define><DefineName> + '
     '<iDefineIntVal> rows of names the engine reads (%s; DECISIONS_R12 11.2), each once, a whole number >= 0'
     % ', '.join('%s %d' % kv for kv in sorted(hz_r12.GLOBAL_DEFINES.items())))
rule('R12-PCB', E, 'DECISIONS_R12 1 / the guide: no new ORDINARY per-city building (a new BuildingInfo with iCost > 0 that '
     'is neither a World Wonder - iMaxGlobalInstances 1 - nor a National Wonder - iMaxPlayerInstances / '
     'iMaxTeamInstances 1) unless a line "WAIVER <BUILDING_TYPE>: <why a system needs it>" stands in a notes file of '
     'the batch (staging/<B>/_work/*.md or notes_<B>.md); hidden marker buildings (iCost -1, never built) are not ordinary')
rule('R12-MOD', E, 'Act II: a model table staging/<B>/_work/models_<B>.tsv is read by art/build_art.skyline_models: every '
     'row accepted (lot 2x2 / 3x3 / 4x4, scale > 0, NIF + DDS staged), its building installed or staged, no building in '
     'two model batches')
rule('R12-PY', E, 'a Python file a round-12 batch stages (staging/<B>/Python or staging/<B>/Assets/Python) is a pack file '
     'of tools/hz_r12.PACK_FILES (else gather refuses it) and is not staged twice')
rule('R12-HOOK', I, 'a Python hook (PythonCanDo ...) that a round-12 TOOLS-side core patch adds (tools/hz_r12.TOOL_PATCHES '
     'payload wrappers_<B>.py, e.g. KP\'s hzWorldwrightStoryTurn for KE) is known; KE ships only with KP (hz_r12.NEEDS)')
rule('R12-FEAT', I, 'round 6\'s natural-wonder NAMING rules (FEATURE_PLATY_HZ_NW_<NAME> and the text / art names derived '
     'from it) and the start-position rule (food + production >= 1, else normalizeRemoveBadFeatures deletes it - a map '
     'generation step; stage features are placed later by the process) are not applied to round 12\'s FEATURE_HZ_* '
     'stage features (plain features of the Sol process); every other feature rule (iAppearance -1 against the map '
     'generator\'s normalizeAddExtras ...) stays')
rule('R12-MARK', I, 'KB\'s marker buildings BUILDING_HZ_MARK_* (iCost -1, granted by HzWorldwright.py, visible in the Pedia - '
     'DECISIONS_R12 17) have no technology: the base\'s "no <PrereqTech>" is not counted for them')
rule('R12-ART', E, 'DECISIONS_R12 21: an improvement art define may draw a model the batch itself delivers under '
     'staging/<B>/Assets/art (KA\'s canal tiles and variants) instead of copying a live define - the file must exist there '
     'and pass art3d/nifkit.py verify; any other art define of a round-12 batch that names a Horizons model (KS\'s '
     'feature varieties, unit re-skins) gets the same file check. Improvements stay PRIMARY; R10-K1 (KFM rule) as before')
rule('R12-VAR', I, 'DECISIONS_R12 21: a graphical-only improvement (bGraphicalOnly 1) named <BASE>_<SUFFIX> whose '
     'Description is its base\'s text key (KA\'s canal variants _NS / _EW) shares the base\'s English name on purpose: the '
     'base\'s "English name is also used by" is not counted against the base or a sibling variant')
rule('R12-REPEAT', I, 'a tag the schema lets repeat inside an entry (FeatureVariety: KS\'s three varieties per stage '
     'feature, the live Cactus has three) is not counted by the base\'s "tag appears N times in one entry"')
rule('R12-ACT', W, 'a module file of an Act II or Act III batch (they install without the Act I tech unit and engine) that '
     'names a round-12 technology or uses a build tag of rebuilt15')

SCHEMA_ORDER_AFTER = ('PlaceBonusTypes', 'EntityEvent', 'FeatureStructs', 'TerrainStructs', 'HotKey', 'bAltDown',
                      'bShiftDown', 'bCtrlDown', 'iHotKeyPriority', 'Button')
FRESH_TERRAINS = ('TERRAIN_LAKE_SHORE',)
RUN12 = {'notes': []}

# ---- teach the base: the two tags are read by rebuilt15 (CvBuildInfo::read, ENGINE_BUILD_R15.md E4 / E5)
HV.ENGINE_OK.setdefault('BuildInfo', set()).update(hz_r12.BUILD_TAGS)
# the canal carrier of engine rebuilt15 E6: CvImprovementInfo::read reads bCanMoveSeaUnits (c2cbuild14
# CvImprovementInfo.cpp 924, copied on merge 1153); no live improvement uses it, so the base's "used twice" rule fires
HV.ENGINE_OK.setdefault('ImprovementInfo', set()).add('bCanMoveSeaUnits')
HV.ENGINE_TYPES.update(('PLOT_LAND', 'PLOT_HILLS', 'PLOT_OCEAN'))

_prev_global = V11.global_techs


def global_techs():
    """round 11's set + the bGlobal technologies of the round-12 weave output"""
    out = set(_prev_global())
    for f in glob.glob(os.path.join(r12_as_r11.WEAVE12, '*TechInfos*.xml')):
        for kind, t, e in V11.entries_of(f):
            if kind == 'TechInfo' and V11.ctext(e, 'bGlobal') == '1':
                out.add(t)
    return out


V11.global_techs = global_techs


def part_b(roots):
    """round 11's part B (tools/validate_r10_layers.py on folders with improvements or builds) with --r12: its REF check
    knows the round-12 technologies too"""
    import subprocess
    sel = [r for r in roots if any(re.search(r'_CIV4(Improvement|Build)Infos\.xml$', os.path.basename(p), re.I)
                                   for p in V11.game_files(r))]
    if not sel:
        print('\n== part B: no improvements or builds staged - tools/validate_r10_layers.py not needed')
        return 0, 0
    print('\n== part B: tools/validate_r10_layers.py --r11 --r12 (C1-C4) on %s' % ' '.join(os.path.basename(r) for r in sel))
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'validate_r10_layers.py'), '--r11', '--r12'] +
                       [os.path.abspath(x) for x in sel], capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (r.stdout or '') + (r.stderr or '')
    print(out.rstrip())
    m = re.search(r'ERRORS: (\d+), WARNINGS: (\d+)', out)
    return (int(m.group(1)), int(m.group(2))) if m else (1, 0)


V11.part_b = part_b

_nif_ok = {}


def own_model(root, nif):
    """(the file under <root>/Assets, problem or '') when art path `nif` ('Art/...nif') is delivered by the batch itself,
    else (None, ''). The model must pass art3d/nifkit.py verify (its textures beside it included)."""
    if not nif or not nif.lower().endswith('.nif'):
        return None, ''
    p = os.path.join(root, 'Assets', *nif.replace('\\', '/').split('/'))
    if not os.path.isfile(p):
        alt = os.path.join(root, 'Assets', 'art', *nif.replace('\\', '/').split('/')[1:])     # Art/ vs art/
        if not os.path.isfile(alt):
            return None, ''
        p = alt
    if p not in _nif_ok:
        try:
            sys.path.insert(0, os.path.join(hz_r11.HZ, 'art3d'))
            import logging
            logging.getLogger('pyffi').setLevel(logging.CRITICAL)
            import nifkit
            nifkit.verify(p)
            _nif_ok[p] = ''
        except BaseException as e:
            _nif_ok[p] = 'nifkit verify: %s' % str(e).replace('\n', ' ')[:200]
    return p, _nif_ok[p]


def part_c(roots):
    """round 11's part C with the round-12 exemption R12-ART (decision 21): an improvement art define whose NIF is a
    model the batch itself delivers under staging/<B>/Assets/art (KA's canal tiles and their _NS / _EW variants) is
    accepted when that file exists and passes art3d/nifkit.py verify; every other define is judged by R11-ART as before
    (a tag-for-tag copy of a live one, or a live one). Feature / other art defines of round-12 batches that name a
    model of the batch get the same file check (KS's stage features and their varieties). Then R10-K1 (KFM rule)."""
    sel = [r for r in roots if any(re.search(r'_CIV4(ImprovementInfos|ArtDefines_\w+)\.xml$', os.path.basename(p), re.I)
                                   for p in V11.game_files(r))]
    if not sel:
        print('\n== part C: no improvements or art defines staged - R11-ART, R12-ART and the KFM rule not needed')
        return 0
    print('\n== part C: R11-ART / R12-ART (primary improvements; art defines copied from a live donor or a model the '
          'batch delivers) on %s' % ' '.join(os.path.basename(r) for r in sel))
    live = V11.live_improvement_art()
    by_seq = {}
    for t, (seq, f) in live.items():
        by_seq.setdefault(seq, []).append(t)
    ne = 0
    for r in sel:
        staged_art, imps, others = {}, [], []
        for p in V11.game_files(r):
            if os.path.basename(p).lower().startswith('zdepend_'):
                continue
            for kind, t, e in V11.entries_of(p):
                if kind == 'ImprovementArtInfo':
                    staged_art[t] = e
                elif kind == 'ImprovementInfo':
                    imps.append((t, e, p))
                elif kind.endswith('ArtInfo'):
                    others.append((kind, t, e))
        for t, e, p in imps:
            if V11.ctext(e, 'bSecondaryLayer') == '1':
                ne += 1
                print('  ERROR [%s] R11-ART a complementary (bSecondaryLayer) improvement: round 12 adds PRIMARY '
                      'improvements only' % t)
            art = V11.ctext(e, 'ArtDefineTag')
            if not art:
                ne += 1
                print('  ERROR [%s] R11-ART no <ArtDefineTag>' % t)
                continue
            if art in staged_art:
                nif = V11.ctext(staged_art[art], 'NIF')
                own, prob = own_model(r, nif)
                if own:
                    if prob:
                        ne += 1
                        print('  ERROR [%s] R12-ART %s names the batch\'s own model %s, which fails: %s' % (t, art, nif, prob))
                    else:
                        print('  ok    [%s] R12-ART %s draws the batch\'s own model %s (present, nifkit verify ok)' % (t, art, nif))
                    continue
                if nif and '/horizons/' in nif.replace('\\', '/').lower():
                    ne += 1
                    print('  ERROR [%s] R12-ART %s names a Horizons model %s that the batch does not deliver under '
                          'Assets\\art' % (t, art, nif))
                    continue
                seq = V11._art_seq(staged_art[art])
                donors = sorted(by_seq.get(seq, []))
                if donors:
                    print('  ok    [%s] %s = %s tag for tag (Type and Button aside; %s)' % (t, art, donors[0], live[donors[0]][1]))
                else:
                    ne += 1
                    print('  ERROR [%s] R11-ART art define %s is no tag-for-tag copy of any live improvement art define '
                          'and draws no model the batch delivers' % (t, art))
            elif art in live:
                print('  ok    [%s] uses the live art define %s itself' % (t, art))
            else:
                ne += 1
                print('  ERROR [%s] R11-ART art define %s is neither staged in %s nor live' % (t, art, os.path.basename(r)))
        for kind, t, e in others:
            # every NIF / ModelFile below the entry (a feature's FeatureVariety / ArtRef rows included)
            for d in e.iter():
                if not isinstance(d.tag, str) or V11.ln(d) not in ('NIF', 'ModelFile'):
                    continue
                nif = (d.text or '').strip()
                if not nif or '/horizons/' not in nif.replace('\\', '/').lower():
                    continue
                own, prob = own_model(r, nif)
                if not own:
                    ne += 1
                    print('  ERROR [%s] R12-ART a %s names the Horizons model %s, which the batch does not deliver under '
                          'Assets\\art' % (t, kind, nif))
                elif prob:
                    ne += 1
                    print('  ERROR [%s] R12-ART %s model %s fails: %s' % (t, kind, nif, prob))
                else:
                    print('  ok    [%s] R12-ART %s draws the batch\'s own model %s (nifkit verify ok)' % (t, kind, nif))
    print('part C (R11-ART / R12-ART): ERRORS %d' % ne)
    print('\n== part C: R10-K1 the KFM rule of decision 40 (the plot-art file generated now, the art-define overrides applied)')
    try:
        ek = V11.V10.part_c()
    except Exception as e:
        print('  ERROR R10-K1 the KFM rule could not run: %s' % e)
        ek = 1
    return ne + ek


V11.part_c = part_c

_BaseReport = HV.Report
_r12_hooks = []


def r12_hooks():
    """{function: batch} of the wrappers a round-12 TOOLS-side core patch adds to CvRandomEventInterface.py (KP's
    hzWorldwrightStoryTurn - staging/<B>/Python/wrappers_<B>.py): the base only tries STAGED scripts on a scratch copy"""
    if not _r12_hooks:
        out = {}
        for b in hz_r12.TOOL_PATCHES:
            for f in hz_r12.PATCH_PAYLOAD.get(b, ()):
                p = os.path.join(hz_r11.STAGING, b, 'Python', f)
                if f.endswith('.py') and os.path.isfile(p):
                    for name in re.findall(r'(?m)^def\s+(\w+)\s*\(', io.open(p, encoding='latin-1').read()):
                        out[name] = b
        _r12_hooks.append(out)
    return _r12_hooks[0]


REPEATABLE = ('FeatureVariety',)       # CvFeatureInfo reads every <FeatureVariety> (schema maxOccurs *); live Cactus: 3
_impr = {}


def r12_improvements():
    """{improvement Type: (Description key, bGraphicalOnly)} of the round-12 batches' staged improvement files"""
    if not _impr:
        _impr[None] = None
        for b in hz_r12.CODES:
            for p in glob.glob(os.path.join(hz_r11.STAGING, b, 'Modules', 'Horizons', '*ImprovementInfos*.xml')):
                if os.path.basename(p).lower().startswith('zdepend_'):
                    continue
                for kind, t, e in V11.entries_of(p):
                    if kind == 'ImprovementInfo':
                        _impr[t] = (V11.ctext(e, 'Description'), V11.ctext(e, 'bGraphicalOnly') == '1')
    return _impr


def variant_base(t):
    """The base Type of a graphical-only variant that reuses the base's text key (KA's canal variants _NS / _EW,
    DECISIONS_R12 21), else None"""
    imp = r12_improvements()
    if t not in imp or not imp[t][1]:
        return None
    base = t.rsplit('_', 1)[0]
    return base if base in imp and imp[base][0] == imp[t][0] else None


class Report12(_BaseReport):
    def _keep(self, level, f, entry, msg):
        k = super(Report12, self)._keep(level, f, entry, msg)
        if k is None:
            return None
        # R12-REPEAT: tags the schema lets repeat in an entry (a feature's <FeatureVariety>: the live Cactus has three)
        m = re.match(r'^tag <(\w+)> appears \d+ times in one entry$', msg)
        if m and m.group(1) in REPEATABLE and V11.batch_of_file(f) in hz_r12.CODES:
            RUN12['repeat'] = RUN12.get('repeat', 0) + 1
            return None
        # R12-VAR (decision 21): a graphical-only variant improvement (<BASE>_NS / _EW) shares its base's name on purpose
        m = re.match(r'^English name ".*" is also used by (\w+)', msg)
        if m and variant_base(entry or ''):
            other = m.group(1)
            if other == variant_base(entry) or variant_base(other) == variant_base(entry):
                RUN12['variants'] = RUN12.get('variants', 0) + 1
                return None
        # R12-MARK: KB's hidden marker buildings (BUILDING_HZ_MARK_*, iCost -1, granted by HzWorldwright.py - R11-CUT's X2
        # exemption) have no technology on purpose
        if msg == 'no <PrereqTech>' and (entry or '').startswith('BUILDING_HZ_MARK_') and V11.batch_of_file(f) in hz_r12.CODES:
            RUN12['marks'] = RUN12.get('marks', 0) + 1
            return None
        m = re.match(r'^Python function (\w+) \(in <\w+>\) is neither', msg)
        if m and m.group(1) in r12_hooks():
            RUN12['hooks'] = RUN12.get('hooks', 0) + 1
            return None
        # R12-FEAT: round 6's NAMING rules for natural wonders (FEATURE_PLATY_HZ_NW_<NAME>, its text / art names) do not
        # apply to round 12's stage features (KS: plain features the terraforming process places); its other feature
        # rules (iAppearance -1 against normalizeAddExtras, art, yields) stay
        # (coordinator 2026-12-01: round 6's natural-wonder rules apply only to Types with _PLATY_ - every message of
        # those rules on a FEATURE_HZ_ stage feature is dropped, EXCEPT iAppearance -1, which guards any new feature
        # against the map generator's normalizeAddExtras)
        if (entry or '').startswith('FEATURE_HZ_') and '_PLATY_' not in (entry or '') and \
                V11.batch_of_file(f) in hz_r12.CODES and 'iAppearance' not in msg and (
                msg.startswith('Type must start with FEATURE_PLATY_HZ_') or msg.startswith('Type must be FEATURE_PLATY_HZ_NW_')
                or 'the naming rule (ROUND6_GUIDE) needs' in msg or 'natural wonder' in msg or 'ROUND6_GUIDE' in msg
                or 'for space wonders' in msg or msg.startswith('<iMovement> should be') or
                (msg.startswith('food + production yield must be at least 1') and 'normalizeRemoveBadFeatures' in msg)):
            RUN12['feat'] = RUN12.get('feat', 0) + 1
            return None
        # a module GlobalDefines file is no info file: R12-GD judges it (the base knows no such kind)
        if os.path.basename(f or '').lower().endswith('globaldefines.xml') and not msg.startswith('R12-'):
            RUN12['gd_dropped'] = RUN12.get('gd_dropped', 0) + 1
            return None
        return k


HV.Report = Report12

_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R12(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r12.py', '', 'TOOL FAULT in the round-12 checks (report to the tools engineer): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all


class R12(object):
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
            if code not in hz_r12.CODES:
                continue
            self.tags(root, code)
            self.defines(root, code)
            self.ordinary(root, code)
            self.models(root, code)
            self.python(root, code)

    # ------------------------------------------------------------------ R12-TAG, R12-ACT
    def tags(self, root, code):
        ka = code == 'KA' or 'KA' in self.codes or os.path.isdir(os.path.join(hz_r11.STAGING, 'KA', 'Modules'))
        plan = set(hz_r11.load_tech_plan()[0])
        for p in V11.game_files(root):
            fn = os.path.basename(p).lower()
            if 'gametext' in fn:
                continue
            for kind, t, e in V11.entries_of(p):
                names = [V11.ln(c) for c in V11.kids(e)]
                has = [x for x in hz_r12.BUILD_TAGS if x in names]
                if hz_r12.ACT_OF.get(code) in ('II', 'III'):
                    used = set(re.findall(r'TECH_[A-Z0-9_]+', ' '.join(v for pth, v in V11.leaves(e)))) & plan
                    if used or has:
                        self.warn(p, t, 'R12-ACT an Act %s batch names %s - it installs without the Act I tech unit '
                                  'and engine' % (hz_r12.ACT_OF[code], ', '.join(sorted(used) + has)))
                if not has:
                    for c in V11.kids(e):
                        for d in c.iter():
                            if isinstance(d.tag, str) and V11.ln(d) in hz_r12.BUILD_TAGS:
                                self.err(p, t, 'R12-TAG <%s> inside <%s>: only a direct child of a BuildInfo' % (V11.ln(d), V11.ln(c)))
                    continue
                if kind != 'BuildInfo':
                    self.err(p, t, 'R12-TAG <%s> in a %s: only a BuildInfo carries it' % (has[0], kind))
                    continue
                if len(has) > 1:
                    self.err(p, t, 'R12-TAG a build carries both PlotTypeChange and iRiverChannel (the engine applies '
                                   'only PlotTypeChange)')
                if 'PlotTypeChange' in has:
                    v = V11.ctext(e, 'PlotTypeChange')
                    if v not in ('PLOT_LAND', 'PLOT_HILLS', 'PLOT_OCEAN'):
                        self.err(p, t, 'R12-TAG PlotTypeChange %r: PLOT_LAND, PLOT_HILLS or PLOT_OCEAN' % v)
                    if v == 'PLOT_OCEAN' and V11.ctext(e, 'TerrainChange') not in FRESH_TERRAINS:
                        self.err(p, t, 'R12-TAG a PLOT_OCEAN build (reservoir) needs TerrainChange %s (fresh water), '
                                       'not %r - the engine never allows it otherwise' % (' / '.join(FRESH_TERRAINS),
                                                                                         V11.ctext(e, 'TerrainChange')))
                if 'iRiverChannel' in has and V11.ctext(e, 'iRiverChannel') != '1':
                    self.err(p, t, 'R12-TAG iRiverChannel %r: 1 (dig) is the only value' % V11.ctext(e, 'iRiverChannel'))
                for x in has:
                    i = names.index(x)
                    late = [n for n in names[:i] if n in SCHEMA_ORDER_AFTER]
                    if late:
                        self.err(p, t, 'R12-TAG <%s> stands after <%s>: the schema wants it right after FeatureChange '
                                       '(the loader validates the order)' % (x, late[0]))
                if not ka:
                    self.err(p, t, 'R12-TAG the build tags need batch KA staged (its schema lines)')

    # ------------------------------------------------------------------ R12-GD
    def defines(self, root, code):
        for p in V11.game_files(root):
            fn = os.path.basename(p)
            if not fn.lower().endswith('globaldefines.xml'):
                continue
            if '_civ4' in fn.lower() or not re.match(r'^Horizons_%s_.*GlobalDefines\.xml$' % code, fn):
                self.err(p, '', 'R12-GD the name must be Horizons_%s_GlobalDefines.xml (no "_CIV4"): the loader takes '
                                'a module file whose name ends in "globaldefines.xml"' % code)
            r = V11.parse(p)
            if r is None or V11.ln(r) != 'Civ4Defines':
                self.err(p, '', 'R12-GD the root must be <Civ4Defines>')
                continue
            seen = set()
            for d in V11.kids(r):
                if V11.ln(d) != 'Define':
                    self.err(p, '', 'R12-GD <%s> under Civ4Defines: only <Define>' % V11.ln(d))
                    continue
                name = V11.ctext(d, 'DefineName')
                vals = [V11.ln(c) for c in V11.kids(d) if V11.ln(c) != 'DefineName']
                if name not in hz_r12.GLOBAL_DEFINES:
                    self.err(p, name, 'R12-GD %s is no define the engine reads (%s)' % (name or '(no DefineName)',
                                                                                     ', '.join(sorted(hz_r12.GLOBAL_DEFINES))))
                if name in seen:
                    self.err(p, name, 'R12-GD %s defined twice' % name)
                seen.add(name)
                if vals != ['iDefineIntVal'] or not re.match(r'^\d+$', V11.ctext(d, 'iDefineIntVal')):
                    self.err(p, name, 'R12-GD %s: exactly one <iDefineIntVal> with a whole number >= 0' % name)
                elif int(V11.ctext(d, 'iDefineIntVal')) != hz_r12.GLOBAL_DEFINES.get(name):
                    RUN12['notes'].append('R12-GD %s = %s (the decided default is %s)' % (
                        name, V11.ctext(d, 'iDefineIntVal'), hz_r12.GLOBAL_DEFINES.get(name)))

    # ------------------------------------------------------------------ R12-PCB
    def waivers(self, root, code):
        out = set()
        for p in glob.glob(os.path.join(root, '_work', '*.md')) + glob.glob(os.path.join(root, 'notes_%s.md' % code)):
            for m in re.finditer(r'(?im)^\W*WAIVER\s+(BUILDING_[A-Z0-9_]+)\s*:\s*\S', io.open(p, encoding='utf-8',
                                                                                           errors='replace').read()):
                out.add(m.group(1))
        return out

    def ordinary(self, root, code):
        wv = self.waivers(root, code)
        for p in V11.game_files(root):
            if os.path.basename(p).lower().startswith('zdepend_') or not p.lower().endswith('_civ4buildinginfos.xml'):
                continue
            for kind, t, e in V11.entries_of(p):
                if kind != 'BuildingInfo':
                    continue
                cost = hz_r11._int(V11.ctext(e, 'iCost'))
                wonder = any(V11.ctext(e, x) == '1' for x in ('iMaxGlobalInstances', 'iMaxPlayerInstances', 'iMaxTeamInstances'))
                if cost is not None and cost > 0 and not wonder:
                    if t in wv:
                        RUN12['notes'].append('R12-PCB %s (%s): ordinary per-city building with its waiver line' % (t, code))
                    else:
                        self.err(p, t, 'R12-PCB a new ordinary per-city building: write "WAIVER %s: <why a system needs '
                                       'it>" into staging/%s/_work/notes_%s.md, or make it a wonder / marker' % (t, code, code))

    # ------------------------------------------------------------------ R12-MOD
    def models(self, root, code):
        tab = os.path.join(root, '_work', 'models_%s.tsv' % code)
        if not os.path.isfile(tab):
            return
        import skyline_unit as SKY
        ba = SKY._ba()
        rows, bad = ba.skyline_models([code])
        for b in bad:
            self.err(tab, '', 'R12-MOD ' + b)
        others = SKY.table_rows([c for c in hz_r12.act_batches('II') if c != code])
        live = set()
        art = SKY.art_path(hz_r11.MOD)
        if os.path.isfile(art):
            live = set(re.findall(r'<Type>ART_DEF_(BUILDING_[A-Z0-9_]+)</Type>', open(art, encoding='latin-1').read()))
        for t in sorted(rows):
            if t in others:
                self.err(tab, t, 'R12-MOD %s is also in the model table of %s' % (t, others[t]['batch']))
            if t not in live:
                self.err(tab, t, 'R12-MOD %s has no entry in the installed %s (wonder not installed)' % (t, SKY.ART_FILE))

    # ------------------------------------------------------------------ R12-PY
    def python(self, root, code):
        for sub in (('Python',), ('Assets', 'Python')):
            d = os.path.join(root, *sub)
            for base, dirs, files in os.walk(d):
                dirs[:] = [x for x in dirs if x != '__pycache__']
                for f in files:
                    if not f.lower().endswith('.py'):
                        continue
                    rel = 'Python/' + os.path.relpath(os.path.join(base, f), d).replace(os.sep, '/')
                    if sub == ('Python',) and os.path.normcase(base) == os.path.normcase(d):
                        continue        # a payload file next to Python/ (round 8's rule): read by a script
                    if hz_r12.PACK_FILES.get(rel) != code:
                        self.err(os.path.join(base, f), '', 'R12-PY %s is not a pack file of %s in tools/hz_r12.PACK_FILES '
                                                            '(gather refuses it)' % (rel, code))
                    try:
                        hz_r12.pack_source(code, rel)
                    except SystemExit as e:
                        self.err(os.path.join(base, f), '', 'R12-PY %s' % e)


def main(argv):
    if '--rules' in argv:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        print(V11.rules_text())
        return 0
    print('== round 12: validate_r11.py with round 12\'s facts (tools/r12_as_r11.py: %s, cut-off column %d, %d '
          'technologies of the plan) + the R12-* rules' % (os.path.relpath(hz_r12.REGISTRY, hz_r11.HZ), hz_r11.CUTOFF,
                                                         len(hz_r11.load_tech_plan()[0])))
    rc = V11.main(argv)
    for n in RUN12['notes']:
        print('round 12 note: ' + n)
    if RUN12.get('repeat'):
        print('round 12 note: R12-REPEAT %d lines "tag <FeatureVariety> appears N times" not counted (the schema lets it '
              'repeat; the live Cactus has three)' % RUN12['repeat'])
    if RUN12.get('variants'):
        print('round 12 note: R12-VAR %d name lines of graphical-only variant improvements that reuse their base\'s text '
              'key not counted' % RUN12['variants'])
    if RUN12.get('marks'):
        print('round 12 note: R12-MARK %d marker buildings without a technology (granted by HzWorldwright.py) not counted'
              % RUN12['marks'])
    if RUN12.get('feat'):
        print('round 12 note: R12-FEAT %d natural-wonder naming lines on round-12 stage features (FEATURE_HZ_*) not '
              'counted - they are plain features, not natural wonders' % RUN12['feat'])
    if RUN12.get('hooks'):
        print('round 12 note: R12-PY %d Python hooks are added by a round-12 tools-side core patch (%s) - known'
              % (RUN12['hooks'], ', '.join('%s (%s)' % kv for kv in sorted(r12_hooks().items()))))
    if RUN12.get('gd_dropped'):
        print('round 12 note: %d messages of the base on module GlobalDefines files dropped (R12-GD judges them)'
              % RUN12['gd_dropped'])
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
