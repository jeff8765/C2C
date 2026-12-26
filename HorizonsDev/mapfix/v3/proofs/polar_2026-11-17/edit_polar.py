# No capital on polar ground (2026-11-17; the bench's S9: Hatti and Gran Colombia on ice in a 16-civ Gigantic game).
import sys
p = sys.argv[1]
raw = open(p, 'rb').read()
assert b'\r\n' not in raw
s = raw.decode('latin-1')
a = '''def findStartingPlot(argsList):
	# Capitals go on flat or hilly land of the start zone: Earth, a few plots
	# inside the ocean rim, so that nothing the DLL does around a capital can
	# reach space. One pass over the DLL's found values; if those are all zero
	# the plot farthest from the capitals already placed is taken, so this
	# always returns a plot and never loops.
	[playerID] = argsList
	geo = getGeometry()
	gc = CyGlobalContext()
	map = gc.getMap()
	iW = geo.W
	gc.getPlayer(playerID).AI_updateFoundValues(True)
	iBestValue = 0
	iBestPlot = -1
	lOpen = []
	lTaken = []
	for i in geo.startPlots:
		pPlot = map.sPlot(i % iW, i // iW)
		if pPlot.isStartingPlot():
			lTaken.append(i)
			continue
		if pPlot.isWater() or pPlot.isPeak():
			continue
		lOpen.append(i)
		iValue = pPlot.getFoundValue(playerID)
		if iValue > iBestValue:
			iBestValue = iValue
			iBestPlot = i
	if iBestPlot >= 0:
		return iBestPlot
	if len(lOpen) == 0:
		# cannot happen on a map this script made; leave it to the DLL
		return -1
	fBest = -1.0
	for i in lOpen:'''
b = '''POLAR_START_TERRAINS = ("TERRAIN_ICE", "TERRAIN_PERMAFROST")	# never a capital while anything else is open
MIN_GOOD_NEIGHBOURS = 5		# ... nor a plot with fewer non-polar, non-peak land plots among its 8 neighbours

def goodStartPlot(map, x, y, lPolar):
	"Not polar itself, and at least MIN_GOOD_NEIGHBOURS non-polar, non-peak land plots around it."
	pPlot = map.plot(x, y)
	if pPlot.getTerrainType() in lPolar:
		return False
	iGood = 0
	for dx in (-1, 0, 1):
		for dy in (-1, 0, 1):
			if dx == 0 and dy == 0:
				continue
			pN = map.plot(x + dx, y + dy)
			if pN.isNone() or pN.isWater() or pN.isPeak() or pN.getTerrainType() in lPolar:
				continue
			iGood += 1
	return iGood >= MIN_GOOD_NEIGHBOURS

def findStartingPlot(argsList):
	# Capitals go on flat or hilly land of the start zone: Earth, a few plots
	# inside the ocean rim, so that nothing the DLL does around a capital can
	# reach space. One pass over the DLL's found values; if those are all zero
	# the plot farthest from the capitals already placed is taken, so this
	# always returns a plot and never loops.
	# 2026-11-17: both passes first look only at GOOD plots (not ice or permafrost, at least five non-polar,
	# non-peak land neighbours): on a crowded Earth the DLL's found value of a polar plot can be the best one left
	# (two capitals on ice in a 16-civ Gigantic game). Only when no good plot is open, every open plot counts.
	[playerID] = argsList
	geo = getGeometry()
	gc = CyGlobalContext()
	map = gc.getMap()
	iW = geo.W
	lPolar = []
	for sTerrain in POLAR_START_TERRAINS:
		iTerrain = gc.getInfoTypeForString(sTerrain)
		if iTerrain >= 0:
			lPolar.append(iTerrain)
	gc.getPlayer(playerID).AI_updateFoundValues(True)
	lOpen = []
	lTaken = []
	for i in geo.startPlots:
		pPlot = map.sPlot(i % iW, i // iW)
		if pPlot.isStartingPlot():
			lTaken.append(i)
			continue
		if pPlot.isWater() or pPlot.isPeak():
			continue
		lOpen.append((i, pPlot.getFoundValue(playerID)))
	if len(lOpen) == 0:
		# cannot happen on a map this script made; leave it to the DLL
		return -1
	lGood = [(i, v) for (i, v) in lOpen if goodStartPlot(map, i % iW, i // iW, lPolar)]
	if len(lGood) == 0:
		lGood = lOpen
	iBestValue = 0
	iBestPlot = -1
	for (i, iValue) in lGood:
		if iValue > iBestValue:
			iBestValue = iValue
			iBestPlot = i
	if iBestPlot >= 0:
		return iBestPlot
	fBest = -1.0
	for (i, iValue) in lGood:'''
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'wb').write(s.encode('latin-1'))
print('edited', p)
