r = HzSunward._peek()
c = ST['c']
best = None
for e in HzSunward.fieldLog:
    xy = HzSunward._xy(e[2])
    d = abs(xy[0] - c[0]) + abs(xy[1] - (c[1] + 9))
    if best is None or d < best[0]:
        best = (d, xy)
ST['closeAt'] = best[1]
say('close at %s' % (best[1],))
V('s5b')
