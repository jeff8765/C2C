# -*- coding: utf-8 -*-
"""look_tile - an uneven mixture of six looks for the ground covers of the terraformed worlds (2026-12-24).

Until then a stage feature had the look "plot index modulo 3" (DECISIONS_R12 21): the same lake in every third tile showed as rows, like wallpaper (game
pictures of run v3base2). LOOK_TILE of gen_kp.py is the result of this program: 12 x 12 digits 0..5, laid side by side over the map. Asked of it:
  * equal digits never touch, not even at a corner, and seldom stand two tiles apart;
  * the same for "digit modulo 3" (features with three looks) as far as three looks allow it;
  * odd and even digits (basins: lakes and meadows) mix without clumps and without a chessboard;
  * no rhythm: whatever the shift, about the same number of tiles meets its like (flat autocorrelation).

    python look_tile.py [seconds] [seed]      prints the best tile found and its figures; put it into gen_kp.py by hand
    python look_tile.py show DIGITS           the figures of a tile"""
import sys
import time

import numpy as np

N = 12
SHIFTS = [(dx, dy) for dy in range(0, N // 2 + 1) for dx in range(-(N // 2) + 1, N // 2 + 1) if dy > 0 or dx > 0]
RING = np.array([max(abs(a), abs(b)) for a, b in SHIFTS])
SIDE = np.array([abs(a) + abs(b) == 1 for a, b in SHIFTS])


IY, IX = np.array([dy % N for dx, dy in SHIFTS]), np.array([dx % N for dx, dy in SHIFTS])
DIGITS = np.arange(6)[:, None, None]


def counts(t):
    """for every shift: how many cells meet the same digit, the same digit modulo 3, the same parity (by Fourier transform, all shifts at once)"""
    F = np.fft.rfft2(t == DIGITS)
    P = np.stack([(np.abs(F) ** 2).sum(0), (np.abs(F[:3] + F[3:]) ** 2).sum(0), (np.abs(F[:2] + F[2:4] + F[4:]) ** 2).sum(0)])
    q = np.fft.irfft2(P, s=(N, N))
    return np.rint(q[:, IY, IX])


def energy(t):
    a, b, c = counts(t)
    e = 30.0 * a[RING == 1].sum() + 1.2 * a[RING == 2].sum() + 0.10 * (np.maximum(a[RING > 2] - 26, 0) ** 2).sum()
    e += 2.0 * b[SIDE].sum() + 0.8 * b[(RING == 1) & ~SIDE].sum() + 0.05 * (np.maximum(b[RING > 1] - 50, 0) ** 2).sum()
    e += 0.03 * ((c - 72) ** 2).sum()
    return e


def figures(t):
    a, b, c = counts(t)
    print('equal looks side by side or corner to corner: %d; two tiles apart: %d of %d' % (a[RING == 1].sum(), a[RING == 2].sum(), 144 * (RING == 2).sum()))
    print('three looks: equal side by side %d of 288, corner to corner %d of 288' % (b[SIDE].sum(), b[(RING == 1) & ~SIDE].sum()))
    print('lake beside lake or meadow beside meadow: %s of 144 to the east / north (chance: 72)' % [int(x) for x in c[SIDE]])
    print('strongest rhythm (chance: 24, 48, 72): six looks %d, three looks %d, lakes %d..%d' % (a[RING > 2].max(), b[RING > 1].max(), c.min(), c.max()))
    for r in t:
        print('    ' + ''.join(str(x) for x in r) + '    ' + ''.join('o.'[x % 2] for x in r) * 2)


def search(seconds, seed):
    rng = np.random.default_rng(seed)
    t = rng.permutation(np.repeat(np.arange(6), 24)).reshape(N, N)
    e, best, end, k = energy(t), None, time.time() + seconds, 0
    t0 = time.time()
    while time.time() < end:
        hot = 6.0 * (0.02 ** ((time.time() - t0) / seconds))
        for _ in range(40):
            i, j = rng.integers(N, size=2), rng.integers(N, size=2)
            if t[tuple(i)] == t[tuple(j)]:
                continue
            t[tuple(i)], t[tuple(j)] = t[tuple(j)], t[tuple(i)]
            f = energy(t)
            k += 1
            if f <= e or rng.random() < np.exp((e - f) / hot):
                e = f
                if best is None or e < best[0]:
                    best = (e, t.copy())
            else:
                t[tuple(i)], t[tuple(j)] = t[tuple(j)], t[tuple(i)]
    print('%d steps, energy %.1f' % (k, best[0]))
    return best[1]


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['show']:
        T = np.array([int(x) for x in a[1]]).reshape(N, N)
    else:
        T = search(float(a[0]) if a else 50.0, int(a[1]) if len(a) > 1 else 1)
    figures(T)
    print(''.join(str(x) for x in T.ravel()))
