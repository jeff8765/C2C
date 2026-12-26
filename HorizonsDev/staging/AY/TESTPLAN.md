# Batch AY (the Great Survey) - in-game test plan

For the bench owner. Everything below runs inside the real game through a bench scenario (`HorizonsBench` scenario
API: `onStart()`, `onTurn(iTurn)`, `log()`, `finish()`), Python 2.4. `bench\scenarios\atlas_check.py` T6 (written
2026-11-13) already does sections 2, 3a/3b and 4 in this form; compared at the end.

## 0. Install / remove (game CLOSED - the tool refuses while Civ4BeyondSword.exe runs)

    cd "<mod root>\HorizonsDev"
    python staging\AY\_work\apply_core_patch_ay.py check     # unified diff of what apply does; nothing written
    python staging\AY\_work\apply_core_patch_ay.py apply     # 2 files patched (+ .pre-horizons.bak), HzAtlas.py copied
    ...
    python staging\AY\_work\apply_core_patch_ay.py revert    # byte-identical originals, backups and HzAtlas.py removed

The module XML / text (`Horizons_AY_*`) come with `tools\test_stage.py install ... AY`.

## The test switch (off by default)

    import HzAtlas
    HzAtlas.setTestMode(True, 0)   # canDoSurvey treats the ACTIVE player as human; the AI answers the popup
    HzAtlas.setTestMode(True, 2)   # same, and choices 1 and 3 are impossible -> the AI must take choice 2 ("Leave")
HzAtlas.setTestMode(True, 3)   # same, and choice 1 is impossible -> the AI takes choice 3 (reserves on worked land)
    HzAtlas.setTestMode(False, 0)  # back to normal play
    HzAtlas.resetCaches()          # forget the remembered "wonders present" plot and the tables (call after editing the map)
    HzAtlas._errors                # list of entry points that failed (each logged once to PythonErr.log); [] = clean

Why the switch is needed: the hook puts every slot (also player 0 after a load) on AI autoplay, and under autoplay
`CyPlayer.isHuman()` is False (`CvPlayer.h:154` `m_bHuman`; autoplay sets `m_bDisableHuman`). `canDoSurvey` refuses
every non-human player, so without the switch the survey never fires in a bench run. With it, the DLL still sees an
AI player and lets `AI_chooseEvent` answer: it takes the FIRST possible choice (all choices have `iAIValue 1`, so
the random part is `getSorenRandNum(1) = 0` and ties keep the first, `CvPlayerAI.cpp:21171-21187`) - choice 1, unless
the switch makes choice 1 impossible.

**Run D (`atlas_save_probe.py`, the player's game) expects "the Great Survey event": that only happens if the probe
calls `HzAtlas.setTestMode(True, 0)` in `onStart()` (player 0 is on autoplay there).** Without it, the correct
result is "no Great Survey" (and that is also what the player gets while using AI autoplay: the question waits until
the human is back in control).

Helpers used below (paste into the scenario):

```python
from CvPythonExtensions import *
GC = CyGlobalContext()
QUOTA = {"WORLDSIZE_DUEL": 8, "WORLDSIZE_TINY": 12, "WORLDSIZE_SMALL": 16, "WORLDSIZE_STANDARD": 20, "WORLDSIZE_LARGE": 24}

def hzOnMap():
	"""{Type: [(x, y), ...]} of every FEATURE_PLATY_HZ_NW_* on the map, and the list of every _PLATY_ plot."""
	MAP = GC.getMap()
	w = MAP.getGridWidth()
	hz, platy, i = {}, [], 0
	for p in MAP.plots():
		f = p.getFeatureType()
		if f >= 0:
			t = GC.getFeatureInfo(f).getType()
			if t.find("_PLATY_") >= 0:
				platy.append((i % w, i / w))
			if t.startswith("FEATURE_PLATY_HZ_NW_"):
				hz.setdefault(t, []).append((i % w, i / w))
		i += 1
	return hz, platy

def isEarth(t):
	import HzAtlas
	return t[len("FEATURE_PLATY_HZ_NW_"):] in HzAtlas.EARTH_NAMES

def spacingOk(platy):
	MAP = GC.getMap()
	for a in xrange(len(platy)):
		for b in xrange(a + 1, len(platy)):
			dx = abs(platy[a][0] - platy[b][0]); dy = abs(platy[a][1] - platy[b][1])
			if MAP.isWrapX(): dx = min(dx, MAP.getGridWidth() - dx)
			if MAP.isWrapY(): dy = min(dy, MAP.getGridHeight() - dy)
			if dx <= 2 and dy <= 2:
				return False
	return True

def strip():
	MAP = GC.getMap()
	n = 0
	for p in MAP.plots():
		f = p.getFeatureType()
		if f >= 0 and GC.getFeatureInfo(f).getType().startswith("FEATURE_PLATY_HZ_NW_"):
			p.setFeatureType(-1, 0)
			n += 1
	import HzAtlas
	HzAtlas.resetCaches()
	return n

class Data:
	"""stands in for EventTriggeredData: the hooks read only these attributes"""
	def __init__(self, ePlayer, x=-1, y=-1):
		self.ePlayer = ePlayer
		self.iPlotX = x
		self.iPlotY = y
```

## 1. Quota on a new map (map script run, before anything is changed)

New game from a map script (`quickstart=1 Map=C2C_Continents WorldSize=WORLDSIZE_STANDARD`, then the same with
`WORLDSIZE_DUEL`, `WORLDSIZE_HUGE`, and `Map=C2C_Sol`). In `onStart()` (the game-start event comes after map
generation):

```python
hz, platy = hzOnMap()
ws = GC.getWorldInfo(GC.getMap().getWorldSize()).getType()
earth = [t for t in hz if isEarth(t)]
space = [t for t in hz if not isEarth(t)]
log("AY1 %s: Earth %d (quota %d), space %d, duplicates %s, spacing %s" % (ws, len(earth), QUOTA.get(ws, 28),
	len(space), [t for t in hz if len(hz[t]) > 1], spacingOk(platy)))
```

Pass: Earth == quota (version 2 counts PLACED wonders: a chosen one with no plot leaves its slot to the next; fewer
only if the map really has no room for more - then every Earth wonder not on the map must have no candidate plot:
log `canHaveFeature` counts for them), no duplicates, spacing True; space = 0 on ordinary maps, 18 on C2C_Sol (one per body; a missing one = a FAIL
for batch AS, not AY). `HzAtlas._errors == []`.
Huge: also compare with an unpatched run on the same `maprandseed`: identical wonder layout (the quota draws no random
number when every Earth wonder is kept - proven offline, stub test section 10).

## 1b. Sol map, revision 3 (`mapfix\v3\C2C_Sol.py` staged; AY version 2+ applied)

New games on `Map=C2C_Sol` - several seeds (`maprandseed=` 1, 2, 3, 4, 5, ...; Huge or larger so that every Earth
wonder is tried; and one Duel). In `onStart()`:

```python
import HzAtlas
MAP = GC.getMap()
W, H = MAP.getGridWidth(), MAP.getGridHeight()
POLAR, TROP = "_POLAR", "_TROPICAL"
hz, platy = hzOnMap()
names = [t[len("FEATURE_PLATY_HZ_NW_"):] for t in hz]
wrong = []
for t, xys in hz.items():
	f = GC.getInfoTypeForString(t)
	info = GC.getFeatureInfo(f)
	for x, y in xys:
		p = MAP.plot(x, y)
		if not p.isWater():
			continue
		ter = p.getTerrainType()
		if not info.isTerrain(ter):
			wrong.append((t, x, y, GC.getTerrainInfo(ter).getType()))
		# the water of the neighbouring non-wonder water plots in the same row = the row's climate zone after fixEarthClimate
		zone = None
		for dx in (-2, -1, 1, 2):
			q = MAP.plot(x + dx, y)
			if q and q.isWater() and q.getFeatureType() < 0:
				zone = GC.getTerrainInfo(q.getTerrainType()).getType()
				break
		mine = GC.getTerrainInfo(ter).getType()
		if zone is not None and (zone.endswith(POLAR) != mine.endswith(POLAR) or zone.endswith(TROP) != mine.endswith(TROP)):
			wrong.append((t, x, y, mine, "row zone " + zone))
log("AY1b: Maelstrom %s, Twelve Apostles %s, Earth %d, water wonders in the wrong zone %s, switch %d, errors %s" % (
	"MAELSTROM" in names, "TWELVE_APOSTLES" in names,
	len([n for n in names if n in HzAtlas.EARTH_NAMES]), wrong, HzAtlas._defer, HzAtlas._errors))
```

Pass: over the seeds, MAELSTROM and TWELVE_APOSTLES each appear at least once (on revision 2 they never can);
`wrong == []` on every map (each water wonder on a terrain it lists and of its row's climate zone); `HzAtlas._defer`
0 after generation; Earth count == the quota of the world size (all 28 on Huge and larger) unless the map truly has no
room; the 18 space wonders as before. Log the seed the bench passed next to each line.

## 2. placeMissing() on a map stripped of the new wonders

```python
n0 = strip()
placed = HzAtlas.placeMissing()                     # [(feature, x, y), ...]
hz, platy = hzOnMap()
bad = []
for f, x, y in placed:
	p = GC.getMap().plot(x, y)
	if p.getBonusType(-1) >= 0 or p.getRouteType() >= 0 or p.isCity() or p.getImprovementType() >= 0:
		bad.append((f, x, y))
log("AY2 stripped %d, placed %d, Earth %d, duplicates %s, spacing %s, on used plots %s, second call %s, errors %s" % (
	n0, len(placed), len([1 for f, x, y in placed if isEarth(GC.getFeatureInfo(f).getType())]),
	[t for t in hz if len(hz[t]) > 1], spacingOk(platy), bad, HzAtlas.placeMissing(), HzAtlas._errors))
```

Pass: placed > 0, Earth <= quota, no duplicates, spacing True, `bad == []`, second call `[]`, errors `[]`. Old wonders:
compare `platy` minus the new ones with the list before `strip()` - unchanged.

## 3. The trigger and both choices

### 3a. Direct firing, both choices (as atlas_check T6)

`CyPlayer.trigger(eTrigger)` runs `initTriggeredData(..., bFire=True)`: it evaluates `PythonCanDo` but NOT
`isTriggerFired`, so it can be fired twice in one test.

```python
eT = GC.getInfoTypeForString("EVENTTRIGGER_HZ_GREAT_SURVEY")
e1 = GC.getInfoTypeForString("EVENT_HZ_GREAT_SURVEY_1")
e2 = GC.getInfoTypeForString("EVENT_HZ_GREAT_SURVEY_2")
iP = GC.getGame().getActivePlayer()
pl = GC.getPlayer(iP)
strip()
d = Data(iP)
HzAtlas.setTestMode(True, 0)
iOther = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if i != iP and GC.getPlayer(i).isAlive()][0]
log("AY3 canDoSurvey: active player %s (want True), another AI player %s (want False)" % (
	HzAtlas.canDoSurvey((d,)), HzAtlas.canDoSurvey((Data(iOther),))))
# choice 2
HzAtlas.setTestMode(True, 2)
pl.trigger(eT)
log("AY3 decline: ev1 %s ev2 %s, new wonders %d" % (pl.getEventOccured(e1) is not None, pl.getEventOccured(e2) is not None, len(hzOnMap()[0])))
# choice 1
pl.resetEventOccured(e2)
HzAtlas.setTestMode(True, 0)
pl.trigger(eT)
log("AY3 commission: ev1 %s, new wonders %d, errors %s" % (pl.getEventOccured(e1) is not None, len(hzOnMap()[0]), HzAtlas._errors))
HzAtlas.setTestMode(False, 0)
```

Pass: decline -> ev2 only, 0 new wonders; commission -> ev1, wonders as in section 2; every OTHER living PC player
also has the event (`GC.getPlayer(i).getEventOccured(e)` not None: the events are `bGlobal`).

### 3b. Once per game through the engine's own turn loop (nothing fired by hand)

Load a game that has no new wonders (a pre-round-6 save COPY, or a new game + `strip()` in `onStart`), then:

```python
HzAtlas.setTestMode(True, 0)
calls = [0]
orig = HzAtlas.canDoSurvey
def counted(a):
	calls[0] += 1
	return orig(a)
HzAtlas.canDoSurvey = counted          # the wrapper in CvRandomEventInterface looks it up at each call
def onTurn(iTurn):
	ev = [i for i in xrange(GC.getMAX_PC_PLAYERS()) if GC.getPlayer(i).isAlive() and
	      (GC.getPlayer(i).getEventOccured(e1) is not None or GC.getPlayer(i).getEventOccured(e2) is not None)]
	log("AY3b turn %d: canDoSurvey called %d times, players holding the answer %s, new wonders %d" % (
		iTurn, calls[0], ev, len(hzOnMap()[0])))
```

Run 4-5 turns. Pass: in the first turn the call count grows by at most the number of living PC players (the AI
ones answer False after two engine calls; players after the active one in the turn order are not asked any more),
the active player's call returns True and the event fires (wonders appear, every living PC player holds
EVENT_HZ_GREAT_SURVEY_1); from the NEXT turn on the count stops growing (the DLL no longer asks: non-recurring global
trigger, `CvPlayer.cpp:23066`). The game option "No Events" switches all of this off (`doEvents` returns at once).
Then save, reload, run 2 more turns: count still flat (fired flag saved, `CvPlayer.cpp:20323-20329`).

### 3c. The help line

`HzAtlas.getSurveyHelp((e1, d))` on a stripped map: a unicode line "Natural wonders the survey can chart: up to N
..." with N >= the number `placeMissing()` then places.

### 3d. Choice 3 - reserves on worked land (`EVENT_HZ_GREAT_SURVEY_3`)

`HzAtlas.setTestMode(True, 3)` makes choice 1 impossible, so the AI (the active player under the hook) takes choice 3.
Best on a copy of the player's save (run D) or on a map whose open land is gone. In `onStart()` / after the trigger:

```python
e3 = GC.getInfoTypeForString("EVENT_HZ_GREAT_SURVEY_3")
strip()
# before: what choice 1 alone could place, and what choice 3 could
log("AY3d help 1: %s | help 3: %s" % (HzAtlas.getSurveyHelp((e1, d)), HzAtlas.getSurveyHelp((e3, d))))
snap = {}
MAP = GC.getMap()
for p in MAP.plots():
	snap[(p.getX(), p.getY())] = (p.getFeatureType(), p.getFeatureVariety(), p.getImprovementType(), p.getRouteType(),
		p.getBonusType(-1), p.isCity(), p.getNumUnits())
HzAtlas.setTestMode(True, 3)
pl.trigger(eT)
HzAtlas.setTestMode(False, 0)
log("AY3d event: %s; stats %s; errors %s" % (pl.getEventOccured(e3) is not None, HzAtlas.lastStats, HzAtlas._errors))
bad = []
for p in MAP.plots():
	k = (p.getX(), p.getY())
	f = p.getFeatureType()
	if snap[k] != (f, p.getFeatureVariety(), p.getImprovementType(), p.getRouteType(), p.getBonusType(-1), p.isCity(), p.getNumUnits()):
		if f < 0 or not GC.getFeatureInfo(f).getType().startswith("FEATURE_PLATY_HZ_NW_"):
			bad.append(k)		# a plot changed without getting a wonder
		elif snap[k][4] >= 0 or snap[k][5] or snap[k][6] or snap[k][3] != p.getRouteType():
			bad.append(k)		# a wonder on a resource / city / unit plot, or a road gone
log("AY3d plots changed without a wonder, or rules broken: %s" % bad)
```

FIRST, before any survey on that map (read-only; also on a fresh Sol map and a fresh Continents map):

```python
mism, nComp, nMis = HzAtlas.selfCheck()	# the Python copy of canHaveFeature against the engine, 46 wonders x every bare plot
log("AY3d selfCheck: %d comparisons, %d mismatches %s" % (nComp, nMis, mism[:10]))
```

It must give `([], n, 0)` with n > 0; each listed mismatch (at most 50) names the wonder, the plot, what the copy says
and what the engine says (then a flag list in HzAtlas is stale - do not run choice 3 on that build). `HzAtlas.lastStats` after choice 3: `reserves`, `worked` (an improvement removed),
`wooded` (vegetation replaced), `roads` (road only), `personalised` (the option's state; also in PythonDbg.log).

Pass: the event is EVENT_HZ_GREAT_SURVEY_3; selfCheck `[]`; `bad == []`; Earth wonders == the quota of the
map size where the help line said so; every changed plot is a wonder plot whose old feature was -1 or one of
`HzAtlas.RESERVE_VEGETATION` and whose old improvement was -1 or not a fort / goody hut. On the player's save copy: how
many Earth wonders now (choice 1 got 9 of 24), and how many in the human's own land. Time `HzAtlas.getSurveyHelp((e3, d))`
and the trigger call (`time.clock()` around them). Choice 1 must still place exactly what it placed in the earlier runs
(proven offline against the previous HzAtlas; one re-run of run D's commission confirms it in the game).

## 4. Volcano guard

```python
import CvRandomEventInterface as REI
hz, platy = hzOnMap()
x, y = hz.values()[0][0]
d = Data(0, x, y)
log("AY4 new wonder: canDoNewVolcano %s (want False), isNaturalWonderPlot %s (want True)" % (
	REI.canDoNewVolcano((d,)), HzAtlas.isNaturalWonderPlot(GC.getMap().plot(x, y))))
# the engine path: EVENTTRIGGER_VOLCANO_ERUPTION_NEW on that plot must be refused (returns None, nothing fires)
eV = GC.getInfoTypeForString("EVENTTRIGGER_VOLCANO_ERUPTION_NEW")
log("AY4 initTriggeredData on the wonder: %s (want None)" % GC.getPlayer(0).initTriggeredData(eV, False, -1, x, y, -1, -1, -1, -1, -1, -1))
# control: a plain plot with no feature and no resource -> True (do NOT use initTriggeredData here: with bFire False an
# accepted call leaves its trigger data in the player's list)
```

Also an OLD wonder plot (e.g. Uluru) -> False, as before the patch.

## 4b. Units (review AY-3)

After `strip()`, put a unit on every plot of one wonder's terrain except one (or simply check afterwards): no placed
wonder's plot has `getNumUnits() > 0` at placement time.

## 4c. The story pacer (`hzAtlasStoryTurn`)

```python
import CvRandomEventInterface as REI
T = GC.getInfoTypeForString
for name in ("EVENTTRIGGER_HZ_AV_GRAND_CANYON", "EVENTTRIGGER_HZ_AO_<first report>", "EVENTTRIGGER_HZ_AX_<first letter>"):
	d = Data(0); d.eTrigger = T(name)
	log("AY4c %s turn %d: %s" % (name, GC.getGame().getGameTurn(), REI.hzAtlasStoryTurn((d,))))
log("AY4c table %s errors %s" % (len(HzAtlas._stories()), HzAtlas._errors))
```

Pass: 69 entries (46 AV/AW, 15 AO, 8 AX); for the first AV and AO trigger True exactly when game turn % 12 / % 30
== 0. AX letters are timed from the player's first departure (earliest original build year of a
`BUILDING_HZ_DEPARTURE_*` hall in its cities): letter r (order `HzAtlas.AX_LETTERS`) may fire once the game turn is
12 * (r + 1) turns after the departure turn; a player without a hall gets True (noted once). End to end: give player 0
a wonder plot and the story's tech, run 12 turns: the story fires on its slot turn only; after a Depart, the letters
arrive 12, 24, ... turns later, in order.

## 5. What only a person can check (one human session, any pre-round-6 save loaded normally, not via the bench)

1. End the turn: the popup "Travellers come home with tales..." appears once, with the picture `hz_great_survey` (or
   none until it is painted), two choices; the help under "Commission the survey" reads "up to N".
2. Commission: one summary message ("New natural wonders on the maps: N (M in lands we know)"), M wonder messages
   with the wonder's button; clicking one centres the map on the wonder.
3. Explore toward an unrevealed new wonder: the usual discovery popup (picture + pedia text) and the 50-gold
   first-discovery bonus, as for the old wonders.
4. Reload the save before the popup and choose "Leave the maps as they are": nothing changes, and the question never
   comes back in later turns (also after save / reload).
5. A second human in hotseat (optional): both may see the popup in the same turn (the trigger is marked fired only when
   a choice is applied). If both commission, the second run places nothing new.

## Comparison with atlas_check.py T6 (2026-11-13)

Same calls and expectations for sections 2, 3a, 4 (it fires decline first, then commission, and checks spacing /
quota / used plots / second call). Not in T6: section 1 for several world sizes is T2's job; 3b (engine turn loop,
once per game, save / reload); 3c; the old-wonder volcano case; the "other players hold the event" check; and the Run D
note above (`setTestMode` in the save probe).
