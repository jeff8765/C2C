from CvPythonExtensions import CyGlobalContext
def merryTurns():
	gc = CyGlobalContext()
	iTurns = 10 * gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getSpeedPercent() // 100
	if iTurns > 2:
		return iTurns
	return 2
def isPossible(unit,plot):
	try:
		city = plot.getPlotCity()
		if city is None or city.getOwner() != unit.getOwner():
			return False
		if city.isDisorder() or city.isOccupation():
			return False
		if city.getHappinessTimer() > 0:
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
	except:
		try:
			import traceback
			traceback.print_exc()
		except:
			pass
def getDisplay(unit,plot):
	try:
		return u"+" + str(CyGlobalContext().getDefineINT('TEMP_HAPPY')) + u" happiness for " + str(merryTurns()) + u" turns; then the players move on to the next town"
	except:
		return u"a merry city"
def getAIValue(unit, plot):
	return 0
