# Scenario for the bench hook (Python 2.4, tabs): the foreground picture session of 2026-12-06 (decision 23), r14-bench.
# An INTERACTIVE driver: every 0.4 s onUpdate() runs the newest command files <outdir>\cmd\NNN.py (exec in this
# namespace) and writes NNN.out (OK / ERR + traceback, then the say() lines). Pictures: shot() of shotlib (bench.py's
# ShotServer); mouse input from outside (r11tools\click11.py, guarded: the bench's own game window only).
# Paper: content/r15/PICTURES_R15.md.
from CvPythonExtensions import *
import os
import time
import traceback
import CvScreenEnums
execfile(cfg.get("scn_lib", ""), globals())
CMD = os.path.join(outdir, "cmd")
PC = {"t": 0.0, "say": []}


def note(s):
	log("R15P " + s)


def say(s):
	PC["say"].append(str(s))


def onStart():
	try:
		if not os.path.isdir(CMD):
			os.makedirs(CMD)
		pl = GC.getPlayer(0)
		if pl.getNumCities() == 0:
			sp = pl.getStartingPlot()
			pl.initCity(sp.getX(), sp.getY())
			for u in pl.units():
				if u.isFound():
					u.setActivityType(ActivityTypes.ACTIVITY_SLEEP)
		note("START turn %d cities %d res" % (GC.getGame().getGameTurn(), pl.getNumCities()))
	except:
		fail("R15P start")
	note("PIC READY")


def onUpdate():
	t = time.clock()
	if t - PC["t"] < 0.4:
		return
	PC["t"] = t
	try:
		names = [f for f in os.listdir(CMD) if f.endswith(".py")]
	except:
		return
	names.sort()
	for f in names:
		p = os.path.join(CMD, f)
		try:
			src = open(p).read().replace("\r\n", "\n")
			os.rename(p, p + ".run")
		except:
			continue
		PC["say"] = []
		st = "OK"
		try:
			exec compile(src + "\n", f, "exec") in globals()
		except:
			st = "ERR\n" + traceback.format_exc()
		o = open(p[:-3] + ".out", "w")
		o.write(st + "\n" + "\n".join(PC["say"]) + "\n")
		o.close()
		note("CMD %s %s" % (f, st.split("\n")[0]))


# ------------------------------------------------------------------------------------------------ helpers for commands


def res():
	import ScreenResolution as SR
	return SR.x, SR.y


def frac(x, y):
	X, Y = res()
	return "%.4f %.4f" % (float(x) / (X - 1), float(y) / (Y - 1))


def tabOpen():
	import HzHistory
	HzHistory.show()
	s = HzHistory.screen()
	s.tab = 3
	s.drawTabs()
	s.drawPage()
	return s


def tabRedraw():
	import HzHistory
	s = HzHistory.screen()
	s.drawPage()
	return s


def tabGeom():
	"""Click points (fractions of the client area) of the Voyages page: rows, stars, give cells, close."""
	import HzVoyagesScreen as VS
	L = VS.LAST.get("layout")
	out = {}
	if not L:
		return out
	lh = L["lh"]
	tx, ty, tw = L["table"]
	xs = []
	x = tx
	iGive = -1
	for k in range(len(VS.COLUMNS)):
		w = tw * VS.COLUMNS[k][1] // 100
		xs.append((x, w))
		if VS.COLUMNS[k][0] == "TXT_KEY_HZ_LO_COL_GIVES":
			iGive = k
		x += w
	rows = VS._state.get("rows", [])
	for i in range(len(rows)):
		y = ty + lh + 6 + i * lh + lh // 2
		out["row%d" % i] = (rows[i], frac(xs[0][0] + 24, y), (xs[0][0] + 24, y))
		if iGive >= 0:
			out["give%d" % i] = (rows[i], frac(xs[iGive][0] + 14, y), (xs[iGive][0] + 14, y))
	stars = VS._state.get("stars", [])
	boxes = VS.LAST.get("boxes", [])
	x0, y0, S = L["chart"]
	n = len(stars)
	for j in range(n):
		b = boxes[len(boxes) - n + j]
		px = x0 + b[0] + min(14, (b[2] - b[0]) // 2)
		py = y0 + b[1] + lh // 2
		out["star%d" % j] = (stars[j], frac(px, py), (px, py))
	cx, cy, cw, chh = L["card"]
	out["close"] = ("close", frac(cx + 20, cy + chh - lh - 4 + lh // 2), (cx + 20, cy + chh - lh - 4 + lh // 2))
	return out


def sayGeom():
	g = tabGeom()
	ks = g.keys()
	ks.sort()
	for k in ks:
		say("%s %s %s %s" % (k, g[k][0], g[k][1], g[k][2]))
	import HzVoyagesScreen as VS
	say("LAST %s" % dict([(k, v) for k, v in VS.LAST.items() if k not in ("boxes",)]))
	say("sel %s" % VS._state.get("sel"))


def tabClose():
	import HzHistory
	HzHistory.hide()


def quiet(fn, *a):
	"""Run fn with player 0's human seat disabled (era popups, tech splash screens are dropped for non-humans)."""
	G = GC.getGame()
	G.setAIAutoPlay(0, 1)
	try:
		r = fn(*a)
	finally:
		G.setAIAutoPlay(0, 0)
	return r


def grant(col):
	return quiet(grantTeam, GC.getPlayer(0).getTeam(), col)


def techChooser():
	import CvScreensInterface
	return CvScreensInterface.screenMap[CvScreenEnums.TECH_CHOOSER]


def techOpen():
	import CvScreensInterface
	CvScreensInterface.showTechChooser()


def techScrollCol(col):
	o = techChooser()
	o.scrollTo(col * o.xCellDist - o.minX - o.xCellDist // 3)
	say("scroll %d of max %d; xCellDist %d wCell %d" % (o.scrollOffs, o.maxX - o.xRes - o.minX, o.xCellDist, o.wCell))


def techCell(sType):
	o = techChooser()
	i = GC.getInfoTypeForString(sType)
	info = GC.getTechInfo(i)
	dy = o.yRes - 42 - 80
	ye = (dy - 10 * o.hCell) / 10
	if ye < 0:
		ye = 0
	ycd = ye + o.hCell
	ye /= 2
	iX = info.getGridX() * o.xCellDist - o.minX - o.scrollOffs
	iY = ye + ((info.getGridY() - 1) * ycd) / 2 + 29
	px = iX + o.sIcon0 // 2 + 4
	py = iY + o.hCell // 2
	say("cell %s col %d row %d at (%d,%d) icon-centre (%d,%d) frac %s" % (sType, info.getGridX(), info.getGridY(), iX, iY, px, py, frac(px, py)))
	return frac(px, py)


def techClose():
	o = techChooser()
	try:
		o.screen().hideScreen()
	except:
		pass
	try:
		o.onClose()
	except:
		pass


def wonderClose():
	import CvScreensInterface
	o = CvScreensInterface.screenMap[CvScreenEnums.WONDER_MOVIE_SCREEN]
	if hasattr(o, "screenId"):
		splash_close()


def cap():
	return GC.getPlayer(0).getCapitalCity()


def has(c, sType, b=True):
	c.changeHasBuilding(B(sType), b)
