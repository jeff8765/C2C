# -*- coding: utf-8 -*-
"""Writes content\\r7\\cost_columns.tsv: tech Type -> the column of the mod's building cost table (FROZEN).

    python tools\\build_cost_columns.py            write / refresh the file
    python tools\\build_cost_columns.py --check    only report whether the file is up to date (exit 1 if not)
    python tools\\build_cost_columns.py --r11 [--check]   round 11: content\\r11\\cost_columns_r11.tsv (the placed round-11
                                                   technologies; the r7 file is not touched - main_r11 below)
    python tools\\build_cost_columns.py --r12 [--check]   round 12: content\\r12\\cost_columns_r12.tsv (its 22 technologies,
                                                   checked against the installed tech file; r7 file untouched - main_r12)

Why: building costs follow survey\\house_cost_rule.txt by the grid column of the building's technology.  Round 7
inserts columns into the tech tree, so after the install the live iGridX of nearly every technology is larger, while
the cost table keeps the OLD numbering.  This file freezes the old numbering: hz_validate.py and build_refs.py use it
for every cost check whenever it exists, never the live iGridX.

Columns:  type  cost_col  pos  source  note
  cost_col  old techs: their column in content\\r7\\tech_graph.tsv (the unwoven tree, snapshot of 2026-11-14)
            TECH_HZ_*: the cost_col of content\\r7\\TECH_PLAN_R7.tsv
  pos       where the tech stands in the woven tree in old-column units (tools\\hz_r7.py); for "earlier / later" only
  source    graph | plan

Rules of a refresh: a row of an OLD tech that is already in the file is never changed (frozen; a difference against
tech_graph.tsv is reported and the file wins).  TECH_HZ_* rows always follow the plan: added, changed, and removed when
the plan drops a technology.  Technologies that are only in the draft plan get no row (no cost column is known yet).
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7  # noqa: E402

FIELDS = ['type', 'cost_col', 'pos', 'source', 'note']


R11_FILE = os.path.join(os.path.dirname(HERE), 'content', 'r11', 'cost_columns_r11.tsv')


def main_r11(check):
    """Round 11 (tools-B, 2026-11-28): content\\r11\\cost_columns_r11.tsv - the placed round-11 technologies of
    TECH_PLAN_R11.tsv (cost_col from the plan; pos = cost_col + 0.5 in an inserted column, else cost_col), the record
    of what hz_r11.patch_cost_view adds to hz_r7.cost_columns_view(). content\\r7\\cost_columns.tsv is not touched
    (its plan rows follow round 7's plan only and a refresh there would drop rows of other rounds)."""
    import hz_r11
    rows = hz_r11.cost_rows()
    techs, src = hz_r11.load_tech_plan()
    text = '\t'.join(FIELDS) + '\n' + ''.join('%s\t%d\t%s\t%s\t%s\n' % (t, cc, hz_r7.fmt_pos(pos), 'plan-r11', name)
                                               for t, cc, pos, name, era, x in rows)
    old = io.open(R11_FILE, encoding='utf-8', newline='').read() if os.path.exists(R11_FILE) else None
    print('round 11: %d placed technologies with a cost column, %d draft-only (no column yet); plan %s'
          % (len(rows), sum(1 for p in techs.values() if p['state'] != 'final'), hz_r11.plan_state()))
    if check:
        print('%s is %s' % (R11_FILE, 'up to date' if old == text else ('MISSING' if old is None else 'OUT OF DATE')))
        return 0 if old == text else 1
    if old != text:
        with io.open(R11_FILE + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        os.replace(R11_FILE + '.tmp', R11_FILE)
    print('wrote %s: %d rows%s' % (R11_FILE, len(rows), '' if hz_r11.plan_is_final() else
                                   ' (PROVISIONAL: the plan is not final - run again after the marker)'))
    return 0


def main_r12(check):
    """Round 12 (r12-tools2, 2026-12-02, after the install): content\\r12\\cost_columns_r12.tsv - the 22 technologies of
    TECH_PLAN_R12.tsv (hz_r12.cost_rows: cost_col from the plan, pos = cost_col + 0.5 in an inserted column), the record
    of what hz_r12.patch_cost_view adds for tools\\build_refs_r11.py. Cross-checked against content\\r12\\plan\\
    tech_types_KT.tsv (binding Type / column list) and the INSTALLED module tech file (iGridX); a mismatch stops."""
    import re
    import hz_r12
    rows = hz_r12.cost_rows()
    problems = []
    kt = dict((r['type'].strip(), hz_r12._i(r.get('column')))
              for r in hz_r12._tsv(os.path.join(hz_r12.R12_DIR, 'plan', 'tech_types_KT.tsv')) if r.get('type'))
    have = dict((t, x) for t, cc, pos, name, era, x in rows)
    for t in sorted(set(kt) - set(have)):
        problems.append('%s is in tech_types_KT.tsv but has no round-12 plan row with a cost_col' % t)
    for t in sorted(set(have) - set(kt)):
        problems.append('%s has a round-12 plan row but is not in tech_types_KT.tsv' % t)
    for t in sorted(set(have) & set(kt)):
        if have[t] != kt[t]:
            problems.append('%s: plan column %s, tech_types_KT.tsv column %s' % (t, have[t], kt[t]))
    mod = os.path.dirname(os.path.dirname(HERE))
    techxml = os.path.join(mod, 'Assets', 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')
    if os.path.isfile(techxml):
        s = re.sub(r'<!--.*?-->', '', io.open(techxml, encoding='utf-8', errors='replace').read(), flags=re.S)
        live = {}
        for blk in re.findall(r'<TechInfo>(.*?)</TechInfo>', s, re.S):
            m = re.search(r'<Type>\s*(TECH_[A-Z0-9_]+)\s*</Type>', blk)
            g = re.search(r'<iGridX>\s*(-?\d+)\s*</iGridX>', blk)
            if m:
                live[m.group(1)] = int(g.group(1)) if g else None
        for t in sorted(have):
            if t not in live:
                problems.append('%s is not in the installed %s' % (t, os.path.basename(techxml)))
            elif live[t] != have[t]:
                problems.append('%s: plan column %s, installed iGridX %s' % (t, have[t], live[t]))
        print('installed tech file: all %d round-12 technologies checked against iGridX' % len(have))
    else:
        print('NOTE: %s not found - installed columns not checked' % techxml)
    text = '\t'.join(FIELDS) + '\n' + ''.join('%s\t%d\t%s\t%s\t%s\n' % (t, cc, hz_r7.fmt_pos(pos), 'plan-r12', name)
                                               for t, cc, pos, name, era, x in rows)
    old = io.open(hz_r12.COST_FILE, encoding='utf-8', newline='').read() if os.path.exists(hz_r12.COST_FILE) else None
    print('round 12: %d technologies with a cost column (%d at an inserted column: pos = cost_col + 0.5)'
          % (len(rows), sum(1 for r in rows if r[2] != r[1])))
    for p in problems:
        print('PROBLEM ' + p)
    if check:
        print('%s is %s' % (hz_r12.COST_FILE, 'up to date' if old == text else ('MISSING' if old is None else 'OUT OF DATE')))
        return 0 if (old == text and not problems) else 1
    if problems:
        print('NOT written: fix the problems first')
        return 1
    if old != text:
        with io.open(hz_r12.COST_FILE + '.tmp', 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        os.replace(hz_r12.COST_FILE + '.tmp', hz_r12.COST_FILE)
    print('wrote %s: %d rows' % (hz_r12.COST_FILE, len(rows)))
    return 0


def main(argv):
    check = '--check' in argv
    if '--r11' in argv:
        return main_r11(check)
    if '--r12' in argv:
        return main_r12(check)
    rows, problems = hz_r7.compute_cost_columns()
    old = hz_r7.load_cost_columns()
    kept = 0
    changed = []
    if old is not None:
        for r in rows:
            if r['source'] == 'graph' and r['type'] in old:
                o = old[r['type']]
                if o['cc'] != r['cost_col']:
                    problems.append('%s: the file says cost column %d, tech_graph.tsv says %d - the file is frozen and wins'
                                    % (r['type'], o['cc'], r['cost_col']))
                    r['cost_col'], r['pos'] = o['cc'], o['pos']
                kept += 1
            elif r['type'] not in old:
                changed.append('+ %s %d' % (r['type'], r['cost_col']))
            elif old[r['type']]['cc'] != r['cost_col'] or abs(old[r['type']]['pos'] - r['pos']) > 1e-6:
                changed.append('~ %s %d -> %d (pos %s -> %s)' % (r['type'], old[r['type']]['cc'], r['cost_col'],
                                                                   hz_r7.fmt_pos(old[r['type']]['pos']), hz_r7.fmt_pos(r['pos'])))
        have = set(r['type'] for r in rows)
        for t, o in old.items():
            if t not in have:
                if o['source'] == 'graph':
                    # an old tech that tech_graph.tsv no longer lists: keep it (frozen)
                    rows.append({'type': t, 'cost_col': o['cc'], 'pos': o['pos'], 'source': 'graph', 'note': ''})
                    problems.append('%s is in the file but not in tech_graph.tsv: kept' % t)
                else:
                    changed.append('- %s' % t)
    techs, _ = hz_r7.load_plan()
    n_plan = sum(1 for r in rows if r['source'] == 'plan')
    n_draft = sum(1 for t in techs.values() if t['state'] != 'final')
    print('old techs: %d (cost column = column of the unwoven tree)%s' % (sum(1 for r in rows if r['source'] == 'graph'),
                                                                        (', %d kept as they were in the file' % kept) if old is not None else ''))
    print('TECH_HZ_* from the final plan: %d of %d%s' % (n_plan, hz_r7.EXPECTED_TECHS,
          ('; %d technologies are only in the draft: NO cost column computed for them' % n_draft) if n_draft else ''))
    for p in problems:
        print('PROBLEM ' + p)
    if old is not None:
        for c in changed[:60]:
            print('  ' + c)
        if len(changed) > 60:
            print('  ... %d changes in all' % len(changed))
    if check:
        up = old is not None and not changed
        print('cost_columns.tsv is %s' % ('up to date' if up else ('MISSING' if old is None else 'OUT OF DATE (%d changes)' % len(changed))))
        return 0 if up else 1
    tmp = hz_r7.COSTCOLS + '.tmp'
    with io.open(tmp, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\t'.join(FIELDS) + '\n')
        for r in rows:
            f.write('\t'.join([r['type'], str(r['cost_col']), hz_r7.fmt_pos(r['pos']), r['source'], r['note']]) + '\n')
    os.replace(tmp, hz_r7.COSTCOLS)
    print('wrote %s: %d rows%s' % (hz_r7.COSTCOLS, len(rows), (' (%d changes)' % len(changed)) if old is not None else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
