# -*- coding: utf-8 -*-
"""Round 14 "Cavalcade" validator (r14-tools, 2026-12-05): round 13's validator stack with round 14's facts + R14-*.

    python validate_r14.py <content\\r14\\staging\\<B>> [more batch folders]
    python validate_r14.py --rules          the rule table (R11-*, R13-*, R14-*)

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR, 2 on bad usage.

What it is: HZ\\tools\\validate_r13.py -> validate_r11.py -> the validator stack of rounds 1-10 (tag whitelist per kind,
identifiers, techs, text keys, art paths, Types new and unique, the house cost table at the technology's cost_col,
the GameText schema, names against every kind, R13-COLON: no ":" in a Description), imported READ-ONLY and run in this
process with round 14's facts (r14_as_r11.py): registry = content\\r14\\BATCHES_R14.tsv + DECISIONS_R14 10's codes,
cut-off = nothing before column 40, the round-14 planned technologies of content\\r14\\plan\\techs_r14.tsv (valid tech
references with their planned column and cost_col), judging base = content\\r14\\tools\\hz_refs_r14.json (the game as
installed) + round 13's staged batches (HZ\\staging) + the other round-14 batches (content\\r14\\staging) + the claims.
Nothing is written outside content\\r14\\tools (no bytecode; the live-model cache of merge entries goes to
content\\r14\\tools\\_cache). Round-14 rules: --rules, R14-*.
Proof switches: HZ_R14_STAGING (another round-14 staging root), HZ_R14_TECH_PLAN (another techs_r14.tsv).
"""
import collections
import glob
import io
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r14       # noqa: E402
import r14_as_r11   # noqa: E402  (first: hz_r11 carries round 14's facts)
import hz_r11       # noqa: E402
import validate_r13 as V13  # noqa: E402   (imports validate_r11 with round 14's REFS; adds R13-COLON)
import names_r11    # noqa: E402
import names_r14    # noqa: E402

V11 = V13.V11
HV, V7, V8 = V11.HV, V11.V7, V11.V8
E, W, I = 'ERROR', 'WARN', 'INFO'
RUN14 = {'notes': [], 'cut': 0}
CACHE_DIR = os.path.join(HERE, '_cache')

# names: round 14's index (live + round 13 staged + round 14 staged + claims + planned techs) for R11-NAME
names_r11.build_index = names_r14.build_index


def rule(rid, level, text):
    V11.RULES[rid] = (level, text)


rule('R14-BASE', I, 'round 11\'s and 13\'s rules judge round 14 (content/r14/tools/r14_as_r11.py): registry BATCHES_R14.tsv '
     '+ DECISIONS_R14 10 codes; judged against hz_refs_r14.json (installed game), round 13 staged (HZ/staging), the other '
     'round-14 batches (content/r14/staging) and claims_r14.tsv; R11-CUT lines read R14-CUTOFF')
rule('R14-CUTOFF', E, 'DECISIONS_R14 7: the main technology of every building (PrereqTech) and civic (TechPrereq) is at '
     'column %d or later - the live column (iGridX of the installed tree) or, for a round-14 planned technology, its '
     'column in plan/techs_r14.tsv; NONE / missing is an error (no tech-less civic: no new category). A planned '
     'technology without a column is a WARNING' % hz_r14.FIRST_COLUMN)
rule('R14-KIND', E, 'ROUND14_GUIDE 2: a round-14 batch stages BuildingInfo and CivicInfo entries and texts only - no unit, '
     'promotion, event, project, resource, improvement / build / route, specialist, religion, corporation, civic '
     'category, art define (building and movie defines are generated) and no Python file (outside _ folders)')
rule('R14-HOME', E, 'no home on a bGlobal (religion-founding) or disabled technology: PrereqTech and every TechTypes '
     'entry of a building, TechPrereq of a civic (R11-GLOBAL covers the main technology too)')
rule('R14-CIVIC', E, 'PRIMER 4.6: a civic is a NEW Type (never a merge entry, never a live Type restated), its '
     'CivicOptionType names an EXISTING category; WARNING for iAIWeight above 10 or iInflation not 0')
rule('R14-RUNGS', E, 'DECISIONS_R14 10: no civic category beyond %d rungs, counting the live civics (core + loaded '
     'modules) + every staged round-14 civic batch + the folders of this run' % hz_r14.MAX_RUNGS)
rule('R14-PROBE', E, 'code ZZ is the tools\' probe: only in content/r14/staging/_probe/ZZ')
rule('R14-LANG', W, 'a new CIVICOPTION_LANGUAGE rung: round 11\'s R11-LANG table does not know it (WARNING, not R11-LANG\'s '
     'error) - the coordinator extends the ladder table; the rung out-earns every earlier rung')
rule('R14-F1', W, 'a code not in BATCHES_R14.tsv while that file does not exist yet, free by DECISIONS_R14 8 (not used by '
     'an earlier round, not a folder in HZ/staging, not in research/pack_batches_r14.tsv): accepted as a WARNING')

ALLOWED = ('BuildingInfo', 'CivicInfo', 'TechInfo')         # TechInfo: R11-F3 warns (techs come from the weave)
MAIN = {'BuildingInfo': ('PrereqTech',), 'CivicInfo': ('TechPrereq',)}


def code_of(f):
    return V11.batch_of_file(f)


def r14_codes():
    return set(hz_r14.load_registry()[0])


# ---------------------------------------------------------------------------------------------------- base staging
_chain_ext = HV.external_defs


def external_defs(files, R):
    """the chain reads HZ\\staging (round 13 staged, earlier rounds); round 14's other batches are added here"""
    out = _chain_ext(files, R)
    old = HV.STAGING
    HV.STAGING = hz_r14.STAGING14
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
    """round 8's live model for merge entries; its cache goes to content\\r14\\tools\\_cache, never content\\r8"""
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


# ---------------------------------------------------------------------------------------------------- report filter
_BaseReport = HV.Report


class Report14(_BaseReport):
    def _keep(self, level, f, entry, msg):
        k = super(Report14, self)._keep(level, f, entry, msg)
        if k is None:
            return None
        code = code_of(f)
        if code not in r14_codes():
            return k
        level, msg = k
        if msg.startswith('R11-CUT ') and not msg.startswith('R11-CUT exemption'):
            RUN14['cut'] += 1
            msg = 'R14-CUTOFF ' + msg[len('R11-CUT '):]
            msg = msg.replace('DECISIONS_R11 3', 'DECISIONS_R14 7').replace('round 11', 'round 14')
            return level, msg
        if msg.startswith('R11-F1 ') and 'is not a batch of' in msg:
            st = names_r14.code_state(code)
            if st == 'free':
                return W, ('R14-F1 %s is not registered yet (content\\r14\\BATCHES_R14.tsv does not exist): free by '
                           'DECISIONS_R14 8 - accepted until the registry exists' % code)
            return E, 'R11-F1 %s is not a batch of round 14 (%s)' % (code, st)
        if msg.startswith('R11-LANG ') and 'is no rung of decision 6.4' in msg:
            return W, ('R14-LANG %s a new language rung: round 11\'s ladder table (DECISIONS_R11 6.4, tools\\language_ladder.py) '
                       'does not know it - the coordinator extends the table; the rung must out-earn every earlier rung '
                       '(PRIMER 4.6) - say its gold / research and its neighbours in notes' % (entry or ''))
        if msg.startswith('R11-'):
            msg = msg.replace('BATCHES_R11.tsv', 'BATCHES_R14.tsv').replace('python tools\\names_r11.py',
                                                                            'python content\\r14\\tools\\names_r14.py')
        return level, msg


HV.Report = Report14
_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R14(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r14.py', '', 'TOOL FAULT in the round-14 checks (report to r14-tools): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all


# ---------------------------------------------------------------------------------------------------- live civics
_live_civ = []


def live_civics():
    """({civic Type: category}, set of categories) of the INSTALLED game: core files + loaded modules (refs)"""
    if _live_civ:
        return _live_civ[0]
    files = glob.glob(os.path.join(hz_r14.MOD, 'Assets', 'XML', '**', '*CivicInfos.xml'), recursive=True)
    ofiles = glob.glob(os.path.join(hz_r14.MOD, 'Assets', 'XML', '**', '*CivicOptionInfos.xml'), recursive=True)
    try:
        import json
        leaves = json.load(io.open(hz_r11.REFS, encoding='utf-8')).get('module_leaves', [])
    except Exception:
        leaves = []
    for rel in leaves:
        d = os.path.join(hz_r14.MOD, rel)
        files += glob.glob(os.path.join(d, '**', '*CivicInfos.xml'), recursive=True)
        ofiles += glob.glob(os.path.join(d, '**', '*CivicOptionInfos.xml'), recursive=True)
    civ, opts = {}, set()
    for p in sorted(set(files)):
        for kind, t, e in V11.entries_of(p):
            if kind == 'CivicInfo':
                cat = V11.ctext(e, 'CivicOptionType')
                if cat or t not in civ:
                    civ[t] = cat or civ.get(t, '')
    for p in sorted(set(ofiles)):
        for kind, t, e in V11.entries_of(p):
            if kind == 'CivicOptionInfo':
                opts.add(t)
    _live_civ.append((civ, opts))
    return _live_civ[0]


def staged_civics(paths):
    """{civic Type: (category, batch)} of every staged round-14 civic batch + the given folders (non-merge files)"""
    out = {}
    roots = [d for d in glob.glob(os.path.join(hz_r14.STAGING14, '*')) if re.match(r'^[A-Z]{2}$', os.path.basename(d))]
    for r in roots + list(paths):
        code = os.path.basename(os.path.normpath(r)).upper()
        for p in V11.game_files(r):
            fn = os.path.basename(p).lower()
            if fn.startswith('zdepend_') or not fn.endswith('civicinfos.xml'):
                continue
            for kind, t, e in V11.entries_of(p):
                if kind == 'CivicInfo':
                    out[t] = (V11.ctext(e, 'CivicOptionType'), code)
    return out


# ---------------------------------------------------------------------------------------------------- round-14 checks
class R14(object):
    FORBIDDEN_HINT = {'UnitInfo': 'units', 'PromotionInfo': 'promotions', 'EventInfo': 'events',
                      'EventTriggerInfo': 'events', 'ProjectInfo': 'projects', 'BonusInfo': 'resources',
                      'ImprovementInfo': 'improvements', 'BuildInfo': 'builds', 'RouteInfo': 'routes',
                      'CivicOptionInfo': 'a new civic category', 'BuildingArtInfo': 'a building art define (generated '
                      'by the tools)', 'MovieArtInfo': 'a movie art define (generated by the tools)'}

    def __init__(self, ctx):
        self.ctx, self.R, self.rep = ctx, ctx.R, ctx.rep
        self.relname = getattr(ctx, 'relname', None) or (lambda p: p)
        self.roots = [os.path.abspath(r) for r in ctx.roots]
        self.codes = [os.path.basename(os.path.normpath(r)).upper() for r in self.roots]

    def err(self, path, t, msg):
        self.rep.err(self.relname(path), t, msg)

    def warn(self, path, t, msg):
        self.rep.warn(self.relname(path), t, msg)

    def run(self):
        mine = r14_codes()
        for root, code in zip(self.roots, self.codes):
            if code not in mine:
                continue
            self.probe(root, code)
            self.kinds(root, code)
            self.homes(root, code)
            self.civics(root, code)
        self.rungs([r for r, c in zip(self.roots, self.codes) if c in mine])

    def probe(self, root, code):
        inside = os.path.normcase(os.path.dirname(root)) == os.path.normcase(hz_r14.PROBE_DIR)
        if code == hz_r14.PROBE_CODE and not inside:
            self.err(root, code, 'R14-PROBE ZZ is the tools\' probe code: only under content\\r14\\staging\\_probe')

    def kinds(self, root, code):
        for p in V11.game_files(root):
            if 'gametext' in os.path.basename(p).lower():
                continue
            seen = set()
            for kind, t, e in V11.entries_of(p):
                if kind in ALLOWED or kind in seen:
                    continue
                seen.add(kind)
                self.err(p, t, 'R14-KIND a %s: round 14 adds no %s (ROUND14_GUIDE 2: buildings, wonders, civics and '
                               'woven techs only)' % (kind, self.FORBIDDEN_HINT.get(kind, kind)))
        for base, dirs, files in os.walk(root):
            rel = os.path.relpath(base, root)
            if any(x.startswith('_') for x in rel.split(os.sep) if x != '.'):
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if not d.startswith('_') and d != '__pycache__']
            for f in files:
                if f.lower().endswith('.py'):
                    self.err(os.path.join(base, f), '', 'R14-KIND a Python file outside _work: round 14 has no Python '
                                                       '(ROUND14_GUIDE 2) - generators belong in _work')

    def homes(self, root, code):
        glob_t = V11.global_techs()
        for p in V11.game_files(root):
            fn = os.path.basename(p).lower()
            if 'gametext' in fn:
                continue
            for kind, t, e in V11.entries_of(p):
                if kind not in MAIN:
                    continue
                main = V11.ctext(e, MAIN[kind][0])
                techs = [(MAIN[kind][0], main)]
                tt = V11.child(e, 'TechTypes')
                if tt is not None:
                    techs += [('TechTypes', v) for _pp, v in V11.leaves(tt) if v]
                for tag, x in techs:
                    if not x or x == 'NONE':
                        continue
                    rec = self.R['techs'].get(x)
                    if rec is not None and not rec.get('enabled', True) and x != 'TECH_DUMMY':
                        self.err(p, t, 'R14-HOME <%s>%s is a DISABLED technology: nobody can ever research it (one of the '
                                       '119 late disabled techs) - dead content' % (tag, x))
                    if tag == 'TechTypes' and x in glob_t:
                        self.err(p, t, 'R14-HOME <TechTypes> names %s, a bGlobal technology: only one team in the world '
                                       'can ever have it (CvPlayer.cpp 8365)' % x)
                    if rec is not None and rec.get('r11') and rec.get('gx') is None and tag == MAIN[kind][0]:
                        self.warn(p, t, 'R14-CUTOFF %s is a round-14 planned technology without a column in '
                                        'plan\\techs_r14.tsv: the cut-off is not checked' % x)

    def civics(self, root, code):
        civ, opts = live_civics()
        for p in V11.game_files(root):
            fn = os.path.basename(p).lower()
            if 'gametext' in fn:
                continue
            for kind, t, e in V11.entries_of(p):
                if kind != 'CivicInfo':
                    continue
                if fn.startswith('zdepend_'):
                    self.err(p, t, 'R14-CIVIC a merge entry for a civic: never merge a civic (PRIMER 4.6, ROUND14_GUIDE '
                                   '4.4) - civics are new Types in Horizons_%s_CIV4CivicInfos.xml' % code)
                    continue
                if t in civ:
                    self.err(p, t, 'R14-CIVIC %s is a LIVE civic (category %s): never restate or move a live civic'
                             % (t, civ[t] or '?'))
                cat = V11.ctext(e, 'CivicOptionType')
                if not cat:
                    self.err(p, t, 'R14-CIVIC no <CivicOptionType>: the engine files it under the LAST category')
                elif cat not in opts:
                    self.err(p, t, 'R14-CIVIC CivicOptionType %s is no live category (round 14 adds no category; live: %d)'
                             % (cat, len(opts)))
                aw = V11.ctext(e, 'iAIWeight')
                if re.match(r'^-?\d+$', aw or '') and int(aw) > 10:
                    self.warn(p, t, 'R14-CIVIC iAIWeight %s: it counts PER CITY (memory c2c-ai-civic-value-rules), at most '
                                    '10' % aw)
                inf = V11.ctext(e, 'iInflation')
                if inf and inf != '0':
                    self.warn(p, t, 'R14-CIVIC iInflation %s: PRIMER 4.6 keeps it 0' % inf)

    def rungs(self, roots):
        civ, opts = live_civics()
        st = staged_civics(roots)
        if not st:
            return
        mine = set(t for r in roots for p in V11.game_files(r)
                   if os.path.basename(p).lower().endswith('civicinfos.xml')
                   and not os.path.basename(p).lower().startswith('zdepend_')
                   for kind, t, e in V11.entries_of(p) if kind == 'CivicInfo')
        live_n = collections.Counter(c for c in civ.values() if c)
        new = collections.defaultdict(list)
        for t, (cat, b) in st.items():
            if t not in civ and cat:
                new[cat].append((t, b))
        for cat, lst in sorted(new.items()):
            n = live_n[cat] + len(lst)
            by = collections.Counter(b for _t, b in lst)
            RUN14['notes'].append('R14-RUNGS %s: live %d + round 14 %d (%s) = %d of %d' % (
                cat, live_n[cat], len(lst), ' '.join('%s %d' % kv for kv in sorted(by.items())), n, hz_r14.MAX_RUNGS))
            if n > hz_r14.MAX_RUNGS:
                for t, b in lst:
                    if t in mine:
                        self.err(self._file_of(roots, t), t, 'R14-RUNGS category %s would hold %d civics (live %d + '
                                 'round 14 %d: %s): no category beyond %d (DECISIONS_R14 10) - drop the weakest new row'
                                 % (cat, n, live_n[cat], len(lst), ' '.join('%s %d' % kv for kv in sorted(by.items())),
                                    hz_r14.MAX_RUNGS))

    @staticmethod
    def _file_of(roots, t):
        for r in roots:
            for p in V11.game_files(r):
                if os.path.basename(p).lower().endswith('civicinfos.xml') and \
                        any(x[1] == t for x in V11.entries_of(p)):
                    return p
        return roots[0] if roots else ''


# ---------------------------------------------------------------------------------------------------- main
_deferred = []


def _print(*a, **k):
    s = ' '.join(str(x) for x in a)
    if s.startswith('ERRORS: ') and 'WARNINGS: ' in s:
        _deferred.append(s)
        return
    if s.startswith('round 11: judged against'):
        s = re.sub(r'\d+ round-11 technologies \([^)]*\)', '%d round-14 planned technologies (%s)' % (
            len(hz_r14.load_tech_plan()[0]), os.path.basename(hz_r14.TECH_PLAN)), s)
        s = s.replace('round 11: judged', 'round 14 (round 11 base): judged')
        print(s)
        return
    print(*a, **k)


def main(argv):
    if '--rules' in argv:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        print(V11.rules_text())
        return 0
    roots = [os.path.abspath(a) for a in argv if not a.startswith('--')]
    if not roots:
        print(__doc__)
        return 2
    print('== round 14: validate_r13 / validate_r11 with round 14\'s facts (registry %s + decision-10 codes, nothing '
          'before column %d, %d planned technologies, base %s) + the R14-* rules'
          % ('BATCHES_R14.tsv' if os.path.isfile(hz_r14.REGISTRY) else '(BATCHES_R14.tsv not yet)', hz_r14.FIRST_COLUMN,
             len(hz_r14.load_tech_plan()[0]), os.path.basename(hz_r11.REFS)))
    V13.ROOTS[:] = roots
    V11.print = _print
    try:
        rc = V11.main(roots)
    finally:
        del V11.print
    for n in r14_as_r11.NOTES + RUN14['notes']:
        print('round 14 note: ' + n)
    if RUN14['cut']:
        print('round 14 note: %d R11-CUT line(s) shown as R14-CUTOFF' % RUN14['cut'])
    for s in _deferred:
        print(s)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
