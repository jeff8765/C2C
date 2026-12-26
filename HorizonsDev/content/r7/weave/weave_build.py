# -*- coding: utf-8 -*-
"""weave_build.py - AUTHORING step of the round 7 tech weave.

Reads the decisions in weave_src.py (display names, old-column slots, reasons for deviations)
and the coordinator's draft, and writes
    <r7>\\TECH_PLAN_R7.tsv      the final plan (types, new grid columns, costs)
    <r7>\\weave\\columns.tsv     the inserted columns
    <r7>\\weave\\deviations.tsv  every difference from the draft, with the reason
Everything else (check, layout, render, emit, verify) reads only the two plan files.

Run:  python techweave.py build
"""
from __future__ import print_function
import collections
import importlib
import os
import sys

import techweave as tw

DEVIATIONS = os.path.join(tw.HERE, 'deviations.tsv')
RENAMES = os.path.join(tw.R7, 'TECH_RENAMES_R7.tsv')
PRUNED = os.path.join(tw.HERE, 'pruned_ands.tsv')


def parse_slot(slot):
    """'25' -> (25, 0); '25+' -> (25, 1); '25+2' -> (25, 2)."""
    s = str(slot).strip()
    if '+' in s:
        a, k = s.split('+', 1)
        return int(a), int(k) if k else 1
    return int(s), 0


def cmd_build(args):
    if tw.HERE not in sys.path:
        sys.path.insert(0, tw.HERE)
    src = importlib.import_module('weave_src')
    before = tw.load_graph()
    draft = collections.OrderedDict((r['type'], r) for r in tw.read_tsv(tw.DRAFT))
    by_name = dict((t.name.strip().lower(), t.type) for t in before.values())
    for r in draft.values():
        by_name[r['name'].strip().lower()] = r['type']
    problems = []

    def res(name):
        k = name.strip().lower()
        if k.startswith('tech_'):
            return name.strip()
        if k not in by_name:
            problems.append('unknown tech name %r' % name)
            return 'TECH_UNKNOWN_' + name.strip().upper().replace(' ', '_')
        return by_name[k]

    inserted = sorted(a for a, note in src.COLUMNS)
    cols = tw.Columns(before, inserted)
    notes = collections.defaultdict(list)
    for a, note in src.COLUMNS:
        notes[a].append(note)

    entries = collections.OrderedDict()
    for e in src.NEW:
        if e['type'] in entries:
            problems.append('%s defined twice in weave_src.py' % e['type'])
        entries[e['type']] = e
    for t in draft:
        if t not in entries:
            problems.append('%s of the draft has no entry in weave_src.py' % t)
    for t in entries:
        if t not in draft:
            problems.append('%s is not in the draft' % t)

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
            x = hit[0]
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
        rows[t] = {'thread': d['thread'], 'type': t, 'name': d['name'], 'era': d['era'], 'x_new': x, 'y': e['y'],
                   'cost': cost, 'cost_col': cost_col, 'ors': ors, 'ands': ands, 'req': req, 'note': d['note'],
                   'dev': '; '.join(x for x in (e.get('dev'), getattr(src, 'IMPLIED', {}).get(t)) if x) or None}
    # dependents that are new techs (form n), in plan order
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
        plan0 = []
        for t, r in rows.items():
            n = tw.NewTech()
            n.thread, n.type, n.name, n.era = r['thread'], t, r['name'], r['era']
            n.gera = tw.PLAN_ERA.get(n.era, n.era)
            n.x, n.y, n.cost, n.cost_col = r['x_new'], r['y'], r['cost'], r['cost_col']
            n.ors, n.ands, n.req, n.note = list(r['ors']), list(r['ands']), list(r['req']), r['note']
            plan0.append(n)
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
                        pruned_rows.append({'type': t, 'name': r['name'], 'pruned': p_, 'pruned_name': nm(before, draft, [p_]),
                                            'implied_by': by[0], 'implied_by_name': nm(before, draft, [by[0]])})
                    else:
                        keep.append(p_)
                r['ands'] = keep

    # deviations from the draft
    dev_rows = []
    # dependents the draft implies through another new tech's from / also
    implied = collections.defaultdict(list)
    for t2, d2 in draft.items():
        for n in (d2['from'] + ';' + d2['also']).split(';'):
            if n.strip() and res(n) in draft:
                implied[res(n)].append(t2)
    for t, r in rows.items():
        d = draft[t]
        d_from = [res(n) for n in d['from'].split(';') if n.strip()]
        d_also = [res(n) for n in d['also'].split(';') if n.strip()]
        d_to = [res(n) for n in d['to'].split(';') if n.strip()]
        # dependents are compared over EXISTING techs only: a changed link between two new techs
        # shows up as an OR / AND difference in the row of the dependent
        d_to = [x for x in d_to if x in before]
        diffs = []
        if r['ors'] != d_from:
            diffs.append('arrow from %s (draft: %s)' % (nm(before, draft, r['ors']), nm(before, draft, d_from)))
        if set(r['ands_full']) != set(d_also):
            # compared BEFORE the pruning of implied icons: a pruned icon is still a requirement
            plus = [p for p in r['ands_full'] if p not in d_also]
            minus = [p for p in d_also if p not in r['ands_full']]
            s = []
            for p in plus:
                s.append('AND +' + nm(before, draft, [p]) + (' (implied, no icon)' if p in r['pruned'] else ''))
            if minus:
                s.append('AND -' + nm(before, draft, minus))
            diffs.append(', '.join(s))
        to_now = [s for s, f, p in r['req'] if s in before]
        if set(to_now) != set(d_to):
            plus = [p for p in to_now if p not in d_to]
            minus = [p for p in d_to if p not in to_now]
            s = []
            if plus:
                s.append('required by +' + nm(before, draft, plus))
            if minus:
                s.append('required by -' + nm(before, draft, minus))
            diffs.append(', '.join(s))
        if diffs and not r['dev']:
            problems.append('%s differs from the draft (%s) but weave_src.py gives no reason (dev=...)' % (t, '; '.join(diffs)))
        if r['dev'] and not diffs:
            problems.append('%s has a deviation text but does not differ from the draft' % t)
        if diffs:
            kinds = []
            if r['ors'] != d_from:
                kinds.append('arrow')
            if set(r['ands_full']) != set(d_also):
                kinds.append('and')
            if [x for x in to_now if x not in d_to]:
                kinds.append('more-dependents')
            if [x for x in d_to if x not in to_now]:
                kinds.append('fewer-dependents')
            dev_rows.append({'thread': r['thread'], 'type': t, 'name': r['name'], 'kinds': ' '.join(kinds),
                             'what': '; '.join(diffs), 'why': r['dev'] or ''})

    # renames decided by the coordinator after the draft (TECH_RENAMES_R7.tsv): the FINAL plan carries the new
    # Type and display name; weave_src.py and the draft keep the old ones
    ren = collections.OrderedDict()
    if os.path.exists(RENAMES):
        for r in tw.read_tsv(RENAMES):
            ren[r['old_type'].strip()] = (r['new_type'].strip(), r['new_name'].strip())
        for old_t in ren:
            if old_t not in rows:
                problems.append('TECH_RENAMES_R7.tsv renames %s, which is not a planned tech' % old_t)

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

    if problems:
        for p in problems:
            print('BUILD PROBLEM: ' + p)
    out = []
    for t, r in rows.items():
        out.append({'thread': r['thread'], 'type': r['type'], 'name': r['name'], 'era': r['era'], 'x_new': r['x_new'], 'y': r['y'],
                    'cost': r['cost'], 'cost_col': r['cost_col'], 'or': ' '.join(r['ors']), 'and': ' '.join(r['ands']),
                    'required_by': tw.format_req(r['req']), 'note': r['note']})
    tw.write_tsv(tw.PLAN, tw.PLAN_FIELDS, out)
    crow = []
    seen = collections.Counter()
    for a, k, m, x in cols.ins:
        cost, cc = cols.cost_of(x)
        crow.append({'after_old_col': a, 'x_new': x, 'era': tw.ERA_LABEL.get(cols.era_of(x), cols.era_of(x)),
                     'n_techs': sum(1 for r in rows.values() if r['x_new'] == x), 'cost': cost, 'cost_col': cc,
                     'note': notes[a][seen[a]] if seen[a] < len(notes[a]) else ''})
        seen[a] += 1
    tw.write_tsv(tw.COLUMNS, tw.COLUMN_FIELDS, crow)
    tw.write_tsv(DEVIATIONS, ['thread', 'type', 'name', 'kinds', 'what', 'why'], dev_rows)
    for d_ in pruned_rows:
        d_['type'] = rn(d_['type'])
        d_['name'] = ren[d_['type']][1] if False else rows[d_['type']]['name']
        d_['pruned'], d_['implied_by'] = rn(d_['pruned']), rn(d_['implied_by'])
    tw.write_tsv(PRUNED, ['type', 'name', 'pruned', 'pruned_name', 'implied_by', 'implied_by_name'], pruned_rows)
    print('build: %d of %d techs planned, %d inserted columns, %d deviations from the draft, %d renames applied, '
          '%d implied AND icons pruned (%d icons stay), %d problems'
          % (len(rows), len(draft), len(cols.ins), len(dev_rows), sum(1 for r in rows.values() if 'old_type' in r),
             len(pruned_rows), sum(len(r['ands']) for r in rows.values()), len(problems)))
    print('wrote %s' % tw.PLAN)
    print('wrote %s' % tw.COLUMNS)
    print('wrote %s' % DEVIATIONS)
    return 1 if problems else 0


def nm(before, draft, types):
    out = []
    for t in types:
        if t in before:
            out.append(before[t].name)
        elif t in draft:
            out.append(draft[t]['name'])
        else:
            out.append(t)
    return ' + '.join(out) if out else '(none)'
