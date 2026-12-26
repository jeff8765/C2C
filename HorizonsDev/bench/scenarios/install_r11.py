# Scenario for the bench hook (Python 2.4, tabs): proof of the REAL round-11 install (install engineer, 2026-11-29).
# A new game (player 0 human, turn 0), the game window kept BEHIND the player's windows (bgguard); no pictures.
#   LANGV2  the 18 CIVICOPTION_LANGUAGE civics as the game holds them (gold / research CommerceModifiers) against
#           decision 22's final ladder; every rung (ordered by technology column) a step up in gold and research
#   AIR     the six air units of decision 31: no free SENTRY / INTERCEPTION promotion in their info, every free
#           promotion they still list is held by a unit made with initUnit; the three squadrons' interception chance
#           (read from the engine's own unit help text, TXT_KEY_UNITHELP_INTERCEPT_AIRCRAFT) = their clone's + 10
#   FA      the Foreign Advisor, Info tab, opened by script (CvScreensInterface.showForeignAdvisorScreen) at the
#           run's screen width: no exception; the installed CvForeignAdvisor.py holds LG's "(iCivicOptions + 6)"
from CvPythonExtensions import *
import os
import re
GC = CyGlobalContext()
_D = os.path.dirname(cfg["scenario"])
execfile(os.path.join(_D, "grandeur_lib.py"), globals())
IX = {"err": []}

LADDER = [("CIVIC_NONVERBAL", 0, 0), ("CIVIC_NATIVE_LANGUAGE", 6, 6), ("CIVIC_TRADE_LANGUAGE", 13, 13),
	("CIVIC_INTERPRETERS", 19, 19), ("CIVIC_HZ_SACRED_LANGUAGE", 22, 23), ("CIVIC_HZ_VERNACULAR", 25, 26),
	("CIVIC_HZ_STANDARD_TONGUE", 28, 29), ("CIVIC_HZ_LANGUAGE_ACADEMIES", 31, 32), ("CIVIC_CODIFIED", 34, 35),
	("CIVIC_HZ_AUXILIARY_LANGUAGE", 38, 38), ("CIVIC_WORLD_LANGUAGE", 44, 44), ("CIVIC_HZ_MULTILINGUALISM", 47, 47),
	("CIVIC_HZ_MACHINE_AIDED_TRANSLATION", 50, 50), ("CIVIC_HZ_PLAIN_LANGUAGE", 53, 53),
	("CIVIC_UNIVERSAL_TRANSLATOR", 61, 61), ("CIVIC_TELEPATHIC", 70, 70), ("CIVIC_HZ_HABITAT_CREOLES", 76, 80),
	("CIVIC_XENOSEMIOTIC", 82, 90)]
RECON = ["UNIT_HZ_STRATOSPHERIC_BALLOON", "UNIT_HZ_HIGH_ALTITUDE_PSEUDO_SATELLITE", "UNIT_HZ_SCRAMJET_RECON_DRONE"]
SQUAD = [("UNIT_HZ_LAFAYETTE_ESCADRILLE", "UNIT_EARLY_FIGHTER"), ("UNIT_HZ_FLYING_TIGERS", "UNIT_P51_MUSTANG"),
	("UNIT_HZ_NO_303_SQUADRON", "UNIT_P51_MUSTANG")]


def ilog(s):
	log("R11 " + s)


def ty(kind, name):
	return GC.getInfoTypeForString(name)


def langCheck():
	o = GC.getInfoTypeForString("CIVICOPTION_LANGUAGE")
	have = []
	for i in xrange(GC.getNumCivicInfos()):
		c = GC.getCivicInfo(i)
		if c.getCivicOptionType() == o:
			t = c.getTechPrereq()
			col = -1
			if t >= 0:
				col = GC.getTechInfo(t).getGridX()
			have.append((col, c.getType(), c.getCommerceModifier(0), c.getCommerceModifier(1)))
	have.sort()
	ilog("LANGV2 in the game (column, civic, gold / research): " + "; ".join(["%d %s %d/%d" % h for h in have]))
	want = {}
	for name, g, r in LADDER:
		want[name] = (g, r)
	wrong = []
	for col, name, g, r in have:
		if not want.has_key(name):
			wrong.append("%s not in decision 22" % name)
		elif want[name] != (g, r):
			wrong.append("%s %d/%d, decision 22 %d/%d" % (name, g, r, want[name][0], want[name][1]))
	names = [h[1] for h in have]
	for name, g, r in LADDER:
		if name not in names:
			wrong.append("%s missing" % name)
	check("LANGV2", not wrong and len(have) == 18, "%d language civics; every gold / research = decision 22 %s" % (len(have), wrong))
	steps = []
	for k in xrange(1, len(have)):
		a = have[k - 1]
		b = have[k]
		if not (b[2] > a[2] and b[3] > a[3]):
			steps.append("%s %d/%d -> %s %d/%d" % (a[1], a[2], a[3], b[1], b[2], b[3]))
	check("LANGUP", not steps, "the ladder by technology column: every rung a step up in gold AND research %s" % steps)


def interception(iUnit):
	s = CyGameTextMgr().getUnitHelp(iUnit, True, False, False, None)
	m = re.search(r"Intercept Aircraft \((\d+)", s)
	if m is None:
		return 0
	return int(m.group(1))


def airCheck():
	pl = GC.getPlayer(0)
	city = None
	for c in list(pl.cities()):
		city = c
		break
	if city is None:
		sp = pl.getStartingPlot()
		x, y = sp.getX(), sp.getY()
	else:
		x, y = city.getX(), city.getY()
	nP = GC.getNumPromotionInfos()
	bad = []
	held = []
	for name in RECON + [s[0] for s in SQUAD]:
		iU = GC.getInfoTypeForString(name)
		if iU < 0:
			bad.append("%s missing" % name)
			continue
		ui = GC.getUnitInfo(iU)
		fps = [GC.getPromotionInfo(p).getType() for p in xrange(nP) if ui.getFreePromotions(p)]
		for p in fps:
			if p.find("SENTRY") >= 0 or p.find("INTERCEPTION") >= 0:
				bad.append("%s still lists %s" % (name, p))
		u = pl.initUnit(iU, x, y, UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH)
		if u is None:
			bad.append("%s: initUnit failed" % name)
			continue
		lack = [p for p in fps if not u.isHasPromotion(GC.getInfoTypeForString(p))]
		if lack:
			bad.append("%s lacks %s" % (name, lack))
		held.append("%s free %s" % (name.replace("UNIT_HZ_", ""), fps or "none"))
		u.kill(False, -1)
	check("AIRFP", not bad, "six air units: no SENTRY / INTERCEPTION free promotion listed, all listed ones held at creation (%s) %s" % ("; ".join(held), bad))
	res = []
	wrong = []
	for name, clone in SQUAD:
		a = interception(GC.getInfoTypeForString(name))
		b = interception(GC.getInfoTypeForString(clone))
		res.append("%s %d (clone %s %d)" % (name.replace("UNIT_HZ_", ""), a, clone.replace("UNIT_", ""), b))
		if a != b + 10 or b <= 0:
			wrong.append(res[-1])
	check("AIRIC", not wrong, "interception chance in the engine's unit help: %s %s" % ("; ".join(res), wrong))


def faFile():
	import CvForeignAdvisor
	p = CvForeignAdvisor.__file__
	if p[-1:] in ("c", "o"):
		p = p[:-1]
	if not os.path.isabs(p):   # the module path is relative to the MOD folder (r11i_fa: 'assets/python\\screens\\...')
		p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(_D))), p)
	txt = open(p, "r").read()
	check("FAFILE", txt.find("(xRes - 46) // (iCivicOptions + 6)") >= 0 and txt.find("(iCivicOptions + 5)") < 0,
		"the loaded CvForeignAdvisor.py (%s) holds LG's step (iCivicOptions + 6)" % p)


def faOpen():
	import CvScreensInterface
	import CvScreenEnums
	fa = CvScreensInterface.screenMap[CvScreenEnums.FOREIGN_ADVISOR]
	IX["fa0"] = fa.iTab
	fa.iTab = 4
	try:
		CvScreensInterface.showForeignAdvisorScreen([-1])
		IX["faok"] = True
	except:
		fail("R11 FA open")
		IX["err"].append("open")


def faState():
	import CvScreensInterface
	import CvScreenEnums
	fa = CvScreensInterface.screenMap[CvScreenEnums.FOREIGN_ADVISOR]
	try:
		xr = fa.xRes
		n = GC.getNumCivicOptionInfos()
		ilog("FA xRes %d, iResID %d, iTab %d, civic categories %d, step by LG's formula %d" % (xr, fa.iResID, fa.iTab, n,
			min([64, 56, 48][2 - fa.iResID] + 8, max(24, (xr - 46) // (n + 6)))))
	except:
		fail("R11 FA state")
		IX["err"].append("state")


def faClose():
	import CvScreensInterface
	import CvScreenEnums
	fa = CvScreensInterface.screenMap[CvScreenEnums.FOREIGN_ADVISOR]
	try:
		fa.getScreen().hideScreen()
	except:
		fail("R11 FA close")
		IX["err"].append("close")
	fa.iTab = IX.get("fa0", 0)


def faVerdict():
	check("FA", IX.get("faok") and not IX["err"], "Foreign Advisor Info tab opened, drawn and closed by script without an exception %s" % IX["err"])


def onStart():
	try:
		run("LANGV2", langCheck)
		run("AIR", airCheck)
		run("FAFILE", faFile)
	except:
		fail("install_r11")
	wait(float(cfg.get("scn_wait", "8")))
	do(faOpen)
	wait(4)
	do(faState)
	do(faClose)
	wait(2)
	do(faVerdict)
	do(run, "LOAD", pyErrCheck, "END")
	do(summary)
	then_finish("install_r11 done")
