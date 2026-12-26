"""Read only. Shape (a): the map grows by k columns on the EAST (old x, y stay); the Sun is redrawn in the widened east
band (any row), the old Sun disc becomes inner-system space. Same constraints as grow_sun.py (ring depth D free of
cislunar / Earth / every other body incl. Mars and the giants with one more step; PAD plots to the map edges)."""
import json
import math
import os
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, '..', '_work_census', 'giant_geo_opt1.json')))
N = G['n']
KIND = G['kind']
BODY = {int(k): v for k, v in G['body_of'].items()}
PAD = 3
XMAX = N + 60

blocked = set()
for i, k in enumerate(KIND):
    x, y = i % N, i // N
    if k in (0, 1, 2, 3) or (k == 10 and BODY.get(i) != 'SUN'):
        blocked.add((x, y))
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
            if 0 <= n[0] < XMAX and 0 <= n[1] < N and n not in DIST:
                DIST[n] = DIST[(x, y)] + 1
                q.append(n)


def disc(cx, cy, r):
    R = int(math.floor(r))
    return [(cx + dx, cy + dy) for dx in range(-R, R + 1) for dy in range(-R, R + 1) if dx * dx + dy * dy <= r * r]


def rings(sun, depth):
    res = {}
    prev = set(sun)
    for d in range(1, depth + 1):
        cur = set(prev)
        for (x, y) in prev:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    cur.add((x + dx, y + dy))
        res[d] = list(cur - prev)
        prev = cur
    return res


def ok(sun, depth, k):
    W = N + k
    for (x, y) in sun:
        if x + depth + PAD > W - 1 or y - depth - PAD < 0 or y + depth + PAD > N - 1:
            return False
        if DIST.get((x, y), 99) < depth + 2:
            return False
    return True


def best(k, depth):
    import numpy as np
    W = N + k
    bad = []
    for x in range(-2, W + 2):
        for y in range(-2, N + 2):
            if x + depth + PAD > W - 1 or y - depth - PAD < 0 or y + depth + PAD > N - 1 or DIST.get((x, y), 99) < depth + 2:
                bad.append((x, y))
    B = np.array(bad, dtype=float)
    top = None
    for cy in range(depth + PAD, N - depth - PAD):
        for cx in range(N // 2, W):
            d2 = (B[:, 0] - cx) ** 2 + (B[:, 1] - cy) ** 2
            m = d2.min()
            r = math.sqrt(m) - 1e-6
            if top is None or r > top[0]:
                top = (r, cx, cy)
    r, cx, cy = top
    r = math.floor(r * 4) / 4.0
    sun = disc(cx, cy, r)
    rr = rings(sun, 3)
    return (r, cx, cy, len(sun), len(rr[1]), len(rr[2]), len(rr[3]))


for depth in (2,):
    for k in (0, 12, 24, 36):
        b = best(k, depth)
        if b is None:
            print('D', depth, 'k', k, 'nothing fits')
            continue
        r, cx, cy, ns, r1, r2, r3 = b
        print('EAST D %d k %2d grid %dx%d  Sun r %.2f centre (%d,%d)  Sun plots %d  ring d1 %d d2 %d d3 %d  places d<=2 %d'
              % (depth, k, N + k, N, r, cx, cy, ns, r1, r2, r3, r1 + r2))
