# -*- coding: ascii -*-
"""Capstone pass helper (read only): value parts of a batch's capstone and the counting-copies bar.
   python cap_parts.py <B> [<B> ...]"""
import io, os, re, sys, contextlib
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.dirname(os.path.dirname(HERE))
TOOLS = os.path.join(os.path.dirname(STAGING), 'tools')
sys.path.insert(0, TOOLS)
import cost_r14 as C  # noqa: E402
W = C.W

for B in sys.argv[1:]:
    folder = os.path.join(STAGING, B)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        C.check(folder)
    out = buf.getvalue()
    m = re.search(r'(BUILDING_HZ_CAPSTONE_\w+)\s+inclusive bar 1\.5 x ([\d.]+).*?value ([\d.]+);.*?counting copies: inv (\d+), '
                  r'bar ([\d.]+), ratio ([\d.]+)', out)
    t, tgt, v, inv, bar, r = m.groups()
    mine = C.staged_buildings([folder])
    k = mine[t][0]
    era = C.tech_info(W.text(k.get('PrereqTech')))[2]
    e = W.era_index(era)
    v2, parts = W.value(k, e)
    bar = float(bar)
    print('%s %s era %s (%d) U %.1f B %d space %s | value %.1f bar %.1f ratio %s -> need %.1f..%.1f (+%.1f to 1.07)'
          % (B, t, era, e, W.U[e], W.B[e], W.is_space(k), v2, bar, r, bar, 1.15 * bar, 1.07 * bar - v2))
    for p, x in sorted(parts.items(), key=lambda a: -a[1]):
        print('     %-32s %7.1f' % (p, x))
    print('     levers: GBEC +1 gold 4.8 / research 6.0 / culture 3.6 per type; CommerceModifiers 1 pct gold %.2f '
          'research %.2f; YieldModifiers 1 pct prod %.2f; flat gold %.1f research %.1f; happy %.2f; GP point %.2f; '
          'trade route %.2f' % (0.8 * W.B[e] * 0.007, W.B[e] * 0.007, W.W[1] * W.B[e] / 100.0, 0.8, 1.0,
                                0.7 * W.U[e], 0.5 * W.U[e], 0.6 * W.U[e]))
