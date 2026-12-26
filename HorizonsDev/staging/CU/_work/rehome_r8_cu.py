# -*- coding: ascii -*-
"""Re-home check for batch CU against ROUND-8 technologies (read-only).

    python rehome_r8_cu.py <existing Type> <TECH_HZ_... of round 8>    one question
    python rehome_r8_cu.py --table                                     every row of rehome_CU.tsv

tools\\rehome_check.py only knows the round-7 plan (it answers "cannot be answered" for a round-8 technology). This
wrapper loads the very same model and judge (tools\\rehome_check.py, tools\\rehome_model.py, unchanged, imported), and
adds the round-8 plan rows of TECH_PLAN_R8.tsv to its technology table: cost column = the plan's cost_col, position =
cost_col + 0.5 (an inserted column right after that old column - the convention hz_r7.plan_position uses for woven
technologies). Nothing is written anywhere.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CU = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CU))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import hz_r7            # noqa: E402
import rehome_model     # noqa: E402
import rehome_check     # noqa: E402

PLAN8 = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')


def r8_rows():
    lines = io.open(PLAN8, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    out = {}
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('round') == '8':
            out[d['type']] = d
    return out


def techs_with_r8():
    T = rehome_model.Techs()
    for t, d in r8_rows().items():
        if t in T.view:
            continue
        cc = int(d['cost_col'])
        T.plan[t] = {'thread': d.get('thread', '?'), 'type': t, 'name': d['name'], 'era': hz_r7.era_type(d['era']), 'state': 'final',
                     'x_new': int(d['x_new']), 'y': int(d['y']), 'cost': int(d['cost']), 'cost_col': cc,
                     'ors': [], 'ands': [], 'required_by': [], 'note': 'round 8 (wrapper)'}
        T.view[t] = {'cc': cc, 'pos': cc + 0.5}
    return T


def main(argv):
    model = rehome_model.load(use_cache=True, quiet=True)
    chk = rehome_check.Check(model, techs_with_r8())
    if '--table' in argv:
        head, rows = hz_r7.read_tsv(os.path.join(CU, 'rehome_CU.tsv'))
        worst = 0
        for r in rows:
            rc = rehome_check.check_one(chk, r['type'], r['new_tech'], brief=True)
            worst = max(worst, rc)
        stranded, n_earlier = rehome_check.joint_of(chk, rows)
        rehome_check.print_joint(stranded, n_earlier, len(rows))
        return worst
    args = [a for a in argv if not a.startswith('--')]
    if len(args) != 2:
        print(__doc__)
        return 3
    return rehome_check.check_one(chk, args[0], args[1], brief='--brief' in argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
