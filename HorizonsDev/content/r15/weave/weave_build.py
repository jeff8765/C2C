# -*- coding: utf-8 -*-
"""weave_build.py - AUTHORING step of the tech weave, ROUND-12 copy (rounds 7 + 8 + 11 + 12 in ONE plan).

ROUND 12 (content\\r12\\weave, 2026-12-01): rounds 7, 8 and 11 are installed and frozen: their rows are CARRIED from
r11_frozen\\TECH_PLAN_R11.tsv (sha256 checked), their inserted columns from r11_frozen\\columns_R11.tsv; round 12 adds
no column.  Round 12's rows come from weave_src_r12.py (no draft file: each entry is its own draft row).  A `to` entry
of form c that names an INSTALLED pack tech is an AMENDMENT: the pack row's `and` list gets the round-12 Type appended
and the round-12 row declares it as form n (written to amendments_r12.tsv).  An entry may give its cell as a LIVE
column (`slot` an int, or 'x=NN').  Writes content\\r12\\TECH_PLAN_R12.tsv, columns.tsv (= round 11's),
deviations_r12.tsv, pruned_ands_r12.tsv, amendments_r12.tsv.  HZ_WEAVE_R12_EMPTY=1: the round-12 block is taken as
empty and everything goes to weave\\_regress_r11 (regress_r11.py).  Text of round 11's copy follows.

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
COLS_INSTALLED = None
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
        live = e['slot'] if isinstance(e['slot'], int) else (int(str(e['slot'])[2:]) if str(e['slot']).startswith('x=')
                                                             else None)
        if live is not None:
            # round 12: a LIVE column of the layout (round 12 inserts none)
            # r14 plan copy: an int slot is a column of the INSTALLED layout (COLS_INSTALLED), not of the new one
            ci = COLS_INSTALLED or cols
            if live not in ci.old_by_new and live not in ci.ins_by_x:
                problems.append('%s: live column %d does not exist' % (t, live))
                continue
            a, k = (ci.ins_by_x[live][0], ci.ins_by_x[live][1]) if live in ci.ins_by_x else (ci.old_by_new[live], 0)
        else:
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
        amend = []
        for item in e['to']:
            name, form = item[0], item[1]
            p = res(item[2]) if len(item) > 2 else None
            if form == 'a' and p is None:
                p = ors[0]
            s_ = res(name)
            if rnd >= 12 and s_ in prior and form == 'c':
                # round 12: an AMENDMENT of an installed pack tech (its `and` list gets this Type appended)
                amend.append(s_)
                req.append((s_, 'n', None))
                continue
            req.append((s_, form, p))
        era = e.get('era') or d['era']
        rows[t] = {'thread': d['thread'], 'type': t, 'name': d['name'], 'era': era, 'x_new': x, 'y': e['y'],
                   'leaf': bool(e.get('leaf')), 'era_draft': d['era'],
                   'cost': cost, 'cost_col': cost_col, 'ors': ors, 'ands': ands, 'req': req, 'note': d['note'],
                   'amend': amend,
                   'dev': '; '.join(x for x in (e.get('dev'), getattr(src, 'IMPLIED', {}).get(t)) if x) or None}
        if rnd > 7:
            for s_, f_, p_ in req:
                if s_ in prior and s_ in amend and f_ == 'n':
                    continue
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
        amended0 = collections.defaultdict(list)
        for t, r in rows.items():
            for s_ in r.get('amend', []):
                amended0[s_].append(t)
        plan0 = []
        for t, r in prior.items():
            n0 = to_newtech(t, r, r.get('round', 7))
            n0.ands = n0.ands + amended0.get(t, [])
            plan0.append(n0)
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
        to_now = [s for s, f, p in r['req'] if s in before or s in r.get('amend', [])]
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
    """The rows of rounds 7 + 8 + 11 from r11_frozen\\TECH_PLAN_R11.tsv (conf.PREV_PLAN_FROZEN), each moved to its slot's
    column of the new layout (`cols`; round 12 adds no column, so x_new stays).  -> OrderedDict type -> row dict
    (build_block's form, with 'round')."""
    rows = collections.OrderedDict()
    ins_new = dict(((a, k), x) for a, k, m, x in cols.ins)
    for r in tw.read_tsv(conf.PREV_PLAN_FROZEN):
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
    """Round 12 has no draft file: each entry is its own draft row (thread, name, era, note from N(...))."""
    draft = collections.OrderedDict()
    for e in src.NEW:
        miss = [k for k in ('thread', 'name', 'era') if not e.get(k)]
        if miss:
            problems.append('%s: no draft file, so the entry must give %s' % (e['type'], ' / '.join(miss)))
        draft[e['type']] = {'thread': e.get('thread') or '', 'type': e['type'], 'name': e.get('name') or e['type'],
                            'era': e.get('era') or '', 'from': ';'.join(e['or']), 'also': ';'.join(e['and']),
                            'to': ';'.join(item[0] for item in e['to']), 'note': e.get('note') or ''}
    return draft


AMEND_FIELDS = ['type', 'name', 'round', 'x_new', 'and_installed', 'and_now', 'appended', 'by']


def cmd_build(args):
    if tw.HERE not in sys.path:
        sys.path.insert(0, tw.HERE)
    problems = []
    for path, want in ((conf.PREV_PLAN_FROZEN, conf.PREV_PLAN_SHA256), (conf.PREV_COLUMNS_FROZEN, conf.PREV_COLUMNS_SHA256)):
        if not os.path.exists(path) or file_sha(path) != want:
            problems.append('%s is not the installed round-11 file (sha256 %s, want %s) - the freeze is broken'
                            % (path, file_sha(path)[:16] if os.path.exists(path) else 'missing', want[:16]))
    src = importlib.import_module('weave_src_r12')
    if conf.R12_EMPTY:
        print('build: HZ_WEAVE_R12_EMPTY=1 - the round-12 block (weave_src_r12.py) is taken as EMPTY')
        src.NEW, src.COLUMNS = [], []
    before = tw.load_graph()
    cprev = tw.read_tsv(conf.PREV_COLUMNS_FROZEN)
    cols_prev = [int(r['after_old_col']) for r in cprev]
    layers = tw.frozen_layers(cprev)
    colsP = tw.Columns(before, cols_prev, layers)
    cols12 = [a for a, note in src.COLUMNS]
    if cols12 and not getattr(conf, 'R12_NEW_COLUMNS', True):
        problems.append('weave_src_r12.COLUMNS names %d columns, but round 12 inserts none (weave_conf.R12_NEW_COLUMNS)'
                        % len(cols12))
    cols = tw.Columns(before, sorted(cols_prev + cols12), layers)
    notes = collections.defaultdict(list)
    for r in cprev:
        notes[int(r['after_old_col'])].append(r.get('note', ''))
    for a, note in src.COLUMNS:
        notes[int(a)].append(note)

    global COLS_INSTALLED
    COLS_INSTALLED = colsP
    prior = carried_rows(before, colsP, cols, problems)
    draft = draft_from_entries(src, problems)
    src.DRAFT_FROM_ENTRIES = True
    rows12, dev12, pruned12 = build_block(conf.CURRENT_ROUND, src, draft, collections.OrderedDict(), before, cols,
                                          prior, problems, 'no renames file')
    # the amendments: appended to the carried rows (in round-12 plan order)
    amend_rows = []
    installed_and = dict((t, list(r['ands'])) for t, r in prior.items())
    by_target = collections.OrderedDict()
    for t, r in rows12.items():
        for s_ in r.get('amend', []):
            by_target.setdefault(s_, []).append(t)
    for s_, ts in by_target.items():
        if prior[s_]['x_new'] <= conf.CUTOFF_COL:
            problems.append('%s: an amendment by %s, but it stands in column %d <= %d' % (s_, ts, prior[s_]['x_new'],
                                                                                           conf.CUTOFF_COL))
        prior[s_]['ands'] = prior[s_]['ands'] + [t for t in ts if t not in prior[s_]['ands']]
        amend_rows.append({'type': s_, 'name': prior[s_]['name'], 'round': prior[s_]['round'], 'x_new': prior[s_]['x_new'],
                           'and_installed': ' '.join(installed_and[s_]), 'and_now': ' '.join(prior[s_]['ands']),
                           'appended': ' '.join(ts), 'by': ' '.join(ts)})
    if problems:
        for p in problems:
            print('BUILD PROBLEM: ' + p)
    out = [plan_row(r, r['round']) for r in prior.values()] + [plan_row(r, conf.CURRENT_ROUND) for r in rows12.values()]
    if not os.path.isdir(os.path.dirname(tw.PLAN)):
        os.makedirs(os.path.dirname(tw.PLAN))
    tw.write_tsv(tw.PLAN, tw.PLAN_FIELDS, out)
    crow = []
    seen = collections.Counter()
    allrows = list(prior.values()) + list(rows12.values())
    for a, k, m, x in cols.ins:
        cost, cc = cols.cost_of(x)
        crow.append({'after_old_col': a, 'x_new': x, 'era': tw.ERA_LABEL.get(cols.era_of(x), cols.era_of(x)),
                     'n_techs': sum(1 for r in allrows if r['x_new'] == x), 'cost': cost, 'cost_col': cc,
                     'note': notes[a][seen[a]] if seen[a] < len(notes[a]) else '',
                     'round': cols.round_of(a, k)})
        seen[a] += 1
    tw.write_tsv(tw.COLUMNS, tw.COLUMN_FIELDS, crow)
    tw.write_tsv(conf.DEVIATIONS_R12, DEV_FIELDS, dev12)
    tw.write_tsv(conf.PRUNED_R12, PRUNED_FIELDS, pruned12)
    tw.write_tsv(conf.AMENDMENTS_R12, AMEND_FIELDS, amend_rows)
    frozen = tw.frozen_violations(tw.load_plan())
    for f in frozen:
        print('BUILD PROBLEM (freeze): ' + f)
    n_prev = collections.Counter(r['round'] for r in prior.values())
    print('build: carried %d rows of round 7, %d of round 8, %d of round 11 (x_new only may change: %d moved; %d amended), '
          '%d earlier inserted columns' % (n_prev[7], n_prev[8], n_prev[11], sum(1 for r in prior.values() if r['x_new'] != int(
              tw.frozen_rows(conf.PREV_PLAN_FROZEN)[r['type']]['x_new'])), len(amend_rows), len(cols_prev)))
    print('build round %d: %d techs planned, %d inserted columns, %d deviations, %d implied AND icons pruned (%d icons '
          'stay), %d amendments of installed pack techs'
          % (conf.CURRENT_ROUND, len(rows12), len(cols12), len(dev12), len(pruned12),
             sum(len(r['ands']) for r in rows12.values()), sum(len(v) for v in by_target.values())))
    print('build: %d techs in the plan, %d inserted columns, %d problems, freeze: %s'
          % (len(out), len(cols.ins), len(problems) + len(frozen),
             'rounds 7 + 8 + 11 identical to r11_frozen\\TECH_PLAN_R11.tsv in every field but x_new and the amended AND lists'
             if not frozen else '%d VIOLATIONS' % len(frozen)))
    print('wrote %s' % tw.PLAN)
    print('wrote %s' % tw.COLUMNS)
    print('wrote %s' % conf.AMENDMENTS_R12)
    return 1 if problems or frozen else 0
