# Scenario for the bench hook (Python 2.4): r10-bench 2026-11-16, narrowing of run A's det1 FAIL (first turn already
# differs: gold 981 vs 1031, C2C.log animal spawns differ in turn 1).  Run as the det1 game with few turns:
#   bench.py run <name> timeout=3600 autorun=1 quickstart=1 WorldSize=WORLDSIZE_STANDARD ctl:fingerprint=1 turns=2
#       Era=C2C_ERA_CLASSICAL ctl:scenario=<this>
# onStart (game created, before turn 1): every plot (type, terrain, feature + variety, bonus, improvement, route, owner,
# river) -> start_plots.tsv; every player's gold / units / cities -> start_players.tsv; every unit -> start_units.tsv.
# onTurn(n): the same for players and units (turn_<n>_*.tsv).  Each file's md5 is logged ("E1DET ...").
from CvPythonExtensions import *
import os
import md5
GC = CyGlobalContext()


def wfile(name, lines):
	p = os.path.join(outdir, name)
	f = open(p, "w")
	f.write("\n".join(lines) + "\n")
	f.close()
	log("E1DET %s %d lines md5 %s" % (name, len(lines), md5.new("\n".join(lines) + "\n").hexdigest()))


def plots():
	m = GC.getMap()
	out = []
	for i in range(m.numPlots()):
		p = m.plotByIndex(i)
		out.append("%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d\t%d" % (p.getX(), p.getY(), int(p.getPlotType()), p.getTerrainType(),
			p.getFeatureType(), p.getFeatureVariety(), p.getBonusType(-1), p.getImprovementType(), p.getRouteType(), p.getOwner(),
			int(p.isNOfRiver()), int(p.isWOfRiver())))
	return out


def players():
	out = []
	for i in range(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if pl.isAlive():
			out.append("%d\t%s\t%d\t%d\t%d\t%d" % (i, pl.getCivilizationType(), pl.getGold(), pl.getNumUnits(), pl.getNumCities(), pl.getTotalPopulation()))
	return out


def units():
	out = []
	for i in range(GC.getMAX_PLAYERS()):
		pl = GC.getPlayer(i)
		if not pl.isAlive():
			continue
		for u in list(pl.units()):
			out.append("%d\t%d\t%s\t%d\t%d" % (i, u.getID(), GC.getUnitInfo(u.getUnitType()).getType(), u.getX(), u.getY()))
	out.sort()
	return out


def onStart():
	wfile("start_plots.tsv", plots())
	wfile("start_players.tsv", players())
	wfile("start_units.tsv", units())		# no random number is drawn here: the game must stay the det1 game


def onTurn(iTurn):
	wfile("turn_%d_players.tsv" % iTurn, players())
	wfile("turn_%d_units.tsv" % iTurn, units())
	wfile("turn_%d_plots.tsv" % iTurn, plots())
