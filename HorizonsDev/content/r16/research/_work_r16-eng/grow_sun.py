"""Read only. How big can the Sun (and its ring) get when the player's Giant / Large Earth map (164 x 164, from the
C2C_Sol v4 emulation in _work_census/giant_geo_opt1.json, which matches the save exactly per CENSUS_SWARM C3) grows by
k columns on the WEST (the Sun's side; every old x becomes x + k) - or, the same thing mirrored, if the Sun moves to
an EAST strip. Earth, cislunar space, Mercury and Venus stay; only the Sun disc is redrawn (centre on the same row).
Constraints: every plot at Chebyshev distance <= D from the disc is not cislunar / Earth-side and not Mercury / Venus /
another body (gap D + 1 to every body), and the disc + D ring + PAD plots stay inside the map. Prints the best radius."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, '..', '_work_census', 'giant_geo_opt1.json')))
N = G['n']
KIND = G['kind']
BODY = {int(k): v for k, v in G['body_of'].items()}
SUN0 = (12, 56, 5.95)   # census C4: disc x 7..17, y 51..61, centre (12, 56); SolGeometry radius 5.95 (Large Earth)
PAD = 3                 # outer / belt plots kept between the ring and the map edge (today: 2 outer + 1 belt west of it)

# blocked plots in OLD coordinates: cislunar (3) and everything Earth-side of it (0, 1, 2), every body but the Sun
blocked = set()
for i, k in enumerate(KIND):
    x, y = i % N, i // N
    if k in (0, 1, 2, 3):
        blocked.add((x, y))
    elif k == 10 and BODY.get(i) != 'SUN':
        blocked.add((x, y))


def disc(cx, cy, r):
    out = []
    R = int(math.floor(r))
    for dx in range(-R, R + 1):
        for dy in range(-R, R + 1):
            if dx * dx + dy * dy <= r * r:
                out.append((cx + dx, cy + dy))
    return out


def dilate(cells, d):
    out = set(cells)
    for _ in range(d):
        nxt = set(out)
        for (x, y) in out:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nxt.add((x + dx, y + dy))
        out = nxt
    return out


def rings(sun, depth):
    res = {}
    prev = set(sun)
    for d in range(1, depth + 1):
        cur = dilate(prev, 1)
        res[d] = list(cur - prev)
        prev = cur
    return res


# Chebyshev distance of every plot (old coordinates, x from -60) to the nearest blocked plot: 8-neighbour BFS
from collections import deque
XMIN = -60
DIST = {}
q = deque()
for p in blocked:
    DIST[p] = 0
    q.append(p)
while q:
    x, y = q.popleft()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            n = (x + dx, y + dy)
            if XMIN <= n[0] < N and 0 <= n[1] < N and n not in DIST:
                DIST[n] = DIST[(x, y)] + 1
                q.append(n)


def ok(sun, depth, k):
    for (x, y) in sun:
        if x - depth - PAD < -k or y - depth - PAD < 0 or y + depth + PAD > N - 1 or x >= N:
            return False
        if DIST.get((x, y), 0) < depth + 2:
            return False
    return True


def best(k, depth):
    top = None
    r = 3.0
    while r < 40:
        found = None
        for cx in range(-k, SUN0[0] + 6):
            sun = disc(cx, SUN0[1], r)
            if ok(sun, depth, k):
                found = (cx, sun)
                break
        if found is not None:
            rr = rings(found[1], 3)
            top = (r, found[0] + k, len(found[1]), len(rr[1]), len(rr[2]), len(rr[3]))
        r += 0.25
    return top


if __name__ == '__main__':
    print('today (k=0, as drawn): Sun r 5.95 at x 12 ->', len(disc(12, 56, 5.95)), 'plots; rings',
          [len(v) for v in rings(disc(12, 56, 5.95), 3).values()])
    for depth in (2, 3):
        for k in (0, 12, 24, 36):
            b = best(k, depth)
            if b is None:
                print('D', depth, 'k', k, 'nothing fits')
                continue
            r, cxn, ns, r1, r2, r3 = b
            print('D %d  k %2d  grid %dx%d  Sun r %.2f  centre x(new) %d  Sun plots %d  ring d1 %d  d2 %d  d3 %d  places d<=2 %d  d<=3 %d'
                  % (depth, k, N + k, N, r, cxn, ns, r1, r2, r3, r1 + r2, r1 + r2 + r3))
