# horizons-firmament begin - the Lodes survey: round 9's resources of open space for a running game (Contrib\HzFirmament.py)
######## HORIZONS FIRMAMENT: THE LODES SURVEY ########
# The DLL looks these functions up by name in this module. Each imports HzFirmament lazily; HzFirmament catches its
# own errors, and nothing can leave these functions. If the module cannot be imported or fails, the survey
# (EVENTTRIGGER_HZ_LODES_SURVEY, EVENT_HZ_LODES_SURVEY_1 / _2) is not possible, nothing is placed and the help text
# is empty.
def hzFirmamentCanSurvey(argsList):
	try:
		import HzFirmament
		return HzFirmament.canSurvey(argsList)
	except:
		return False

def hzFirmamentCanSend(argsList):
	try:
		import HzFirmament
		return HzFirmament.canSend(argsList)
	except:
		return False

def hzFirmamentDoSurvey(argsList):
	try:
		import HzFirmament
		HzFirmament.doSurvey(argsList)
	except:
		pass

def hzFirmamentSurveyHelp(argsList):
	try:
		import HzFirmament
		return HzFirmament.getSurveyHelp(argsList)
	except:
		return u""
# horizons-firmament end
