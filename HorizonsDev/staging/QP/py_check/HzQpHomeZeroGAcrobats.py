from CvPythonExtensions import CyGlobalContext
def merryTurns():
	gc = CyGlobalContext()
	iTurns = 10 * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
	if iTurns > 2:
		return iTurns
	return 2
def residents(city):
	gc = CyGlobalContext()
	iCount = 0
	for szSpecialist in ['SPECIALIST_ARTIST','SPECIALIST_CELEBRITY']:
		iSpecialist = gc.getInfoTypeForString(szSpecialist)
		if iSpecialist != -1:
			iCount = iCount + city.getAddedFreeSpecialistCount(iSpecialist)
	return iCount
def isPossible(unit,plot):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return False
		if city.isDisorder() or city.isOccupation():
			return False
		if city.getHappinessTimer() > 0:
			return False
		gc = CyGlobalContext()
		iTerrain = plot.getTerrainType()
		if iTerrain == -1:
			return False
		if iTerrain not in [gc.getInfoTypeForString('TERRAIN_'+t) for t in ['CISLUNAR_SPACE','INNER_SOLAR_SYSTEM','OUTER_SOLAR_SYSTEM','TRANSNEPTUNIAN_SPACE']]:
			return False
		return True
	except:
		return False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return
		city.changeHappinessTimer(merryTurns())
		iSpecialist = CyGlobalContext().getInfoTypeForString('SPECIALIST_CELEBRITY')
		if iSpecialist != -1 and 3 > residents(city):
			city.changeFreeSpecialistCount(iSpecialist, 1)
	except:
		try:
			import traceback
			traceback.print_exc()
		except:
			pass
def getDisplay(unit,plot):
	try:
		sText = u"+" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns"
		city = plot.getPlotCity()
		if city is not None and residents(city) >= 3:
			return sText + u"; three troupes already live here, so the players move on"
		return sText + u"; the players stay on as a resident Celebrity"
	except:
		return u"a merry city"
def getAIValue(unit, plot):
	return 0
