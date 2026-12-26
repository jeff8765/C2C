# -*- coding: utf-8 -*-
"""r8_analyze.py - helper (Stage 2): the round-8 draft against the tree as round 7 left it.
Prints per draft row: resolved from / also / to, their live columns, mandatory status for the capstone, the era's
column range.  Reads TECH_DRAFT_R8.tsv and the current plan (round 7 only)."""
from __future__ import print_function
import collections
import os
import sys

os.environ.setdefault('HZ_WEAVE_PROFILE', 'r8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import techweave as tw  # noqa: E402
import weave_conf as conf  # noqa: E402


def graph7():
    before, plan, cols, notes = tw.load_all()
    plan = [n for n in plan if n.round == 7]
    after, errs = tw.expected_after(before, plan, cols)
    assert not errs, errs[:3]
    return before, plan, cols, after


def main():
    before, plan, cols, after = graph7()
    idx = dict((t, i) for i, t in enumerate(after))
    nec = tw.necessary_sets(after, idx)
    cap = nec[tw.CAPSTONE]
    mand = set(t for t in after if (cap >> idx[t]) & 1)
    en = [t for t in after if not after[t].disabled and after[t].x > 0]
    print('enabled %d, mandatory for capstone %d, optional %d' % (len(en), len(mand & set(en)), len(set(en) - mand)))
    byname = dict((a.name.strip().lower(), t) for t, a in after.items())
    er = tw.era_ranges(after)
    draft = tw.read_tsv(conf.R8_DRAFT)
    dnames = set(r['name'].strip().lower() for r in draft)
    for r in draft:
        if r['name'].strip().lower() in byname:
            print('NAME CLASH: %s = %s' % (r['name'], byname[r['name'].strip().lower()]))

    def fmt(name):
        k = name.replace('(R8)', '').strip().lower()
        if k in byname:
            t = byname[k]
            a = after[t]
            tag = 'r7' if a.new else ('dis' if a.disabled else '')
            return '%s[%d,%d%s%s]' % (name.strip(), a.x, a.y, '' if t in mand else ' OPT', (' ' + tag) if tag else '')
        if k in dnames:
            return name.strip() + '[R8]'
        return name.strip() + '[??]'
    for r in draft:
        e = tw.PLAN_ERA.get(r['era'], r['era'])
        lo, hi = er[e]
        print('%-4s %-28s %-11s cols %d-%d | from %s | also %s | to %s' % (
            r['thread'], r['name'], r['era'][:5], lo, hi, fmt(r['from']),
            '; '.join(fmt(x) for x in r['also'].split(';') if x.strip()),
            '; '.join(fmt(x) for x in r['to'].split(';') if x.strip())))


if __name__ == '__main__':
    main()
