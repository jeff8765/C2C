# -*- coding: utf-8 -*-
"""weave_build.py - AUTHORING step of the tech weave, ROUND-11 copy (rounds 7 + 8 + 11 in ONE plan).

Round 11 does NOT rebuild rounds 7 and 8 from their sources (weave_src.py / weave_src_r8.py are kept as records):
both are installed and frozen, so their rows are CARRIED from r8_frozen\TECH_PLAN_R8.tsv (sha256 checked) with only
x_new recomputed - each row keeps its slot (old column, or the k-th inserted column after old column a), and its slot
gets the column number of the new layout.  Their 27 inserted columns come from r8_frozen\columns_R8.tsv (round marks
7 / 8), round 11's from weave_src_r11.py COLUMNS; in a gap, round 11's columns stand RIGHT of the earlier ones.

Round 11's rows come from weave_src_r11.py (entries N(...), see its docstring) and, if it exists, the draft
content\r11\TECH_DRAFT_R11.tsv (round 8's format: thread type name era from also to note); without a draft file each
entry names its own thread / name / era / note and no deviations are recorded.

Writes (paths: weave_conf.py)
    the plan                 content\r11\TECH_PLAN_R11.tsv: the carried rows first (r8_frozen order), then round 11's
    columns.tsv              every inserted column, column `round` (7, 8 or 11)
    deviations_r11.tsv       round 11's differences from its draft (with the reason)
    pruned_ands_r11.tsv      round 11's pruned implied icons
HZ_WEAVE_R11_EMPTY=1: the round-11 block is taken as empty, everything goes to weave\_regress_r8 (regress_r8.py).

Run:  python techweave.py build
"""
from __future__ import print_function
import collections
import hashlib
import importlib
import os
import re
import sys

import techweave as tw
import weave_conf as conf

DEVIATIONS = conf.DEVIATIONS
RENAMES = conf.R7_RENAMES
PRUNED = conf.PRUNED
# sha256 of content\r7\weave\weave_src.py as round 7 was built and installed from it (2026-11-14)
R7_SRC_SHA256 = '07bb67665b0527e1fa77b62e99744a083ab347c6c654efe883efd83bc18be643'
TYPE_IN_PARENS = re.compile(r'\((TECH_[A-Z0-9_]+)\)\s*$')
DEV_FIELDS = ['thread', 'type', 'name', 'kinds', 'what', 'why']
PRUNED_FIELDS = ['type', 'name', 'pruned', 'pruned_name', 'implied_by', 'implied_by_name']


def parse_slot(slot):
    """'25' -> (25, 0); '25+' -> (25, 1); '25+2' -> (25, 2)."""
    s = str(slot).strip()
    if '+' in s:
        a, k = s.split('+', 1)
        return int(a), int(k) if k else 1
    return int(s), 0


def read_renames(path):
    ren = collections.OrderedDict()
    if os.path.exists(path):
        for r in tw.read_tsv(path):
            ren[r['old_type'].strip()] = (r['new_type'].strip(), r['new_name'].strip())
    return ren


def to_newtech(t, r, rnd):
    n = tw.NewTech()
    n.thread, n.type, n.name, n.era = r['thread'], t, r['name'], r['era']
    n.gera = tw.PLAN_ERA.get(n.era, n.era)
    n.x, n.y, n.cost, n.cost_col = r['x_new'], r['y'], r['cost'], r['cost_col']
    n.ors, n.ands, n.req, n.note = list(r['ors']), list(r['ands']), list(r['req']), r['note']
    n.round = rnd
    return n


def build_block(rnd, src, draft, ren, before, cols, prior, problems, renames_file):
    """One round's rows.  prior: OrderedDict final type -> row of the earlier round(s) (already final, never changed
    here).  Returns (rows, dev_rows, pruned_rows) - rows keyed by FINAL type.  Round 7 (prior empty) runs exactly the
    code of round 7's weave_build.cmd_build."""
    by_name = dict((t.name.strip().lower(), t.type) for t in before.values())
    for t, r in prior.items():
        by_name[r['name'].strip().lower()] = t
    for r in draft.values():
        by_name[r['name'].strip().lower()] = r['type']
    names = dict((t, b.name) for t, b in before.items())
    for t, r in prior.items():
        names[t] = r['name']
    for t, r in draft.items():
        names[t] = r['name']

    def res(name):
        name = name.replace('(R8)', '') if rnd > 7 else name
        # round 11's draft writes "Display Name (TECH_TYPE)": the Type decides
        m_ = TYPE_IN_PARENS.search(name)
        if m_:
            return m_.group(1)
        k = name.strip().lower()
        if k.startswith('tech_'):
            return name.strip()
        if k not in by_name:
            problems.append('round %d: unknown tech name %r' % (rnd, name))
            return 'TECH_UNKNOWN_' + name.strip().upper().replace(' ', '_')
        return by_name[k]

    def nm(types):
        return ' + '.join(names.get(t, t) for t in types) if types else '(none)'

    entries = collections.OrderedDict()
    for e in src.NEW:
        if e['type'] in entries:
            problems.append('%s defined twice in %s' % (e['type'], src.__name__ + '.py'))
        entries[e['type']] = e
    for t in draft:
        if t not in entries:
            problems.append('%s of the draft has no entry in %s.py' % (t, src.__name__))
    for t in entries:
        if t not in draft:
            problems.append('%s is not in the draft' % t)
        if t in prior or t in before:
            problems.append('%s (round %d) is already the Type of an existing or earlier tech' % (t, rnd))

    # resolve
    rows = collections.OrderedDict()
    for t, d in draft.items():
        e = entries.get(t)
        if e is None:
            continue
        a, k = parse_slot(e['slot'])
        if k == 0:
            x = cols.new_x(a)
        else:
            hit = [xn for (aa, kk, m, xn) in cols.ins if aa == a and kk == k]
            if not hit:
                problems.append('%s: slot %s names an inserted column that COLUMNS does not define' % (t, e['slot']))
                continue
            x = hit[0]      # (a round-8 tech MAY sit in a round-7 column: its free cells are already priced)
        cost, cost_col = cols.cost_of(x)
        ors = [res(n) for n in e['or']]
        ands = [res(n) for n in e['and']]
        req = []
        for item in e['to']:
            name, form = item[0], item[1]
            p = res(item[2]) if len(item) > 2 else None
            if form == 'a' and p is None:
                p = ors[0]
            req.append((res(name), form, p))
        era = e.get('era') or d['era']
        rows[t] = {'thread': d['thread'], 'type': t, 'name': d['name'], 'era': era, 'x_new': x, 'y': e['y'],
                   'leaf': bool(e.get('leaf')), 'era_draft': d['era'],
                   'cost': cost, 'cost_col': cost_col, 'ors': ors, 'ands': ands, 'req': req, 'note': d['note'],
                   'dev': '; '.join(x for x in (e.get('dev'), getattr(src, 'IMPLIED', {}).get(t)) if x) or None}
        if rnd > 7:
            for s_, f_, p_ in req:
                if s_ in prior:
                    problems.append('%s: `to` names the round-%s tech %s - earlier rounds\' rows are frozen; name a '
                                    'core dependent instead' % (t, prior[s_].get('round', 7), s_))
                if p_ and p_ in prior and f_ in ('a', 'b'):
                    problems.append('%s: form %s would take the round-%s tech %s out of %s - earlier rounds are frozen'
                                    % (t, f_, prior[p_].get('round', 7), p_, s_))
    # dependents that are new techs of THIS round (form n), in plan order; an earlier round's row is never touched
    for t, r in rows.items():
        for p in r['ors'] + r['ands']:
            if p in rows:
                rows[p]['req'].append((t, 'n', None))

    # ---- prune AND icons that another prerequisite of the same new tech already implies ----------
    # (coordinator's decision: in the live tree an icon always means an EXTRA requirement)
    pruned_rows = []
    for r in rows.values():
        r['ands_full'] = list(r['ands'])
        r['pruned'] = []
    if getattr(src, 'PRUNE_IMPLIED_ANDS', False) and not problems:
        plan0 = [to_newtech(t, r, r.get('round', 7)) for t, r in prior.items()]
        for t, r in rows.items():
            plan0.append(to_newtech(t, r, rnd))
        after0, errs0 = tw.expected_after(before, plan0, cols)
        order0, cyc0 = tw.topo_order(after0)
        if errs0 or cyc0:
            problems.append('implied icons not pruned: the unpruned plan does not apply cleanly (%s)' % (errs0[:2] or 'cycle'))
        else:
            idx0 = dict((t, i) for i, t in enumerate(after0))
            nec0 = tw.necessary_sets(after0, idx0)
            for t, r in rows.items():
                keep = []
                for p_ in r['ands']:
                    by = [q for q in r['ors'] + r['ands'] if q != p_ and (nec0[q] >> idx0[p_]) & 1]
                    if by:
                        r['pruned'].append(p_)
                        if p_ in rows:          # a pruned link between two new techs: drop its form-n entry too
                            rows[p_]['req'] = [x for x in rows[p_]['req'] if not (x[0] == t and x[1] == 'n')]
                        pruned_rows.append({'type': t, 'name': r['name'], 'pruned': p_, 'pruned_name': nm([p_]),
                                            'implied_by': by[0], 'implied_by_name': nm([by[0]])})
                    else:
                        keep.append(p_)
                r['ands'] = keep

    # deviations from the draft
    dev_rows = []
    for t, r in rows.items():
        d = draft[t]
        d_from = [res(n) for n in d['from'].split(';') if n.strip()]
        d_also = [res(n) for n in d['also'].split(';') if n.strip()]
        d_to = [res(n) for n in d['to'].split(';') if n.strip()]
        # dependents are compared over EXISTING techs only (for round 8: core AND round-7 techs - a draft `to` that names
        # a frozen round-7 tech shows up as a deviation): a changed link between two new techs of this round shows up
        # as an OR / AND difference in the row of the dependent
        d_to = [x for x in d_to if x in before or x in prior]
        diffs = []
        if r['ors'] != d_from:
            diffs.append('arrow from %s (draft: %s)' % (nm(r['ors']), nm(d_from)))
        if r['era'] != r['era_draft']:
            diffs.append('era %s (draft: %s)' % (r['era'], r['era_draft']))
        if set(r['ands_full']) != set(d_also):
            # compared BEFORE the pruning of implied icons: a pruned icon is still a requirement
            plus = [p for p in r['ands_full'] if p not in d_also]
            minus = [p for p in d_also if p not in r['ands_full']]
            s = []
            for p in plus:
                s.append('AND +' + nm([p]) + (' (implied, no icon)' if p in r['pruned'] else ''))
            if minus:
                s.append('AND -' + nm(minus))
            diffs.append(', '.join(s))
        to_now = [s for s, f, p in r['req'] if s in before]
        if set(to_now) != set(d_to):
            plus = [p for p in to_now if p not in d_to]
            minus = [p for p in d_to if p not in to_now]
            s = []
            if plus:
                s.append('required by +' + nm(plus))
            if minus:
                s.append('required by -' + nm(minus))
            diffs.append(', '.join(s))
        if diffs and not r['dev']:
            problems.append('%s differs from the draft (%s) but %s.py gives no reason (dev=...)' % (t, '; '.join(diffs), src.__name__))
        if r['dev'] and not diffs and not getattr(src, 'DRAFT_FROM_ENTRIES', False):
            problems.append('%s has a deviation text but does not differ from the draft' % t)
        if diffs:
            kinds = []
            if r['ors'] != d_from:
                kinds.append('arrow')
            if r['era'] != r['era_draft']:
                kinds.append('era')
            if set(r['ands_full']) != set(d_also):
                kinds.append('and')
            if [x for x in to_now if x not in d_to]:
                kinds.append('more-dependents')
            if [x for x in d_to if x not in to_now]:
                kinds.append('fewer-dependents')
            dev_rows.append({'thread': r['thread'], 'type': t, 'name': r['name'], 'kinds': ' '.join(kinds),
                             'what': '; '.join(diffs), 'why': r['dev'] or ''})

    # renames decided by the coordinator after the draft: the FINAL plan carries the new Type and display name; the
    # source and the draft keep the old ones
    for old_t in ren:
        if old_t not in rows:
            problems.append('%s renames %s, which is not a planned tech' % (renames_file, old_t))

    def rn(t):
        return ren[t][0] if t in ren else t

    renamed = collections.OrderedDict()
    for t, r in rows.items():
        if t in ren:
            r['old_type'], r['old_name'] = t, r['name']
            r['type'], r['name'] = ren[t]
        r['ors'] = [rn(x) for x in r['ors']]
        r['ands'] = [rn(x) for x in r['ands']]
        r['req'] = [(rn(s_), f, rn(p_) if p_ else p_) for s_, f, p_ in r['req']]
        renamed[r['type']] = r
    rows = renamed
    for d_ in dev_rows:
        if d_['type'] in ren:
            d_['type'], d_['name'] = ren[d_['type']]
    for d_ in pruned_rows:
        d_['type'] = rn(d_['type'])
        d_['name'] = rows[d_['type']]['name']
        d_['pruned'], d_['implied_by'] = rn(d_['pruned']), rn(d_['implied_by'])
    return rows, dev_rows, pruned_rows


def plan_row(r, rnd):
    return {'thread': r['thread'], 'type': r['type'], 'name': r['name'], 'era': r['era'], 'x_new': r['x_new'], 'y': r['y'],
            'cost': r['cost'], 'cost_col': r['cost_col'], 'or': ' '.join(r['ors']), 'and': ' '.join(r['ands']),
            'required_by': tw.format_req(r['req']), 'note': r['note'], 'round': rnd, 'leaf': '1' if r.get('leaf') else ''}


def file_sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def carried_rows(before, cols8, cols, problems):
    """The rows of rounds 7 + 8 from r8_frozen\\TECH_PLAN_R8.tsv, each moved to its slot's column of the new layout
    (`cols`).  -> OrderedDict type -> row dict (build_block's form, with 'round')."""
    rows = collections.OrderedDict()
    ins_new = dict(((a, k), x) for a, k, m, x in cols.ins)
    for r in tw.read_tsv(conf.R8_PLAN_FROZEN):
        x8 = int(r['x_new'])
        if x8 in cols8.ins_by_x:
            a, k, m = cols8.ins_by_x[x8]
            x = ins_new.get((a, k))
            if x is None:
                problems.append('%s: its column %s of the installed layout is missing from the new one' % (r['type'], cols8.label(x8)))
                continue
        else:
            old = cols8.old_by_new.get(x8)
            if old is None:
                problems.append('%s: column %d of the installed layout is not an old column' % (r['type'], x8))
                continue
            x = cols.new_x(old)
        rows[r['type']] = {'thread': r['thread'], 'type': r['type'], 'name': r['name'], 'era': r['era'], 'x_new': x,
                           'y': int(r['y']), 'cost': int(r['cost']), 'cost_col': int(r['cost_col']),
                           'ors': tw.split_types(r['or']), 'ands': tw.split_types(r['and']),
                           'req': tw.parse_req(r['required_by']), 'note': r['note'], 'round': int(r['round']),
                           'leaf': (r.get('leaf') or '').strip() == '1'}
    return rows


def draft_from_entries(src, problems):
    """Without TECH_DRAFT_R11.tsv: each entry is its own draft row (thread, name, era, note from N(...))."""
    draft = collections.OrderedDict()
    for e in src.NEW:
        miss = [k for k in ('thread', 'name', 'era') if not e.get(k)]
        if miss:
            problems.append('%s: no draft file %s, so the entry must give %s' % (e['type'], os.path.basename(conf.R11_DRAFT),
                                                                                 ' / '.join(miss)))
        draft[e['type']] = {'thread': e.get('thread') or '', 'type': e['type'], 'name': e.get('name') or e['type'],
                            'era': e.get('era') or '', 'from': ';'.join(e['or']), 'also': ';'.join(e['and']),
                            'to': ';'.join(item[0] for item in e['to']), 'note': e.get('note') or ''}
    return draft


def cmd_build(args):
    if tw.HERE not in sys.path:
        sys.path.insert(0, tw.HERE)
    problems = []
    for path, want in ((conf.R8_PLAN_FROZEN, conf.R8_PLAN_SHA256), (conf.R8_COLUMNS_FROZEN, conf.R8_COLUMNS_SHA256)):
        if not os.path.exists(path) or file_sha(path) != want:
            problems.append('%s is not the installed round-8 file (sha256 %s, want %s) - the freeze is broken'
                            % (path, file_sha(path)[:16] if os.path.exists(path) else 'missing', want[:16]))
    src = importlib.import_module('weave_src_r11')
    if conf.R11_EMPTY:
        # the regression run: round 11's block as if nothing had been written yet
        print('build: HZ_WEAVE_R11_EMPTY=1 - the round-11 block (weave_src_r11.py, TECH_DRAFT_R11.tsv) is taken as EMPTY')
        src.NEW, src.COLUMNS = [], []
    before = tw.load_graph()
    # the installed layout and the new one
    c8rows = tw.read_tsv(conf.R8_COLUMNS_FROZEN)
    cols_prev = [int(r['after_old_col']) for r in c8rows]
    layers = tw.frozen_layers(c8rows)
    cols8 = tw.Columns(before, cols_prev, layers)
    cols11 = [a for a, note in src.COLUMNS]
    cols = tw.Columns(before, sorted(cols_prev + cols11), layers)
    notes = collections.defaultdict(list)
    for r in c8rows:
        notes[int(r['after_old_col'])].append(r.get('note', ''))
    for a, note in src.COLUMNS:
        notes[int(a)].append(note)

    prior = carried_rows(before, cols8, cols, problems)
    # round 11's draft
    if conf.R11_EMPTY:
        draft = collections.OrderedDict()
        src.DRAFT_FROM_ENTRIES = True
    elif os.path.exists(conf.R11_DRAFT):
        # the coordinator's draft: `batch` (the thread's batch code) is the plan's thread when the file has it; rows of
        # a priority in conf.R11_SKIP_PRIORITIES (spare) or a thread in conf.R11_SKIP_THREADS are taken only when
        # weave_src_r11.py has an entry for them
        have = set(e['type'] for e in src.NEW)
        draft, skipped = collections.OrderedDict(), []
        for r in tw.read_tsv(conf.R11_DRAFT):
            r = dict(r)
            if r.get('batch'):
                r['thread'] = r['batch'].strip()
            optional = (r.get('priority') or '').strip().lower() in conf.R11_SKIP_PRIORITIES or \
                r['thread'].startswith(conf.R11_SKIP_THREADS) or r['type'] in getattr(conf, 'R11_DROPPED', ())
            if optional and r['type'] not in have:
                skipped.append(r['type'])
                continue
            draft[r['type']] = r
        if skipped:
            print('build: %d optional draft rows without an entry left out (priorities %s, threads %s)'
                  % (len(skipped), '/'.join(conf.R11_SKIP_PRIORITIES) or '-', '/'.join(conf.R11_SKIP_THREADS) or '-'))
        src.DRAFT_FROM_ENTRIES = False
    else:
        draft = draft_from_entries(src, problems)
        src.DRAFT_FROM_ENTRIES = True
    rows11, dev11, pruned11 = build_block(conf.CURRENT_ROUND, src, draft, read_renames(conf.R11_RENAMES), before, cols,
                                          prior, problems, os.path.basename(conf.R11_RENAMES))
    if problems:
        for p in problems:
            print('BUILD PROBLEM: ' + p)
    out = [plan_row(r, r['round']) for r in prior.values()] + [plan_row(r, conf.CURRENT_ROUND) for r in rows11.values()]
    if not os.path.isdir(os.path.dirname(tw.PLAN)):
        os.makedirs(os.path.dirname(tw.PLAN))
    tw.write_tsv(tw.PLAN, tw.PLAN_FIELDS, out)
    crow = []
    seen = collections.Counter()
    allrows = list(prior.values()) + list(rows11.values())
    for a, k, m, x in cols.ins:
        cost, cc = cols.cost_of(x)
        crow.append({'after_old_col': a, 'x_new': x, 'era': tw.ERA_LABEL.get(cols.era_of(x), cols.era_of(x)),
                     'n_techs': sum(1 for r in allrows if r['x_new'] == x), 'cost': cost, 'cost_col': cc,
                     'note': notes[a][seen[a]] if seen[a] < len(notes[a]) else '',
                     'round': cols.round_of(a, k)})
        seen[a] += 1
    tw.write_tsv(tw.COLUMNS, tw.COLUMN_FIELDS, crow)
    tw.write_tsv(conf.DEVIATIONS_R11, DEV_FIELDS, dev11)
    tw.write_tsv(conf.PRUNED_R11, PRUNED_FIELDS, pruned11)
    frozen = tw.frozen_violations(tw.load_plan())
    for f in frozen:
        print('BUILD PROBLEM (freeze): ' + f)
    n_prev = collections.Counter(r['round'] for r in prior.values())
    print('build: carried %d rows of round 7 and %d of round 8 (x_new only may change: %d moved), %d earlier inserted '
          'columns' % (n_prev[7], n_prev[8], sum(1 for r in prior.values() if r['x_new'] != int(tw.frozen_rows(
              conf.R8_PLAN_FROZEN)[r['type']]['x_new'])), len(cols_prev)))
    print('build round %d: %d of %d techs planned, %d inserted columns, %d deviations from the draft, %d renames '
          'applied, %d implied AND icons pruned (%d icons stay)'
          % (conf.CURRENT_ROUND, len(rows11), len(draft), len(cols11), len(dev11),
             sum(1 for r in rows11.values() if 'old_type' in r), len(pruned11), sum(len(r['ands']) for r in rows11.values())))
    print('build: %d techs in the plan, %d inserted columns, %d problems, freeze: %s'
          % (len(out), len(cols.ins), len(problems) + len(frozen),
             'rounds 7 + 8 identical to r8_frozen\\TECH_PLAN_R8.tsv (and round 7 to r7_frozen) in every field but x_new'
             if not frozen else '%d VIOLATIONS' % len(frozen)))
    print('wrote %s' % tw.PLAN)
    print('wrote %s' % tw.COLUMNS)
    return 1 if problems or frozen else 0


