# -*- coding: ascii -*-
"""Reviewer r14-rev-c: AI climb check of the pack ladders (DECISIONS_R14 21), round-11 model (ladder_r11.value, AI side).

    python rev_ai_zv.py [C ...]      default cities 2 5 10 20 50 100 160

For every rung of Family / Urbanism / Doctrine (+ Language for information): margin = AI value of the rung minus the best
EARLIER rung, both rated by an AI empire of C cities at the rung's own era and column (ladder_r14 / ladder_r11 model). A
margin <= 0 is a STALL (the AI does not move there: CvPlayerAI 17398 needs strictly better). Also prints, for each NEW rung,
the per-city weight window: lo = smallest extra iAIWeight that clears its own margin at every C, hi = largest extra weight
before the NEXT rung stalls behind it (at every C).
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ladder_r14 as LR
L = LR.L

import json
OVR = json.loads(os.environ.get('OVR', '{}'))   # {"CIVIC_HZ_X": {"iAIWeight": 7, "YieldModifiers": [2, 5, 3]}}
ONLY = os.environ.get('ONLY')
CS = [int(a) for a in sys.argv[1:]] or [2, 5, 10, 20, 50, 100, 160]
_all = LR.all_civics


def _patched():
    out = _all()
    for c in out:
        for k, v in OVR.get(c['Type'], {}).items():
            c[k] = [tuple(x) for x in v] if (isinstance(v, list) and v and isinstance(v[0], list)) else v
    return out


LR.all_civics = _patched


def main():
    T = LR.techs()
    civs = LR.all_civics()
    B = LR.bld()
    cost_at = L.cost_function()
    for title, opt in LR.CATS:
        gl = LR.groups(LR.rungs(opt, civs, T))
        if ONLY and ONLY != title:
            continue
        print('==', title)
        flat = [(k, c) for k, g in enumerate(gl) for c in g]
        for idx, (k, c) in enumerate(flat):
            if k == 0:
                continue
            earlier = [p for g2 in gl[:k] for p in g2]
            row, margins = [], {}
            for C in CS:
                emp = L.ai_emp(C)(c['_era'], c['_col'], cost_at)
                v = L.value(c, c['_era'], emp, False, B, T)[0]
                best = max(L.value(p, c['_era'], emp, False, B, T)[0] for p in earlier)
                margins[C] = v - best
                row.append('%7d%s' % (v - best, '!' if v - best <= 0 else ' '))
            new = c['src'].startswith('NEW')
            print('%s %-36s %3s w=%-2s %s' % ('NEW' if new else '   ', c['Type'].replace('CIVIC_HZ_', '').replace('CIVIC_', ''),
                                           c['_col'], c.get('iAIWeight') or 0, ''.join(row)))
            if new and k + 1 < len(gl):
                lo = max([(-margins[C] + 1.0) / C for C in CS] + [-99])
                nxt = gl[k + 1]
                hi = 99.0
                for n in nxt:
                    for C in CS:
                        emp = L.ai_emp(C)(n['_era'], n['_col'], cost_at)
                        vn = L.value(n, n['_era'], emp, False, B, T)[0]
                        vc = L.value(c, n['_era'], emp, False, B, T)[0]
                        others = [L.value(p, n['_era'], emp, False, B, T)[0] for g2 in gl[:k + 1] for p in g2 if p is not c]
                        if vn <= max(others):
                            continue  # the next rung already stalls behind another rung: not this rung's fault
                        hi = min(hi, (vn - vc - 1.0) / C)
                print('      weight window for this rung: extra %+.2f .. %+.2f per city (now %s)' % (lo, hi, c.get('iAIWeight') or 0))


if __name__ == '__main__':
    main()
