from CvPythonExtensions import CyGlobalContext
def isPossible(unit,plot):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return False
		if city.isDisorder() or city.isOccupation():
			return False
		if city.foodConsumption(False, 10) > city.getYieldRate(0):
			return False
		iTerrain = plot.getTerrainType()
		if iTerrain == -1:
			return False
		gc = CyGlobalContext()
		return iTerrain in [gc.getInfoTypeForString('TERRAIN_'+t) for t in ['CISLUNAR_SPACE','INNER_SOLAR_SYSTEM','OUTER_SOLAR_SYSTEM','TRANSNEPTUNIAN_SPACE']]
	except:
		return False
def getDisplay(unit,plot):
	return u"10 population settle in this orbital city"
def getAIValue(unit, plot):
	return 500
