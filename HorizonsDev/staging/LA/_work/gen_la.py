# -*- coding: ascii -*-
"""Generator for Horizons batch LA (round 11 "Grandeur"): the thread "the Fathom" - living and working under the sea.

    python gen_la.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_LA_CIV4BuildingInfos.xml       8 ordinary buildings (2 space), 4 World Wonders, 1 capstone
  Modules\\Horizons\\Horizons_LA_CIV4UnitInfos.xml           2 units (deep copies of live units + edit lists)
  Modules\\Horizons\\Horizons_LA_CIV4ArtDefines_Unit.xml     their art defines (live models, own buttons)
  XML\\GameText\\Modules\\Horizons\\Horizons_LA_CIV4GameText.xml   buildings, units, the four texts of the 7 technologies
  techs_LA.tsv, art_LA.tsv, rehome_LA.tsv, gp_names_LA.tsv, hints_LA.json, _work\\items_LA.tsv (summary for verify_la.py),
  _work\\diff_LA.txt (every tag a unit changes against its clone)
Edit here and re-run; never hand-edit the generated files. notes_LA.md is written by hand.
Pattern: round 11 batch RO (gen_ro.py; buildings, texts and units code taken over).

Prices (ROUND11_GUIDE 4.2): read TECH_PLAN_R11.tsv (round 11, thread LA) at EVERY run; a technology not yet in the plan
gets a PROVISIONAL cost_col = the middle cost_col of the live technologies of its draft era, and one line
"PROVISIONAL: <type>" is printed.
"""
import copy, io, json, os, re, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
LA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(LA))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
TITANIC = ['MAPCATEGORY_TITANIC']     # named-world building on Titan (DECISIONS_R11 10, PH ruling)
JOVIAN = ['MAPCATEGORY_JOVIAN']       # the ice moons: TERRAIN_EUROPA / _ENCELADUS / _SUBSURFACE_OCEAN carry JOVIAN
MULT = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_FATHOM)
THREAD = 'LA'


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, l.split('\t'))) for l in lines[1:] if l.strip()]


PLAN_ROWS = dict((d['type'], d) for d in read_tsv(PLAN) if d.get('round') == '11' and d.get('thread') == THREAD)
DRAFT_ROWS = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == THREAD)
MUST = [t for t, d in DRAFT_ROWS.items() if d['priority'] == 'must']
LEVEL = {}
UNIT_MEDIAN = {}
for d in read_tsv(LEVELS):
    if not d.get('cost_col', '').strip() or not d.get('rule_REG', '').strip():
        continue
    cc = int(d['cost_col'])
    LEVEL.setdefault(cc, d)
    if d.get('median_unit'):
        UNIT_MEDIAN.setdefault(cc, []).append(int(float(d['median_unit'])))


def live_cost_cols():
    out = {}
    for ln_ in io.open(COLS, encoding='utf-8').read().splitlines()[1:]:
        p = ln_.split('\t')
        if len(p) > 1 and p[1].strip():
            out[p[0]] = int(float(p[1]))
    return out


LIVE_COLS = live_cost_cols()
PROVISIONAL = []


def era_middle(era):
    """middle cost_col of the enabled live technologies of a draft era (ROUND11_GUIDE 4.2)"""
    vals = sorted(LIVE_COLS[t] for t, d in R['techs'].items()
                  if d.get('enabled') and d.get('era') == 'C2C_ERA_' + era and t in LIVE_COLS)
    return vals[len(vals) // 2]


def cost_col(tech):
    if tech in PLAN_ROWS:
        return int(PLAN_ROWS[tech]['cost_col'])
    if tech in DRAFT_ROWS:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_middle(DRAFT_ROWS[tech]['era'])
    return LIVE_COLS[tech]


def tech_name(t):
    if t in PLAN_ROWS:
        return PLAN_ROWS[t]['name']
    if t in DRAFT_ROWS:
        return DRAFT_ROWS[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


def cost(e):
    cols = [cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])]
    return int(LEVEL[max(cols)][MULT[e['kind']]])


# ------------------------------------------------------------------ XML value helpers (CL / RC / RO pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', c), ('iHeal', n)]) for c, n in pairs])


def terrains(items):
    """PrereqOrTerrain: the city's vicinity, nested two levels (memory c2c-xml-validation-gotchas)"""
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


COAST = [('bWater', 1)]       # construction-only coast rule, as every live harbour building (PRIMER 4.1)

DB, HD, SC, SD, OE, UH, ES = ('TECH_HZ_DIVING_BELL', 'TECH_HZ_HELMET_DIVING', 'TECH_HZ_SUBMARINE_CABLES',
                              'TECH_HZ_SATURATION_DIVING', 'TECH_HZ_OFFSHORE_ENGINEERING', 'TECH_HZ_UNDERWATER_HABITATS',
                              'TECH_HZ_EXTRATERRESTRIAL_SUBMERSIBLES')
ORDER = (DB, HD, SC, SD, OE, UH, ES)

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[DB] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:3;FLAVOR_GOLD:3;FLAVOR_SCIENCE:1', '',
    'Aristotle (the Problemata of his school, book 32), as quoted in Wikipedia "Diving bell" (W, 2026-11-28); the '
    'reviewer may name the translation',
    "A diving bell is a heavy chamber, open at the bottom, that is lowered into the water with air trapped inside, so "
    "that a worker in it can breathe and reach the sea floor below. Aristotle already tells of divers who let down a "
    "cauldron that keeps its air. In 1535 Guglielmo de Lorena built and tested a diving bell of his own design to "
    "explore a Roman wreck in a lake near Rome. Between 1663 and 1665 Swedish and Finnish divers working from a simple "
    "bell raised more than fifty bronze guns from the warship Vasa, which had sunk in Stockholm harbour on her maiden "
    "voyage in 1628. Edmond Halley planned a bell in 1691 whose air was renewed by weighted barrels of fresh air sent "
    "down from the surface, and in 1789 John Smeaton fed one with air from a force pump. Bells let engineers build "
    "harbour walls and bridge piers in the water itself, and their descendant, the pneumatic caisson, let builders dig "
    "the foundations of great bridges far below the river bed.",
    '"They enable the divers to respire equally well by letting down a cauldron." - Aristotle',
    "Diving Bell brings the Salvage Wharf",
    'A squat bronze bell hanging from a crane rope above green water, a diver standing inside it, bubbles rising. '
    'Bronze, rope brown and sea green.')
TECHS[HD] = (
    'ADVISOR_GROWTH', 'FLAVOR_PRODUCTION:4;FLAVOR_GROWTH:2;FLAVOR_SCIENCE:2', '',
    'A. E. Boycott, G. C. C. Damant and J. S. Haldane, "The Prevention of Compressed-Air Illness", Journal of Hygiene '
    '8 (1908): title of the paper (an honest epigraph)',
    "For thousands of years divers went down on a single breath. In 1823 the brothers Charles and John Deane patented "
    "a smoke helmet for firemen, fed with air from a pump through a hose, and in 1828 they turned it into a diving "
    "helmet to work on wrecks. In the 1830s Augustus Siebe, a German-born engineer in London, improved their helmet and "
    "joined it to a watertight suit, so that the diver could bend and work: the standard diving dress, which changed "
    "little in a hundred years. From 1839 Colonel Charles Pasley's Royal Engineers, working in such dress, blew apart "
    "and raised the wreck of the Royal George, sunk at Spithead in 1782, and by 1843 the anchorage was clear. Helmet "
    "divers went on to build breakwaters, dock walls and bridge piers. Divers who came up too fast were struck by the "
    "bends. In 1908 John Scott Haldane, with A. E. Boycott and G. C. C. Damant, published the first tables of staged "
    "decompression, and the physiology they founded still guides the astronauts who breathe pure oxygen before a "
    "spacewalk.",
    '"The Prevention of Compressed-Air Illness." - A. E. Boycott, G. C. C. Damant and J. S. Haldane, title of their '
    'paper (1908)',
    "Helmet Diving brings the Recompression Chamber and the Winchester Diving Works",
    'A round brass diving helmet with three small glass windows and a hose curling from its back. Polished brass, '
    'glass and dark sea blue.')
TECHS[SC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:5;FLAVOR_SCIENCE:3;FLAVOR_CULTURE:1', '',
    'Message of the Directors of the Atlantic Telegraph Company, Great Britain, to the Directors in America, 16 August '
    '1858: first sentence confirmed (W, Wikipedia "Transatlantic telegraph cable"), the Gloria line (Luke 2.14) as '
    'usually printed - reviewer to confirm its punctuation',
    "A telegraph line can cross an ocean only if its copper wire is sealed from the sea. Gutta-percha, the latex of a "
    "Malayan tree, made this possible, and a cable joined Dover and Calais in 1851. The first Atlantic cable, laid in "
    "1858 from Ireland to Newfoundland, carried messages between Queen Victoria and President Buchanan and failed "
    "within weeks. In 1866 the giant steamship Great Eastern laid a lasting cable to Heart's Content and then grappled "
    "up and completed the cable lost the year before, far out in the open Atlantic. William Thomson, later "
    "Lord Kelvin, designed the sensitive mirror galvanometer that read the faint signals, and cable ships kept the "
    "lines in repair. A convention signed at Paris on 14 March 1884 bound the nations that signed it to protect "
    "submarine telegraph cables, and by 1902 a cable across the Pacific closed a ring of British lines around the "
    "world.",
    '"Europe and America are united by telegraph. Glory to God in the highest; on earth peace, good will towards men." '
    '- Directors of the Atlantic Telegraph Company',
    "Submarine Cables bring the Cable Station and Porthcurno Cable Station, the capstone of the Fathom",
    'A thick armoured cable coiled on a ship deck and running over the stern into the sea, a lightning-like spark along '
    'it. Black, copper and grey sea.')
TECHS[SD] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:3;FLAVOR_GROWTH:1', '',
    'George F. Bond, his summary of the Genesis experiments, second sentence, as printed in en.wikipedia "George F. '
    'Bond" (blockquote, ref Bond14172781; checked by review r11-rev-t6, 2026-11-28 - the original publication is not '
    'named there)',
    "Every hour a diver spends at depth his body takes up more of the gas he breathes, and every hour adds a slow "
    "decompression on the way up. George F. Bond, a United States Navy submarine doctor, showed in his Genesis "
    "experiments, begun in 1957, that once the tissues are saturated they take up no more: a diver could live at depth "
    "for days or weeks and pay for it with one long decompression at the end. In 1962 Robert Stenuit spent a day at "
    "61 metres in the Mediterranean in a cylinder designed by Edwin Link, and Jacques-Yves Cousteau's Conshelf stations and "
    "the Navy's Sealab I and II soon housed aquanauts for weeks. Divers who live in pressurised chambers aboard a ship "
    "and are lowered to work in a closed bell built the pipelines and platforms of the North Sea oil fields, and in "
    "1988 divers of a French company reached 534 metres in the Mediterranean while connecting a pipeline.",
    '"It would now appear that we can safely station men at any point on the submerged continental shelf ..." - '
    'George F. Bond',
    "Saturation Diving brings the Saturation Complex and Sealab II",
    'A pressurised steel diving bell with round ports being lowered from a ship by a heavy crane, lit from inside. '
    'Yellow steel, white light and black water.')
TECHS[OE] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:3', '',
    'Convention on the Continental Shelf, Geneva, 29 April 1958 (W: date and place), Article 2, paragraph 1 - wording '
    'confirmed on Wikisource "Convention on the Continental Shelf" (content/r11/research/factfetch/'
    'fetch_039_a8ca6e578d.md; review r11-rev-t6: the backslashes of this path were form feeds that broke techs_LA.tsv)',
    "Oil and gas lie under the shallow seas of the continental shelves, and engineers learned to reach them from "
    "platforms standing in open water. In 1945 the United States claimed the resources of its shelf, and the Geneva "
    "convention of 1958 gave every coastal state the same rights. In 1947 a well was drilled in the Gulf of Mexico from "
    "a platform out of sight of land; from 1949 the Soviet Oil Rocks grew in the Caspian Sea into a town on steel "
    "trestles. The North Sea, where oil was found at Ekofisk in 1969, forced platforms of steel and concrete into storm "
    "seas, and saturation divers built and repaired them. The fire on Piper Alpha on 6 July 1988, which killed 167 men, "
    "led to the safety cases that offshore operators must now write and defend. The Troll A gas platform, towed out in "
    "1995 and 472 metres tall, is the tallest structure ever moved. Ocean cities and seabed mines borrow this "
    "engineering.",
    '"The coastal State exercises over the continental shelf sovereign rights for the purpose of exploring it and '
    'exploiting its natural resources." - Convention on the Continental Shelf',
    "Offshore Engineering brings the Offshore Supply Base and the Oil Rocks",
    'A tall steel oil platform on four legs in a grey stormy sea, a flare burning at the end of a boom. Steel grey, '
    'orange flame and white spray.')
TECHS[UH] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:2;FLAVOR_CULTURE:1', '',
    'Title of Jacques-Yves Cousteau\'s film of the Conshelf Two station in the Red Sea, World Without Sun (1964) - an '
    'honest epigraph (review r11-rev-t6: the Silent World sentence from memory could not be verified on any fetched '
    'page, en.wikiquote has it not; the film title is in research/factfetch/fetch_039_a8ca6e578d.md item 14)',
    "Saturation divers proved that people can live at depth; underwater habitats gave them a home there. Jacques-Yves "
    "Cousteau's Conshelf stations housed divers off Marseille in 1962 and on a Red Sea reef in 1963, and the United "
    "States Navy's Sealab I to III were lowered between 1964 and 1969. In 1969 and 1970 the Tektite habitat in a bay of "
    "the Virgin Islands, supported by the space agency, which wanted to know how small crews cope with isolation, "
    "housed scientists for weeks, among them a team of women aquanauts. Aquarius, built in the 1980s and lowered onto "
    "a reef off Key Largo in 1993, became one of the very few undersea laboratories in long service, and since 2001 the NASA "
    "Extreme Environment Mission Operations have trained astronauts in it for weeks at a time, practising spacewalks "
    "and the tasks of a crew on the Moon or an asteroid. Living under pressure, sealed from a hostile outside, is the "
    "closest rehearsal for living off Earth.",
    '"World Without Sun." - Jacques-Yves Cousteau, title of his film of the Conshelf Two station, 1964',
    "Underwater Habitats bring the Aquanaut Station and the Aquarius Reef Base",
    'A long yellow cylinder of a sea-floor habitat on legs on a coral reef, a diver at its round hatch. Yellow, coral '
    'pink and turquoise.')
TECHS[ES] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:1;FLAVOR_GOLD:1', '',
    'Galileo Galilei, Sidereus Nuncius (Venice 1610), section "Discovery of Jupiter\'s satellites, Jan. 7, 1610", '
    'translated by Edward Stafford Carlos (1880) - the fragment as given on Wikisource (W, 2026-11-28)',
    "Three moons of the outer planets hold seas. Titan has lakes and seas of liquid methane and ethane on its surface, "
    "found by the Cassini spacecraft from 2006; the largest of them, Kraken Mare, is a little larger than the Caspian "
    "Sea. Europa, one of the four moons Galileo found in 1610, and Saturn's small moon Enceladus hide oceans of salt "
    "water beneath their ice, and Cassini flew through the plumes that Enceladus sprays into space. From 2014 a study "
    "of NASA's Innovative Advanced Concepts programme at the Glenn Research Center designed a robot submarine about six "
    "metres long, heated and powered by radioisotope generators, to explore Kraken Mare or Ligeia Mare, sampling the "
    "liquid and sounding the sea floor. Engineers have also proposed a probe that would melt its way down through "
    "Europa's ice and release a small swimming robot, a hydrobot, into the ocean below. Machines must learn to work in "
    "these seas before anyone can follow them.",
    '"... four PLANETS, never seen from the very beginning of the world up to our own times ..." - Galileo Galilei, '
    'Sidereus Nuncius',
    "Extraterrestrial Submersibles bring the Kraken Mare Survey Station for Titan, the Europan Hydrobot Bay for the "
    "ice moons and the Titan Submarine",
    'A slender submarine with a dorsal antenna fin gliding through dark orange liquid under a hazy orange sky with '
    'Saturn low on the horizon. Orange, amber and black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('power', 0)
    SPEC.append(k)


# ------------------------------------------------------------------ Diving Bell (Medieval)
B(key='HZ_SALVAGE_WHARF', kind='REG', name='Salvage Wharf', tech=DB, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('CommerceChanges', commerce(2)), ('YieldChanges', yields(0, 1)),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_NAVAL', 5)]))],
  props=[], flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='coastal; +2 gold, +1 production, ships heal 5 more per turn',
  pedia="A salvage wharf is the shore base of the men who recover what the sea has taken: the bell and its crane "
        "barge, the windlasses, grapnels and lifting chains, and the storehouse where raised cargo waits to be claimed "
        "or sold. Wrecks were a fortune lying in shallow water. A sunken warship carried bronze guns worth more than the "
        "ship herself, and merchant ships went down with coin, metal and wine in their holds. Rulers granted licences to "
        "salvage, and the salvors took a share of everything they raised. The diving bell turned salvage from the work "
        "of breath-hold divers into a trade, as when the guns of the Swedish warship Vasa were lifted from Stockholm "
        "harbour in the 1660s. The same wharves repaired the ships that came in damaged.",
  strategy="Raising what the sea has taken brings gold and production to a coastal city, and its crews repair damaged "
           "ships faster.",
  icon='A wooden wharf with a crane lifting a dripping bronze cannon out of the water beside a moored barge. Oak '
       'brown, bronze green and grey water.',
  splash=None)

# ------------------------------------------------------------------ Helmet Diving (Industrial)
B(key='HZ_RECOMPRESSION_CHAMBER', kind='REG', name='Recompression Chamber', tech=HD, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('iHealth', 2), ('CommerceChanges', commerce(0, 1)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  props=[], flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='coastal; +2 health, +1 research, 1 Doctor slot',
  pedia="Divers and the men who dug in compressed air under rivers suffered from the bends: bubbles of gas that come "
        "out of the blood when the pressure falls too fast, causing pain in the joints, paralysis and sometimes death. "
        "The cure is to put the victim back under pressure and bring him up slowly, and navies, harbour works and the "
        "builders of tunnels and bridge caissons came to keep a chamber for it beside their men. A recompression chamber is a thick steel cylinder with round ports and heavy "
        "doors, a pump and gauges, beside the quay where divers work. In it the injured breathe air or oxygen under "
        "pressure while the doctor watches through the port.",
  strategy="Treats divers and caisson workers: a coastal city grows healthier and gains a doctor and a little "
           "research. The Winchester Diving Works and the capstone of the Fathom need Recompression Chambers.",
  icon='A thick steel cylinder lying on its side with a round porthole and a heavy hinged door, pressure gauges '
       'above. Steel grey, brass and white.',
  splash=None)

# review r11-rev-t6: display name "Winchester Cathedral" -> "Winchester Diving Works" (decision 10: the diving feat is
# the subject; names_r11 --mine: free); the Type stays
B(key='HZ_WINCHESTER_CATHEDRAL', kind='WW', name='Winchester Diving Works', tech=HD, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 8), ('PrereqInCityBuildings', blist(['BUILDING_HZ_RECOMPRESSION_CHAMBER']))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 8))] + culture_doubling(1) +
      [('YieldChanges', yields(0, 3))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('TOURISM', 5)], flav=[('CULTURE', 6), ('PRODUCTION', 2)], nuke=True,
  summary='+3 happy, +8 culture (doubles), +3 production, Great Engineer points, tourism 5; needs pop 8 and a '
          'Recompression Chamber',
  pedia="From 1906 to 1911 a single diver saved one of the great churches of England. Winchester Cathedral, begun "
        "in 1079 and the longest medieval cathedral in the world, had been laid on a raft of beech trunks over a "
        "bed of waterlogged peat, and by the early twentieth century the walls of its east end were cracking "
        "and leaning. The consulting engineer Francis Fox found that the pits dug to underpin them filled with water "
        "at once, so that only a diver could lay new foundations. William Walker went down into them in full helmet "
        "dress and worked six hours a day in complete darkness, digging out the peat and laying some 25,800 bags of "
        "concrete and 114,900 concrete blocks down to firm gravel, before bricklayers worked in the drained "
        "pits. A service of thanksgiving was held on 15 July 1912. Walker died in the influenza epidemic of 1918, and "
        "a statue of him stands in the cathedral.",
  strategy="The diving work that saved a cathedral gives its city culture, happiness, production and Great "
           "Engineers. It needs a Recompression Chamber.",
  icon='A brass diving helmet and a sack of concrete on the timber-shored edge of a flooded pit, the foot of a grey '
       'Gothic stone wall rising behind. Brass, dark water and grey stone.',
  splash='Winchester around 1908: inside a deep pit beside the cathedral wall, a helmeted diver rises from black '
         'water holding a bag of concrete while workmen work a hand pump above and the great Gothic east end leans '
         'over them, shored with timber beams. Soft grey light; stone grey, brass and dark water.')

# ------------------------------------------------------------------ Submarine Cables (Industrial)
B(key='HZ_CABLE_STATION', kind='REG', name='Cable Station', tech=SC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('iTradeRoutes', 1), ('iForeignTradeRouteModifier', 10), ('CommerceChanges', commerce(1, 1))],
  props=[], flav=[('GOLD', 4), ('SCIENCE', 1)],
  summary='coastal; +1 trade route (precedent: the live Telegraph Station), +10 percent foreign trade-route yield, '
          '+1 gold, +1 research',
  pedia="A cable station is the building where a submarine telegraph cable comes ashore. The cable runs up the beach "
        "in a trench to a hut or a hall of instrument rooms, where clerks sat day and night at receivers that read the "
        "faint currents from the far end and relayed each message to the land lines. The great stations stood at "
        "remote landing places chosen for safe anchorage and soft sea floor, at Valentia Island in Ireland, Heart's "
        "Content in Newfoundland and Porthcurno in Cornwall, and grew into small settlements with houses, schools and "
        "tennis courts for the staff. Prices of cotton and grain, orders to fleets and news for the papers passed "
        "through them in minutes instead of weeks.",
  strategy="A cable landing gives a coastal city a trade route, more foreign trade, gold and research. Porthcurno Cable "
           "Station, the capstone of the Fathom, needs two Cable Stations.",
  icon='A small stone hut on a beach with a thick black cable running up the sand into it, telegraph wires on poles '
       'behind. Grey stone, black cable and sand.',
  splash=None)

B(key='HZ_CAPSTONE_FATHOM', kind='NW', name='Porthcurno Cable Station', tech=SC, adv='ADVISOR_ECONOMY', capstone='FATHOM',
  sizes=(1, 0, 0, 2),
  # review r11-rev-t6: bForceNoPrereqScaling as round 8's CAPSTONE_BELL (CU) - the count stays 2 + 2 on the Giant map
  gates=COAST + [('PrereqAmountBuildings', amount([('BUILDING_HZ_CABLE_STATION', 2),
                                                   ('BUILDING_HZ_RECOMPRESSION_CHAMBER', 2)])),
                 ('bForceNoPrereqScaling', 1)],
  # review r11-rev-t6: trimmed to the capstone rule EXACTLY at the final price (1.5 x 1740 x Industrial median 5.63 /
  # 1000 = 14.7; it was 19.3): gold 3 -> 2, the Great Merchant points and the education went
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 870 + 2 x 870 = 5220; target 1.5 x 5220 x 5.63 /
  # 1000 = 44.1; Cable Station +1 -> +3 gold, Recompression Chamber +1 -> +4 research, own research 2 -> 3: value 43.4
  eff=[('CommerceChanges', commerce(2, 3)), ('iForeignTradeRouteModifier', 10),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CABLE_STATION', (3,)),
                                               ('BUILDING_HZ_RECOMPRESSION_CHAMBER', (0, 4))]))],
  props=[], flav=[('GOLD', 5), ('SCIENCE', 2)], nuke=False,
  summary='capstone: every Cable Station +3 gold, every Recompression Chamber +4 research; +10 percent foreign '
          'trade-route yield, +2 gold, +3 research, Tradition of the Fathom for '
          'strike teams and recon units trained here; needs 2 Cable Stations and 2 Recompression Chambers',
  pedia="In 1870 the British end of a new cable route to India came ashore in the small sandy cove of Porthcurno in "
        "the far west of Cornwall, and the hut built for it grew into one of the greatest cable stations in the world. "
        "The Eastern Telegraph Company and its successors landed cable after cable there, until at its peak as many "
        "as fourteen cables ran out from the beach, it was the largest cable station in the world, and messages from "
        "all over the Empire passed through its instrument rooms. From June 1940 tunnels were bored into "
        "the granite hillside, and from 1941 the essential telegraph equipment worked in them, safe from air attack. "
        "The cable office closed in 1970, but its owners trained their engineers in a college beside the station until "
        "1993, and the tunnels and huts now hold a museum of the cables that tied the world together.",
  strategy="The capstone of the Fathom makes every Cable Station and Recompression Chamber you own earn more, adds "
           "foreign trade, gold and research, and gives strike teams and recon units trained in its city the Tradition of the "
           "Fathom. It needs two Cable Stations and two Recompression Chambers in your empire.",
  icon='A white beach in a granite cove with a squat cable hut and several black cables running into the sea. Granite '
       'grey, white sand and turquoise water.',
  splash='Porthcurno, Cornwall, around 1900: a small sandy cove between granite cliffs where a dozen black cables run up '
         'the beach into a low stone hut, telegraph clerks in waistcoats at long rows of brass instruments inside, and '
         'a cable ship lying at anchor beyond the turquoise water. Bright Atlantic light; granite grey, sand and '
         'brass.')

# ------------------------------------------------------------------ Saturation Diving (Atomic)
B(key='HZ_SATURATION_COMPLEX', kind='REG', name='Saturation Complex', tech=SD, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('YieldChanges', yields(0, 3)), ('iHealth', 1), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[], flav=[('PRODUCTION', 4), ('GROWTH', 1)],
  summary='coastal; +3 production, +1 health, 1 Engineer slot',
  pedia="A saturation complex is the living quarters of divers who work for weeks at a time at great depth. Its "
        "linked steel chambers are kept at the pressure of the work site, with bunks, a table, a shower and a toilet, "
        "and food passed in through a small lock. A closed diving bell mates with the chambers, carries a team down to "
        "the sea floor and brings it back without ever leaving pressure. Outside, life-support technicians watch the "
        "gas mixture, the heat and the humidity around the clock. At the end of a job the divers face days of slow "
        "decompression before they can step out. Such complexes, ashore or on the decks of diving support vessels, "
        "built and serviced the pipelines and platforms of the oil fields at sea.",
  strategy="Divers living under pressure do deep work in shifts: production, a little health and an engineer. Sealab "
           "II needs a Saturation Complex.",
  icon='Two linked white pressure chambers with round ports on a ship deck and a yellow diving bell mated to the top. '
       'White, yellow and steel blue.',
  splash=None)

B(key='HZ_SEALAB_II', kind='WW', name='Sealab II', tech=SD, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=COAST + [('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SATURATION_COMPLEX']))],
  # review r11-rev-t6: research 14 -> 16, happiness 1 -> 2 (4.68 per 1,000 < the Atomic median 5.24 at the final price)
  eff=[('CommerceChanges', commerce(0, 16, 4)), ('YieldChanges', yields(0, 4)), ('iHealth', 2), ('iHappiness', 2),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 3)]))],
  gp=('UNIT_SCIENTIST', 3), props=[('TOURISM', 3)], flav=[('SCIENCE', 6), ('PRODUCTION', 2)], nuke=True,
  summary='coastal; +16 research, +4 culture, +4 production, +2 health, +2 happy, +3 experience for ships, Great '
          'Scientist points, tourism 3; needs pop 10 and a Saturation Complex',
  pedia="Sealab II was the United States Navy's second undersea habitat, a steel cylinder nearly twice the size of the "
        "first, lowered in 1965 onto the sea floor off the Scripps Institution of Oceanography at La Jolla, California, "
        "62 metres down. Three teams of aquanauts lived in it for fifteen days each, working in cold, murky water, "
        "testing tools and salvage methods and studying the life around them, and the former astronaut Scott "
        "Carpenter stayed below for a record thirty days. A bottlenose dolphin of the Navy, Tuffy, carried supplies "
        "and messages between the surface and the habitat. Inside, the divers breathed a mixture of helium and oxygen "
        "that made their voices squeak. George Bond, the father of saturation diving, known to the divers as Papa "
        "Topside, watched over the program from the surface.",
  strategy="The Navy's habitat on the sea floor brings research, production, health and Great Scientists, and sends "
           "out experienced crews. It needs a Saturation Complex.",
  icon='A long steel cylinder habitat on legs on a sandy sea floor, divers with lamps beside it and a dolphin above. '
       'Steel grey, sandy brown and blue-green.',
  splash='Off La Jolla, 1965: the steel cylinder of Sealab II rests on the murky sea floor in a cone of lamp light, '
         'aquanauts in black wetsuits and full-face masks carrying tools to its open hatch while a dolphin glides down '
         'with a line from the surface. Dim blue-green water; steel grey and lamp yellow.')

# ------------------------------------------------------------------ Offshore Engineering (Atomic)
B(key='HZ_OFFSHORE_SUPPLY_BASE', kind='REG', name='Offshore Supply Base', tech=OE, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(3)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 10)]))],
  props=[('WATER_POLLUTION', 3)], flav=[('PRODUCTION', 4), ('GOLD', 3)],
  summary='coastal; +3 production, +3 gold, +10 percent sea-unit production, water pollution 3',
  pedia="An offshore supply base is the harbour that keeps platforms at sea alive. Supply vessels load drill pipe, "
        "cement, mud, fuel, water and food at its quays, helicopters carry the crews out from its heliport, and its "
        "yards store the anchors, chains and spare parts of a whole oil field. Bases of this kind turned small ports "
        "into boom towns once oil was found under the North Sea: Aberdeen, Stavanger and Esbjerg grew rich on them in "
        "the 1970s, as Morgan City in Louisiana had on the Gulf of Mexico a generation before. When the fields decline, "
        "the same quays take in the platforms brought ashore to be broken up, and they are now turning to serve wind "
        "farms at sea.",
  strategy="The harbour of the oil fields at sea brings production and gold and builds ships faster. The Oil Rocks need "
           "an Offshore Supply Base.",
  icon='A busy quay with an orange supply ship loading drill pipes under a tall yellow crane, a helicopter pad on a '
       'roof. Orange, yellow and harbour grey.',
  splash=None)

B(key='HZ_OIL_ROCKS', kind='WW', name='Oil Rocks', tech=OE, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 3),
  gates=COAST + [('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_OFFSHORE_SUPPLY_BASE']))],
  # review r11-rev-t6: production 14 -> 16, happiness 2 -> 3 (4.91 per 1,000 < the Atomic median at the final price)
  eff=[('YieldChanges', yields(0, 16)), ('CommerceChanges', commerce(12, 0, 4)), ('iHappiness', 3),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 25)]))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[('WATER_POLLUTION', 5), ('TOURISM', 2)],
  flav=[('PRODUCTION', 6), ('GOLD', 4)], nuke=True,
  summary='coastal; +16 production, +12 gold, +4 culture, +3 happy, +25 percent sea-unit production, Great Engineer '
          'points, water pollution 5, tourism 2; needs pop 10 and an Offshore Supply Base',
  pedia="Oil Rocks, Neft Dashlari in Azerbaijani, is a town built on piles and trestles in the open Caspian Sea, 39 "
        "kilometres from the nearest shore and 86 from Baku. Soviet oilmen struck oil there on 7 November 1949, more "
        "than a kilometre below the sea floor, and built their first platforms on ships sunk as foundations. The "
        "field grew into a settlement joined by more than two hundred kilometres of roads on piles, with nine-storey "
        "hostels, hotels, a palace of culture, a bakery and a lemonade workshop, and in the 1960s and 1970s about five "
        "thousand oil workers lived and worked there in shifts. It is listed as the world's oldest offshore oil "
        "platform, and parts of it still produce, though storms and rust have taken many kilometres of its roads.",
  strategy="A city built on trestles over the sea brings great production, gold, faster shipbuilding and Great "
           "Engineers. It needs an Offshore Supply Base.",
  icon='Rows of steel trestle roads and small drilling platforms running across a flat grey sea to a cluster of '
       'apartment blocks on stilts. Rust brown, grey and sea blue.',
  splash='The Caspian Sea, 1950s: a road on steel piles runs far out across the water to drilling towers and blocks '
         'of flats standing on stilts, workers in caps ride a truck along it past oil derricks, and the shore is out of '
         'sight. Hazy morning light; rust, steel grey and pale blue.')

# ------------------------------------------------------------------ Underwater Habitats (Atomic)
B(key='HZ_AQUANAUT_STATION', kind='REG', name='Aquanaut Station', tech=UH, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('CommerceChanges', commerce(0, 4)), ('iHealth', 1)],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='coastal; +4 research, +1 health, education 4',
  pedia="An aquanaut station is a small habitat anchored on the sea floor near the coast, with a shore base and a "
        "support buoy above it. Scientists live in it for days or weeks, so that they can dive for hours without "
        "returning to the surface: they watch a reef through the night, follow fish and corals over a whole season and "
        "test instruments in the water they are meant for. The station's wet porch, open to the sea below, keeps the "
        "water out by the pressure of the air inside. Such stations are also schools, where divers, engineers and "
        "doctors learn how a small crew behaves when it is shut in, with danger all around and help hours away.",
  strategy="Scientists living on the sea floor add research, health and education to a coastal city. The Aquarius Reef "
           "Base needs an Aquanaut Station.",
  icon='A small round habitat on legs on a sandy sea floor with a yellow buoy floating above it on a line. Yellow, '
       'white and sea blue.',
  splash=None)

B(key='HZ_AQUARIUS_REEF_BASE', kind='WW', name='Aquarius Reef Base', tech=UH, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 2, 3),
  gates=COAST + [('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist(['BUILDING_HZ_AQUANAUT_STATION']))],
  # review r11-rev-t6: research 16 -> 20, health 2 -> 3 (4.64 per 1,000 < the Atomic median at the final price)
  eff=[('CommerceChanges', commerce(0, 20, 4)), ('iHealth', 3), ('iHappiness', 1)],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 6), ('TOURISM', 3)], flav=[('SCIENCE', 6), ('GROWTH', 2)], nuke=True,
  summary='coastal; +20 research, +4 culture, +3 health, +1 happy, education 6, tourism 3, Great Scientist points; '
          'needs pop 10 and an Aquanaut Station',
  pedia="Aquarius is an undersea laboratory on the sea floor beside Conch Reef, about nineteen metres down and some "
        "distance off Key Largo in Florida. Built in Texas in 1986 for the National Oceanic and Atmospheric "
        "Administration and first used in the Virgin Islands, it was moved to Florida and placed on the reef in 1993. "
        "Its three steel compartments house four scientists and two technicians on missions of about ten days, and a "
        "buoy on the surface supplies it with power and air. Scientists living in it have studied coral, sponges and "
        "fish around the clock, and since 2001 NASA has sent crews of astronauts and engineers there on its NEEMO "
        "missions to rehearse spacewalks, medicine and the work of exploring the Moon and asteroids. A university of "
        "Florida took it over in 2014 and keeps it working, one of the very last undersea laboratories in service.",
  strategy="The reef laboratory where astronauts train under the sea brings much research, education and Great "
           "Scientists. It needs an Aquanaut Station.",
  icon='A long white cylinder resting on a reef with a diving porch below, divers and fish around it and a buoy above. '
       'White, coral pink and turquoise.',
  splash='Conch Reef off Key Largo: the steel cylinder of Aquarius rests on its baseplate among corals and sponges in '
         'clear turquoise water, two aquanauts in white suits carry a tool frame toward it like spacewalkers while '
         'shoals of fish pass and a yellow buoy floats far above. Bright filtered sunlight; turquoise, white and coral.')

# ------------------------------------------------------------------ Extraterrestrial Submersibles (Transhuman; space)
B(key='HZ_KRAKEN_MARE_SURVEY_STATION', kind='REG', name='Kraken Mare Survey Station', tech=ES, adv='ADVISOR_SCIENCE',
  cats=TITANIC, sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_METHANE_OCEAN']))],
  eff=[('CommerceChanges', commerce(6, 30, 4)), ('YieldChanges', yields(0, 6))],
  props=[], flav=[('SCIENCE', 5), ('PRODUCTION', 2)],
  summary='Titan cities by the methane sea: +30 research, +6 gold, +4 culture, +6 production',
  pedia="A survey station on the shore of Titan's largest sea is the home port of the robot submarines that explore "
        "it. Its hangar keeps them warm, charged and repaired between dives in liquid methane and ethane at about 180 "
        "degrees below zero, and its antennas relay their data to the city. The station charts the depth and currents "
        "of the sea, samples the dissolved gases and organic sediments on its floor and watches its tides and waves. "
        "The same knowledge tells the city where to draw hydrocarbons and where to build safely on the shore.",
  strategy="Submarine surveys of Titan's methane sea bring a Titan city research, production and some gold.",
  icon='A low domed hangar on an icy orange shore with a slender submarine sliding into dark liquid down a ramp. '
       'Orange haze, ice white and black liquid.',
  splash=None)

B(key='HZ_EUROPAN_HYDROBOT_BAY', kind='REG', name='Europan Hydrobot Bay', tech=ES, adv='ADVISOR_SCIENCE',
  cats=JOVIAN, sizes=(1, 1, 1, 1),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_EUROPA', 'TERRAIN_ENCELADUS', 'TERRAIN_SUBSURFACE_OCEAN']))],
  eff=[('CommerceChanges', commerce(10, 30)), ('iHappiness', 1),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  props=[], flav=[('SCIENCE', 5), ('GOLD', 2)],
  summary='ice-moon cities (Europa, Enceladus, subsurface ocean): +30 research, +10 gold, +1 happy, 1 Scientist slot',
  pedia="A hydrobot bay is the workshop at the head of a melt shaft through the ice of Europa or Enceladus. Melting "
        "probes, cryobots, carry small swimming robots down through kilometres of ice and set them free in the dark "
        "salt ocean below, where they map the underside of the ice, sample the water and search the sea floor for "
        "warm vents and for chemistry that might support life. The bay recovers, cleans and repairs the robots that "
        "return and keeps their findings sealed from any contamination by the city above.",
  strategy="Robot swimmers in the ocean under the ice bring an ice-moon city research, gold and a scientist.",
  icon='A cutaway of thick blue ice with a glowing shaft down to dark water where a small torpedo-shaped robot '
       'swims. Ice blue, white and deep navy.',
  splash=None)

# ---------------------------------------------------------------- units
# deep copy of a live UnitInfo + an edit list (ENGINE_FACTS_R8_UNITS 11.1); costs between the live line neighbours.
# 'drop' = child elements removed (all of that name); 'cats' = MapCategoryTypes replaced; 'builds' = Builds replaced;
# 'upgrades' = the clone's own link kept (written again) - None = left as in the clone.
UNDERWATER_BUILDS = ['BUILD_TUNNEL', 'BUILD_LIGHTHOUSE_CORAL', 'BUILD_LIGHTHOUSE_REEF',
                     'BUILD_LIGHTHOUSE_GREAT_BARRIER_REEF', 'BUILD_TIDAL_HARNESS', 'BUILD_SEA_MILL',
                     'BUILD_HZ_ARTIFICIAL_REEF']
UNIT_SPEC = [
    # review r11-rev-t6: UNIT_HZ_HELMET_DIVER DROPPED - its seven builds (tunnel, three reef lighthouses, tidal harness,
    # sea mill, artificial reef) are ALL in UR's Bucket Dredger list (and the Platform Supply Vessel's): decision 10
    # keeps it only if it builds underwater works the UR sea workers do not. No WN build is added (moot).
    dict(type='UNIT_HZ_TITAN_SUBMARINE', name='Titan Submarine', clone='UNIT_HZ_ORBITAL_SURVEYOR', tech=ES, and_techs=[],
         art=None, upgrades=None, obsolete=None,
         set=dict(iCost=2700, iMoves=10, iCombat=20), cats=TITANIC, builds=None,
         drop=[],
         neighbours='Titan-only explorer below the Orbital Surveyor (x156, 3000 hammers, 20 moves); keeps the clone\'s '
                    'upgrade to the Recon Probe (Planet Scouting x176)',
         pedia="The Titan submarine is a robot explorer for the hydrocarbon seas of Saturn's moon Titan. It was "
               "proposed by Steven Oleson, Ralph Lorenz and their colleagues, and a study of NASA's Innovative Advanced "
               "Concepts programme at the Glenn Research Center worked it out from 2014: a vessel about six metres long "
               "with a dry mass of about 500 kilograms, powered by radioisotope generators of about 900 watts whose "
               "waste heat would keep it working in liquid methane and ethane far colder than any sea on Earth. Set down "
               "in Kraken Mare or Ligeia Mare, it would cruise the sea, sample the liquid, sound the depth and chart the "
               "shores and the sea floor. Later craft of the same kind could guide the first settlers to the shores of "
               "Titan's seas.",
         help="An explorer for Titan only: it surveys the methane seas and shores of Titan and sees far. Upgrades to the "
              "Recon Probe.",
         brief='A slender torpedo-shaped submarine with a tall antenna fin surfacing in dark orange liquid under a hazy '
               'sky with Saturn faint above. Orange, amber and black.'),
]

# ---------------------------------------------------------------- re-home proposals (manual verdicts; see notes_LA.md 5)
# review r11-rev-t6: the UNIT_OFFSHORE_PLATFORM re-home is WITHDRAWN - the final plan puts Offshore Engineering at new
# column 115, 16 columns after Plastics (99); the author's own condition was 108 or earlier (round 8's rule d <= +9).
# rehome_check_r11.py says SAFE-LATER (nothing stranded), but the move is beyond the accepted distance.
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ENGINEER', 'Guglielmo de Lorena', 'Italian engineer, 16th century; built and tested a diving bell near Rome (1535)'),
    ('UNIT_GREAT_ENGINEER', 'Augustus Siebe', 'German-born British engineer, 1788-1872; the closed diving dress'),
    ('UNIT_GREAT_ENGINEER', 'Charles Deane', 'English inventor, 1796-1848; the smoke helmet (1823) taken under water'),
    ('UNIT_GREAT_ENGINEER', 'Charles Pasley', 'British general and engineer, 1780-1861; cleared the Royal George (1839-43)'),
    ('UNIT_GREAT_ENGINEER', 'William Walker', 'English diver, 1869-1918; underpinned Winchester Cathedral (1906-11)'),
    ('UNIT_SCIENTIST', 'John Scott Haldane', 'Scottish physiologist, 1860-1936; staged decompression tables (1908)'),
    ('UNIT_SCIENTIST', 'William Thomson', 'Belfast-born physicist, 1824-1907 (Lord Kelvin); the mirror galvanometer'),
    ('UNIT_SCIENTIST', 'George F. Bond', 'American naval physician, 1915-1983; father of saturation diving'),
    ('UNIT_MERCHANT', 'Cyrus Field', 'American merchant, 1819-1892; promoter of the Atlantic cable'),
    ('UNIT_MERCHANT', 'John Pender', 'Scottish merchant, 1816-1896; founder of the Eastern Telegraph Company'),
]

HINTS = [
    "Porthcurno Cable Station, the capstone of the Fathom, needs two Cable Stations and two Recompression Chambers in "
    "your empire and then makes every one of them earn more.",
    "Almost every building of the Fathom needs a coastal city; the Kraken Mare Survey Station is built on Titan beside "
    "its methane sea and the Europan Hydrobot Bay on the ice moons.",
]


# ====================================================================================== EMIT: buildings and texts
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, ch, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, ch, x, ch))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and USE_TRADITION:      # schema: immediately before MapCategoryTypes (ROUND8_GUIDE 4.3)
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (e['kind'] == 'WW' and is_space(e)) else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    if e.get('power'):
        L.append(('iPower', e['power']))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return list(ORDER)


def strategy_text(t):
    # THREAD_NOTES_R11 3: no "leads to <technology>" sentence (it goes stale when the plan moves)
    return TECHS[t][6] + '.'


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strategy_text(t))]
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    for u in UNIT_SPEC:
        k = 'TXT_KEY_' + u['type']
        out += [(k, u['name']), (k + '_PEDIA', u['pedia']), (k + '_HELP', u['help'])]
    return out


# ====================================================================================== EMIT: units (RC / RO pattern)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(kind, wanted):
    out = {}
    for rel in R['kinds'][kind]['files']:
        if os.path.basename(rel).lower().startswith('zdepend'):
            continue
        path = os.path.join(MOD, rel)
        if not os.path.isfile(path):
            continue
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                tt = [c for c in e if ln(c) == 'Type']
                if tt and tt[0].text and tt[0].text.strip() in wanted and tt[0].text.strip() not in out:
                    out[tt[0].text.strip()] = (e, rel)
    return out


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def put(el, tag, value, after=None):
    old = child(el, tag)
    new = value if isinstance(value, etree._Element) else None
    if new is None:
        new = etree.Element(tag)
        new.text = str(value)
    if old is not None:
        el.replace(old, new)
        return
    if after is None:
        el.append(new)
        return
    a = child(el, after)
    if a is None:
        raise KeyError('anchor <%s> not found for <%s>' % (after, tag))
    a.addnext(new)


def drop_all(el, tag):
    for c in [c for c in el if ln(c) == tag]:
        el.remove(c)


def lst(outer, inner, items):
    return etree.fromstring('<%s>%s</%s>' % (outer, ''.join('<%s>%s</%s>' % (inner, i, inner) for i in items), outer))


def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


def unit_art_tag(src):
    mg = child(src, 'UnitMeshGroups')
    g0 = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
    return (child(g0, 'EarlyArtDefineTag').text or '').strip()


def build_units():
    live_u = load_live('UnitInfo', set(u['clone'] for u in UNIT_SPEC))
    arts_wanted = {}
    for u in UNIT_SPEC:
        arts_wanted[u['type']] = u['art'] or unit_art_tag(strip_ns(copy.deepcopy(live_u[u['clone']][0])))
    live_a = load_live('UnitArtInfo', set(arts_wanted.values()))
    units, arts, diffs = [], [], []
    for u in UNIT_SPEC:
        src, rel = live_u[u['clone']]
        el = strip_ns(copy.deepcopy(src))
        put(el, 'Type', u['type'])
        put(el, 'Description', 'TXT_KEY_%s' % u['type'])
        put(el, 'Civilopedia', 'TXT_KEY_%s_PEDIA' % u['type'])
        put(el, 'Help', 'TXT_KEY_%s_HELP' % u['type'], after='Civilopedia')
        if child(el, 'Strategy') is not None:
            el.remove(child(el, 'Strategy'))
        put(el, 'PrereqTech', u['tech'])
        if u['and_techs']:
            put(el, 'TechTypes', lst('TechTypes', 'PrereqTech', u['and_techs']), after='PrereqTech')
        if u['obsolete']:
            put(el, 'ObsoleteTech', u['obsolete'], after='PrereqTech')
        for tag in u['drop']:
            drop_all(el, tag)
        if u['upgrades']:
            put(el, 'UnitUpgrades', lst('UnitUpgrades', 'UnitType', u['upgrades']))
        if u['cats']:
            put(el, 'MapCategoryTypes', lst('MapCategoryTypes', 'MapCategoryType', u['cats']))
        if u['builds']:
            put(el, 'Builds', lst('Builds', 'BuildType', u['builds']))
        for k, v in u['set'].items():
            if v is not None:
                put(el, k, v)
        if child(el, 'Capture') is not None and (child(el, 'Capture').text or '').strip() == u['clone']:
            put(el, 'Capture', u['type'])
        mg = child(el, 'UnitMeshGroups')
        g0 = [c for c in mg if ln(c) == 'UnitMeshGroup'][0]
        put(g0, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
        for g in [c for c in mg if ln(c) == 'UnitMeshGroup'][1:]:
            if child(g, 'EarlyArtDefineTag') is not None:
                put(g, 'EarlyArtDefineTag', 'ART_DEF_' + u['type'])
            for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
                if child(g, tg) is not None:
                    g.remove(child(g, tg))
        for tg in ('LateArtDefineTag', 'MiddleArtDefineTag'):
            if child(g0, tg) is not None:
                g0.remove(child(g0, tg))
        units.append((u, el, rel))
        a, arel = live_a[arts_wanted[u['type']]]
        a = strip_ns(copy.deepcopy(a))
        put(a, 'Type', 'ART_DEF_' + u['type'])
        put(a, 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % u['type'][len('UNIT_'):].lower())
        arts.append((u, a, arts_wanted[u['type']]))
        diffs.append(unit_diff(strip_ns(copy.deepcopy(src)), el))
    return units, arts, diffs


def flat(el, prefix=''):
    out = {}
    for c in el:
        if not ln(c):
            continue
        k = prefix + ln(c)
        kids_ = [x for x in c if ln(x)]
        if kids_:
            out[k] = ' '.join(sorted(etree.tostring(x, encoding='unicode').replace('\n', '').replace('\t', '')
                                     for x in kids_))
        else:
            out[k] = (c.text or '').strip()
    return out


def unit_diff(a, b):
    fa, fb = flat(a), flat(b)
    lines = []
    for k in sorted(set(fa) | set(fb)):
        if fa.get(k) != fb.get(k):
            va, vb = fa.get(k, '-'), fb.get(k, '-')
            lines.append('  %-22s %s  ->  %s' % (k, va[:90], vb[:90]))
    return lines


# ====================================================================================== main
def main():
    missing = [t for t in MUST if t not in TECHS] + [t for t in TECHS if t not in MUST]
    if missing:
        sys.exit('techs not matching the draft musts: %s' % missing)
    dropped = [t for t in TECHS if PLAN_ROWS and t not in PLAN_ROWS]
    if dropped:
        print('NOTE: the round-11 plan holds LA rows but not yet these (placing in progress, or dropped - then move '
              'their content): %s' % dropped)
    n = lambda k: sum(1 for e in SPEC if e['kind'] == k)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch LA (round 11 "Grandeur", thread "the Fathom"): living and working under the sea '
           '- %d ordinary buildings, %d World Wonders, %d National Wonder. Generated by _work/gen_la.py -->'
           % (n('REG'), n('WW'), n('NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(LA, 'Modules', 'Horizons', 'Horizons_LA_CIV4BuildingInfos.xml'), '\n'.join(xml))

    units, arts, diffs = build_units()
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, round 11, batch LA: a diving party and a Titan submarine. Every unit is a copy of a '
           'live unit of the same role with a short list of edits (staging/LA/notes_LA.md) and reuses a live model; '
           'generated by _work/gen_la.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u, el, rel in units:
        out.append('\t\t<!-- %s: clone of %s (%s) -->' % (u['name'], u['clone'], rel.replace('\\', '/')))
        ser(el, 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(LA, 'Modules', 'Horizons', 'Horizons_LA_CIV4UnitInfos.xml'), '\n'.join(out))
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, round 11, batch LA: unit art defines. Every model, animation and shadow is a live one; '
           'new are the Type and the Button -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">', '\t<UnitArtInfos>']
    for u, a, donor in arts:
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (u['name'], donor, (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(LA, 'Modules', 'Horizons', 'Horizons_LA_CIV4ArtDefines_Unit.xml'), '\n'.join(out))
    dl = []
    for u, d in zip(UNIT_SPEC, diffs):
        dl.append('%s (clone %s):' % (u['type'], u['clone']))
        dl += d
    write(os.path.join(HERE, 'diff_LA.txt'), '\n'.join(dl) + '\n')

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(LA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_LA_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(LA, 'techs_LA.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    for u in UNIT_SPEC:
        art.append('\t'.join((u['type'][len('UNIT_'):].lower(), 'icon', u['name'] + ' (unit)',
                              u['brief'] + ' Unit button; one figure or vehicle, readable at 64 px; no text.')))
    write(os.path.join(LA, 'art_LA.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(LA, 'rehome_LA.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(LA, 'gp_names_LA.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(LA, 'hints_LA.json'), json.dumps(HINTS, indent=2) + '\n')

    items = ['kind\ttype\tname\ttech\tand_techs\tcost\tcost_col\tcats\tsummary']
    for e in SPEC:
        items.append('\t'.join((e['kind'], 'BUILDING_' + e['key'], e['name'], e['tech'], ','.join(e.get('and_techs', [])),
                                str(cost(e)), str(max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])),
                                ','.join(e['cats']), e['summary'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        items.append('\t'.join(('UNIT', u['type'], u['name'], u['tech'], ','.join(u['and_techs']), str(u['set']['iCost']),
                                str(cc), ','.join(u['cats'] or ['(clone)']), u['neighbours'])))
    write(os.path.join(HERE, 'items_LA.tsv'), '\n'.join(items) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNIT_SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-32s %-40s %6d  cc%s' % (e['kind'], e['key'], e['tech'], cost(e), cost_col(e['tech'])))
    for u in UNIT_SPEC:
        cc = max([cost_col(u['tech'])] + [cost_col(t) for t in u['and_techs']])
        med = sorted(UNIT_MEDIAN.get(cc, [0]))
        print('  UNIT %-28s %-40s %6d  cc%d (column median unit cost %s)' % (u['type'], u['tech'], u['set']['iCost'], cc,
                                                                            med[len(med) // 2]))
    for t in PROVISIONAL:
        print('PROVISIONAL: %s (cost_col %d = middle of the live %s technologies)' % (t, cost_col(t), DRAFT_ROWS[t]['era']))


if __name__ == '__main__':
    main()
