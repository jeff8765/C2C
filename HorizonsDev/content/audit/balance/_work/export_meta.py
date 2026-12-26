# -*- coding: utf-8 -*-
"""Exports the two small inputs audit_values.py takes from the Horizons toolchain (read-only):
    _work/cache/batch_round.json   batch code -> round (tools/integrate.py BATCHES; XB / XR = 0, the balance batches)
    _work/cache/cost_cols.json     tech Type -> frozen cost column of the house cost rule (hz_r7.cost_columns_view with
                                   the round-9 .. round-15 patches, as tools/build_refs_r11.py applies them)
    python _work\\export_meta.py
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'tools'))
CACHE = os.path.join(HERE, 'cache')


def main():
    os.chdir(TOOLS)
    sys.path.insert(0, TOOLS)
    import integrate as I
    first = I.BATCHES
    r = {}
    for b in first[:first.index('EE')]:
        r[b] = 1
    for b in first[first.index('EE'):first.index('XB')]:
        r[b] = 2
    for b in ('XB', 'XR'):
        r[b] = 0
    for a, z, n in (('OH', 'QF', 3), ('QF', 'SR', 4), ('SR', 'AN', 5), ('AN', 'TX', 6)):
        for b in first[first.index(a):first.index(z)]:
            r[b] = n
    for n, L in ((7, I.R7_BATCHES), (8, I.R8_BATCHES), (9, I.R9_BATCHES), (10, I.R10_BATCHES), (11, I.R11_BATCHES),
                 (12, I.R12_BATCHES), (13, I.R13_BATCHES), (14, I.R14_BATCHES), (15, I.R15_BATCHES), (16, I.R16_BATCHES)):
        for b in L:
            r[b] = n
    for b in getattr(I, 'R161', []):
        r[b] = 16
    os.makedirs(CACHE, exist_ok=True)
    json.dump(r, io.open(os.path.join(CACHE, 'batch_round.json'), 'w', encoding='utf-8'))
    import hz_r7
    import hz_r9
    import hz_r11
    import hz_r12
    import hz_r14
    import hz_r15
    for m in (hz_r9, hz_r11, hz_r12, hz_r14, hz_r15):
        m.patch_cost_view(hz_r7)
    fc, notes = hz_r7.cost_columns_view()
    json.dump({t: v['cc'] for t, v in fc.items()}, io.open(os.path.join(CACHE, 'cost_cols.json'), 'w', encoding='utf-8'))
    print('%d batches, %d technologies with a cost column' % (len(r), len(fc)))


if __name__ == '__main__':
    main()
