# ASCII map of a save copy's sea ice (patch 13.1 g/h diagnosis): python -B seaice_ascii.py <save copy> x0 x1 y0 y1
#   #  sea ice (FEATURE_ICE on water)   ~  polar water without ice   .  other water   I  land ice   L  other land
#   (space) not an Earth terrain (space / other bodies)
import sys
sys.dont_write_bytecode = True
import render_saves as RS

plots, cities = RS.read(sys.argv[1])
x0, x1, y0, y1 = [int(v) for v in sys.argv[2:6]]
print("     " + "".join(str((x // 10) % 10) if x % 10 == 0 else " " for x in range(x0, x1 + 1)))
for y in range(y1, y0 - 1, -1):
	s = []
	for x in range(x0, x1 + 1):
		p = plots.get((x, y))
		if p is None or p['ter'] not in RS.EARTH:
			s.append(" ")
			continue
		if p['m_ePlotType'] == 3:
			if p['feat'] == "FEATURE_ICE":
				s.append("#")
			elif p['ter'].endswith("_POLAR"):
				s.append("~")
			else:
				s.append(".")
		else:
			s.append("I" if p['ter'] == "TERRAIN_ICE" else "L")
	print("%4d %s" % (y, "".join(s)))
