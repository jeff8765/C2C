#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""techweave.py - round 7 tech weave tool (Horizons pack, Caveman2Cosmos), EXTENDED for rounds 8, 11 and 12.

ROUND 12 COPY (content\\r12\\weave, 2026-12-01, agent r12-kt): generation r12 = the INSTALLED round-11 tree (rounds 7 + 8
+ 11, frozen against r11_frozen\\TECH_PLAN_R11.tsv in every field but x_new) + the Earthworks thread KT (round 12) in
content\\r12\\TECH_PLAN_R12.tsv.  New: the AMENDMENT (a round-12 row may append itself to the `and` list of an installed
pack tech right of the cut-off; rule 'frozen' accepts exactly those differences), the cut-off column 26
(DECISIONS_R12 6), round 12's 3-column arrow limit (weave_conf.MAX_ARROW_R12), no round-12 column (R12_NEW_COLUMNS), and
AND icons of the installed tree that a round-12 row makes implied are reported as side effects, not violations
(INSTALLED_ICONS_SIDE_EFFECT).  content\\r12\\weave\\WEAVE_R12.md lists every change.  Text of round 11's copy follows.

ROUND 11 COPY (content\\r11\\weave, 2026-11-28): rounds 7 + 8 + 11 in one plan (content\\r11\\TECH_PLAN_R11.tsv).  Rounds
7 and 8 are FROZEN against r8_frozen\\TECH_PLAN_R8.tsv (and round 7 still against r7_frozen\\TECH_PLAN_R7.tsv), every
field but x_new; their inserted columns keep their slot and cost (Columns: one cost LAYER per round in a gap); the
cut-off of DECISIONS_R11 3 is rule 'cutoff' of check (weave_conf.CUTOFF_COL = 24); round 11's columns stand at era ends
(rule 'column').  content\\r11\\WEAVE_SETUP_R11.md lists every change.  Text of round 8's copy follows.

ROUND 8 COPY (content\\r8\\weave): one weave holds round 7 + round 8.  All paths come from weave_conf.py (profile r8 by
default; HZ_WEAVE_PROFILE=r7 reproduces round 7 byte for byte, see regress_r7.py); round 7's rows are FROZEN against
r7_frozen\\TECH_PLAN_R7.tsv (all fields but x_new; rule 'frozen' of check); CHANGES_R8.md lists every change.  Where the
text below says <r7>\\TECH_PLAN_R7.tsv read the plan of weave_conf.py, <r7>\\tech_graph.tsv read inputs\\tech_graph.tsv.

Weaves the 141 new round-7 technologies into the main tech tree.

Driven by two files:
  <r7>\\TECH_PLAN_R7.tsv     one row per new tech (final plan)
  <r7>\\weave\\columns.tsv    the inserted grid columns (after which OLD column)
and by the snapshot of the live graph, <r7>\\tech_graph.tsv.

Subcommands
  check     every rule of the weave; exit code 1 on any violation
  layout    writes grid_after.tsv, changes_existing.tsv, rewrites the derived fields of columns.tsv
  render    PNG pictures (after / before, per era part, overview strips) into weave\\pics
  report    writes weave\TECH_WEAVE_REPORT.md (numbers, changes, deviations, questions)
  survey    helper: free cells and crossing-free rows of hypothetical inserted columns
  build     AUTHORING ONLY: regenerates TECH_PLAN_R7.tsv + columns.tsv from weave_src.py
  emit      (step 5) writes into weave\\out: Horizons_TX_CIV4TechInfos.xml (the 141 new techs),
            apply_core_patch_techs.py + core_patch_techs.json (the changes to existing techs),
            Horizons_TX_placeholder_CIV4GameText.xml, emit_summary.json.  --cost-factor=F: the cost lever
            (COST_FACTOR in weave_emit.py)
  verify    (step 5) applies the emitted patch to a COPY of the core tech file, re-reads core + module with
            an independent parser, runs every rule of check and test T0 on that graph, proves revert ==
            original bytes; exit code 1 on any failed check; log in weave\\verify_last.txt

Python 3.11, Pillow for `render`.  Nothing here touches <mod>\\Assets (emit and verify read the live core
tech file and the staging folders; verify works on a scratch copy under weave\\_verify).
"""
from __future__ import print_function
import collections
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import weave_conf as conf               # round 8: every path / constant that differs from round 7 (CHANGES_R8.md)
R7 = conf.FROZEN                        # round 7's plan inputs (copies, never edited)
MOD = conf.MOD
GRAPH = conf.GRAPH
PLAN = conf.PLAN
DRAFT = conf.R7_DRAFT
COLUMNS = conf.COLUMNS
GRID_AFTER = conf.GRID_AFTER
CHANGES = conf.CHANGES
PICS = conf.PICS
if not os.path.isdir(conf.WORK):
    os.makedirs(conf.WORK)

ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC',
        'INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'GALACTIC', 'COSMIC', 'TRANSCENDENT', 'FUTURE']
# the plan calls the era of C2C_ERA_GALACTIC "STELLAR" (its display name since the Sol endgame redesign)
PLAN_ERA = {'STELLAR': 'GALACTIC'}
ERA_LABEL = {'GALACTIC': 'STELLAR'}
GATEWAY = {
    'ANCIENT': 'TECH_SEDENTARY_LIFESTYLE',
    'CLASSICAL': 'TECH_CLASSICAL_LIFESTYLE',
    'MEDIEVAL': 'TECH_MEDIEVAL_LIFESTYLE',
    'RENAISSANCE': 'TECH_RENAISSANCE_LIFESTYLE',
    'INDUSTRIAL': 'TECH_INDUSTRIAL_LIFESTYLE',
    'ATOMIC': 'TECH_ATOMIC_LIFESTYLE',
    'INFORMATION': 'TECH_INFORMATION_LIFESTYLE',
    'NANOTECH': 'TECH_NANOTECH_LIFESTYLE',
    'TRANSHUMAN': 'TECH_TRANSHUMAN_LIFESTYLE',
    'GALACTIC': 'TECH_GALACTIC_LIFESTYLE',
}
GATEWAY_TYPES = set(GATEWAY.values())
CAPSTONE = 'TECH_KARDASHEV_ASCENSION'
ROWS = list(range(1, 20, 2))            # the ten rows of the tech screen
MAX_AND = 4                             # icons that fit a cell comfortably
MAX_NEW_AND = 3
MAX_ARROW = 3                           # columns an arrow into a new tech may span
MAX_ARROW_R8 = 8                        # round 8 only (coordinator, 2026-11-15): a true source beats a short arrow
MIN_PER_NEW_COLUMN = 3
PLAN_FIELDS = ['thread', 'type', 'name', 'era', 'x_new', 'y', 'cost', 'cost_col', 'or', 'and', 'required_by', 'note']
COLUMN_FIELDS = ['after_old_col', 'x_new', 'era', 'n_techs', 'cost', 'cost_col', 'note']
if conf.ROUND_COLUMN:
    # round 8: the round each row belongs to, LAST so that the first twelve columns keep round 7's layout
    PLAN_FIELDS = PLAN_FIELDS + ['round', 'leaf']     # leaf: 1 = a religion founding tech nothing requires
    COLUMN_FIELDS = COLUMN_FIELDS + ['round']


# ----------------------------------------------------------------------------------------------
# model
# ----------------------------------------------------------------------------------------------
class Tech(object):
    __slots__ = ('type', 'name', 'era', 'x', 'y', 'cost', 'disabled', 'ors', 'ands', 'new', 'x_old')

    def __init__(self, type_, name, era, x, y, cost, disabled, ors, ands, new=False, x_old=None):
        self.type = type_
        self.name = name
        self.era = era
        self.x = x
        self.y = y
        self.cost = cost
        self.disabled = disabled
        self.ors = list(ors)
        self.ands = list(ands)
        self.new = new
        self.x_old = x_old

    def copy(self):
        return Tech(self.type, self.name, self.era, self.x, self.y, self.cost, self.disabled,
                    self.ors, self.ands, self.new, self.x_old)

    def prereqs(self):
        return self.ors + self.ands


class NewTech(object):
    """One row of the plan file."""
    __slots__ = ('thread', 'type', 'name', 'era', 'gera', 'x', 'y', 'cost', 'cost_col', 'ors', 'ands', 'req', 'note',
                 'round', 'leaf')


def read_tsv(path):
    with open(path, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_tsv(path, fields, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(fields)
        for r in rows:
            w.writerow([r.get(k, '') if isinstance(r, dict) else r[i] for i, k in enumerate(fields)])


def split_types(s):
    return [t for t in (s or '').replace(';', ' ').replace(',', ' ').split() if t]


def load_graph(path=GRAPH):
    g = collections.OrderedDict()
    for r in read_tsv(path):
        cost = int(r['cost']) if r['cost'].strip() else None
        g[r['type']] = Tech(r['type'], r['name'], r['era'], int(r['x']), int(r['y']), cost,
                            r['disabled'].strip() != '0', split_types(r['or']), split_types(r['and']),
                            new=False, x_old=int(r['x']))
    return g


def parse_req(s):
    """required_by field: 'TECH_S:a=TECH_P TECH_T:b=TECH_Q TECH_U:c TECH_HZ_V:n'."""
    out = []
    for tok in (s or '').split():
        if ':' not in tok:
            raise ValueError('required_by entry without form: %r' % tok)
        typ, form = tok.split(':', 1)
        p = None
        if '=' in form:
            form, p = form.split('=', 1)
        out.append((typ, form, p))
    return out


def format_req(req):
    return ' '.join('%s:%s%s' % (s, f, ('=' + p) if p else '') for s, f, p in req)


def load_plan(path=PLAN):
    plan = []
    for r in read_tsv(path):
        n = NewTech()
        n.thread = r['thread'].strip()
        n.type = r['type'].strip()
        n.name = r['name'].strip()
        n.era = r['era'].strip()
        n.gera = PLAN_ERA.get(n.era, n.era)
        n.x = int(r['x_new'])
        n.y = int(r['y'])
        n.cost = int(r['cost'])
        n.cost_col = int(r['cost_col'])
        n.ors = split_types(r['or'])
        n.ands = split_types(r['and'])
        n.req = parse_req(r['required_by'])
        n.note = r.get('note', '')
        n.round = int(r.get('round') or 7)      # a plan without the round column is round 7's
        n.leaf = (r.get('leaf') or '').strip() == '1'
        plan.append(n)
    return plan


def load_columns(path=COLUMNS):
    """Returns the sorted list of OLD column numbers after which a column is inserted (with repeats).
    load_columns.frozen: dict old column -> [number of round-7 columns, number of round-8 columns] inserted after it
    (one entry per conf.FROZEN_ROUNDS; their slots and costs are frozen; round 11's columns stand right of them)."""
    load_columns.frozen = {}
    if not os.path.exists(path):
        return [], {}
    cols, notes = [], {}
    for r in read_tsv(path):
        a = int(r['after_old_col'])
        cols.append(a)
        notes.setdefault(a, []).append(r.get('note', ''))
        rnd = int(r.get('round') or 7)
        if rnd in conf.FROZEN_ROUNDS:
            load_columns.frozen.setdefault(a, [0] * len(conf.FROZEN_ROUNDS))[conf.FROZEN_ROUNDS.index(rnd)] += 1
    return sorted(cols), notes


load_columns.frozen = {}


def frozen_layers(column_rows):
    """dict old column -> [round-7 count, round-8 count] of rows of a columns.tsv (dicts with after_old_col, round)."""
    out = {}
    for r in column_rows:
        rnd = int(r.get('round') or 7)
        if rnd in conf.FROZEN_ROUNDS:
            out.setdefault(int(r['after_old_col']), [0] * len(conf.FROZEN_ROUNDS))[conf.FROZEN_ROUNDS.index(rnd)] += 1
    return out


def r8_columns(before):
    """The installed (round-8) layout: Columns of r8_frozen\\columns_R8.tsv."""
    rows = read_tsv(conf.R8_COLUMNS_FROZEN)
    return Columns(before, [int(r['after_old_col']) for r in rows], frozen_layers(rows))


def frozen_rows(path=None):
    """Round 7 as installed (r7_frozen\\TECH_PLAN_R7.tsv), or with path = conf.R8_PLAN_FROZEN rounds 7 + 8 as
    installed: type -> row dict.  The extended weave must keep every field of these rows except x_new
    (conf.FROZEN_MAY_CHANGE)."""
    return collections.OrderedDict((r['type'], r) for r in read_tsv(path or conf.R7_PLAN_FROZEN))


# ----------------------------------------------------------------------------------------------
# column arithmetic
# ----------------------------------------------------------------------------------------------
class Columns(object):
    """Maps old grid columns to new ones for a list of inserted columns.

    Only ENABLED techs move.  The disabled techs (all of the Stellar era or later, hidden by the tech
    screen) keep their iGridX: their XML entries stay byte-identical (coordinator's decision of
    2026-11-14, ENGINE_FACTS_R7_TECH (b)); a hidden tech takes no cell, so it may share one."""

    def __init__(self, before, inserted, frozen=None):
        self.inserted = sorted(inserted)
        # round 8: old column -> number of round-7 columns after it.  They are the FIRST k of their gap and keep the
        # cost round 7 gave them; round-8 columns of the same gap stand right of them (see cost_of)
        # round 11: old column -> [round-7 count, round-8 count] (one LAYER per frozen round, left to right); a plain
        # int (round 8's form) is one layer.  Round 11's columns stand right of all of them.
        self.layers = {}
        for a, v in (frozen or {}).items():
            v = [v] if isinstance(v, int) else list(v)
            if sum(v):
                self.layers[a] = v
        self.frozen = collections.Counter(dict((a, sum(v)) for a, v in self.layers.items()))
        self.max_old = max(t.x for t in before.values())
        self.max_old_enabled = max(t.x for t in before.values() if not t.disabled)
        # era and cost of every old column
        self.old_era, self.old_cost = {}, {}
        en = collections.defaultdict(list)
        al = collections.defaultdict(list)
        for t in before.values():
            if t.x <= 0:
                continue
            al[t.x].append(t)
            if not t.disabled:
                en[t.x].append(t)
        self.errors = []
        for x in sorted(al):
            src = en[x] or al[x]
            eras = set(t.era for t in src)
            costs = set(t.cost for t in src)
            if len(eras) != 1:
                self.errors.append('old column %d holds techs of several eras: %s' % (x, sorted(eras)))
            if len(costs) != 1:
                self.errors.append('old column %d holds several costs: %s' % (x, sorted(costs)))
            self.old_era[x] = sorted(eras, key=ERAS.index)[0]
            self.old_cost[x] = sorted(costs)[0]
        # new x of each inserted column: list of (after_old, k, m, x_new)
        self.ins = []
        cnt = collections.Counter(self.inserted)
        for a in sorted(cnt):
            base = self.new_x(a)
            for k in range(1, cnt[a] + 1):
                self.ins.append((a, k, cnt[a], base + k))
        self.ins_by_x = dict((x, (a, k, m)) for a, k, m, x in self.ins)
        # columns of the enabled tree (its empty column 136 included)
        self.old_by_new = dict((self.new_x(x), x) for x in range(1, self.max_old_enabled + 1))
        for x in range(1, self.max_old_enabled + 1):
            if x not in self.old_era:           # an old column without any tech: take its left neighbour's era
                self.old_era[x] = self.old_era.get(x - 1)
                self.old_cost[x] = self.old_cost.get(x - 1)

    def new_x(self, old_x):
        """New column of an old column of the ENABLED tree."""
        if old_x <= 0:
            return old_x
        return old_x + sum(1 for a in self.inserted if a < old_x)

    def new_x_of(self, tech):
        """New iGridX of an existing tech: disabled techs stay where they are."""
        return tech.x if tech.disabled else self.new_x(tech.x)

    def max_new(self):
        """Last column of the enabled tree after the weave."""
        return self.new_x(self.max_old_enabled)

    def max_any(self):
        """Largest iGridX of any tech after the weave (the disabled techs keep theirs)."""
        return max(self.max_new(), self.max_old)

    def is_inserted(self, x_new):
        return x_new in self.ins_by_x

    def era_of(self, x_new):
        if x_new in self.ins_by_x:
            return self.old_era[self.ins_by_x[x_new][0]]
        return self.old_era.get(self.old_by_new.get(x_new))

    def cost_of(self, x_new):
        """(cost, cost_col) of a column of the new layout."""
        if x_new in self.ins_by_x:
            a, k, m = self.ins_by_x[x_new]
            left = self.old_cost[a]
            right = self.old_cost[a + 1]
            # layers, left to right: the frozen rounds' columns of this gap, then the current round's (the rest).  Each
            # layer's f columns share the stretch from the previous layer's last column (or the left side) to the right
            # side evenly (geometric).  With one frozen layer this is exactly round 8's rule, with none round 7's.
            layers = list(self.layers.get(a, []))
            rest = m - sum(layers)
            if rest < 0:                # fewer columns than the frozen counts: clamp (as round 8's min(f, m) did)
                keep, layers = m, []
                for f in self.layers.get(a, []):
                    layers.append(min(f, keep))
                    keep -= layers[-1]
                rest = 0
            lo, start = left, 0
            for f in layers + [rest]:
                if f == 0:
                    continue
                if k <= start + f:
                    return int(round(lo * (float(right) / lo) ** (float(k - start) / (f + 1)))), a
                lo = int(round(lo * (float(right) / lo) ** (float(f) / (f + 1))))
                start += f
            return None, a
        old = self.old_by_new.get(x_new)
        if old is None:
            return None, None
        return self.old_cost[old], old

    def round_of(self, a, k):
        """Round of the k-th inserted column after old column a: a frozen round by its layer, else the current."""
        start = 0
        for i, f in enumerate(self.layers.get(a, [])):
            if k <= start + f:
                return conf.FROZEN_ROUNDS[i]
            start += f
        return conf.CURRENT_ROUND

    def label(self, x_new):
        """Old-column style name of a new column: '24' or '24+' / '24+2'."""
        if x_new in self.ins_by_x:
            a, k, m = self.ins_by_x[x_new]
            return '%d+%s' % (a, '' if m == 1 else str(k))
        return str(self.old_by_new.get(x_new, '?'))


# ----------------------------------------------------------------------------------------------
# graph helpers (work on any dict type -> Tech)
# ----------------------------------------------------------------------------------------------
def topo_order(g):
    """Returns (order, cycle_members). Order lists prerequisites before dependents."""
    indeg = dict((t, 0) for t in g)
    dependents = collections.defaultdict(list)
    for t, tech in g.items():
        for p in set(tech.prereqs()):
            if p in g:
                indeg[t] += 1
                dependents[p].append(t)
    queue = collections.deque(t for t in g if indeg[t] == 0)
    order = []
    while queue:
        t = queue.popleft()
        order.append(t)
        for d in dependents[t]:
            indeg[d] -= 1
            if indeg[d] == 0:
                queue.append(d)
    cyc = [t for t in g if indeg[t] > 0]
    return order, cyc


def necessary_sets(g, index):
    """nec[t] = bitset of the techs that MUST be known before t can be researched
    (all AND prerequisites, plus what every OR alternative has in common)."""
    order, cyc = topo_order(g)
    nec = {}
    for t in order:
        tech = g[t]
        s = 0
        for a in tech.ands:
            if a in g:
                s |= (1 << index[a]) | nec[a]
        inter = None
        for o in tech.ors:
            if o in g:
                v = (1 << index[o]) | nec[o]
                inter = v if inter is None else (inter & v)
        if inter is not None:
            s |= inter
        nec[t] = s
    return nec


def union_closure(g, index):
    """clo[t] = bitset of every tech reachable backwards over OR and AND edges."""
    order, cyc = topo_order(g)
    clo = {}
    for t in order:
        s = 0
        for p in g[t].prereqs():
            if p in g:
                s |= (1 << index[p]) | clo[p]
        clo[t] = s
    return clo


def researchable(g):
    """The set of enabled techs that can actually be researched from an empty start."""
    have = set()
    pending = [t for t, tech in g.items() if not tech.disabled]
    changed = True
    while changed:
        changed = False
        rest = []
        for t in pending:
            tech = g[t]
            if all(a in have for a in tech.ands) and (not tech.ors or any(o in have for o in tech.ors)):
                have.add(t)
                changed = True
            else:
                rest.append(t)
        pending = rest
    return have


def dependents_of(g):
    d = collections.defaultdict(list)
    for t, tech in g.items():
        if tech.disabled:
            continue
        for p in tech.ors:
            d[p].append((t, 'or'))
        for p in tech.ands:
            d[p].append((t, 'and'))
    return d


# ----------------------------------------------------------------------------------------------
# the weave: before + plan + columns -> after
# ----------------------------------------------------------------------------------------------
def expected_after(before, plan, cols):
    """Applies the plan to the snapshot. Returns (after, errors)."""
    errors = []
    after = collections.OrderedDict()
    for t, tech in before.items():
        c = tech.copy()
        c.x = cols.new_x_of(tech)
        after[t] = c
    names = dict((tech.name.lower(), t) for t, tech in before.items())
    for n in plan:
        if n.type in after:
            errors.append('%s: type already exists' % n.type)
            continue
        if n.name.lower() in names:
            errors.append('%s: display name "%s" is already used by %s' % (n.type, n.name, names[n.name.lower()]))
        names[n.name.lower()] = n.type
        after[n.type] = Tech(n.type, n.name, n.gera, n.x, n.y, n.cost, False, n.ors, n.ands, new=True, x_old=None)
    for n in plan:
        for s, form, p in n.req:
            if s not in after:
                errors.append('%s: required_by names unknown tech %s' % (n.type, s))
                continue
            st = after[s]
            if form == 'n':
                if not st.new:
                    errors.append('%s: form n used for existing tech %s' % (n.type, s))
                elif n.type not in st.prereqs():
                    errors.append('%s: required_by %s:n but %s does not list it as a prerequisite' % (n.type, s, s))
                continue
            if st.new:
                errors.append('%s: form %s used for NEW tech %s (use n)' % (n.type, form, s))
                continue
            if form == 'a':
                if p is None:
                    p = n.ors[0] if len(n.ors) == 1 else None
                if p is None or p not in st.ors:
                    errors.append('%s: %s:a - %s is not an OR prerequisite of %s (now %s)' % (n.type, s, p, s, st.ors))
                    continue
                st.ors[st.ors.index(p)] = n.type
            elif form == 'b':
                if p is None or p not in st.ands:
                    errors.append('%s: %s:b - %s is not an AND prerequisite of %s (now %s)' % (n.type, s, p, s, st.ands))
                    continue
                st.ands[st.ands.index(p)] = n.type
            elif form == 'c':
                if n.type in st.ands:
                    errors.append('%s: %s:c - already in the AND list' % (n.type, s))
                    continue
                st.ands.append(n.type)
            else:
                errors.append('%s: unknown form %r for %s' % (n.type, form, s))
    # every new-tech prerequisite that is itself new must be declared on the other side as form n
    declared = set((n.type, s) for n in plan for s, form, p in n.req if form == 'n')
    # round 8: a round-7 row is frozen (its required_by included), so a round-8 tech that requires a round-7 tech is
    # declared on the round-8 side only - its OR / AND list
    # round 11: the same for a round-11 tech that requires a round-7 or round-8 tech (both frozen)
    rnd = dict((n.type, getattr(n, 'round', 7)) for n in plan)
    for n in plan:
        for p in n.ors + n.ands:
            if rnd.get(p) in conf.FROZEN_ROUNDS and rnd.get(n.type, 7) > rnd.get(p):
                continue
            if p in after and after[p].new and (p, n.type) not in declared:
                errors.append('%s requires new tech %s, but %s does not list %s:n in required_by' % (n.type, p, p, n.type))
    return after, errors


def new_closure(after, t):
    """Prerequisites of new tech t reached directly or through other NEW techs only."""
    seen, out, stack = set(), set(), [t]
    while stack:
        cur = stack.pop()
        for p in after[cur].prereqs():
            if p not in after:
                continue
            out.add(p)
            if after[p].new and p not in seen:
                seen.add(p)
                stack.append(p)
    return out


def diff_existing(before, after):
    """For every existing tech whose prerequisite lists differ: the pairing into forms a / b / c.
    Returns (changes, problems); changes[type] = list of (form, P or None, N)."""
    changes = collections.OrderedDict()
    problems = []
    via_existing = diff_existing.via_existing = []
    idx = dict((t, i) for i, t in enumerate(after))
    order, cyc = topo_order(after)
    nec = necessary_sets(after, idx) if not cyc else None
    for t, b in before.items():
        a = after.get(t)
        if a is None:
            problems.append('%s: missing after the weave' % t)
            continue
        if b.ors == a.ors and b.ands == a.ands:
            continue
        ch = []
        for kind, form, bl, al in (('OR', 'a', b.ors, a.ors), ('AND', 'b', b.ands, a.ands)):
            removed = [p for p in bl if p not in al]
            added = [p for p in al if p not in bl]
            for n in added:
                if n not in after or not after[n].new:
                    problems.append('%s: %s list gained the EXISTING tech %s' % (t, kind, n))
            added = [n for n in added if n in after and after[n].new]
            used = set()
            for p in removed:
                cand = [n for n in added if n not in used and p in new_closure(after, n)]
                if not cand:
                    # also accepted: the new tech needs P through an existing tech (necessary set)
                    cand = [n for n in added if n not in used and nec is not None and (nec[n] >> idx[p]) & 1]
                    if cand:
                        via_existing.append((t, p, cand[0]))
                if not cand:
                    problems.append('%s: %s prerequisite %s was removed and no new tech in that list requires it'
                                    % (t, kind, p))
                    continue
                used.add(cand[0])
                ch.append((form, p, cand[0]))
            for n in added:
                if n in used:
                    continue
                if kind == 'OR':
                    problems.append('%s: OR list gained %s without replacing an entry (a new alternative makes '
                                    'the tech easier)' % (t, n))
                else:
                    ch.append(('c', None, n))
            if len(al) != len(set(al)):
                problems.append('%s: duplicate entries in the %s list' % (t, kind))
        changes[t] = ch
    return changes, problems


# ----------------------------------------------------------------------------------------------
# geometry: a port of the arithmetic of CvTechChooser.interfaceScreen / refresh
# ----------------------------------------------------------------------------------------------
CELL_BORDER_W = 20
CELL_BORDER_H = 0
CELL_GAP = CELL_BORDER_W * 2 + 32
ARROW_SIZE = 8
SCREEN_PANEL_TOP_BAR_H = 42
SCREEN_PANEL_BOTTOM_BAR_H = 80


class Geo(object):
    """Pixel geometry of the tech chooser for a screen resolution (game pixels).
    Python 2 integer division of the original is written as // here."""

    def __init__(self, xRes=1920, yRes=1080, min_grid_x=1):
        self.xRes, self.yRes = xRes, yRes
        self.wCell = 128 + xRes // 6
        self.xCellDist = CELL_GAP + self.wCell
        if yRes > 1000:
            self.sIcon0 = 64
        elif yRes > 800:
            self.sIcon0 = 56
        else:
            self.sIcon0 = 48
        self.hCell = self.sIcon0 + 8
        self.sIcon1 = self.sIcon0 // 2
        self.minX = min_grid_x * self.xCellDist
        dy = yRes - SCREEN_PANEL_TOP_BAR_H - SCREEN_PANEL_BOTTOM_BAR_H
        self.panelH = dy
        yEmptySpace = (dy - 10 * self.hCell) // 10
        if yEmptySpace < 0:
            yEmptySpace = 0
        self.yCellDist = yEmptySpace + self.hCell
        self.yEmptySpace = yEmptySpace // 2
        self.yBoxSpacing = self.yCellDist // 2
        self.yArrow0 = self.hCell // 2
        self.yArrow1 = self.hCell * 3 // 8
        self.yArrow2 = self.hCell // 4
        self.yArrow3 = self.hCell * 5 // 8
        self.yArrow4 = self.hCell * 3 // 4

    def cell(self, x, y):
        """Rectangle (x, y, w, h) of the tech button at grid (x, y)."""
        iX = x * self.xCellDist - self.minX
        iY = self.yEmptySpace + ((y - 1) * self.yCellDist) // 2
        return (iX, iY, self.wCell + CELL_BORDER_W * 2, self.hCell + CELL_BORDER_H * 2)

    def arrow(self, x1, y1, x0, y0):
        """Rectangles of the arrow from the OR prerequisite at grid (x1, y1) to the tech at (x0, y0).
        Returns a list of (kind, x, y, w, h), kind in 'h', 'v', 'head' - the same widgets, in the
        same places, as refresh() adds."""
        A = ARROW_SIZE
        iX = x1 * self.xCellDist + self.wCell + CELL_BORDER_W * 2 - self.minX
        iY = self.yEmptySpace + ((y1 - 1) * self.yCellDist) // 2 + 4
        xDiff = x0 - x1
        yDiff = y0 - y1
        xOff = xDiff * CELL_GAP + (xDiff - 1) * self.wCell - CELL_BORDER_W * 2
        out = []

        def add_arrow_head(x, y):
            out.append(('head', x, y, A, A))

        def add_line_h(x, y, ln):
            out.append(('h', x, y, ln, A))

        def add_line_v(x, y, ln):
            out.append(('v', x, y, A, ln))

        if not yDiff:
            add_line_h(iX, iY + self.yArrow0, xOff)
            add_arrow_head(iX + xOff, iY + self.yArrow0)
        elif yDiff < 0:
            if yDiff < -3 and xDiff == 1:
                dy = yDiff * self.yBoxSpacing + self.hCell // 2
                yArrow = iY + self.yArrow2
                add_line_h(iX, yArrow, xOff // 3 + 4)
                add_line_v(iX + xOff // 3, yArrow + 4 + dy, -dy)
                add_line_h(iX + 4 + xOff // 3, yArrow + dy, xOff * 2 // 3)
                add_arrow_head(iX + xOff, yArrow + dy)
            else:
                dy = yDiff * self.yBoxSpacing + self.hCell // 4
                yArrow = iY + self.yArrow1
                add_line_h(iX, yArrow, xOff // 2 + 4)
                add_line_v(iX + xOff // 2, yArrow + 4 + dy, -dy)
                add_line_h(iX + 4 + xOff // 2, yArrow + dy, xOff // 2)
                add_arrow_head(iX + xOff, yArrow + dy)
        else:
            if yDiff > 3 and xDiff == 1:
                dy = yDiff * self.yBoxSpacing - self.hCell // 2
                yArrow = iY + self.yArrow4
                add_line_h(iX, yArrow, xOff // 3 + 4)
                add_line_v(iX + xOff // 3, yArrow + 4, dy)
                add_line_h(iX + 4 + xOff // 3, yArrow + dy, xOff * 2 // 3)
                add_arrow_head(iX + xOff, yArrow + dy)
            else:
                dy = yDiff * self.yBoxSpacing - self.hCell // 4
                yArrow = iY + self.yArrow3
                add_line_h(iX, yArrow, xOff // 2 + 4)
                add_line_v(iX + xOff // 2, yArrow + 4, dy)
                add_line_h(iX + 4 + xOff // 2, yArrow + dy, xOff // 2)
                add_arrow_head(iX + xOff, yArrow + dy)
        return out


def rects_overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def visible(tech):
    """Cells the tech screen shows: x >= 1 and not a disabled tech of the Stellar era or later
    (CvTechChooser.isHiddenTech)."""
    if tech.x < 1:
        return False
    if tech.disabled and ERAS.index(tech.era) >= ERAS.index('GALACTIC'):
        return False
    return True


class Picture(object):
    """Cells and arrows of a graph in game pixels, with the crossing analysis."""

    def __init__(self, g, geo=None):
        self.g = g
        self.geo = geo or Geo()
        self.cells = {}                 # (x, y) -> type
        for t, tech in g.items():
            if visible(tech):
                self.cells[(tech.x, tech.y)] = t
        self.arrows = []                # (src, dst)
        for t, tech in g.items():
            if not visible(tech):
                continue
            for o in tech.ors:
                if o in g and visible(g[o]):
                    self.arrows.append((o, t))
        self.by_col = collections.defaultdict(list)
        for (x, y), t in self.cells.items():
            self.by_col[x].append((y, t))
        self._cross = None

    def arrow_cells(self, x1, y1, x0, y0, skip=()):
        """Grid cells (occupied or not) the arrow passes through, other than its two ends."""
        geo = self.geo
        rects = [r[1:] for r in geo.arrow(x1, y1, x0, y0)]
        out = []
        for x in range(min(x1, x0), max(x1, x0) + 1):
            for y in ROWS:
                if (x, y) in ((x1, y1), (x0, y0)) or (x, y) in skip:
                    continue
                c = geo.cell(x, y)
                if any(rects_overlap(r, c) for r in rects):
                    out.append((x, y))
        return out

    def crossings(self):
        """List of (src, dst, crossed_type): arrows that pass through an occupied cell."""
        if self._cross is None:
            res = []
            for s, d in self.arrows:
                a, b = self.g[s], self.g[d]
                for xy in self.arrow_cells(a.x, a.y, b.x, b.y):
                    if xy in self.cells:
                        res.append((s, d, self.cells[xy]))
            self._cross = res
        return self._cross

    def tangles(self):
        """Pairs of arrows with different sources AND different targets whose vertical runs lie
        on the same line and overlap (the eye cannot tell which goes where)."""
        vs = []
        for s, d in self.arrows:
            a, b = self.g[s], self.g[d]
            for kind, x, y, w, h in self.geo.arrow(a.x, a.y, b.x, b.y):
                if kind == 'v':
                    vs.append((x, y, y + h, s, d))
        vs.sort()
        out = []
        for i in range(len(vs)):
            x1, a1, b1, s1, d1 = vs[i]
            j = i + 1
            while j < len(vs) and vs[j][0] == x1:
                x2, a2, b2, s2, d2 = vs[j]
                if s1 != s2 and d1 != d2 and min(b1, b2) - max(a1, a2) > ARROW_SIZE:
                    out.append(((s1, d1), (s2, d2)))
                j += 1
        return out

    def cells_hit_by_arrows(self):
        """Dict (x, y) -> list of (src, dst) for EVERY grid cell some arrow passes through."""
        hit = collections.defaultdict(list)
        for s, d in self.arrows:
            a, b = self.g[s], self.g[d]
            for xy in self.arrow_cells(a.x, a.y, b.x, b.y):
                hit[xy].append((s, d))
        return hit


# ----------------------------------------------------------------------------------------------
# check
# ----------------------------------------------------------------------------------------------
class Report(object):
    def __init__(self):
        self.violations = []
        self.infos = []
        self.sections = []

    def bad(self, rule, msg):
        self.violations.append('[%s] %s' % (rule, msg))

    def info(self, msg):
        self.infos.append(msg)


def era_ranges(g):
    """era -> (min x, max x) over enabled techs."""
    r = {}
    for tech in g.values():
        if tech.disabled or tech.x < 1:
            continue
        lo, hi = r.get(tech.era, (10 ** 9, 0))
        r[tech.era] = (min(lo, tech.x), max(hi, tech.x))
    return r


def scaled_cost(cost, factor):
    """iCost of a NEW tech under the cost lever (weave_emit.COST_FACTOR): the plan cost times the factor,
    rounded half up, never below 1."""
    return max(1, int(math.floor(cost * factor + 0.5)))


def amended(mine_and, frozen_and, cur_types):
    """Round 12: is the `and` list mine_and the frozen list frozen_and with only round-12 Types appended?
    -> (ok, appended types)."""
    a, b = split_types(mine_and), split_types(frozen_and)
    if a[:len(b)] != b:
        return False, []
    extra = a[len(b):]
    return all(t in cur_types for t in extra), extra


def frozen_violations(plan):
    """Round 8: the round-7 rows of the plan against round 7 as installed (r7_frozen\\TECH_PLAN_R7.tsv).  Every field
    but x_new must be identical - Types (saves remap techs by Type), prerequisites, required_by, cost, cost_col, row."""
    # round 11: TWO freezes - round 7's rows against r7_frozen\TECH_PLAN_R7.tsv (in force since round 8), and the rows
    # of rounds 7 AND 8 against r8_frozen\TECH_PLAN_R8.tsv (all fourteen fields but x_new, `round` and `leaf` included)
    # round 12: the second freeze is r11_frozen\TECH_PLAN_R11.tsv (rounds 7 + 8 + 11 as installed, conf.PREV_PLAN_FROZEN);
    # the `and` field may differ by appended round-12 Types only (an AMENDMENT; frozen_violations.amendments lists them)
    out = []
    frozen_violations.amendments = []
    for ref in (conf.R7_PLAN_FROZEN, conf.PREV_PLAN_FROZEN):
        if not os.path.exists(ref):
            return ['the freeze reference %s is missing' % ref]
    fr7 = frozen_rows(conf.R7_PLAN_FROZEN)
    fr8 = frozen_rows(conf.PREV_PLAN_FROZEN)
    cur_types = set(n.type for n in plan if getattr(n, 'round', 7) == conf.CURRENT_ROUND)
    may_amend = getattr(conf, 'FROZEN_MAY_AMEND', ())
    seen7, seen8 = set(), set()
    for n in plan:
        rnd = getattr(n, 'round', 7)
        if rnd not in conf.ROUNDS:
            out.append('%s: round %s is not one of %s' % (n.type, rnd, conf.ROUNDS))
        if n.type in fr7 and rnd != 7:
            out.append('%s is a round-7 Type but its row says round %s' % (n.type, rnd))
        elif n.type in fr8 and str(rnd) != fr8[n.type].get('round'):
            out.append('%s is a round-%s Type but its row says round %s' % (n.type, fr8[n.type].get('round'), rnd))
        if rnd not in conf.FROZEN_ROUNDS:
            if n.type not in fr8:
                continue
        mine = {'thread': n.thread, 'type': n.type, 'name': n.name, 'era': n.era, 'x_new': str(n.x), 'y': str(n.y),
                'cost': str(n.cost), 'cost_col': str(n.cost_col), 'or': ' '.join(n.ors), 'and': ' '.join(n.ands),
                'required_by': format_req(n.req), 'note': n.note, 'round': str(rnd),
                'leaf': '1' if getattr(n, 'leaf', False) else ''}
        if rnd == 7:
            r = fr7.get(n.type)
            if r is None:
                out.append('%s is marked round 7 but round 7 has no such Type' % n.type)
            else:
                seen7.add(n.type)
                for k in PLAN_FIELDS[:12]:
                    if k in conf.FROZEN_MAY_CHANGE or mine[k] == r.get(k, ''):
                        continue
                    # generation r14: round 12's INSTALLED amendments of round-7 rows count as amendments too
                    if k in may_amend and amended(mine[k], r.get(k, ''), cur_types | set(
                            m.type for m in plan if getattr(m, 'round', 7) in getattr(conf, 'R7_AMEND_ROUNDS', ())))[0]:
                        continue
                    out.append('%s (round 7, frozen): %s is %r, round 7 has %r' % (n.type, k, mine[k], r.get(k, '')))
        r = fr8.get(n.type)
        if r is None:
            out.append('%s is marked round %s but rounds 7 + 8 + 11 have no such Type' % (n.type, rnd))
            continue
        seen8.add(n.type)
        for k in PLAN_FIELDS:
            if k in conf.FROZEN_MAY_CHANGE or mine.get(k, '') == r.get(k, ''):
                continue
            if k in may_amend:
                ok, extra = amended(mine.get(k, ''), r.get(k, ''), cur_types)
                if ok:
                    frozen_violations.amendments.append((n.type, extra))
                    continue
            out.append('%s (round %s, frozen): %s is %r, r11_frozen has %r' % (n.type, r.get('round'), k, mine.get(k, ''),
                                                                             r.get(k, '')))
    for t in fr7:
        if t not in seen7:
            out.append('the round-7 Type %s is missing from the plan' % t)
    for t, r in fr8.items():
        if t not in seen8 and r.get('round') != '7':
            out.append('the round-%s Type %s is missing from the plan' % (r.get('round'), t))
    return out


frozen_violations.amendments = []


def frozen_plan(plan):
    """The plan with every frozen row's `and` list as installed (amendments taken out) and without the current round's
    rows: the INSTALLED pack rows, as NewTech copies."""
    fr = frozen_rows(conf.PREV_PLAN_FROZEN)
    out = []
    for n in plan:
        if getattr(n, 'round', 7) not in conf.FROZEN_ROUNDS:
            continue
        m = NewTech()
        for k in NewTech.__slots__:
            setattr(m, k, getattr(n, k, None))
        if n.type in fr:
            m.ands = split_types(fr[n.type]['and'])
        out.append(m)
    return out


def installed_graph(before, plan, cols):
    """The tech graph as INSTALLED (rounds 7 + 8 + 11 without round-12 rows and amendments) on the layout `cols`."""
    key = (id(before), id(plan), id(cols))
    if installed_graph.cache.get('key') != key:
        g, errs = expected_after(before, frozen_plan(plan), cols)
        installed_graph.cache = {'key': key, 'g': g}
    return installed_graph.cache['g']


installed_graph.cache = {}


def installed_x(before):
    """type -> iGridX in the INSTALLED (round-8) layout, for every enabled core tech and every round-7 / round-8 tech."""
    key = id(before)
    if installed_x.cache.get('key') != key:
        cols8 = r8_columns(before)
        live = {}
        for t, b in before.items():
            if not b.disabled and b.x > 0:
                live[t] = cols8.new_x_of(b)
        for t, r in frozen_rows(conf.R8_PLAN_FROZEN).items():
            live[t] = int(r['x_new'])
        installed_x.cache = {'key': key, 'live': live}
    return installed_x.cache['live']


installed_x.cache = {}


def cutoff_violations(before, after, plan, cols):
    """Round 11 (DECISIONS_R11 3, "nothing before the current save"; conf.CUTOFF_COL = 24).  -> [(kind, message)].
    Round 12: the same rules with conf.CUTOFF_COL = 26 (DECISIONS_R12 6); rule 4 accepts an AMENDMENT (form n naming an
    installed pack tech whose `and` list carries the round-12 Type) right of the cut-off; rule 5 refuses every round-12
    column while conf.R12_NEW_COLUMNS is False; rule 3 compares with the INSTALLED lists (amendments taken out).
      cutoff  1. no round-11 tech in a column <= CUTOFF_COL
              2. live columns 1..CUTOFF_COL keep their numbers and their techs: every tech that stands in such a
                 column in the INSTALLED layout (r8_frozen) stands there now, and nothing else does (so no column is
                 inserted at or before it)
              3. no tech in a column <= CUTOFF_COL gains or changes a prerequisite: its OR / AND lists equal the ones
                 the plan without its round-11 rows gives
      frozen  4. a round-11 row's required_by never takes a round-7 / round-8 tech out of a list (form a / b) and
                 never names one as dependent (their rows are frozen)
      column  5. a round-11 inserted column stands only right of the LAST old column of an era
                 (conf.R11_COLUMNS_AT_ERA_ENDS), never at or before the cut-off"""
    out = []
    cut = conf.CUTOFF_COL
    cur = [n for n in plan if getattr(n, 'round', 7) == conf.CURRENT_ROUND]
    prev = frozen_plan(plan)
    prev_types = set(n.type for n in prev)
    for n in cur:
        if n.x <= cut:
            out.append(('cutoff', '%s (round %d) stands in column %d - nothing of round %d at column %d or earlier'
                        % (n.type, conf.CURRENT_ROUND, n.x, conf.CURRENT_ROUND, cut)))
    # 2. the installed layout of columns 1..cut
    fr8 = frozen_rows(conf.R8_PLAN_FROZEN)
    live = installed_x(before)
    for t, a in after.items():
        if a.disabled or a.x <= 0:
            continue
        x8 = live.get(t)
        if x8 is not None and (x8 <= cut or a.x <= cut) and a.x != x8:
            out.append(('cutoff', '%s stood in live column %d and now stands in column %d - live columns 1-%d keep '
                        'their numbers' % (t, x8, a.x, cut)))
    for a, k, m, x in cols.ins:
        if cols.round_of(a, k) == conf.CURRENT_ROUND:
            if x <= cut:
                out.append(('cutoff', 'round-%d column %s stands at x=%d - no column at or before live column %d'
                            % (conf.CURRENT_ROUND, cols.label(x), x, cut)))
            if not getattr(conf, 'R12_NEW_COLUMNS', True):
                out.append(('column', 'round-%d column %s (after old column %d): round %d inserts no column'
                            % (conf.CURRENT_ROUND, cols.label(x), a, conf.CURRENT_ROUND)))
            elif conf.R11_COLUMNS_AT_ERA_ENDS and a + 1 in cols.old_era and cols.old_era.get(a) == cols.old_era.get(a + 1):
                out.append(('column', 'round-%d column %s (after old column %d) is inside the %s era - round %d inserts '
                            'columns only at era ends' % (conf.CURRENT_ROUND, cols.label(x), a,
                                                          ERA_LABEL.get(cols.old_era.get(a), cols.old_era.get(a)),
                                                          conf.CURRENT_ROUND)))
    # 3. prerequisites of the techs at column <= cut
    if cur:
        base, errs = expected_after(before, prev, cols)
        for t, b in base.items():
            if t not in after or b.disabled or b.x > cut:
                continue
            a = after[t]
            if a.ors != b.ors or a.ands != b.ands:
                gained = [p for p in a.ors + a.ands if p not in b.ors + b.ands]
                out.append(('cutoff', '%s (column %d <= %d) changes its prerequisites: OR %s AND %s, without round %d '
                            'OR %s AND %s%s' % (t, b.x, cut, a.ors, a.ands, conf.CURRENT_ROUND, b.ors, b.ands,
                                                ('; gains %s' % gained) if gained else '')))
    # 4. required_by of round-11 rows (round 12: an amendment is a form n entry naming an installed pack tech right of the
    #    cut-off whose `and` list in the plan carries the round-12 Type)
    plan_by = dict((m.type, m) for m in plan)
    for n in cur:
        for s, form, p in n.req:
            if s in prev_types and form == 'n':
                if n.type not in plan_by[s].ands:
                    out.append(('frozen', '%s: required_by names %s (form n) but its `and` list does not carry it'
                                % (n.type, s)))
                elif s in after and after[s].x <= cut:
                    out.append(('cutoff', '%s: the amendment of %s stands in column %d <= %d' % (n.type, s, after[s].x, cut)))
                continue
            if s in prev_types:
                out.append(('frozen', '%s: required_by names the round-%s tech %s - earlier rounds\' rows are frozen; '
                            'name a core dependent' % (n.type, fr8[s]['round'] if s in fr8 else '?', s)))
            if p and p in prev_types and form in ('a', 'b'):
                out.append(('frozen', '%s: form %s would take the earlier round\'s tech %s out of %s'
                            % (n.type, form, p, s)))
    return out


def check_all(before, after, plan, cols, rep=None, quiet_geometry=False, cost_factor=1.0):
    """Checks an `after` graph (however it was produced) against the snapshot, the plan and the
    inserted columns. Returns a Report.  cost_factor: the cost lever the graph's NEW techs were written
    with (their iCost must be scaled_cost(plan cost, factor); the column rules then use the plan cost)."""
    rep = rep or Report()
    bad, info = rep.bad, rep.info
    for e in cols.errors:
        bad('columns', e)
    plan_by_type = collections.OrderedDict((n.type, n) for n in plan)
    if len(plan_by_type) != len(plan):
        dup = [t for t, c in collections.Counter(n.type for n in plan).items() if c > 1]
        bad('plan', 'duplicate types in the plan: %s' % dup)
    for msg in frozen_violations(plan):
        bad('frozen', msg)
    amends = list(getattr(frozen_violations, 'amendments', []))
    info('amendments (installed pack techs whose AND list gains a round-%d tech): %d' % (conf.CURRENT_ROUND, len(amends)))
    for t_, extra in amends:
        info('     %s += %s' % (t_, ' '.join(extra)))
    for kind, msg in cutoff_violations(before, after, plan, cols):
        bad(kind, msg)

    # ---- R0 names resolve --------------------------------------------------------------------
    for t, tech in after.items():
        for p in tech.prereqs():
            if p not in after:
                bad('resolve', '%s lists unknown prerequisite %s' % (t, p))
    for n in plan:
        if n.type not in after:
            bad('resolve', 'planned tech %s is missing from the resulting graph' % n.type)
        if n.gera not in ERAS:
            bad('resolve', '%s: unknown era %s' % (n.type, n.era))
        for s, form, p in n.req:
            if s not in after:
                bad('resolve', '%s: required_by names unknown tech %s' % (n.type, s))
            if p and p not in after:
                bad('resolve', '%s: required_by %s replaces unknown tech %s' % (n.type, s, p))
    for t, tech in after.items():
        if tech.new and t not in plan_by_type:
            bad('plan', 'graph holds new tech %s that is not in the plan' % t)
    names = collections.defaultdict(list)
    for t, tech in after.items():
        names[tech.name.strip().lower()].append(t)
    for nm, ts in names.items():
        if len(ts) > 1:
            bad('names', 'display name "%s" used by %s' % (nm, ts))

    # ---- R1 existing techs untouched except x shift and declared prerequisite changes ----------
    for t, b in before.items():
        a = after.get(t)
        if a is None:
            bad('existing', '%s disappeared' % t)
            continue
        if a.y != b.y:
            bad('existing', '%s: iGridY changed %d -> %d' % (t, b.y, a.y))
        if a.x != cols.new_x_of(b):
            bad('existing', '%s: iGridX is %d, expected %d (old %d%s)'
                % (t, a.x, cols.new_x_of(b), b.x, ', disabled techs do not move' if b.disabled else ''))
        if a.cost != b.cost or a.era != b.era or a.disabled != b.disabled or a.name != b.name:
            bad('existing', '%s: cost / era / disabled / name changed' % t)
        if b.disabled and (a.ors != b.ors or a.ands != b.ands):
            bad('existing', '%s: prerequisite lists of a DISABLED tech changed' % t)
        if t in GATEWAY_TYPES and (a.ors != b.ors or a.ands != b.ands):
            bad('gateway', '%s: the prerequisite lists of an era gateway changed' % t)
    # relative column order of existing techs
    olds = sorted((b.x, t) for t, b in before.items() if b.x > 0 and not b.disabled)
    for (x1, t1), (x2, t2) in zip(olds, olds[1:]):
        if t1 in after and t2 in after:
            if (x1 < x2) != (after[t1].x < after[t2].x) or (x1 == x2) != (after[t1].x == after[t2].x):
                bad('existing', 'relative column order of %s and %s changed' % (t1, t2))

    # ---- R2 cells -------------------------------------------------------------------------------
    # unique among the techs the tree shows; a hidden (disabled, Stellar or later) tech takes no cell
    cells = collections.defaultdict(list)
    for t, a in after.items():
        if visible(a):
            cells[(a.x, a.y)].append(t)
    for xy, ts in sorted(cells.items()):
        if len(ts) > 1:
            bad('cell', 'cell %s is shared by %s' % (xy, ts))
    vis_b = set((b.x, b.y) for b in before.values() if visible(b))
    hid_b = sum(1 for b in before.values() if b.x > 0 and not visible(b) and (b.x, b.y) in vis_b)
    hid_a = sum(1 for a in after.values() if a.x > 0 and not visible(a) and (a.x, a.y) in cells)
    info('hidden (disabled) techs that share a cell with a visible tech: %d in the live tree, %d after the weave '
         '(they keep their iGridX; a hidden tech takes no cell)' % (hid_b, hid_a))
    info('largest iGridX of any tech: %d in the live tree, %d after the weave (enabled tree: %d -> %d)'
         % (cols.max_old, cols.max_any(), cols.max_old_enabled, cols.max_new()))
    for n in plan:
        if n.y not in ROWS:
            bad('cell', '%s: row %d is not one of the ten rows (odd 1..19)' % (n.type, n.y))

    # ---- R3 columns: prerequisites left, dependents right ----------------------------------------
    for t, a in after.items():
        if a.disabled:
            continue
        for p in a.prereqs():
            if p in after and after[p].x >= a.x:
                bad('order', '%s (x=%d) requires %s (x=%d), which is not in a column to its left' % (t, a.x, p, after[p].x))
        for p in a.prereqs():
            if p in after and after[p].disabled:
                bad('order', '%s requires the DISABLED tech %s' % (t, p))

    # ---- R4 acyclic, reachable ----------------------------------------------------------------
    order, cyc = topo_order(after)
    if cyc:
        bad('cycle', 'cycle among %d techs, e.g. %s' % (len(cyc), cyc[:8]))
    can = researchable(after)
    can_before = researchable(before)
    for t, a in after.items():
        if not a.disabled and t not in can:
            if t in before and t not in can_before:
                info('baseline: %s cannot be researched in the live tree either' % t)
            else:
                bad('reach', '%s can never be researched' % t)

    # ---- R5 forms of the changes to existing techs -------------------------------------------------
    changes, problems = diff_existing(before, after)
    for p in problems:
        bad('form', p)
    for s_, p_, n_ in getattr(diff_existing, 'via_existing', []):
        info('replacement through an existing tech: in %s, %s is replaced by %s, which needs %s through existing techs'
             % (s_, p_, n_, p_))
    declared = {}
    for n in plan:
        for s, form, p in n.req:
            if form in ('a', 'b', 'c'):
                if form == 'a' and p is None and len(n.ors) == 1:
                    p = n.ors[0]
                declared[(s, n.type)] = (form, p)
    found = {}
    for s, ch in changes.items():
        for form, p, n in ch:
            found[(s, n)] = (form, p)
    for k, v in declared.items():
        if k not in found:
            bad('form', 'plan says %s is required by %s as form %s%s, the graph does not show it'
                % (k[1], k[0], v[0], ('=' + v[1]) if v[1] else ''))
        elif found[k] != v:
            bad('form', '%s required by %s: plan says %s, the graph shows %s' % (k[1], k[0], v, found[k]))
    for k, v in found.items():
        if k not in declared:
            bad('form', 'graph shows %s required by %s (form %s) but the plan does not declare it' % (k[1], k[0], v[0]))

    # ---- R6 never easier --------------------------------------------------------------------------
    if not cyc:
        idx = dict((t, i) for i, t in enumerate(after))
        nb = necessary_sets(before, idx)
        na = necessary_sets(after, idx)
        ub = union_closure(before, idx)
        ua = union_closure(after, idx)
        inv = dict((i, t) for t, i in idx.items())

        def names_of(bits):
            return [inv[i] for i in range(len(idx)) if (bits >> i) & 1]
        for t in before:
            if before[t].disabled:
                continue
            lost = nb[t] & ~na[t]
            if lost:
                bad('easier', '%s no longer needs %s' % (t, names_of(lost)[:6]))
            lost = ub[t] & ~ua[t]
            if lost:
                bad('easier', '%s: transitive prerequisite set lost %s' % (t, names_of(lost)[:6]))

        # ---- R7 gateway closure, capstone necessity, chains end in existing techs -----------------
        deps = dependents_of(after)
        cap_nec = na.get(CAPSTONE, 0)
        n_cap = 0
        for n in plan:
            if n.type not in after:
                continue
            gw = GATEWAY.get(n.gera)
            if gw and not (na[n.type] >> idx[gw]) & 1:
                bad('gateway', '%s (%s): the era gateway %s is not among its necessary prerequisites' % (n.type, n.era, gw))
            # a later era's gateway must not be needed
            for e2, gw2 in GATEWAY.items():
                if ERAS.index(e2) > ERAS.index(n.gera) and (na[n.type] >> idx[gw2]) & 1:
                    bad('gateway', '%s (%s) needs the gateway of the LATER era %s' % (n.type, n.era, e2))
            if getattr(n, 'leaf', False):
                # round 8: a religion founding tech is a LEAF like the 29 live ones - nothing may require it, and it is
                # not on the mandatory path to the capstone (coordinator's decision of 2026-11-14)
                if deps.get(n.type):
                    bad('leaf', '%s is a leaf but %s require(s) it' % (n.type, [d for d, k in deps[n.type]]))
                if (cap_nec >> idx[n.type]) & 1:
                    bad('leaf', '%s is a leaf but mandatory for %s' % (n.type, CAPSTONE))
                continue
            if not deps.get(n.type):
                bad('required', '%s is required by no tech' % n.type)
            # chain must reach an existing tech
            seen, stack, ok = set(), [n.type], False
            while stack and not ok:
                cur = stack.pop()
                for d, kind in deps.get(cur, []):
                    if not after[d].new:
                        ok = True
                        break
                    if d not in seen:
                        seen.add(d)
                        stack.append(d)
            if not ok:
                bad('required', '%s: no chain of dependents ends in an existing tech' % n.type)
            if CAPSTONE in idx and (cap_nec >> idx[n.type]) & 1:
                n_cap += 1
            else:
                bad('required', '%s is not on the mandatory path to %s (it can be skipped)' % (n.type, CAPSTONE))
        for t in before:
            if not before[t].disabled and (na[CAPSTONE] >> idx[t]) & 1 and not (nb[CAPSTONE] >> idx[t]) & 1:
                bad('optional', '%s was optional (not needed for %s) and becomes mandatory' % (t, CAPSTONE))
        # ---- redundant icons ----------------------------------------------------------------------
        def implied_by(g, nec, t, p):
            tech = g[t]
            for q in tech.prereqs():
                if q == p or q not in g:
                    continue
                if q in tech.ors and len(tech.ors) > 1:
                    continue
                if (nec[q] >> idx[p]) & 1:
                    return q
            return None
        red_before = sum(1 for t, b in before.items() if not b.disabled for p in b.ands if implied_by(before, nb, t, p))
        red_side, red_new = [], []
        inst = installed_graph(before, plan, cols) if getattr(conf, 'INSTALLED_ICONS_SIDE_EFFECT', False) else {}
        ni = necessary_sets(inst, idx) if inst else {}
        red_inst, red_inst_old = [], []
        for t, a in after.items():
            if a.disabled:
                continue
            for p in a.ands:
                q = implied_by(after, na, t, p)
                if not q:
                    continue
                if t in inst and p in inst[t].ands:
                    # round 12: an icon of the INSTALLED tree (a core list as patched by rounds 7-11, or a frozen pack row)
                    # that a round-12 row makes implied: a side effect, the icon stays (implied already when installed:
                    # counted only)
                    if implied_by(inst, ni, t, p):
                        red_inst_old.append((t, p, q))
                    else:
                        red_inst.append((t, p, q))
                    continue
                if a.new:
                    red_new.append((t, p, q))
                    bad('redundant', '%s: its AND prerequisite %s is already implied by its prerequisite %s (an icon '
                        'means an extra requirement)' % (t, p, q))
                elif p in before[t].ands:
                    if not implied_by(before, nb, t, p):
                        red_side.append((t, p, q))
                else:
                    form = 'b' if any(x not in a.ands for x in before[t].ands) else 'c'
                    if form == 'c':
                        bad('redundant', '%s: the added AND %s is already implied by its prerequisite %s' % (t, p, q))
                    else:
                        info('replacement icon that is also implied: %s AND %s (through %s)' % (t, p, q))
        info('AND icons implied by another prerequisite of the same tech: %d in the live tree; after the weave %d '
             'existing icons become implied as a side effect (they stay); the new techs carry %d AND icons, '
             '%d of them implied' % (red_before, len(red_side), sum(len(n.ands) for n in plan), len(red_new)))
        rep.redundant_new = red_new
        rep.redundant_side = red_side
        rep.redundant_installed = red_inst
        if inst:
            info('AND icons of the INSTALLED tree that the round-%d rows make implied (side effects; they stay): %d '
                 '(and %d icons that were implied already as installed)' % (conf.CURRENT_ROUND, len(red_inst), len(red_inst_old)))
            for t_, p_, q_ in red_inst:
                info('     %s: icon %s now implied by %s' % (t_, p_, q_))
        nb_cap = sum(1 for t in before if not before[t].disabled and (nb[CAPSTONE] >> idx[t]) & 1)
        na_cap = sum(1 for t in after if not after[t].disabled and (na[CAPSTONE] >> idx[t]) & 1)
        info('mandatory for %s: %d of %d enabled techs before, %d of %d after; new techs on the mandatory path: %d of %d'
             % (CAPSTONE, nb_cap, sum(1 for t in before.values() if not t.disabled),
                na_cap, sum(1 for t in after.values() if not t.disabled), n_cap, len(plan)))

    # ---- how many new techs open at once in a game that owns every old tech -----------------------
    if not cyc:
        open_now = [n.type for n in plan if n.type in after and not any(p in after and after[p].new for p in after[n.type].prereqs())]
        depth = {}
        for t in order:
            if t in after and after[t].new:
                depth[t] = 1 + max([depth.get(p, 0) for p in after[t].prereqs()] + [0])
        per_era = collections.Counter(after[t].era for t in open_now)
        info('back-fill: %d of the %d new techs have no new tech among their prerequisites (all open at once in a '
             'game that owns every old tech); longest chain of new techs: %d; per era: %s'
             % (len(open_now), len(plan), max(depth.values()) if depth else 0,
                ', '.join('%s %d' % (ERA_LABEL.get(e, e), per_era[e]) for e in ERAS if per_era[e])))
        rep.open_now = open_now

    # ---- R8 OR / AND list sizes, arrow lengths ------------------------------------------------------
    for n in plan:
        if len(n.ors) != 1:
            bad('or', '%s has %d OR prerequisites (exactly one wanted)' % (n.type, len(n.ors)))
        if len(n.ands) > MAX_NEW_AND:
            bad('and', '%s has %d AND prerequisites (0-%d wanted)' % (n.type, len(n.ands), MAX_NEW_AND))
        if len(set(n.ors + n.ands)) != len(n.ors + n.ands):
            bad('and', '%s lists a prerequisite twice' % n.type)
        if n.type in after:
            a = after[n.type]
            if a.ors != n.ors or a.ands != n.ands:
                bad('plan', '%s: prerequisite lists in the graph differ from the plan' % n.type)
            if (a.x, a.y) != (n.x, n.y):
                bad('plan', '%s: graph cell (%d,%d) differs from the plan (%d,%d)' % (n.type, a.x, a.y, n.x, n.y))
            if a.cost != scaled_cost(n.cost, cost_factor):
                bad('plan', '%s: graph cost %s differs from the plan %s%s'
                    % (n.type, a.cost, n.cost, '' if cost_factor == 1.0 else ' x %g = %d' % (cost_factor, scaled_cost(n.cost, cost_factor))))
            if a.era != n.gera:
                bad('plan', '%s: graph era %s differs from the plan %s' % (n.type, a.era, n.gera))
            rn_ = getattr(n, 'round', 7)
            lim = MAX_ARROW if rn_ == 7 else (MAX_ARROW_R8 if rn_ == 8 else (conf.MAX_ARROW_R11 if rn_ == 11
                                                                               else conf.MAX_ARROW_R12))
            for o in a.ors:
                if o in after and a.x - after[o].x > lim:
                    if rn_ in conf.FROZEN_ROUNDS:
                        # round 11: a frozen row's arrow is judged as installed; lengthened only by round-11 columns it
                        # is reported like a lengthened core arrow
                        lx = installed_x(before)
                        was = lx.get(n.type, 0) - lx.get(o, 0)
                        if was <= lim:
                            info('round-%d arrow lengthened by inserted columns: %s <- %s spans %d columns (was %d)'
                                 % (rn_, n.type, o, a.x - after[o].x, was))
                            continue
                    bad('arrow', '%s: arrow from %s spans %d columns (max %d)' % (n.type, o, a.x - after[o].x, lim))
            # redundant prerequisites: an AND that is already implied by another direct prerequisite
    for t, a in after.items():
        if a.disabled or t not in before:
            continue
        if len(a.ands) > MAX_AND and len(a.ands) > len(before[t].ands):
            bad('and', '%s has %d AND prerequisites after the weave (max %d)' % (t, len(a.ands), MAX_AND))
        elif len(a.ands) > MAX_AND:
            info('baseline: %s has %d AND prerequisites in the live tree' % (t, len(a.ands)))
    lens_b = collections.Counter(b.x - before[o].x for b in before.values() if not b.disabled for o in b.ors)
    lens_a = collections.Counter(a.x - after[o].x for a in after.values() if not a.disabled for o in a.ors if o in after)
    info('arrow lengths before: %s' % sorted(lens_b.items()))
    info('arrow lengths after : %s' % sorted(lens_a.items()))
    for t, a in after.items():
        if a.disabled or a.new:
            continue
        for o in a.ors:
            if o in after and a.x - after[o].x > MAX_ARROW:
                ob = None
                if o in before and o in before[t].ors:
                    ob = before[t].x - before[o].x
                if ob is None:
                    bad('arrow', '%s: new arrow from %s spans %d columns' % (t, o, a.x - after[o].x))
                elif ob != a.x - after[o].x:
                    info('existing arrow lengthened by inserted columns: %s <- %s spans %d columns (was %d)'
                         % (t, o, a.x - after[o].x, ob))
                else:
                    info('long arrow: %s <- %s spans %d columns (was %d)' % (t, o, a.x - after[o].x, ob))

    # ---- R9 eras, gateway columns, costs -----------------------------------------------------------
    gw_cols = set(after[g].x for g in GATEWAY_TYPES if g in after)
    for n in plan:
        if n.type not in after:
            continue
        col_era = cols.era_of(n.x)
        if col_era is None:
            bad('era', '%s: column %d does not exist in the new layout' % (n.type, n.x))
            continue
        if col_era != n.gera:
            bad('era', '%s is %s but column %d (old %s) is %s' % (n.type, n.era, n.x, cols.label(n.x), col_era))
        if n.x in gw_cols:
            bad('era', '%s sits in a gateway column (%d)' % (n.type, n.x))
        cost, cost_col = cols.cost_of(n.x)
        if cost != n.cost:
            bad('cost', '%s: cost %d, the column rule gives %s' % (n.type, n.cost, cost))
        if cost_col != n.cost_col:
            bad('cost', '%s: cost_col %d, the column rule gives %s' % (n.type, n.cost_col, cost_col))
    # every column: one era, one cost (over enabled techs).  Under a cost lever the new techs are compared by
    # their plan cost (that their iCost is the scaled plan cost is checked above).
    def col_cost(a):
        if cost_factor != 1.0 and a.new and a.type in plan_by_type:
            return plan_by_type[a.type].cost
        return a.cost
    percol = collections.defaultdict(list)
    for t, a in after.items():
        if a.x > 0 and not a.disabled:
            percol[a.x].append(a)
    for x, ts in sorted(percol.items()):
        if len(set(a.era for a in ts)) > 1:
            bad('era', 'column %d holds several eras: %s' % (x, sorted(set(a.era for a in ts))))
        if len(set(col_cost(a) for a in ts)) > 1:
            bad('cost', 'column %d holds several costs: %s' % (x, sorted(set(col_cost(a) for a in ts))))
    xs = sorted(percol)
    for x1, x2 in zip(xs, xs[1:]):
        if ERAS.index(percol[x1][0].era) > ERAS.index(percol[x2][0].era):
            bad('era', 'eras out of order between columns %d and %d' % (x1, x2))
        c1, c2 = col_cost(percol[x1][0]), col_cost(percol[x2][0])
        if c1 is not None and c2 is not None and c1 >= c2:
            bad('cost', 'cost does not rise from column %d (%s) to %d (%s)' % (x1, c1, x2, c2))
    for gw in GATEWAY_TYPES:
        if gw in after:
            x = after[gw].x
            if len(percol[x]) != 1:
                bad('gateway', 'gateway column %d of %s holds %d techs' % (x, gw, len(percol[x])))
            er = era_ranges(after).get(after[gw].era)
            if er and er[0] != x:
                bad('gateway', '%s is not in the first column of its era (%d vs %d)' % (gw, x, er[0]))

    # ---- R10 inserted columns ------------------------------------------------------------------------
    n_ins = len(cols.ins)
    for a, k, m, x in cols.ins:
        cnt = len(percol.get(x, []))
        if cnt < MIN_PER_NEW_COLUMN:
            bad('column', 'inserted column %s (new x=%d) holds %d techs (at least %d wanted)' % (cols.label(x), x, cnt, MIN_PER_NEW_COLUMN))
        if a + 1 not in cols.old_cost:
            bad('column', 'inserted column after old %d has no right neighbour' % a)
    eb = era_ranges(before)
    ea = era_ranges(after)
    last_b = max(b.x for b in before.values() if not b.disabled)
    last_a = max(a.x for a in after.values() if not a.disabled)
    info('columns with enabled techs: %d before, %d after (%d inserted)' % (last_b, last_a, n_ins))
    if not 10 <= n_ins <= 20:
        info('NOTE: %d inserted columns is outside the 10-20 the brief calls moderate' % n_ins)

    # ---- per-era and per-column counts ---------------------------------------------------------------
    cb = collections.Counter(b.era for b in before.values() if not b.disabled and b.x > 0)
    ca = collections.Counter(a.era for a in after.values() if not a.disabled and a.x > 0)
    cn = collections.Counter(n.gera for n in plan)
    lines = ['era            cols before  cols after  techs before  new  techs after']
    for e in ERAS:
        if e not in cb and e not in ca:
            continue
        wb = eb[e][1] - eb[e][0] + 1 if e in eb else 0
        wa = ea[e][1] - ea[e][0] + 1 if e in ea else 0
        lines.append('%-14s %11d %11d %13d %4d %12d' % (ERA_LABEL.get(e, e), wb, wa, cb[e], cn[e], ca[e]))
        if cb[e] + cn[e] != ca[e]:
            bad('count', 'era %s: %d + %d new != %d' % (e, cb[e], cn[e], ca[e]))
    rep.sections.append(('per era', lines))
    pcb = collections.Counter(b.x for b in before.values() if not b.disabled and b.x > 0)
    lines = ['x_new  old    era           cost      before  after']
    for x in range(1, last_a + 1):
        cost, cc = cols.cost_of(x)
        oldx = cols.old_by_new.get(x)
        lines.append('%5d  %-6s %-12s %9s %6s %6d' % (
            x, cols.label(x), ERA_LABEL.get(cols.era_of(x), cols.era_of(x)), cost,
            pcb[oldx] if oldx else '-', len(percol.get(x, []))))
        if len(percol.get(x, [])) > 10:
            bad('cell', 'column %d holds %d techs' % (x, len(percol[x])))
    rep.sections.append(('per column', lines))

    # ---- geometry: no new arrow through a cell, no new overlapping runs -----------------------------
    if not quiet_geometry and not cyc:
        pb = Picture(before)
        pa = Picture(after)
        xb = pb.crossings()
        xa = pa.crossings()
        info('arrows passing through an occupied cell: %d before, %d after' % (len(xb), len(xa)))
        newx, oldnew, oldold = [], [], []
        key_b = set(xb)
        for s, d, c in xa:
            if after[s].new or after[d].new:
                newx.append((s, d, c))
            elif after[c].new:
                oldnew.append((s, d, c))
            elif (s, d, c) not in key_b:
                oldold.append((s, d, c))
        info('  arrows into / out of new techs that cross a cell: %d' % len(newx))
        for s, d, c in newx:
            info('     %s -> %s crosses %s' % (s, d, c))
        info('  existing arrows that cross a NEW tech\'s cell: %d' % len(oldnew))
        for s, d, c in oldnew:
            info('     %s -> %s crosses %s' % (s, d, c))
        info('  existing arrows that newly cross an existing cell (because of the shift): %d' % len(oldold))
        for s, d, c in oldold:
            info('     %s -> %s crosses %s' % (s, d, c))
        gone = [k for k in key_b if k not in set(xa)]
        info('  crossings of the live tree that the weave removes: %d' % len(gone))
        tb = pb.tangles()
        ta = pa.tangles()
        tbk = set(frozenset(p) for p in tb)
        newt = [p for p in ta if frozenset(p) not in tbk]
        info('overlapping vertical runs of arrows with different ends ("tangles"): %d before, %d after, %d of them new'
             % (len(tb), len(ta), len(newt)))
        for (s1, d1), (s2, d2) in newt:
            info('     %s -> %s  overlaps  %s -> %s' % (s1, d1, s2, d2))
        rep.new_crossings = newx + oldnew + oldold
        rep.new_tangles = newt
        # the live tree has no arrow through a cell outside the Stellar era and no overlapping runs:
        # the weave is held to the same standard
        for s_, d_, c_ in rep.new_crossings:
            bad('crossing', 'the arrow %s -> %s passes through the cell of %s' % (s_, d_, c_))
        for (s1, d1), (s2, d2) in newt:
            bad('tangle', 'the vertical runs of %s -> %s and %s -> %s lie on top of each other' % (s1, d1, s2, d2))
    rep.changes = changes
    return rep


def print_report(rep, verbose=True):
    for title, lines in rep.sections:
        print('--- %s ---' % title)
        for ln in lines:
            print(ln)
    print('--- information ---')
    for i in rep.infos:
        print(i)
    print('--- violations: %d ---' % len(rep.violations))
    for v in rep.violations:
        print('VIOLATION ' + v)


def load_all():
    before = load_graph()
    plan = load_plan() if os.path.exists(PLAN) else []
    inserted, notes = load_columns()
    cols = Columns(before, inserted, load_columns.frozen)
    return before, plan, cols, notes


def cmd_check(args):
    before, plan, cols, notes = load_all()
    after, errors = expected_after(before, plan, cols)
    rep = Report()
    for e in errors:
        rep.bad('apply', e)
    check_all(before, after, plan, cols, rep)
    print('plan: %d new techs, %d inserted columns' % (len(plan), len(cols.ins)))
    if '-q' in args:
        rep.sections = [s for s in rep.sections if s[0] != 'per column']
    print_report(rep)
    return 1 if rep.violations else 0


# ----------------------------------------------------------------------------------------------
# layout
# ----------------------------------------------------------------------------------------------
def cmd_layout(args):
    before, plan, cols, notes = load_all()
    after, errors = expected_after(before, plan, cols)
    if errors:
        for e in errors:
            print('ERROR ' + e)
        return 1
    rows = []
    for t, a in after.items():
        rows.append({'type': t, 'x_old': '' if a.new else before[t].x, 'x_new': a.x, 'y': a.y})
    write_tsv(GRID_AFTER, ['type', 'x_old', 'x_new', 'y'], rows)
    changes, problems = diff_existing(before, after)
    rows = []
    for t, ch in changes.items():
        b, a = before[t], after[t]
        rows.append({
            'type': t, 'name': a.name, 'era': ERA_LABEL.get(a.era, a.era), 'x_old': b.x, 'x_new': a.x, 'y': a.y,
            'old_or': ' '.join(b.ors), 'old_and': ' '.join(b.ands),
            'new_or': ' '.join(a.ors), 'new_and': ' '.join(a.ands),
            'forms': ' '.join('%s:%s' % (f, ('%s>%s' % (p, n)) if p else ('+' + n)) for f, p, n in ch),
        })
    write_tsv(CHANGES, ['type', 'name', 'era', 'x_old', 'x_new', 'y', 'old_or', 'old_and', 'new_or', 'new_and', 'forms'], rows)
    # columns.tsv: derived fields
    percol = collections.Counter(a.x for a in after.values() if a.x > 0 and not a.disabled)
    seen = collections.Counter()
    rows = []
    for a, k, m, x in cols.ins:
        cost, cc = cols.cost_of(x)
        note = ''
        if a in notes and seen[a] < len(notes[a]):
            note = notes[a][seen[a]]
        seen[a] += 1
        rows.append({'after_old_col': a, 'x_new': x, 'era': ERA_LABEL.get(cols.era_of(x), cols.era_of(x)),
                     'n_techs': percol[x], 'cost': cost, 'cost_col': cc, 'note': note,
                     'round': cols.round_of(a, k)})
    write_tsv(COLUMNS, COLUMN_FIELDS, rows)
    moved = sum(1 for t in before if after[t].x != before[t].x)
    print('layout: %d techs (%d new), %d existing techs shifted, %d existing techs with changed prerequisites'
          % (len(after), len(plan), moved, len(changes)))
    print('wrote %s' % GRID_AFTER)
    print('wrote %s' % CHANGES)
    print('wrote %s' % COLUMNS)
    for p in problems:
        print('PROBLEM ' + p)
    return 1 if problems else 0


# ----------------------------------------------------------------------------------------------
# survey (helper for the author of the plan)
# ----------------------------------------------------------------------------------------------
def cmd_survey(args):
    """Free cells of the tree as it stands with the current plan, and, for every boundary between
    two columns, the rows that no arrow would pass through if a column were inserted there."""
    before, plan, cols, notes = load_all()
    after, errors = expected_after(before, plan, cols)
    base = after if plan or cols.ins else before
    pic = Picture(base)
    hit = pic.cells_hit_by_arrows()
    last = max(a.x for a in base.values() if not a.disabled)
    print('free cells per column (x_new [old]): row, "*" = some arrow passes through it')
    for x in range(1, last + 1):
        free = []
        for y in ROWS:
            if (x, y) not in pic.cells:
                free.append('%d%s' % (y, '*' if (x, y) in hit else ''))
        print('%4d [%-5s] %-11s %s' % (x, cols.label(x), cols.era_of(x), ' '.join(free)))
    print()
    print('hypothetical inserted column after x_new: rows no arrow would pass through')
    ins0 = list(cols.inserted)
    for x in range(1, last):
        oldx = cols.old_by_new.get(x)
        if oldx is None:
            continue
        cols2 = Columns(before, ins0 + [oldx], cols.layers)
        after2, e2 = expected_after(before, [], cols2)
        # carry the planned new techs along
        shift = lambda v: v + 1 if v > x else v
        for n in plan:
            t = after[n.type].copy()
            t.x = shift(t.x)
            after2[n.type] = t
        for t in before:
            after2[t].ors = list(after[t].ors)
            after2[t].ands = list(after[t].ands)
        pic2 = Picture(after2)
        hit2 = pic2.cells_hit_by_arrows()
        nx = x + 1
        rows_free = [str(y) for y in ROWS if (nx, y) not in hit2]
        ncross = sum(1 for s, d in pic2.arrows if after2[s].x < nx < after2[d].x)
        print('after %4d [%-5s] %-11s crossed by %2d arrows; clean rows: %s' % (x, cols.label(x), cols.era_of(x), ncross, ' '.join(rows_free)))
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] in ('-h', '--help', 'help'):
        print(__doc__)
        return 0
    cmd = argv[1]
    args = argv[2:]
    if cmd == 'check':
        return cmd_check(args)
    if cmd == 'layout':
        return cmd_layout(args)
    if cmd == 'survey':
        return cmd_survey(args)
    if cmd == 'render':
        import weave_render
        return weave_render.cmd_render(args)
    if cmd == 'report':
        # round 11: weave_report.py writes round 7's prose and is not part of this copy; the round-11 report is the
        # architect's (model: content\r8\weave\weave_report_r8.py)
        print('report: no round-11 report writer in this copy (see WEAVE_SETUP_R11.md)')
        return 2
    if cmd == 'build':
        import weave_build
        return weave_build.cmd_build(args)
    if cmd in ('emit', 'verify'):
        import weave_emit
        return weave_emit.main(cmd, args)
    print('unknown subcommand %r' % cmd)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
