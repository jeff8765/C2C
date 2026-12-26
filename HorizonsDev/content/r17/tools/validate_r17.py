# -*- coding: utf-8 -*-
"""Round 17 "Mosaic" validator (r17-tools, 2026-12-19): round 13's validator stack with round 17's facts + R17-*.

    python -B validate_r17.py <content\\r17\\staging\\<B>> [more batch folders]
    python -B validate_r17.py --rules          the rule table (R11-*, R13-*, R17-*)

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR, 2 on bad usage.

What it is: a copy of content\\r16\\tools\\validate_r16.py with round 16's Sunward rules (markers, stories, features,
overrides) taken out and round 17's infill rules put in. HZ\\tools\\validate_r13.py -> validate_r11.py -> the validator
stack of rounds 1-10 (tag whitelist per kind, identifiers, techs, text keys, art paths, Types new and unique, the house
cost table at the technology's cost_col, the GameText schema, names against every kind, World / National Wonder
conventions, R11-SPACE for space-only buildings, R13-COLON: no ":" in a Description), imported READ-ONLY and run in
this process with round 17's facts (r17_as_r11.py): registry = content\\r17\\BATCHES_R17.tsv, no cut-off, no planned
technology, judging base = content\\r17\\tools\\hz_refs_r17.json (the game as installed, rounds 1-16 + the raise) + the
other round-17 batches (content\\r17\\staging) + the claims. Nothing is written outside content\\r17\\tools (no
bytecode; the live-model cache of merge entries goes to content\\r17\\tools\\_cache). Round-17 rules: --rules, R17-*.
Proof switches: HZ_R17_STAGING (another round-17 staging root), HZ_R17_PLAN (another thin_techs table).
"""
import collections
import glob
import io
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r17       # noqa: E402
import r17_as_r11   # noqa: E402  (first: hz_r11 carries round 17's facts)
import hz_r11       # noqa: E402
import validate_r13 as V13  # noqa: E402   (imports validate_r11 with round 17's REFS; adds R13-COLON)
import names_r11    # noqa: E402
import names_r17    # noqa: E402

V11 = V13.V11
HV, V7, V8 = V11.HV, V11.V7, V11.V8
E, W, I = 'ERROR', 'WARN', 'INFO'
RUN17 = collections.Counter()
NOTES17 = []
CACHE_DIR = os.path.join(HERE, '_cache')

names_r11.build_index = names_r17.build_index


def rule(rid, level, text):
    V11.RULES[rid] = (level, text)


rule('R17-BASE', I, 'round 11\'s and 13\'s rules judge round 17 (content/r17/tools/r17_as_r11.py): registry BATCHES_R17.tsv; '
     'judged against hz_refs_r17.json (installed game, rounds 1-16 + the building raise), the other round-17 batches '
     '(content/r17/staging) and claims_r17.tsv; no cut-off (R11-CUT fires only for a building without technology)')
rule('R17-KIND', E, 'a round-17 batch stages BuildingInfo entries (new Types, never a zDepend_ merge entry), the '
     'BuildingArtInfo of ITS OWN buildings (ART_DEF_<building Type>) and GameText - nothing else; no Python file outside '
     '_ folders (generators belong in _work)')
rule('R17-HOME', E, 'DECISIONS_R17 4.1: every building\'s PrereqTech is a plan technology OF ITS BATCH '
     '(research/thin_techs_r17.tsv); every TechTypes entry is a technology of an EARLIER live column than the PrereqTech; '
     'no disabled or bGlobal (religion-founding) technology anywhere')
rule('R17-NEED', W, 'DECISIONS_R17 4.1: each plan row of the batch gets at least `need` buildings homed on it (WARNING until '
     'met; a row with more than need + 1: WARNING); the batch holds at most need + 15 %% of its plan (floor): ERROR '
     'above it. R17-MIX (WARNING, decision 4.3): fewer than a quarter of the batch\'s items are wonders')
rule('R17-GENERAL', E, 'DECISIONS_R17 1 + 4.6: no religion / corporation / civic gate (PrereqReligion, StateReligion, '
     'bNeedStateReligionInCity, ReligionType, PrereqCorporation, FoundsCorporation, PrereqAndCivics, PrereqOrCivics, '
     'bRequiresActiveCivics, HolyCity), no culture-unit building (_CULTURE_); a resource gate (Bonus, PrereqBonuses, '
     'PrereqVicinityBonuses, RawVicinityBonus, PrereqRawVicinityBonuses, VicinityBonus) only on a bonus whose '
     'TechCityTrade is at or before the building\'s column (ERROR); more than a third of a batch resource-gated: WARNING; '
     'map category: MAPCATEGORY_EARTH alone in every batch but FS (FS: as the technology\'s own buildings, R11-SPACE)')
rule('R17-LIFE', E, 'DECISIONS_R17 4.7: an ObsoleteTech (an enabled one; a disabled tech never comes) is at least %d live '
     'columns after the building\'s column (the largest column of PrereqTech + TechTypes)' % hz_r17.LIFE_MIN)
rule('R17-PREFIX', E, 'every new round-17 building Type starts with %s; its art define is ART_DEF_<Type>; its text keys '
     'TXT_KEY_<Type>[_PEDIA|_STRATEGY|_HELP] (the base warns on other keys)' % hz_r17.PREFIX)
rule('R17-EVERY', E, 'no <GlobalBuildingExtraCommerces> ("+N from every X in your empire"): it doubles on a recalculation '
     '(ROUND14_GUIDE)')
rule('R17-ASCII', E, 'every byte of a staged XML file is ASCII (write accented letters as plain letters)')
rule('R17-PROBE', E, 'code ZZ is the tools\' probe: only in content/r17/staging/_probe/ZZ')

MAIN = {'BuildingInfo': 'PrereqTech'}
HINT = {'UnitInfo': 'units', 'PromotionInfo': 'promotions', 'CivicInfo': 'civics', 'BonusInfo': 'resources',
        'TechInfo': 'technologies', 'ProjectInfo': 'projects', 'EventInfo': 'events', 'EventTriggerInfo': 'events',
        'ImprovementInfo': 'improvements', 'BuildInfo': 'builds', 'RouteInfo': 'routes', 'FeatureInfo': 'features',
        'MovieArtInfo': 'a movie art define (the splash define is generated in Stage B)', 'SpecialistInfo': 'specialists'}
FAITH_GATES = ('PrereqReligion', 'StateReligion', 'bNeedStateReligionInCity', 'ReligionType', 'PrereqCorporation',
               'FoundsCorporation', 'PrereqAndCivics', 'PrereqOrCivics', 'bRequiresActiveCivics', 'HolyCity')
BONUS_GATES = ('Bonus', 'PrereqBonuses', 'PrereqVicinityBonuses', 'RawVicinityBonus', 'PrereqRawVicinityBonuses',
               'VicinityBonus')
EARTH = 'MAPCATEGORY_EARTH'


def code_of(f):
    return V11.batch_of_file(f)


def r17_codes():
    return set(hz_r17.load_registry()[0])


# ---------------------------------------------------------------------------------------------------- base staging
_chain_ext = HV.external_defs


def external_defs(files, R):
    """the chain reads HZ\\staging (earlier rounds, all installed); round 17's other batches are added here"""
    out = _chain_ext(files, R)
    old = HV.STAGING
    HV.STAGING = hz_r17.STAGING17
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
    """round 8's live model for merge entries; its cache goes to content\\r17\\tools\\_cache, never content\\r8"""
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


class Report17(_BaseReport):
    def _keep(self, level, f, entry, msg):
        k = super(Report17, self)._keep(level, f, entry, msg)
        if k is None:
            return None
        code = code_of(f)
        if code not in r17_codes():
            return k
        level, msg = k
        if msg.startswith('R11-CUT ') and not msg.startswith('R11-CUT exemption'):
            RUN17['cut'] += 1
            msg = msg.replace('DECISIONS_R11 3', 'DECISIONS_R17 4.1').replace('round 11', 'round 17')
            return level, msg
        if msg.startswith('R11-'):
            msg = msg.replace('BATCHES_R11.tsv', 'BATCHES_R17.tsv').replace(
                'python tools\\names_r11.py', 'python -B content\\r17\\tools\\names_r17.py')
        return level, msg


HV.Report = Report17
_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R17(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r17.py', '', 'TOOL FAULT in the round-17 checks (report to the tools agent): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all

# ---------------------------------------------------------------------------------------------------- live bonuses
_TRADE = {}


def bonus_trade():
    """{BONUS Type: TechCityTrade} of the installed game (core + loaded module BonusInfos; a later entry with a
    TechCityTrade wins, as a merge would)"""
    if _TRADE:
        return _TRADE
    files = glob.glob(os.path.join(hz_r17.MOD, 'Assets', 'XML', '**', '*BonusInfos.xml'), recursive=True)
    try:
        import json
        leaves = json.load(io.open(hz_r11.REFS, encoding='utf-8')).get('module_leaves', [])
    except Exception:
        leaves = []
    for rel in leaves:
        files += glob.glob(os.path.join(hz_r17.MOD, rel, '**', '*BonusInfos.xml'), recursive=True)
    for p in files:
        for kind, t, e in V11.entries_of(p):
            if kind == 'BonusInfo':
                tc = V11.ctext(e, 'TechCityTrade')
                if tc or t not in _TRADE:
                    _TRADE[t] = tc or _TRADE.get(t, '')
    _TRADE.setdefault('_loaded', '1')
    return _TRADE


# ---------------------------------------------------------------------------------------------------- round-17 checks
class R17(object):
    def __init__(self, ctx):
        self.ctx, self.R, self.rep = ctx, ctx.R, ctx.rep
        self.relname = getattr(ctx, 'relname', None) or (lambda p: p)
        self.roots = [os.path.abspath(r) for r in ctx.roots]
        self.codes = [os.path.basename(os.path.normpath(r)).upper() for r in self.roots]
        self.reg = hz_r17.load_registry()[0]

    def err(self, path, t, msg):
        self.rep.err(self.relname(path), t, msg)

    def warn(self, path, t, msg):
        self.rep.warn(self.relname(path), t, msg)

    def entries(self, root, merges=False):
        for p in V11.game_files(root):
            fn = os.path.basename(p).lower()
            if 'gametext' in fn or (fn.startswith('zdepend_') and not merges):
                continue
            for kind, t, e in V11.entries_of(p):
                yield p, kind, t, e

    def col(self, tech):
        rec = self.R['techs'].get(tech or '')
        if rec is None:
            return None
        return rec.get('gx', rec.get('x'))

    def run(self):
        mine = r17_codes()
        for root, code in zip(self.roots, self.codes):
            if code not in mine:
                continue
            self.probe(root, code)
            self.kinds(root, code)
            self.ascii(root)
            self.prefix(root, code)
            self.homes(root, code)
            self.general(root, code)
            self.life(root)
            self.every(root)
            self.need(root, code)

    def probe(self, root, code):
        inside = os.path.normcase(os.path.dirname(root)) == os.path.normcase(hz_r17.PROBE_DIR)
        if code == hz_r17.PROBE_CODE and not inside:
            self.err(root, code, 'R17-PROBE ZZ is the tools\' probe code: only under content\\r17\\staging\\_probe')

    def kinds(self, root, code):
        grp = self.reg.get(code, {}).get('group', '')
        allowed = hz_r17.KINDS.get(grp, ())
        seen = set()
        bld = set(t for p, kind, t, e in self.entries(root) if kind == 'BuildingInfo')
        for p, kind, t, e in self.entries(root, merges=True):
            if os.path.basename(p).lower().startswith('zdepend_') and (kind, p) not in seen:
                seen.add((kind, p))
                self.err(p, t, 'R17-KIND a zDepend_ merge file: round 17 restates no live entry (new Types only, decision 2)')
                continue
            if kind == 'BuildingArtInfo' and t and t[len('ART_DEF_'):] not in bld:
                self.err(p, t, 'R17-KIND an art define of no building of this batch (ART_DEF_<your building Type> only)')
            if kind in allowed or (kind, p) in seen:
                continue
            seen.add((kind, p))
            self.err(p, t, 'R17-KIND a %s in batch %s (group "%s"): round 17 stages %s and GameText only' % (
                HINT.get(kind, kind), code, grp, ', '.join(allowed) or 'nothing'))
        for base, dirs, files in os.walk(root):
            rel = os.path.relpath(base, root)
            if any(x.startswith('_') for x in rel.split(os.sep) if x != '.'):
                dirs[:] = []
                continue
            dirs[:] = [d for d in dirs if not d.startswith('_') and d != '__pycache__']
            for f in files:
                if f.lower().endswith('.py'):
                    self.err(os.path.join(base, f), '', 'R17-KIND a Python file outside _work: round 17 has no Python - '
                                                         'generators belong in _work')

    def ascii(self, root):
        for p in V11.game_files(root):
            if not p.lower().endswith('.xml'):
                continue
            b = open(p, 'rb').read()
            bad = [i for i, c in enumerate(b) if c > 127]
            if bad:
                self.err(p, '', 'R17-ASCII %d non-ASCII bytes, the first in line %d' % (len(bad), b[:bad[0]].count(b'\n') + 1))

    def prefix(self, root, code):
        for p, kind, t, e in self.entries(root):
            if kind == 'BuildingInfo' and t and not t.startswith(hz_r17.PREFIX):
                self.err(p, t, 'R17-PREFIX a new round-17 building Type without %s' % hz_r17.PREFIX)
            if kind == 'BuildingInfo' and t:
                art = V11.ctext(e, 'ArtDefineTag')
                if art and art != 'ART_DEF_' + t:
                    self.err(p, t, 'R17-PREFIX <ArtDefineTag>%s: must be ART_DEF_%s' % (art, t))

    def techs_of(self, e):
        out = [('PrereqTech', V11.ctext(e, 'PrereqTech'))]
        tt = V11.child(e, 'TechTypes')
        if tt is not None:
            out += [('TechTypes', v) for _pp, v in V11.leaves(tt) if v]
        return [(tag, x) for tag, x in out if x and x != 'NONE']

    def homes(self, root, code):
        glob_t = V11.global_techs()
        rows = hz_r17.plan_of(code)
        for p, kind, t, e in self.entries(root):
            if kind not in MAIN:
                continue
            techs = self.techs_of(e)
            for tag, x in techs:
                rec = self.R['techs'].get(x)
                if rec is not None and not rec.get('enabled', True) and x != 'TECH_DUMMY':
                    self.err(p, t, 'R17-HOME <%s>%s is a DISABLED technology: nobody can research it - dead content' % (tag, x))
                if x in glob_t:
                    self.err(p, t, 'R17-HOME <%s> names %s, a bGlobal technology: only one team in the world can ever '
                                   'have it' % (tag, x))
            pt = V11.ctext(e, 'PrereqTech')
            if not pt or pt == 'NONE':
                continue
            if pt not in rows:
                other = hz_r17.plan().get(pt)
                self.err(p, t, 'R17-HOME <PrereqTech>%s is no plan technology of batch %s (%s)' % (
                    pt, code, ('plan row of batch %s' % other['batch']) if other else 'not in thin_techs_r17.tsv'))
            c0 = self.col(pt)
            for tag, x in techs:
                if tag != 'TechTypes':
                    continue
                c = self.col(x)
                if c is None or c0 is None:
                    continue
                if c >= c0:
                    self.err(p, t, 'R17-HOME <TechTypes>%s is at live column %d, not earlier than the PrereqTech %s '
                                   '(column %d): the home must be the most advanced technology (decision 4.1)'
                             % (x, c, pt, c0))

    def general(self, root, code):
        trade = bonus_trade()
        n_items = n_gated = 0
        for p, kind, t, e in self.entries(root):
            if kind != 'BuildingInfo':
                continue
            n_items += 1
            if '_CULTURE_' in (t or ''):
                self.err(p, t, 'R17-GENERAL a culture-unit building (_CULTURE_ in the Type): not general (decision 1)')
            for g in FAITH_GATES:
                ch = V11.child(e, g)
                if ch is None:
                    continue
                v = V11.ctext(e, g)
                vals = [x for _pp, x in V11.leaves(ch) if x and x not in ('0', 'NONE')] if v is None or v == '' else \
                    ([v] if v not in ('0', 'NONE') else [])
                if vals:
                    self.err(p, t, 'R17-GENERAL <%s>%s: no religion / corporation / civic gate (decision 4.6)'
                             % (g, ' '.join(vals[:3])))
            cols = [self.col(x) for _tag, x in self.techs_of(e)]
            cols = [c for c in cols if c is not None]
            bcol = max(cols) if cols else None
            bonuses = []
            for g in BONUS_GATES:
                ch = V11.child(e, g)
                if ch is None:
                    continue
                v = V11.ctext(e, g)
                vals = [x for _pp, x in V11.leaves(ch) if x.startswith('BONUS_')] if not v else \
                    ([v] if v.startswith('BONUS_') else [])
                bonuses += [(g, x) for x in vals]
            if bonuses:
                n_gated += 1
            for g, b in bonuses:
                if b not in trade:
                    continue        # unknown bonus: the base reports the identifier
                tc = trade[b]
                c = self.col(tc) if tc and tc != 'NONE' else None
                if tc and tc != 'NONE' and c is None:
                    self.warn(p, t, 'R17-GENERAL <%s>%s: its TechCityTrade %s is unknown to the refs' % (g, b, tc))
                elif not tc or tc == 'NONE':
                    self.warn(p, t, 'R17-GENERAL <%s>%s has no TechCityTrade: tradeable from the start - say in notes '
                                    'why the building cannot exist without it' % (g, b))
                elif bcol is not None and c > bcol:
                    self.err(p, t, 'R17-GENERAL <%s>%s: tradeable only from %s (column %d), after the building\'s column %d '
                                   '(decision 4.6: a gate only on a bonus tradeable by then)' % (g, b, tc, c, bcol))
            cats = V11.child(e, 'MapCategoryTypes')
            cl = sorted(v for _pp, v in V11.leaves(cats)) if cats is not None else []
            if code not in hz_r17.SPACE_CODES and cl != [EARTH]:
                self.err(p, t, 'R17-GENERAL <MapCategoryTypes> %s: an Earth batch names MAPCATEGORY_EARTH alone '
                               '(decision 4.6)' % (' '.join(cl) or '(none = every map, space too)'))
        if n_items and n_gated > n_items * hz_r17.GATE_SHARE:
            self.warn(root, code, 'R17-GENERAL %d of %d buildings carry a resource gate: more than a third (decision 4.6) - '
                                  'prefer a bonus that makes the building BETTER' % (n_gated, n_items))

    def life(self, root):
        for p, kind, t, e in self.entries(root):
            if kind != 'BuildingInfo':
                continue
            ob = V11.ctext(e, 'ObsoleteTech')
            if not ob or ob == 'NONE':
                continue
            rec = self.R['techs'].get(ob)
            if rec is None or not rec.get('enabled', True):
                continue            # unknown: base error; disabled: never researched = never obsolete
            cols = [self.col(x) for _tag, x in self.techs_of(e)]
            cols = [c for c in cols if c is not None]
            if not cols:
                continue
            c, oc = max(cols), self.col(ob)
            if oc is not None and oc - c < hz_r17.LIFE_MIN:
                self.err(p, t, 'R17-LIFE <ObsoleteTech>%s at live column %d: only %d column(s) after the building\'s '
                               'column %d (decision 4.7: at least %d)' % (ob, oc, oc - c, c, hz_r17.LIFE_MIN))

    def every(self, root):
        for p, kind, t, e in self.entries(root):
            if kind == 'BuildingInfo' and V11.child(e, 'GlobalBuildingExtraCommerces') is not None:
                self.err(p, t, 'R17-EVERY <GlobalBuildingExtraCommerces>: a "+N from every X" bonus doubles on a '
                               'recalculation - use CommerceChanges / GlobalCommerceModifiers')

    def need(self, root, code):
        rows = hz_r17.plan_of(code)
        per = collections.Counter()
        kinds = collections.Counter()
        first = None
        for p, kind, t, e in self.entries(root):
            if kind != 'BuildingInfo':
                continue
            first = first or p
            per[V11.ctext(e, 'PrereqTech')] += 1
            kinds['WW' if V11.ctext(e, 'iMaxGlobalInstances') == '1' else
                  ('NW' if V11.ctext(e, 'iMaxPlayerInstances') == '1' else 'REG')] += 1
        n = sum(kinds.values())
        if not n:
            return
        if code == hz_r17.PROBE_CODE and not any(r['batch'] == code for r in rows.values()):
            NOTES17.append('R17-NEED ZZ (probe): %d building(s), not counted against the plan' % n)
            return
        need = sum(r['need'] for r in rows.values())
        cap = int(math.floor(need * (1 + hz_r17.NEED_SLACK) + 1e-9))
        owed = [(tt, r['need'], per[tt]) for tt, r in rows.items() if per[tt] < r['need']]
        over = [(tt, r['need'], per[tt]) for tt, r in rows.items() if per[tt] > r['need'] + 1]
        for tt, nd, have in owed:
            self.warn(first, tt, 'R17-NEED plan row %s: %d of %d building(s) staged' % (tt, have, nd))
        for tt, nd, have in over:
            self.warn(first, tt, 'R17-NEED plan row %s: %d buildings staged for need %d (one more is allowed only for a '
                                 'true World Wonder, decision 4.1)' % (tt, have, nd))
        if n > cap:
            self.err(first, code, 'R17-NEED batch %s holds %d buildings: the plan needs %d, at most %d (need + 15 %%, '
                                  'decision 4.1)' % (code, n, need, cap))
        wonders = kinds['WW'] + kinds['NW']
        if wonders < n * hz_r17.WONDER_SHARE:
            self.warn(first, code, 'R17-MIX %d of %d items are wonders: at least a quarter (decision 4.3)' % (wonders, n))
        NOTES17.append('R17-NEED %s: %d plan rows, need %d (cap %d), staged %d (REG %d, NW %d, WW %d), rows met %d, owed %d'
                       % (code, len(rows), need, cap, n, kinds['REG'], kinds['NW'], kinds['WW'],
                          len(rows) - len(owed), len(owed)))


# ---------------------------------------------------------------------------------------------------- main
_deferred = []


def _print(*a, **k):
    s = ' '.join(str(x) for x in a)
    if s.startswith('ERRORS: ') and 'WARNINGS: ' in s:
        _deferred.append(s)
        return
    if s.startswith('round 11: judged against'):
        s = re.sub(r'\d+ round-11 technologies \([^)]*\)', 'no planned technology (round 17)', s)
        s = s.replace('round 11: judged', 'round 17 (round 11 base): judged')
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
    print('== round 17: validate_r13 / validate_r11 with round 17\'s facts (registry %s, no cut-off, no planned '
          'technology, plan %s with %d rows, base %s) + the R17-* rules'
          % (os.path.basename(hz_r17.REGISTRY), os.path.basename(hz_r17.PLAN), len(hz_r17.plan()),
             os.path.basename(hz_r11.REFS)))
    V13.ROOTS[:] = roots
    V11.print = _print
    try:
        rc = V11.main(roots)
    finally:
        del V11.print
    for n in r17_as_r11.NOTES + NOTES17:
        print('round 17 note: ' + n)
    for s in _deferred:
        print(s)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
