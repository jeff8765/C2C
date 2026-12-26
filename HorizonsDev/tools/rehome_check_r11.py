# -*- coding: utf-8 -*-
"""Re-home check for round 11 "Grandeur": what happens if an EXISTING building / unit / bonus only arrives at a
round-11 technology?  (tools-B 2026-11-28; the RY author reported that tools\\rehome_check.py cannot answer it.)

    python tools\\rehome_check_r11.py BUILDING_X TECH_HZ_Y [--brief]     one question
    python tools\\rehome_check_r11.py --table staging\\RY\\rehome_RY.tsv    one table: each row, then the rows TOGETHER
    python tools\\rehome_check_r11.py --all        every staging\\<B>\\rehome_<B>.tsv of an active round-11 batch ->
                                                  content\\r11\\tools_wip\\rehome_all_r11.tsv (with the acceptance column)

The model and the judge are round 7's (tools\\rehome_check.py, tools\\rehome_model.py) and round 8's wrapper
(tools\\rehome_check_r8.py: the round-8 technologies), imported read-only and unchanged.  This wrapper adds:
  * the round-11 technologies of content\\r11\\TECH_PLAN_R11.tsv (hz_r11.load_tech_plan): cost column = the plan's
    cost_col; position = cost_col + 0.5 when the technology stands in a column the weave INSERTED (content\\r11\\weave\\
    columns.tsv), else cost_col (an existing column).  A draft-only technology is known but has no column: "cannot be
    answered" (exit 3), as round 7's tool says for its draft.
  * DECISIONS_R11 3: FORBIDDEN when the item's present technology sits at live column 24 or earlier, or the player
    owns it in the current save (content\\r11\\research\\save_techs.tsv, human_has 1).
  * the acceptance rule of DECISIONS_R8 (kept for round 11): SAFE, d between -15 and +9 columns, d >= 10 only for a
    World Wonder, the veto list; d is measured in the grid AFTER round 11's weave (content\\r11\\weave\\grid_after.tsv,
    else the round-8 grid).
  * the plan state: while content\\r11\\TECH_PLAN_R11.final is missing every verdict is PROVISIONAL (DECISIONS_R11 10:
    re-homes are accepted "if SAFE once the plan is final").
Verdict line and exit codes as tools\\rehome_check.py (0 safe, 1 risky, 2 forbidden, 3 cannot answer).
Read-only for the game and the tools; the game model cache goes to content\\r11\\tools_wip\\live_model_r11.cache.json.
"""
import collections
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r11               # noqa: E402
import hz_r7                # noqa: E402
import rehome_check as RC   # noqa: E402
import rehome_check_r8 as R8C   # noqa: E402

WIP = os.path.join(hz_r11.R11, 'tools_wip')
R8C.MYCACHE = os.path.join(WIP, 'live_model_r11.cache.json')     # never write into content\r8
OUT = os.path.join(WIP, 'rehome_all_r11.tsv')
COLUMNS = os.path.join(hz_r11.R11, 'weave', 'columns.tsv')
GRID_AFTER = os.path.join(hz_r11.R11, 'weave', 'grid_after.tsv')
SAVE_TECHS = os.path.join(hz_r11.R11, 'research', 'save_techs.tsv')


def inserted_x():
    """live x of every column the weave inserted (all rounds)"""
    return set(hz_r11._int(r.get('x_new')) for r in hz_r11.read_tsv(COLUMNS) or [])


def techs_with_r11():
    T, src8 = R8C.techs_with_r8()
    plan, src = hz_r11.load_tech_plan()
    ins = inserted_x()
    for t, d in plan.items():
        if t in T.view:
            continue
        rec = {'thread': d.get('thread', '?'), 'type': t, 'name': d['name'], 'era': hz_r7.era_type(d['era']),
               'state': 'draft', 'note': 'round 11'}
        if d['state'] == 'final' and d.get('cost_col') is not None:
            cc = d['cost_col']
            rec.update({'state': 'final', 'x_new': d.get('x') or 0, 'y': d.get('y') or 0, 'cost': d.get('cost') or 0,
                        'cost_col': cc, 'ors': [], 'ands': [], 'required_by': []})
            T.view[t] = {'cc': cc, 'pos': cc + 0.5 if d.get('x') in ins else float(cc)}
        T.plan[t] = rec
    return T, src


def grid():
    """Type -> live column after round 11's weave (grid_after.tsv x_new), else after round 8's"""
    rows = hz_r11.read_tsv(GRID_AFTER)
    if rows:
        out = dict((r['type'], hz_r11._int(r.get('x_new'))) for r in rows if r.get('type'))
        for t, p in hz_r11.load_tech_plan()[0].items():
            if p.get('x') is not None:
                out.setdefault(t, p['x'])
        return out, 'content\\r11\\weave\\grid_after.tsv'
    return R8C.grid_after_weave(), 'the round-8 grid (no grid_after.tsv)'


def live_now():
    """Type -> live column TODAY (before round 11) and the set of techs the player owns"""
    x = {}
    rows = hz_r11.read_tsv(GRID_AFTER)
    if rows and 'x_old' in rows[0]:
        x = dict((r['type'], hz_r11._int(r.get('x_old'))) for r in rows if r.get('type'))
    else:
        x = R8C.grid_after_weave()
    owned = set(r['Type'] for r in hz_r11.read_tsv(SAVE_TECHS) or [] if r.get('human_has') == '1')
    return x, owned


_CK = []


def checker():
    if not _CK:
        T, src = techs_with_r11()
        _CK.append((RC.Check(R8C.load_model(), T), src))
    return _CK[0]


def cutoff_problem(chk, t, kind):
    """DECISIONS_R11 3 for the item's PRESENT technology (None if fine)"""
    pres = R8C.present_tech(chk, t, kind if kind in R8C.TAG_OF else ('building' if t.startswith('BUILDING_') else
                                                                      'unit'))
    if not pres:
        return None
    x, owned = live_now()
    if pres in owned:
        return 'its present technology %s is owned by the player in the current save (DECISIONS_R11 3)' % pres
    c = x.get(pres)
    if c is not None and c <= hz_r11.CUTOFF:
        return 'its present technology %s is at live column %d: the player can already build it (DECISIONS_R11 3: ' \
               're-homes only for content of column %d or later)' % (pres, c, hz_r11.CUTOFF + 1)
    return None


def one(t, new_tech, kind=None, brief=False):
    chk, src = checker()
    prob = cutoff_problem(chk, t, kind)
    if prob:
        line = 'VERDICT: FORBIDDEN (%s)' % prob
        print(('%s -> %s  %s' % (t, new_tech, line)) if brief else line)
        return 2
    rc = RC.check_one(chk, t, new_tech, brief=brief, kind=kind if kind in RC.BONUS_KINDS else None)
    if not hz_r11.plan_is_final():
        print('  PROVISIONAL: content\\r11\\TECH_PLAN_R11.final does not exist yet - the columns may still move '
              '(DECISIONS_R11 10: accepted only if SAFE on the final plan)')
    return rc


def read_rows(p):
    rows = hz_r11.read_tsv(p) or []
    return [r for r in rows if (r.get('type') or '').strip() and not r.get('type', '').startswith('#')]


def tables():
    out = []
    for b in hz_r11.r11_batches():
        p = os.path.join(hz_r11.STAGING, b, 'rehome_%s.tsv' % b)
        if os.path.exists(p):
            out.append((b, p))
    return out


def run_all():
    chk, src = checker()
    g, gsrc = grid()
    xnow, owned = live_now()
    lines, rows_all, worst = [], [], 0
    for b, p in tables():
        for r in read_rows(p):
            kind = r.get('kind', '')
            prob = cutoff_problem(chk, r['type'], kind)
            if prob:
                verdict, detail, rc = 'FORBIDDEN', prob, 2
            else:
                verdict, detail, rc = R8C.judge(chk, r)
            worst = max(worst, rc)
            pres = R8C.present_tech(chk, r['type'], kind)
            xo, xn = g.get(pres or r.get('old_tech', '')), g.get(r.get('new_tech', ''))
            d = (xn - xo) if xo is not None and xn is not None else None
            ww = R8C.is_world_wonder(chk, r['type'], kind)
            acc = R8C.accept(verdict, d, ww, r['type'])
            if acc == 'yes' and not hz_r11.plan_is_final():
                acc = 'yes (provisional: plan not final)'
            lines.append([b, r['type'], kind, r.get('old_tech', ''), r.get('new_tech', ''), pres,
                          verdict if verdict != 'UNKNOWN' else 'cannot be answered',
                          (detail or '').replace('\t', ' ').replace('\n', ' '), (r.get('why') or '').replace('\t', ' '),
                          '' if d is None else str(d), 'yes' if ww else 'no', acc])
            rows_all.append(dict(r, batch=b, verdict=verdict, accepted=acc))
    acc_rows = [r for r in rows_all if r['accepted'].startswith('yes')]
    stranded, n_earlier = RC.joint_of(chk, acc_rows)
    if not os.path.isdir(WIP):
        os.makedirs(WIP)
    with io.open(OUT, 'w', encoding='utf-8', newline='') as f:
        f.write('batch\ttype\tkind\told_tech\tnew_tech\tpresent_tech\tverdict\tdetail\twhy_given\td_col\tworld_wonder'
                '\taccepted\n')
        for x in lines:
            f.write('\t'.join(x) + '\n')
    cnt = collections.Counter(r['verdict'] for r in rows_all)
    print('wrote %s: %d rows from %d tables (round-11 technologies: %s, plan state %s; columns: %s)'
          % (OUT, len(rows_all), len(tables()), src, hz_r11.plan_state(), gsrc))
    print('verdicts: ' + (', '.join('%s %d' % kv for kv in sorted(cnt.items())) or 'none'))
    print('accepted: %d; refused: %s' % (len(acc_rows), ', '.join('%s %s' % (r['type'], r['accepted'])
                                                                  for r in rows_all
                                                                  if not r['accepted'].startswith('yes')) or 'none'))
    print('accepted rows TOGETHER:')
    RC.print_joint(stranded, n_earlier, len(acc_rows))
    return worst


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if '--all' in argv:
        return run_all()
    if '--table' in argv:
        p = argv[argv.index('--table') + 1]
        rows = read_rows(p)
        worst = 0
        for r in rows:
            worst = max(worst, one(r['type'], r.get('new_tech', ''), r.get('kind', ''), brief=True))
        chk, src = checker()
        stranded, n_earlier = RC.joint_of(chk, rows)
        RC.print_joint(stranded, n_earlier, len(rows))
        return worst
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 2:
        print(__doc__)
        return 3
    return one(args[0], args[1], None, brief='--brief' in argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
