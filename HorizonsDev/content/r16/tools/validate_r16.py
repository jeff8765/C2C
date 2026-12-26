# -*- coding: utf-8 -*-
"""Round 16 "Sunward" validator (2026-12-07): round 13's validator stack with round 16's facts + R16-*.

    python -B validate_r16.py <content\\r16\\staging\\<B>> [more batch folders]
    python -B validate_r16.py --rules          the rule table (R11-*, R13-*, R16-*)

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR, 2 on bad usage.

What it is: a copy of content\\r15\\tools\\validate_r15.py. HZ\\tools\\validate_r13.py -> validate_r11.py -> the validator
stack of rounds 1-10 (tag whitelist per kind, identifiers, techs, text keys, art paths, Types new and unique, the house
cost table, the GameText schema, names against every kind, R13-COLON: no ":" in a Description), imported READ-ONLY and
run in this process with round 16's facts (r16_as_r11.py): registry = content\\r16\\BATCHES_R16.tsv, cut-off = nothing
before live column 171, no planned technology, the plan's Types as the round's fixed (shared) Types, judging base =
content\\r16\\tools\\hz_refs_r16.json (the game as installed, rounds 1-15) + the other round-16 batches
(content\\r16\\staging) + the claims. Nothing is written outside content\\r16\\tools (no bytecode; the live-model cache
of merge entries goes to content\\r16\\tools\\_cache). Round-16 rules: --rules, R16-*.
Proof switches: HZ_R16_STAGING (another round-16 staging root), HZ_R16_TECH_PLAN (a planned-technology table).
"""
import collections
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r16       # noqa: E402
import r16_as_r11   # noqa: E402  (first: hz_r11 carries round 16's facts)
import hz_r11       # noqa: E402
import validate_r13 as V13  # noqa: E402   (imports validate_r11 with round 16's REFS; adds R13-COLON)
import names_r11    # noqa: E402
import names_r16    # noqa: E402

V11 = V13.V11
HV, V7, V8 = V11.HV, V11.V7, V11.V8
E, W, I = 'ERROR', 'WARN', 'INFO'
RUN16 = collections.Counter()
NOTES16 = []
CACHE_DIR = os.path.join(HERE, '_cache')

names_r11.build_index = names_r16.build_index


def rule(rid, level, text):
    V11.RULES[rid] = (level, text)


SPACE_CATS = ('CISLUNAR', 'LUNAR', 'MARTIAN', 'VENUSIAN', 'JOVIAN', 'SOLAR_SYSTEM', 'TITANIC')   # the Swarm Rigger's list
EFFECT_RE = re.compile(r'^BUILDING_HZ_SW_(?:ZZ_)?(RECTENNA_B\d+|FEEDSTOCK)$')      # given by FreeBuilding into every space city

rule('R16-BASE', I, 'round 11\'s and 13\'s rules judge round 16 (content/r16/tools/r16_as_r11.py): registry BATCHES_R16.tsv; '
     'judged against hz_refs_r16.json (installed game, rounds 1-15), the other round-16 batches (content/r16/staging) '
     'and claims_r16.tsv; the Types of plan/items_r16.tsv and events_r16.tsv are the round\'s fixed Types (one batch may '
     'name another\'s; an unstaged one is R11-FIX, a warning); R11-CUT lines read R16-CUTOFF')
rule('R16-CUTOFF', E, 'the main technology of every round-16 entry is at LIVE column %d or later (Mercury Disassembly 171, '
     'Swarm Orchestration 177). Exempt: the markers and effect buildings of ST / DY (iCost -1, no technology: R16-MARK) '
     'and the live entries restated on purpose (R16-OVR)' % hz_r16.FIRST_COLUMN)
rule('R16-KIND', E, 'what a batch stages, by its BATCHES_R16.tsv group: python (SW, SU) the pulse trigger / event + Python '
     'files; xml generated (ST) BuildingInfo + its own BuildingArtInfo; xml + art (MF) UnitInfo, BuildInfo, ImprovementInfo, '
     'FeatureInfo, their art defines, at most ONE UnitArtInfo (the Cohort, decision 12.2), NewConceptInfo, hints, model files under Assets\\art; xml (DY) BuildingInfo + its '
     'BuildingArtInfo + the one TechInfo cost entry; events (SF) EventTriggerInfo + EventInfo; pictures (SP) no XML. A '
     'Python file only in a python batch (generators belong in _work)')
rule('R16-HOME', E, 'no home on a bGlobal (religion-founding) or disabled technology: PrereqTech and every TechTypes entry '
     'of a building, the PrereqTech of a unit, build or improvement')
rule('R16-EVERY', E, 'no <GlobalBuildingExtraCommerces> ("+N from every X in your empire") in a round-16 building: it doubles '
     'on a recalculation (ROUND14_GUIDE)')
rule('R16-MARK', E, 'markers (ST: FIRST_FIELD, STAGE_1..5, BEAM_R/I/M_Bn, FEED_LEDGER; DY: KEYSTONE) and effect buildings '
     '(ST: RECTENNA_Bn, FEEDSTOCK) have iCost -1 and no PrereqTech; markers have bNeverCapture 1; effect buildings name '
     'exactly the seven space map categories %s (never EARTH: CvCity::setFreeBuilding asks isValidBuildingLocation); a '
     'marker Type outside ST / DY is an ERROR' % ' '.join(SPACE_CATS))
rule('R16-STORY', E, 'every round-16 event trigger is gated: <PythonCanDo> naming a round-16 hook (hzSunwardStory, '
     'hzSunwardPulse, a def of staging/SW/_work/blocks_SW.md) or BuildingsRequired; a trigger whose plan row '
     '(plan/events_r16.tsv python_rule) names hzSunwardStory has it; the pulse EVENTTRIGGER_HZ_SW_PULSE names '
     'hzSunwardPulse. A hook of an older round: WARNING; bPickPlot 1: WARNING')
rule('R16-PLAN', E, 'a staged Type that the plan gives to ANOTHER batch is an ERROR; a Type the plan does not name is a '
     'WARNING (say why in notes); INFO: plan rows not staged yet')
rule('R16-PREFIX', E, 'every NEW round-16 Type carries %s (BUILDING_HZ_SW_..., FEATURE_HZ_SW_..., ART_DEF_..._HZ_SW_...); '
     'only the live entries of R16-OVR are exempt' % hz_r16.PREFIX)
rule('R16-OVR', E, 'the ONLY live entries round 16 restates: DY TECH_KARDASHEV_ASCENSION and BUILDING_DYSON_SWARM_COORDINATOR '
     '(sparse: exactly <Type> + <iCost>, in the file form R16_TOOLS.md section C proves); MF the units UNIT_HZ_SWARM_RIGGER, '
     'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM, UNIT_HZ_BELT_PROSPECTOR in zDepend_Horizons_MF_CIV4UnitInfos.xml (sparse merge '
     'entries; the tags a unit merge loses must be restated: R16_TOOLS.md section C)')
rule('R16-ASCII', E, 'every byte of a staged XML file is ASCII (write accented letters as plain letters)')
rule('R16-PYTEXT', I, 'a round-16 text key that no info file names but a staged SW / SU Python file reads (literal or '
     '"PREFIX_" + name) is not reported as unreferenced')
rule('R16-HOOK', I, 'the hooks hzSunwardStory / hzSunwardPulse are written into CvRandomEventInterface.py by the installer '
     '(the sunward block, Stage B): the base\'s "neither in the mod\'s CvRandomEventInterface.py" line is dropped for them')
rule('R16-GATE', I, 'an event trigger without a technology whose BuildingsRequired names only round-16 markers or plan '
     'buildings (they exist only once the swarm runs) is exempt from R16-CUTOFF; any other building keeps the error')
rule('R16-FEAT', I, 'round 6 natural-wonder naming / start-position / space-wonder rules are not applied to round-16 plain '
     'FEATURE_HZ_SW_* features (berth, films, veils, cuts: placed by a build or by Python); iAppearance -1 stays (= R12-FEAT)')
rule('R16-IMPASS', I, 'a FeatureInfo may carry <bImpassable> (CvFeatureInfo::read, c2cbuild18 CvInfos.cpp 13540; no live '
     'feature uses it); a feature that carries bImpassable 1 keeps the plot of the Sun / orbit closed, so the round-6 '
     '"would open the plot" error is dropped for it (FIXLIST T1)')
rule('R16-REPEAT', I, 'FeatureVariety may repeat inside a feature art define (= R12-REPEAT)')
rule('R16-ART', E, 'an art define of a round-16 batch that names a Horizons model (.nif under Art/.../Horizons/) needs that '
     'file under staging/<B>/Assets/art, passing art3d/nifkit.py verify (= R12-ART; the models of MF by r16-look)')
rule('R16-PROBE', E, 'code ZZ is the tools\' probe: only in content/r16/staging/_probe/ZZ')

MAIN = {'BuildingInfo': 'PrereqTech', 'ProjectInfo': 'TechPrereq', 'UnitInfo': 'PrereqTech', 'BuildInfo': 'PrereqTech',
        'ImprovementInfo': 'PrereqTech'}
HINT = {'PromotionInfo': 'promotions', 'CivicInfo': 'civics', 'BonusInfo': 'resources', 'RouteInfo': 'routes',
        'TerrainInfo': 'terrain (decision 8.3: no terrain anywhere)', 'ProjectInfo': 'a project (round 16 has none)',
        'MovieArtInfo': 'a movie art define (generated by the art build)'}


def code_of(f):
    return V11.batch_of_file(f)


def r16_codes():
    return set(hz_r16.load_registry()[0])


# ---------------------------------------------------------------------------------------------------- base staging
_chain_ext = HV.external_defs


def external_defs(files, R):
    """the chain reads HZ\\staging (earlier rounds, all installed); round 16's other batches are added here"""
    out = _chain_ext(files, R)
    old = HV.STAGING
    HV.STAGING = hz_r16.STAGING16
    try:
        extra = V8._orig_external_defs(files, R)
    finally:
        HV.STAGING = old
    for k in ('types', 'kind', 'texts', 'prereq', 'coords'):
        for key, v in extra.get(k, {}).items():
            out.setdefault(k, {}).setdefault(key, v)
    for k in ('text_refs', 'features'):
        out.setdefault(k, set()).update(extra.get(k, set()))
    for k in ('batches', 'art_bases', 'unreadable'):
        out.setdefault(k, []).extend(x for x in extra.get(k, []) if x not in out.get(k, []))
    return out


HV.external_defs = external_defs

# ---------------------------------------------------------------------------------------------------- no writes
import hz_validate_r8 as HV8   # noqa: E402
import hz_r8                   # noqa: E402
_live_model = HV8.live_model


def live_model():
    """round 8's live model for merge entries; its cache goes to content\\r16\\tools\\_cache, never content\\r8"""
    if 'model' in HV8._live:
        return HV8._live['model']
    os.makedirs(os.path.join(CACHE_DIR, 'tools_wip'), exist_ok=True)
    old = hz_r8.R8
    hz_r8.R8 = CACHE_DIR
    try:
        return _live_model()
    finally:
        hz_r8.R8 = old


HV8.live_model = live_model

# ---------------------------------------------------------------------------------------------------- MF: round 12's KS rules
# Batch MF stages what round 12's KS staged (FeatureChange builds, placeholder improvements, plain features with
# varieties drawing the batch's own models). validate_r12.py taught the base those cases for round 12's codes only; the
# same three teachings are made here for round 16's codes: R16-FEAT (= R12-FEAT), R16-REPEAT (= R12-REPEAT), R16-ART
# (= R12-ART, part C), plus the build tags of rebuilt15 (hz_r12.BUILD_TAGS) known to the base.
import hz_r12 as _hz_r12_tools   # noqa: E402  (HZ\tools\hz_r12.py: BUILD_TAGS)
HV.ENGINE_OK.setdefault('BuildInfo', set()).update(_hz_r12_tools.BUILD_TAGS)
# T1 (FIXLIST_R16, 2026-12-07): CvFeatureInfo::read takes <bImpassable> (c2cbuild18 CvInfos.cpp 13540, merge 13650);
# no live feature uses it, MF's two veils on the Sun's plots do (R16-IMPASS)
HV.ENGINE_OK.setdefault('FeatureInfo', set()).add('bImpassable')
REPEATABLE = ('FeatureVariety',)       # CvFeatureInfo reads every <FeatureVariety> (schema maxOccurs *); live Cactus: 3
_nif_ok = {}


def own_model(root, nif):
    """(the file under <root>/Assets, problem or '') when art path `nif` ('Art/...nif') is delivered by the batch itself,
    else (None, ''). The model must pass art3d/nifkit.py verify (validate_r12.own_model)."""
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


_prev_part_c = V11.part_c


def part_c(roots):
    """round 11's part C (R11-ART, R10-K1), then R16-ART: every NIF / ModelFile of a round-16 art define that names a
    Horizons model must be delivered by the batch under staging/<B>/Assets/art and pass nifkit verify"""
    ne = _prev_part_c(roots) or 0
    sel = [r for r in roots if os.path.basename(os.path.normpath(r)).upper() in r16_codes()]
    n = 0
    for r in sel:
        for p in V11.game_files(r):
            if 'artdefines' not in os.path.basename(p).lower():
                continue
            for kind, t, e in V11.entries_of(p):
                for d in e.iter():
                    if not isinstance(d.tag, str) or V11.ln(d) not in ('NIF', 'ModelFile'):
                        continue
                    nif = (d.text or '').strip()
                    if not nif or '/horizons/' not in nif.replace('\\', '/').lower():
                        continue
                    n += 1
                    own, prob = own_model(r, nif)
                    if not own:
                        ne += 1
                        print('  ERROR [%s] R16-ART a %s names the Horizons model %s, which the batch does not deliver under '
                              'Assets\\art (r16-look writes MF\'s models there)' % (t, kind, nif))
                    elif prob:
                        ne += 1
                        print('  ERROR [%s] R16-ART %s model %s fails: %s' % (t, kind, nif, prob))
    if n:
        print('part C (R16-ART): %d model reference(s) of round-16 art defines checked' % n)
    return ne


V11.part_c = part_c


# ---------------------------------------------------------------------------------------------------- report filter
_BaseReport = HV.Report
_PYKEYS = []


def py_text_keys():
    """Every TXT_KEY_ string literal (whole or as a prefix that the module completes) in the staged round-16 Python
    files (SW, SU): those keys are read by the game's Python, not by an info file (R16-PYTEXT)."""
    if not _PYKEYS:
        keys, prefixes = set(), set()
        for code in ('SW', 'SU'):
            for base, dirs, files in os.walk(hz_r16.batch_dir(code)):
                dirs[:] = [d for d in dirs if not d.startswith('_')]
                for f in files:
                    if f.endswith('.py'):
                        s = open(os.path.join(base, f), encoding='latin-1').read()
                        for k in re.findall(r'["\'](TXT_KEY_[A-Z0-9_]+)["\']', s):
                            keys.add(k)
                        for k in re.findall(r'["\'](TXT_KEY_[A-Z0-9_]*_)["\']\s*\+', s):
                            prefixes.add(k)
        _PYKEYS.append((keys, prefixes))
    keys, prefixes = _PYKEYS[0]

    class _K(object):
        def __contains__(self, k):
            return k in keys or any(k.startswith(p) for p in prefixes)
    return _K()


_IMPASS = {}


def feature_impassable(f, t):
    """True when feature t of file f carries <bImpassable>1</bImpassable> (R16-IMPASS: then the round-6 rule "a feature
    without bImpassable would open the Sun's / orbit's plot" does not apply)"""
    key = (f, t)
    if key not in _IMPASS:
        _IMPASS[key] = False
        p = V13.resolve(f)
        for kind, typ, e in V11.entries_of(p) if p and os.path.isfile(p) else []:
            if kind == 'FeatureInfo' and typ == t:
                _IMPASS[key] = (V11.ctext(e, 'bImpassable') or '').strip() in ('1', 'true')
    return _IMPASS[key]


def gated16(f, t):
    """True when every building of trigger t's BuildingsRequired is a round-16 marker or plan building (R16-GATE): they
    exist only once the swarm runs (Swarm Orchestration, live column 177)"""
    p = V13.resolve(f)
    for kind, typ, e in V11.entries_of(p) if p and os.path.isfile(p) else []:
        if kind == 'EventTriggerInfo' and typ == t:
            br = V11.child(e, 'BuildingsRequired')
            bs = [v for _pp, v in V11.leaves(br)] if br is not None else []
            plan = hz_r16.plan_types()
            return bool(bs) and all(hz_r16.MARKER_RE.match(b) or (b in plan and not hz_r16.is_override(b)) for b in bs)
    return False


OVR_DROP = ('Type already exists in the mod', 'zDepend patch targets', 'Type must start with', 'no <Description>',
            'no <PrereqTech>', 'no <Civilopedia>', 'no <Strategy>', 'no <Advisor>', 'no <ArtDefineTag>', 'no iCost',
            'iCost ', 'R11-CUT ', 'R11-NAME', 'R11-FIX', 'text key', 'Description', 'missing ', 'no <Help>',
            'no <MapCategoryTypes>', 'technology is not in the round-7 plan', 'R11-F3 ')
TECHPLAN_RE = re.compile(r'^\d+ technologies of the plan have no entry')


class Report16(_BaseReport):
    def _keep(self, level, f, entry, msg):
        k = super(Report16, self)._keep(level, f, entry, msg)
        if k is None:
            return None
        code = code_of(f)
        if code not in r16_codes():
            return k
        level, msg = k
        ent = entry or ''
        ov = hz_r16.is_override(ent)
        if ov and code in (ov[0], hz_r16.PROBE_CODE) and msg.startswith(OVR_DROP):
            RUN16['ovr'] += 1           # R16-OVR judges the restated live entry (a sparse entry has no name, no art ...)
            return None
        m = re.match(r'^tag <(\w+)> appears \d+ times in one entry$', msg)
        if m and m.group(1) in REPEATABLE:
            RUN16['repeat'] += 1        # R16-REPEAT (= R12-REPEAT)
            return None
        if ent.startswith('FEATURE_HZ_') and '_PLATY_' not in ent and 'iAppearance' not in msg and (
                msg.startswith('Type must start with FEATURE_PLATY_HZ_') or msg.startswith('Type must be FEATURE_PLATY_HZ_NW_')
                or 'the naming rule (ROUND6_GUIDE) needs' in msg or 'natural wonder' in msg or 'ROUND6_GUIDE' in msg
                or 'for space wonders' in msg or msg.startswith('<iMovement> should be') or
                (msg.startswith('food + production yield must be at least 1') and 'normalizeRemoveBadFeatures' in msg)):
            RUN16['feat'] += 1          # R16-FEAT (= R12-FEAT): plain features placed by a build or Python, no wonder
            return None
        if (ent.startswith('FEATURE_HZ_') and '_PLATY_' not in ent and msg.startswith('plot yield total')
                and 'for Earth wonders' in msg):
            RUN16['feat'] += 1          # R16-FEAT: the Earth natural wonders' yield window, not for plain features
            return None
        if (ent.startswith('FEATURE_HZ_') and 'a feature without bImpassable would open the plot' in msg
                and feature_impassable(f, ent)):
            RUN16['impass'] += 1        # R16-IMPASS (T1): the feature carries bImpassable, the plot stays closed
            return None
        m = re.match(r'^Python function (\w+) \(in <\w+>\) is neither', msg)
        if m and m.group(1) in hz_r16.hooks():
            RUN16['hooks'] += 1
            return None
        if msg == 'text key is not referenced by any staged info file' and ent in py_text_keys():
            RUN16['pytext'] += 1        # R16-PYTEXT: the key is read by a staged round-16 Python module
            return None
        if code in ('DY', hz_r16.PROBE_CODE) and TECHPLAN_RE.match(msg):
            RUN16['ovr'] += 1           # the round-7 weave check sees DY's one TechInfo (a cost entry) as a whole tree
            return None
        if hz_r16.MARKER_RE.match(ent) and msg.startswith('R11-SPACE '):
            RUN16['marks'] += 1         # round 9's space-building house rules are for BUILT buildings (R16-MARK)
            return None
        if msg.startswith('R11-CUT ') and 'AndPreReqs' in msg and gated16(f, ent):
            RUN16['gates'] += 1         # R16-GATE: the trigger's buildings are round-16 markers / plan buildings
            return None
        if hz_r16.MARKER_RE.match(ent):
            # R16-MARK: the markers have no technology and no price on purpose (Python gives them)
            if msg == 'no <PrereqTech>' or msg.startswith('iCost -1 breaks the mod cost table') or \
                    (msg.startswith('R11-CUT ') and ('NONE' in msg or 'missing' in msg or 'no technology' in msg)):
                RUN16['marks'] += 1
                return None
        if msg.startswith('R11-CUT ') and not msg.startswith('R11-CUT exemption'):
            RUN16['cut'] += 1
            msg = 'R16-CUTOFF ' + msg[len('R11-CUT '):]
            msg = msg.replace('DECISIONS_R11 3', 'R16-CUTOFF').replace('round 11', 'round 16')
            return level, msg
        if msg.startswith('R11-'):
            msg = msg.replace('BATCHES_R11.tsv', 'BATCHES_R16.tsv').replace(
                'python tools\\names_r11.py', 'python -B content\\r16\\tools\\names_r16.py')
        return level, msg


HV.Report = Report16
_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R16(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r16.py', '', 'TOOL FAULT in the round-16 checks (report to the tools agent): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all


# ---------------------------------------------------------------------------------------------------- round-16 checks
class R16(object):
    def __init__(self, ctx):
        self.ctx, self.R, self.rep = ctx, ctx.R, ctx.rep
        self.relname = getattr(ctx, 'relname', None) or (lambda p: p)
        self.roots = [os.path.abspath(r) for r in ctx.roots]
        self.codes = [os.path.basename(os.path.normpath(r)).upper() for r in self.roots]
        self.plan = hz_r16.plan_types()
        self.hooks = hz_r16.hooks()
        self.reg = hz_r16.load_registry()[0]
        self.live = set(self.R.get('types_live') or self.R.get('types') or ())

    def err(self, path, t, msg):
        self.rep.err(self.relname(path), t, msg)

    def warn(self, path, t, msg):
        self.rep.warn(self.relname(path), t, msg)

    def entries(self, root):
        for p in V11.game_files(root):
            if 'gametext' in os.path.basename(p).lower():
                continue
            for kind, t, e in V11.entries_of(p):
                yield p, kind, t, e

    def run(self):
        mine = r16_codes()
        for root, code in zip(self.roots, self.codes):
            if code not in mine:
                continue
            self.probe(root, code)
            self.kinds(root, code)
            self.ascii(root)
            self.homes(root)
            self.every(root)
            self.markers(root, code)
            self.overrides(root, code)
            self.prefix(root, code)
            self.stories(root, code)
            self.planned(root, code)

    def probe(self, root, code):
        inside = os.path.normcase(os.path.dirname(root)) == os.path.normcase(hz_r16.PROBE_DIR)
        if code == hz_r16.PROBE_CODE and not inside:
            self.err(root, code, 'R16-PROBE ZZ is the tools\' probe code: only under content\\r16\\staging\\_probe')

    def kinds(self, root, code):
        grp = self.reg.get(code, {}).get('group', '')
        allowed = hz_r16.KINDS.get(grp, ())
        seen = set()
        for p, kind, t, e in self.entries(root):
            if kind in allowed or (kind, p) in seen:
                continue
            seen.add((kind, p))
            self.err(p, t, 'R16-KIND a %s in batch %s (group "%s"): it stages %s' % (
                HINT.get(kind, kind), code, grp, ', '.join(allowed) or 'no game XML but GameText'))
        # T2 (FIXLIST_R16, 2026-12-07; decision 12.2): a batch may hold at most hz_r16.MAX_KIND[group][kind] entries of
        # a kind (MF: ONE unit art define, the Collector Cohort's own button on the Swarm Rigger's model)
        cap = hz_r16.MAX_KIND.get(grp, {})
        if cap:
            n = collections.Counter()
            for p, kind, t, e in self.entries(root):
                if kind in cap:
                    n[kind] += 1
                    if n[kind] == cap[kind] + 1:
                        self.err(p, t, 'R16-KIND batch %s may stage at most %d %s entr%s (decision 12.2)'
                                 % (code, cap[kind], kind, 'y' if cap[kind] == 1 else 'ies'))
        for base, dirs, files in os.walk(root):
            rel = os.path.relpath(base, root)
            if any(x.startswith('_') for x in rel.split(os.sep) if x != '.'):
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if not d.startswith('_') and d != '__pycache__']
            for f in files:
                if f.lower().endswith('.py') and grp not in hz_r16.PYTHON_GROUPS:
                    self.err(os.path.join(base, f), '', 'R16-KIND a Python file outside _work in a %s batch: only SW / SU '
                                                         'stage Python - generators belong in _work' % (grp or '?'))

    def ascii(self, root):
        for p in V11.game_files(root):
            if not p.lower().endswith('.xml'):
                continue
            b = open(p, 'rb').read()
            bad = [i for i, c in enumerate(b) if c > 127]
            if bad:
                self.err(p, '', 'R16-ASCII %d non-ASCII bytes, the first in line %d' % (len(bad), b[:bad[0]].count(b'\n') + 1))

    def homes(self, root):
        glob_t = V11.global_techs()
        for p, kind, t, e in self.entries(root):
            if kind not in MAIN or hz_r16.is_override(t or ''):
                continue
            techs = [(MAIN[kind], V11.ctext(e, MAIN[kind]))]
            tt = V11.child(e, 'TechTypes')
            if tt is not None:
                techs += [('TechTypes', v) for _pp, v in V11.leaves(tt) if v]
            for tag, x in techs:
                if not x or x == 'NONE':
                    continue
                rec = self.R['techs'].get(x)
                if rec is not None and not rec.get('enabled', True) and x != 'TECH_DUMMY':
                    self.err(p, t, 'R16-HOME <%s>%s is a DISABLED technology: nobody can research it - dead content' % (tag, x))
                if tag == 'TechTypes' and x in glob_t:
                    self.err(p, t, 'R16-HOME <TechTypes> names %s, a bGlobal technology: only one team in the world can '
                                   'ever have it' % x)

    def every(self, root):
        for p, kind, t, e in self.entries(root):
            if kind == 'BuildingInfo' and V11.child(e, 'GlobalBuildingExtraCommerces') is not None:
                self.err(p, t, 'R16-EVERY <GlobalBuildingExtraCommerces>: a "+N from every X" bonus doubles on a '
                               'recalculation - use CommerceChanges / GlobalCommerceModifiers')

    def markers(self, root, code):
        n = collections.Counter()
        for p, kind, t, e in self.entries(root):
            if kind != 'BuildingInfo':
                continue
            m = hz_r16.MARKER_RE.match(t or '')
            if not m:
                continue
            if code not in hz_r16.MARKER_CODES + (hz_r16.PROBE_CODE,):
                self.err(p, t, 'R16-MARK a marker / effect building Type outside ST / DY')
                continue
            if (t == 'BUILDING_HZ_SW_KEYSTONE') != (code == 'DY') and code != hz_r16.PROBE_CODE:
                self.err(p, t, 'R16-MARK the Keystone is DY\'s, every other marker ST\'s')
            n[code] += 1
            if V11.ctext(e, 'iCost') != '-1':
                self.err(p, t, 'R16-MARK iCost %s: a marker is never built (iCost -1)' % (V11.ctext(e, 'iCost') or 'missing'))
            pt = V11.ctext(e, 'PrereqTech')
            if pt and pt != 'NONE':
                self.err(p, t, 'R16-MARK <PrereqTech>%s: a marker has no technology (Python gives it)' % pt)
            cats = V11.child(e, 'MapCategoryTypes')
            cl = sorted(v.replace('MAPCATEGORY_', '') for _pp, v in V11.leaves(cats)) if cats is not None else []
            if EFFECT_RE.match(t):
                if cl != sorted(SPACE_CATS):
                    self.err(p, t, 'R16-MARK an effect building names the map categories %s; it must name exactly %s'
                             % (' '.join(cl) or '(none = every city, Earth too)', ' '.join(SPACE_CATS)))
            elif V11.ctext(e, 'bNeverCapture') != '1':
                self.err(p, t, 'R16-MARK bNeverCapture is not 1: a captured capital would carry the marker away')
        for c, k in n.items():
            NOTES16.append('R16-MARK %s stages %d marker / effect building(s)' % (c, k))

    def overrides(self, root, code):
        for p, kind, t, e in self.entries(root):
            if not t:
                continue
            ov = hz_r16.is_override(t)
            fn = os.path.basename(p)
            live = t in self.live
            if ov is None:
                continue
            b, want_kind, tags = ov
            if b != code and code != hz_r16.PROBE_CODE:
                self.err(p, t, 'R16-OVR %s is restated by batch %s only' % (t, b))
                continue
            if kind != want_kind:
                self.err(p, t, 'R16-OVR %s must be a %s entry' % (t, want_kind))
            if not live:
                self.err(p, t, 'R16-OVR %s is not a live Type any more: the merge entry would create a new, broken entry' % t)
            have = [V11.ln(c) for c in e if isinstance(c.tag, str)]
            if tags is not None and not fn.lower().startswith('zdepend_horizons_%s_' % code.lower()):
                # R16_TOOLS.md section C: every merge entry of the round lives in the batch's zDepend_ file
                self.err(p, t, 'R16-OVR a sparse cost entry belongs in zDepend_Horizons_%s_CIV4%ss.xml (%s)'
                         % (code, want_kind, fn))
            if tags is not None:
                extra = [x for x in have if x not in tags]
                miss = [x for x in tags if x not in have]
                if extra or miss:
                    self.err(p, t, 'R16-OVR a sparse cost entry holds exactly %s; extra %s, missing %s'
                             % ('+'.join(tags), ' '.join(extra) or '-', ' '.join(miss) or '-'))
                RUN16['ovr_entries'] += 1
                NOTES16.append('R16-OVR %s %s in %s: %s' % (code, t, fn, ' '.join(
                    '%s=%s' % (x, V11.ctext(e, x)) for x in have if x != 'Type')))
            else:
                if not fn.lower().startswith('zdepend_horizons_%s_' % code.lower()):
                    self.err(p, t, 'R16-OVR a unit merge entry belongs in zDepend_Horizons_%s_CIV4UnitInfos.xml (%s)'
                             % (code, fn))
                NOTES16.append('R16-OVR %s merge entry %s: tags %s' % (code, t, ' '.join(have)))

    def prefix(self, root, code):
        for p, kind, t, e in self.entries(root):
            if not t or hz_r16.is_override(t):
                continue
            if hz_r16.PREFIX not in t:
                self.err(p, t, 'R16-PREFIX a new round-16 Type without %s' % hz_r16.PREFIX)

    def stories(self, root, code):
        for p, kind, t, e in self.entries(root):
            if kind != 'EventTriggerInfo':
                continue
            pc = V11.ctext(e, 'PythonCanDo')
            br = V11.child(e, 'BuildingsRequired')
            gated = br is not None and any(v for _pp, v in V11.leaves(br))
            row = self.plan.get(t)
            want = ''
            if t == hz_r16.PULSE:
                want = 'hzSunwardPulse'
            elif row and row[3].startswith('hzSunwardStory') and not row[3].split(':', 1)[-1].strip().startswith('none'):
                want = 'hzSunwardStory'
            if want and pc != want:
                self.err(p, t, 'R16-STORY <PythonCanDo>%s</PythonCanDo>: the plan (events_r16.tsv / PYTHON_SPEC_R16) asks '
                               'for %s' % (pc or '(none)', want))
            elif pc and pc not in self.hooks:
                self.warn(p, t, 'R16-STORY <PythonCanDo>%s</PythonCanDo> is not a round-16 hook (%s)'
                          % (pc, ' / '.join(sorted(self.hooks))))
            if not pc and not gated:
                self.err(p, t, 'R16-STORY no <PythonCanDo> and no BuildingsRequired: an ungated round-16 story')
            if V11.ctext(e, 'bPickPlot') == '1':
                self.warn(p, t, 'R16-STORY bPickPlot 1: round-16 stories pick a city or a player, not a plot')

    def planned(self, root, code):
        have = set()
        for p, kind, t, e in self.entries(root):
            if not t or kind.endswith('ArtInfo'):
                continue
            have.add(t)
            row = self.plan.get(t)
            if row and row[0] != code and code != hz_r16.PROBE_CODE:
                self.err(p, t, 'R16-PLAN %s is batch %s\'s in the plan (%s)' % (t, row[0], row[1]))
            elif row is None and code != hz_r16.PROBE_CODE and kind not in ('EventInfo',):
                self.warn(p, t, 'R16-PLAN %s is not a Type of the plan (items / events_r16.tsv): say why in notes' % t)
        owed = [t for t, v in self.plan.items() if v[0] == code and t not in have]
        if owed:
            NOTES16.append('R16-PLAN %s: %d plan row(s) not staged yet (%s%s)' % (
                code, len(owed), ' '.join(owed[:4]), ' ...' if len(owed) > 4 else ''))


# ---------------------------------------------------------------------------------------------------- main
_deferred = []


def _print(*a, **k):
    s = ' '.join(str(x) for x in a)
    if s.startswith('ERRORS: ') and 'WARNINGS: ' in s:
        _deferred.append(s)
        return
    if s.startswith('round 11: judged against'):
        s = re.sub(r'\d+ round-11 technologies \([^)]*\)', 'no planned technology (round 16)', s)
        s = s.replace('round 11: judged', 'round 16 (round 11 base): judged')
    print(s, **k)


def main(argv):
    if '--rules' in argv:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        print(V11.rules_text())
        return 0
    roots = [os.path.abspath(a) for a in argv if not a.startswith('--')]
    if not roots:
        print(__doc__)
        return 2
    print('== round 16: validate_r13 / validate_r11 with round 16\'s facts (registry %s, nothing before live column %d, '
          'no planned technology, %d plan Types, base %s) + the R16-* rules'
          % (os.path.basename(hz_r16.REGISTRY), hz_r16.FIRST_COLUMN, len(hz_r16.plan_types()), os.path.basename(hz_r11.REFS)))
    V13.ROOTS[:] = roots
    V11.print = _print
    try:
        rc = V11.main(roots)
    finally:
        del V11.print
    for n in r16_as_r11.NOTES + NOTES16:
        print('round 16 note: ' + n)
    for key, text in (('cut', '%d R11-CUT line(s) shown as R16-CUTOFF'),
                      ('marks', '%d base line(s) on markers dropped (no technology / no price: R16-MARK)'),
                      ('ovr', '%d base line(s) on restated live entries dropped (R16-OVR judges them)'),
                      ('hooks', '%d base line(s) on the sunward hooks dropped (R16-HOOK)'),
                      ('feat', '%d natural-wonder line(s) on plain round-16 features dropped (R16-FEAT)'),
                      ('impass', '%d impassable-terrain line(s) dropped: the feature carries bImpassable (R16-IMPASS)'),
                      ('repeat', '%d repeated FeatureVariety line(s) dropped (R16-REPEAT)'),
                      ('gates', '%d trigger(s) exempt from the cut-off by their round-16 buildings (R16-GATE)'),
                      ('pytext', '%d "text key is not referenced" line(s) dropped: read by the staged Python (R16-PYTEXT)')):
        if RUN16[key]:
            print('round 16 note: ' + text % RUN16[key])
    for s in _deferred:
        print(s)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
