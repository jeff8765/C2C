# Scenario for the bench hook (Python 2.4), 2026-11-20: did the game load the tech gate of the influenza event
# (tools\flu_gate.py)?  One line at the first turn:
#   FLU first=<first listed tech> last=<67th listed tech> weight=<iWeight> era_of_first=<era>
from CvPythonExtensions import *

GC = CyGlobalContext()
DONE = [0]


def onTurn(iTurn):
	if DONE[0]:
		return
	DONE[0] = 1
	iTrig = GC.getInfoTypeForString("EVENTTRIGGER_INFLUENZA")
	info = GC.getEventTriggerInfo(iTrig)
	iFirst = info.getPrereqOrTechs(0)
	iLast = info.getPrereqOrTechs(66)
	szEra = GC.getEraInfo(GC.getTechInfo(iFirst).getEra()).getType()
	log("FLU trigger=%d first=%s last=%s era_of_first=%s" % (
		iTrig, GC.getTechInfo(iFirst).getType(), GC.getTechInfo(iLast).getType(), szEra))
