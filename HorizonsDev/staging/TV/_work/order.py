# -*- coding: ascii -*-
"""Live tag order of CivicInfo children (merged over all core civics)."""
import live_tv as L
live = L.Live()
order = []
for t, (e, f) in live.infos('civic').items():
    if 'Modules' in f:
        continue
    prev = None
    for ch in e:
        n = L.ln(ch)
        if n is None:
            continue
        if n not in order:
            if prev is None:
                order.insert(0, n)
            else:
                order.insert(order.index(prev) + 1, n)
        prev = n
print(len(order))
line = ''
for n in order:
    if len(line) + len(n) > 150:
        print(line); line = ''
    line += "'" + n + "', "
print(line)
