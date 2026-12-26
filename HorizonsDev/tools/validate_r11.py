# -*- coding: utf-8 -*-
"""Round 11 "Grandeur" validator: everything the earlier validators judge, judged against the game AS INSTALLED
TODAY (Horizons rounds 1-10, XB, XR), plus the round-11 rules R11-*.

    python tools\\validate_r11.py HZ\\staging\\<B> [HZ\\staging\\<B2> ...]
    python tools\\validate_r11.py --rules          the rule table

Last line: "ERRORS: n  WARNINGS: m"; exit code 1 on any ERROR, 2 on bad usage.

Part A - the pack's validator stack, imported read-only and run in this process (nothing under HZ\\tools changes):
  tools\\validate_r10.teach() -> validate_r9 -> validate_r8 -> hz_validate_r8 / hz_validate_r7 / hz_validate. That stack
  judges EVERY kind at the generic level (well-formed, the loader's root / list / entry path, the GameText schema,
  every tag path against the live corpus of its kind - with the DLL-read exceptions of rounds 7-10 incl. the round-10
  layer tags -, every identifier, text key, art file and Python hook, Types new and unique, the cost table, unit art
  defines, civics' live-only lists and the tech-less default of a new category, events' hooks, names against all
  kinds). Its round-specific rule sets (R8-*, R9-*) act only on THEIR rounds' batch codes, so they stay silent on
  round-11 folders. Judging base = tools\\hz_refs_r11_installed.json (tools\\build_refs_r11.py; HZ_EXCLUDE cleared:
  the installed Horizons module is part of the game, so round 11 may name any installed pack Type).
  Round 11 is taught here: the batch registry (content\\r11\\BATCHES_R11.tsv, read at run time, "dropped" rows ignored),
  the round-11 technologies (TECH_PLAN_R11.tsv, else TECH_DRAFT_R11.tsv - a draft one is a WARNING), the cut-off,
  the language ladder, the text rules (table RULES below).
Part B - tools\\validate_r10_layers.py (C1-C4), only for folders that stage improvements or builds (own process).
Part N - validate_r10's R10-N1: every <UniqueName> of the given batches has a name text and a _PEDIA text.
Proof-only switches: HZ_STAGING (another staging root: other round-11 batches), HZ_R11_DIR (another content\\r11).
"""
import collections
import glob
import io
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ['HZ_EXCLUDE'] = ''           # the installed game WITH the Horizons module
import hz_r11  # noqa: E402
import validate_r10 as V10  # noqa: E402
from lxml import etree  # noqa: E402

V9 = V10.teach()                        # imports validate_r9 (and through it validate_r8, hz_validate ...)
V8, HV, V7 = V9.V8, V9.HV, V9.V7
V8.TEACH_R11 = False                    # tools-B Part 3: round 11 adds its own technologies below (load_refs)
V9.REFS = hz_r11.REFS                   # load_refs_installed reads the module global at call time

E, W, I = 'ERROR', 'WARN', 'INFO'
RULES = collections.OrderedDict()


def rule(rid, level, text):
    RULES[rid] = (level, text)


rule('R11-BASE', I, 'judged against the game as installed (rounds 1-10, XB, XR; hz_refs_r11_installed.json) plus every '
     'staged batch; a round-11 Type that is live is "Type already exists in the mod"')
rule('R11-F1', E, 'the folder is a batch of BATCHES_R11.tsv that is not "dropped", and no installed batch (integrate.'
     'BATCHES) uses its code')
rule('R11-F2', E, 'every module / text file of the folder is named Horizons_<B>_... or zDepend_Horizons_<B>_... with the '
     'folder\'s own code <B>')
rule('R11-F3', W, 'no TechInfo in a batch: technologies come from the weave (PRIMER 3); authors write techs_<B>.tsv')
rule('R11-K1', W, 'a TECH_HZ_* that is only in TECH_DRAFT_R11.tsv (no TECH_PLAN_R11.tsv row yet): accepted, column and '
     'cost unchecked. A technology in neither the plan / draft nor the game is the base\'s "unknown tech" ERROR')
rule('R11-CUT', E, 'DECISIONS_R11 3: the main technology of every entry (building / unit PrereqTech; promotion, civic, '
     'project, religion, corporation TechPrereq; bonus TechReveal AND TechCityTrade; build / heritage PrereqTech; '
     'improvement / route: own PrereqTech, else the builds that make it; event trigger: max(AND techs, min(OR techs)), '
     'else a required round-11 building) is at live column 25 or later; NONE or missing is an ERROR too. '
     'Exemptions (printed): X1 tech-less default civic of a NEW civic category; X2 event-only building or never-built '
     'unit (iCost -1); X3 granted-only promotion on TECH_DUMMY; X4 merge entry that only adds an upgrade edge '
     '(UnitUpgrades); X5 merge entry whose every tag only links NEW round-11 Types (Builds, SubCombatTypes, bonus '
     'structs ...); X6 building / unit gated by a religion or corporation: judged by that one\'s technology. '
     'A merge entry for a live Type is judged by the live entry\'s technology (names_existing_r11.tsv) unless it '
     'restates one')
rule('R11-LANG', E, 'DECISIONS_R11 6.4 (tools-B Part 3; was decision 1 against the installed values): every language civic '
     '(live and staged round 11) is placed by its technology on the NEW grid (weave/grid_after.tsv; round-11 techs by '
     'the plan; an unplaced draft between its 6.4 neighbours, WARN); decision 6.4\'s values are dealt out by position '
     '(neighbours that change sides SWAP); a staged round-11 rung must carry exactly its position\'s gold / research, '
     'and a language civic outside 6.4\'s table is an ERROR. Same algorithm as staging/IE/_work/verify_ie.py')
rule('R11-TEXT', E, 'PRIMER 5: no percent sign (format codes %s1 / %d1 are fine), no escaped markup (&lt; &gt; &amp;) '
     'and no typographic entities (long dashes, curly quotes, ellipsis, bullets, no-break space) in any English text; '
     'raw non-ASCII bytes are the base\'s ERROR')
rule('R11-WORDS', W, 'PRIMER 5: pedia word windows - buildings 90-160 (space 60-110; a space World Wonder 60-160, '
     'DECISIONS_R11 10), techs 120-200, civics 90-150; '
     'Strategy 1-2 sentences without digits; a tech quote at most 220 characters')
rule('R11-NAME', E, 'PRIMER 5: a display name equals no display name of ANY kind (names_existing_r11.tsv, the round-11 '
     'technologies, the other staged round-11 batches; a leading "The", case and punctuation ignored) - the base '
     'compares round-11 names with buildings only; a category title is a WARNING')
rule('R11-A1', W, 'a missing picture under a Horizons art folder is a reminder (art is painted after the XML; request it '
     'in art_<B>.tsv), not an error')
rule('R11-P1', I, 'a Python hook that the INSTALLED CvRandomEventInterface.py defines (hzCrescendoStoryTurn ...) is known; '
     'a new hook still needs a staged core-patch script (the base\'s check)')
rule('R11-C1', W, 'a civic outside the "civics" group of BATCHES_R11.tsv (round 7\'s "civics belong to batches TV, TI" '
     'and its plan check do not apply to round 11)')
rule('R11-R8', W, 'a round-8 rule (R8-*) firing on a round-11 file is advice, not an error (its tables are round 8\'s)')
rule('R11-T1', I, 'the four texts of a round-11 technology are read by the weave, not by staged XML: no "text key is not '
     'referenced" warning for them')
# tools-B 2026-11-28 (the second tools engineer): space caps, cross-batch visibility, fixed Types
rule('R11-SPACE', E, 'round 9\'s space-building rules on every round-11 BuildingInfo that is buildable only off Earth (its '
     'MapCategoryTypes hold a space category - CISLUNAR, SOLAR_SYSTEM, LUNAR, MARTIAN, VENUSIAN, TITANIC, JOVIAN - and '
     'neither EARTH, AQUATIC nor SUBTERRANEAN): price R9-C1 / C2 (cost table at cost_col; a space megastructure up to 1.5 x '
     'rule_WW ending in 55), shape R9-S1..S6, effects R9-E1..E16 with round 9\'s per-era caps (Nanotech / Transhuman / '
     'Stellar; a technology of an earlier era is judged with the Nanotech caps), R9-P1, R9-GB1 / GB2, R9-K2, R9-W6 '
     '(wonder gates); the per-batch counts (R9-E9 / E11 / GB1) count per round-11 batch, wonders and the rest apart. '
     'Each line reads "R11-SPACE R9-xx ..." at round 9\'s level. Not applied: R9-K1 (R11-CUT judges the technology), '
     'R9-S7 / W1-W5 / L* / BS* / BG* ... (round 9\'s batch plan). DECISIONS_R11 10 (PH): a named-world category '
     '(LUNAR, MARTIAN ...) is allowed - round 9\'s R9-M2 is printed as a note; R9-M1 (one orbital category alone, no '
     'gate) is a WARNING; GALACTIC or any category beyond the Solar System (DISTANT, INTERSTELLAR, HYPERSPACE, '
     'MILKY_WAY, PLASMA, UNIVERSAL) is an ERROR. RY\'s Habitat Planning Office keeps BH\'s per-citizen happiness '
     '(decision 10): a per-citizen happiness / health of at most 2 percent on an ordinary space building is a WARNING')
rule('R11-F4', W, 'DECISIONS_R11 9: a round-11 batch names a NEW Type of ANOTHER staged round-11 batch only if it is a '
     'fixed Type (hz_r11.fixed_types(): BUILDING_HZ_CAPSTONE_<THREAD> of a thread, PROMOTION_HZ_TRADITION_<THREAD> of '
     'NA, the civic categories CIVICOPTION_HZ_FAMILY / _CITIES / _DOCTRINE of IA / IB / IC). Not warned: the fixed '
     'Types, UnitUpgrades between two unit batches (the units plan\'s edges), the guide batch (group "guide"). Any other '
     'cross-batch name is a WARNING: the two batches must then be installed and removed together - say so in notes')
rule('R11-ART', E, 'part C (folders with improvements): every new ImprovementInfo of a round-11 batch is PRIMARY (no '
     'bSecondaryLayer 1) and its ArtDefineTag is a staged ImprovementArtInfo that is a tag-for-tag copy of a live one '
     '(only Type and Button differ) or a live art define itself; then round 10\'s KFM rule R10-K1 (validate_r10.part_c). '
     'Part B runs tools/validate_r10_layers.py --r11: C4 leaves new improvements of non-G batches alone, REF knows the '
     'round-11 technologies')
rule('R11-REINST', I, 'after the round-11 install (judging base rebuilt): a Type or text key that the INSTALLED file of '
     'the same name defines, and a registry name of the same batch, are the batch\'s earlier copy - not "already exists" '
     'nor an R11-NAME clash; assemble skips round 11\'s validation when every staged round-11 file equals the installed one')
rule('R11-GLOBAL', E, 'the main technology of a round-11 entry (R11-CUT\'s list; an event trigger: any AND technology) is '
     'no bGlobal technology (the religion-founding ones): one team in the world can ever have it (CvPlayer.cpp 8365, '
     'no game option involved). Exempt (R11-CUT\'s X6 logic): an entry gated by the religion / corporation that '
     'technology founds, and religions themselves')
rule('R11-MAP', I, 'a BonusInfo of a batch of group "map" (BATCHES_R11.tsv: WM) is a MAP resource: the live rules for '
     'manufactured bonuses (no placement tags; TechReveal = TechCityTrade) are not applied - round 9\'s exemption for BR')
rule('R11-FONT', E, 'a NEGATIVE FontButtonIndex of a round-11 bonus art define (rows 13-16 of the font textures, painted '
     'by tools/core_units.py as round 9 did for BR) is allowed (never the 33 extra symbols), EMPTY in both ORIGINAL '
     'textures and claimed by no installed or other staged bonus')
rule('R11-HQ', I, 'a corporation headquarters (BuildingInfo with <FoundsCorporation> and <iCost>-1, built by a great '
     'person) has no cost-table price: the base\'s "iCost -1 breaks the mod cost table" is dropped for it (round 8 '
     'dropped it for every iCost -1 building); printed as "R11-CUT exemption HQ ..."')
rule('R11-FIX', W,'DECISIONS_R11 9: a fixed Type whose owner batch has not staged it yet ("unknown identifier / '
     'building" of the base) is accepted as a WARNING until the owner stages it; once the owner has staged its '
     'entries a missing one is the base\'s ERROR again')

RUN = {'notes': [], 'exempt': [], 'r11_techs': {}, 'src': 'none', 'codes': [], 'roots': []}

# ============================================================================ helpers


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def kids(el):
    return [c for c in el if isinstance(c.tag, str)]


def txt(el):
    return (el.text or '').strip() if el is not None else ''


def child(el, name):
    for c in kids(el):
        if ln(c) == name:
            return c
    return None


def ctext(el, name):
    c = child(el, name)
    return txt(c) if c is not None else ''


def leaves(el):
    """[(path, value)] of every leaf below el"""
    out = []

    def walk(e, p):
        ks = kids(e)
        if not ks:
            out.append((p, txt(e)))
        for c in ks:
            walk(c, p + '/' + ln(c) if p else ln(c))
    for c in kids(el):
        walk(c, ln(c))
    return out


def batch_of_file(path):
    m = re.match(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', os.path.basename(path or ''), re.I)
    return m.group(1).upper() if m else None


def is_r11(path):
    return batch_of_file(path) in RUN['codes']


def parse(path):
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()
    except Exception:
        return None


def game_files(root):
    """XML files of a staged folder that the game would load (top-level _work and other _ folders skipped)"""
    out = []
    for p in glob.glob(os.path.join(root, '**', '*.xml'), recursive=True):
        rel = os.path.relpath(p, root)
        if any(part.startswith('_') for part in rel.split(os.sep)[:-1]):
            continue
        out.append(p)
    return sorted(out, key=lambda s: s.lower())


def entries_of(path):
    """[(kind, Type, element)] of the Root/List/Entry elements of one module file"""
    r = parse(path)
    out = []
    if r is None:
        return out
    for lst in kids(r):
        for e in kids(lst):
            t = ctext(e, 'Type')
            if t:
                out.append((ln(e), t, e))
    return out


# ============================================================================ 1. the judging base, round-11 techs
_prev_load_refs = HV.load_refs


def load_refs():
    R = _prev_load_refs()
    techs, src = hz_r11.load_tech_plan()
    RUN['r11_techs'], RUN['src'] = techs, src
    for t, p in techs.items():
        if t in R['techs']:
            RUN['notes'].append('%s of the round-11 %s is already a technology of the installed game' % (t, src))
            continue
        cc = p['cost_col']
        rec = {'era': hz_r11.era_type(p['era']), 'x': cc or 0, 'gx': p['x'], 'y': p['y'] or 0, 'enabled': True,
               'desc': p['name'], 'cc': cc, 'pos': (cc + 0.5) if cc is not None else None, 'r11': p['state']}
        if p['state'] == 'draft':
            rec['plan'] = 'draft'
        R['techs'][t] = rec
    try:
        newest = max(os.path.getmtime(p) for p in glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', 'Horizons',
                                                                         '*.xml')))
        if newest > os.path.getmtime(hz_r11.REFS):
            RUN['notes'].append('the installed Horizons module is newer than hz_refs_r11_installed.json: run python '
                                'tools\\build_refs_r11.py')
    except (OSError, ValueError):
        pass
    return R


HV.load_refs = load_refs
_prev_external_defs = HV.external_defs


def external_defs(files, R):
    out = _prev_external_defs(files, R)
    for t, p in RUN['r11_techs'].items():          # link targets in texts ([LINK=TECH_HZ_...])
        if t not in out['types']:
            out['types'][t] = p.get('thread') or 'plan'
            out['kind'][t] = 'TechInfo'
    return out


HV.external_defs = external_defs


# ============================================================================ 2. false alarms of the stack on round-11 files
_hooks = []


def installed_hooks():
    """top-level function names of the INSTALLED Assets\\Python\\EntryPoints\\CvRandomEventInterface.py"""
    if not _hooks:
        p = os.path.join(hz_r11.MOD, 'Assets', 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
        try:
            s = io.open(p, encoding='latin-1').read()
        except OSError:
            s = ''
        _hooks.append(set(re.findall(r'^def\s+(\w+)\s*\(', s, re.M)))
    return _hooks[0]


_own = {}


def installed_own(f):
    """Types and text keys of the INSTALLED file with the same name as staged file f (Assets\\Modules\\Horizons or
    Assets\\XML\\GameText\\Modules\\Horizons) - empty when round 11's file is not installed (R11-REINST)"""
    fn = os.path.basename(f or '')
    if fn not in _own:
        out = set()
        for d in (os.path.join(hz_r11.MOD, 'Assets', 'Modules', 'Horizons'),
                  os.path.join(hz_r11.MOD, 'Assets', 'XML', 'GameText', 'Modules', 'Horizons')):
            p = os.path.join(d, fn)
            if fn and os.path.isfile(p):
                s = re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
                out |= set(re.findall(r'<(?:Type|Tag)>\s*([A-Za-z0-9_]+)\s*</(?:Type|Tag)>', s))
        _own[fn] = out
    return _own[fn]


_glob = []


def global_techs():
    """Types of every technology with <bGlobal>1 of the INSTALLED game (core CIV4TechInfos.xml + every module tech
    file - the pack's TX unit included) and of the round-11 weave output when it exists (R11-GLOBAL). Engine: a bGlobal
    technology cannot be researched by a team once ANY team knows it (CvPlayer::canEverResearch, CvPlayer.cpp 8365;
    NPCs never), and a trade needs the receiver's canResearch (CvPlayer.cpp 5280) - so exactly one team ever has it
    unless an event or Python grants it. No game option is involved in that condition (GAMEOPTION_RELIGION_LIMITED, the
    next test there, only adds a further limit)."""
    if not _glob:
        out = set()
        files = [os.path.join(hz_r11.MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')]
        files += glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', '**', '*TechInfos*.xml'), recursive=True)
        files += glob.glob(os.path.join(hz_r11.R11, 'weave', 'out', '*TechInfos*.xml'))
        # round 14 (r14-tools, 2026-12-06): and of the round-14 weave output (generation r14)
        files += glob.glob(os.path.join(os.path.dirname(hz_r11.R11), 'r14', 'weave', 'out', '*TechInfos*.xml'))
        # round 15 (r14-tools): and of the round-15 weave output (generation r15)
        files += glob.glob(os.path.join(os.path.dirname(hz_r11.R11), 'r15', 'weave', 'out', '*TechInfos*.xml'))
        for f in files:
            if os.path.isfile(f):
                for kind, t, e in entries_of(f):
                    if kind == 'TechInfo' and ctext(e, 'bGlobal') == '1':
                        out.add(t)
        _glob.append(out)
    return _glob[0]


_hq = []


def hq_types():
    """Types of the given folders' BuildingInfos with a <FoundsCorporation> (not NONE) and <iCost>-1: corporation
    headquarters that a great person founds (R11-HQ)."""
    if not _hq:
        out = set()
        for r in RUN.get('root_paths', []):
            for p in game_files(r):
                if not os.path.basename(p).lower().endswith('_civ4buildinginfos.xml'):
                    continue
                for kind, t, e in entries_of(p):
                    fc = ctext(e, 'FoundsCorporation')
                    if kind == 'BuildingInfo' and fc and fc != 'NONE' and ctext(e, 'iCost') == '-1':
                        out.add(t)
        _hq.append(out)
    return _hq[0]


_fixed = []


def fixed():
    """hz_r11.fixed_types(), read once"""
    if not _fixed:
        _fixed.append(hz_r11.fixed_types())
    return _fixed[0]


def owner_staged(code):
    """True if batch <code> has staged module files (a folder of this run, or HZ_STAGING\\<code>\\Modules)"""
    dirs = [r for r in RUN.get('root_paths', []) if os.path.basename(os.path.normpath(r)).upper() == code]
    dirs.append(os.path.join(hz_r11.STAGING, code))
    for d in dirs:
        if glob.glob(os.path.join(d, 'Modules', '**', '*.xml'), recursive=True):
            return True
    return False


_staged_types = {}


def staged_batch_of(t):
    """the round-11 batch whose staged module files (this run's folders) define Type t, or None (read once)"""
    if not _staged_types:
        _staged_types[None] = None
        for r in RUN.get('root_paths', []):
            code = os.path.basename(os.path.normpath(r)).upper()
            for p in glob.glob(os.path.join(r, 'Modules', '**', '*.xml'), recursive=True):
                if 'artdefines' in os.path.basename(p).lower():
                    continue
                for x in re.findall(r'<Type>\s*(\w+)\s*</Type>', io.open(p, encoding='utf-8', errors='replace').read()):
                    _staged_types.setdefault(x, code)
    return _staged_types.get(t)


class Report11(HV.Report):
    def _keep(self, level, f, entry, msg):
        k = super(Report11, self)._keep(level, f, entry, msg)
        if k is None or not is_r11(f):
            return k
        level, msg = k
        t = entry or ''
        if msg.startswith('R11-'):
            return level, msg
        # tools-B, sandbox proof 2026-11-29: ALL round-11 batches in ONE call (assemble.py) - a civic that names a
        # building of ANOTHER round-11 batch (decision 22: civics name thread buildings) is "staged by this very batch"
        # for the live rule; civics resolve their lists in pass 3 (R8-C3), and R11-F4 already warns the cross-batch
        # name - per batch the same name was a WARNING, so it is one here too (not said twice)
        m = re.match(r'^<(\w+)> names (\w+), which this very batch stages: a civic may only name LIVE types$', msg)
        if m:
            sb = staged_batch_of(m.group(2))
            if sb and sb != batch_of_file(f) and sb in RUN.get('codes', ()):
                return None
        # R11-MAP (tools-B Part 3): a batch of group "map" (WM) stages MAP resources - the live check_bonus rules for
        # manufactured bonuses do not apply (round 9's exemption for BR, validate_r9.Report9)
        if t.startswith('BONUS_') and (msg.endswith('manufactured bonuses must not have any') or
                                       msg.startswith('TechReveal and TechCityTrade differ')):
            grp = hz_r11.load_registry()[0].get(batch_of_file(f) or '', {}).get('group')
            if grp == 'map':
                RUN['mapres'] = RUN.get('mapres', 0) + 1
                return None
        # R11-REINST (tools-B Part 3): once round 11 is installed, the judging base holds this very batch's installed
        # files - its own Types and text keys "already exist". The same Type / key in the INSTALLED file of the same name
        # is the batch's earlier copy, not a clash (a re-assembly after the install)
        if msg.startswith('Type already exists in the mod') or msg.startswith('text key already exists in the mod'):
            if t and t in installed_own(f):
                RUN['reinst'] = RUN.get('reinst', 0) + 1
                return None
        # R11-HQ (tools-B 2026-11-28, Part 3): a corporation headquarters - a building a great person founds
        # (FoundsCorporation) with iCost -1 - has no price to check; round 8 dropped this message for every iCost -1
        # building (validate_r8.py Report8, "an unbuildable building ... has no price"); round 11 only for headquarters
        if msg.startswith('iCost -1 breaks the mod cost table') and t in hq_types():
            RUN['exempt'].append('HQ %s: a corporation headquarters founded by a great person (FoundsCorporation, iCost '
                                 '-1) - no cost-table price' % t)
            return None
        # R11-FIX (tools-B 2026-11-28): a fixed Type its owner batch has not staged yet
        m = re.match(r'^unknown (?:identifier|building) (\w+) in <', msg)
        if m and level == E:
            owner = fixed().get(m.group(1))
            if owner and not owner_staged(owner):
                return W, ('R11-FIX %s is a fixed Type of batch %s, which has not staged it yet: accepted until %s '
                           'stages it (DECISIONS_R11 9)' % (m.group(1), owner, owner))
        m = re.match(r'^art file not found for <[^>]*>: (.*)$', msg)
        if m and '/horizons/' in m.group(1).replace('\\', '/').lower():
            return W, 'R11-A1 ' + msg + ' (painted after the XML; request it in art_%s.tsv)' % batch_of_file(f)
        m = re.match(r'^(TECH_\w+) is only in the DRAFT plan \(used (\d+) time', msg)
        if m and m.group(1) in RUN['r11_techs']:
            return W, ('R11-K1 %s is only in TECH_DRAFT_R11.tsv (used %s time(s); no TECH_PLAN_R11.tsv row yet): accepted, '
                       'its column and cost are not checked until the plan holds it' % (m.group(1), m.group(2)))
        # round 7's civic rules know round 7's batches and plan only (hz_validate_r7.check_civics): round 11 has no
        # civics plan; civics are planned in the "civics" group of the registry
        if msg.startswith('not in CIVICS_PLAN_R7.tsv'):
            return None
        if msg.startswith('civics belong to batches') or msg.startswith('a civic option outside the civics batches'):
            civ = [c for c, v in hz_r11.load_registry()[0].items() if v['group'] == 'civics']
            if batch_of_file(f) in civ:
                return None
            return W, 'R11-C1 a civic%s outside the civics batches %s of BATCHES_R11.tsv: say why in notes' % (
                ' option' if 'option' in msg else '', ' '.join(civ))
        # a granted-only promotion (DECISIONS_R11 3 exemption X3; CvUnit.cpp 19681-19684 skips the technology for
        # free grants, ENGINE_FACTS_R8_UNITS 5.2) - as round 8's R8-N8
        if msg.startswith('tech TECH_DUMMY in <TechPrereq> is DISABLED') and t.startswith('PROMOTION_'):
            return W, ('R11-CUT X3 TechPrereq TECH_DUMMY: the promotion can be granted free but never earned (keep it '
                       'only for a granted-only promotion)')
        # the round-8 rule set (hz_validate_r8) runs over every staged file; on round-11 files its findings are
        # advice (its tables are round 8's), never a stopper
        if msg.startswith('R8-') and level == E:
            return W, msg + ' (a round-8 rule: advisory for round 11)'
        # a hook the installed game already defines (round 8's DA wrappers are gathered from staging\DA\Python, not
        # by a core-patch script, so the base's scratch copy never has them)
        m = re.match(r'^Python function (\w+) \(in <\w+>\) is neither', msg)
        if m and m.group(1) in installed_hooks():
            return None
        # R11-NAME judges every kind against the whole registry; the base's building-only name check would say it twice
        if re.match(r'^English name ".*" is already used by an existing building$', msg):
            return None
        if msg.startswith('text key is not referenced') and t.startswith('TXT_KEY_TECH_HZ_'):
            base = re.sub(r'_(PEDIA|QUOTE|STRATEGY|ADJECTIVE)$', '', t[len('TXT_KEY_'):])
            if base in RUN['r11_techs']:
                return None
        return level, msg


HV.Report = Report11


# ============================================================================ 3. the round-11 checks
_prev_check_all = V7.check_all


def check_all(ctx):
    res = _prev_check_all(ctx)
    try:
        R11(ctx).run()
    except Exception:
        import traceback
        ctx.rep.err('validate_r11.py', '', 'TOOL FAULT in the round-11 checks (report to the tools engineer): %s'
                    % traceback.format_exc().replace('\n', ' | '))
    return res


V7.check_all = check_all

MAIN_TECH = {'BuildingInfo': ('PrereqTech',), 'UnitInfo': ('PrereqTech',), 'PromotionInfo': ('TechPrereq',),
             'CivicInfo': ('TechPrereq',), 'ProjectInfo': ('TechPrereq',), 'ReligionInfo': ('TechPrereq',),
             'CorporationInfo': ('TechPrereq',), 'BonusInfo': ('TechReveal', 'TechCityTrade'),
             'BuildInfo': ('PrereqTech',), 'HeritageInfo': ('PrereqTech',),
             'ImprovementInfo': ('PrereqTech',), 'RouteInfo': ('PrereqTech',)}
# kinds whose availability comes from the entries that build them (judged through those, else by their own tag)
VIA_BUILD = ('ImprovementInfo', 'RouteInfo')
# merge tags that only restate what a sparse merge would lose (PRIMER 4.0)
RESTATE = set(['FormationType', 'CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier',
               'PropertyManipulators', 'GreatPeopleUnitType', 'PropertySpawnUnit', 'bFreshWater', 'iDCMAirbombMission'])
NUM_TECH_TAGS = ('PrereqTech', 'TechPrereq', 'TechReveal', 'TechCityTrade')
BAD_ENTITIES = set([160, 173, 8194, 8195, 8201, 8203] + list(range(8208, 8214)) + list(range(8216, 8224)) +
                   [8226, 8230, 8242, 8243, 8364])
WORDS = {'building': (90, 160), 'building-space': (60, 110), 'building-space-wonder': (60, 160), 'tech': (120, 200),
         'civic': (90, 150)}


# DECISIONS_R11 6.4 (coordinator 2026-11-28): the ladder by position - decision 6.4's own reading of the order (civic
# per position) and its gold / research values; tools-B Part 3. HZ_R11_DIR may hold LADDER_64.tsv (order civic gold
# research) instead - proofs only.
# Round 14 (DECISIONS_R14 21, r14-tools 2026-12-06): rung 15 (56/57) is CIVIC_HZ_LANGUAGE_REVITALIZATION (batch ZV) - the
# slot of round 11's dropped Interspecies Accord, which no game file or tool ever defined.
LADDER_NAMES = ['CIVIC_NONVERBAL', 'CIVIC_NATIVE_LANGUAGE', 'CIVIC_TRADE_LANGUAGE', 'CIVIC_INTERPRETERS',
                'CIVIC_HZ_SACRED_LANGUAGE', 'CIVIC_HZ_VERNACULAR', 'CIVIC_HZ_STANDARD_TONGUE', 'CIVIC_HZ_LANGUAGE_ACADEMIES',
                'CIVIC_HZ_AUXILIARY_LANGUAGE', 'CIVIC_CODIFIED', 'CIVIC_WORLD_LANGUAGE', 'CIVIC_HZ_MULTILINGUALISM',
                'CIVIC_HZ_MACHINE_AIDED_TRANSLATION', 'CIVIC_HZ_PLAIN_LANGUAGE', 'CIVIC_HZ_LANGUAGE_REVITALIZATION',
                'CIVIC_UNIVERSAL_TRANSLATOR', 'CIVIC_TELEPATHIC', 'CIVIC_HZ_HABITAT_CREOLES', 'CIVIC_XENOSEMIOTIC']
LADDER_TABLE = [(0, 0), (6, 6), (13, 13), (19, 19), (22, 23), (25, 26), (28, 29), (31, 32), (34, 35), (38, 38), (44, 44),
                (47, 47), (50, 50), (53, 53), (56, 57), (61, 61), (70, 70), (76, 80), (82, 90)]


def ladder_64():
    p = os.path.join(hz_r11.R11, 'LADDER_64.tsv')
    rows = hz_r11.read_tsv(p) if os.path.isfile(p) else None
    if rows:
        rows = sorted(rows, key=lambda r: int(r['order']))
        return [r['civic'] for r in rows], [(int(r['gold']), int(r['research'])) for r in rows]
    return LADDER_NAMES, LADDER_TABLE


def new_grid():
    """Type -> live column AFTER round 11's weave (content/r11/weave/grid_after.tsv x_new).
    Round 14 (r14-tools, 2026-12-06): AFTER round 14's weave (content/r14/weave/grid_after.tsv, generation r14) when it
    exists - the seven inserted columns keep every order, so earlier rounds' column checks judge the same."""
    p14 = os.path.join(os.path.dirname(hz_r11.R11), 'r14', 'weave', 'grid_after.tsv')
    # round 15 (r14-tools): AFTER round 15's weave when it exists (no inserted column: the same orders)
    p15 = os.path.join(os.path.dirname(hz_r11.R11), 'r15', 'weave', 'grid_after.tsv')
    p = p15 if os.path.isfile(p15) else p14 if os.path.isfile(p14) else os.path.join(hz_r11.R11, 'weave', 'grid_after.tsv')
    return dict((r['type'], hz_r11._int(r.get('x_new')))
                for r in hz_r11.read_tsv(p) or [] if r.get('type'))


class R11(object):
    def __init__(self, ctx):
        self.ctx, self.R, self.rep = ctx, ctx.R, ctx.rep
        self.relname = getattr(ctx, 'relname', None) or (lambda p: p)
        self.techs = RUN['r11_techs']
        self.roots = [os.path.abspath(r) for r in ctx.roots]
        self.root_codes = [os.path.basename(os.path.normpath(r)).upper() for r in self.roots]
        # every staged round-11 entry: the given folders first, then the other active batches under STAGING
        self.world = {}             # Type -> (kind, element, batch, path, merge)
        self.own = []               # [(kind, Type, element, path, merge)] of the given folders
        seen = set()
        for r, code in zip(self.roots, self.root_codes):
            self._collect(r, code, True)
            seen.add(os.path.normcase(r))
        for c in RUN['codes']:
            p = os.path.abspath(os.path.join(hz_r11.STAGING, c))
            if os.path.isdir(p) and os.path.normcase(p) not in seen:
                self._collect(p, c, False)
        self._live_names = None
        self._live_gates = None

    def _collect(self, root, code, own):
        for p in game_files(root):
            fn = os.path.basename(p).lower()
            if 'gametext' in fn or '_civ4artdefines' in fn:
                continue
            merge = fn.startswith('zdepend_')
            for kind, t, e in entries_of(p):
                if own:
                    self.own.append((kind, t, e, p, merge))
                if not merge and t not in self.world:
                    self.world[t] = (kind, e, code, p, merge)

    # ------------------------------------------------------------------ technology columns
    def col(self, t):
        """(column or None, how) of a technology: 'live' / 'plan' / 'draft' / 'unknown' / 'dummy' / 'none'"""
        if not t or t == 'NONE':
            return None, 'none'
        if t == 'TECH_DUMMY':
            return None, 'dummy'
        rec = self.R['techs'].get(t)
        if rec is None:
            return None, 'unknown'
        if rec.get('r11'):
            return rec.get('gx'), ('draft' if rec['r11'] == 'draft' else 'plan')
        return rec.get('gx', rec.get('x')), 'live'

    def err(self, path, t, msg):
        self.rep.err(self.relname(path), t, msg)

    def warn(self, path, t, msg):
        self.rep.warn(self.relname(path), t, msg)

    def exempt(self, path, t, xid, why):
        RUN['exempt'].append('%s %s (%s): %s' % (xid, t, os.path.basename(path), why))

    # ------------------------------------------------------------------ run
    def run(self):
        self.folders()
        self.cutoff()
        self.language()
        self.texts()
        self.names()
        self.crossbatch()
        self.space()
        self.fonts()

    # ------------------------------------------------------------------ R11-FONT (tools-B Part 3)
    def fonts(self):
        """a NEGATIVE FontButtonIndex of a round-11 bonus art define names a cell of rows 13-16 that tools/core_units.py
        paints (round 9's BR): it must be allowed (never the 33 extra symbols) and EMPTY in both ORIGINAL font textures
        (the .pre-horizons.bak files), and no installed or other staged bonus may claim it"""
        rows = []           # (the art-define files are not in self.own: _collect skips them)
        for r in self.roots:
            for p in game_files(r):
                if os.path.basename(p).lower().endswith('_civ4artdefines_bonus.xml'):
                    rows += [(t, e, p) for kind, t, e in entries_of(p) if kind == 'BonusArtInfo']
        negs = [(t, e, p, int(ctext(e, 'FontButtonIndex'))) for t, e, p in rows
                if re.match(r'^-\d+$', ctext(e, 'FontButtonIndex'))]
        negs = [x for x in negs if x[3] != -364]           # the mod's own "no icon" value
        # religions / corporations of the folders: their glyph cells by character code (iTGAIndex; core_units.code_rows)
        codefiles = [p for r in self.roots for p in game_files(r)
                     if os.path.basename(p).lower().endswith(('_civ4corporationinfo.xml', '_civ4religioninfo.xml'))]
        # glyphs_<B>.tsv (the batch's glyph request: bonus, font_index): must agree with the art define
        for r in self.roots:
            code = os.path.basename(os.path.normpath(r)).upper()
            gt = hz_r11.read_tsv(os.path.join(r, 'glyphs_%s.tsv' % code))
            if gt:
                by = dict((t, ctext(e, 'FontButtonIndex')) for t, e, p in rows)
                for g in gt:
                    want = hz_r11._int(g.get('font_index'))
                    have = by.get('ART_DEF_' + (g.get('bonus') or ''))
                    if have is None or hz_r11._int(have) != want:
                        self.err(os.path.join(r, 'glyphs_%s.tsv' % code), g.get('bonus', ''),
                                 'R11-FONT glyphs_%s.tsv asks cell %s for %s, its art define has %s' % (
                                     code, g.get('font_index'), g.get('bonus'), have if have is not None else 'no entry'))
        if not negs and not codefiles:
            return
        import core_units as CU
        import shutil
        import tempfile
        tmp = tempfile.mkdtemp(prefix='hz_v11_font_')
        try:
            orig = CU.font_originals(hz_r11.MOD, tmp)
            empty, top = CU.font_empty_cells(orig)
            if codefiles:
                # every installed pack religion / corporation file too, so that a TGA index taken by them is reported
                inst = sorted(glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', 'Horizons', '*_CIV4CorporationInfo.xml')) +
                              glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', 'Horizons', '*_CIV4ReligionInfo.xml')))
                cc, cl, cp = CU.font_plan_codes(inst + codefiles, orig, standin=True)
                ownt = set(x[2] for x in CU.code_rows(codefiles))
                for prob in cp:
                    m = re.match(r'^([A-Z0-9_]+)[: ]', prob)
                    if m and m.group(1) in ownt:
                        self.err(codefiles[0], m.group(1), 'R11-FONT %s (character-code cells of the font textures; '
                                                           'core_units.font_plan_codes)' % prob)
        except Exception as ex:
            p0, t0 = (negs[0][2], negs[0][0]) if negs else (codefiles[0], '')
            self.err(p0, t0, 'R11-FONT the original font textures could not be read (%s): the glyph cells are not '
                             'checked - a hard refusal for round 11' % ex)
            return
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        if not negs:
            return
        claimed = {}
        files = glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', '**', '*ArtDefines_Bonus*.xml'), recursive=True)
        files += [os.path.join(hz_r11.MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Bonus.xml')]
        for c in RUN['codes']:
            files += glob.glob(os.path.join(hz_r11.STAGING, c, 'Modules', 'Horizons', '*ArtDefines_Bonus*.xml'))
        own_files = set(os.path.normcase(os.path.abspath(p)) for t, e, p, i in negs)
        for f in files:
            if os.path.normcase(os.path.abspath(f)) in own_files or not os.path.isfile(f):
                continue
            for kind, t, e in entries_of(f):
                v = ctext(e, 'FontButtonIndex')
                if re.match(r'^-\d+$', v):
                    claimed.setdefault(int(v), '%s (%s)' % (t, os.path.basename(f)))
        for t, e, p, i in negs:
            why = CU.neg_cell_forbidden(i)
            if why:
                self.err(p, t, 'R11-FONT FontButtonIndex %d: %s' % (i, why))
            elif i not in empty:
                self.err(p, t, 'R11-FONT FontButtonIndex %d: row %d column %d is NOT empty in both original font '
                               'textures (a live glyph is there - painting it would replace that glyph). Empty cells of '
                               'rows 13-16 today: %s' % (i, 17 + i // 25, i % 25, ' '.join(
                                   str(x) for x in sorted(x for x in empty if x < 0 and x not in claimed))))
            elif i in claimed:
                self.err(p, t, 'R11-FONT FontButtonIndex %d is already claimed by %s' % (i, claimed[i]))

    # ------------------------------------------------------------------ R11-F4 (tools-B 2026-11-28)
    def crossbatch(self):
        act = hz_r11.load_registry()[0]
        group = dict((c, v['group']) for c, v in act.items())
        fx = fixed()
        for kind, t, e, p, merge in self.own:
            code = batch_of_file(p)
            if group.get(code) == 'guide':
                continue
            seen = set()
            for c in e.iter():
                if not isinstance(c.tag, str) or ln(c) == 'Type' or kids(c):
                    continue
                v = txt(c)
                if not v or v in seen or v == t:
                    continue
                w = self.world.get(v)
                if w is None or w[2] == code or v in fx:
                    continue
                seen.add(v)
                par = c.getparent()
                if kind == 'UnitInfo' and par is not None and ln(par) == 'UnitUpgrades' and \
                        group.get(code) == 'units' and group.get(w[2]) == 'units':
                    continue
                self.warn(p, t, 'R11-F4 <%s> names %s of round-11 batch %s: only the fixed Types (capstones, '
                                'traditions, the new civic categories) are shared across batches (DECISIONS_R11 9) - '
                                'the two batches must be installed and removed together; say so in notes'
                          % (ln(c), v, w[2]))

    # ------------------------------------------------------------------ R11-SPACE (tools-B 2026-11-28)
    SPACE_CATS = ('MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
                  'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_JOVIAN')
    BEYOND_SOL = ('MAPCATEGORY_GALACTIC', 'MAPCATEGORY_DISTANT', 'MAPCATEGORY_INTERSTELLAR', 'MAPCATEGORY_HYPERSPACE',
                  'MAPCATEGORY_MILKY_WAY', 'MAPCATEGORY_PLASMA', 'MAPCATEGORY_UNIVERSAL')
    GROUND = ('MAPCATEGORY_EARTH', 'MAPCATEGORY_AQUATIC', 'MAPCATEGORY_SUBTERRANEAN')

    @classmethod
    def space_kind(cls, cats):
        """'space' if the categories hold a space (or beyond-Sol) category and no ground one, else None"""
        if not cats or any(c in cls.GROUND for c in cats):
            return None
        if any(c in cls.SPACE_CATS or c in cls.BEYOND_SOL for c in cats):
            return 'space'
        return None

    def space(self):
        own = [(t, e, p) for kind, t, e, p, merge in self.own if kind == 'BuildingInfo' and not merge]
        todo = []
        for t, e, p in own:
            mc = child(e, 'MapCategoryTypes')
            cats = [v for _pp, v in leaves(mc)] if mc is not None else []
            if self.space_kind(cats) != 'space':
                continue
            beyond = [c for c in cats if c in self.BEYOND_SOL]
            if beyond:
                self.err(p, t, 'R11-SPACE MapCategoryTypes holds %s: nothing beyond the Solar System (DECISIONS_R11 10: '
                               'never GALACTIC)' % ', '.join(beyond))
            named = [c for c in cats if c not in V9.ORBITAL and c not in self.BEYOND_SOL]
            if named:
                RUN['notes'].append('R11-SPACE %s lists the named world(s) %s (R9-M2 of round 9; allowed in round 11 by '
                                    'DECISIONS_R11 10 where the thing belongs to that world)'
                                    % (t, ', '.join(x[len('MAPCATEGORY_'):] for x in named)))
            todo.append((t, e, p, cats, named))
        if not todo:
            return
        r9 = V9.R9(self.ctx)
        r9.o = Out11(self.rep, self.relname)
        r9.wonders = lambda bt: None            # R9-W2..W4: round 9's wonder plan
        r9._others = {}
        batches = collections.OrderedDict()     # (code, 'wonders' | 'r11') -> pseudo batch
        for t, e, p, cats, named in todo:
            code = batch_of_file(p) or '??'
            tags = collections.OrderedDict()
            for c in kids(e):
                tags.setdefault(ln(c), c)
            cls = V9.bclass(tags)
            key = (code, 'wonders' if cls == 'WW' else 'r11')
            bt = batches.get(key)
            if bt is None:
                bt = V9.Batch.__new__(V9.Batch)
                bt.code, bt.root, bt.kind, bt.title, bt.size, bt.era = code, os.path.dirname(p), key[1], code, 0, None
                bt.files, bt.entries = [], collections.defaultdict(list)
                batches[key] = bt
            info = {'type': t, 'file': p, 'rn': self.relname(p), 'tags': tags, 'el': e, 'merge': False}
            bt.entries['BuildingInfo'].append(info)
            r9.o.named = bool(named)
            pt = txt(tags.get('PrereqTech'))
            era, cc = r9.tech(pt) if pt else ('', None)
            if cc is None:
                r9.o.skip_cost = True
            r9.o.era_note = '' if era in V9.CAPS else ' (technology era %s: judged with the Nanotech caps)' % (
                hz_r11.era_type(self.R['techs'].get(pt, {}).get('era', '')) or '?')
            r9.building(bt, info)
            r9.o.skip_cost = False
            r9.o.named = False
            r9.o.era_note = ''
        for bt in batches.values():
            r9.batch_rules(bt)


    # ------------------------------------------------------------------ R11-NAME
    def names(self):
        """exact display-name clashes against names_existing_r11.tsv, the round-11 plan / draft and the other staged
        round-11 batches (tools/names_r11.py's index; the base compares round-11 names with buildings only)"""
        import names_r11 as NR
        N = NR.N
        texts = dict((k, v[0]) for k, v in self.ctx.staged_text.items())
        skip_kinds = ('EventInfo', 'EventTriggerInfo', 'HintInfo', 'NewConceptInfo', 'TechInfo')
        for r, code in zip(self.roots, self.root_codes):
            ix, _b = NR.build_index(skip=code)
            for kind, t, e, p, merge in self.own:
                if merge or kind in skip_kinds or kind.endswith('ArtInfo') or not os.path.abspath(p).startswith(r):
                    continue
                d = ctext(e, 'Description')
                nm = texts.get(d)
                if not nm:
                    continue
                k = N.keyof(nm)
                if not k:
                    continue
                hits = []
                for i in ix.by_key.get(k, ()):
                    rec = ix.recs[i]
                    if rec[3] == t or (d.startswith('TXT_KEY_') and rec[3] == d[len('TXT_KEY_'):]):
                        continue
                    # R11-REINST: a registry row of this very batch as installed (names_existing_r11.tsv rebuilt after
                    # the round-11 install) is the batch's earlier copy
                    if rec[4] == 'live' and (rec[5] or '').split()[-1:] == [code]:
                        continue
                    hits.append('%s %s (%s%s)' % (rec[2], rec[3], rec[4], (' ' + rec[5]) if rec[5] else ''))
                if not hits:
                    continue
                if kind == 'CivicOptionInfo':
                    self.warn(p, t, 'R11-NAME category title "%s" is also the name of %s' % (nm, '; '.join(hits[:3])))
                else:
                    self.err(p, t, 'R11-NAME display name "%s" is already taken by %s (PRIMER 5: no name of ANY kind '
                                   'twice; python tools\\names_r11.py --mine %s "%s")' % (nm, '; '.join(hits[:3]), code, nm))

    # ------------------------------------------------------------------ R11-F
    def folders(self):
        active, dropped = hz_r11.load_registry()
        inst = set(hz_r11.installed_codes())
        for r, code in zip(self.roots, self.root_codes):
            if code in dropped:
                self.err(r, code, 'R11-F1 batch %s is DROPPED in BATCHES_R11.tsv: it must not be staged' % code)
            elif code not in active:
                self.err(r, code, 'R11-F1 %s is not a batch of BATCHES_R11.tsv (the coordinator registers codes)' % code)
            if code in inst:
                self.err(r, code, 'R11-F1 code %s is already used by an installed batch (integrate.BATCHES)' % code)
            for p in game_files(r):
                fn = os.path.basename(p)
                if fn.lower() == 'heritageinfos.xml':
                    continue
                b = batch_of_file(p)
                if b != code:
                    self.err(p, '', 'R11-F2 file name must start Horizons_%s_ or zDepend_Horizons_%s_ (found %s)'
                             % (code, code, b or 'no batch prefix'))
        for kind, t, e, p, merge in self.own:
            if kind == 'TechInfo':
                self.warn(p, t, 'R11-F3 a TechInfo in a batch: technologies come from the weave (PRIMER 3); write '
                                'techs_<B>.tsv and the four texts instead')

    # ------------------------------------------------------------------ R11-CUT
    def live_gate(self, t):
        """the technology of a LIVE Type from names_existing_r11.tsv ('' if none known, None if the Type is unknown)"""
        if self._live_gates is None:
            self._live_gates = {}
            rows = hz_r11.read_tsv(hz_r11.NAMES) or []
            for r in rows:
                if r.get('dead') == 'not-loaded':
                    continue
                self._live_gates.setdefault(r.get('type', ''), r.get('tech', ''))
        g = self._live_gates.get(t)
        if g is None:
            return None
        g = g.split()[0] if g else ''
        return g.split(':', 1)[1] if ':' in g else g

    def hq_tech(self, corp):
        """a corporation without TechPrereq opens with its headquarters: the PrereqTech of the building whose
        GlobalCorporationCommerce is it (CvGame.cpp 10913-10928, CvPlayer.cpp 27585-27593) - staged round 11 only"""
        for t, w in self.world.items():
            if w[0] == 'BuildingInfo' and ctext(w[1], 'GlobalCorporationCommerce') == corp:
                v = ctext(w[1], 'PrereqTech')
                if v and v != 'NONE':
                    return v
        return ''

    def faith_tech(self, t):
        """TechPrereq of a religion / corporation: staged round 11, else installed (core + Horizons module)"""
        w = self.world.get(t)
        if w:
            v = ctext(w[1], 'TechPrereq')
            if (not v or v == 'NONE') and w[0] == 'CorporationInfo':
                return self.hq_tech(t)
            return v
        if not hasattr(self, '_faith'):
            self._faith = {}
            pats = [os.path.join(hz_r11.MOD, 'Assets', 'XML', 'GameInfo', 'CIV4ReligionInfo.xml'),
                    os.path.join(hz_r11.MOD, 'Assets', 'XML', 'GameInfo', 'CIV4CorporationInfo.xml')]
            pats += glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', '**', '*ReligionInfo*.xml'), recursive=True)
            pats += glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', '**', '*CorporationInfo*.xml'), recursive=True)
            for p in pats:
                if os.path.exists(p):
                    for kind, tt, e in entries_of(p):
                        self._faith.setdefault(tt, ctext(e, 'TechPrereq'))
        return self._faith.get(t, '')

    def judge(self, path, t, what, tech, kind, via_faith=False):
        """one main technology against the cut-off; True if judged fine. tools-B Part 3: R11-GLOBAL - a bGlobal technology
        (one team in the world can ever have it) as main technology is an ERROR unless the entry is gated by the
        religion / corporation that technology founds (via_faith: R11-CUT's X6) or is a religion itself"""
        if tech and tech in global_techs() and not via_faith and kind not in ('ReligionInfo', 'religion'):
            self.err(path, t, 'R11-GLOBAL %s %s is a bGlobal technology: only ONE team in the world can ever have it '
                              '(CvPlayer::canEverResearch, CvPlayer.cpp 8365: no research once any team knows it - so no '
                              'trade either, canTradeItem asks canResearch), so this %s would exist for one civilization '
                              'only - hang it on another technology' % (what, tech, kind))
        c, how = self.col(tech)
        if how == 'none':
            self.err(path, t, 'R11-CUT no %s: a %s without a technology is available from turn 0 (DECISIONS_R11 3: '
                              'name a technology of column %d or later)' % (what, kind, hz_r11.CUTOFF + 1))
            return False
        if how == 'dummy':
            self.err(path, t, 'R11-CUT %s TECH_DUMMY: dead content for a %s (only granted-only promotions may sit '
                              'there)' % (what, kind))
            return False
        if how == 'unknown':
            return True                 # the base reports "unknown tech"
        if c is None:
            return True                 # a draft technology without a column: R11-K1 warns
        if c <= hz_r11.CUTOFF:
            self.err(path, t, 'R11-CUT %s %s is at live column %d: nothing of round 11 at column %d or earlier '
                              '(DECISIONS_R11 3; the player already has or nearly has it)' % (what, tech, c, hz_r11.CUTOFF))
            return False
        return True

    def cutoff(self):
        new_options = set(t for t, w in self.world.items() if w[0] == 'CivicOptionInfo')
        builds_of = collections.defaultdict(list)       # improvement / route -> [build techs]
        for t, w in self.world.items():
            if w[0] == 'BuildInfo':
                for tag in ('ImprovementType', 'RouteType'):
                    v = ctext(w[1], tag)
                    if v and v != 'NONE':
                        builds_of[v].append(ctext(w[1], 'PrereqTech'))
        for kind, t, e, p, merge in self.own:
            if merge:
                self.merge_entry(kind, t, e, p)
                continue
            if kind == 'EventTriggerInfo':
                self.trigger(t, e, p)
                continue
            tags = MAIN_TECH.get(kind)
            if not tags:
                continue
            if kind == 'CivicInfo' and ctext(e, 'TechPrereq') in ('', 'NONE') and \
                    ctext(e, 'CivicOptionType') in new_options:
                self.exempt(p, t, 'X1', 'tech-less default civic of the new category %s' % ctext(e, 'CivicOptionType'))
                continue
            if kind in ('BuildingInfo', 'UnitInfo') and ctext(e, 'iCost') == '-1':
                self.exempt(p, t, 'X2', 'iCost -1: %s' % ('event-only building' if kind == 'BuildingInfo'
                                                          else 'never trained (granted only)'))
                continue
            if kind == 'PromotionInfo' and ctext(e, 'TechPrereq') == 'TECH_DUMMY':
                self.exempt(p, t, 'X3', 'granted-only promotion on TECH_DUMMY')
                continue
            if kind in ('BuildingInfo', 'UnitInfo') and ctext(e, tags[0]) in ('', 'NONE'):
                gate = None
                for g in ('PrereqCorporation', 'FoundsCorporation', 'PrereqReligion', 'ReligionType'):
                    v = ctext(e, g)
                    if v and v != 'NONE':
                        gate = v
                        break
                if gate:
                    ft = self.faith_tech(gate)
                    self.exempt(p, t, 'X6', 'gated by %s, judged by its technology %s' % (gate, ft or 'NONE'))
                    if not ft and gate not in self.world and gate.startswith('CORPORATION_'):
                        self.warn(p, t, 'R11-CUT gated by the live corporation %s, which has no TechPrereq (it opens '
                                        'with its headquarters): show in notes that this opens after column %d'
                                  % (gate, hz_r11.CUTOFF))
                    else:
                        self.judge(p, t, '<TechPrereq> of %s' % gate, ft, kind, via_faith=True)
                    continue
            if kind == 'CorporationInfo' and ctext(e, 'TechPrereq') in ('', 'NONE'):
                hq = self.hq_tech(t)
                self.judge(p, t, '<TechPrereq> (none: the <PrereqTech> of its headquarters, the building whose '
                                 'GlobalCorporationCommerce is it)', hq, kind)
                continue
            if kind in VIA_BUILD and ctext(e, 'PrereqTech') in ('', 'NONE'):
                bt = builds_of.get(t)
                if bt:
                    cs = [(self.col(x)[0], x) for x in bt]
                    known = [x for x in cs if x[0] is not None]
                    tech = min(known)[1] if known else bt[0]
                    self.judge(p, t, '<PrereqTech> of its earliest build', tech, kind)
                    continue
                live_b = self.live_build_tech(t)
                if live_b is not None:
                    self.judge(p, t, '<PrereqTech> of its live build', live_b, kind)
                    continue
            if kind == 'HeritageInfo' and ctext(e, 'PrereqTech') in ('', 'NONE'):
                self.warn(p, t, 'R11-CUT a heritage without <PrereqTech>: say in notes how it is gated after column %d'
                          % hz_r11.CUTOFF)
                continue
            # R11-GLOBAL's X6: an entry gated by the religion / corporation its bGlobal technology founds
            faiths = [ctext(e, g) for g in ('PrereqReligion', 'ReligionType', 'PrereqCorporation', 'FoundsCorporation',
                                            'StateReligion') if ctext(e, g) and ctext(e, g) != 'NONE']
            ftechs = set(self.faith_tech(x) for x in faiths)
            for tag in tags:
                self.judge(p, t, '<%s>' % tag, ctext(e, tag), kind, via_faith=ctext(e, tag) in ftechs)

    def live_build_tech(self, t):
        """the earliest live BuildInfo technology that makes improvement / route t (None if no live build does)"""
        return None             # round-11 improvements and routes come with their own builds (PRIMER 4.11)

    def trigger(self, t, e, p):
        ands, ors = [], []
        for grp, lst in (('AndPreReqs', ands), ('OrPreReqs', ors)):
            g = child(e, grp)
            if g is not None:
                for path, v in leaves(g):
                    if v and v != 'NONE' and v.startswith('TECH_'):
                        lst.append(v)
        for tag in ('PrereqTech', 'TechPrereq'):
            v = ctext(e, tag)
            if v and v != 'NONE':
                ands.append(v)
        for x in ands:              # tools-B Part 3: R11-GLOBAL - an AND technology one team alone can have
            if x in global_techs():
                self.err(p, t, 'R11-GLOBAL the trigger needs the bGlobal technology %s (AND): only ONE team in the world '
                               'can ever have it (CvPlayer.cpp 8365) - use an OR list or another technology' % x)
        if not ands and not ors:
            req = child(e, 'BuildingsRequired')
            blds = [v for _p, v in leaves(req)] if req is not None else []
            blds = [b for b in blds if b in self.world]
            if blds:
                tb = [(self.col(ctext(self.world[b][1], 'PrereqTech'))[0], ctext(self.world[b][1], 'PrereqTech'))
                      for b in blds]
                tb = [x for x in tb if x[0] is not None]
                if tb:
                    self.judge(p, t, '<PrereqTech> of its required round-11 building', max(tb)[1], 'event trigger')
                    return
            self.err(p, t, 'R11-CUT no technology in <AndPreReqs> / <OrPreReqs>: the trigger can fire from turn 0 '
                           '(DECISIONS_R11 3)')
            return
        # the trigger is open once every AND technology and one OR technology is known
        cols = []
        for x in ands:
            c, how = self.col(x)
            if how in ('unknown', 'dummy') or (c is None and how == 'draft'):
                return
            cols.append((c, x, 'AND'))
        if ors:
            oc = []
            for x in ors:
                c, how = self.col(x)
                if how == 'dummy':
                    continue
                if how == 'unknown' or (c is None and how == 'draft'):
                    return
                oc.append((c, x, 'OR'))
            if oc:
                cols.append(min(oc))
        if not cols:
            return
        c, x, which = max(cols)
        if c <= hz_r11.CUTOFF:
            self.err(p, t, 'R11-CUT the trigger opens with %s (%s list) at live column %d: nothing of round 11 at '
                           'column %d or earlier (DECISIONS_R11 3)' % (x, which, c, hz_r11.CUTOFF))

    def merge_entry(self, kind, t, e, p):
        tags = [ln(c) for c in kids(e) if ln(c) not in ('Type',)]
        rest = [x for x in tags if x not in RESTATE]
        if kind == 'UnitInfo' and rest == ['UnitUpgrades']:
            self.exempt(p, t, 'X4', 'merge entry that only adds an upgrade edge')
            return
        own_new = set(self.world)
        linked = []
        for c in kids(e):
            if ln(c) in ('Type',) or ln(c) in RESTATE:
                continue
            vals = [v for _path, v in leaves(c) if v and re.match(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$', v)]
            if not any(v in own_new for v in vals):
                break
            linked.append(ln(c))
        else:
            if rest:
                self.exempt(p, t, 'X5', 'merge entry whose tags only link new round-11 Types (%s)' % ', '.join(rest))
                return
        tags_main = MAIN_TECH.get(kind)
        if not tags_main:
            return
        restated = [ctext(e, tg) for tg in tags_main if ctext(e, tg)]
        if restated:
            for tg in tags_main:
                if ctext(e, tg):
                    self.judge(p, t, '<%s> (restated in the merge entry)' % tg, ctext(e, tg), kind)
            return
        g = self.live_gate(t)
        if g is None:
            self.warn(p, t, 'R11-CUT merge entry for %s: its live technology is unknown (not in names_existing_r11.tsv); '
                            'judge by hand that it changes nothing before column %d' % (t, hz_r11.CUTOFF + 1))
            return
        c, how = self.col(g)
        if how == 'none':
            self.err(p, t, 'R11-CUT merge entry changes the live %s %s, which has no technology (available from turn '
                           '0): round 11 may only change content of column %d or later' % (kind, t, hz_r11.CUTOFF + 1))
        elif c is not None and c <= hz_r11.CUTOFF:
            self.err(p, t, 'R11-CUT merge entry changes the live %s %s, whose technology %s is at live column %d '
                           '(DECISIONS_R11 3; exempt are only upgrade edges and links to new round-11 Types)'
                     % (kind, t, g, c))

    # ------------------------------------------------------------------ R11-LANG (tools-B Part 3: decision 6.4)
    def language(self):
        """the language ladder AS IT WILL BE after the install (DECISIONS_R11 6.4): every language civic - live (core +
        installed Horizons module) and staged round-11 - is placed by its technology's column on the NEW grid
        (content/r11/weave/grid_after.tsv x_new; a round-11 technology by the plan; an unplaced draft one between its
        decision-6.4 neighbours, WARN); the table's values are dealt out by POSITION (decision 6.4: two neighbours SWAP
        values when the cells put one on the other side); a staged round-11 rung must carry exactly the value of its
        position. Existing rungs are not judged by their installed numbers - the install applies the table
        (tools/language_ladder.py --v2, tools/language_ladder_v2_pack.py). The same algorithm as staging/IE/_work/
        verify_ie.py check_ladder (the reference)."""
        mine = [(t, e, p) for kind, t, e, p, merge in self.own
                if kind == 'CivicInfo' and not merge and ctext(e, 'CivicOptionType') == 'CIVICOPTION_LANGUAGE']
        if not mine:
            return
        names, table = ladder_64()
        grid = new_grid()

        def col(tech):
            if not tech or tech == 'NONE':
                return -1
            rec = self.techs.get(tech)
            if rec is not None:
                return rec.get('x')             # a round-11 technology: the plan's column (None: draft)
            return grid.get(tech, self.R['techs'].get(tech, {}).get('gx'))
        rungs = {}              # Type -> [col, element, where]

        def cm(e):
            c = child(e, 'CommerceModifiers')
            v = [int(txt(x)) if re.match(r'^-?\d+$', txt(x)) else 0 for x in kids(c)] if c is not None else []
            return (v + [0, 0])[:2]
        files = [os.path.join(hz_r11.MOD, 'Assets', 'XML', 'Civilizations', 'CIV4CivicInfos.xml')]
        files += sorted(glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', 'Horizons', '*CivicInfos.xml')))
        for f in files:
            for kind, t, e in entries_of(f):
                if kind == 'CivicInfo' and ctext(e, 'CivicOptionType') == 'CIVICOPTION_LANGUAGE':
                    rungs.setdefault(t, [col(ctext(e, 'TechPrereq')), e, 'live'])
        for t, w in self.world.items():
            if w[0] == 'CivicInfo' and ctext(w[1], 'CivicOptionType') == 'CIVICOPTION_LANGUAGE':
                rungs[t] = [col(ctext(w[1], 'TechPrereq')), w[1], 'staged ' + w[2]]
        own = dict((t, p) for t, e, p in mine)
        for t, p in own.items():
            if t not in names:
                self.err(p, t, 'R11-LANG %s is no rung of decision 6.4\'s ladder (DECISIONS_R11 6.4 names every language '
                               'civic; a new rung needs the coordinator\'s table first)' % t)
        lad = dict((t, v) for t, v in rungs.items() if t in names)
        for t in [x for x in rungs if x not in names and x not in own]:
            RUN['notes'].append('R11-LANG %s (%s) is a language civic outside decision 6.4\'s table: left out of the '
                                'ladder' % (t, rungs[t][2]))
        for t, v in lad.items():
            if v[0] is None:            # an unplaced draft technology: decision 6.4's place
                i = names.index(t)
                lo = [lad[x][0] for x in names[:i] if x in lad and lad[x][0] is not None]
                hi = [lad[x][0] for x in names[i + 1:] if x in lad and lad[x][0] is not None]
                v[0] = ((lo[-1] if lo else 0) + (hi[0] if hi else 999)) / 2.0
                if t in own:
                    self.warn(own[t], t, 'R11-LANG the technology has no column yet (draft): ladder place assumed as '
                                         'decision 6.4 reads it')
        order = sorted(lad, key=lambda t: (lad[t][0], t))
        named = [t for t in names if t in lad]
        want = dict(zip(order, sorted(table[names.index(t)] for t in named)))
        if order != named:
            RUN['notes'].append('R11-LANG the new grid orders the ladder otherwise than decision 6.4 reads it - values '
                                'follow positions (SWAP): %s' % ', '.join(
                                    '%s %d/%d' % (t, want[t][0], want[t][1]) for t in order
                                    if want[t] != table[names.index(t)]))
        for t, p in own.items():
            if t not in want:
                continue
            g, r = cm(lad[t][1])
            if (g, r) != want[t]:
                i = order.index(t)
                nb = ', '.join('%s %d/%d' % (x, want[x][0], want[x][1]) for x in order[max(0, i - 1):i + 2] if x != t)
                self.err(p, t, 'R11-LANG gold/research %d/%d at column %s: its position %d on the ladder after the install '
                               'wants %d/%d (DECISIONS_R11 6.4; neighbours %s)'
                         % (g, r, lad[t][0], i, want[t][0], want[t][1], nb))
        RUN['ladder'] = ' '.join('%s@%s=%d/%d' % (t.replace('CIVIC_', ''), lad[t][0], want[t][0], want[t][1]) for t in order)

    # ------------------------------------------------------------------ R11-TEXT, R11-WORDS
    def texts(self):
        space = set()
        pedia_kind = {}
        for kind, t, e, p, merge in self.own:
            if merge:
                continue
            ped, strat = ctext(e, 'Civilopedia'), ctext(e, 'Strategy')
            if kind == 'BuildingInfo':
                cats = [v for _pp, v in leaves(child(e, 'MapCategoryTypes'))] if child(e, 'MapCategoryTypes') is not None else []
                # tools-B 2026-11-28: "space" as R11-SPACE has it (an AQUATIC-only building is no space building);
                # a space World Wonder may be a real proposal: 60-160 words (DECISIONS_R11 10, PH)
                k = 'building' if self.space_kind(cats) != 'space' else (
                    'building-space-wonder' if ctext(e, 'iMaxGlobalInstances') == '1' else 'building-space')
                if ped:
                    pedia_kind[ped] = k
            elif kind == 'CivicInfo' and ped:
                pedia_kind[ped] = 'civic'
        for t in self.techs:
            pedia_kind.setdefault('TXT_KEY_%s_PEDIA' % t, 'tech')
        for r in self.roots:
            for p in game_files(r):
                if 'gametext' not in os.path.basename(p).lower():
                    continue
                try:
                    raw = io.open(p, encoding='utf-8', errors='replace').read()
                except OSError:
                    continue
                raw = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), raw, flags=re.S)
                for m in re.finditer(r'<TEXT>(.*?)</TEXT>', raw, re.S):
                    blk = m.group(1)
                    mt = re.search(r'<Tag>\s*([^<\s]+)\s*</Tag>', blk)
                    me = re.search(r'<English>(.*?)</English>', blk, re.S)
                    if not mt or not me:
                        continue
                    key, eng = mt.group(1), me.group(1)
                    self.text_rules(p, key, eng)
                    self.word_rules(p, key, eng, pedia_kind)

    def text_rules(self, p, key, eng):
        plain = re.sub(r'%%|%[sdDfF]\d+(:\d+)?(_[a-z_]+)?', lambda m: '%' if m.group(0) == '%%' else '', eng)
        if '%' in plain:
            self.err(p, key, 'R11-TEXT a percent sign: write "percent" (PRIMER 5)')
        esc = sorted(set(re.findall(r'&(?:lt|gt|amp|quot|apos);', eng)))
        if esc:
            self.err(p, key, 'R11-TEXT escaped markup %s: no raw <, >, & in texts (PRIMER 5)' % ' '.join(esc))
        bad = sorted(set(int(x) for x in re.findall(r'&#(\d+);', eng) if int(x) in BAD_ENTITIES))
        bad += sorted(set(int(x, 16) for x in re.findall(r'&#[xX]([0-9a-fA-F]+);', eng) if int(x, 16) in BAD_ENTITIES))
        if bad:
            self.err(p, key, 'R11-TEXT typographic character(s) %s: plain ASCII dashes and quotes only (PRIMER 5)'
                     % ' '.join('&#%d;' % b for b in bad))

    def word_rules(self, p, key, eng, pedia_kind):
        s = re.sub(r'\[[^\]]*\]', ' ', eng)
        s = re.sub(r'&#\d+;', 'x', s)
        n = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))
        k = pedia_kind.get(key)
        if k:
            lo, hi = WORDS[k]
            if not lo <= n <= hi:
                self.warn(p, key, 'R11-WORDS %s pedia has %d words; PRIMER 5 wants %d-%d' % (k.replace('-', ' '), n, lo, hi))
        if key.endswith('_STRATEGY'):
            sent = len([x for x in re.split(r'[.!?]+(?:\s|$)', s.strip()) if x.strip()])
            if sent > 2 or re.search(r'\d', s):
                self.warn(p, key, 'R11-WORDS Strategy should be 1-2 sentences in words, no numbers (has %d sentence(s)%s)'
                          % (sent, ', digits' if re.search(r'\d', s) else ''))
        if key.endswith('_QUOTE') and key.startswith('TXT_KEY_TECH_HZ_'):
            if len(re.sub(r'\s+', ' ', eng).strip()) > 220:
                self.warn(p, key, 'R11-WORDS a technology quote of more than 220 characters')


# round 9's rules that round 11 does not apply to its space buildings (R11-SPACE)
R9_SKIP = ('R9-K1', 'R9-S7', 'R9-W1', 'R9-W2', 'R9-W3', 'R9-W4', 'R9-W5', 'R9-L1', 'R9-L2', 'R9-L3', 'R9-E15')


class Out11(V9.Out):
    """round 9's rule lines, re-labelled R11-SPACE and filtered for round 11 (DECISIONS_R11 10)"""

    def __init__(self, rep, relname):
        V9.Out.__init__(self, rep)
        self.relname = relname
        self.named = False
        self.skip_cost = False
        self.era_note = ''

    def __call__(self, rid, f, t, msg, level=None):
        if rid in R9_SKIP or (rid.startswith(('R9-BS', 'R9-BM', 'R9-BI', 'R9-BE', 'R9-BC', 'R9-G', 'R9-Z', 'R9-R',
                                              'R9-T', 'R9-A', 'R9-N', 'R9-F')) and not rid.startswith('R9-GB')):
            return
        if rid == 'R9-M2':
            return                          # a note (R11.space); beyond-Sol categories are R11-SPACE errors
        if rid == 'R9-M1':
            if self.named:
                return                      # a named-world building needs no orbital category
            level = W
        if rid == 'R9-C1' and self.skip_cost and 'no cost row for cost_col None' in msg:
            return                          # a draft technology: R11-K1 says the price is not checked yet
        if rid == 'R9-E9' and 'forbidden in batch' in msg:
            pp = re.findall(r'(\w+) ([+-]\d+)', msg.split('(', 1)[0].split('effect', 1)[-1])
            if pp and all(k in ('iHappinessPercentPerPopulation', 'iHealthPercentPerPopulation') and 0 < int(v) <= 2
                          for k, v in pp):
                level = W
                msg += ' - accepted as round 9\'s BH exception (DECISIONS_R11 10: RY\'s Habitat Planning Office); ' \
                       'only for a habitat / commons building'
        if rid in ('R9-E1', 'R9-E2', 'R9-E3', 'R9-E4', 'R9-E6') and self.era_note:
            msg += self.era_note
        lvl, sec, _ = V9.RULES[rid]
        level = level or lvl
        line = 'R11-SPACE %s %s (round 9 guide %s)' % (rid, msg, sec)
        if level == E:
            self.rep.err(f, t, line)
        else:
            self.rep.warn(f, t, line)


# ============================================================================ main
def rules_text():
    return '\n'.join('%-9s %-6s %s' % (rid, lv, tx) for rid, (lv, tx) in RULES.items())


def part_b(roots):
    """validate_r10_layers.py on the folders that stage improvements or builds -> (errors, warnings)"""
    sel = [r for r in roots if any(re.search(r'_CIV4(Improvement|Build)Infos\.xml$', os.path.basename(p), re.I)
                                   for p in game_files(r))]
    if not sel:
        print('\n== part B: no improvements or builds staged - tools/validate_r10_layers.py not needed')
        return 0, 0
    print('\n== part B: tools/validate_r10_layers.py (C1-C4) on %s' % ' '.join(os.path.basename(r) for r in sel))
    # tools-B Part 3: --r11 = C4 leaves new improvements of round-11 (non-G) batches alone, REF knows round-11 techs
    r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'validate_r10_layers.py'), '--r11'] +
                       [os.path.abspath(x) for x in sel],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (r.stdout or '') + (r.stderr or '')
    print(out.rstrip())
    m = re.search(r'ERRORS: (\d+), WARNINGS: (\d+)', out)
    return (int(m.group(1)), int(m.group(2))) if m else (1, 0)


def _art_seq(e):
    """(tag, text) of every child of an ImprovementArtInfo but Type and Button, in order (whitespace-normalised)"""
    return tuple((ln(c), re.sub(r'\s+', ' ', txt(c))) for c in kids(e) if ln(c) not in ('Type', 'Button'))


def live_improvement_art():
    """ART_DEF Type -> (sequence, file) of the INSTALLED game: core CIV4ArtDefines_Improvement.xml, then every module
    *ArtDefines_Improvement*.xml (a module entry replaces the core one: round 10's GX overrides)"""
    out = {}
    files = [os.path.join(hz_r11.MOD, 'Assets', 'XML', 'Art', 'CIV4ArtDefines_Improvement.xml')]
    files += sorted(glob.glob(os.path.join(hz_r11.MOD, 'Assets', 'Modules', '**', '*ArtDefines_Improvement*.xml'),
                              recursive=True), key=lambda s: s.lower())
    for p in files:
        if os.path.isfile(p):
            for kind, t, e in entries_of(p):
                if kind == 'ImprovementArtInfo':
                    out[t] = (_art_seq(e), os.path.relpath(p, hz_r11.MOD))
    return out


def part_c(roots):
    """R11-ART (tools-B Part 3) + R10-K1: every NEW improvement of a round-11 batch is PRIMARY and its art define is a
    tag-for-tag copy of a LIVE improvement art define (only Type and Button differ: the round-10 plot-art file draws no
    round-11 Type, so the copy is drawn as its donor is); then round 10's KFM rule (validate_r10.part_c). -> errors"""
    sel = [r for r in roots if any(re.search(r'_CIV4(ImprovementInfos|ArtDefines_Improvement)\.xml$', os.path.basename(p), re.I)
                                   for p in game_files(r))]
    if not sel:
        print('\n== part C: no improvements staged - R11-ART and the KFM rule not needed')
        return 0
    print('\n== part C: R11-ART (primary improvements, art defines copied from a live donor) on %s'
          % ' '.join(os.path.basename(r) for r in sel))
    live = live_improvement_art()
    by_seq = {}
    for t, (seq, f) in live.items():
        by_seq.setdefault(seq, []).append(t)
    ne = 0
    for r in sel:
        staged_art = {}
        imps = []
        for p in game_files(r):
            fn = os.path.basename(p).lower()
            if fn.startswith('zdepend_'):
                continue
            for kind, t, e in entries_of(p):
                if kind == 'ImprovementArtInfo':
                    staged_art[t] = e
                elif kind == 'ImprovementInfo':
                    imps.append((t, e, p))
        for t, e, p in imps:
            if ctext(e, 'bSecondaryLayer') == '1':
                ne += 1
                print('  ERROR [%s] R11-ART a complementary (bSecondaryLayer) improvement: round 11 adds PRIMARY '
                      'improvements only (the round-10 plot-art generator draws staging\\G* Types alone)' % t)
            art = ctext(e, 'ArtDefineTag')
            if not art:
                ne += 1
                print('  ERROR [%s] R11-ART no <ArtDefineTag>' % t)
                continue
            if art in staged_art:
                seq = _art_seq(staged_art[art])
                donors = sorted(by_seq.get(seq, []))
                if donors:
                    print('  ok    [%s] %s = %s tag for tag (Type and Button aside; %s)%s'
                          % (t, art, donors[0], live[donors[0]][1],
                             ('; the same define as %s' % ', '.join(donors[1:4])) if len(donors) > 1 else ''))
                else:
                    ne += 1
                    print('  ERROR [%s] R11-ART art define %s is no tag-for-tag copy of any live improvement art define '
                          '(Type and Button may differ, nothing else: NIF, KFM, scales, order)' % (t, art))
            elif art in live:
                print('  ok    [%s] uses the live art define %s itself' % (t, art))
            else:
                ne += 1
                print('  ERROR [%s] R11-ART art define %s is neither staged in %s nor live'
                      % (t, art, os.path.basename(r)))
    print('part C (R11-ART): ERRORS %d' % ne)
    print('\n== part C: R10-K1 the KFM rule of decision 40 (the plot-art file generated now, the art-define overrides applied)')
    try:
        ek = V10.part_c()
    except Exception as e:                  # the generator needs the live plot-art original; say so, never pass silently
        print('  ERROR R10-K1 the KFM rule could not run: %s' % e)
        ek = 1
    return ne + ek


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if '--rules' in argv:
        print(rules_text())
        return 0
    roots = [a for a in argv if not a.startswith('--')]
    if not roots:
        print(__doc__)
        return 2
    for r in roots:
        if not os.path.isdir(r):
            print('no such folder: %s' % r)
            return 2
    if not os.path.exists(hz_r11.REFS):
        print('%s is missing: run python tools\\build_refs_r11.py (about 15 s)' % hz_r11.REFS)
        return 2
    if len(set(os.path.isabs(r) for r in roots)) > 1:
        roots = [os.path.abspath(r) for r in roots]
    inst = set(hz_r11.installed_codes())
    RUN['codes'] = [c for c in hz_r11.r11_batches() if c not in inst]
    RUN['codes'] += [os.path.basename(os.path.normpath(r)).upper() for r in roots
                     if os.path.basename(os.path.normpath(r)).upper() not in RUN['codes']
                     and os.path.basename(os.path.normpath(r)).upper() not in inst]
    RUN['roots'] = [os.path.basename(os.path.normpath(r)).upper() for r in roots]
    RUN['root_paths'] = [os.path.abspath(r) for r in roots]
    V8.RUN['plan'] = V8.hz_r8.load_tech_plan()[0]
    # ---- part A
    buf = io.StringIO()
    real = sys.stdout
    sys.stdout = buf
    try:
        HV.main(roots)
    finally:
        sys.stdout = real
    lines = [x for x in buf.getvalue().rstrip('\n').split('\n') if not x.startswith('ERRORS:')]
    print('== part A: the validator stack (hz_validate + rounds 7-10) with the round-11 rules')
    print('\n'.join(lines))
    rep = V8.RUN.get('rep')
    ea = rep.count('ERROR') if rep else 1
    wa = rep.count('WARN') if rep else 0
    live_n = sum(1 for t in RUN['r11_techs'])
    src = {'plan': 'TECH_PLAN_R11.tsv', 'draft': 'TECH_DRAFT_R11.tsv (draft)'}.get(RUN['src'], 'no plan or draft yet')
    print('round 11: judged against the installed game (R11-BASE, %s); %d round-11 technologies (%s); batches %s; '
          'cut-off live column %d; %d rules (validate_r11.py --rules)'
          % (os.path.basename(hz_r11.REFS), live_n, src, ' '.join(RUN['roots']) or '-', hz_r11.CUTOFF, len(RULES)))
    for x in RUN['exempt']:
        print('R11-CUT exemption ' + x)
    if RUN.get('ladder'):
        print('round 11 note: R11-LANG the ladder after the install (civic@new column=gold/research): ' + RUN['ladder'])
    if RUN.get('mapres'):
        print('round 11 note: R11-MAP %d placement-tag lines of MAP resources (batches of group "map") not counted - the '
              'manufactured-bonus rules do not apply to them (round 9 BR\'s exemption)' % RUN['mapres'])
    if RUN.get('reinst'):
        print('round 11 note: R11-REINST %d Types / text keys are defined by the INSTALLED copy of the same file (this '
              'batch as installed) - not counted as clashes' % RUN['reinst'])
    for n in RUN['notes'] + list(V9.RUN.get('notes', [])) + list(V8.RUN.get('notes', [])):
        print('round 11 note: ' + n)
    print('part A: ERRORS %d, WARNINGS %d' % (ea, wa))
    # ---- part B, part N
    eb, wb = part_b(roots)
    ec = part_c(roots)
    en = V10.part_n(roots)
    ne, nw = ea + eb + ec + en, wa + wb
    print('ERRORS: %d  WARNINGS: %d' % (ne, nw))
    return 1 if ne else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
