# The new Sol size ladder (2026-11-17, the user: "rescale things so that gigantic is safe, maybe in between current
# standard and giant"). Applied to the ORIGINAL revision-3 script (the .bak_gigantic copy: the earlier (50, 50) edit
# is taken back).
import sys
src, dst = sys.argv[1], sys.argv[2]
raw = open(src, 'rb').read()
assert b'\r\n' not in raw
s = raw.decode('latin-1')
reps = [
    ('the endgame is the Dyson swarm. No interstellar terrain."',
     'the endgame is the Dyson swarm. No interstellar terrain. The largest Sol map (Gigantic) is 176 x 176 plots: the '
     'game cannot show the old 216 x 216 one."'),
    ('''	# In cells of 4x4 plots. Picked so that the Earth disc of a "Standard Earth"
	# map has as many plots as a normal C2C map of the same world size (within
	# 3%; Standard: 152x152 plots in all, Earth disc ~6,300 against 96x64 = 6,144)
	# while the Sun, the Moon and the planets keep their full size.
	grid_sizes = {
		WorldSizeTypes.WORLDSIZE_DUEL:		(22, 22),
		WorldSizeTypes.WORLDSIZE_TINY:		(30, 30),
		WorldSizeTypes.WORLDSIZE_SMALL:		(34, 34),
		WorldSizeTypes.WORLDSIZE_STANDARD:	(38, 38),
		WorldSizeTypes.WORLDSIZE_LARGE:		(42, 42),
		WorldSizeTypes.WORLDSIZE_HUGE:		(46, 46),
		6:									(50, 50),
		7:									(54, 54)
	}''',
     '''	# In cells of 4x4 plots. 2026-11-17 ladder: Gigantic = 44 cells = 176 x 176 plots, the largest - the old
	# 54 cells (216 x 216) kill the exe right after map creation (a fixed-size buffer in the exe,
	# Civ4BeyondSword.exe+0x7a370) and 50 cells (200 x 200) start at 3.0 GB of the 4 GB address space. Duel
	# keeps 22 cells (88 x 88), the least that leaves the Sun, the Moon and the planets their full size; the
	# sizes between step evenly (3 or 4 cells). The old rule (the Earth disc of a "Standard Earth" map as large
	# as a normal C2C map of the same world size) now holds for Duel only; from Tiny upward the disc has about
	# 0.6 of a normal map's plots for the same number of civilizations (HorizonsDev/mapfix/v2/CHANGES.md).
	grid_sizes = {
		WorldSizeTypes.WORLDSIZE_DUEL:		(22, 22),
		WorldSizeTypes.WORLDSIZE_TINY:		(25, 25),
		WorldSizeTypes.WORLDSIZE_SMALL:		(28, 28),
		WorldSizeTypes.WORLDSIZE_STANDARD:	(31, 31),
		WorldSizeTypes.WORLDSIZE_LARGE:		(35, 35),
		WorldSizeTypes.WORLDSIZE_HUGE:		(38, 38),
		6:									(41, 41),
		7:									(44, 44)
	}'''),
    ('\t\treturn grid_sizes[eWorldSize]\n\treturn (54, 54)\n',
     '\t\treturn grid_sizes[eWorldSize]\n\treturn (44, 44)\t\t# an unknown size: Gigantic\'s grid, the largest\n'),
]
for a, b in reps:
    assert s.count(a) == 1, a[:50]
    s = s.replace(a, b)
open(dst, 'wb').write(s.encode('latin-1'))
print('written', dst)
