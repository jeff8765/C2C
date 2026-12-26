# gen_lo.py - batch LO (round 15 "The Long Voyages"): writes the GameText file of the Voyages tab and its art define.
# Python 3.11. Run: python gen_lo.py [--check]   (--check writes nothing and exits 1 on any difference or fault)
# Checks too: every TXT_KEY_HZ_LO_* the module asks for is in TEXTS (and no text is unused); the module's STARS table
# equals _work\stars_LO.tsv (the fetched Starbox coordinates).
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LO = os.path.dirname(HERE)
MODULE = os.path.join(LO, "Python", "Contrib", "HzVoyagesScreen.py")
OUT_TEXT = os.path.join(LO, "XML", "GameText", "Modules", "Horizons", "Horizons_LO_CIV4GameText.xml")
OUT_ART = os.path.join(LO, "Modules", "Horizons", "Horizons_LO_CIV4ArtDefines_Interface.xml")
PLATE_PATH = "Art/Interface/Screens/Horizons/hz_lo_sky_chart.dds"

K = "TXT_KEY_HZ_LO_"
TEXTS = [
	("TAB", "Voyages"),
	("TITLE", "The Long Voyages"),
	("COL_STAR", "Star"),
	("COL_OWNER", "Owner"),
	("COL_LAUNCHED", "Launched"),
	("COL_ARRIVAL", "Arrival"),
	("COL_STAGE", "Stage"),
	("COL_NEXT", "Next word"),
	("COL_GIVES", "Colony gives"),
	("GONE", "%s1 (gone)"),
	("AFTER_END", "after the game's end"),
	("AWAITED", "word awaited"),
	("UNHEARD", "no word reaches us"),
	("UNDER_WAY", "under way"),
	("ALL_HEARD", "all four heard"),
	("IN_TURNS", "in %d1 turns"),
	("NOTHING_YET", "nothing yet"),
	("MORE", "and %d1 more"),
	("RING", "%d1 ly"),
	("SUN", "Sun"),
	("RIM", "%s1, %s2 ly"),
	("CAPTION", "The near stars seen from above the Earth's north pole: direction is right ascension (0h at the top), "
		"distance is true to scale; TRAPPIST-1 lies far beyond the rim. Each ship is a dot on its way, in its owner's "
		"colour."),
	("EMPTY", "No ship known to us has left for the stars yet."),
	("BAD", "The ledger of the voyages cannot be read just now. It is rebuilt from the Departure Halls at the start of "
		"a coming turn."),
	("ABSENT", "The ledger of the long voyages is not installed, so there is nothing to show here."),
	("BROKEN", "The Voyages page could not be drawn. The ledger itself is untouched; the error is written to "
		"PythonErr.log."),
	("COUNT", "Ships in the ledger: %d1 of ours, %d2 of others."),
	("NEXT_WORD", "Next word for us: %s1 (%s2), in %d3 turns."),
	("NEXT_LATE", "Next word for us, from %s1, comes only after the game's last turn."),
	("LEGEND", "A year with a question mark is expected; without it, word has confirmed it. The next word and what a "
		"colony gives are shown for our own ships only. Grey: an unknown power, or a ship whose people at home are "
		"gone."),
	("HINT", "Click a star or a row for its card."),
	("LIGHT", "Light, and every message from there, takes %s1 years to reach us."),
	("CARD_NONE", "No ship has left for this star."),
	("CARD_AFTER_END", "%s1, after the game's last turn"),
	("CARD_OWN", "Our %s1 left in %s2 on a voyage of some %d3 years; expected arrival %s4."),
	("CARD_WAY", "It has covered %d1 percent of the way."),
	("CARD_NEXT", "Word of its %s1 is due in %s2, %d3 turns from now."),
	("CARD_NEXT_LATE", "Word of its %s1 reaches us only in %s2, after the game's last turn."),
	("CARD_DONE", "All four stages have been heard: the colony is a daughter world."),
	("CARD_UNKNOWN", "A ship of an unknown power left for this star in %s1; expected arrival %s2. Its word does not "
		"reach us."),
	("CARD_NOWORD", "no word yet"),
	("CARD_OTHER", "The %s1 %s2 left in %s3; expected arrival %s4. Last word heard: %s5."),
	("CARD_ORPHAN", "Those who sent this ship are gone. It flies on, and its news, when it comes, reaches only the "
		"world at large."),
	("CARD_CLOSE", "Close"),
	# the stars (facts from the Wikipedia articles fetched by fetch_stars.py, _work\web\*.wiki; notes_LO.md section 2)
	("FACT_ALPHA_CENTAURI", "Two Sun-like stars, A (G2V) and B (K1V), circle each other about every eighty years. "
		"Neither has a confirmed planet; a possible giant planet near A is not yet known for certain to be a planet. "
		"Proxima, the small third star, has two confirmed planets."),
	("FACT_BARNARDS_STAR", "A red dwarf (M4.0V), the fastest-moving star on our sky. It has four small planets, each "
		"lighter than the Earth, on orbits close to the star; earlier claims of planets, from the 1960s on, were not "
		"borne out."),
	("FACT_EPSILON_ERIDANI", "A young orange dwarf (K2V) in belts of dust. Its one known planet, the giant Epsilon "
		"Eridani b (AEgir), was long disputed; most astronomers now regard it as confirmed."),
	("FACT_ROSS_128", "A quiet red dwarf (M4V). Its planet Ross 128 b, about the size of the Earth, was found in 2017 "
		"and circles the star in about ten days."),
	("FACT_TAU_CETI", "The nearest single star like the Sun (G8V), with more than ten times as much dust around it as "
		"the Solar System. Candidate planets have been proposed, but there is no unambiguous evidence of any."),
	("FACT_TEEGARDENS_STAR", "A very small, faint red dwarf (M7.0V), discovered only in 2003 in old asteroid-survey "
		"data. It has at least three planets."),
	("FACT_LALANDE_21185", "A red dwarf (M2V) whose place was published in 1801. It has two known planets and one "
		"candidate."),
	("FACT_GLIESE_1061", "A small red dwarf (M5.5V), too faint to see without a telescope; its distance was measured "
		"accurately only in 1997. Three planets, all likely rocky, were announced in 2019; the outermost lies in the "
		"temperate zone."),
	("FACT_LUYTENS_STAR", "A red dwarf (M3.5V). It has two confirmed planets and two candidates; the planet b lies in "
		"the star's habitable zone."),
	("FACT_WOLF_1061", "A red dwarf (M3.5V). Three planets were announced in December 2015 from ten years of "
		"observations; all three are light enough to be rocky."),
	("FACT_GLIESE_1002", "A small red dwarf (M5.5V). Two Earth-mass planets were found in 2022, both in the temperate "
		"zone; neither crosses the face of its star."),
	# the Atlas of the Daughter Worlds (team project of batch LW): planets as known on Earth in 2026 (notes section 9)
	("ATLAS_HEAD", "Atlas of the Daughter Worlds - its planets as known on Earth in 2026"),
	("ATLAS_NONE", "No planet of this star, confirmed or candidate, was known on Earth in 2026."),
	("ATLAS_UNLISTED", "The Atlas has no entry for this star."),
	("ATLAS_TAU_CETI", "Only candidate planets have been proposed here, and none has held beyond doubt; the Atlas names "
		"none of them."),
	("CONFIRMED", "confirmed"),
	("CANDIDATE", "candidate"),
	("KIND_SMALL", "smaller than Earth"),
	("KIND_SUB", "less than Earth's mass"),
	("KIND_EARTH", "about Earth's mass"),
	("KIND_SUPER", "a super-Earth"),
	("KIND_HEAVY", "nine Earth masses or more"),
	("KIND_GIANT", "a giant planet"),
	("KIND_DISPUTED", "a disputed signal"),
	("LABEL_PLANET", "%s1 (1 planet)"),
	("LABEL_PLANETS", "%s1 (%d2 planets)"),
	("FACT_TRAPPIST_1","An ultracool red dwarf (M8V) with seven rocky planets that cross its face, found in 2016 and "
		"2017; each circles the star in 1.5 to 19 days. No atmosphere has yet been shown on any of them."),
]


def esc(s):
	return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text_xml():
	out = ["<?xml version='1.0' encoding='UTF-8'?>",
		"<!-- Horizons module, batch LO (round 15 The Long Voyages): the texts of Contrib/HzVoyagesScreen.py, the Voyages "
		"tab. Generated by HorizonsDev/content/r15/staging/LO/_work/gen_lo.py. -->",
		'<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
		'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
	for k, v in TEXTS:
		out.append("\t<TEXT>")
		out.append("\t\t<Tag>%s%s</Tag>" % (K, k))
		out.append("\t\t<English>%s</English>" % esc(v))
		out.append("\t</TEXT>")
	out.append("</Civ4GameText>")
	return "\n".join(out) + "\n"


def art_xml():
	return "\n".join([
		"<?xml version='1.0' encoding='UTF-8'?>",
		"<!-- Horizons round 15 (batch LO): the background plate of the Voyages tab's sky chart (HzVoyagesScreen._plate looks",
		"     it up; without the picture the chart is drawn on a plain canvas). Picture request: _work/art_LO.tsv. Generated by",
		"     HorizonsDev/content/r15/staging/LO/_work/gen_lo.py. -->",
		'<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
		'xsi:noNamespaceSchemaLocation="..\\..\\XML\\Schema\\Caveman2Cosmos.xsd">',
		"\t<InterfaceArtInfos>",
		"\t\t<InterfaceArtInfo>",
		"\t\t\t<Type>INTERFACE_HZ_LO_SKY_CHART</Type>",
		"\t\t\t<Path>%s</Path>" % PLATE_PATH,
		"\t\t</InterfaceArtInfo>",
		"\t</InterfaceArtInfos>",
		"</Civ4ArtDefines>",
	]) + "\n"


def faults():
	bad = []
	src = open(MODULE, encoding="utf-8").read()
	used = set(k for k in re.findall(r'"TXT_KEY_HZ_LO_(\w+)"', src) if not k.endswith("_"))	# FACT_ + star key below
	used |= set("FACT_" + k for k in re.findall(r'^\t"(\w+)": \(', src, re.M))
	have = set(k for k, v in TEXTS)
	if len(have) != len(TEXTS):
		bad.append("duplicate text keys")
	for k in sorted(used - have):
		bad.append("module asks for a missing key: " + K + k)
	for k in sorted(have - used):
		bad.append("text never used: " + K + k)
	for k, v in TEXTS:
		if "%" in re.sub(r"%[sd]\d", "", v):
			bad.append("a stray percent sign in " + K + k)
	stars = dict((m.group(1), (float(m.group(2)), float(m.group(3))))
		for m in re.finditer(r'^\t"(\w+)": \(([-\d.]+), ([-\d.]+)\),', src, re.M))
	rows = open(os.path.join(HERE, "stars_LO.tsv"), encoding="utf-8").read().splitlines()[1:]
	if len(rows) != 12 or len(stars) != 12:
		bad.append("star tables: %d fetched rows, %d in the module" % (len(rows), len(stars)))
	for line in rows:
		c = line.split("\t")
		ra, dec = float(c[2]), float(c[3])
		m = stars.get(c[0])
		if m is None or abs(m[0] - ra) > 0.001 or abs(m[1] - dec) > 0.001:
			bad.append("star %s: module %s, fetched %.4f %.4f" % (c[0], m, ra, dec))
	bad += planet_faults(src, stars)
	return bad


# Planet names that are refuted or disproven (truth table, R14\research\anchors_interstellar.tsv): never listed.
REFUTED = ("Alpha Centauri Bb", "Kapteyn", "Gliese 581 d", "Gliese 581 g", "Tau Ceti")


def planet_faults(src, stars):
	"""The Atlas table of the module: every star of the chart has an entry, kinds known, statuses 0 / 1, ASCII names,
	nothing refuted, each confirmed count as the LK marker texts state it (notes section 9)."""
	import ast
	bad = []
	m = re.search(r"^PLANETS = (\{.*?^\})", src, re.M | re.S)
	k = re.search(r"^PLANET_KINDS = (\{.*?^\})", src, re.M | re.S)
	if not m or not k:
		return ["PLANETS / PLANET_KINDS not found in the module"]
	planets = ast.literal_eval(m.group(1))
	kinds = ast.literal_eval(k.group(1))
	if set(planets) != set(stars):
		bad.append("PLANETS stars %s differ from the chart's" % sorted(set(planets) ^ set(stars)))
	# confirmed / candidate counts as LK's reviewed lines and LO's FACT texts say them
	expect = {"ALPHA_CENTAURI": (2, 2), "BARNARDS_STAR": (4, 0), "EPSILON_ERIDANI": (1, 0), "ROSS_128": (1, 0),
		"TAU_CETI": (0, 0), "TEEGARDENS_STAR": (3, 0), "LALANDE_21185": (2, 1), "GLIESE_1061": (3, 0),
		"LUYTENS_STAR": (2, 2), "WOLF_1061": (3, 0), "GLIESE_1002": (2, 0), "TRAPPIST_1": (7, 0)}
	for star, entries in planets.items():
		nC = len([e for e in entries if e[2] == 1])
		nK = len([e for e in entries if e[2] == 0])
		if expect.get(star) != (nC, nK):
			bad.append("planets of %s: %d confirmed, %d candidates; expected %s" % (star, nC, nK, expect.get(star)))
		for name, kind, st in entries:
			if kind not in kinds:
				bad.append("planet %s: unknown kind %s" % (name, kind))
			if st not in (0, 1):
				bad.append("planet %s: status %r" % (name, st))
			if not name.isascii() or "%" in name or len(name) > 40:
				bad.append("planet %s: not ASCII, a percent sign or longer than 40" % name)
			for r in REFUTED:
				if name.startswith(r):
					bad.append("planet %s is refuted or not to be named (truth table)" % name)
	return bad


def main():
	check = "--check" in sys.argv
	bad = faults()
	changed = []
	for path, data in ((OUT_TEXT, text_xml()), (OUT_ART, art_xml())):
		old = os.path.exists(path) and open(path, encoding="utf-8").read() or None
		if old != data:
			changed.append(os.path.basename(path))
			if not check:
				os.makedirs(os.path.dirname(path), exist_ok=True)
				open(path, "w", encoding="utf-8", newline="\n").write(data)
	for b in bad:
		print("FAULT", b)
	if check:
		print("text keys %d; would change %s; faults %d" % (len(TEXTS), changed or "nothing", len(bad)))
	else:
		print("text keys %d; written %s; faults %d" % (len(TEXTS), changed or "nothing", len(bad)))
	sys.exit(1 if bad or (check and changed) else 0)


main()
