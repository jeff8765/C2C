# -*- coding: utf-8 -*-
"""The game as it is installed today plus the staged round-7 batches, reduced to what the re-home tools need.

Used by tools\\rehome_check.py and tools\\rehome_apply.py.  Read-only.

  load()  -> Model
    .entries[(kind, Type)] = {'kind', 'type', 'src', 'batch', 'file', 'tags', 'vals', 'num'}
        src    'live' (core or a loaded module, Horizons rounds 1-6 included) | 'staged' (a round-7 batch in staging)
        batch  the Horizons batch that defines it (file name Horizons_<B>_...), else ''
        file   the defining file, relative to the mod root
        tags   names of the entry's own tags (direct children), after merges
        vals   tag path -> list of identifier values (BUILDING_ / UNIT_ / BONUS_ / TECH_ / ...), after merges
        num    selected plain tags (iCost, bCapital, iPlacementOrder ...) -> text
        module, rank   the folder that defines it ('core' or the module) and its place in the load order
        merges         [[module, rank, [tags]]] of the module entries that patch it
        restate        buildings and units: the loss-prone tags (LOST below) the entry REALLY has today, as XML lines -
                       what a new merge entry must restate so that nothing of the entry is lost
        lost_live      [[tag, XML lines, file]]: what a live merge entry of the mod has already dropped
        pre_rehome     its PrereqTech before the installed round-7 re-home entry (zDepend_Horizons_TX_...) changed it
        pre_tags       bonuses: {TechReveal / TechCityTrade: the technology before the installed re-home entry}
    .horizons_rank     place of the Horizons module in the load order
    .patches[(kind, Type)] = [(file, {tag: text})]   staged merge entries for LIVE types (not applied to .entries)
    .python[Type] = [files]                           where Assets\\Python names a BUILDING_ / UNIT_ Type
    .names[Type] = English display name               (content\\r7\\names_existing_r7.tsv)

Merge rule: a later entry with the same Type overrides the tags it carries (bForceOverwrite replaces the entry) - the
same simplification as survey\\c2c_model.py; good enough to find who names whom.  The model is cached in
tools\\rehome_model.cache.json and rebuilt when any source file changed (size or time).
"""
import collections
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HZ, 'survey'))
sys.path.insert(0, HERE)
import c2c_model as M   # noqa: E402
import hz_r7            # noqa: E402

VERSION = 8         # of the cache layout: a cache written by another version is rebuilt
# the pack's own installed re-home merge files: round 7's (batch TX) and, since 2026-11-15, round 8's (batch DA) -
# the value before such an entry is what a re-home row's old_tech means (pre_rehome / pre_tags)
REHOME_MERGE_FILES = ('zdepend_horizons_tx_', 'zdepend_horizons_da_',
                      'zdepend_horizons_lg_')     # round 11 (2026-11-28): batch LG carries round 11's (rehome_apply_r11.py)
# the pack's complete restatements of core entries (bForceOverwrite of the core entry + the merges before it): batch
# XR's replacement buildings (2026-11-18). They do not make a core Type the pack's own (round 11, tools-B).
RESTATE_FILES = ('zdepend_horizons_xr_',)
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')
# the cache belongs to one staging folder: a proof run on a scratch staging folder (HZ_STAGING) keeps its own
CACHE = os.path.join(os.path.dirname(STAGING), 'rehome_model.cache.json') if os.environ.get('HZ_STAGING') else \
    os.path.join(HERE, 'rehome_model.cache.json')
PYTHON = os.path.join(M.ASSETS, 'Python')
IDENT = re.compile(r'^(BUILDING|UNIT|BONUS|TECH|CIVIC|CIVICOPTION|RELIGION|SPECIALBUILDING|PROJECT|CIVILIZATION|CORPORATION|'
                   r'IMPROVEMENT|MAPCATEGORY|BONUSCLASS|UNITCOMBAT|SPECIALUNIT|GOM|C2C_ERA|HERITAGE|FEATURE|TERRAIN)_[A-Z0-9_]+$')
NUM_TAGS = ('iCost', 'bCapital', 'bGovernmentCenter', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'iPlacementOrder',
            'bAutoBuild', 'bGraphicalOnly', 'iCombat', 'bNoLimit', 'bForceOverwrite', 'iNumFreeBonuses', 'bDisable',
            'iGridX', 'iGridY', 'Era', 'iPrereqAndTechs')
BATCH_FILE = re.compile(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', re.I)


class Model(object):
    pass


def _live_files():
    out = []
    for base, dirs, files in os.walk(M.XML):
        dirs.sort(key=lambda s: s.upper())
        low = base.lower()
        if any(os.sep + x in low for x in ('gametext', 'schema', 'audio')) or low.endswith(os.sep + 'art'):
            continue
        for f in sorted(files, key=lambda s: s.upper()):
            if f.lower().endswith('.xml') and 'artdefines' not in f.lower():
                out.append(os.path.join(base, f))
    leaves, disabled = M.module_leaf_dirs('listed')
    for d in leaves:
        for base, dirs, files in os.walk(d):
            dirs.sort(key=lambda s: s.upper())
            for f in sorted(files, key=lambda s: s.upper()):
                if f.lower().endswith('.xml') and f != M.MLF_NAME and 'artdefines' not in f.lower():
                    out.append(os.path.join(base, f))
    return out


def _staged_files():
    out = []
    if os.path.isdir(STAGING):
        for b in sorted(os.listdir(STAGING)):
            d = os.path.join(STAGING, b, 'Modules', 'Horizons')
            if b in hz_r7.BATCHES and os.path.isdir(d):
                for f in sorted(os.listdir(d), key=lambda s: s.upper()):
                    if f.lower().endswith('.xml') and 'artdefines' not in f.lower():
                        out.append(os.path.join(d, f))
    return out


# the pack's own Python (integrate.PACK_FILES): it names Types at run time, independent of their technology (round 8's
# HzCrescendoData.py lists the Great Filters' buildings, e.g. the Lunar Ark) - not "the mod's Python" of the rule
PACK_PY = ('hzatlas.py', 'hztapestry.py', 'hzcrescendo.py', 'hzcrescendodata.py',
           'hzfirmament.py',       # round 9 (2026-11-16): batch BA's Python is the pack's too
           'hzgrandeur.py', 'hzgrandeurdata.py',    # round 11 (2026-11-28): batch LG's
           # round 12 (r12-tools, 2026-12-02): the two GENERATED data tables of round 12. They only LIST Types - the
           # History screen's Ledger (JK: buildings shown by thread / capstone) and the works counter (KP: builds,
           # improvements, marker buildings counted per city) - and read nothing from a Type's technology, so a re-home
           # cannot change what they do. Found by the bench 2026-12-01: with Act III installed, assemble's round-7 step
           # refused BUILDING_HZ_LEGACY_CONSERVATION ("the mod's Python names it (Contrib/HzHistoryData.py)").
           # NOT listed (the rule stays): HzHistory.py, HzHistoryText.py, HzWorldwright.py - logic modules.
           'hzhistorydata.py', 'hzworldwrightdata.py',
           # round 15 patch 15.1 (r14-tools, 2026-12-06): batch LV's GENERATED ship table. It lists each ship's unit,
           # Departure Hall and technology - for the two worldships already the re-homed TECH_HZ_GENERATION_SHIPS - and the
           # module takes the technology from its own row, so a re-home cannot change what it does. Found when round 15
           # was live: assemble's round-7 step refused UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI / _BARNARDS_STAR ("the mod's
           # Python names it (Contrib/HzVoyagesData.py)"). NOT listed: HzVoyages.py, HzVoyagesScreen.py (logic modules).
           'hzvoyagesdata.py')


def _python_files():
    out = []
    for base, dirs, files in os.walk(PYTHON):
        for f in files:
            if f.lower().endswith('.py') and f.lower() not in PACK_PY:
                out.append(os.path.join(base, f))
    return sorted(out)


def _fingerprint(files):
    h = hashlib.sha1()
    for p in files:
        try:
            st = os.stat(p)
            h.update(('%s|%d|%d\n' % (p, st.st_size, st.st_mtime_ns)).encode('utf-8'))
        except OSError:
            h.update(('%s|gone\n' % p).encode('utf-8'))
    return h.hexdigest()


# Tags a merge entry (a module entry for an existing Type, no bForceOverwrite) LOSES unless it restates them - read in
# engine\c2c\Sources (details and line numbers: tools\R7_TOOLS.md, "Sparse merge entries"):
#   buildings  GreatPeopleUnitType, PropertySpawnUnit  kept as text for pass 3, and pass 3 reads the MERGE entry's text
#              bFreshWater, iDCMAirbombMission         read, but copyNonDefaults has no line for them
#   units      FormationType                           inherited only when restated as FORMATION_TYPE_DEFAULT
#              CivilizationNames                       pass-3 text of the merge entry only
#              ExtraHoverText, iAttackCombatModifier, iDefenseCombatModifier   no line in copyNonDefaults
#   bonuses    nothing: CvBonusInfo::copyNonDefaults (CvBonusInfo.cpp 493-585) has a line for every tag that read()
#              (386-492) reads; lists are united with the live ones and PropertyManipulators are copied once, so a
#              bonus entry must restate NOTHING (a restated PropertyManipulators block would be added a second time)
LOST = {'BuildingInfo': ('GreatPeopleUnitType', 'PropertySpawnUnit', 'bFreshWater', 'iDCMAirbombMission'),
        'UnitInfo': ('FormationType', 'CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier'),
        'BonusInfo': ()}
BONUS_TECH_TAGS = ('TechReveal', 'TechCityTrade')


def _has_value(el):
    if el is None:
        return False
    if len(el):
        return True
    return (el.text or '').strip() not in ('', '0', 'NONE')


def _ser(el, depth=0):
    """An element as indented XML lines without namespaces."""
    name = M.ln(el)
    children = [c for c in el if M.ln(c) is not None]
    pad = '\t' * depth
    if not children:
        return ['%s<%s>%s</%s>' % (pad, name, (el.text or '').strip(), name)]
    out = ['%s<%s>' % (pad, name)]
    for c in children:
        out += _ser(c, depth + 1)
    out.append('%s</%s>' % (pad, name))
    return out


def _module_of(path):
    """('core' | top module folder, True if the file is in a module folder)."""
    if os.path.normcase(path).startswith(os.path.normcase(M.MODULES) + os.sep):
        return os.path.relpath(path, M.MODULES).replace('\\', '/').split('/')[0], True
    return 'core', False


def _scan(files, staged, entries, patches):
    order = {}              # module -> load rank (core 0, then the modules in the order their files come)
    for path in files:
        try:
            root = M.parse_xml(path)
        except Exception as e:
            print('PARSE FAIL %s: %s' % (M.rel(path), e))
            continue
        m = BATCH_FILE.match(os.path.basename(path))
        batch = m.group(1).upper() if m else ''
        module, in_module = _module_of(path)
        if staged:
            module = 'Horizons'
        rank = order.setdefault(module, len(order))
        for el in root.iter():
            kind = M.ln(el)
            if kind is None or not kind.endswith('Info') or kind.endswith('ArtInfo'):
                continue
            tags = collections.OrderedDict()
            for c in el:
                cn = M.ln(c)
                if cn is not None and cn not in tags:
                    tags[cn] = c
            t = M.txt(tags.get('Type'))
            if not t or 'ReplacementID' in tags:
                continue
            key = (kind, t)
            lost = LOST.get(kind, ())
            if key not in entries:
                entries[key] = {'kind': kind, 'type': t, 'src': 'staged' if staged else 'live', 'batch': batch,
                                'file': M.rel(path), 'el': tags, 'module': module, 'rank': rank,
                                'restate': collections.OrderedDict((x, _ser(tags[x])) for x in lost if _has_value(tags.get(x)))}
            elif staged and entries[key]['src'] == 'live':
                # a staged merge entry for a live Type: remembered, not applied (the tools ask about the game as it is)
                patches.setdefault(key, []).append((M.rel(path), dict((k, M.txt(v)) for k, v in tags.items() if k != 'Type' and not len(v))))
            elif M.txt(tags.get('bForceOverwrite')) == '1' and os.path.basename(path).lower().startswith(RESTATE_FILES):
                # round 11 (tools-B, sandbox proof 2026-11-29): batch XR's complete definitions of CORE buildings
                # (tools/replace_apply.py, 2026-11-18) restate the core entry plus every merge loaded before them -
                # round 7's and round 8's re-homes included. The Type stays the core's (a merge-mode re-home); the
                # technology before the re-home entry is still pre_rehome. Without this, every re-homed core building
                # that XR restates became "the pack's own" and rehome_apply.py / rehome_apply_r8.py refused 4 + 2 rows
                # and rewrote TX's / DA's installed merge files (an assembly of the round-10 game failed since 11-18).
                e = entries[key]
                for k, v in tags.items():
                    if k not in ('Type', 'bForceOverwrite'):
                        e['el'][k] = v
                e.setdefault('merged_by', []).append(M.rel(path))
                e.setdefault('merges', []).append([module, rank, [k for k in tags if k not in ('Type', 'bForceOverwrite')]])
                e.setdefault('restated_by', []).append(M.rel(path))
            elif M.txt(tags.get('bForceOverwrite')) == '1':
                e = entries[key]
                e['el'], e['file'], e['batch'], e['module'], e['rank'] = tags, M.rel(path), batch, module, rank
                e['restate'] = collections.OrderedDict((x, _ser(tags[x])) for x in lost if _has_value(tags.get(x)))
            else:
                e = entries[key]
                if os.path.basename(path).lower().startswith(REHOME_MERGE_FILES) and 'PrereqTech' in tags and 'pre_rehome' not in e:
                    # the installed re-home entry of round 7 (tools\rehome_apply.py): remember the technology before it
                    e['pre_rehome'] = M.txt(e['el'].get('PrereqTech')) or ''
                if os.path.basename(path).lower().startswith(REHOME_MERGE_FILES) and kind == 'BonusInfo':
                    for x in BONUS_TECH_TAGS:
                        if x in tags and x not in e.setdefault('pre_tags', {}):
                            e['pre_tags'][x] = M.txt(e['el'].get(x)) or ''
                for k, v in tags.items():
                    if k != 'Type':
                        e['el'][k] = v
                e.setdefault('merged_by', []).append(M.rel(path))
                e.setdefault('merges', []).append([module, rank, [k for k in tags if k != 'Type']])
                # what the engine really keeps of the loss-prone tags after this merge
                for x in lost:
                    if x in tags:
                        if x == 'FormationType' and M.txt(tags[x]) == 'FORMATION_TYPE_DEFAULT':
                            continue                    # inherits the old value
                        if _has_value(tags[x]):
                            e['restate'][x] = _ser(tags[x])
                        else:
                            e['restate'].pop(x, None)
                    elif x in e['restate']:
                        e.setdefault('lost_live', []).append([x, e['restate'][x], M.rel(path)])
                        e['restate'].pop(x)


def _reduce(e):
    vals = collections.OrderedDict()
    num = {}
    for tag, c in e['el'].items():
        if tag == 'Type':
            continue
        if not len(c):
            v = M.txt(c)
            if tag in NUM_TAGS:
                num[tag] = v
            if v and IDENT.match(v):
                vals.setdefault(tag, []).append(v)
            continue
        stack = [(c, tag)]
        while stack:
            cur, pth = stack.pop()
            for x in reversed(list(cur)):
                xn = M.ln(x)
                if xn is None:
                    continue
                p2 = pth + '/' + xn
                if len(x):
                    stack.append((x, p2))
                else:
                    v = M.txt(x)
                    if v and IDENT.match(v):
                        vals.setdefault(p2, []).append(v)
    out = {'kind': e['kind'], 'type': e['type'], 'src': e['src'], 'batch': e['batch'], 'file': e['file'],
           'tags': [k for k in e['el'] if k != 'Type'], 'vals': vals, 'num': num,
           'module': e.get('module', 'core'), 'rank': e.get('rank', 0)}
    for k in ('merged_by', 'merges', 'lost_live', 'pre_rehome', 'pre_tags'):
        if e.get(k):
            out[k] = e[k]
    if e.get('restate'):
        out['restate'] = e['restate']       # loss-prone tags the entry really has today: tag -> XML lines
    return out


def build():
    live, staged, py = _live_files(), _staged_files(), _python_files()
    entries, patches = collections.OrderedDict(), {}
    _scan(live, False, entries, patches)
    _scan(staged, True, entries, patches)
    red = collections.OrderedDict()
    for key, e in entries.items():
        red['%s|%s' % key] = _reduce(e)
    python = collections.defaultdict(list)
    for p in py:
        try:
            s = io.open(p, encoding='latin-1').read()
        except OSError:
            continue
        for tok in set(re.findall(r'\b(?:BUILDING|UNIT)_[A-Z0-9_]+\b', s)):
            python[tok].append(os.path.relpath(p, PYTHON).replace('\\', '/'))
    # load rank of the Horizons module (a merge entry of the pack cannot reach a Type that a later module defines)
    hz_rank = None
    for e in entries.values():
        if e.get('module') == 'Horizons' and e['src'] == 'live':
            hz_rank = e['rank']
            break
    return {'fingerprint': _fingerprint(live + staged + py), 'version': VERSION, 'entries': red, 'horizons_rank': hz_rank,
            'patches': dict(('%s|%s' % k, v) for k, v in patches.items()), 'python': dict(python)}


def load(use_cache=True, quiet=False):
    data = None
    if use_cache and os.path.exists(CACHE):
        try:
            data = json.load(io.open(CACHE, encoding='utf-8'))
            if data.get('version') != VERSION or data.get('fingerprint') != _fingerprint(_live_files() + _staged_files() + _python_files()):
                data = None
        except Exception:
            data = None
    if data is None:
        if not quiet:
            print('(reading the game\'s XML and Python - a few seconds; cached afterwards)')
        data = build()
        try:
            tmp = CACHE + '.%d.tmp' % os.getpid()
            json.dump(data, io.open(tmp, 'w', encoding='utf-8'))
            os.replace(tmp, CACHE)
        except OSError:
            pass
    m = Model()
    m.entries = collections.OrderedDict()
    for k, e in data['entries'].items():
        kind, t = k.split('|', 1)
        m.entries[(kind, t)] = e
    m.patches = dict((tuple(k.split('|', 1)), v) for k, v in data['patches'].items())
    m.python = data['python']
    m.horizons_rank = data.get('horizons_rank')
    m.names = {}
    p = os.path.join(hz_r7.R7, 'names_existing_r7.tsv')
    if os.path.exists(p):
        with io.open(p, encoding='utf-8') as f:
            next(f, None)
            for line in f:
                parts = line.rstrip('\n').split('\t')
                if len(parts) >= 3 and parts[0] in ('building', 'unit', 'tech', 'bonus', 'project', 'civic'):
                    m.names.setdefault(parts[1], parts[2])
    for t, rec in hz_r7.load_plan()[0].items():
        m.names.setdefault(t, rec['name'])
    return m


# ------------------------------------------------------------------ technologies (frozen numbers only)
class Techs(object):
    """Cost column, position, era and name of every technology: old ones from the unwoven tree, new ones from the plan."""

    def __init__(self):
        self.graph = hz_r7.load_graph()
        self.plan, self.problems = hz_r7.load_plan()
        self.view, self.notes = hz_r7.cost_columns_view()
        if self.view is None:
            self.view = dict((t, {'cc': g['x'], 'pos': float(g['x'])}) for t, g in self.graph.items())
            for t, p in self.plan.items():
                if p['state'] == 'final':
                    self.view[t] = {'cc': p['cost_col'], 'pos': hz_r7.plan_position(p)[0]}

    def known(self, t):
        return t in self.graph or t in self.plan

    def pos(self, t):
        v = self.view.get(t)
        return v['pos'] if v else None

    def cc(self, t):
        v = self.view.get(t)
        return v['cc'] if v else None

    def era(self, t):
        e = self.graph[t]['era'] if t in self.graph else self.plan[t]['era'] if t in self.plan else ''
        e = e[len('C2C_ERA_'):].title() if e else '?'
        return 'Stellar' if e == 'Galactic' else e

    def name(self, t):
        return self.graph[t]['name'] if t in self.graph else self.plan[t]['name'] if t in self.plan else '?'

    def disabled(self, t):
        return t in self.graph and (self.graph[t]['disabled'] or t == 'TECH_DUMMY')

    def label(self, t):
        if not t or t == 'NONE':
            return 'no technology'
        if not self.known(t):
            return '%s (UNKNOWN technology)' % t
        p = self.pos(t)
        return '%s "%s", %s, %s' % (t, self.name(t), self.era(t),
                                    ('column %s' % hz_r7.fmt_pos(p)) if p is not None else 'no column yet (draft plan only)')


if __name__ == '__main__':
    import time
    t0 = time.time()
    m = load(use_cache='--rebuild' not in sys.argv)
    print('%d entries (%d staged), %d staged merge entries for live Types, %d Types named in Python, %.1f s'
          % (len(m.entries), sum(1 for e in m.entries.values() if e['src'] == 'staged'), len(m.patches), len(m.python), time.time() - t0))
