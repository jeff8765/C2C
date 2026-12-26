# Scenario for the bench hook (Python 2.4), 2026-11-20: which of the big resource icons does the map show?
# The user: "Can you take a look at the big resource icons on the map? Only a subset are showing up for me".
# For a loaded save (ctl:loadfile=<copy>): logs every resource the player's team can see around the places looked at,
# then takes pictures with the resource display as it was and toggled.
#   ctl:scn_spots=40,80;44,79      plots to look at (default: around the capital)
#   ctl:scn_zooms=0.18,0.3
#   BONUS <spot> dx,dy <x>,<y> <type> seen=<1 if the team sees the resource> impr=<improvement or -> owner=<n> button=<art>
from CvPythonExtensions import *

GC = CyGlobalContext()


def _toggle():
	GC.getGame().doControl(ControlTypes.CONTROL_RESOURCE_ALL)
	log("RESICON resource display toggled")


def _dump(tag, cx, cy, rx, ry):
	MAP = GC.getMap()
	iTeam = GC.getGame().getActiveTeam()
	n = nSeen = 0
	for dy in xrange(ry, -ry - 1, -1):
		for dx in xrange(-rx, rx + 1):
			plot = MAP.plot(cx + dx, cy + dy)
			if plot is None:
				continue
			iTrue = plot.getBonusType(-1)
			if iTrue < 0:
				continue
			iSeen = plot.getBonusType(iTeam)
			n += 1
			bSeen = iSeen >= 0 and plot.isRevealed(iTeam, False)
			if bSeen:
				nSeen += 1
			szImpr = "-"
			if plot.getImprovementType() >= 0:
				szImpr = GC.getImprovementInfo(plot.getImprovementType()).getType()
			info = GC.getBonusInfo(iTrue)
			log("BONUS %s %+d,%+d %d,%d %s seen=%d revealed=%d impr=%s owner=%d button=%s" % (
				tag, dx, dy, plot.getX(), plot.getY(), info.getType(), int(iSeen >= 0), int(plot.isRevealed(iTeam, False)),
				szImpr, plot.getOwner(), info.getButton()))
	log("BONUSSUM %s resources in the box %d, visible to the team %d" % (tag, n, nSeen))


def onStart():
	spots = []
	for s in cfg.get("scn_spots", "").split(";"):
		if s.strip():
			x, y = s.split(",")
			spots.append((int(x), int(y)))
	if not spots:
		city = GC.getPlayer(GC.getGame().getActivePlayer()).getCapital()
		spots.append((city.getX(), city.getY()))
	zooms = [float(z) for z in cfg.get("scn_zooms", "0.18,0.3").split(",")]
	for i, (x, y) in enumerate(spots):
		_dump("s%d" % i, x, y, 9, 6)
	wait(float(cfg.get("scn_wait", "12")))
	for i, (x, y) in enumerate(spots):
		for z in zooms:
			look(x, y, z)
			wait(3)
			shot("s%d_z%03d_asloaded" % (i, int(z * 100)), differ=False)
	do(_toggle)
	wait(4)
	for i, (x, y) in enumerate(spots):
		for z in zooms:
			look(x, y, z)
			wait(3)
			shot("s%d_z%03d_toggled" % (i, int(z * 100)), differ=False)
	then_finish("resource icon pictures done")
	log("RESICON ready")


# ---- second mode (ctl:scn_mode=ranks): is there a limit on the number of icons?  Every resource the team sees, in
# the order the engine lists them (plot index); pictures centred on the resources at the given positions of that list.
#   ctl:scn_ranks=0,100,200,-1     RANK <position> of <count> <x>,<y> <type> index=<plot index>
def _ranks():
	MAP = GC.getMap()
	iTeam = GC.getGame().getActiveTeam()
	seen = []
	for i in xrange(MAP.numPlots()):
		plot = MAP.plotByIndex(i)
		if plot.isRevealed(iTeam, False) and plot.getBonusType(iTeam) >= 0:
			seen.append((i, plot.getX(), plot.getY(), GC.getBonusInfo(plot.getBonusType(iTeam)).getType()))
	log("RANKSUM resources the team sees on the whole map: %d" % len(seen))
	z = float(cfg.get("scn_zoom", "0.12"))
	do(_toggle)
	wait(4)
	for s in cfg.get("scn_ranks", "0,-1").split(","):
		k = int(s)
		if k < 0:
			k += len(seen)
		if k < 0 or k >= len(seen):
			continue
		i, x, y, t = seen[k]
		log("RANK %d of %d %d,%d %s index=%d" % (k, len(seen), x, y, t, i))
		look(x, y, z)
		wait(3)
		shot("rank%04d_%s" % (k, t[6:].lower()), differ=False)
	then_finish("rank pictures done")
	log("RESICON ready")


_onStartSpots = onStart


def onStart():
	if cfg.get("scn_mode") == "ranks":
		wait(float(cfg.get("scn_wait", "12")))
		_ranks()
	else:
		_onStartSpots()


# ---- third mode (ctl:scn_mode=layers): what does the game's layer manager say, and does a filter option of the
# resource layer (globe view: All / Strategic / Luxury ...) also filter the icons of the normal map view?
def _layerInfo(tag):
	try:
		mgr = CyGlobeLayerManager()
		iCur = mgr.getCurrentLayerID()
		log("LAYER %s current layer id %d of %d" % (tag, iCur, mgr.getNumLayers()))
		for i in xrange(mgr.getNumLayers()):
			lay = mgr.getLayer(i)
			names = []
			for k in xrange(lay.getNumOptions()):
				names.append(lay.getOptionName(k).encode("ascii", "replace"))
			log("LAYER %s %d name=%s options=%d current option=%d %s" % (tag, i, lay.getName(), lay.getNumOptions(), lay.getCurrentOption(), names))
	except:
		import traceback
		log("LAYER %s failed: %s" % (tag, traceback.format_exc()))


def _layerDir():
	try:
		mgr = CyGlobeLayerManager()
		log("LAYERDIR manager %s" % [n for n in dir(mgr) if not n.startswith("__")])
		log("LAYERDIR layer %s" % [n for n in dir(mgr.getLayer(0)) if not n.startswith("__")])
	except:
		import traceback
		log("LAYERDIR failed: %s" % traceback.format_exc())


def _setOption(iOption):
	try:
		mgr = CyGlobeLayerManager()
		for i in xrange(mgr.getNumLayers()):
			lay = mgr.getLayer(i)
			if lay.getName() == "RESOURCES":
				if hasattr(lay, "setCurrentOption"):
					lay.setCurrentOption(iOption)
					log("LAYER resource option set to %d through setCurrentOption" % iOption)
				else:
					log("LAYER no setCurrentOption on the layer object")
	except:
		import traceback
		log("LAYER setOption failed: %s" % traceback.format_exc())


def _layers():
	city = GC.getPlayer(GC.getGame().getActivePlayer()).getCapital()
	x, y = city.getX(), city.getY()
	_layerDir()
	_layerInfo("at load")
	do(_toggle)
	wait(3)
	do(_layerInfo, "display on")
	look(x, y, 0.3)
	wait(3)
	shot("layers_all", differ=False)
	do(_setOption, 1)
	wait(2)
	do(_toggle)
	wait(2)
	do(_toggle)
	wait(3)
	do(_layerInfo, "option 1")
	shot("layers_option1", differ=False)
	then_finish("layer pictures done")
	log("RESICON ready")


_onStartRanks = onStart


def onStart():
	if cfg.get("scn_mode") == "layers":
		wait(float(cfg.get("scn_wait", "12")))
		_layers()
	else:
		_onStartRanks()
