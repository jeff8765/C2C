## HzSunwardData.py - Horizons pack, round 16 "Sunward", batch SW: the numbers, Type names and tables of HzSunward.py.
##
## Installed as Assets\Python\Contrib\HzSunwardData.py. Hand-kept: the bench changes the constants here (one comment line
## each; names as in HorizonsDev\content\r16\plan\constants_r16.tsv). Specification: content\r16\PYTHON_SPEC_R16.md.
## Python 2.4: plain tuples and dictionaries only.

# ------------------------------------------------------------------------------------------------ the record
RECORD_MOD = "Horizons"			# SdToolKit mod id of the pack (rounds 8, 11, 12, 13, 15 keep their records under it)
RECORD_KEY = "sunward"			# the one stored value of this module
VERSION = 1						# record layout version; any other value = a record set aside under "bad"

# ------------------------------------------------------------------------------------------------ the places (A)
RING_DEPTH = 2					# a place lies within this many plots (Chebyshev) of a TERRAIN_SUN plot
MIN_PLACES = 8					# fewer places than this on the map: the round stays dormant for the game
SCAN_PER_TURN = 6000			# plots read per game turn while the Sun is searched (once per game)
MAX_QUARRY_PLOTS = 400			# at most this many Mercury / asteroid-surface plots are remembered for the quarry audit
AUDIT_EVERY = 10				# the audit of ledgers and map (and the markers' check, staggered by player) every this many turns

# ------------------------------------------------------------------------------------------------ the stages (B)
STAGE_PCT = (0, 1, 15, 40, 70, 90)			# percent of the places that hold fields for stage 0-5 (stage 1 = one field)
STAGE_MULT = (100, 100, 110, 125, 140, 150)	# beam points per field in percent at world stage 0-5
FEATURES_PER_TURN = 12			# map writes per game turn in all (berths + stage looks + quarry looks + the rivals' new
								# fields); patch 16.1 (decisions 25, 28.4), was 16 (FIXLIST X5)
REF_PLACES = 104				# patch 16.1 (decision 28.4): beam points follow the SHARE of the places, as on the
								# 104-place Sun (an entire swarm gives 156 points on every map); rivals buy
								# max(1, round(places / REF_PLACES)) fields per purchase turn
FOG_DEPTH = 3					# patch 16.1 (decision 22.2): a team holding a field sees the Sun and the plots within
								# this many plots (Chebyshev) of it in full colour (engine rebuilt19; none without it)

# ------------------------------------------------------------------------------------------------ the unit (XML of batch MF; listed, not read here)
COHORT_COST = 6000				# iCost of the Collector Cohort; the rivals' gold price is a percent of it (F)
COHORT_MOVES = 24				# XML only (MF)
COHORT_WORK = 2000				# XML only (MF)
FIELD_TIME = 1000				# XML only (MF): iTime of BUILD_HZ_SW_LAY_FIELD
QUARRY_TIME = 4000				# XML only (MF): iTime of BUILD_HZ_SW_OPEN_QUARRY
QUARRY_GOLD = 1000				# XML only (MF): iCost of BUILD_HZ_SW_OPEN_QUARRY

# ------------------------------------------------------------------------------------------------ mass (C)
MASS_PER_FIELD = 12				# mass one Collector Cohort costs, x speed percent / 100 (THE pace knob)
MASS_CAP_FIELDS = 12			# the stock holds this many Cohorts' worth of mass
QUARRY_RATE = (1, 2, 3)			# mass per turn of a quarry at stage 1 / 2 / 3 (not scaled by speed)
QUARRY_TURNS = (15, 45)			# turns x speed / 100 after opening at which a quarry reaches stage 2 / 3
QUARRY_PERIOD = 4				# the quarries' looks are advanced on game turns divisible by this

# ------------------------------------------------------------------------------------------------ the beam (D)
DIAL_STEPS = 8					# the dial is in eighths
DEFAULT_SPLIT = (8, 0, 0, 0)	# a human's dial when its part is made: all on research
RESEARCH_FLAT = 600				# XML only (ST): research per point of the research beam
RESEARCH_PCT_PER_4 = 1			# XML only (ST)
INDUSTRY_UNIT = 4				# beam points per unit of the industry beam (markers BEAM_I)
INDUSTRY_FLAT = 80				# XML only (ST)
INDUSTRY_PCT = 1				# XML only (ST)
SAIL_PCT = 1					# percent of a flight turn gained per sail point per turn ...
SAIL_CAP = 60					# ... at most this many percent per turn and flight
SAIL_MAX_OFF = 40				# the sails never take more than this percent off a flight
MIRROR_UNIT = 8					# beam points per unit of the mirror beam (markers BEAM_M)
MIRROR_PCT = 5					# percent on round 12's stages M1 M2 V1 V2 per mirror unit
SOL_CAP = 400					# round 12's multiplier cap is raised to this (in memory) while round 16 runs
MAX_POINTS = 255				# beam points are capped here (8 research bits)

# ------------------------------------------------------------------------------------------------ victory (E)
KEYSTONE_FLOOR = 25				# the leading builder (human or computer, r20 2026-12-13) needs this percent of the places for the
								# Keystone (dropped when no berth is open)
CAPSTONE_ICOST = 650000			# XML only (DY)
CAPSTONE_OLD = 6000000			# XML only (DY)
COORDINATOR_ICOST = 80000		# XML only (DY)
COORDINATOR_OLD = 160000		# XML only (DY)

# ------------------------------------------------------------------------------------------------ rivals (F)
AI_ENABLED = 1					# 0 = no AI ever buys a field (nothing else changes)
AI_LAG = 15						# turns x speed / 100 an AI must know Swarm Orchestration before its first field
AI_PERIOD = 3					# turns x speed / 100 between two purchase turns of one AI (r20: was 6; mass sets the pace now)
AI_GOLD_PERCENT = 25			# an AI pays this percent of COHORT_COST in gold (x speed / 100) per field - the stand-in for
								# the Cohort's hammers (r20: was 10, when the AI paid no mass)
AI_MAX_SHARE = 50				# one AI holds at most this percent of the places (r20: was 15 - an AI may now lead and win)
AI_TOTAL_SHARE = 100			# all AIs together hold at most this percent of the places (r20: was 45; the Swarm Entire
								# needs 90 percent, so any lower cap would stop a swarm that the AIs build alone)
AI_BUY_MULT = 2					# r20: an AI buys up to this x max(1, round(places / REF_PLACES)) fields per purchase turn,
								# as far as its mass and gold reach
AI_SPLIT = (5, 3, 0, 0)			# an AI's dial (research, industry, sails, mirrors), set when its part is made
# r20 (2026-12-13, user: "they should be able to win the Swarm keystone as well"): the mass stand-in. Computer players
# never open quarries (no AI uses the build); an AI that knows Mercury Disassembly opens a VIRTUAL quarry now and then,
# paying the quarry's gold, and its virtual quarries age and yield exactly as real ones (QUARRY_RATE / QUARRY_TURNS).
# Each field an AI buys costs it one field's mass (MASS_PER_FIELD) as well as the gold above.
AI_MASS = 1						# 0 = the old rule: AIs buy fields with gold alone (no mass)
AI_QUARRY_EVERY = 8				# turns x speed / 100 between two virtual quarries of one AI
AI_QUARRY_MAX = 8				# virtual quarries per AI at most
AI_QUARRY_GOLD_PERCENT = 100	# an AI pays this percent of QUARRY_GOLD (x speed / 100) per virtual quarry
# r20: the Coordinator stand-in. The Dyson Swarm Coordinator needs a solar-system city of 100 citizens with a Solar Dyson
# Sphere, a Matrioshka Brain and five McKendree Cylinders - space cities no computer player founds. An AI that holds the
# Keystone and knows the Coordinator's technology, while nobody has a Coordinator and none of its own cities could build
# one, pays AI_COORD_GOLD_PERCENT of the Coordinator's iCost (x speed / 100) in gold - at most AI_COORD_PAY_PERCENT of
# its treasury a turn - and then raises it in its capital (the victory condition counts it there as anywhere).
AI_COORD = 1					# 0 = no stand-in (an AI can win the Dyson victory only by building the Coordinator itself)
AI_COORD_GOLD_PERCENT = 300		# the price in gold: the Coordinator and the space chain it needs
AI_COORD_PAY_PERCENT = 20		# at most this percent of the AI's gold is paid in one turn

# ------------------------------------------------------------------------------------------------ the tab (G)
FORECAST_WINDOW = 20			# the forecast counts the fields laid in the last this many turns
SW_NET_ID = 4216				# mod net message id of a dial click in a network game (ids in use: 666, 901-906, 999, 1027-1043, 6785-6788, 7869-7880, 10000+)
MESSAGE_TIME = 16				# turns a message stays on screen

# ------------------------------------------------------------------------------------------------ Types (plan\items_r16.tsv)
TECH_ORCHESTRATION = "TECH_HZ_SWARM_ORCHESTRATION"
TECH_MERCURY = "TECH_HZ_MERCURY_DISASSEMBLY"
TERRAIN_SUN = "TERRAIN_SUN"
TERRAIN_RING = "TERRAIN_INNER_SOLAR_SYSTEM"
QUARRY_TERRAINS = ("TERRAIN_MERCURY", "TERRAIN_ASTEROID_SURFACE")
UNIT_COHORT = "UNIT_HZ_SW_COLLECTOR_COHORT"
BUILD_FIELD = "BUILD_HZ_SW_LAY_FIELD"
BUILD_QUARRY = "BUILD_HZ_SW_OPEN_QUARRY"
FEATURES = {						# short name -> feature Type
	"BERTH": "FEATURE_HZ_SW_BERTH",
	"NEW": "FEATURE_HZ_SW_FILMS_NEW",
	"A": "FEATURE_HZ_SW_FILMS_A",
	"B": "FEATURE_HZ_SW_FILMS_B",
	"C": "FEATURE_HZ_SW_FILMS_C",
	"VEIL_A": "FEATURE_HZ_SW_VEIL_A",
	"VEIL_B": "FEATURE_HZ_SW_VEIL_B",
	"CUT_A": "FEATURE_HZ_SW_CUT_A",
	"CUT_B": "FEATURE_HZ_SW_CUT_B",
	"CUT_C": "FEATURE_HZ_SW_CUT_C",
}
FIELD_LOOK = (None, "A", "B", "C", "C", "C")		# field feature of world stage 0-5
VEIL_LOOK = (None, None, None, None, "VEIL_A", "VEIL_B")	# Sun feature of world stage 0-5
CUT_LOOK = (None, "CUT_A", "CUT_B", "CUT_C")		# quarry feature of quarry stage 1-3
FIELD_VARIETIES = 8				# a field's variety = its bearing from the Sun's centre (0 = east, counter-clockwise)
VEIL_VARIETIES = 3				# a veil's variety = plot index mod this
B_KEYSTONE = "BUILDING_HZ_SW_KEYSTONE"
B_FIRST_FIELD = "BUILDING_HZ_SW_FIRST_FIELD"
B_FEED = "BUILDING_HZ_SW_FEED_LEDGER"
B_STAGE = "BUILDING_HZ_SW_STAGE_%d"			# 1-5
B_BEAM_R = "BUILDING_HZ_SW_BEAM_R_B%d"		# bits 1 .. 128
B_BEAM_I = "BUILDING_HZ_SW_BEAM_I_B%d"		# bits 1 .. 32
B_BEAM_M = "BUILDING_HZ_SW_BEAM_M_B%d"		# bits 1 .. 16
BITS_R = (1, 2, 4, 8, 16, 32, 64, 128)
BITS_I = (1, 2, 4, 8, 16, 32)
BITS_M = (1, 2, 4, 8, 16)
COORDINATOR = "BUILDING_DYSON_SWARM_COORDINATOR"	# round 8 / July 2026 (live): owners at activation get the Keystone
USES = ("research", "industry", "sails", "mirrors")	# the dial's four uses, in record order
RESERVED_USES = ("shade_earth",)	# a sunshade for Earth's climate: a name only (hook for a later round), no effect, no row

# ------------------------------------------------------------------------------------------------ round 12 (read / extended in memory)
WW_RECORD_KEY = "worldwright"		# round 12's record (stories read its Sol stages)
MIRROR_STAGES = ("M1", "M2", "V1", "V2")	# round 12's stages that get a mirror-beam bonus row per BEAM_M bit

# ------------------------------------------------------------------------------------------------ round 8 (rebound in memory)
DESTINIES_R8 = (("SWARM", "VICTORY_DYSON_SWARM", ((1, "BUILDING_DYSON_SWARM_COORDINATOR", "finale"),)),)
DESTINIES_R16 = (("SWARM", "VICTORY_DYSON_SWARM", ((1, "BUILDING_HZ_SW_FIRST_FIELD", "marker"),
	(2, "BUILDING_HZ_SW_KEYSTONE", "marker"), (3, "BUILDING_DYSON_SWARM_COORDINATOR", "finale"))),)

# ------------------------------------------------------------------------------------------------ stories (plan\events_r16.tsv)
# trigger Type -> rule key of HzSunward._RULES (only the stories whose gate needs Python)
STORIES = {
	"EVENTTRIGGER_HZ_SW_BERTHS": "berths",
	"EVENTTRIGGER_HZ_SW_TENTH_FIELD": "tenth",
	"EVENTTRIGGER_HZ_SW_FIRST_CUT": "cut1",
	"EVENTTRIGGER_HZ_SW_MASS_DRIVER": "cut2",
	"EVENTTRIGGER_HZ_SW_HOLLOW": "cut3",
	"EVENTTRIGGER_HZ_SW_DIAL": "dial",
	"EVENTTRIGGER_HZ_SW_SAILS": "sails",
	"EVENTTRIGGER_HZ_SW_MIRRORS": "mirrors",
	"EVENTTRIGGER_HZ_SW_SHADE": "shade",
	"EVENTTRIGGER_HZ_SW_RIVAL": "rival",
	"EVENTTRIGGER_HZ_SW_CROWDED": "crowded",
	"EVENTTRIGGER_HZ_SW_GLITTER": "stage_1",	# decision 11.2: the five stage stories fire only while their stage is
	"EVENTTRIGGER_HZ_SW_ARCS": "stage_2",		# the world's CURRENT stage (rule "stage_k": stage == k)
	"EVENTTRIGGER_HZ_SW_RINGS": "stage_3",
	"EVENTTRIGGER_HZ_SW_VEIL": "stage_4",
	"EVENTTRIGGER_HZ_SW_ENTIRE": "stage_5",
}
TENTH_FIELDS = 10				# "Close to the Fire": own fields
DIAL_POINTS = 8					# "The Dial": beam points needed (and one dial change)
CROWDED_PART = 5				# "The Crowded Sun": others hold at least 1 / this of the places

# ------------------------------------------------------------------------------------------------ texts
STAGE_KEYS = ("", "TXT_KEY_HZ_SW_STAGE_1", "TXT_KEY_HZ_SW_STAGE_2", "TXT_KEY_HZ_SW_STAGE_3", "TXT_KEY_HZ_SW_STAGE_4",
	"TXT_KEY_HZ_SW_STAGE_5")	# stage names (index = stage)
STAGE_NEWS_KEY = "TXT_KEY_HZ_SW_STAGE_NEWS"		# %s1 stage name, %d2 fields, %d3 places
BERTHS_KEY = "TXT_KEY_HZ_SW_BERTHS"				# %d1 places
RIVAL_KEY = "TXT_KEY_HZ_SW_RIVAL_FIELD"			# %s1 civilization short description ("Rome has ...", FIXLIST X6)
KEYSTONE_OTHER_KEY = "TXT_KEY_HZ_SW_KEYSTONE_OTHER"	# %s1 civilization short description; the holder: SF's story (X8)
KEYSTONE_UNKNOWN_KEY = "TXT_KEY_HZ_SW_KEYSTONE_UNKNOWN"	# the holder's team not met
KEYSTONE_OLD_KEY = "TXT_KEY_HZ_SW_KEYSTONE_OLD"
KEYSTONE_ALONE_KEY = "TXT_KEY_HZ_SW_KEYSTONE_ALONE"	# no Sun on the map / no events: the Coordinator carries the Keystone
COORD_AI_KEY = "TXT_KEY_HZ_SW_COORD_AI"			# r20: %s1 civilization short description (an AI raised the Coordinator)
COORD_AI_UNKNOWN_KEY = "TXT_KEY_HZ_SW_COORD_AI_UNKNOWN"	# r20: the same, its team not met
UNKNOWN_KEY = "TXT_KEY_HZ_SW_UNKNOWN_POWER"
USE_KEYS = ("TXT_KEY_HZ_SW_USE_RESEARCH", "TXT_KEY_HZ_SW_USE_INDUSTRY", "TXT_KEY_HZ_SW_USE_SAILS",
	"TXT_KEY_HZ_SW_USE_MIRRORS")	# the tab's dial rows

# Book clauses (HzHistory.registerFacts; plain English as round 15's)
BOOK_FIRST_FIELD = "our first collector field unfurled at the Sun"
BOOK_FIELDS = "our %(n)d collector fields stood around the Sun"
BOOK_STAGE = "the swarm around the Sun reached the stage of %(name)s"
BOOK_KEYSTONE = "we set the Keystone of the swarm around the Sun"
BOOK_MILESTONES = (10, 25, 50)
STAGE_BOOK_NAMES = ("", "Glitter", "Arcs", "Rings", "The Veil", "The Swarm Entire")
