"""Exact masks for the scene painter (used by paint.py, December 2026).

Pillow rounds every corner of a polygon to whole pixels and draws hard steps; blurred a little, these steps still show as
ripples in the light along every slanted edge.  Here the coverage of every pixel is computed from the true outline.

Draw   what paint._new() returns twice (as picture and as drawing): it has Pillow's drawing methods and remembers the calls.
mask() makes the array from it, working only in the window that the drawing covers.
Coordinates are pixels, pixel i reaches from i to i + 1.  Outlines grow by GROW on every side, as Pillow's did, so that
pieces that share an edge leave no gap.
"""
import math
import numpy as np
from numba import njit

GROW = 0.4


@njit(cache=True, fastmath=True)
def _fill(a, X, Y, value, sub):
    """The inside of the closed outline X, Y (even-odd rule) into the window a: every row is sampled sub times, along the row
    the coverage is exact.  value 0 takes away."""
    h, w = a.shape
    n = len(X)
    r0, r1 = max(0, int(math.floor(Y.min()))), min(h, int(math.ceil(Y.max())))
    acc = np.zeros(w + 2, np.float64)
    xs = np.empty(n + 2, np.float64)
    act = np.empty(n, np.int64)
    inv = 1.0 / sub
    for y in range(r0, r1):
        na = 0
        for i in range(n):
            j = i + 1 if i + 1 < n else 0
            if min(Y[i], Y[j]) < y + 1 and max(Y[i], Y[j]) > y:
                act[na] = i
                na += 1
        if na < 2:
            continue
        acc[:] = 0.0
        for s in range(sub):
            yy = y + (s + 0.5) * inv
            k = 0
            for q in range(na):
                i = act[q]
                j = i + 1 if i + 1 < n else 0
                ya, yb = Y[i], Y[j]
                if (ya <= yy) != (yb <= yy):
                    v = X[i] + (yy - ya) * (X[j] - X[i]) / (yb - ya)
                    p = k
                    while p > 0 and xs[p - 1] > v:
                        xs[p] = xs[p - 1]
                        p -= 1
                    xs[p] = v
                    k += 1
            for q in range(0, k - 1, 2):
                xa, xb = min(max(xs[q], 0.0), float(w)), min(max(xs[q + 1], 0.0), float(w))
                if xb <= xa:
                    continue
                i = int(xa)
                acc[i] += i + 1 - xa
                acc[i + 1] += xa - i
                i = int(xb)
                acc[i] -= i + 1 - xb
                acc[i + 1] -= xb - i
        run = 0.0
        for x in range(w):
            run += acc[x]
            c = min(1.0, run * inv)
            if c > 1e-6:
                if value > 0:
                    if c * value > a[y, x]:
                        a[y, x] = c * value
                elif 1 - c < a[y, x]:
                    a[y, x] = 1 - c


@njit(cache=True, fastmath=True)
def _stroke(a, X, Y, r, caps, value):
    """A line of half width r through the points: round joints, ends round (caps) or cut straight."""
    h, w = a.shape
    n = len(X)
    R = r + 0.5
    for i in range(max(1, n - 1)):
        j = min(i + 1, n - 1)
        x0, y0 = X[i], Y[i]
        dx, dy = X[j] - x0, Y[j] - y0
        l2 = dx * dx + dy * dy
        ln = math.sqrt(l2)
        if ln < 1e-9 and not caps:
            continue
        for y in range(max(0, int(math.floor(min(y0, y0 + dy) - R))), min(h, int(math.ceil(max(y0, y0 + dy) + R)))):
            py = y + 0.5 - y0
            t0, t1 = 0.0, 1.0                        # the part of the line that can reach this row
            if abs(dy) > 1e-9:
                t0, t1 = (py - R) / dy, (py + R) / dy
                if t0 > t1:
                    t0, t1 = t1, t0
                t0, t1 = min(max(t0, 0.0), 1.0), min(max(t1, 0.0), 1.0)
            xa, xb = x0 + min(t0 * dx, t1 * dx) - R, x0 + max(t0 * dx, t1 * dx) + R
            for x in range(max(0, int(math.floor(xa))), min(w, int(math.ceil(xb)) + 1)):
                px = x + 0.5 - x0
                t = (px * dx + py * dy) / l2 if l2 > 0 else 0.0
                q = min(max(t, 0.0), 1.0)
                ex, ey = px - q * dx, py - q * dy
                c = min(1.0, R - math.sqrt(ex * ex + ey * ey))
                if not caps:
                    if i == 0:
                        c = min(c, t * ln + 0.5)
                    if j == n - 1:
                        c = min(c, (1 - t) * ln + 0.5)
                if c > 0:
                    if value > 0:
                        if c * value > a[y, x]:
                            a[y, x] = c * value
                    elif 1 - c < a[y, x]:
                        a[y, x] = 1 - c


def grown(P, g):
    """The outline P (n x 2) moved outwards by g; sharp corners are cut off at about twice that."""
    if g == 0 or len(P) < 3:
        return P
    P = P[np.hypot(*(P - np.roll(P, 1, 0)).T) > 1e-6]
    if len(P) < 3:
        return P
    x, y = P[:, 0], P[:, 1]
    s = 1.0 if (x * np.roll(y, -1) - np.roll(x, -1) * y).sum() > 0 else -1.0
    e = np.roll(P, -1, 0) - P
    e /= np.hypot(e[:, 0], e[:, 1])[:, None]
    n1 = s * np.stack([e[:, 1], -e[:, 0]], 1)        # outward normal of the edge that starts here
    n0 = np.roll(n1, 1, 0)
    k = 1.0 + (n0 * n1).sum(1)
    return P + g * (n0 + n1) / np.maximum(k, 0.45)[:, None]


def oval(cx, cy, rx, ry, a0=0.0, a1=360.0):
    n = int((10 + 9 * math.sqrt(max(rx, ry, 0.1))) * abs(a1 - a0) / 360.0) + 4
    t = np.radians(np.linspace(a0, a1, n + 1))
    if abs(a1 - a0) >= 360:
        t = t[:-1]
    return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], 1)


def _pts(xy):
    return np.asarray(xy, np.float64).reshape(-1, 2)


def _box(xy):
    (x0, y0), (x1, y1) = _pts(xy)
    if x1 < x0 or y1 < y0:
        raise ValueError('x1 must be greater than or equal to x0')       # as Pillow says it
    return float(x0), float(y0), float(x1), float(y1)


def _level(fill):
    return 0.0 if fill is None else float(fill) / 255.0


class Draw:
    """Pillow's drawing methods for one mask; nothing is drawn before mask() is called."""

    def __init__(self):
        self.ops = []                                # ('f', outline, value, growth) or ('s', points, half width, caps, value)

    def _shape(self, P, fill, outline, width):
        if fill is not None:
            self.ops.append(('f', P, _level(fill), GROW))
        if outline is not None and (fill is None or outline != fill):
            self.ops.append(('s', np.concatenate([P, P[:1]]), max(0.5, 0.5 * width), True, _level(outline)))

    def polygon(self, xy, fill=None, outline=None, width=1):
        self._shape(_pts(xy), fill, outline, width)

    def rectangle(self, xy, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        self._shape(np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), fill, outline, width)

    def ellipse(self, xy, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        w = 0.5 * width if outline is not None and fill is None else 0.0             # Pillow draws the outline inside the ellipse
        self._shape(oval((x0 + x1) / 2, (y0 + y1) / 2, max(0.0, (x1 - x0) / 2 - w), max(0.0, (y1 - y0) / 2 - w)), fill, outline, width)

    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        r = min(max(0.0, float(radius)), (x1 - x0) / 2, (y1 - y0) / 2)
        c = [(x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)]
        self._shape(np.concatenate([oval(x, y, r, r, a, a + 90) for x, y, a in c]), fill, outline, width)

    def pieslice(self, xy, start, end, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        while end < start:
            end += 360
        if end - start >= 360:
            return self.ellipse(xy, fill, outline, width)
        c = np.array([((x0 + x1) / 2, (y0 + y1) / 2)])
        self._shape(np.concatenate([c, oval(c[0, 0], c[0, 1], (x1 - x0) / 2, (y1 - y0) / 2, start, end)]), fill, outline, width)

    def chord(self, xy, start, end, fill=None, outline=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        while end < start:
            end += 360
        self._shape(oval((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, start, min(end, start + 360)), fill, outline, width)

    def arc(self, xy, start, end, fill=None, width=1):
        x0, y0, x1, y1 = _box(xy)
        while end < start:
            end += 360
        w = 0.5 * width
        P = oval((x0 + x1) / 2, (y0 + y1) / 2, max(0.0, (x1 - x0) / 2 - w), max(0.0, (y1 - y0) / 2 - w), start, min(end, start + 360))
        self.ops.append(('s', P, max(0.5, w), False, _level(fill)))

    def line(self, xy, fill=None, width=1, joint=None, caps=False):
        P = _pts(xy)
        if len(P) > 1 or caps:
            self.ops.append(('s', P, max(0.5, 0.5 * width), bool(caps), _level(fill)))

    def point(self, xy, fill=None):
        for x, y in _pts(xy):
            self.ops.append(('f', np.array([(x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)]), _level(fill), 0))


def mask(ops, H, W, sigma=0.0, gauss=None):
    """The H x W mask of what was drawn, softened by a blur of sigma pixels."""
    out = np.zeros((H, W), np.float32)
    todo, x0, y0, x1, y1 = [], 1e9, 1e9, -1e9, -1e9
    for o in ops:
        P = o[1]
        if not len(P) or not np.isfinite(P).all():
            continue
        if o[0] == 'f':
            if o[2] > 0:
                P = grown(P, o[3])
            if len(P) < 3:
                continue
            m, v = 1.0, o[2]
        else:
            m, v = o[2] + 1.0, o[4]
        todo.append((o, P))
        if v > 0:                                    # what is only taken away does not make the window bigger
            lo, hi = P.min(0) - m, P.max(0) + m
            x0, y0, x1, y1 = min(x0, lo[0]), min(y0, lo[1]), max(x1, hi[0]), max(y1, hi[1])
    if x1 <= x0:
        return out
    q = 4 * sigma + 2
    x0, y0 = int(min(W, max(0, x0 - q))), int(min(H, max(0, y0 - q)))
    x1, y1 = int(max(0, min(W, math.ceil(x1 + q)))), int(max(0, min(H, math.ceil(y1 + q))))
    if x1 - x0 < 1 or y1 - y0 < 1:
        return out
    a = np.zeros((y1 - y0, x1 - x0), np.float32)
    for o, P in todo:
        X, Y = np.ascontiguousarray(P[:, 0] - x0), np.ascontiguousarray(P[:, 1] - y0)
        if o[0] == 'f':
            _fill(a, X, Y, o[2], 16 if Y.max() - Y.min() < 160 else 8)
        else:
            _stroke(a, X, Y, o[2], o[3], o[4])
    out[y0:y1, x0:x1] = gauss(a, sigma) if sigma > 0.05 and gauss is not None else a
    return out
