from CvPythonExtensions import CyGlobalContext, CyInterface, CyTranslator
def feastTurns():
	gc = CyGlobalContext()
	iTurns = 20 * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
	if iTurns > 2:
		return iTurns
	return 2
def news(iOwner, city):
	gc = CyGlobalContext()
	tr = CyTranslator()
	sText = tr.getText('TXT_KEY_HZ_AX_DEPARTURE_NEWS', (gc.getPlayer(iOwner).getCivilizationAdjective(0), tr.getText('TXT_KEY_UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR', ()), city.getName(), 40, u"Teegarden's Star", u"12.5", 420))
	iColor = gc.getInfoTypeForString('COLOR_HIGHLIGHT_TEXT')
	for i in range(gc.getMAX_PC_PLAYERS()):
		if i != iOwner and gc.getPlayer(i).isAlive():
			CyInterface().addMessage(i, False, 16, sText, None, 0, None, iColor, city.getX(), city.getY(), False, False)
def isPossible(unit,plot):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return False
		if city.isDisorder() or city.isOccupation():
			return False
		iYard = CyGlobalContext().getInfoTypeForString('BUILDING_HZ_WORLDSHIP_YARD')
		if iYard == -1 or not city.hasBuilding(iYard):
			return False
		return city.getPopulation() - 40 >= 100
	except:
		return False
def doOutcome(unit,plot,eDefPlayer, eDefUnitType):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return
		if 100 > city.getPopulation() - 40:
			return
		city.changePopulation(-40)
		iHalf = city.growthThreshold() // 2
		if city.getFood() > iHalf:
			city.setFood(iHalf)
		iHall = CyGlobalContext().getInfoTypeForString('BUILDING_HZ_DEPARTURE_TEEGARDENS_STAR')
		if iHall != -1 and not city.hasBuilding(iHall):
			city.changeHasBuilding(iHall, True)
		city.changeHappinessTimer(feastTurns())
		news(unit.getOwner(), city)
	except:
		try:
			import traceback
			traceback.print_exc()
		except:
			pass
def getDisplay(unit,plot):
	try:
		return u"40 citizens leave for Teegarden's Star for good (100 must stay); the Teegarden's Star Departure Hall rises here; +1 happiness for " + str(feastTurns()) + u" turns; every civilization hears the news"
	except:
		return u"40 citizens leave for Teegarden's Star for good"
def getAIValue(unit, plot):
	return 0
