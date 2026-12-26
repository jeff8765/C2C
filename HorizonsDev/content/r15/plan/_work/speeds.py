# -*- coding: utf-8 -*-
"""speeds.py - read only: game speeds of the live game (turns, speed percent, the calendar's increments)."""
import re, os
MOD = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
p = os.path.join(MOD, 'Assets', 'XML', 'GameInfo', 'CIV4GameSpeedInfo.xml')
s = open(p, encoding='utf-8', errors='replace').read()
s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
for m in re.finditer(r'<GameSpeedInfo>(.*?)</GameSpeedInfo>', s, re.S):
    b = m.group(1)
    ty = re.search(r'<Type>(.*?)</Type>', b).group(1)
    sp = re.search(r'<iSpeedPercent>(.*?)</iSpeedPercent>', b).group(1)
    incs = []
    for g in re.finditer(r'<GameTurnInfo>(.*?)</GameTurnInfo>', b, re.S):
        mth = re.search(r'<iMonthIncrement>(\d+)<', g.group(1))
        day = re.search(r'<iDayIncrement>(\d+)<', g.group(1))
        t = int(re.search(r'<iTurnsPerIncrement>(\d+)<', g.group(1)).group(1))
        d = (int(mth.group(1)) * 30 if mth else 0) + (int(day.group(1)) if day else 0)
        incs.append((d, t))
    tot = sum(t for d, t in incs)
    print('%-20s speed %4s%%  turns %5d  increments %d' % (ty, sp, tot, len(incs)))
    acc = 0
    out = []
    for d, t in incs:
        out.append('%d-%d: %.2f y/turn' % (acc, acc + t, d / 360.0))
        acc += t
    print('    ' + '; '.join(out[-5:]))
