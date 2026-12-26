## HzHistoryText.py - Horizons pack, round 12 "Worldwright", Act III "History", batch JK: the words of the History
## screen (HzHistory.py). Hand-written, English only, ASCII only; no percent sign ever reaches the screen (the game's
## text widgets treat it specially; the named fields below are filled by Python before display). Templates are
## Python "%(name)s" strings; the names they use are filled by HzHistory.py from the game's records only - a template never adds a fact of its own (no motive, no place, no number that the
## records do not give).
##
## A template list is picked from by HzHistory._pick (a fixed function of turn, kind and count), so the same game
## always reads the same, and two neighbouring paragraphs rarely use the same words.
## Python 2.4 (the game's interpreter).

# ------------------------------------------------------------------------------------------- screen labels
TITLE = "A History of %(civ)s"
TAB_BOOK = "Book"
TAB_LEDGER = "Ledger"
EXIT = "Exit"
PREV = "<< previous chapter"
NEXT = "next chapter >>"
PROLOGUE = "Prologue"
CONTENTS = "Chapters"
BUTTON_HOVER = "History"
HOTKEY_HINT = "Alt+Ctrl+H"
LEDGER_HEAD = ("Part", "Name", "Standing", "When")
NOTHING_YET = "Nothing has been recorded yet."
CHAPTER_SPAN = "%(from)s to %(to)s, turns %(t0)d to %(t1)d"
CHAPTER_SPAN_ONE = "%(from)s, turn %(t0)d"
CAPTION = "%(name)s, %(where)s%(when)s"

ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV", "XVI",
	"XVII", "XVIII", "XIX", "XX", "XXI", "XXII", "XXIII", "XXIV")
NUMBER_WORDS = ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven",
	"twelve")
ORDINAL = ("first", "second", "third", "fourth", "fifth")

# ------------------------------------------------------------------------------------------- the prologue
PROLOGUE_TEXT = (
	"This is the history of %(people)s as the records of the realm keep it, from %(start)s to %(now)s: "
	"%(turns)s turns of the game."
)
PROLOGUE_COUNTS = "The realm counts %(cities)s cities today. "
PROLOGUE_WONDERS = "The records name %(wonders)s world wonders raised by %(people)s. "
PROLOGUE_RECORD = (
	"Discoveries, new ages and the realm's own losses are written into these pages from %(from)s on, when this "
	"history was first kept; for the years before, the book reads what the cities, their buildings and the "
	"world's records still remember."
)
PROLOGUE_RECORD_ALL = "These pages have been kept since the first turn of the game."
PROLOGUE_NO_EVENTS = (
	"The stories, races and sagas of the pack are told in these pages only where the game still remembers them."
)
PROLOGUE_CHAPTERS = "The book has %(n)s chapters, one for each age the realm has passed through."
PROLOGUE_CHAPTER_ONE = "The book has one chapter so far: the realm has not yet left its first age."
EMPTY_GAME = "The history of %(people)s begins now. " + NOTHING_YET

# ------------------------------------------------------------------------------------------- what leads a paragraph
# DECISIONS_R12 10 (5): the clauses of a paragraph are ordered by these weights (higher first); equal weights keep the
# order in which HzHistory._clauses makes them. A kind not listed weighs 10.
WEIGHT = {
	"first_city": 100, "techfirst": 90, "war_on_us": 88, "war_by_us": 86, "religion": 84, "golden": 82,
	"glory": 80, "capture": 78, "lost": 76, "razed": 74, "destiny": 72, "filter": 70, "wonder": 66, "project": 62,
	"found": 58, "acquire": 56, "peace": 54, "corp": 52, "gp": 50, "pack": 44, "national": 40, "tech": 36,
	"civic": 32, "culture": 28, "golden_end": 24, "event": 20, "work": 18,
}

# ------------------------------------------------------------------------------------------- articles
# DECISIONS_R12 10 (3), HzHistory._the: "the" before "X of Y" and before a name ending in one of ARTICLE_NOUNS; never
# before "The ...", a possessive, the mod's "LL" landmarks, culture names, a name ending in one of ARTICLE_NO_LAST
# (places) or starting with one of ARTICLE_NO_FIRST (figures and persons named "X of Y").
ARTICLE_NOUNS = ("Festival", "Footprints", "Pebble", "Flute", "Wheel", "System", "Workshop", "Ropeways", "Bath",
	"Garden", "Gardens", "Library", "Temple", "Pyramid", "Pyramids", "Tower", "Wall", "Walls", "Gate", "Lighthouse",
	"Statue", "Colossus", "Academy", "Institute", "Hall", "House", "Society", "College", "Exchange", "Laboratory",
	"Company", "Observatory", "Museum", "Theatre", "Theater", "Palace", "Forum", "Market", "Bazaar", "Canal",
	"Bridge", "Dam", "Mausoleum", "Oracle", "Arena", "Circus", "Stadium", "Monument", "Obelisk", "Needle", "Stele",
	"Stelae", "Tablet", "Tablets", "Codex", "Atlas", "Archive", "Vault", "Forge", "Foundry", "Shipyard", "Harbour",
	"Harbor", "Port", "Granary", "Mill", "Works", "Office", "Trust", "Lodge", "Seminary", "Lyceum", "Commission",
	"Council", "Court", "Courts", "Shrine", "Sanctuary", "Cathedral", "Church", "Mosque", "Monastery", "Abbey",
	"School", "University", "Ring", "Circle", "Mound", "Mounds", "Dolmen", "Spears", "Leaping", "Dance", "Feast",
	"Trail", "Road", "Route", "Way", "Path", "Kilns", "Ovens", "Store", "Storehouse", "Network", "Machine", "Engine",
	"Telescope", "Array", "Station", "Elevator")
ARTICLE_NO_LAST = ("Cave", "Caves", "Gorge", "Island", "Islands", "Crossing", "Shelter", "Hills", "Mountain", "Mount",
	"Valley", "Lake", "River", "Falls", "Site", "Point", "Rock", "Springs", "Henge")
ARTICLE_NO_FIRST = ("Venus", "Saint", "St.", "St", "Mount", "Lake", "King", "Queen")

# ------------------------------------------------------------------------------------------- paragraph openers
# %(a)s / %(b)s are the dates that begin and end the span (the game's own year strings)
OPEN_SPAN = (
	"Between %(a)s and %(b)s, ",
	"In the years from %(a)s to %(b)s, ",
	"From %(a)s until %(b)s, ",
	"In the span between %(a)s and %(b)s, ",
)
OPEN_FIRST = (
	"In the first years of the age, between %(a)s and %(b)s, ",
	"As the age began, from %(a)s to %(b)s, ",
)
OPEN_LAST = (
	"In the latest years, from %(a)s to %(b)s, ",
	"Most recently, between %(a)s and %(b)s, ",
)
QUIET = (
	"The records of the realm are silent from %(a)s to %(b)s.",
	"From %(a)s to %(b)s the records name no event of the realm.",
)

# ------------------------------------------------------------------------------------------- clauses by kind
# Each clause starts in lower case (it may follow an opener) and has no final full stop.
FIRST_CITY = (
	"%(people)s founded %(city)s, the first of their cities",
	"%(city)s was founded, the first city of %(people)s",
)
CITIES_ONE = (
	"%(people)s founded %(list)s",
	"a new city, %(list)s, was founded",
	"%(list)s was founded",
)
CITIES_MANY = (
	"%(people)s founded %(nword)s cities: %(list)s",
	"%(nword)s new cities were founded: %(list)s",
	"%(list)s were founded",
)
ACQUIRED = (
	"%(list)s, founded by %(other)s, came into the realm",
	"the realm gained %(list)s, a city founded by %(other)s",
)
ACQUIRED_MANY = (
	"%(nword)s cities founded by other peoples came into the realm: %(list)s",
	"the realm gained %(list)s, cities first founded by other peoples",
)
CAPTURED = (
	"the realm captured %(list)s",
	"%(list)s fell to the realm",
)
CITY_LOST = (
	"the realm lost %(list)s",
	"%(list)s passed out of the realm",
)
CITY_RAZED = (
	"%(list)s was razed",
	"the realm razed %(list)s",
)
WONDERS_ONE = (
	"the realm completed %(list)s",
	"%(list)s rose",
	"the builders of the realm finished %(list)s",
)
WONDERS_MANY = (
	"the builders of the realm raised %(nword)s world wonders: %(list)s",
	"%(nword)s world wonders rose in the realm: %(list)s",
	"the realm completed %(list)s",
)
NATIONAL = (
	"the nation finished %(list)s",
	"%(list)s were completed among the great works of the nation",
	"the great works of the nation grew by %(list)s",
)
NATIONAL_ONE = (
	"the nation finished %(list)s",
	"%(list)s was completed among the great works of the nation",
)
PACK_WORKS = (
	"%(list)s came to stand in the realm",
	"the realm gained %(list)s",
)
CULTURES = (
	"the realm took in the ways of %(list)s",
	"the ways of %(list)s became part of the realm",
)
GOLDEN_AGE = (
	"a golden age began %(when)s",
	"%(people)s entered a golden age %(when)s",
)
GOLDEN_AGES = (
	"%(nword)s golden ages began, the first %(when)s",
)
GOLDEN_END = (
	"the golden age ended %(when)s",
)
AGE_OF_GLORY = (
	"an Age of Glory was proclaimed when %(list)s was completed",
	"the completion of %(list)s proclaimed an Age of Glory",
)
GREAT_PEOPLE = (
	"%(who)s was born in %(city)s",
	"%(city)s saw the birth of %(who)s",
)
GREAT_PEOPLE_MANY = (
	"the realm saw the birth of %(list)s",
	"%(nword)s great people were born: %(list)s",
)
RELIGION = (
	"%(name)s was founded in %(city)s",
	"the faith of %(name)s was founded in %(city)s",
)
RELIGION_MANY = (
	"%(nword)s faiths were founded in the realm: %(list)s",
)
CORPORATION = (
	"%(name)s was incorporated in %(city)s",
)
CORPORATION_MANY = (
	"%(nword)s corporations were founded in the realm: %(list)s",
)
CIVICS = (
	"%(people)s adopted %(list)s",
	"new ways took hold: %(list)s",
	"the realm turned to %(list)s",
)
TECHS = (
	"the scholars of the realm mastered %(list)s",
	"%(people)s learned %(list)s",
	"the realm came to know %(list)s",
)
TECHS_ALSO_FIRST = (
	"and before any other people %(list)s",
	"and, first of all peoples, %(list)s",
)
TECHS_FIRST_ALL = "before any other people"
TECH_FIRST_REPLAY = (
	"%(people)s were the first of all peoples to discover %(list)s",
)
ERA_BEGAN = (
	"the realm entered the %(era)s era %(when)s",
)
WAR_ON_US = (
	"%(list)s declared war on the realm",
)
WAR_BY_US = (
	"the realm declared war on %(list)s",
)
PEACE = (
	"peace was made with %(list)s",
	"the realm made peace with %(list)s",
)
PROJECTS = (
	"the realm completed the project %(list)s",
)
DESTINY = (
	"on the road of the %(road)s destiny the realm reached %(list)s",
)
FILTER_WARNING = (
	"the realm was warned of %(list)s",
)
FILTER_TRIAL = (
	"the realm faced the trial of %(list)s",
)
EVENTS = (
	"the annals keep %(nword)s episodes of these years: %(list)s",
	"the annals remember %(nword)s episodes: %(list)s",
)
EVENTS_ONE = (
	"the annals remember %(list)s",
)
EVENT_ITEM = "%(kind)s, when the realm chose: \"%(choice)s\""
EVENT_ITEM_PLAIN = "%(kind)s"
EARTHWORKS = (
	"the realm completed %(nword)s works of the land: %(list)s",
)

# ------------------------------------------------------------------------------------------- the age in numbers
NUMBERS_INTRO = "The age in numbers: "
NUMBERS_CITIES = "%(n)s of today's cities stood at its end"
NUMBERS_BUILT = "%(n)s buildings were raised in the realm"
NUMBERS_BUILT_PART = "%(n)s buildings were raised in its %(k)s oldest cities alone"
NUMBERS_GROW = (
	"its %(what)s grew %(fold)s",
	"its %(what)s rose %(fold)s",
)
NUMBERS_FALL = "its %(what)s fell to %(frac)s of what it was"
STAT_NAMES = (("agriculture", "harvests"), ("industry", "industry"), ("economy", "economy"), ("culture", "culture"))

# ------------------------------------------------------------------------------------------- the world
WORLD_INTRO = "Beyond the borders: "
WORLD_RELIGION = "%(list)s was founded among other peoples"
WORLD_RELIGIONS = "%(list)s were founded among other peoples"
WORLD_DESTROYED = "the %(list)s civilization was destroyed"
WORLD_DESTROYED_MANY = "the %(list)s civilizations were destroyed"
WORLD_NEW = "new powers arose: %(list)s"
WORLD_WONDERS = "other peoples raised %(n)s world wonders, among them %(list)s"
WORLD_WONDER_ONE = "other peoples raised %(list)s"

# ------------------------------------------------------------------------------------------- the Ledger
LEDGER_SECTIONS = {
	"capstone": "Threads and capstones",
	"destiny": "Destinies",
	"filter": "Great Filters",
	"race": "World races",
	"saga": "Sagas",
	"spirit": "Spirit of the Age",
	"legacy": "Legacy sets",
	"charter": "Habitat charters",
	"civic": "Pack civic categories",
	"work": "Works of the land",
}
LEDGER_ORDER = ("capstone", "destiny", "filter", "race", "saga", "spirit", "legacy", "charter", "civic", "work")
ST_BUILT = "built in %(city)s"
ST_BUILT_NOCITY = "built"
ST_NOT_BUILT = "not built"
ST_AGE = "built, Age of Glory proclaimed"
ST_REACHED = "reached"
ST_NOT_REACHED = "not reached"
ST_WON = "won by the realm"
ST_WON_BY = "won by %(other)s"
ST_OPEN = "open"
ST_SAGA = "%(k)s of 4 chapters"
ST_SPIRIT = "%(name)s"
ST_SPIRIT_NONE = "none chosen"
ST_CHARTER = "rung %(k)s of 5: %(name)s"
ST_CHARTER_NONE = "no rung"
ST_FILTER = "warned"
ST_FILTER_TRIAL = "trial met"
ST_FILTER_NONE = "not met"
ST_FILTER_ANSWER = "answered: %(answer)s"
ST_CIVIC = "%(name)s"
ST_COUNT = "%(n)s"
FILTER_NAME = "Filter %(k)s (%(era)s era)"
LEDGER_EMPTY = "None of the pack's systems is present in this game."
# DECISIONS_R12 10: what has begun + one summary line per section; the toggle shows every row
LEDGER_AHEAD = "Show what lies ahead"
LEDGER_BEGUN = "Show only what has begun"
SUMMARY = "%(n)s %(what)s, %(k)s %(done)s"
SUMMARY_NONE = "%(n)s %(what)s, none %(done)s yet"
LEDGER_SUMMARY = {
	"capstone": ("capstones", "built"),
	"destiny": ("destiny stations", "reached"),
	"filter": ("Great Filters", "met"),
	"race": ("world races", "decided"),
	"saga": ("sagas", "begun"),
	"spirit": ("eras with a Spirit of the Age", "chosen"),
	"legacy": ("legacy crowns", "built"),
	"charter": ("charter lines", "begun"),
	"civic": ("pack civic categories", "in use"),
	"work": ("kinds of works of the land", "done"),
}
