## HzVoyagesData.py - Horizons pack, round 15 "The Long Voyages", batch LV: the numbers and tables of HzVoyages.py.
##
## Installed as Assets\Python\Contrib\HzVoyagesData.py. The constants above the generated block are hand-kept: the bench
## changes them here (one comment line each). The block between "generated ships begin / end" is written by
## HorizonsDev\content\r15\staging\LV\_work\gen_lv.py from plan\ships_r15.tsv and the live unit XML (batches AX, DV);
## never edit it by hand. Python 2.4: plain tuples and dictionaries only.

# ------------------------------------------------------------------------------------------------ the record
RECORD_MOD = "Horizons"			# SdToolKit mod id of the pack (rounds 8, 11, 13 keep their records under it)
RECORD_KEY = "voyages"			# the one stored value of this module
VERSION = 1						# record layout version; any other value = a record set aside under "bad"

# ------------------------------------------------------------------------------------------------ time
YEARS_PER_TURN = 10				# colony / travel years per turn at Normal (speed percent 100); scaled by the speed
TRAVEL_MIN = 2					# a voyage takes at least this many turns at any speed
DELAY_MIN = 1					# a message takes at least this many turns at any speed
STAGE_YEARS = (0, 80, 200, 350)	# colony years after arrival: landfall, foothold, settlement, daughter world
STAGE_MIN_GAP = 2				# at least this many turns between two stages at any speed
APPROACH_PERMILLE = 900			# "First Light" story: the ship is this far along (and that news has crossed home)
SILENCE_PERMILLE = 550			# "The Long Silence" story: the player's first ship is this far along
SHIELD_PERMILLE = 250			# "The Shield Holds" story: a ship of the player's is this far along
CARRIER_TURNS = 2				# "The Carrier Wave" story: turns x speed / 100 a ship has been under way
CONVERSATION_FACTOR = 2			# "The Slow Conversation" story: this many light times after word of landfall

# ------------------------------------------------------------------------------------------------ what comes home
BURST_PERMILLE = (100, 100, 150, 250)	# research per message of stage 1-4, per mille of the current technology's cost
RECEIVER = "BUILDING_HZ_LV_LONG_WATCH_RECEIVER"	# the national wonder that multiplies the bursts ...
RECEIVER_PERCENT = 150			# ... by this percent (read at the moment of payment)
BURST_CAP = 1000000000			# one payment never exceeds this many beakers (int32 trap of the engine)
FEAST_TURNS = 20				# word of landfall: happiness timer in the capital, x speed / 100 (the Depart outcome's)
FEAST_MIN = 2					# ... and at least this many turns
KEEP_PERIOD = 4					# every this many turns (staggered by player id) the markers are checked and given back
MARKER_PATTERN = "BUILDING_HZ_LV_%s_S%d"	# marker Type of a star key and a stage 1-4 (PYTHON_SPEC_R15 section 5)
MESSAGE_TIME = 16				# turns a message stays on screen

# ------------------------------------------------------------------------------------------------ round 8 (read only)
FLEET_AWAY = "BUILDING_HZ_VOYAGE_FLEET_AWAY"	# The Fleet Is Away: teams owning it at activation keep round 8's timer
FLEET_NEEDED = 4				# Departure Halls a team needs for The Fleet Is Away (HzCrescendo.FLEET_NEEDED)
LANDFALL_RULE = "landfall"		# HzCrescendo._RULES key that HzVoyages replaces while it is installed

# ------------------------------------------------------------------------------------------------ rivals
AI_PERIOD = 4					# an AI looks at a launch every this many turns (staggered by player id)
AI_LAG = 15						# turns x speed / 100 an AI team must hold a ship's technology first (humans first)
AI_GAP = 12						# turns x speed / 100 between two launches of one AI player
AI_MAX_PER_TEAM = 4				# ships an AI team may have in the ledger (DECISIONS_R15 4.1)
AI_POP_MARGIN = 3				# the launching city keeps at least this many citizens after the ship's citizens leave (DECISIONS_R15 20)
AI_GOLD_PERCENT = 10			# gold an AI pays: percent of the ship's production cost for that player (DECISIONS_R15 20)
AI_RESERVE = 1					# 1 = an AI never takes a star if a human team could then no longer reach FLEET_NEEDED

# ------------------------------------------------------------------------------------------------ texts
STAGE_KEYS = ("TXT_KEY_HZ_LV_STAGE_1", "TXT_KEY_HZ_LV_STAGE_2", "TXT_KEY_HZ_LV_STAGE_3", "TXT_KEY_HZ_LV_STAGE_4")
OWN_KEYS = ("TXT_KEY_HZ_LV_NEWS_OWN_1", "TXT_KEY_HZ_LV_NEWS_OWN_2", "TXT_KEY_HZ_LV_NEWS_OWN_3",
	"TXT_KEY_HZ_LV_NEWS_OWN_4")		# %s1 star, %s2 light years
WORLD_KEYS = ("TXT_KEY_HZ_LV_NEWS_WORLD_1", "TXT_KEY_HZ_LV_NEWS_WORLD_2", "TXT_KEY_HZ_LV_NEWS_WORLD_3",
	"TXT_KEY_HZ_LV_NEWS_WORLD_4")	# %s1 star, %s2 civilization adjective
BURST_KEY = "TXT_KEY_HZ_LV_BURST"			# %d1 beakers, %s2 technology
CATCHUP_KEY = "TXT_KEY_HZ_LV_CATCHUP"		# %s1 "star (stage), star (stage)"
UNKNOWN_KEY = "TXT_KEY_HZ_LV_UNKNOWN_POWER"	# the tab: owner of a ship of a civilization not met
KIND_KEYS = {"worldship": "TXT_KEY_HZ_LV_KIND_WORLDSHIP", "seedship": "TXT_KEY_HZ_LV_KIND_SEEDSHIP"}

# Book of the History screen (HzHistory.registerFacts): plain clauses, as round 13's BOOK
BOOK_LAUNCH_OWN = "our %(kind)s left for %(star)s, %(ly)s light years away, on a voyage of some %(years)d years"
BOOK_LAUNCH_OTHER = "the %(civ)s %(kind)s left for %(star)s"
BOOK_LANDFALL_OWN = "word came from %(star)s that our ship had arrived and its people had made landfall"
BOOK_LANDFALL_OTHER = "word came from %(star)s that the %(civ)s ship had arrived"
BOOK_DAUGHTER_OWN = "our colony at %(star)s became a daughter world, a society of its own"
BOOK_DAUGHTER_OTHER = "the %(civ)s colony at %(star)s became a daughter world"

# ------------------------------------------------------------------------------------------------ the twelve ships
# (key, star, kind, unit, Departure Hall, ship technology, light years x 100, years of flight (the live texts), citizens
#  Depart takes, culture constant of the Depart outcome (Adapt ADAPT_DEFAULT: x speed / 100), unit iCost, departure
#  news key, unit name key, light years as the live text writes them, red dwarf 0 / 1)
# generated ships begin
SHIPS = (
	("ALPHA_CENTAURI", "Alpha Centauri", "worldship", "UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI", "BUILDING_HZ_DEPARTURE_ALPHA_CENTAURI", "TECH_HZ_GENERATION_SHIPS", 437, 250, 20, 10000, 16000, "TXT_KEY_HZ_AX_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_WORLDSHIP_ALPHA_CENTAURI", "4.37", 0),
	("BARNARDS_STAR", "Barnard's Star", "worldship", "UNIT_HZ_WORLDSHIP_BARNARDS_STAR", "BUILDING_HZ_DEPARTURE_BARNARDS_STAR", "TECH_HZ_GENERATION_SHIPS", 596, 300, 24, 12000, 26000, "TXT_KEY_HZ_AX_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_WORLDSHIP_BARNARDS_STAR", "5.96", 1),
	("EPSILON_ERIDANI", "Epsilon Eridani", "worldship", "UNIT_HZ_WORLDSHIP_EPSILON_ERIDANI", "BUILDING_HZ_DEPARTURE_EPSILON_ERIDANI", "TECH_COSMIC_PERSPECTIVE", 1050, 420, 28, 14000, 36000, "TXT_KEY_HZ_AX_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_WORLDSHIP_EPSILON_ERIDANI", "10.5", 0),
	("ROSS_128", "Ross 128", "worldship", "UNIT_HZ_WORLDSHIP_ROSS_128", "BUILDING_HZ_DEPARTURE_ROSS_128", "TECH_ACNP_PROPULSION", 1100, 440, 32, 16000, 46000, "TXT_KEY_HZ_AX_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_WORLDSHIP_ROSS_128", "11.0", 1),
	("TAU_CETI", "Tau Ceti", "worldship", "UNIT_HZ_WORLDSHIP_TAU_CETI", "BUILDING_HZ_DEPARTURE_TAU_CETI", "TECH_ANTIMATTER_ROCKETS", 1190, 400, 36, 18000, 56000, "TXT_KEY_HZ_AX_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_WORLDSHIP_TAU_CETI", "11.9", 0),
	("TEEGARDENS_STAR", "Teegarden's Star", "worldship", "UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR", "BUILDING_HZ_DEPARTURE_TEEGARDENS_STAR", "TECH_ASTROENGINEERING", 1250, 420, 40, 20000, 66000, "TXT_KEY_HZ_AX_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_WORLDSHIP_TEEGARDENS_STAR", "12.5", 1),
	("LALANDE_21185", "Lalande 21185", "seedship", "UNIT_HZ_SEEDSHIP_LALANDE_21185", "BUILDING_HZ_DEPARTURE_LALANDE_21185", "TECH_HZ_EMBRYO_COLONIZATION", 830, 200, 10, 6000, 12000, "TXT_KEY_HZ_DV_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_SEEDSHIP_LALANDE_21185", "8.3", 1),
	("GLIESE_1061", "Gliese 1061", "seedship", "UNIT_HZ_SEEDSHIP_GLIESE_1061", "BUILDING_HZ_DEPARTURE_GLIESE_1061", "TECH_HZ_INTERSTELLAR_DECELERATION", 1200, 280, 12, 7000, 14000, "TXT_KEY_HZ_DV_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_SEEDSHIP_GLIESE_1061", "12.0", 1),
	("LUYTENS_STAR", "Luyten's Star", "seedship", "UNIT_HZ_SEEDSHIP_LUYTENS_STAR", "BUILDING_HZ_DEPARTURE_LUYTENS_STAR", "TECH_ECOSYNTHESIS", 1230, 290, 12, 8000, 17000, "TXT_KEY_HZ_DV_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_SEEDSHIP_LUYTENS_STAR", "12.3", 1),
	("WOLF_1061", "Wolf 1061", "seedship", "UNIT_HZ_SEEDSHIP_WOLF_1061", "BUILDING_HZ_DEPARTURE_WOLF_1061", "TECH_PLANET_ENGINEERING", 1410, 340, 14, 9000, 19000, "TXT_KEY_HZ_DV_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_SEEDSHIP_WOLF_1061", "14.1", 1),
	("GLIESE_1002", "Gliese 1002", "seedship", "UNIT_HZ_SEEDSHIP_GLIESE_1002", "BUILDING_HZ_DEPARTURE_GLIESE_1002", "TECH_ARTIFICIAL_PLANETS", 1580, 380, 16, 10000, 20000, "TXT_KEY_HZ_DV_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_SEEDSHIP_GLIESE_1002", "15.8", 1),
	("TRAPPIST_1", "TRAPPIST-1", "seedship", "UNIT_HZ_SEEDSHIP_TRAPPIST_1", "BUILDING_HZ_DEPARTURE_TRAPPIST_1", "TECH_STELLAR_COMPUTING", 4070, 970, 18, 11000, 21000, "TXT_KEY_HZ_DV_DEPARTURE_NEWS", "TXT_KEY_UNIT_HZ_SEEDSHIP_TRAPPIST_1", "40.7", 1),
)
# generated ships end
