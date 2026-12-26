# A DIAGNOSTIC copy of the map script: findStartingPlot logs which pass chose each capital and that plot's terrain,
# its found value and the best value among non-polar plots (scratch only, never installed).
import sys
src, dst, logp = sys.argv[1], sys.argv[2], sys.argv[3]
s = open(src).read()
a = """	if iBestPlot >= 0:
		return iBestPlot
	if len(lOpen) == 0:"""
b = """	if iBestPlot >= 0:
		pB = map.sPlot(iBestPlot % iW, iBestPlot // iW)
		sT = gc.getTerrainInfo(pB.getTerrainType()).getType()
		iNP = 0
		for j in lOpen:
			pJ = map.sPlot(j % iW, j // iW)
			if not gc.getTerrainInfo(pJ.getTerrainType()).getType() in ('TERRAIN_ICE', 'TERRAIN_PERMAFROST'):
				iV = pJ.getFoundValue(playerID)
				if iV > iNP:
					iNP = iV
		f = open(LOGP, 'a')
		f.write('value %d %s best %d bestNonPolar %d\\n' % (playerID, sT, iBestValue, iNP))
		f.close()
		return iBestPlot
	f = open(LOGP, 'a')
	f.write('fallback %d\\n' % playerID)
	f.close()
	if len(lOpen) == 0:""".replace("LOGP", repr(logp))
assert s.count(a) == 1
open(dst, 'w').write(s.replace(a, b))
