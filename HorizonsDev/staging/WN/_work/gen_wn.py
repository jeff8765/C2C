# -*- coding: utf-8 -*-
"""Batch WN (round 11 "Grandeur"): nine tile improvements with their builds.

ONE table (WN below) holds every name, number and text; this script writes every staged file of HZ\\staging\\WN:
  Modules\\Horizons\\Horizons_WN_CIV4ImprovementInfos.xml       9 PRIMARY improvements (no bSecondaryLayer)
  Modules\\Horizons\\Horizons_WN_CIV4BuildInfos.xml             9 builds (iTime < 10000, no feature removal)
  Modules\\Horizons\\Horizons_WN_CIV4ArtDefines_Improvement.xml 9 art defines = the donor's entry tag for tag; only
                                                                Type and Button differ (same NIF, same KFM or none)
  Modules\\Horizons\\zDepend_Horizons_WN_CIV4UnitInfos.xml      merge entries: the builds onto live workers
  XML\\GameText\\Modules\\Horizons\\Horizons_WN_CIV4GameText.xml
  art_WN.tsv
Never hand-edit those files.

Technologies: a round-11 thread technology is used when TECH_PLAN_R11.tsv holds it; while the plan is not final
(no content\\r11\\TECH_PLAN_R11.final) a `must` technology of the draft that the plan lacks is used with a
PROVISIONAL column (median new-grid column of the live technologies of its draft era; one line PROVISIONAL per
item); once the plan is final and lacks it, the live FALLBACK is used (one line FALLBACK per item).
Reads (read-only): live_wn.json (python live_wn.py), content\\r11\\TECH_PLAN_R11.tsv, TECH_DRAFT_R11.tsv.
"""
import os, sys, csv, statistics
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import live_wn

STAGE = os.path.abspath(os.path.join(HERE, ".."))
HZ = os.path.abspath(os.path.join(STAGE, "..", ".."))
R11 = os.path.join(HZ, "content", "r11")
MODDIR = os.path.join(STAGE, "Modules", "Horizons")
TXTDIR = os.path.join(STAGE, "XML", "GameText", "Modules", "Horizons")
D = live_wn.load()

# ------------------------------------------------------------------------------------------------- per-era numbers
# build iTime and gold by the era of the build's technology (live neighbours: Pasture 400 / 5, Farm 500 / 5,
# Reindeer Camp 500 / 10, Salt Pans 600 / 30, Shellfish Parks 1200 / 60, Kelp Farm 2000 / 150, Martian builds
# 3000-4000 / 250-400); pillage gold as WI.
ERA_BUILD = {"ANCIENT": (500, 10, 10), "CLASSICAL": (600, 20, 15), "MEDIEVAL": (700, 25, 20),
             "RENAISSANCE": (800, 30, 25), "INDUSTRIAL": (1000, 40, 30), "ATOMIC": (1200, 60, 40),
             "INFORMATION": (1500, 100, 50), "NANOTECH": (2000, 150, 60), "TRANSHUMAN": (3000, 250, 100),
             "GALACTIC": (3500, 400, 100)}

# --------------------------------------------------------------------------------------------------- THE TABLE
# yields = food / production / commerce added by the improvement; rungs = (technology, yields) the team adds once
# it knows the technology; health = iHealthPercent (100 = +1 health in each owning city that has the plot);
# defense = iDefenseModifier; marks = LandUseMarks (the DLL's 16 names; why: notes_WN.md); donor = the LIVE
# improvement whose art define is copied; units = land / sea / mars (who builds it, see unit_groups()).
WN = [
    dict(key="SUMMER_PASTURE", name="Summer Pasture", thread="RH",
         tech="TECH_HZ_PASTORAL_NOMADISM", fallback="TECH_HORSE_BREEDING",
         terrains=[], hills=True, flat=False, water=False, space=False,
         # reviewer r11-rev-m1: PrereqNatureYields food 1 (engine-read: CvPlot::canHaveImprovement, CvPlot.cpp
         # 3029-3038, calculateNatureYield; live user IMPROVEMENT_FARM and the cottage line). Hills take -1 food
         # (CIV4YieldInfos iHillsChange), so only hills that grow grass by nature qualify: grassland and lush hills
         # (or a hill with a food feature / food bonus); desert, snow, tundra, taiga, plains and scrub hills are out.
         nature_food=1,
         yields=(1, 0, 1), rungs=[("TECH_GENE_MANIPULATION", (1, 0, 0))], health=0, defense=0,
         carries=False, marks=["LANDUSE_PASTURE"], donor="IMPROVEMENT_NOMADIC_HERD", units="land",
         obsolete=None,
         pedia=("In early summer, herders in mountain country drive their cattle, sheep and goats up from the valley "
                "farms to the grazing above the tree line, and bring them down again in autumn before the snow. The "
                "practice is called transhumance. In Castile the sheep owners' guild, the Mesta, was already old when "
                "Alfonso X granted the earliest of its surviving charters in 1273; its flocks walked every year between "
                "winter and summer grazing. In Norway the summer farm with its huts and dairy was "
                "the seter, and in the Alps herders spent the whole season on the high pastures, making butter and "
                "cheese in huts above the valleys. A summer pasture turns steep upland that bears no crop into milk, "
                "cheese and wool."),
         icon="a wooden herders' hut on a bright green mountain meadow above the tree line, brown cows grazing, "
              "snowy peaks behind"),
    dict(key="CATTLE_RANCH", name="Cattle Ranch", thread="RH",
         tech="TECH_HZ_RANCHING", fallback="TECH_BARBED_WIRE",
         terrains=["TERRAIN_PLAINS", "TERRAIN_SCRUB", "TERRAIN_GRASSLAND"], hills=False, flat=True, water=False,
         space=False, yields=(2, 1, 1),
         # reviewer r11-rev-m1: the Refrigeration rung (+1 commerce) dropped - the plan put Ranching at new-grid
         # column 94, after Refrigeration (85), so the rung would have been part of the base yield from day one.
         rungs=[("TECH_GENE_MANIPULATION", (1, 0, 0))], health=0, defense=0,
         carries=False, marks=["LANDUSE_PASTURE"], donor="IMPROVEMENT_HZ_STEPPE_FARMSTEAD", units="land",
         obsolete=None,
         pedia=("A ranch raises cattle on open grass for markets far away. The Spanish brought cattle to the Americas, "
                "where mounted herders, the vaqueros, worked them on open range long before the cowboys of the Texas "
                "plains. In 1867 Joseph McCoy built a stockyard at the railhead of "
                "Abilene, Kansas, and cowboys drove herds north from Texas to the trains. Barbed wire, patented by "
                "Joseph Glidden in 1874, fenced the open range, and the hard winters of 1885-1887, which killed "
                "hundreds of thousands of cattle, ended the open-range era and forced ranching to reorganise. From "
                "1876 refrigerated ships carried meat from Argentina, and soon from Australia, to Europe."),
         icon="a timber ranch house with a rail corral of longhorn cattle on wide golden grassland, a windpump "
              "beside it"),
    dict(key="TUNTIAN", name="Tuntian Farm Colony", thread="RM",
         tech="TECH_HZ_FRONTIER_SETTLEMENT", fallback="TECH_FEUDALISM",
         terrains=["TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_SCRUB", "TERRAIN_LUSH"], hills=False,
         flat=True, water=False, space=False, yields=(2, 0, 0),
         rungs=[("TECH_AGRICULTURAL_ENGINEERING", (1, 0, 0))], health=0, defense=15,
         carries=False, marks=["LANDUSE_CROPLAND"], donor="IMPROVEMENT_WOODEN_PALISADE", units="land",
         obsolete=None,
         pedia=("Tuntian, garrison fields, were farm colonies of soldiers or settlers who grew their own grain on a "
                "frontier, so that the army did not have to be fed from far away. The system took shape in the "
                "campaign of 61-60 BC against the Qiang, when the Han general Zhao Chongguo sent the emperor memorial "
                "after memorial listing the advantages of keeping troops farming on the frontier instead of fighting. "
                "From AD 196 the administration of Cao Cao settled landless peasants on state land, sold them oxen "
                "cheaply and took over half of each harvest, and the full granaries carried his wars. Later dynasties "
                "kept the idea; under the Ming the garrisons themselves farmed. A tuntian needs no irrigation works to "
                "start, and its walls and watchmen make its fields harder to take."),
         icon="millet fields inside a low rammed-earth wall with a small wooden watchtower, soldier-farmers with "
              "hoes and spears stacked by the gate"),
    dict(key="BREAKWATER", name="Breakwater", thread="RO",
         tech="TECH_HZ_ARTIFICIAL_HARBORS", fallback="TECH_WATERPROOF_CONCRETE",
         terrains=["TERRAIN_COAST", "TERRAIN_COAST_POLAR", "TERRAIN_COAST_TROPICAL"], hills=False, flat=False,
         water=True, space=False, yields=(0, 0, 1),
         rungs=[("TECH_STEAM_POWER", (0, 1, 0)), ("TECH_ECOLOGY", (0, 0, 1))], health=0, defense=0,
         carries=False, marks=[], donor="IMPROVEMENT_HZ_SALT_PANS", units="sea",
         obsolete=None,
         pedia=("A breakwater is a wall built out into the sea to make calm water where ships can lie safely. Herod's "
                "harbour at Caesarea Maritima (about 22-10 BC) was built in the open sea from Roman concrete, mixed "
                "with volcanic ash shipped from Puteoli in Italy, poured under water into wooden forms. At Portus near "
                "Ostia the foundation of the lighthouse was one of the giant ships that had carried an obelisk from "
                "Egypt for the circus of Caligula, filled solid and left on the sea bed. Modern breakwaters are mounds "
                "of quarried rock faced with heavy stones or interlocking concrete blocks; the foundation stone of the "
                "Plymouth Breakwater, designed by John Rennie and Joseph Whidbey, was laid in 1812. Sheltered water "
                "makes fishing and coastal trade steadier and safer."),
         icon="a long curving mole of grey rubble stone running into blue sea, waves breaking white on its outer "
              "face, calm water and small boats inside"),
    dict(key="POLDER", name="Polder", thread="RO",
         tech="TECH_HZ_COASTAL_ENGINEERING", fallback="TECH_CIVIL_ENGINEERING",
         terrains=["TERRAIN_MARSH"], hills=False, flat=True, water=False, space=False, yields=(3, 0, 1),
         rungs=[("TECH_GENE_MANIPULATION", (0, 0, 1))], health=25, defense=0,
         carries=True, marks=["LANDUSE_CROPLAND"], donor="IMPROVEMENT_HZ_OPEN_SKY_FIELDS", units="land",
         obsolete=None,
         pedia=("A polder is low land enclosed by dikes, from which the water is pumped out and kept at a set level. "
                "In the Netherlands farmers joined together from the Middle Ages on to drain bogs and lakes, and the "
                "water boards that kept the dikes are among the oldest democratic institutions of the country. "
                "Windmills drained the Beemster lake between 1609 and 1612, and its regular grid of fields, roads and "
                "canals is now a World Heritage Site. Steam pumps began to empty the Haarlemmermeer in 1848, and it "
                "was dry by 1852. In the twentieth century the Zuiderzee Works, planned with the tidal calculations of "
                "a state committee chaired by the physicist Hendrik Lorentz, closed the inland sea with the "
                "Afsluitdijk in 1932 and won the land of a new province, Flevoland. Drained marsh becomes rich "
                "farmland, and the marsh fevers go with the water."),
         icon="flat bright green fields cut by straight water ditches below a grassy dike, a drainage windmill, "
              "the sea higher than the land behind the dike"),
    dict(key="VILLAGE_TANK", name="Village Tank", thread="PB",
         tech="TECH_IRRIGATION", fallback="TECH_IRRIGATION",
         terrains=["TERRAIN_PLAINS", "TERRAIN_SCRUB", "TERRAIN_GRASSLAND"], hills=False, flat=True, water=False,
         space=False, yields=(1, 0, 1), rungs=[], health=0, defense=0,
         carries=True, marks=["LANDUSE_WATER_SURFACE", "LANDUSE_WATERWORKS"], donor="IMPROVEMENT_HZ_CRATER_LAKE",
         units="land", obsolete=None,
         pedia=("In the dry zone of Sri Lanka, where the monsoon brings its rain in a few months of the year, villages "
                "have long stored it in tanks: shallow reservoirs held back by an earthen bund across a small valley. "
                "The tanks were built in cascades, so that water let out of one tank, or spilling over it, flows on "
                "through the rice fields to the next tank below. Tradition credits King Pandukabhaya with the Abhaya "
                "tank at Anuradhapura in the fourth century BC, and the twelfth-century king Parakramabahu I joined "
                "and enlarged older reservoirs into the Parakrama Samudra, the Sea of Parakrama; the Culavamsa has him "
                "resolve that no rain water should reach the ocean without first serving people. In 2017 the FAO named "
                "the cascaded tank-village system of the dry zone a Globally Important Agricultural Heritage System."),
         icon="a calm brown-green reservoir held by a long earthen bund with a stone sluice, rice paddies below, "
              "lotus leaves, palms and dry scrub around"),
    dict(key="SALTPETRE_BEDS", name="Saltpetre Beds", thread="RP",
         tech="TECH_GUNPOWDER", fallback="TECH_GUNPOWDER",
         terrains=["TERRAIN_GRASSLAND", "TERRAIN_PLAINS", "TERRAIN_SCRUB", "TERRAIN_DESERT"], hills=False,
         flat=True, water=False, space=False, yields=(0, 1, 1), rungs=[("TECH_CHEMISTRY", (0, 0, 1))],
         health=-25, defense=0, carries=False, marks=["LANDUSE_INDUSTRY"], donor="IMPROVEMENT_SALT_GATHERER",
         units="land", obsolete="TECH_HZ_NITROGEN_FIXATION",
         pedia=("Gunpowder needs saltpetre, and for centuries most of it was not mined but grown in nitre beds: heaps of earth mixed with dung, straw and mortar or wood ash, moistened with urine for about a year, until the rotting waste had turned into nitrates that could be washed out with water and boiled down to crystals. Every state that made gunpowder needed such works. In France, Turgot and the chemist Antoine Lavoisier created the Regie des Poudres et Salpetres in 1775, with Lavoisier as one of its four commissioners, and French gunpowder became plentiful and good. Mined nitrates later took the place of the beds, and nitrogen taken from the air by the Haber-Bosch process, whose first plant opened at Oppau in 1913, ended the old dependence altogether."),
         icon="long low thatched sheds over rows of brown earth heaps, a worker with a watering can, a cauldron "
              "steaming over a fire"),
    dict(key="HYDROPHONE_ARRAY", name="Hydrophone Array", thread="RL",
         tech="TECH_HZ_INTERSPECIES_COMMUNICATION", fallback="TECH_HZ_LANGUAGE_MODELS",
         terrains=["TERRAIN_OCEAN", "TERRAIN_OCEAN_POLAR", "TERRAIN_OCEAN_TROPICAL", "TERRAIN_SEA_DEEP",
                   "TERRAIN_SEA_DEEP_POLAR", "TERRAIN_SEA_DEEP_TROPICAL"], hills=False, flat=False, water=True,
         space=False, yields=(0, 0, 2), rungs=[], health=0, defense=0,
         carries=False, marks=[], donor="IMPROVEMENT_OFFSHORE_PLATFORM", units="sea", obsolete=None,
         pedia=("Sound carries far under the sea. From the early 1950s the United States Navy laid lines of "
                "hydrophones on the ocean floor, the Sound Surveillance System, to listen for submarines, and a Navy "
                "engineer at Bermuda, Frank Watlington, recorded the long calls of humpback whales. In 1971 Roger "
                "Payne and Scott McVay showed in the journal Science that these calls are songs, patterns repeated in "
                "the same order for minutes on end; a record of them, released the year before, made the whales "
                "famous. After the Cold War scientists were allowed to use the Navy's arrays, and followed a single "
                "whale through the Pacific by its calls. A deep-sea array listens to every whale that passes, records the "
                "click patterns of sperm whale families and the changing songs of the humpbacks, and lets their "
                "meaning be studied at last."),
         icon="dark blue deep sea, a line of grey cylindrical hydrophones on a cable along the sea floor, a "
              "humpback whale swimming above"),
    dict(key="RODWELL", name="Rodwell", thread="LF",
         tech="TECH_HZ_CRYOGENIC_DEPOTS", fallback="TECH_LUNAR_MANUFACTURING",
         terrains=["TERRAIN_MARTIAN_ICE", "TERRAIN_MARTIAN_PERMAFROST"], hills=False, flat=False, water=False,
         space=True, yields=(2, 0, 1), rungs=[("TECH_EXTRATERRESTRIAL_AGRICULTURE", (1, 0, 0))], health=50,
         defense=0, carries=False, marks=["LANDUSE_WATERWORKS"], donor="IMPROVEMENT_HZ_ICE_BOREHOLE",
         units="mars", obsolete=None,
         pedia=("A Rodriguez well, or Rodwell, melts a cavity deep inside an ice sheet with hot water and pumps the "
                "meltwater up, so that a growing pool of water is kept inside the ice itself. The glaciologist Henri "
                "Bader had the idea, and Raul Rodriguez, an engineer of the United States Army, made it work at Camp "
                "Century on the Greenland ice sheet in the early 1960s. The South Pole station has drawn its drinking "
                "water from Rodwells since 1995, starting a new well every eight years or so. Orbiting radar has "
                "mapped great buried ice sheets on Mars, and orbiting cameras have seen ice only a metre or two under "
                "the dust; NASA has worked with the Army's cold regions laboratory on a Rodwell for Mars. The same "
                "well that waters a colony gives it oxygen to breathe and the propellant to fly home."),
         icon="a small insulated drilling hut with a hose running into a borehole on reddish ground streaked with "
              "white ice, a pale polar ice cap behind"),
]

UNIT_GROUP_SOURCE = {"land": "BUILD_FARM", "sea": "BUILD_HZ_FISH_WEIR", "mars": "BUILD_HZ_REGOLITH_BRICKWORKS"}


# ------------------------------------------------------------------------------------------------ technologies
def _rows(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader((l for l in f if not l.startswith("#")), delimiter="\t"))


PLAN = {r["type"]: r for r in _rows(os.path.join(R11, "TECH_PLAN_R11.tsv")) if r.get("type")}
DRAFT = {r["type"]: r for r in _rows(os.path.join(R11, "TECH_DRAFT_R11.tsv")) if r.get("type")}
FINAL = os.path.exists(os.path.join(R11, "TECH_PLAN_R11.final"))
REPORT = []


def era_short(e):
    return (e or "").replace("C2C_ERA_", "").upper()


def era_median(era):
    xs = [v["x_new"] for v in D["tech"].values()
          if v.get("gridx") and v.get("x_new") and era_short(v.get("era")) == era and not v.get("disable")]
    return int(statistics.median(xs))


def resolve(m):
    """-> (tech, new-grid column, era, state) for an item"""
    t = m["tech"]
    if t in PLAN and PLAN[t].get("x_new"):
        return t, int(PLAN[t]["x_new"]), era_short(PLAN[t]["era"]), "plan"
    live = D["tech"].get(t)
    if live and live.get("gridx"):
        return t, live["x_new"], era_short(live["era"]), "live"
    if not FINAL and t in DRAFT and DRAFT[t].get("priority") == "must":
        era = era_short(DRAFT[t]["era"])
        REPORT.append("PROVISIONAL: %s (%s) - not in TECH_PLAN_R11.tsv yet; column %d = median of the live %s "
                      "technologies" % (t, m["key"], era_median(era), era))
        return t, era_median(era), era, "draft"
    f = D["tech"][m["fallback"]]
    REPORT.append("FALLBACK: %s uses %s (the plan is final and lacks %s)" % (m["key"], m["fallback"], t))
    return m["fallback"], f["x_new"], era_short(f["era"]), "fallback"


def col_new(t):
    if t in PLAN and PLAN[t].get("x_new"):
        return int(PLAN[t]["x_new"])
    return (D["tech"].get(t) or {}).get("x_new")


for m in WN:
    m["rtech"], m["col"], m["era"], m["state"] = resolve(m)
    m["time"], m["cost"], m["pillage"] = ERA_BUILD[m["era"]]


def unit_groups():
    out = {}
    for g, b in UNIT_GROUP_SOURCE.items():
        out[g] = [u for u, s in D["unit"].items() if b in s["builds"]]
    return out


def rule_rows():
    rows = []
    for m in WN:
        r = dict(m)
        r["rungs_col"] = [(t, ys, col_new(t)) for t, ys in m["rungs"]]
        rows.append(r)
    return rows


# --------------------------------------------------------------------------------------------------- writing
def low(k):
    return k.lower()


def button(k):
    return "Art/Interface/Buttons/Horizons/hz_impr_%s.dds" % low(k)


def write(path, text, encoding="utf-8"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding=encoding, newline="\n") as f:
        f.write(text)


def yblock(tag, inner, ys, ind):
    return [ind + "<%s>" % tag] + [ind + "\t<%s>%d</%s>" % (inner, y, inner) for y in ys] + [ind + "</%s>" % tag]


def improvements():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch WN (round 11 "Grandeur"): nine tile improvements. Every one is PRIMARY (no -->',
         '<!-- bSecondaryLayer): it takes the centre of the tile and is drawn by its own art define, a copy of a live -->',
         '<!-- improvement\'s (Horizons_WN_CIV4ArtDefines_Improvement.xml). Written by _work/gen_wn.py: never edit by -->',
         '<!-- hand. Values are held at or below the best live primary improvement of the same terrain and column -->',
         '<!-- (worker AI: 10 food + 8 production + 6 commerce; _work/rule_wn.py). Elements in schema order. -->',
         '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<ImprovementInfos>']
    I = "\t\t\t"
    for m in WN:
        k = m["key"]
        L.append("\t\t<!-- %s: %s (%s, new-grid column %d, %s); %s -->"
                 % (m["name"], m["rtech"], m["era"].title(), m["col"], m["state"],
                    ("marks " + " ".join(x.replace("LANDUSE_", "") for x in m["marks"])) if m["marks"] else "no mark"))
        L.append("\t\t<ImprovementInfo>")
        L.append(I + "<Type>IMPROVEMENT_HZ_%s</Type>" % k)
        L.append(I + "<Description>TXT_KEY_IMPROVEMENT_HZ_%s</Description>" % k)
        L.append(I + "<Civilopedia>TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA</Civilopedia>" % k)
        L.append(I + "<ArtDefineTag>ART_DEF_IMPROVEMENT_HZ_%s</ArtDefineTag>" % k)
        if m.get("nature_food"):
            L += yblock("PrereqNatureYields", "iYield", (m["nature_food"],), I)
        L += yblock("YieldChanges", "iYieldChange", m["yields"], I)
        if m["hills"]:
            L.append(I + "<bHillsMakesValid>1</bHillsMakesValid>")
        L.append(I + "<PrereqTech>%s</PrereqTech>" % m["rtech"])
        if m["health"]:
            L.append(I + "<iHealthPercent>%d</iHealthPercent>" % m["health"])
        if m["flat"]:
            L.append(I + "<bRequiresFlatlands>1</bRequiresFlatlands>")
        if m["carries"]:
            L.append(I + "<bCarriesIrrigation>1</bCarriesIrrigation>")
        if m["water"]:
            L.append(I + "<bWaterImprovement>1</bWaterImprovement>")
        L.append(I + "<iAdvancedStartCost>-1</iAdvancedStartCost>")
        if m["water"]:
            L.append(I + "<iAirBombDefense>5</iAirBombDefense>")
        if m["defense"]:
            L.append(I + "<iDefenseModifier>%d</iDefenseModifier>" % m["defense"])
        L.append(I + "<iPillageGold>%d</iPillageGold>" % m["pillage"])
        if m["space"]:
            L.append(I + "<bExtraterresial>1</bExtraterresial>")
        if m["terrains"]:
            L.append(I + "<TerrainMakesValids>")
            for t in m["terrains"]:
                L += [I + "\t<TerrainMakesValid>", I + "\t\t<TerrainType>%s</TerrainType>" % t,
                      I + "\t\t<bMakesValid>1</bMakesValid>", I + "\t</TerrainMakesValid>"]
            L.append(I + "</TerrainMakesValids>")
        if m["rungs"]:
            L.append(I + "<TechYieldChanges>")
            for t, ys in m["rungs"]:
                L += [I + "\t<TechYieldChange>", I + "\t\t<PrereqTech>%s</PrereqTech>" % t]
                L += yblock("TechYields", "iYield", ys, I + "\t\t")
                L.append(I + "\t</TechYieldChange>")
            L.append(I + "</TechYieldChanges>")
        if m["marks"]:
            L.append(I + "<LandUseMarks>")
            L += [I + "\t<LandUseMark>%s</LandUseMark>" % x for x in m["marks"]]
            L.append(I + "</LandUseMarks>")
        L.append("\t\t</ImprovementInfo>")
    L += ["\t</ImprovementInfos>", "</Civ4ImprovementInfos>", ""]
    write(os.path.join(MODDIR, "Horizons_WN_CIV4ImprovementInfos.xml"), "\n".join(L))


def builds():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch WN: one build per improvement (the AI weighs only improvements that have a -->',
         '<!-- build; iTime below 10000, CvWorkerService::GetFastestBuildForImprovementType). iCost is gold. No -->',
         '<!-- FeatureStructs: no build removes a feature. Builders: zDepend_Horizons_WN_CIV4UnitInfos.xml. Generated. -->',
         '<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         '\t<BuildInfos>']
    I = "\t\t\t"
    for m in WN:
        k = m["key"]
        L.append("\t\t<!-- %s: %d / %d gold%s -->" % (m["name"], m["time"], m["cost"],
                                                       ("; obsolete at " + m["obsolete"]) if m["obsolete"] else ""))
        L += ["\t\t<BuildInfo>",
              I + "<Type>BUILD_HZ_%s</Type>" % k,
              I + "<Description>TXT_KEY_BUILD_HZ_%s</Description>" % k,
              I + "<PrereqTech>%s</PrereqTech>" % m["rtech"]]
        if m["obsolete"]:
            L.append(I + "<ObsoleteTech>%s</ObsoleteTech>" % m["obsolete"])
        L += [I + "<iTime>%d</iTime>" % m["time"],
              I + "<iCost>%d</iCost>" % m["cost"],
              I + "<bKill>0</bKill>",
              I + "<ImprovementType>IMPROVEMENT_HZ_%s</ImprovementType>" % k,
              I + "<EntityEvent>ENTITY_EVENT_BUILD</EntityEvent>",
              I + "<iHotKeyPriority>0</iHotKeyPriority>",
              I + "<Button>%s</Button>" % button(k),
              "\t\t</BuildInfo>"]
    L += ["\t</BuildInfos>", "</Civ4BuildInfos>", ""]
    write(os.path.join(MODDIR, "Horizons_WN_CIV4BuildInfos.xml"), "\n".join(L))


def donor_art(m):
    s = D["imp"][m["donor"]]
    return s["ArtDefineTag"], D["art"][s["ArtDefineTag"]]


def art_defines():
    L = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons module, batch WN: improvement art defines. Each entry is the art define of a LIVE primary -->',
         '<!-- improvement (named in its comment) copied tag for tag in the donor\'s order: same NIF, same KFM (or no -->',
         '<!-- KFM where the donor has none), same scales. Only Type and Button differ. No new model, no plot-art -->',
         '<!-- production (the round-10 KFM rule is kept by construction). Generated: gen_wn.py. -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         "\t<ImprovementArtInfos>"]
    I = "\t\t\t"
    for m in WN:
        k = m["key"]
        tag, a = donor_art(m)
        L.append("\t\t<!-- %s: copy of %s (%s, %s) -->" % (m["name"], tag, m["donor"], a["file"].replace("\\", "/")))
        L.append("\t\t<ImprovementArtInfo>")
        for t, v in a["tags"]:
            if t == "Type":
                v = "ART_DEF_IMPROVEMENT_HZ_%s" % k
            elif t == "Button":
                v = button(k)
            L.append(I + ("<%s>%s</%s>" % (t, escape(v), t) if v else "<%s/>" % t))
        L.append("\t\t</ImprovementArtInfo>")
    L += ["\t</ImprovementArtInfos>", "</Civ4ArtDefines>", ""]
    write(os.path.join(MODDIR, "Horizons_WN_CIV4ArtDefines_Improvement.xml"), "\n".join(L), encoding="iso-8859-1")


def unit_builds():
    groups = unit_groups()
    out = {}
    for m in WN:
        for u in groups[m["units"]]:
            out.setdefault(u, []).append("BUILD_HZ_" + m["key"])
    return out


def units():
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         "<!-- Horizons module, batch WN: gives the WN builds to live workers - land builds to every live carrier of -->",
         "<!-- BUILD_FARM, sea builds to every live carrier of BUILD_HZ_FISH_WEIR (the work boats), the Mars build to -->",
         "<!-- every live carrier of BUILD_HZ_REGOLITH_BRICKWORKS. Each entry re-declares a live unit with Type, -->",
         "<!-- Builds and FormationType only (the loader merges it, copyNonDefaults; Builds lists unite). FormationType -->",
         "<!-- is restated with the unit's own value (memory c2c-merge-entry-losses); none of these units uses the other -->",
         "<!-- tags a merge loses (CivilizationNames, ExtraHoverText, iAttack/iDefenseCombatModifier). Generated. -->",
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         "\t<UnitInfos>"]
    for u, bl in unit_builds().items():
        L.append("\t\t<UnitInfo>")
        L.append("\t\t\t<Type>%s</Type>" % u)
        L.append("\t\t\t<Builds>")
        L += ["\t\t\t\t<BuildType>%s</BuildType>" % b for b in bl]
        L.append("\t\t\t</Builds>")
        L.append("\t\t\t<FormationType>%s</FormationType>" % D["unit"][u]["formation"])
        L.append("\t\t</UnitInfo>")
    L += ["\t</UnitInfos>", "</Civ4UnitInfos>", ""]
    write(os.path.join(MODDIR, "zDepend_Horizons_WN_CIV4UnitInfos.xml"), "\n".join(L))


def gametext():
    rows = []
    for m in WN:
        k = m["key"]
        rows.append(("TXT_KEY_IMPROVEMENT_HZ_%s" % k, m["name"]))
        rows.append(("TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA" % k, m["pedia"]))
        rows.append(("TXT_KEY_BUILD_HZ_%s" % k, "Build [LINK=IMPROVEMENT_HZ_%s]%s[\\LINK]" % (k, m["name"])))
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for tag, eng in rows:
        L += ["\t<TEXT>", "\t\t<Tag>%s</Tag>" % tag, "\t\t<English>%s</English>" % escape(eng), "\t</TEXT>"]
    L += ["</Civ4GameText>", ""]
    write(os.path.join(TXTDIR, "Horizons_WN_CIV4GameText.xml"), "\n".join(L))
    return rows


def art_tsv():
    L = ["id\tkind\tsubject\tbrief"]
    for m in WN:
        L.append("hz_impr_%s\ticon\t%s (tile improvement; the same picture is the button of its build "
                 "BUILD_HZ_%s)\t%s" % (low(m["key"]), m["name"], m["key"], m["icon"]))
    write(os.path.join(STAGE, "art_WN.tsv"), "\n".join(L) + "\n")
    return len(L) - 1


if __name__ == "__main__":
    improvements()
    builds()
    art_defines()
    units()
    rows = gametext()
    n_art = art_tsv()
    for r in REPORT:
        print(r)
    print("WN generated: %d improvements, %d builds, %d unit merge entries, %d text keys, %d art rows (plan %s)"
          % (len(WN), len(WN), len(unit_builds()), len(rows), n_art, "FINAL" if FINAL else "not final"))
