from CvPythonExtensions import CyGlobalContext
def merryTurns():
	gc = CyGlobalContext()
	iTurns = 10 * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
	if iTurns > 2:
		return iTurns
	return 2
def showCulture():
	gc = CyGlobalContext()
	return 2800 * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
def isPossible(unit,plot):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() == unit.getOwner():
			return False
		if city.isNPC() or city.isDisorder() or city.isOccupation():
			return False
		if city.getHappinessTimer() > 0:
			return False
		if CyGlobalContext().getTeam(unit.getTeam()).isAtWarWith(city.getTeam()):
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
		if city is None or city.getOwner() == unit.getOwner():
			return
		iHost = city.getOwner()
		iGuest = unit.getOwner()
		city.changeCulture(iHost, showCulture(), True)
		city.changeHappinessTimer(merryTurns())
		host = CyGlobalContext().getPlayer(iHost)
		if 1 > host.AI_getAttitudeExtra(iGuest):
			host.AI_changeAttitudeExtra(iGuest, 1)
	except:
		try:
			import traceback
			traceback.print_exc()
		except:
			pass
def getDisplay(unit,plot):
	try:
		sText = u"the host city gains " + str(showCulture()) + u" culture and +" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns"
		city = plot.getPlotCity()
		if city is not None and CyGlobalContext().getPlayer(city.getOwner()).AI_getAttitudeExtra(unit.getOwner()) >= 1:
			return sText + u"; shows cannot raise its ruler's opinion of you any further"
		return sText + u"; its ruler's opinion of you rises by 1"
	except:
		return u"the host city celebrates"
def getAIValue(unit, plot):
	return 0
