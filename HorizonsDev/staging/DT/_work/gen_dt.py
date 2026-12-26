# -*- coding: utf-8 -*-
"""Generator of batch DT (round 13 "Deep Time"): HzDeepTimeData.py and the XML of the run-time module.

    python gen_dt.py            (Python 3; re-run whenever an author's table changes - it tolerates missing tables)

Reads (all optional): staging/FD/stories_FD.tsv, staging/YA/stories_YA.tsv (columns trigger, state, phase, rank;
DECISIONS_R13 15) and staging/<B>/_work/markers_for_DT.tsv (every BUILDING_HZ_MARK_* token in it).
Writes:
  staging/DT/Python/Contrib/HzDeepTimeData.py
  staging/DT/Modules/Horizons/Horizons_DT_CIV4BuildingInfos.xml        markers (iCost -1, never built)
  staging/DT/Modules/Horizons/Horizons_DT_CIV4ArtDefines_Building.xml  their buttons (existing core art)
  staging/DT/Modules/Horizons/Horizons_DT_CIV4EventTriggerInfos.xml    the question + the guarded core global warming
  staging/DT/Modules/Horizons/Horizons_DT_CIV4EventInfos.xml           the three answers
  staging/DT/XML/GameText/Modules/Horizons/Horizons_DT_CIV4GameText.xml all DT texts (incl. the shelf terrain)
The shelf terrain XML and its art define are hand-written (STEP 1) and not touched here.
"""
import os, re, sys, glob

HERE = os.path.dirname(os.path.abspath(__file__))
DT = os.path.dirname(HERE)
STAGING = os.path.dirname(DT)
MOD = os.path.dirname(os.path.dirname(STAGING))
ASSETS = os.path.join(MOD, "Assets")

# ------------------------------------------------------------------------------------------------ the world's calendar
# DECISIONS_R13 10 (first values; tunable here). Fields:
#   id, act, kind, column, cold, sea, green, rows, dry, epoch
# kind: "state" (a new epoch), "winter" (cold +1 for WINTER turns over the running epoch), "short" (an epoch whose dials
# fall back to `rest` after SHORT turns), "phase" (a later step of the same epoch: the epoch marker stays `epoch`).
# cold / sea in permille (Act I dials), green 0 / 1, rows = cold offset in plot rows (+ colder), dry = dry offset.
STATES = [
    ("T0", 1, "state", 0, 1000, 1000, 0, 0, 0, "T0"),
    ("T1", 1, "state", 6, 700, 750, 0, 0, 0, "T1"),
    ("T2", 1, "state", 9, 850, 750, 0, 0, 0, "T2"),
    ("T3", 1, "state", 12, 400, 400, 1, 0, 0, "T3"),
    ("T4", 1, "state", 15, 200, 0, 1, 0, 0, "T4"),
    ("T5", 1, "state", 18, 0, 0, 1, 0, 0, "T5"),
    ("L1", 2, "state", 24, 0, 0, 0, 0, 0, "L1"),
    ("L2", 2, "state", 29, 0, 0, 0, 0, 1, "L2"),
    ("W_THERA", 2, "winter", 31, 0, 0, 0, 1, 0, "W_THERA"),
    ("L3", 2, "short", 33, 0, 0, 0, 0, 2, "L3"),
    ("L4", 2, "state", 38, 0, 0, 0, -1, 0, "L4"),
    ("L5", 2, "state", 45, 0, 0, 0, 1, 0, "L5"),
    ("L6", 2, "state", 50, 0, 0, 0, -1, 1, "L6"),
    ("W_SAMALAS", 2, "winter", 57, 0, 0, 0, 1, 0, "W_SAMALAS"),
    ("L7", 2, "state", 58, 0, 0, 0, 1, 0, "L7"),
    ("L7D", 2, "phase", 66, 0, 0, 0, 2, 0, "L7"),
    ("W_TAMBORA", 2, "winter", 76, 0, 0, 0, 1, 0, "W_TAMBORA"),
    ("L8", 2, "state", 80, 0, 0, 0, 0, 0, "L8"),
]
# Decision 20 (replaces decision 10's dry values): absolute dials against the baseline - L1 0/0 (green off; on a map
# that never was green L1 changes nothing), L2 0/+1, L3 0/+2 short then back to L2, L4 -1/0, L5 +1/0, L6 -1/+1,
# L7 +1/0 (deep phase +2/0), L8 0/0. Mid-game activation: the dials of the state current then count as zero (the
# module subtracts them; dry never below 0).
ROWS_MAX = 3                # cap of the cold rows (a winter in the deep Little Ice Age would be +3): 3 once r13-map
                            # confirms rows 3 in INTERFACE_DT_DM.md (decision 20), else 2
DRY_MAX = 2
SHORT_REST = {"L3": "L2"}   # the state whose dials an epoch of kind "short" falls back to after SHORT turns

NUMBERS = [
    ("FORECAST", 8, "turns between the forecast and the begin of a state at Normal speed (scaled by the speed percent)"),
    ("FORECAST_MAX", 24, "cap of the scaled forecast"),
    ("SPAN", 12, "decision 23: the MINIMUM turns of a state at Normal speed (scaled) - its pace is the cost budget below"),
    ("SPAN_MAX", 40, "cap of the scaled span"),
    ("WINTER", 6, "turns of a volcanic winter at Normal speed (scaled)"),
    ("WINTER_MAX", 18, "cap"),
    ("SHORT", 24, "turns a 'short' epoch (L3) holds its dials at Normal speed (scaled)"),
    ("SHORT_MAX", 72, "cap"),
    ("TURN_BUDGET", 1400, "decision 23: cost a pulse may spend in one turn, in hundredths of a unit (14 units, about 1.6 s on the player's PC)"),
    ("COST_TERRAIN", 100, "a terrain change with its redraw (bench A2: about 115 ms)"),
    ("COST_DROWN", 300, "a plot-type change: drowning, lake, emerging land (bench A2: about 0.3 s)"),
    ("COST_FEATURE", 2, "a feature-only change (about 1 ms), also a plot checked and skipped"),
    ("FISH_PERMILLE", 250, "chance (per mille, plot hash) that a drowned shelf plot without a stored sea bonus gets a fishing bonus"),
    ("DROWNED_LAND_MIN", 6, "owned shelf plots a player must lose to the sea for BUILDING_HZ_MARK_DROWNED_LAND"),
    ("STORY_SPACING", 8, "story pacer: a story may fire when game turn % STORY_SPACING == STORY_SHIFT and at least STORY_SPACING x rank turns after its state began"),
    ("STORY_SHIFT", 5, "free residues mod 8 were 1, 5, 6, 7 (CENSUS E2); DT takes 5"),
    ("MESSAGE_TIME", 16, "seconds a message stays"),
    ("ASK_AFTER", 2, "the question is asked from this many turns after activation on"),
    ("LOG_MAX", 500, "session log lines kept"),
    ("CITY_AREA_FLOOR", 40, "decision 30: at the end of the thaw every city stands on a land area of at least this many plots (or on the area it was founded on if that never was larger) - its land road is held"),
    ("UNIT_TELL_DISTANCE", 6, "decision 31: a unit moved off a changing plot further than this many plots is told to its owner"),
    ("EVAC_SAFE_RINGS", 10, "patch 13.1: a unit moved off a changing plot looks this many rings beyond the first legal plot for one the running pulse will not change under it"),
    ("ROAD_SEARCH_MAX", 6000, "decision 30: plots one land-road search may visit (a city whose road lies further is logged, nothing held)"),
]
FISH_BONUSES = ("BONUS_FISH", "BONUS_CLAM", "BONUS_CRAB")
FEATURE_FLOOD_PLAINS = "FEATURE_FLOOD_PLAINS"
SHELF_TERRAIN = "TERRAIN_HZ_SHELF"
# patch 13.1 (decision 38 b): freezes were COLOR_WHITE, invisible on ice and at far zoom - now COLOR_MAGENTA (1, 0, 1,
# Assets/XML/Interface/CIV4ColorVals.xml), a hue no other kind uses
OVERLAY_COLORS = {"drown": "COLOR_BLUE", "lakefill": "COLOR_BLUE", "freeze": "COLOR_MAGENTA", "seaice+": "COLOR_MAGENTA",
                  "thaw": "COLOR_GREEN", "green": "COLOR_GREEN", "lakedry": "COLOR_GREEN", "veg": "COLOR_GREEN",
                  "emerge": "COLOR_GREEN", "seaice-": "COLOR_GREEN", "dry": "COLOR_YELLOW", "coast": "",
                  "held": "COLOR_CYAN"}   # held: a drowning that does not happen (a city's doorstep or land road, decision 30)

# names, real models (EPOCHS_R13; checked against the sources in notes_DT.md) and the Book's clauses
NAME = {
    "T0": "The Glacial Maximum", "T1": "The First Warmth", "T2": "The Cold Returns", "T3": "Dawn of the Holocene",
    "T4": "The Great Drowning", "T5": "The Climatic Optimum", "L1": "The Drying", "L2": "The Great Drought",
    "W_THERA": "The Winter of Thera", "L3": "The Bronze Age Crisis", "L4": "The Roman Optimum", "L5": "The Dust Veil",
    "L6": "The Medieval Warmth", "W_SAMALAS": "The Winter of Samalas", "L7": "The Little Ice Age",
    "L7D": "The Deep Cold of the Little Ice Age", "W_TAMBORA": "The Year Without a Summer", "L8": "The Modern Warming",
}
MODEL = {
    "T0": "the Last Glacial Maximum, about 26,000 to 19,000 years ago; the sea about 120 metres lower",
    "T1": "the Bolling-Allerod warming from about 14,700 years ago and Meltwater Pulse 1A",
    "T2": "the Younger Dryas, about 12,900 to 11,700 years ago",
    "T3": "the abrupt warming about 11,700 years ago; the Bering land bridge cut about 11,000 years ago",
    "T4": "the 8.2-kiloyear event, the end of Lake Agassiz and of Doggerland (about 6200 BC)",
    "T5": "the Holocene thermal maximum and the African Humid Period, roughly 9,000 to 5,000 years ago",
    "L1": "the end of the African Humid Period, about 5,500 years ago",
    "L2": "the 4.2-kiloyear event, about 2200 BC",
    "W_THERA": "the eruption of Thera (Santorini), about 1600 BC",
    "L3": "the drought decades around 1200 BC",
    "L4": "the Roman Warm Period, about 250 BC to AD 400",
    "L5": "the dust veil of AD 536 and the Late Antique Little Ice Age to about 660",
    "L6": "the Medieval Climate Anomaly, about 950 to 1250",
    "W_SAMALAS": "the eruption of Samalas on Lombok, 1257",
    "L7": "the Little Ice Age, about 1300 to 1850",
    "L7D": "the Maunder Minimum, 1645 to 1715",
    "W_TAMBORA": "the eruption of Tambora in 1815 and the cold year 1816",
    "L8": "the warming since about 1850",
}
BOOK = {
    "T0": "the world lay in the grip of the last glacial maximum: ice covered the north, the seas stood low and the shelf plains were dry land",
    "T1": "the First Warmth came: the ice drew back and the first great meltwater pulse drowned the lowest shelf plains",
    "T2": "the cold returned within a lifetime, and the ice and the tundra came south again",
    "T3": "the Holocene dawned: the ice fled north, the land bridges were cut and the deserts turned green",
    "T4": "the Great Drowning took the last of the shelf plains, and the great lakes of the dry lands shrank",
    "T5": "the Climatic Optimum began, the warmest and greenest age of the young Holocene",
    "L1": "the Drying began: the green deserts withered and people gathered on the rivers",
    "L2": "the Great Drought struck and the deserts moved outward",
    "W_THERA": "Thera exploded, and a volcanic winter followed",
    "L3": "the drought decades of the Bronze Age Crisis came",
    "L4": "the Roman Optimum warmed the north and opened the mountain passes",
    "L5": "the Dust Veil darkened the sky and the cold came back",
    "L6": "the Medieval Warmth came, with droughts on the dry margins",
    "W_SAMALAS": "Samalas erupted, and a volcanic winter followed",
    "L7": "the Little Ice Age began: glaciers advanced and rivers froze",
    "L7D": "the Little Ice Age reached its deepest cold",
    "W_TAMBORA": "Tambora erupted, and the world had a year without a summer",
    "L8": "the Modern Warming began",
}

TEXTS = [
    # the shelf terrain (STEP 1; kept here so that one file holds every DT text)
    ("TXT_KEY_TERRAIN_HZ_SHELF", "Shelf Plain"),
    # patch 13.1 (decision 38 f): the pedia page's text box shows its first lines - the rules first, the history after
    ("TXT_KEY_TERRAIN_HZ_SHELF_PEDIA", "Shelf Plain is poor land (1 food, 0 production, 1 commerce) the sea has given up for a while. No city can be founded on it, but a city beside it may work it. When the thaw reaches a plain it drowns and becomes coast, with its roads and improvements, after a forecast. The eight plots around a city never drown, and a city on land that would end as a small island keeps a road of dry shelf to the mainland. When the ice age ends every Shelf Plain still dry becomes Plains for good.[NEWLINE][NEWLINE]At the height of the last ice age, some 26,000 to 19,000 years ago, the oceans stood more than a hundred metres below their present level and the shallow shelves fell dry. Beringia joined Asia to America, Doggerland joined Britain to Europe, Sunda and Sahul joined the islands of Southeast Asia and Australia. Grass, herds and hunters moved onto the new plains, until the sea came back - Doggerland was gone by about 6500 BC. In 1931 the trawler Colinda hauled up from the North Sea a lump of peat holding a barbed antler point."),
    # messages (%s1 / %d1 ... are the game's argument tokens)
    # [NUMn:one:many] = the game's singular / plural switch on argument n (core texts use it, e.g. [NUM1:turno:turnos])
    ("TXT_KEY_HZ_DT_MSG_FORECAST", "Forecast: %s1 will begin in %d2 [NUM2:turn:turns]."),
    ("TXT_KEY_HZ_DT_MSG_FORECAST_RISK", "Forecast: %s1 will begin in %d2 [NUM2:turn:turns]. The sea will take %d3 [NUM3:plot:plots] within reach of your cities, with %d4 [NUM4:improvement:improvements] and %d5 [NUM5:route:routes] of yours. The shore next to a city is kept: the eight plots around every city never drown, and no city loses its land road to the mainland."),
    ("TXT_KEY_HZ_DT_MSG_BEGIN", "%s1 has begun: the land will change in the turns ahead."),
    ("TXT_KEY_HZ_DT_MSG_BEGIN_QUIET", "%s1 has begun."),
    ("TXT_KEY_HZ_DT_MSG_WINTER_END", "The volcanic winter has passed."),
    ("TXT_KEY_HZ_DT_MSG_DROWNED", "The sea has taken %d1 [NUM1:plot:plots] of your land."),
    ("TXT_KEY_HZ_DT_MSG_OVERLAY_ON", "Forecast overlay on: blue drowns, magenta freezes, green thaws or greens, yellow dries, cyan would drown but is kept as it is for a city - its doorstep or its land road (Alt+Ctrl+F)."),
    ("TXT_KEY_HZ_DT_MSG_UNIT_MOVED", "The land under your %s1 changed: it was moved to the nearest place it may go."),
    ("TXT_KEY_HZ_DT_MSG_ROAD", "A land road to %s1 is kept: the shelf plots that join it to the mainland will not drown."),
    ("TXT_KEY_HZ_DT_MSG_OVERLAY_NONE", "No change of the land is forecast."),
    # the question (round 11's Surveyors form: one global trigger, one event per answer)
    # patch 13.1 (decision 38 c): the event panel shows the painting and the first lines - question and answers kept
    # short (test_dt.py: question <= 100 characters, each answer <= 36), the explanation is in each answer's hover
    ("TXT_KEY_EVENTTRIGGER_HZ_DT_QUESTION", "How alive should the world's climate be in this game? Point at an answer to read what it does."),
    ("TXT_KEY_EVENT_HZ_DT_LIVING", "Living - the climate moves the land"),
    ("TXT_KEY_EVENT_HZ_DT_LIVING_HELP", "The world's climate is not fixed. In the ages ahead the ice, the deserts and the seas move as they did in the real history of the Holocene, each change forecast several turns ahead. Climate epochs move the ice, the tree line, the desert margins and the sea ice, always on land without an improvement; city plots never change. The core global warming event is left to the climate of this round."),
    ("TXT_KEY_EVENT_HZ_DT_GENTLE", "Gentle - epochs, but the land stays"),
    ("TXT_KEY_EVENT_HZ_DT_GENTLE_HELP", "The epochs of the real Holocene come with their forecasts, stories and buildings, but after the thaw of an Ice Age world no plot is changed. The core global warming event is left to the climate of this round."),
    ("TXT_KEY_EVENT_HZ_DT_STILL", "Still - nothing after the thaw"),
    ("TXT_KEY_EVENT_HZ_DT_STILL_HELP", "No epochs, stories or changes of the land after the thaw; the core global warming event stays as it always was. An Ice Age world still thaws."),
    ("TXT_KEY_HZ_DT_ANSWERED", "The world's climate in this game: %s1."),
    ("TXT_KEY_HZ_DT_ANSWERED_BEFORE", "Another player has already chosen the world's climate for this game: %s1. Your answer does not change it."),
]
ANSWERS = (("LIVING", "Living"), ("GENTLE", "Gentle"), ("STILL", "Still"))

MARKER_BASE = ["BUILDING_HZ_MARK_ICE_AGE", "BUILDING_HZ_MARK_DROWNED_LAND"]
MAP_CATEGORIES = ("MAPCATEGORY_EARTH", "MAPCATEGORY_CISLUNAR", "MAPCATEGORY_LUNAR", "MAPCATEGORY_MARTIAN",
                  "MAPCATEGORY_VENUSIAN", "MAPCATEGORY_SOLAR_SYSTEM", "MAPCATEGORY_JOVIAN", "MAPCATEGORY_TITANIC")
# round 13 art (tools, 2026-12-05): the painter's hz_mark_ice_age (art/icons_r13_dt.py, staging/DT/art_DT.tsv; build_art
# pack writes it, and does not define these Types again - build_art.own_building_defines) is the button of EVERY marker
MARKER_BUTTON = "Art/Interface/Buttons/Horizons/hz_mark_ice_age.dds"
DROWNED_BUTTON = MARKER_BUTTON
QUESTION_ART = "Art/Event_Images/Horizons/hz_dt_question.dds"     # art_DT.tsv: hz_dt_question (event, 256 x 256)

WARN = []


def warn(s):
    WARN.append(s)


def esc(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    for ch in s:
        if ord(ch) > 127:
            raise SystemExit("non-ASCII text: %r" % s)
    if "%" in re.sub(r"%[sd][1-9]", "", s):
        raise SystemExit("percent sign in text: %r" % s)
    return s


def read_tsv(path):
    rows = []
    f = open(path, encoding="utf-8")
    head = None
    for line in f:
        line = line.rstrip("\r\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        cells = [c.strip() for c in line.split("\t")]
        if head is None:
            head = [c.lower() for c in cells]
            continue
        rows.append(dict(zip(head, cells)))
    return rows


IDS = [s[0] for s in STATES]


def stories():
    out = {}
    for b in ("FD", "YA"):
        p = os.path.join(STAGING, b, "stories_%s.tsv" % b)
        if not os.path.isfile(p):
            warn("no %s (stories of %s not wired yet - re-run when it exists)" % (os.path.relpath(p, STAGING), b))
            continue
        for r in read_tsv(p):
            t, st, ph = r.get("trigger", ""), r.get("state", ""), r.get("phase", "").lower()
            try:
                rk = int(r.get("rank", "0"))
            except ValueError:
                warn("%s: rank %r is not a number" % (t, r.get("rank"))); continue
            if not t.startswith("EVENTTRIGGER_"):
                warn("%s: not a trigger Type" % t); continue
            if st not in IDS:
                warn("%s: unknown state %r" % (t, st)); continue
            if ph not in ("during", "after"):
                warn("%s: phase %r (during / after)" % (t, ph)); continue
            if t in out:
                warn("%s: listed twice" % t)
            out[t] = (st, ph, rk, b)
    return out


# decision 34 b: what the story pacer checks of each trigger before it gives the lane turn (the engine checks these
# BEFORE it asks PythonCanDo, CvPlayer::isEventTriggerPossible / initTriggeredData / CvCity::isEventTriggerPossible)
REQ_TAGS_CHECKED = ("iMinPopulation", "iMaxPopulation", "bPickCity", "ObsoleteTechs")
REQ_TAGS_FREE = ("Type", "WorldNewsTexts", "TriggerTexts", "Events", "EventArt", "PythonCanDo", "iWeight", "iPercentGamesActive",
                 "bRecurring", "bGlobal", "bTeam", "bShowPlot", "iProbability", "bSinglePlayer")


def trigger_reqs(xml, st):
    """the requirement tuples of the triggers in st found in one trigger XML text; every requirement tag the pacer
    does not check is a warning (review S-D34-2: this file is edited with an editor - a Bash heredoc turned the
    backreference below into byte 0x01 once, and the value-tag warning never fired)"""
    out = {}
    x = re.sub(r"<!--.*?-->", "", xml, flags=re.S)
    for body in re.findall(r"<EventTriggerInfo>(.*?)</EventTriggerInfo>", x, re.S):
        m = re.search(r"<Type>\s*([^<\s]+)\s*</Type>", body)
        if not m or m.group(1) not in st:
            continue
        t = m.group(1)

        def num(tag):
            v = re.search(r"<%s>\s*(-?\d+)\s*</%s>" % (tag, tag), body)
            return v and int(v.group(1)) or 0
        ob = re.search(r"<ObsoleteTechs>(.*?)</ObsoleteTechs>", body, re.S)
        obs = ()
        if ob:
            obs = tuple(re.findall(r"<ObsoleteTech>\s*([^<\s]+)\s*</ObsoleteTech>", ob.group(1)))
        for tag, val in re.findall(r"<(\w+)>([^<]*)</\1>", body):
            if tag in REQ_TAGS_CHECKED or tag in REQ_TAGS_FREE or tag in ("ObsoleteTech", "Event", "Text", "Era"):
                continue
            if val.strip() not in ("", "0", "NONE", "-1"):
                warn("%s: <%s>%s</%s> is a requirement the story pacer does not check (decision 34 b)" % (t, tag, val.strip(), tag))
        for tag in re.findall(r"<(\w+)>\s*<", body):
            if tag not in REQ_TAGS_CHECKED and tag not in REQ_TAGS_FREE:
                warn("%s: <%s> list is a requirement the story pacer does not check (decision 34 b)" % (t, tag))
        out[t] = (num("iMinPopulation"), num("iMaxPopulation"), num("bPickCity"), obs)
    return out


def story_reqs(st):
    """trigger Type -> (min population, max population, pick city, (obsolete tech Types)) from the FD / YA trigger XML"""
    out = {}
    for b in ("FD", "YA"):
        p = os.path.join(STAGING, b, "Modules", "Horizons", "Horizons_%s_CIV4EventTriggerInfos.xml" % b)
        if not os.path.isfile(p):
            continue
        out.update(trigger_reqs(open(p, encoding="utf-8").read(), st))
    for t in st:
        if t not in out:
            warn("%s: no trigger XML found - the pacer checks nothing of it" % t)
    return out


def markers():
    names = list(MARKER_BASE)
    for p in sorted(glob.glob(os.path.join(STAGING, "*", "_work", "markers_for_DT.tsv"))):
        for tok in re.findall(r"BUILDING_HZ_MARK_[A-Z0-9_]+", open(p, encoding="utf-8").read()):
            if tok not in names:
                names.append(tok)
    for m in names:
        rest = m[len("BUILDING_HZ_MARK_"):]
        if rest in ("ICE_AGE", "DROWNED_LAND"):
            continue
        for pre in ("EPOCH_", "SEEN_"):
            if rest.startswith(pre) and rest[len(pre):] in IDS:
                break
        else:
            warn("marker %s is not of a known form (EPOCH_<state> / SEEN_<state>) - created, never granted" % m)
    return names


def marker_words(m):
    rest = m[len("BUILDING_HZ_MARK_"):]
    if rest == "ICE_AGE":
        # patch 13.1 (decision 38 d): a page without a city (Civilopedia, wonder splash) lists every PrereqInCityBuildings
        # entry with a red "Requires" (CvGameTextMgr.cpp 23722-23729 draws it whenever pCity is NULL) - the name says
        # that every city of such a game has it
        return ("Ice Age world (all its cities have it)", "This game began in an Ice Age world: the map was made at the last glacial maximum and thaws as the world advances.",
                "Granted in every city of a game whose map began in an Ice Age (an option of the C2C_Sol map). It has no effect of its own.")
    if rest == "DROWNED_LAND":
        return ("Drowned land", "This civilization has lost at least %d plots of its own shelf land to the returning sea, and remembers it." % dict((n[0], n[1]) for n in NUMBERS)["DROWNED_LAND_MIN"],
                "Granted in every city of a civilization that lost at least %d owned shelf plots to the sea. It has no effect of its own." % dict((n[0], n[1]) for n in NUMBERS)["DROWNED_LAND_MIN"])
    for pre, a, b in (("EPOCH_", "Epoch - %s", "Stands in every city while %s lasts. It has no effect of its own."),
                      ("SEEN_", "Remembered - %s", "Stands in every city once %s has begun, for the rest of the game. It has no effect of its own.")):
        if rest.startswith(pre) and rest[len(pre):] in NAME:
            n = NAME[rest[len(pre):]]
            return (a % n, "A record the game keeps of the world's climate: %s (%s)." % (n, MODEL[rest[len(pre):]]), b % n)
    return (rest.replace("_", " ").title(), "A record the game keeps of the world's climate.", "It has no effect of its own.")


def gen_data(st, mk):
    L = []
    w = L.append
    w("## HzDeepTimeData.py - Horizons pack, round 13 \"Deep Time\", batch DT: the tables of HzDeepTime.py.")
    w("## GENERATED by HorizonsDev/staging/DT/_work/gen_dt.py - do not edit by hand (change the generator and re-run it).")
    w("## Python 2.4.")
    w("")
    w("RECORD_MOD = \"Horizons\"")
    w("RECORD_KEY = \"deeptime\"")
    w("")
    for k, v, c in NUMBERS:
        w("%s = %d%s" % (k, v, (c and ("\t\t# " + c)) or ""))
    w("")
    w("# (id, act, kind, column, cold, sea, green, rows, dry, epoch) - DECISIONS_R13 10; see gen_dt.py for the fields")
    w("STATES = (")
    for s in STATES:
        w("\t%r," % (s,))
    w(")")
    w("ROWS_MAX = %d" % ROWS_MAX)
    w("DRY_MAX = %d" % DRY_MAX)
    w("SHORT_REST = %r" % (SHORT_REST,))
    w("FISH_BONUSES = %r" % (FISH_BONUSES,))
    w("FEATURE_FLOOD_PLAINS = %r" % FEATURE_FLOOD_PLAINS)
    w("SHELF_TERRAIN = %r" % SHELF_TERRAIN)
    w("OVERLAY_COLORS = {")
    for k in sorted(OVERLAY_COLORS):
        w("\t%r: %r," % (k, OVERLAY_COLORS[k]))
    w("}")
    for nm, tbl in (("NAME", NAME), ("MODEL", MODEL), ("BOOK", BOOK)):
        w("%s = {" % nm)
        for k in IDS:
            w("\t%r: %r," % (k, tbl[k]))
        w("}")
    w("ANSWERS = %r" % (tuple(a[1] for a in ANSWERS),))
    w("")
    w("# trigger Type -> (state, phase, rank, batch): the stories of FD / YA (canDoHzDeepTimeStory)")
    w("STORIES = {")
    for k in sorted(st):
        w("\t%r: %r," % (k, st[k]))
    w("}")
    w("# trigger Type -> (min population, max population, pick city, (obsolete tech Types)): what the pacer checks (decision 34 b)")
    w("STORY_REQ = {")
    rq = story_reqs(st)
    for k in sorted(rq):
        w("	%r: %r," % (k, rq[k]))
    w("}")
    w("# every marker building of DT (the module grants those of the forms ICE_AGE, DROWNED_LAND, EPOCH_<id>, SEEN_<id>)")
    w("MARKERS = (")
    for m in mk:
        w("\t%r," % m)
    w(")")
    w("")
    w("# the World page (History screen) - English, like HzHistoryText")
    w("WORLD = {")
    for k, v in (("tab", "World"), ("title", "The World's Climate"), ("now", "Now: %(name)s (since the game date %(year)s)"),
                 ("now_before", "Now: %(name)s (since before this game's climate was recorded)"),
                 ("now_none", "Now: the climate as the world began it"), ("model", "Real history: %(model)s"),
                 ("next", "Forecast: %(name)s, in %(turns)d turns"), ("running", "Changing now: %(name)s - %(done)d of %(total)d plots"),
                 ("next_none", "No change of the climate is forecast yet."), ("answer", "This game's climate: %(answer)s"),
                 ("answer_none", "This game's climate: not chosen yet (Living until then)"),
                 ("curve", "Cold (rows of ice and tundra against the world's baseline) through the game"),
                 ("counts", "What the climate has done to the land"), ("overlay", "Show the forecast on the map (Alt+Ctrl+F)"),
                 ("drowned_me", "Plots of your land the sea has taken: %(n)d"), ("ice", "This world began in an Ice Age."),
                 ("list_head", "The climate in this game (dates of the game's calendar, not of real history)"),
                 ("past", "%(year)s  %(name)s"), ("past_before", "-  %(name)s (before this game's climate was recorded)")):
        w("\t%r: %r," % (k, v))
    w("}")
    w("KIND_WORDS = {")
    for k, v in (("freeze", "frozen"), ("thaw", "thawed"), ("dry", "dried"), ("green", "greened"), ("veg", "forest and grass changed"),
                 ("seaice+", "sea ice formed"), ("seaice-", "sea ice melted"), ("lakedry", "lakes fallen dry"), ("lakefill", "lakes filled"),
                 ("drown", "drowned by the sea"), ("emerge", "risen from the sea"), ("coast", "coast waters changed")):
        w("\t%r: %r," % (k, v))
    w("}")
    p = os.path.join(DT, "Python", "Contrib", "HzDeepTimeData.py")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", newline="\n").write("\n".join(L) + "\n")
    return p


HEAD_X = "<?xml version='1.0' encoding='UTF-8'?>\n"


def write(rel, text):
    p = os.path.join(DT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", newline="\n").write(text)
    return p


def gen_buildings(mk):
    L = [HEAD_X, "<!-- Horizons module, batch DT (round 13 \"Deep Time\"): the hidden marker buildings of the world's climate - granted and withdrawn by HzDeepTime.py, never built (iCost -1). Generated by _work/gen_dt.py - do not edit by hand. -->\n",
         "<Civ4BuildingInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml\">\n\t<BuildingInfos>\n"]
    A = ["<?xml version=\"1.0\"?>\n<!-- Horizons module, batch DT: buttons of the climate markers (existing core art). Generated by _work/gen_dt.py. -->\n",
         "<Civ4ArtDefines xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" xsi:noNamespaceSchemaLocation=\"..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd\">\n\t<BuildingArtInfos>\n"]
    for m in mk:
        art = "ART_DEF_" + m
        L.append("\t\t<!-- MARKER (batch DT): granted and withdrawn by HzDeepTime.py, never built -->\n\t\t<BuildingInfo>\n")
        L.append("\t\t\t<Type>%s</Type>\n" % m)
        for tag, suf in (("Description", ""), ("Civilopedia", "_PEDIA"), ("Strategy", "_STRATEGY"), ("Help", "_HELP")):
            L.append("\t\t\t<%s>TXT_KEY_%s%s</%s>\n" % (tag, m, suf, tag))
        L.append("\t\t\t<Advisor>ADVISOR_GROWTH</Advisor>\n\t\t\t<ArtDefineTag>%s</ArtDefineTag>\n" % art)
        L.append("\t\t\t<bNeverCapture>1</bNeverCapture>\n\t\t\t<bNukeImmune>1</bNukeImmune>\n\t\t\t<iCost>-1</iCost>\n\t\t\t<iAsset>0</iAsset>\n\t\t\t<fVisibilityPriority>1</fVisibilityPriority>\n\t\t\t<MapCategoryTypes>\n")
        for c in MAP_CATEGORIES:
            L.append("\t\t\t\t<MapCategoryType>%s</MapCategoryType>\n" % c)
        L.append("\t\t\t</MapCategoryTypes>\n\t\t</BuildingInfo>\n")
        btn = (m.endswith("DROWNED_LAND") and DROWNED_BUTTON) or MARKER_BUTTON
        A.append("\t\t<BuildingArtInfo>\n\t\t\t<Type>%s</Type>\n\t\t\t<LSystem/>\n\t\t\t<bAnimated>0</bAnimated>\n\t\t\t<fScale>0</fScale>\n\t\t\t<fInterfaceScale>0</fInterfaceScale>\n\t\t\t<NIF/>\n\t\t\t<KFM/>\n\t\t\t<Button>%s</Button>\n\t\t</BuildingArtInfo>\n" % (art, btn))
    L.append("\t</BuildingInfos>\n</Civ4BuildingInfos>\n")
    A.append("\t</BuildingArtInfos>\n</Civ4ArtDefines>\n")
    return [write("Modules/Horizons/Horizons_DT_CIV4BuildingInfos.xml", "".join(L)),
            write("Modules/Horizons/Horizons_DT_CIV4ArtDefines_Building.xml", "".join(A))]


def core_global_warming():
    """The core EVENTTRIGGER_GLOBALWARMING entry, comments blanked, read from the live XML (restated whole: a sparse
    merge entry would lose EventArt - CvEventTriggerInfo::copyNonDefaults, c2cbuild15 CvInfos.cpp 22798-22905)."""
    p = os.path.join(ASSETS, "XML", "Events", "CIV4EventTriggerInfos.xml")
    s = open(p, encoding="utf-8", errors="replace").read()
    s = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s, flags=re.S)
    m = re.search(r"<EventTriggerInfo>\s*<Type>EVENTTRIGGER_GLOBALWARMING</Type>.*?</EventTriggerInfo>", s, re.S)
    if not m:
        raise SystemExit("EVENTTRIGGER_GLOBALWARMING not found in the core XML")
    e = m.group(0)
    if "<PythonCanDo>" in e:
        raise SystemExit("the core global warming trigger already has a PythonCanDo - the guard needs a new design")
    lines = [ln.rstrip() for ln in e.split("\n") if ln.strip()]
    body = "\n".join("\t\t" + ln.strip() if i in (0, len(lines) - 1) else ln for i, ln in enumerate(lines))
    # normalise indentation: three tabs inside the entry
    out = []
    depth = 2
    for ln in [x.strip() for x in lines]:
        if ln.startswith("</"):
            depth -= 1
        out.append("\t" * depth + ln)
        if ln.startswith("<") and not ln.startswith("</") and not ln.endswith("/>") and "</" not in ln:
            depth += 1
    body = "\n".join(out)
    body = body.replace("\t\t\t<bShowPlot>0</bShowPlot>", "\t\t\t<bShowPlot>0</bShowPlot>\n\t\t\t<PythonCanDo>hzDeepTimeWarmingCanDo</PythonCanDo>")
    if "hzDeepTimeWarmingCanDo" not in body:
        raise SystemExit("could not place the PythonCanDo in the global warming trigger")
    return body


def gen_events():
    T = [HEAD_X, "<!-- Horizons module, batch DT (round 13 \"Deep Time\"). THE QUESTION: asked once per game, to a human player (global, not recurring, iWeight -1 - round 11's Surveyors form); its three events are the answers Living / Gentle / Still (HzDeepTime.py records the answer; no human seat = Living without a question). THE CORE GLOBAL WARMING trigger, restated whole from Assets/XML/Events/CIV4EventTriggerInfos.xml with one line added: PythonCanDo hzDeepTimeWarmingCanDo refuses it while the game's answer is Living or Gentle (DECISIONS_R13 11); under Still, and whenever the module fails, it is the core event as before. Generated by _work/gen_dt.py - do not edit by hand. -->\n",
         "<Civ4EventTriggerInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml\">\n\t<EventTriggerInfos>\n"]
    T.append("\t\t<EventTriggerInfo>\n\t\t\t<Type>EVENTTRIGGER_HZ_DT_QUESTION</Type>\n\t\t\t<TriggerTexts>\n\t\t\t\t<TriggerText>\n\t\t\t\t\t<Text>TXT_KEY_EVENTTRIGGER_HZ_DT_QUESTION</Text>\n\t\t\t\t\t<Era>NONE</Era>\n\t\t\t\t</TriggerText>\n\t\t\t</TriggerTexts>\n")
    T.append("\t\t\t<EventArt>%s</EventArt>\n" % QUESTION_ART)
    T.append("\t\t\t<iPercentGamesActive>100</iPercentGamesActive>\n\t\t\t<iWeight>-1</iWeight>\n\t\t\t<Events>\n")
    for k, n in ANSWERS:
        T.append("\t\t\t\t<Event>EVENT_HZ_DT_%s</Event>\n" % k)
    T.append("\t\t\t</Events>\n\t\t\t<bRecurring>0</bRecurring>\n\t\t\t<bGlobal>1</bGlobal>\n\t\t\t<bShowPlot>0</bShowPlot>\n\t\t\t<PythonCanDo>hzDeepTimeCanAsk</PythonCanDo>\n\t\t</EventTriggerInfo>\n")
    T.append(core_global_warming() + "\n")
    T.append("\t</EventTriggerInfos>\n</Civ4EventTriggerInfos>\n")
    E = [HEAD_X, "<!-- Horizons module, batch DT: the three answers of the climate question (global: the answer holds for the whole game). Generated by _work/gen_dt.py - do not edit by hand. -->\n",
         "<Civ4EventInfos xmlns=\"x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml\">\n\t<EventInfos>\n"]
    for k, n in ANSWERS:
        E.append("\t\t<EventInfo>\n\t\t\t<Type>EVENT_HZ_DT_%s</Type>\n\t\t\t<Description>TXT_KEY_EVENT_HZ_DT_%s</Description>\n\t\t\t<bGlobal>1</bGlobal>\n" % (k, k))
        E.append("\t\t\t<PythonCallback>hzDeepTimeAnswer</PythonCallback>\n\t\t\t<PythonHelp>hzDeepTimeAnswerHelp</PythonHelp>\n")
        E.append("\t\t\t<Button>,Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5</Button>\n\t\t\t<iAIValue>1</iAIValue>\n\t\t</EventInfo>\n")
    E.append("\t</EventInfos>\n</Civ4EventInfos>\n")
    return [write("Modules/Horizons/Horizons_DT_CIV4EventTriggerInfos.xml", "".join(T)),
            write("Modules/Horizons/Horizons_DT_CIV4EventInfos.xml", "".join(E))]


TEXT_ROWS = {}


def check_descriptions(files):
    """decision 34 c: the engine reads a <Description> through getObjectText (c2cbuild15 CvInfos.cpp 116-125), which
    splits the text into grammatical forms at each ':' and shows the first - a building name or an event option
    button (CvDLLButtonPopup.cpp 2361/2366) would end at the colon. Help, Civilopedia and Strategy go through getText
    (CvInfos.cpp 149-167) and are not cut. Stops the run on a ':' in any Description text this generator writes."""
    bad = []
    for f in files:
        if not f.endswith(".xml"):
            continue
        x = re.sub(r"<!--.*?-->", "", open(f, encoding="utf-8").read(), flags=re.S)
        for k in re.findall(r"<Description>\s*([^<\s]+)\s*</Description>", x):
            v = TEXT_ROWS.get(k)
            if v is not None and ":" in v:
                bad.append("%s = %r" % (k, v))
    if bad:
        raise SystemExit("a ':' in a Description (the game shows only the text before it): " + "; ".join(bad))
    return 0


def gen_text(mk):
    rows = list(TEXTS)
    for k in IDS:
        rows.append(("TXT_KEY_HZ_DT_STATE_%s" % k, NAME[k]))
    for m in mk:
        d, ped, hlp = marker_words(m)
        rows += [("TXT_KEY_%s" % m, d), ("TXT_KEY_%s_PEDIA" % m, ped), ("TXT_KEY_%s_STRATEGY" % m, "A record of the world's climate: it has no effect of its own."),
                 ("TXT_KEY_%s_HELP" % m, hlp)]
    TEXT_ROWS.clear()
    TEXT_ROWS.update(dict(rows))
    seen = {}
    L = [HEAD_X, "<!-- Horizons module, batch DT (round 13 \"Deep Time\"): texts of the run-time climate module and the shelf terrain. Generated by _work/gen_dt.py - do not edit by hand. Sources in _work/notes_DT.md. -->\n",
         "<Civ4GameText xmlns=\"http://www.firaxis.com\" xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\" xsi:schemaLocation=\"http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd\">\n"]
    for k, v in rows:
        if k in seen:
            raise SystemExit("text key twice: " + k)
        seen[k] = 1
        L.append("\t<TEXT>\n\t\t<Tag>%s</Tag>\n\t\t<English>%s</English>\n\t</TEXT>\n" % (k, esc(v)))
    L.append("</Civ4GameText>\n")
    return [write("XML/GameText/Modules/Horizons/Horizons_DT_CIV4GameText.xml", "".join(L))]


def main():
    st = stories()
    mk = markers()
    for s in st.values():
        pass
    files = [gen_data(st, mk)] + gen_buildings(mk) + gen_events() + gen_text(mk)
    import xml.etree.ElementTree as ET
    for f in files:
        if f.endswith(".xml"):
            ET.parse(f)
    check_descriptions(files)
    print("stories %d, markers %d" % (len(st), len(mk)))
    for f in files:
        print("wrote", os.path.relpath(f, DT))
    for x in WARN:
        print("WARN", x)


if __name__ == "__main__":
    main()
