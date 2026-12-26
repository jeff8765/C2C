from CvPythonExtensions import CyGlobalContext
def isPossible(unit,plot):
	try:
		gc = CyGlobalContext()
		iTerrain = plot.getTerrainType()
		if iTerrain == -1:
			return False
		if iTerrain not in [gc.getInfoTypeForString('TERRAIN_'+t) for t in ['CISLUNAR_SPACE','INNER_SOLAR_SYSTEM','OUTER_SOLAR_SYSTEM','TRANSNEPTUNIAN_SPACE']]:
			return False
		return gc.getPlayer(unit.getOwner()).canFound(plot.getX(),plot.getY())
	except:
		return False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
	try:
		gc = CyGlobalContext()
		player = gc.getPlayer(unit.getOwner())
		iCities = player.getNumCities()
		player.found(plot.getX(),plot.getY())
		city = plot.getPlotCity()
		if city is None or player.getNumCities() == iCities or city.getOwner() != unit.getOwner():
			return
		if 100 > city.getPopulation():
			city.setPopulation(100)
		for szBuilding in ['BUILDING_HZ_BERNAL_SPHERE','BUILDING_HZ_STANFORD_TORUS','BUILDING_HZ_SLAG_SHIELD_SHELL','BUILDING_HZ_RADIATOR_VANE_ARRAY','BUILDING_HZ_CYLINDER_ARCHIPELAGO','BUILDING_HZ_COMET_CISTERN','BUILDING_HZ_SPINDLE_WORKSHOPS','BUILDING_HZ_RING_COLLEGES','BUILDING_HZ_RING_BAZAAR','BUILDING_HZ_ZERO_G_ASSEMBLY_HALLS','BUILDING_HZ_FREEFALL_INSTITUTES','BUILDING_HZ_INTER_HABITAT_EXCHANGE']:
			iBuilding = gc.getInfoTypeForString(szBuilding)
			if iBuilding != -1 and not city.hasBuilding(iBuilding):
				city.changeHasBuilding(iBuilding, True)
	except:
		try:
			import traceback
			traceback.print_exc()
		except:
			pass
def getDisplay(unit,plot):
	return u"an orbital city with 100 population and twelve habitat buildings"
def getAIValue(unit, plot):
	return 1
