"""Per AI: revealed plots, cached found values (best, count over thresholds, distance), land / ownership near capital.
    python -I fv_report.py fv.json rs.json
"""
import collections
import json
import sys

F = json.load(open(sys.argv[1]))
R = json.load(open(sys.argv[2]))
plots = F['plots']
INV = 0xFFFF
bypos = {(p['m_iX'], p['m_iY']): p for p in plots}
caps = {}
ncity = collections.Counter()
cities = []
for c in R['cities']:
    ncity[c['m_eOwner']] += 1
    cities.append((c['m_iX'], c['m_iY'], c['m_eOwner']))
    if c['m_eOwner'] not in caps or c.get('m_iGameTurnFounded', 9e9) < caps[c['m_eOwner']][2]:
        caps[c['m_eOwner']] = (c['m_iX'], c['m_iY'], c.get('m_iGameTurnFounded', 0))
teamof = {int(k): v.get('m_eTeamType', int(k)) for k, v in R['players'].items()}
LAND = (1, 2, 0)  # PLOT_PEAK=0, HILLS=1, LAND=2, OCEAN=3 (C2C order: PEAK, HILLS, LAND, OCEAN)


def dist(a, b, c, d):
    return max(abs(a - c), abs(b - d))


print('player cities cap | revealed | fv>0 | inval | best fv (pos, dist) | fv>0 within 8 | land within 6: free / player0 / other / AIown')
for pid in [1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 14, 15, 16, 17, 18, 19]:
    tm = teamof.get(pid, pid)
    cx, cy, _ = caps[pid]
    rev = [p for p in plots if tm in p.get('rev', [])]
    fvs = [(p['fv'].get(str(pid), 0), p) for p in rev]
    pos = [(v, p) for v, p in fvs if 0 < v < INV]
    inval = sum(1 for v, p in fvs if v == INV)
    best = max(pos, key=lambda x: x[0]) if pos else (0, None)
    near = [(v, p) for v, p in pos if dist(p['m_iX'], p['m_iY'], cx, cy) <= 8]
    free = p0 = oth = own = 0
    capArea = bypos[(cx, cy)]['m_iArea']
    for p in plots:
        if dist(p['m_iX'], p['m_iY'], cx, cy) <= 6 and p.get('m_ePlotType', 3) in (1, 2):
            o = p.get('m_eOwner', -1)
            if o == -1:
                free += 1
            elif o == 0:
                p0 += 1
            elif o == pid:
                own += 1
            else:
                oth += 1
    bp = best[1]
    print('P%-2d %d (%d,%d) | %5d | %5d | %4d | %6d (%s,%s d%s) | %3d | %d / %d / %d / %d   top near: %s' % (
        pid, ncity[pid], cx, cy, len(rev), len(pos), inval, best[0],
        bp and bp['m_iX'], bp and bp['m_iY'], bp and dist(bp['m_iX'], bp['m_iY'], cx, cy),
        len(near), free, p0, oth, own,
        sorted([(v, p['m_iX'], p['m_iY']) for v, p in near], reverse=True)[:4]))
# distribution of found values for all AIs over all revealed plots
allv = []
for pid in [1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 13, 14, 15]:
    tm = teamof.get(pid, pid)
    allv += [p['fv'].get(str(pid), 0) for p in plots if tm in p.get('rev', []) and 0 < p['fv'].get(str(pid), 0) < INV]
allv.sort()
if allv:
    print('AI fv>0 count', len(allv), 'pct 10/50/90/max', allv[len(allv) // 10], allv[len(allv) // 2], allv[9 * len(allv) // 10], allv[-1])
