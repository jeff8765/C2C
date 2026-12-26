# Sea levels one tier lower on the Sol map (2026-11-17, the user: "Let's lower all the sea levels a tier to allow for
# more land plots on the Sol maps."): High 33, Medium 40, Low 47, Very Low 54 percent land.
import sys
p = sys.argv[1]
raw = open(p, 'rb').read()
assert b'\r\n' not in raw
s = raw.decode('latin-1')
reps = [
    ('The largest Sol map (Gigantic) is 176 x 176 plots: the game cannot show the old 216 x 216 one."',
     'The largest Sol map (Gigantic) is 176 x 176 plots: the game cannot show the old 216 x 216 one. Sea levels on this '
     'map run one step lower than their names: more land on a small Earth."'),
    ('LAND_PERCENT = 33\t\t# land as a share of the whole Earth disc (rim included) at medium sea level\n'
     'MIN_LAND_PERCENT = 20\n'
     'MAX_LAND_PERCENT = 50\n',
     '# Land as a share of the whole Earth disc (rim included) at medium sea level, minus the sea level\'s change (very low\n'
     '# -14, low -7, medium 0, high +7). 2026-11-17 (the user: "lower all the sea levels a tier to allow for more land\n'
     '# plots"): 40 instead of 33, so every setting gives what the next lower one gave - high 33, medium 40, low 47, very\n'
     '# low 54 percent; the upper clamp was 50 and is 60, so very low really reaches 54. The ocean rim is not part of the\n'
     '# land-capable zone, so Earth stays closed by ocean at any share.\n'
     'LAND_PERCENT = 40\n'
     'MIN_LAND_PERCENT = 20\n'
     'MAX_LAND_PERCENT = 60\n'),
]
for a, b in reps:
    assert s.count(a) == 1, a[:50]
    s = s.replace(a, b)
open(p, 'wb').write(s.encode('latin-1'))
print('edited', p)
