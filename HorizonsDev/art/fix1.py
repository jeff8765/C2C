import io
p = 'kit_extra.py'
s = open(p, encoding='utf-8').read()
# wheat: lean outward (rot() is counter-clockwise for positive degrees)
old = "    for (dx, lean) in ((-0.22, -14), (0.0, 0), (0.22, 14)):"
new = "    for (dx, lean) in ((-0.2, 16), (0.0, 0), (0.2, -16)):"
assert old in s; s = s.replace(old, new)
old = "                gm = union(gm, rot(ell(x + sx * s * 0.045, y, s * 0.035, s * 0.07), sx * 28, x + sx * s * 0.045, y))"
new = "                gm = union(gm, rot(ell(x + sx * s * 0.045, y, s * 0.035, s * 0.07), -sx * 28, x + sx * s * 0.045, y))"
assert old in s; s = s.replace(old, new)
# geyser: brighter plume
old = "    cv.add(col, m * 0.55)\n    cv.over(col, blur(m, 0.01) * 0.35)"
new = "    cv.glow(m, col, 0.03, 0.5)\n    cv.over(col, np.clip(m * 1.3, 0, 1) * 0.8)"
assert old in s; s = s.replace(old, new)
# dam: rock abutments + white spillways
a = s.index("def dam(cv")
b = s.index("def amphitheatre(cv")
dam = '''def dam(cv, x0=0.08, x1=0.92, top=0.42, base=0.88, col='#bdb7aa', water='#2f7fb0', rock='#5f574c'):
    """Concrete gravity dam between rock abutments, reservoir behind, white spillways."""
    cv.over(vgrad(lighten(water, 0.3), water, top - 0.1, top + 0.05), rect(x0, top - 0.07, x1, top + 0.03, 1.0))
    m = poly([(x0 + 0.08, top), (x1 - 0.08, top), (x1 - 0.2, base), (x0 + 0.2, base)])
    cv.shape(m, col, bevel=0.03, depth=1.2)
    rm = np.zeros((R, R), np.float32)
    for i in range(1, 7):
        x = x0 + 0.08 + (x1 - x0 - 0.16) * i / 7.0
        rm = union(rm, line([(x, top + 0.02), (0.5 + (x - 0.5) * 0.7, base - 0.01)], 0.006, round_caps=False))
    cv.mul(rm * m, 0.25)
    for x in (0.43, 0.5, 0.57):
        jet = poly([(x - 0.014, top + 0.05), (x + 0.014, top + 0.05), (x + 0.03, base + 0.03), (x - 0.03, base + 0.03)], soft=2.0)
        cv.over('#ffffff', jet * 0.92)
    cv.over('#ffffff', ell(0.5, base + 0.02, 0.2, 0.035, soft=5.0) * 0.8)
    cv.shape(rect(x0 + 0.06, top - 0.025, x1 - 0.06, top + 0.012), lighten(col, 0.12), bevel=0.008)
    cv.shape(poly([(x0 - 0.05, base + 0.1), (x0 - 0.05, top - 0.12), (x0 + 0.1, top - 0.03), (x0 + 0.24, base + 0.1)], soft=1.5), rock, bevel=0.04, depth=1.3)
    cv.shape(poly([(x1 + 0.05, base + 0.1), (x1 + 0.05, top - 0.12), (x1 - 0.1, top - 0.03), (x1 - 0.24, base + 0.1)], soft=1.5), rock, bevel=0.04, depth=1.3)


'''
s = s[:a] + dam + s[b:]
open(p, 'w', encoding='utf-8').write(s)
import ast; ast.parse(s)

p = 'paint.py'
s = open(p, encoding='utf-8').read()
old = '    """Rotate a mask about (cx, cy) by deg (clockwise on screen)."""'
new = '    """Rotate a mask about (cx, cy). Positive deg = COUNTER-clockwise on screen, negative = clockwise."""'
assert old in s; s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)

p = 'ART_GUIDE.md'
s = open(p, encoding='utf-8').read()
old = "* Angles for `rot`, `arc`, `pie`: degrees, clockwise on screen, 0 = +x."
new = ("* Angles: `rot(mask, deg, cx, cy)` — positive deg turns the mask COUNTER-clockwise on screen (negative = clockwise).\n"
       "  `arc` / `pie` angles are in degrees measured clockwise on screen from +x (3 o'clock), like Pillow; e.g. the top\n"
       "  half of a circle is 180..360.")
assert old in s; s = s.replace(old, new)
open(p, 'w', encoding='utf-8').write(s)
print('patched')
