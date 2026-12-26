# -*- coding: utf-8 -*-
"""Round 7 "Tapestry": the tables every round-7 tool reads (validator, build_refs, rehome_check, rehome_apply).

    python tools\\hz_r7.py status          what the plan files hold right now (techs per thread, cost columns, civics)

Sources (all under HorizonsDev\\content\\r7):
  TECH_PLAN_R7.tsv        the final weave plan (authoritative): thread type name era x_new y cost cost_col or and required_by note
  TECH_PLAN_R7_draft.tsv  the draft (thread type name era ...), used ONLY for technologies the final plan does not hold yet
  TECH_RENAMES_R7.tsv     old_type old_name new_type new_name: renames between draft and final plan
  tech_graph.tsv          snapshot of the UNWOVEN live tree (type name era x y cost disabled or and)
  weave\\columns.tsv       the inserted grid columns (after_old_col x_new ...)
  cost_columns.tsv        FROZEN: tech Type -> cost column of the mod's building cost table (tools\\build_cost_columns.py)
  CIVICS_PLAN_R7.tsv      batch option type name era tech idea

Cost column and position
  The mod's building cost table (survey\\house_cost_rule.txt) is indexed by the tech's grid column of the UNWOVEN
  tree.  The weave inserts columns, so after the install the live iGridX values are shifted while the cost table keeps
  the old numbering.  Hence two frozen numbers per technology:
    cost_col  the column of the cost table.  Old techs: their column in tech_graph.tsv.  New techs: the plan's cost_col
              (their own old column, or the old column their inserted column follows).
    pos       where the tech stands in the woven tree, in OLD column units: old techs = their old column; a new tech in
              an existing column = that column; a new tech in the k-th of m columns inserted after old column a =
              a + k/(m+1).  Used only to say "earlier / later" (never for costs); old techs keep their old numbers, so
              every comparison between two old techs is what it was before the weave.
"""
import collections
import csv
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
# HZ_R7_DIR (proofs only, e.g. tools/r7_selftest.py): another folder holding the plan files
R7 = os.environ.get('HZ_R7_DIR') or os.path.join(HZ, 'content', 'r7')
PLAN = os.path.join(R7, 'TECH_PLAN_R7.tsv')
DRAFT = os.path.join(R7, 'TECH_PLAN_R7_draft.tsv')
RENAMES = os.path.join(R7, 'TECH_RENAMES_R7.tsv')
GRAPH = os.path.join(R7, 'tech_graph.tsv')
COLUMNS = os.path.join(R7, 'weave', 'columns.tsv')
COSTCOLS = os.path.join(R7, 'cost_columns.tsv')
CIVICS = os.path.join(R7, 'CIVICS_PLAN_R7.tsv')
BONUS_FACTS = os.path.join(R7, 'ENGINE_FACTS_R7_BONUS.md')
REHOME_ACCEPTED = os.path.join(R7, 'rehome_accepted.tsv')
TECHWEAVE = os.path.join(R7, 'weave', 'techweave.py')
EXPECTED_TECHS = 141

# ------------------------------------------------------------------ batch registry of round 7
THREADS = collections.OrderedDict([
    ('TL', 'the Loom'), ('TH', 'the Hearth'), ('TN', 'the Tally'), ('TC', 'the Chart'), ('TK', 'the Hour'),
    ('TQ', 'the Keel'), ('TM', 'the Remedy'), ('TS', 'the Song'), ('TJ', 'the Scales'), ('TP', 'the Purse'),
    ('TA', 'the Arch'), ('TF', 'the Furrow'), ('TG', 'the Forge'), ('TW', 'the Word'), ('TU', 'the Lamp'),
    ('TB', 'the Naturalist'), ('TE', 'the Engine'), ('TO', 'the Orbit'), ('TD', 'the Deep'),
])
CIVIC_BATCHES = collections.OrderedDict([('TV', 'CIVICOPTION_HZ_JUSTICE'), ('TI', 'CIVICOPTION_HZ_FOREIGN')])
BONUS_BATCHES = ('TR',)
WEAVE_BATCH = 'TX'
GUIDE_BATCH = 'TY'
# what each round-7 batch is, for messages and for "is this file allowed here"
BATCHES = collections.OrderedDict()
for _b, _n in THREADS.items():
    BATCHES[_b] = ('thread', _n)
for _b in CIVIC_BATCHES:
    BATCHES[_b] = ('civics', 'civics' + (' + Justice' if _b == 'TV' else ' + Foreign Policy'))
BATCHES['TR'] = ('bonus', 'map resources')
BATCHES['TX'] = ('weave', 'generated tech XML, core patch, Python, re-home entries')
BATCHES['TY'] = ('guide', 'events and guide pages')
# the story batches (ROUND7_GUIDE "Stories"): three stories for each thread, 57 triggers
STORY_BATCHES = collections.OrderedDict([
    ('ZA', ('TL', 'TH', 'TN', 'TC', 'TK', 'TQ', 'TM')),
    ('ZB', ('TS', 'TJ', 'TP', 'TA', 'TF', 'TG')),
    ('ZC', ('TW', 'TU', 'TB', 'TE', 'TO', 'TD')),
])
for _b, _t in STORY_BATCHES.items():
    BATCHES[_b] = ('stories', 'stories of threads ' + ' '.join(_t))
STORY_HOOK = 'hzTapestryStoryTurn'      # PythonCanDo of every story trigger (batch TX's apply_core_patch_tx.py adds it)
STORIES_PER_THREAD = 3
# eras by number (the story Types carry it: EVENTTRIGGER_HZ_<B>_E<nn>_<NAME>) and the gateway technology of each era
ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE',
        'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION', 'C2C_ERA_NANOTECH', 'C2C_ERA_TRANSHUMAN',
        'C2C_ERA_GALACTIC']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE', 'TECH_INFORMATION_LIFESTYLE',
            'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE', 'TECH_GALACTIC_LIFESTYLE']

PLAN_ERA = {'STELLAR': 'GALACTIC'}


def era_type(s):
    """Plan era ('ANCIENT', 'Stellar', 'C2C_ERA_ANCIENT') -> the EraInfo Type."""
    s = (s or '').strip().upper()
    if s.startswith('C2C_ERA_'):
        s = s[len('C2C_ERA_'):]
    return 'C2C_ERA_' + PLAN_ERA.get(s, s)


def read_tsv(path):
    """Rows of a tab-separated file with a header line, values stripped; blank lines and '#' lines skipped."""
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        lines = [l for l in f.read().splitlines() if l.strip() and not l.lstrip().startswith('#')]
    if not lines:
        return [], []
    head = [h.strip() for h in lines[0].split('\t')]
    rows = []
    for n, l in enumerate(lines[1:], 2):
        parts = l.split('\t')
        d = collections.OrderedDict()
        for i, h in enumerate(head):
            d[h] = parts[i].strip() if i < len(parts) else ''
        d['_n'] = n
        d['_extra'] = len(parts) > len(head) and any(p.strip() for p in parts[len(head):])
        rows.append(d)
    return head, rows


def split_types(s):
    return [t for t in (s or '').replace(';', ' ').replace(',', ' ').split() if t]


# ------------------------------------------------------------------ the unwoven tree
_cache = {}


def load_graph():
    """type -> {'x','y','era' (EraInfo Type),'name','disabled','cost'} of the unwoven live tree."""
    if 'graph' not in _cache:
        g = collections.OrderedDict()
        head, rows = read_tsv(GRAPH)
        for r in rows:
            g[r['type']] = {'x': int(r['x']), 'y': int(r['y']), 'era': era_type(r['era']), 'name': r['name'],
                            'disabled': r['disabled'].strip() != '0', 'cost': int(r['cost']) if r['cost'] else None,
                            'or': split_types(r.get('or')), 'and': split_types(r.get('and'))}
        _cache['graph'] = g
    return _cache['graph']


def load_renames():
    """old_type -> (new_type, new_name)."""
    if 'renames' not in _cache:
        d = collections.OrderedDict()
        if os.path.exists(RENAMES):
            head, rows = read_tsv(RENAMES)
            for r in rows:
                d[r['old_type']] = (r['new_type'], r['new_name'])
        _cache['renames'] = d
    return _cache['renames']


def load_plan():
    """(techs, problems).  techs: type -> dict(thread, type, name, era (EraInfo Type), state 'final' | 'draft', and for
    final rows x_new, y, cost, cost_col, ors, ands, required_by).  A technology the final plan does not hold yet comes
    from the draft with the renames applied (state 'draft': Type, name, era and thread only)."""
    if 'plan' in _cache:
        return _cache['plan']
    techs = collections.OrderedDict()
    problems = []
    renames = load_renames()
    if os.path.exists(PLAN):
        try:
            head, rows = read_tsv(PLAN)
        except Exception as e:      # the plan is written by another tool: never crash on a half-written file
            rows = []
            problems.append('TECH_PLAN_R7.tsv cannot be read: %s' % e)
        for r in rows:
            t = r.get('type', '')
            try:
                rec = {'thread': r['thread'], 'type': t, 'name': r['name'], 'era': era_type(r['era']), 'state': 'final',
                       'x_new': int(r['x_new']), 'y': int(r['y']), 'cost': int(r['cost']), 'cost_col': int(r['cost_col']),
                       'ors': split_types(r.get('or')), 'ands': split_types(r.get('and')),
                       'required_by': (r.get('required_by') or '').split(), 'note': r.get('note', '')}
            except (KeyError, ValueError) as e:
                problems.append('TECH_PLAN_R7.tsv line %s (%s): unreadable row (%s)' % (r.get('_n'), t, e))
                continue
            if t in techs:
                problems.append('TECH_PLAN_R7.tsv line %s: %s listed twice' % (r['_n'], t))
                continue
            if t in renames and renames[t][0] != t:
                problems.append('TECH_PLAN_R7.tsv line %s: %s was renamed to %s (TECH_RENAMES_R7.tsv) but the plan still '
                                'carries the old Type' % (r['_n'], t, renames[t][0]))
            if rec['thread'] not in THREADS:
                problems.append('TECH_PLAN_R7.tsv line %s: %s has unknown thread %r' % (r['_n'], t, rec['thread']))
            techs[t] = rec
    n_final = len(techs)
    # once the final plan is complete it alone counts: a Type that only the draft knows is then unknown
    if n_final < EXPECTED_TECHS and os.path.exists(DRAFT):
        head, rows = read_tsv(DRAFT)
        for r in rows:
            t, nm = r['type'], r['name']
            if t in renames:
                if t in techs:
                    continue        # the final plan still carries the old Type (reported above): do not add its new name too
                t, nm = renames[t]
            if t in techs:
                continue
            techs[t] = {'thread': r['thread'], 'type': t, 'name': nm, 'era': era_type(r['era']), 'state': 'draft'}
    _cache['plan'] = (techs, problems)
    _cache['plan_final_n'] = n_final
    return _cache['plan']


def plan_is_final():
    """True when the final plan holds every technology (141 rows, or every draft Type)."""
    techs, problems = load_plan()
    return all(t['state'] == 'final' for t in techs.values()) or _cache.get('plan_final_n', 0) >= EXPECTED_TECHS


def thread_techs(batch):
    techs, problems = load_plan()
    return [t for t in techs.values() if t['thread'] == batch]


# ------------------------------------------------------------------ cost columns
def inserted_columns():
    """[(after_old_col, x_new)] of weave\\columns.tsv, sorted."""
    out = []
    if os.path.exists(COLUMNS):
        try:
            head, rows = read_tsv(COLUMNS)
            for r in rows:
                out.append((int(r['after_old_col']), int(r['x_new'])))
        except Exception:
            return []
    return sorted(out)


def plan_position(rec, ins=None):
    """pos of a final-plan technology (see the module text); (pos, note)."""
    ins = inserted_columns() if ins is None else ins
    cc, x = rec['cost_col'], rec['x_new']
    by_x = {}
    cnt = collections.Counter(a for a, xn in ins)
    seen = collections.Counter()
    for a, xn in ins:
        seen[a] += 1
        by_x[xn] = (a, seen[a], cnt[a])
    if x in by_x:
        a, k, m = by_x[x]
        if a != cc:
            return cc + 0.5, 'inserted column after old column %d, but cost_col is %d' % (a, cc)
        return a + float(k) / (m + 1), ''
    shift = sum(1 for a, xn in ins if a < cc)
    if cc + shift == x:
        return float(cc), ''
    # not explained by columns.tsv (it may lag behind the plan): the tech is right of its cost column
    return (cc + 0.5 if x > cc + shift else float(cc)), 'x_new %d is not explained by weave\\columns.tsv (old column %d would be %d)' % (x, cc, cc + shift)


def compute_cost_columns():
    """Rows (type, cost_col, pos, source, note) from the unwoven tree and the final plan; problems."""
    rows, problems = [], []
    for t, g in load_graph().items():
        rows.append({'type': t, 'cost_col': g['x'], 'pos': float(g['x']), 'source': 'graph', 'note': ''})
    techs, plan_problems = load_plan()
    problems += plan_problems
    ins = inserted_columns()
    for t, rec in techs.items():
        if rec['state'] != 'final':
            continue
        pos, note = plan_position(rec, ins)
        if note:
            problems.append('%s: %s' % (t, note))
        rows.append({'type': t, 'cost_col': rec['cost_col'], 'pos': pos, 'source': 'plan', 'note': note})
    return rows, problems


def fmt_pos(p):
    return ('%d' % p) if float(p) == int(p) else ('%.3f' % p).rstrip('0')


def load_cost_columns(path=None):
    """type -> {'cc': int, 'pos': float, 'source': str} from the frozen file, or None when it does not exist."""
    path = path or COSTCOLS
    if not os.path.exists(path):
        return None
    out = collections.OrderedDict()
    head, rows = read_tsv(path)
    for r in rows:
        out[r['type']] = {'cc': int(r['cost_col']), 'pos': float(r['pos']) if r.get('pos') else float(r['cost_col']),
                          'source': r.get('source', '')}
    return out


def cost_columns_view():
    """The frozen table completed with the final plan: (table or None, notes).  A technology of the final plan that the
    file lacks, or holds with another cost column, is taken from the plan (the file is then stale for the new techs:
    run tools\\build_cost_columns.py); old techs come from the file only."""
    fc = load_cost_columns()
    if fc is None:
        return None, []
    notes = []
    techs, problems = load_plan()
    ins = inserted_columns()
    stale = []
    for t, rec in techs.items():
        if rec['state'] != 'final':
            continue
        pos, note = plan_position(rec, ins)
        cur = fc.get(t)
        if cur is None or cur['cc'] != rec['cost_col'] or abs(cur['pos'] - pos) > 1e-6:
            stale.append(t)
            fc[t] = {'cc': rec['cost_col'], 'pos': pos, 'source': 'plan (not in the file yet)'}
    gone = [t for t, v in fc.items() if v['source'] == 'plan' and (t not in techs or techs[t]['state'] != 'final')]
    if stale or gone:
        notes.append('content\\r7\\cost_columns.tsv is behind TECH_PLAN_R7.tsv (%d technologies new or changed%s): the '
                     'plan\'s cost_col is used; refresh with python tools\\build_cost_columns.py'
                     % (len(stale), (', %d no longer in the plan' % len(gone)) if gone else ''))
    return fc, notes


# ------------------------------------------------------------------ civics plan
def load_civics_plan():
    """type -> dict(batch, option, type, name, era, tech, idea)."""
    if 'civics' not in _cache:
        d = collections.OrderedDict()
        if os.path.exists(CIVICS):
            head, rows = read_tsv(CIVICS)
            for r in rows:
                d[r['type']] = {'batch': r['batch'], 'option': r['option'], 'type': r['type'], 'name': r['name'],
                                'era': r.get('era', ''), 'tech': r.get('tech', ''), 'idea': r.get('idea', '')}
        _cache['civics'] = d
    return _cache['civics']


# ------------------------------------------------------------------ status
def status():
    techs, problems = load_plan()
    final = [t for t in techs.values() if t['state'] == 'final']
    print('tech plan: %d technologies known (%d in TECH_PLAN_R7.tsv, %d only in the draft); final: %s'
          % (len(techs), len(final), len(techs) - len(final), 'YES' if plan_is_final() else 'NO'))
    for b, name in THREADS.items():
        tt = thread_techs(b)
        print('  %s %-15s %2d techs, %2d final%s' % (b, name, len(tt), sum(1 for t in tt if t['state'] == 'final'),
                                                    '' if all(t['state'] == 'final' for t in tt) else '   <- incomplete'))
    for p in problems:
        print('  PROBLEM ' + p)
    fc = load_cost_columns()
    if fc is None:
        print('cost_columns.tsv: missing')
    else:
        view, notes = cost_columns_view()
        print('cost_columns.tsv: %d rows (%d old techs, %d new)' % (len(fc), sum(1 for v in fc.values() if v['source'] == 'graph'),
                                                                     sum(1 for v in fc.values() if v['source'] == 'plan')))
        for n in notes:
            print('  NOTE ' + n)
    civ = load_civics_plan()
    by = collections.Counter((c['batch'], c['option']) for c in civ.values())
    print('civics plan: %d civics (%s)' % (len(civ), ', '.join('%s %d' % (b, sum(n for (bb, o), n in by.items() if bb == b)) for b in CIVIC_BATCHES)))
    print('bonus rules (ENGINE_FACTS_R7_BONUS.md): %s' % ('present' if os.path.exists(BONUS_FACTS) else 'not written yet'))
    print('weave tool: %s; weave_emit.py: %s' % ('present' if os.path.exists(TECHWEAVE) else 'missing',
                                                 'present' if os.path.exists(os.path.join(os.path.dirname(TECHWEAVE), 'weave_emit.py')) else 'not written yet'))
    plan_name_collisions()
    return 0


def plan_name_collisions():
    """Planned display names (technologies, civics) that are already a name in the game (tools\\hz_names.json: every
    short English text of the installed game, the pack's rounds 1-6 included)."""
    import json
    import re
    p = os.path.join(HERE, 'hz_names.json')
    if not os.path.exists(p):
        print('planned names: tools\\hz_names.json is missing - not compared')
        return

    def norm(s):
        s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
        s = re.sub(r'^(the|le|la) ', '', s)
        return re.sub(r'[^a-z0-9]+', ' ', s).strip()
    names = json.load(io.open(p, encoding='utf-8'))
    techs, problems = load_plan()
    planned = [(t, rec['name'], 'technology') for t, rec in techs.items()] + \
              [(t, c['name'], 'civic') for t, c in load_civics_plan().items()]
    seen = {}
    hits = []
    for t, name, what in planned:
        n = norm(name)
        own = 'TXT_KEY_' + t
        others = [k for k in names.get(n, []) if k != own]
        if others:
            hits.append('%s %s "%s" = %s' % (what, t, name, ', '.join(others[:4])))
        if n in seen:
            hits.append('%s %s "%s" = planned %s' % (what, t, name, seen[n]))
        seen.setdefault(n, t)
    print('planned names (%d technologies, %d civics) against every name of the installed game: %d taken'
          % (len(techs), len(load_civics_plan()), len(hits)))
    for h in hits:
        print('  TAKEN ' + h)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'status':
        sys.exit(status())
    print(__doc__)
