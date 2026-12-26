"""One-off: make kit.py / kit_extra.py independent of a square canvas (wide splash support)."""
import ast


def sub1(s, old, new, count=1):
    n = s.count(old)
    assert n == count, (old, n)
    return s.replace(old, new)


p = 'kit.py'
s = open(p, encoding='utf-8').read()
s = s.replace('np.zeros((R, R), np.float32)', 'Z()')
s = sub1(s, 'col = np.broadcast_to(base, (R, R, 3)).copy()', 'col = full3(base)')
s = sub1(s, 'gm = rect(0, horizon, 1, 1.01, 1.0)', 'gm = band(horizon, 1.01, 1.0)')
s = sub1(s, 'wm = rect(0, horizon, 1, 1.01, 1.0)', 'wm = band(horizon, 1.01, 1.0)')
s = sub1(s, 'stripes = ndi.gaussian_filter(stripes, (0.8, 5.0))', 'stripes = ndi.gaussian_filter(stripes, (0.8 * R / 384.0, 5.0 * R / 384.0))')
s = sub1(s, '    xs = np.linspace(0.05, 0.95, n) + (cv.rng.random(n) - 0.5) * jitter / n\n',
         '    nn = max(n, int(round(n * (XMAX - XMIN))))\n'
         '    xs = np.linspace(XMIN + 0.05, XMAX - 0.05, nn) + (cv.rng.random(nn) - 0.5) * jitter / n\n')
s = sub1(s, '    for _ in range(n):\n        x, y = cv.rng.random(), cv.rng.random()\n',
         '    for _ in range(int(n * (XMAX - XMIN))):\n        x, y = randx(cv.rng), cv.rng.random()\n')
s = sub1(s, '            for _ in range(5):\n                x = cv.rng.random(); y = horizon',
         '            for _ in range(int(5 * (XMAX - XMIN))):\n                x = randx(cv.rng); y = horizon')
s = sub1(s, 'm = ell(cx, cy, rx, ry) * rect(0, 0, 1, cy + 0.003)', 'm = ell(cx, cy, rx, ry) * band(-1, cy + 0.003)')
s = sub1(s, 'cab * (1 - rect(0, deck, 1, 1))', 'cab * (1 - band(deck, 2))')
s = sub1(s, 'cv.flat(rect(0, top + h * k, 1, top + h * (k + 0.11)) * body, stripe, 0.85)', 'cv.flat(band(top + h * k, top + h * (k + 0.11)) * body, stripe, 0.85)')
s = sub1(s, '* rect(0, 0, 1, top + s * 0.28))', '* band(-1, top + s * 0.28))')
s = sub1(s, 'cv.flat(rect(0, top, 1, top + s * 0.16) * body, trim, 0.9)', 'cv.flat(band(top, top + s * 0.16) * body, trim, 0.9)')
s = sub1(s, 'cv.flat(rect(0, base - s * 0.38, 1, base - s * 0.33) * body, trim, 0.9)', 'cv.flat(band(base - s * 0.38, base - s * 0.33) * body, trim, 0.9)')
s = sub1(s, 'rect(0, 0, 1, base + 0.003)', 'band(-1, base + 0.003)', 2)
# parameter names that would shadow band()
s = sub1(s, "def cylinder_hab(cv, cx, cy, s=0.5, tilt=-25, col=HULL, band=GLASS):", "def cylinder_hab(cv, cx, cy, s=0.5, tilt=-25, col=HULL, strip=GLASS):")
s = sub1(s, "    cv.over(band, rot(strips, tilt, cx, cy) * bm * 0.85)", "    cv.over(strip, rot(strips, tilt, cx, cy) * bm * 0.85)")
s = sub1(s, "def tank(cv, cx, base, s=0.2, col=STEEL, band='#e0a030'):", "def tank(cv, cx, base, s=0.2, col=STEEL, stripe='#e0a030'):")
s = sub1(s, "    cv.flat(rect(0, base - s * 0.62, 1, base - s * 0.5) * m, band, 0.85)", "    cv.flat(band(base - s * 0.62, base - s * 0.5) * m, stripe, 0.85)")
assert '(R, R' not in s, 'leftover square assumption in kit.py'
ast.parse(s)
open(p, 'w', encoding='utf-8').write(s)

p = 'kit_extra.py'
s = open(p, encoding='utf-8').read()
s = s.replace('np.zeros((R, R), np.float32)', 'Z()')
s = sub1(s, 'liq = body * rect(0, base - s * 0.42, 1, 1)', 'liq = body * band(base - s * 0.42, 2)')
s = sub1(s, '* rect(0, cy + s * 0.02, 1, 1), col, bevel=0.012, gloss=0.6)', '* band(cy + s * 0.02, 2), col, bevel=0.012, gloss=0.6)')
assert '(R, R' not in s, 'leftover square assumption in kit_extra.py'
ast.parse(s)
open(p, 'w', encoding='utf-8').write(s)
print('kits patched')
