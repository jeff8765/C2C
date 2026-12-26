# -*- coding: utf-8 -*-
"""Round 15 "The Long Voyages" validator (2026-12-06): round 13's validator stack with round 15's facts + R15-*.

    python -B validate_r15.py <content\\r15\\staging\\<B>> [more batch folders]
    python -B validate_r15.py --rules          the rule table (R11-*, R13-*, R15-*)

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR, 2 on bad usage.

What it is: HZ\\tools\\validate_r13.py -> validate_r11.py -> the validator stack of rounds 1-10 (tag whitelist per kind,
identifiers, techs, text keys, art paths, Types new and unique, the house cost table at the technology's cost_col,
the GameText schema, names against every kind, R13-COLON: no ":" in a Description), imported READ-ONLY and run in this
process with round 15's facts (r15_as_r11.py): registry = content\\r15\\BATCHES_R15.tsv, cut-off = nothing before live
column 171, the nine planned technologies of content\\r15\\plan\\techs_r15.tsv, the plan's Types as the round's fixed
(shared) Types, judging base = content\\r15\\tools\\hz_refs_r15.json (the game as installed, rounds 1-14) + the other
round-15 batches (content\\r15\\staging) + the claims. Nothing is written outside content\\r15\\tools (no bytecode; the
live-model cache of merge entries goes to content\\r15\\tools\\_cache). Round-15 rules: --rules, R15-*.
Proof switches: HZ_R15_STAGING (another round-15 staging root), HZ_R15_TECH_PLAN (another techs_r15.tsv).
"""
import collections
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r15       # noqa: E402
import r15_as_r11   # noqa: E402  (first: hz_r11 carries round 15's facts)
import hz_r11       # noqa: E402
import validate_r13 as V13  # noqa: E402   (imports validate_r11 with round 15's REFS; adds R13-COLON)
import names_r11    # noqa: E402
import names_r15    # noqa: E402

V11 = V13.V11
HV, V7, V8 = V11.HV, V11.V7, V11.V8
E, W, I = 'ERROR', 'WARN', 'INFO'
RUN15 = collections.Counter()
NOTES15 = []
CACHE_DIR = os.path.join(HERE, '_cache')

names_r11.build_index = names_r15.build_index


def rule(rid, level, text):
    V11.RULES[rid] = (level, text)


rule('R15-BASE', I, 'round 11\'s and 13\'s rules judge round 15 (content/r15/tools/r15_as_r11.py): registry BATCHES_R15.tsv; '
     'judged against hz_refs_r15.json (installed game, rounds 1-14), the other round-15 batches (content/r15/staging) '
     'and claims_r15.tsv; the Types of plan/items_r15.tsv, events_r15.tsv and techs_r15.tsv are the round\'s fixed Types '
     '(one batch may name another\'s; an unstaged one is R11-FIX, a warning); R11-CUT lines read R15-CUTOFF')
rule('R15-CUTOFF', E, 'DECISIONS_R15 4: the main technology of every building (PrereqTech) and project (TechPrereq) is at '
     'LIVE column %d or later - the column of the installed tree (generation r14) or, for a round-15 technology, its '
     'column in plan/techs_r15.tsv. Exempt: the LK markers (iCost -1, no technology: R15-MARK)' % hz_r15.FIRST_COLUMN)
rule('R15-KIND', E, 'what a batch stages, by its BATCHES_R15.tsv group: python (LV, LO) event trigger / event + Python '
     'files; thread (LT) GameText + techs_LT.tsv only (the TechInfo is the weave\'s, Stage B); xml (LH, LW) BuildingInfo, '
     'ProjectInfo only in LW; xml generated (LK) BuildingInfo + its own BuildingArtInfo (the round-13 DT form); events '
     '(LS, LP) EventTriggerInfo + EventInfo; pictures (LI) no XML. No unit, promotion, civic, resource, improvement, '
     'terrain. A Python file only in a python batch (generators belong in _work)')
rule('R15-HOME', E, 'no home on a bGlobal (religion-founding) or disabled technology: PrereqTech and every TechTypes entry '
     'of a building, TechPrereq of a project')
rule('R15-EVERY', E, 'PYTHON_SPEC_R15 5: no <GlobalBuildingExtraCommerces> ("+N from every X in your empire") in a round-15 '
     'building: it doubles on a recalculation until engine rebuilt17 (ROUND14_GUIDE)')
rule('R15-MARK', E, 'batch LK stages exactly the stage markers BUILDING_HZ_LV_<STAR>_S1..S4 (STAR = a key of '
     'plan/ships_r15.tsv), each with iCost -1, no PrereqTech, bNeverCapture 1 and only tags the live Departure Hall '
     '(batch AX) proves (others: WARNING); no other batch defines a marker Type. INFO: how many of the 48 are staged')
rule('R15-STORY', E, 'every round-15 event trigger is gated: <PythonCanDo> naming a round-15 hook (hzVoyagesStory, '
     'hzVoyagesPulse, a def of staging/LV/_work/blocks_LV.md) or BuildingsRequired; a trigger whose plan row '
     '(plan/events_r15.tsv python_rule) names hzVoyagesStory has it; the pulse EVENTTRIGGER_HZ_LV_PULSE names '
     'hzVoyagesPulse. A hook of an older round: WARNING; bPickPlot 1: WARNING')
rule('R15-PLAN', E, 'a staged Type that the plan gives to ANOTHER batch is an ERROR; a BuildingInfo / ProjectInfo / '
     'EventTriggerInfo Type the plan does not name is a WARNING (say why in notes); INFO: plan rows not staged yet')
rule('R15-ASCII', E, 'every byte of a staged XML file is ASCII (write accented letters as plain letters)')
rule('R15-PYTEXT', I, 'a round-15 text key that no info file names but a staged LV / LO Python file reads (literal or '
     '"PREFIX_" + name) is not reported as unreferenced; LO may stage its one InterfaceArtInfo (DECISIONS_R15 12)')
rule('R15-HOOK', I,'the hooks hzVoyagesStory / hzVoyagesPulse are written into CvRandomEventInterface.py by the installer '
     '(the voyages block, Stage B): the base\'s "neither in the mod\'s CvRandomEventInterface.py" line is dropped for them')
rule('R15-GATE', I, 'an event trigger without a technology whose BuildingsRequired names only buildings that cannot exist '
     'before live column 171 (a Departure Hall of a ship at 171+, a round-15 plan building or marker, The Fleet Is Away, a live '
     'building at 171+) is exempt from R15-CUTOFF; any other building keeps the error')
rule('R15-PROBE', E, 'code ZZ is the tools\' probe: only in content/r15/staging/_probe/ZZ')

DEPARTURE_HALL_TAGS = {
    'Type', 'Description', 'Civilopedia', 'Strategy', 'Help', 'Advisor', 'ArtDefineTag', 'bNeverCapture', 'bNukeImmune',
    'iCost', 'iAsset', 'fVisibilityPriority', 'MapCategoryTypes', 'MapCategoryType', 'CommerceChanges', 'iCommerce',
    'GlobalCommerceModifiers', 'iGlobalHappiness', 'iHappiness', 'GreatPeopleUnitType', 'iGreatPeopleRateChange',
    'Flavors', 'Flavor', 'FlavorType', 'iFlavor', 'ConstructSound'}
MAIN = {'BuildingInfo': 'PrereqTech', 'ProjectInfo': 'TechPrereq'}
HINT = {'UnitInfo': 'units', 'PromotionInfo': 'promotions', 'CivicInfo': 'civics', 'BonusInfo': 'resources',
        'ImprovementInfo': 'improvements', 'BuildInfo': 'builds', 'RouteInfo': 'routes', 'TerrainInfo': 'terrain',
        'TechInfo': 'TechInfo (the weave writes the technologies in Stage B; LT stages techs_LT.tsv + GameText)',
        'MovieArtInfo': 'a movie art define (generated by the art build)'}


def code_of(f):
    return V11.batch_of_file(f)


def r15_codes():
    return set(hz_r15.load_registry()[0])


# ---------------------------------------------------------------------------------------------------- base staging
_chain_ext = HV.external_defs


def external_defs(files, R):
    """the chain reads HZ\\staging (earlier rounds, all installed); round 15's other batches are added here"""
    out = _chain_ext(files, R)
    old = HV.STAGING
    HV.STAGING = hz_r15.STAGING15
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
    """round 8's live model for merge entries; its cache goes to content\\r15\\tools\\_cache, never content\\r8"""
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


# ---------------------------------------------------------------------------------------------------- late gates
LATE_LIVE = {'BUILDING_HZ_VOYAGE_FLEET_AWAY': 'given by round 8 when a ship departs (its technologies are at columns '
                                              '178-185)'}
_late = {}


def late_building(b):
    """'' if building b cannot exist before live column 171, else why it can (None = unknown building)"""
    if not _late:
        import json
        _late['R'] = json.load(io.open(hz_r11.REFS, encoding='utf-8'))
        _late['halls'] = dict((r.get('departure_hall'), int(r.get('tech_col') or 0)) for r in hz_r15.ships())
    if b in hz_r15.plan_types() or b in LATE_LIVE:
        return ''
    if b in _late['halls']:
        return '' if _late['halls'][b] >= hz_r15.FIRST_COLUMN else 'its ship technology is before column 171'
    rec = _late['R']['buildings'].get(b)
    if rec is None:
        return None
    t = _late['R']['techs'].get(rec.get('tech') or '')
    gx = t.get('gx', t.get('x')) if t else None
    if gx is not None and gx >= hz_r15.FIRST_COLUMN:
        return ''
    return 'its technology %s is at column %s' % (rec.get('tech'), gx)


def late_gated(f, t):
    """True when every building of trigger t's BuildingsRequired exists only from live column 171 on (R15-GATE): a
    Departure Hall of a ship whose technology is at 171+, a round-15 plan building (markers, LH / LW), The Fleet Is Away
    or a live building whose technology is at 171+"""
    p = V13.resolve(f)
    for kind, typ, e in V11.entries_of(p) if p and os.path.isfile(p) else []:
        if kind == 'EventTriggerInfo' and typ == t:
            br = V11.child(e, 'BuildingsRequired')
            bs = [v for _pp, v in V11.leaves(br)] if br is not None else []
            return bool(bs) and all(late_building(b) == '' for b in bs)
    return False


# ---------------------------------------------------------------------------------------------------- report filter
_BaseReport = HV.Report
_PYKEYS = []


def py_text_keys():
    """Every TXT_KEY_ string literal (whole or as a prefix that the module completes) in the staged round-15 Python
    files (LV, LO): those keys are read by the game's Python, not by an info file (R15-PYTEXT)."""
    if not _PYKEYS:
        keys, prefixes = set(), set()
        for code in ('LV', 'LO'):
            for base, dirs, files in os.walk(hz_r15.batch_dir(code)):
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


class Report15(_BaseReport):
    def _keep(self, level, f, entry, msg):
        k = super(Report15, self)._keep(level, f, entry, msg)
        if k is None:
            return None
        code = code_of(f)
        if code not in r15_codes():
            return k
        level, msg = k
        m = re.match(r'^Python function (\w+) \(in <\w+>\) is neither', msg)
        if m and m.group(1) in hz_r15.hooks():
            RUN15['hooks'] += 1
            return None
        ent = entry or ''
        if msg == 'text key is not referenced by any staged info file' and ent in py_text_keys():
            RUN15['pytext'] += 1        # R15-PYTEXT: the key is read by a staged round-15 Python module
            return None
        if hz_r15.MARKER_RE.match(ent):
            # R15-MARK: the markers have no technology and no price on purpose (Python gives them)
            if msg == 'no <PrereqTech>' or msg.startswith('iCost -1 breaks the mod cost table') or \
                    (msg.startswith('R11-CUT ') and ('NONE' in msg or 'missing' in msg or 'no technology' in msg)):
                RUN15['marks'] += 1
                return None
        if msg.startswith('R11-CUT ') and 'AndPreReqs' in msg and late_gated(f, ent):
            RUN15['gates'] += 1         # R15-GATE: the trigger's buildings exist only after column 171
            return None
        if msg.startswith('R11-CUT ') and not msg.startswith('R11-CUT exemption'):
            RUN15['cut'] += 1
            msg = 'R15-CUTOFF ' + msg[len('R11-CUT '):]
            msg = msg.replace('DECISIONS_R11 3', 'DECISIONS_R15 4').replace('round 11', 'round 15')
            return level, msg
        if msg.startswith('R11-'):
            msg = msg.replace('BATCHES_R11.tsv', 'BATCHES_R15.tsv').replace(
                'python tools\\names_r11.py', 'python -B content\\r15\\tools\\names_r15.py')
        return level, msg


HV.Report = Report15
_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R15(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r15.py', '', 'TOOL FAULT in the round-15 checks (report to the tools agent): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all


# ---------------------------------------------------------------------------------------------------- round-15 checks
def _star_keys():
    return set(r['key'] for r in hz_r15.ships())


class R15(object):
    def __init__(self, ctx):
        self.ctx, self.R, self.rep = ctx, ctx.R, ctx.rep
        self.relname = getattr(ctx, 'relname', None) or (lambda p: p)
        self.roots = [os.path.abspath(r) for r in ctx.roots]
        self.codes = [os.path.basename(os.path.normpath(r)).upper() for r in self.roots]
        self.plan = hz_r15.plan_types()
        self.hooks = hz_r15.hooks()
        self.reg = hz_r15.load_registry()[0]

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
        mine = r15_codes()
        for root, code in zip(self.roots, self.codes):
            if code not in mine:
                continue
            self.probe(root, code)
            self.kinds(root, code)
            self.ascii(root)
            self.homes(root)
            self.every(root)
            self.markers(root, code)
            self.stories(root, code)
            self.planned(root, code)

    def probe(self, root, code):
        inside = os.path.normcase(os.path.dirname(root)) == os.path.normcase(hz_r15.PROBE_DIR)
        if code == hz_r15.PROBE_CODE and not inside:
            self.err(root, code, 'R15-PROBE ZZ is the tools\' probe code: only under content\\r15\\staging\\_probe')

    def kinds(self, root, code):
        grp = self.reg.get(code, {}).get('group', '')
        allowed = hz_r15.KINDS.get(grp, ())
        seen = set()
        for p, kind, t, e in self.entries(root):
            if kind in allowed or (kind, p) in seen:
                continue
            if kind == 'InterfaceArtInfo' and code == 'LO':
                continue        # DECISIONS_R15 12: the sky chart's plate, Horizons_LO_CIV4ArtDefines_Interface.xml
            seen.add((kind, p))
            if kind == 'ProjectInfo' and code not in hz_r15.PROJECT_CODES:
                self.err(p, t, 'R15-KIND a ProjectInfo outside LW: the one team project is LW\'s (plan/items_r15.tsv)')
                continue
            self.err(p, t, 'R15-KIND a %s in batch %s (group "%s"): it stages %s' % (
                HINT.get(kind, kind), code, grp, ', '.join(allowed) or 'no game XML but GameText'))
        for base, dirs, files in os.walk(root):
            rel = os.path.relpath(base, root)
            if any(x.startswith('_') for x in rel.split(os.sep) if x != '.'):
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if not d.startswith('_') and d != '__pycache__']
            for f in files:
                if f.lower().endswith('.py') and grp not in hz_r15.PYTHON_GROUPS:
                    self.err(os.path.join(base, f), '', 'R15-KIND a Python file outside _work in a %s batch: only LV / LO '
                                                         'stage Python - generators belong in _work' % (grp or '?'))

    def ascii(self, root):
        for p in V11.game_files(root):
            if not p.lower().endswith('.xml'):
                continue
            b = open(p, 'rb').read()
            bad = [i for i, c in enumerate(b) if c > 127]
            if bad:
                self.err(p, '', 'R15-ASCII %d non-ASCII bytes, the first in line %d' % (len(bad), b[:bad[0]].count(b'\n') + 1))

    def homes(self, root):
        glob_t = V11.global_techs()
        for p, kind, t, e in self.entries(root):
            if kind not in MAIN:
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
                    self.err(p, t, 'R15-HOME <%s>%s is a DISABLED technology: nobody can research it - dead content' % (tag, x))
                if tag == 'TechTypes' and x in glob_t:
                    self.err(p, t, 'R15-HOME <TechTypes> names %s, a bGlobal technology: only one team in the world can '
                                   'ever have it' % x)

    def every(self, root):
        for p, kind, t, e in self.entries(root):
            if kind == 'BuildingInfo' and V11.child(e, 'GlobalBuildingExtraCommerces') is not None:
                self.err(p, t, 'R15-EVERY <GlobalBuildingExtraCommerces>: a "+N from every X" bonus doubles on a '
                               'recalculation (PYTHON_SPEC_R15 5) - use CommerceChanges / GlobalCommerceModifiers')

    def markers(self, root, code):
        stars = _star_keys()
        n = 0
        for p, kind, t, e in self.entries(root):
            if kind != 'BuildingInfo':
                continue
            m = hz_r15.MARKER_RE.match(t or '')
            if code != 'LK':
                if m:
                    self.err(p, t, 'R15-MARK a stage marker Type outside LK: the 48 markers are LK\'s')
                continue
            if not m or m.group(1) not in stars:
                self.err(p, t, 'R15-MARK LK stages only BUILDING_HZ_LV_<STAR>_S1..S4 with STAR a key of plan\\ships_r15.tsv')
                continue
            n += 1
            if V11.ctext(e, 'iCost') != '-1':
                self.err(p, t, 'R15-MARK iCost %s: a marker is never built (iCost -1)' % (V11.ctext(e, 'iCost') or 'missing'))
            pt = V11.ctext(e, 'PrereqTech')
            if pt and pt != 'NONE':
                self.err(p, t, 'R15-MARK <PrereqTech>%s: a marker has no technology (Python gives it)' % pt)
            if V11.ctext(e, 'bNeverCapture') != '1':
                self.err(p, t, 'R15-MARK bNeverCapture is not 1: a captured capital would carry the colony\'s marker away')
            extra = sorted(set(V11.ln(c) for c in e.iter() if isinstance(c.tag, str) and c is not e)
                           - DEPARTURE_HALL_TAGS)
            if extra:
                self.warn(p, t, 'R15-MARK tags the live Departure Hall does not prove: %s' % ', '.join(extra))
        if code == 'LK':
            NOTES15.append('R15-MARK LK stages %d of %d stage markers' % (n, 4 * len(stars)))

    def stories(self, root, code):
        for p, kind, t, e in self.entries(root):
            if kind != 'EventTriggerInfo':
                continue
            pc = V11.ctext(e, 'PythonCanDo')
            br = V11.child(e, 'BuildingsRequired')
            gated = br is not None and any(v for _pp, v in V11.leaves(br))
            row = self.plan.get(t)
            want = ''
            if t == 'EVENTTRIGGER_HZ_LV_PULSE':
                want = 'hzVoyagesPulse'
            elif row and row[3].startswith('hzVoyagesStory') and not row[3].split(':', 1)[-1].strip().startswith('none'):
                want = 'hzVoyagesStory'
            if want and pc != want:
                self.err(p, t, 'R15-STORY <PythonCanDo>%s</PythonCanDo>: the plan (events_r15.tsv / PYTHON_SPEC_R15) asks '
                               'for %s' % (pc or '(none)', want))
            elif pc and pc not in self.hooks:
                self.warn(p, t, 'R15-STORY <PythonCanDo>%s</PythonCanDo> is not a round-15 hook (%s)'
                          % (pc, ' / '.join(sorted(self.hooks))))
            if not pc and not gated:
                self.err(p, t, 'R15-STORY no <PythonCanDo> and no BuildingsRequired: an ungated round-15 story')
            if V11.ctext(e, 'bPickPlot') == '1':
                self.warn(p, t, 'R15-STORY bPickPlot 1: round-15 stories pick a city (bPickCity), not a plot')

    def planned(self, root, code):
        have = set()
        for p, kind, t, e in self.entries(root):
            if not t:
                continue
            have.add(t)
            row = self.plan.get(t)
            if row and row[0] != code and code != hz_r15.PROBE_CODE:
                self.err(p, t, 'R15-PLAN %s is batch %s\'s in the plan (%s)' % (t, row[0], row[1]))
            elif row is None and kind in ('BuildingInfo', 'ProjectInfo', 'EventTriggerInfo') \
                    and code != hz_r15.PROBE_CODE:
                self.warn(p, t, 'R15-PLAN %s is not a Type of the plan (items / events / techs_r15.tsv): say why in notes' % t)
        owed = [t for t, v in self.plan.items() if v[0] == code and v[1] != 'technology' and t not in have]
        if owed:
            NOTES15.append('R15-PLAN %s: %d plan row(s) not staged yet (%s%s)' % (
                code, len(owed), ' '.join(owed[:4]), ' ...' if len(owed) > 4 else ''))


# ---------------------------------------------------------------------------------------------------- main
_deferred = []


def _print(*a, **k):
    s = ' '.join(str(x) for x in a)
    if s.startswith('ERRORS: ') and 'WARNINGS: ' in s:
        _deferred.append(s)
        return
    if s.startswith('round 11: judged against'):
        s = re.sub(r'\d+ round-11 technologies \([^)]*\)', '%d round-15 planned technologies (%s)' % (
            len(hz_r15.load_tech_plan()[0]), os.path.basename(hz_r15.TECH_PLAN)), s)
        s = s.replace('round 11: judged', 'round 15 (round 11 base): judged')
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
    print('== round 15: validate_r13 / validate_r11 with round 15\'s facts (registry %s, nothing before live column %d, '
          '%d planned technologies, %d plan Types, base %s) + the R15-* rules'
          % (os.path.basename(hz_r15.REGISTRY), hz_r15.FIRST_COLUMN, len(hz_r15.load_tech_plan()[0]),
             len(hz_r15.plan_types()), os.path.basename(hz_r11.REFS)))
    V13.ROOTS[:] = roots
    V11.print = _print
    try:
        rc = V11.main(roots)
    finally:
        del V11.print
    for n in r15_as_r11.NOTES + NOTES15:
        print('round 15 note: ' + n)
    if RUN15['cut']:
        print('round 15 note: %d R11-CUT line(s) shown as R15-CUTOFF' % RUN15['cut'])
    if RUN15['marks']:
        print('round 15 note: %d base line(s) on markers dropped (no technology / no price: R15-MARK)' % RUN15['marks'])
    if RUN15['hooks']:
        print('round 15 note: %d base line(s) on the voyages hooks dropped (R15-HOOK)' % RUN15['hooks'])
    if RUN15['pytext']:
        print('round 15 note: %d "text key is not referenced" line(s) dropped: read by the staged Python (R15-PYTEXT)'
              % RUN15['pytext'])
    if RUN15['gates']:
        print('round 15 note: %d trigger(s) exempt from the cut-off by their late buildings (R15-GATE)' % RUN15['gates'])
    for s in _deferred:
        print(s)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
