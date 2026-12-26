# -*- coding: ascii -*-
"""gen_fd.py - single source of truth for Horizons batch FD (round 13 "Deep Time", Act I "The Thaw"):
24 stories of the Ice Age and the thaw (four per state T0-T5) and 10 wonders of the Ice Age world
(8 World Wonders + 2 National Wonders).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_FD_CIV4EventTriggerInfos.xml      24 triggers
    Modules/Horizons/Horizons_FD_CIV4EventInfos.xml             the choices
    Modules/Horizons/Horizons_FD_CIV4BuildingInfos.xml          8 World Wonders + 2 National Wonders
    XML/GameText/Modules/Horizons/Horizons_FD_CIV4GameText.xml  every text
    stories_FD.tsv               DECISIONS_R13 15: trigger state phase rank (read by staging/DT/_work/gen_dt.py)
    art_FD.tsv                   picture requests (round 11 format: id kind subject brief)
    _work/art_FD.tsv             the same rows (the brief asks for it in _work)
    _work/markers_for_DT.tsv     the markers the wonders name (DECISIONS_R13 15)
    _work/table_FD.tsv           the wonder table (tech, column, cost, value, ratio, gate, effect)
    _work/stories_table_FD.tsv   the story table (every field, effects, words, sources)

Rules (DECISIONS_R13 11, 15, 16; AUTHOR_BRIEF_R13; KE / KB of round 12 as models):
  * stories: trigger EVENTTRIGGER_HZ_FD_<state>_<NAME>, choices EVENT_HZ_FD_<state>_<NAME>_<i>; iWeight -1,
    PythonCanDo canDoHzDeepTimeStory (DT's wrapper; it reads the state / phase / rank of stories_FD.tsv), not
    recurring, bPickCity, no plot, no terrain, no technology (the state is the gate; Act I states exist only in an
    Ice Age game), ObsoleteTechs TECH_CLASSICAL_LIFESTYLE (two eras on, KE's rule); two or three choices of different
    kinds, at least one costs nothing and can always be applied (no culture); Prehistoric envelope (gold <= 60,
    culture <= 120), about KE's 70 percent of it.
  * wonders: PrereqInCityBuildings = the marker (BUILDING_HZ_MARK_ICE_AGE; Cantre'r Gwaelod
    BUILDING_HZ_MARK_DROWNED_LAND), a Prehistoric technology with a reason, cost = house rule at the cost column
    (content/r8/cost_levels_r8.tsv: WW x6, NW x2), value per 1,000 hammers by tools/wonder_rebalance.py's model
    (imported read-only) at 1.00-1.35 x the Prehistoric core median (WW) / about 2 x (NW).
Run:  python gen_fd.py            write everything, print the summary and the self-check
      python gen_fd.py --check    write nothing; exit 1 on a fault
"""
import csv
import io
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order)

BATCH = 'FD'
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
HOOK = 'canDoHzDeepTimeStory'
OBSOLETE = 'TECH_CLASSICAL_LIFESTYLE'
ICE = 'BUILDING_HZ_MARK_ICE_AGE'
DROWNED = 'BUILDING_HZ_MARK_DROWNED_LAND'
DECIDED_TYPES = {ICE, DROWNED}          # DECISIONS_R13 11 / 15 (created by DT)
STATES = ['T0', 'T1', 'T2', 'T3', 'T4', 'T5']
MIN_POP = {'T0': 1, 'T1': 1, 'T2': 1, 'T3': 1, 'T4': 1, 'T5': 1}    # decision 37: no minimum in Act I (was T2/T3 2, T4/T5 3; no story text speaks of a large town)
GOLD = {'T0': (30, 15), 'T1': (30, 15), 'T2': (30, 15), 'T3': (35, 20), 'T4': (35, 20), 'T5': (35, 20)}
CULT = {'T0': 60, 'T1': 60, 'T2': 60, 'T3': 80, 'T4': 80, 'T5': 80}
GOLD_GAIN_MAX, CULTURE_MAX = 60, 120    # round 11's era table, Prehistoric
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER')
EARTH = ['MAPCATEGORY_EARTH']


def read_tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
LIVE_TYPES = set(REFS['types'])
LIVE_KEYS = set(REFS['text_keys'])
COSTCOL = dict((r['type'], int(float(r['cost_col'])))
               for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')) if r.get('cost_col'))
RULES = {}
for _r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if _r.get('rule_WW') and _r.get('rule_NW'):
        RULES[int(_r['cost_col'])] = {'WW': int(_r['rule_WW']), 'NW': int(_r['rule_NW'])}
TARGETS = dict((r['era'], float(r['core_median']))
               for r in read_tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))


def resolve(tech):
    """(live column, era, cost column, source). Live columns 1-25 equal the frozen cost columns (PRIMER_R11 3)."""
    info = REFS['techs'][tech]
    gx = info['gx']
    cc = COSTCOL.get(tech, gx if gx <= 25 else None)
    return gx, info['era'], cc, ('cost_columns' if tech in COSTCOL else 'live column (<= 25)')


# ====================================================================================== STORIES
STORIES = []


def ev(desc, **fx):
    d = dict(fx)
    d['desc'] = desc
    return d


def gold(st):
    g, r = GOLD[st]
    return dict(gold=g, rgold=r)


def story(state, rank, phase, name, title, place, src, facts, news, text, events, art):
    STORIES.append(dict(state=state, rank=rank, phase=phase, name=name, title=title, place=place, src=src,
                        facts=facts, news=news, text=text, events=events, art=art))


# ------------------------------------------------------------------ T0 Glacial Maximum
story('T0', 0, 'during', 'LAKES_OF_WILLANDRA', 'The lakes of Willandra',
      'Willandra Lakes, New South Wales; full 50,000-19,000 years ago',
      'w_Willandra_Lakes_Region, w_Mungo_National_Park',
      'seventeen dry lakes; deep, relatively fresh water between 50,000 and 19,000 years ago; Aboriginal people on the '
      'shores 40,000 years ago; sand and clay dunes on the eastern shores; traditional meeting place of three peoples',
      'The elders of the %s1_civ_adjective city of %s2_city call the bands together on the shore of the full lake.',
      'In the dry west of New South Wales lies a chain of seventeen dry lake beds, the Willandra Lakes. Their shore '
      'layers show that the lakes held deep, fairly fresh water from about 50,000 until about 19,000 years ago, '
      'through the coldest part of the last ice age, and people lived on their shores at least 40,000 years ago. Then '
      'the water failed, the levels rose and fell, and the lakes dried for good, leaving dunes of sand and clay along '
      'their eastern shores. The elders of %s2_city ask what to do while their own lake is full.',
      [ev('Keep the shore as a meeting place for all the bands.', culture=CULT['T0']),
       ev('Trade fish and shell with the dry country.', **gold('T0'))],
      'A broad blue lake in a dry red Australian plain under a huge sky, a long pale crescent dune of sand and clay '
      'along the far shore, small bark shelters and smoke from cooking fires at the water edge, people with fish '
      'traps in the shallows. Blue, ochre red, pale sand.')

story('T0', 1, 'during', 'FOOTPRINTS_BY_LAKE_OTERO', 'Footprints by Lake Otero',
      'Tularosa Basin, New Mexico; 23,000-21,000 years ago',
      'w_White_Sands_National_Park, w_Settlement_of_the_Americas',
      'about 60 human footprints in gypsum layers; seeds of Ruppia cirrhosa dated 21,000-23,000 years; doubts (water '
      'plant carbon); confirmed by pollen and OSL of quartz grains; debate continues (physical mixing, hard water '
      'effect); ground sloth and Columbian mammoth tracks; Lake Otero dried and left the dunes',
      'The hunters of the %s1_civ_adjective city of %s2_city follow fresh tracks along the muddy shore.',
      'In the Tularosa Basin of New Mexico a lake, Lake Otero, once covered the floor where white gypsum dunes lie '
      'today. In its old shore muds researchers found some sixty human footprints, sealed between layers with seeds '
      'of a water plant dated to between 23,000 and 21,000 years ago, at the height of the last ice age. Tracks of '
      'ground sloths and mammoths cross the same ground. Some scholars doubted the dates, since water plants take up '
      'old carbon; tests on pollen and quartz grains then gave the same age, but the debate goes on. The hunters of '
      '%s2_city follow fresh tracks along their own shore.',
      [ev('Follow the herds along the shore.', **gold('T0')),
       ev('Read the tracks - who passed, and when.', spec=(SCIENTIST, 1))],
      'Wet grey-white lake mud at dawn under a pale sky, a line of human footprints crossing the larger round tracks '
      'of a giant ground sloth, a distant figure with a spear walking away along the shore, low hills beyond. '
      'Gypsum white, grey mud, pink dawn.')

story('T0', 2, 'during', 'THOSE_WHO_WAITED', 'Those who waited',
      'Beringia, about 25,000 years ago',
      'w_Beringia, w_Settlement_of_the_Americas',
      'land bridge up to 1,000 km wide; a small population of at most a few thousand arrived in Beringia from eastern '
      'Siberia during the LGM; isolated about 25,000 years ago forming a new genetic group; two lineages between '
      '14,500 and 17,000 years ago; ice sheets and coastal glaciers blocked the way south',
      'The people of the %s1_civ_adjective city of %s2_city winter at the edge of the ice and wait.',
      'At the glacial maximum the sea stood so low that a plain up to a thousand kilometres wide joined Siberia to '
      'Alaska. Geneticists read in the DNA of Native Americans that their ancestors became a people of their own '
      'around 25,000 years ago, cut off from the rest of Asia. A small population, at most a few thousand by one '
      'estimate, lived on in the north through the cold, while ice sheets barred the way south; only thousands of '
      'years later did their descendants split into the lineages that spread through the Americas. The people of '
      '%s2_city also wait at the edge of the ice.',
      [ev('Wait out the cold, and keep the bands together.', culture=CULT['T0']),
       ev('Send scouts along the ice front for a way through.', **gold('T0'))],
      'A wide windswept tundra plain under a low winter sun, a wall of blue-white glacier ice across the horizon, a '
      'small camp of hide tents with smoke, people in fur clothing looking towards the ice, a herd of horses far off. '
      'Pale gold grass, blue ice, grey sky.')

story('T0', 3, 'during', 'CAVE_ABOVE_THE_FAR_SHORE', 'The cave above the far shore',
      'Cosquer Cave near Marseille; painted about 27,000 and 19,000 years ago',
      'w_Cosquer_Cave',
      'entrance 37 m under water; shore several km south and the sea up to 100 m below the entrance in glacial '
      'times; 65 hand stencils (27,000 years); animals about 19,000 years; 177 animals incl. horses, ibex, 9 seals, '
      '3 great auks, jellyfish; four fifths of the cave submerged, destroying art there; entrance found 1985',
      'The painters of the %s1_civ_adjective city of %s2_city climb to a cave above the shelf plain.',
      'Near Marseille the entrance of the Cosquer Cave now lies 37 metres under the sea. When people painted it, about '
      '27,000 and again about 19,000 years ago, the shore lay several kilometres away and the sea stood up to a '
      'hundred metres below the entrance. They left 65 hand stencils and 177 animals, among them horses, ibex, '
      'seals, great auks and jellyfish. As the ice melted the sea rose into the cave and destroyed the art in four '
      'fifths of it. A diver found the drowned entrance in 1985. The painters of %s2_city look out over the shelf '
      'plain to the far sea.',
      [ev('Paint the hands of the whole band on the wall.', culture=CULT['T0']),
       ev('Let the best painter teach the young.', spec=(ARTIST, 1))],
      'Inside a limestone cave lit by a small flame, a wall with black and red hand stencils and a painted seal and a '
      'great auk beside a horse, seen from the dark; through the cave mouth a far view down over a wide dry plain to '
      'a distant blue sea. Ochre, black, warm firelight, distant blue.')

# ------------------------------------------------------------------ T1 The First Warmth
story('T1', 0, 'during', 'THE_ICE_DAM_BREAKS', 'The ice dam breaks',
      'Glacial Lake Missoula and the Channeled Scablands; 15,000-13,000 years ago',
      'w_Missoula_floods',
      'ice dam on the Clark Fork in the Idaho Panhandle (w_Glacial_Lake_Missoula, reviewer); lake drained, ice reformed, lake refilled; dozens of floods between 15,000 and '
      '13,000 years ago, cycle about 55 years; largest about 10 cubic km per hour; Bretz 1923; views initially '
      'disregarded; acrimonious 40-year debate; Bretz and Pardee identified Lake Missoula as the source',
      'Scouts of the %s1_civ_adjective city of %s2_city report water rising behind a wall of ice.',
      'At the end of the last ice age a tongue of ice blocked the Clark Fork river in what is now northern Idaho and '
      'dammed Glacial Lake Missoula. Again and again the ice dam failed, the lake poured across eastern Washington, and the '
      'ice closed and the lake refilled; geologists count dozens of floods between 15,000 and 13,000 years ago, the '
      'largest some ten cubic kilometres an hour. When J Harlen Bretz said in 1923 that a flood had '
      'carved the land, his view was at first disregarded; after forty years of bitter debate the evidence bore him '
      'out. The scouts of %s2_city report water rising behind the ice.',
      [ev('Move the camps to high ground, and watch the ice.', spec=(ENGINEER, 1)),
       ev('Gather what the floods leave behind.', **gold('T1'))],
      'A vast muddy flood bursting through a broken wall of glacier ice into a canyon of dark basalt, giant '
      'ripples of gravel below, a few tiny figures on a high ridge in the foreground watching. Brown water, '
      'white ice, black rock, storm light.')

story('T1', 1, 'during', 'THE_SEA_COMES_UP_THE_PLAIN', 'The sea comes up the plain',
      'Meltwater Pulse 1A, 14,700-13,500 years ago; the Sunda Shelf',
      'w_Meltwater_pulse_1A, w_Sundaland',
      'MWP1a between 14,700 and 13,500 years ago, 16-25 m in about 400-500 years; source debated (Antarctic, '
      'Laurentide, Fennoscandian / Barents); Sundaland = Sunda Shelf, about the 120 m isobath, joined Borneo, Java, '
      'Sumatra to the mainland; modern land area about half its maximum extent',
      'The fishers of the %s1_civ_adjective city of %s2_city find the tide line higher every year.',
      'When the ice sheets began to melt in earnest the sea did not rise evenly. In the pulse that geologists call '
      'Meltwater Pulse 1A, between about 14,700 and 13,500 years ago, the world ocean rose by 16 to 25 metres within '
      'four or five centuries. Where the coast was flat the shore moved fast: Sundaland, the shelf that joined '
      'Borneo, Java and Sumatra to the mainland, keeps only about half of its greatest extent above the sea today. '
      'Whether the water came mostly from Antarctica or from the northern ice sheets is still argued. The fishers of '
      '%s2_city find the tide line higher every year.',
      [ev('Follow the fish inland with the sea.', **gold('T1')),
       ev('Mark the old shore with stones, and remember it.', culture=CULT['T1'])],
      'A flat tropical coastal plain at low evening light, the sea creeping in over grass and between palms, a row '
      'of standing stones half in the water marking an old shoreline, people carrying baskets and nets towards '
      'higher ground. Turquoise sea, green palms, gold light.')

story('T1', 2, 'during', 'VILLAGE_BY_LAKE_HULA', 'The village by Lake Hula',
      'Ain Mallaha (Eynan), Hula Valley; about 14,300-12,200 years ago',
      'w_Ain_Mallaha, w_Natufian_culture',
      'Natufian 15,000-11,500 BP, sedentary before agriculture; Ain Mallaha c. 14,326-12,180 cal BP by Lake Hula; '
      'round semi-subterranean dry-stone houses; hand mortars for nuts and grain; stone sickles; fish from Lake Hula; '
      'no domestication or cultivation except dogs; a burial with a hand on a puppy, earliest known evidence '
      'of dog domestication (w_Ain_Mallaha says "her hand", w_Natufian_culture "an elderly human": sex not claimed)',
      'The people of the %s1_civ_adjective city of %s2_city talk of staying the whole year in one place.',
      'In the warm centuries after about 14,600 years ago some hunters of the Levant stopped moving with the seasons. '
      'At Ain Mallaha, beside the old Lake Hula in northern Israel, Natufian people built round houses sunk into the '
      'ground with walls of dry stone, ground wild grain and nuts in stone mortars, cut wild cereals with stone '
      'sickles and fished in the lake. They lived there all year, though they farmed nothing. In one house an old '
      'person was buried with a hand on a puppy, among the oldest evidence of the tame dog. The people of %s2_city are '
      'tempted to stay.',
      [ev('Build houses of stone, and stay the winter.', spec=(ENGINEER, 1)),
       ev('Keep moving, and trade with those who stay.', **gold('T1')),
       ev('Bury the dead beneath the floors, with their dogs.', culture=CULT['T1'])],
      'A cluster of round stone-walled huts half sunk into a green hillside beside a reedy lake, a woman grinding '
      'grain in a stone mortar at a doorway, a small dog beside her, fishing nets drying, hills beyond. Warm stone '
      'grey, reed green, lake blue.')

story('T1', 3, 'during', 'TWO_ROADS_SOUTH', 'Two roads south',
      'Paisley Caves, Oregon; about 14,300 years ago; the coast road and the ice-free corridor',
      'w_Paisley_Caves, w_Settlement_of_the_Americas',
      'caves cut by Pleistocene waves of Summer Lake; coprolites with the oldest human DNA in North America, about '
      '14,300 BP; coprolite dates questioned (leaching, morphology: w_Paisley_Caves "Coprolite controversy"); '
      'challenge to Clovis first; ice-free corridor opened 13,000-12,000 BP; coastal route; refugia on '
      'islands; coastal evidence drowned by up to 100 m of sea level rise',
      'The people of the %s1_civ_adjective city of %s2_city argue over which road leads south.',
      'In caves that the waves of a great ice-age lake cut into an Oregon ridge, the Paisley Caves, researchers found '
      'dried human dung holding human DNA from about 14,300 years ago, older than the Clovis hunters once thought to '
      'be the first Americans, though some doubt the dating. A corridor between the two great ice sheets opened '
      'only around 13,000 years ago, so many think that the first comers followed the Pacific coast, past glaciers '
      'and island refuges, on shores the rising sea has since drowned. The people of %s2_city must choose their own '
      'road.',
      [ev('Take the coast road, and live from the sea.', **gold('T1')),
       ev('Wait for the ice to open the inland way.', culture=CULT['T1'])],
      'Two paths seen from a hill: on the left a rocky Pacific shore with a small skin boat and kelp in the surf '
      'beneath glaciers, on the right a narrow valley between two towering walls of ice; a group of travellers in '
      'furs at the fork in the foreground. Sea green, ice blue, brown furs.')

# ------------------------------------------------------------------ T2 The Cold Returns
story('T2', 0, 'during', 'FLOWER_OF_THE_COLD', 'The flower of the cold',
      'The Younger Dryas, about 12,900-11,700 years ago; named from Scandinavian sediments',
      'w_Younger_Dryas, w_Dryas_octopetala',
      '12,900-11,700 BP; named after Dryas octopetala, fossils abundant in Scandinavian sediments of the time, rare in '
      'the Bolling-Allerod when trees grew in Scandinavia (Bolling and Allerod sites in Denmark); cooling in a few '
      'decades: about 3 C North America, 2-6 C Europe, up to 10 C Greenland; Dryas octopetala = mountain avens, '
      'arctic-alpine, eight creamy white petals',
      'The foragers of the %s1_civ_adjective city of %s2_city find the woods thinning and the white flowers back.',
      'In the clays of Denmark and Scandinavia botanists found layer upon layer full of the leaves of the mountain '
      'avens, Dryas octopetala, a small white flower of the arctic tundra, laid down soon after the warm times when '
      'trees had grown there. The flower gave its name to the Younger Dryas, the last cold spell of the ice age, from '
      'about 12,900 to 11,700 years ago. Within a few decades Europe grew two to six degrees colder and Greenland up '
      'to ten, and tundra came back where woods had stood. The foragers of %s2_city see the white flowers return.',
      [ev('Learn the tundra again from the old songs.', culture=CULT['T2']),
       ev('Hunt the herds that follow the cold south.', **gold('T2'))],
      'Close view of small white eight-petalled mountain avens flowers on a carpet of low dark leaves on cold '
      'stony ground, behind them a thin wood of dying birches and a grey sky with snow beginning to fall. White '
      'petals, dark green, cold grey.')

story('T2', 1, 'during', 'RYE_IN_THE_COLD', 'Rye in the cold',
      'Abu Hureyra, Upper Euphrates, Syria; about 13,000 years ago',
      'w_Abu_Hureyra',
      'wild gardens of rye, einkorn and lentils; cultivation started at the beginning of the Younger Dryas; rye the '
      'first cereal systematically cultivated, about 13,000 years ago; cereals still of the wild variety; drier '
      'conditions made wild cereals scarce; disputed: Akkermans and Schwartz find the early rye "difficult to '
      'reconcile with the absence of cultivated cereals ... for thousands of years afterwards" (same page); most left after 1,300 years probably because of the YD; rescue '
      'excavation before Lake Assad of the Tabqa Dam flooded it',
      'The gatherers of the %s1_civ_adjective city of %s2_city find the wild grain failing in the cold.',
      'On a plateau above the Euphrates in Syria the hunter-gatherers of Abu Hureyra lived from wild stands of rye, '
      'einkorn and lentils. When the Younger Dryas brought cold and drought, the wild cereals grew scarce. Seeds '
      'from the site suggest that people then began to sow rye themselves, around 13,000 years ago, though the grain '
      'was still wild; others doubt it, since no cultivated cereals follow for thousands of years. After some 1,300 years most of them '
      'left, probably driven out by the long cold. The mound was dug in haste before a dam reservoir drowned it. The '
      'gatherers of %s2_city find their wild grain failing.',
      [ev('Sow the best seed by the river, and wait.', spec=(SCIENTIST, 1)),
       ev('Move on to where the wild stands still grow.', **gold('T2'))],
      'A sparse patch of tall wild rye on a dry pale plateau above a wide river valley under a cold grey sky, a '
      'woman pressing seeds into turned earth with a digging stick, a basket beside her. Straw yellow, grey sky, '
      'river blue.')

story('T2', 2, 'during', 'REINDEER_AUTUMN', 'The reindeer autumn',
      'Stellmoor, Ahrensburg tunnel valley near Hamburg; the Younger Dryas',
      'w_Ahrensburg_culture',
      'Ahrensburg culture 12,900-11,700 BP; tundra with dwarf white birch and rowan; Stellmoor seasonal camp mostly '
      'in October, bones of 650 reindeer; arrow shafts of pine for tanged flint arrowheads; reindeer with flint '
      'arrow tips: bows and arrows; whole reindeer with arrowheads in the chest, probably sacrifices; land now under '
      'the North and Baltic Seas',
      'The hunters of the %s1_civ_adjective city of %s2_city wait for the reindeer at the narrows.',
      'When the cold came back, the north German plain became tundra again, with dwarf birch and rowan, and the '
      'reindeer returned. The Ahrensburg hunters met the herds each autumn in a narrow valley north-east of Hamburg. '
      'At Stellmoor, a camp used mostly in October, lay the bones of some 650 reindeer and shafts of pine made for '
      'flint-tipped arrows, early proof of the bow. Some reindeer were found whole, arrowheads still in their chests, '
      'perhaps offerings. Their hunting land ran far out over what is now the floor of the North and Baltic Seas. The '
      'hunters of %s2_city wait at the narrows.',
      [ev('Take the herd at the narrows.', **gold('T2')),
       ev('Give the first reindeer back to the powers.', spec=(PRIEST, 1))],
      'A narrow tundra valley with a small lake in grey autumn light, a herd of reindeer streaming down the slope, '
      'hunters with bows crouched behind low birch scrub on the near side. Rust and grey tundra, dark water, '
      'brown reindeer.')

story('T2', 3, 'during', 'WHAT_BROUGHT_THE_COLD', 'What brought the cold back',
      'Causes of the Younger Dryas: ocean circulation, meltwater, the impact hypothesis, volcanoes',
      'w_Younger_Dryas, w_Younger_Dryas_impact_hypothesis, w_Abu_Hureyra',
      'consensus: severe AMOC weakening; cause of the weakening debated; historically most supported: influx of '
      'fresh water from Lake Agassiz; impact hypothesis formally introduced 2007 (PNAS); nanodiamonds, microspherules, '
      'platinum etc. claimed; widely rejected by most relevant experts for lack of clear evidence; volcanism has '
      'significant mainstream support',
      'The wise ones of the %s1_civ_adjective city of %s2_city argue about the cause of the cold.',
      'Why did a warming world fall back into the cold, around 12,900 years ago? Most climate scientists find the '
      'answer in the Atlantic: the current that carries warm water north weakened sharply, perhaps because fresh '
      'meltwater from the great ice-dammed lakes of North America poured into the ocean. In 2007 other researchers '
      'proposed that a comet struck or burst over North America, and pointed to tiny diamonds, glassy spheres and '
      'rare metals in the soil; most experts have rejected the idea for want of clear evidence. Others point to '
      'volcanoes. The wise ones of %s2_city argue about the cause.',
      [ev('Watch the sea and the ice, and count the years.', spec=(SCIENTIST, 1)),
       ev('Tell the cold as a tale of fire from the sky.', culture=CULT['T2'])],
      'An elder and two young people on a cold headland at dusk, one pointing out to a grey sea where icebergs '
      'float, another pointing up at a streak of light in the darkening sky, a small fire between them. Slate '
      'grey sea, pale ice, ember orange.')

# ------------------------------------------------------------------ T3 Dawn of the Holocene
story('T3', 0, 'during', 'FIFTY_YEARS_OF_SPRING', 'Fifty years of spring',
      'Greenland ice cores (GRIP, bedrock 1992); the end of the Younger Dryas about 11,700 years ago',
      'w_Greenland_ice_cores, w_Younger_Dryas',
      'GRIP 1989-1995, ESF-associated, drilled a 3029 m core to bedrock at Summit, 1992; record of more than 100,000 '
      'years; abrupt climate change in the last glacial; warm and cold periods alternated; YD ended about 11,700 '
      'years ago as rapidly as it began, dramatic warming over around 50 years, the start of the Holocene',
      'The people of the %s1_civ_adjective city of %s2_city feel the winters soften within a single lifetime.',
      'In 1992 a European team drilled through the Greenland ice sheet at its summit, 3,029 metres down to the '
      'bedrock. The ice, laid down snowfall upon snowfall, held a record of the last 100,000 years, and it showed '
      'that the climate of the ice age had not been steady but had swung between cold and warm, sometimes '
      'abruptly. The end of the Younger Dryas, about 11,700 years ago, came as fast as its start: a dramatic warming '
      'over around fifty years opened the Holocene, the warm age we still live in. The people of %s2_city feel the '
      'winters soften within a lifetime.',
      [ev('Range farther north into the new summers.', **gold('T3')),
       ev('Keep count of the warm years on a tally stick.', culture=CULT['T3']),
       ev('Ask the oldest what the winters were once like.', spec=(SCIENTIST, 1))],
      'A long cylinder of clear ice core lying on a dark table in a snow trench, faint layers visible inside it, '
      'blue light filtering down through the snow walls above. Ice blue, white, dark shadow.')

story('T3', 1, 'during', 'LAST_WALK_TO_ASIA', 'The last walk to Asia',
      'The Bering land bridge, drowned about 11,000 years ago',
      'w_Beringia',
      'land bridge up to 1,000 km wide, about 1.6 million km2; biological dispersal between Asia and North America; '
      'covered by the sea about 11,000 YBP; Hulten proposed Beringia in 1937, named after Vitus Bering; Holocene '
      'sea level rise reopened the strait; species left the refugium east and west',
      'The elders of the %s1_civ_adjective city of %s2_city send word across the narrowing shore while it can be walked.',
      'For thousands of years a plain up to a thousand kilometres wide joined Siberia and Alaska; Eric Hulten named it '
      'Beringia in 1937, after Vitus Bering. Plants, animals and people crossed it between Asia and America. As the '
      'ice sheets melted the sea climbed its slopes, and around 11,000 years ago the last of the land bridge went '
      'under, opening the strait that divides the continents today. At the start of the Holocene, plants and animals '
      'that had sheltered there spread out east and west. The elders of %s2_city send word across the shore while it '
      'can still be walked.',
      [ev('Trade across the shore one last time.', **gold('T3')),
       ev('Let the two shores keep one story.', culture=CULT['T3'])],
      'A low strip of tundra shore between two rising grey seas, waves washing over it, a small band of travellers '
      'with dogs and packs hurrying across towards distant hills, two figures waving from each end. Grey green '
      'sea, brown tundra, pale sky.')

story('T3', 2, 'during', 'WHERE_THE_GIANTS_WENT', 'Where the giants went',
      'The Late Quaternary extinctions; the overkill debate',
      'w_Quaternary_extinction_event',
      'driven by expanding modern humans, climatic change, or both; overkill; long-running controversy; most scholars '
      'support at least a contributory role of humans; Sahul from about 50,000 years ago, Americas about 13,000 years '
      'ago, coinciding with human arrival; proportion larger further from Africa; climate hypothesis: advance and '
      'retreat of ice sheets reducing favourable habitat (Sahul from 50,000 = within, not at the end of, the last glacial)',
      'The hunters of the %s1_civ_adjective city of %s2_city find the great beasts fewer every year.',
      'In the last ice age most of the world\'s largest land animals vanished: in Australia from about 50,000 '
      'years ago, after people had arrived, and in the Americas about 13,000 years ago, as the ice melted and '
      'hunters spread, though footprints show that people had been there thousands of years before. Scholars weigh '
      'the causes differently. Some blame hunting, the overkill; others the warming climate, which shrank the land '
      'the great beasts needed. The losses were heaviest far from Africa, where animals had met people last, and '
      'most scholars now give humans at least a share of the blame. The hunters of %s2_city '
      'find the great beasts fewer.',
      [ev('Hunt while the herds last.', **gold('T3')),
       ev('Spare the cows and calves; take only old bulls.', culture=CULT['T3'])],
      'A lone old woolly mammoth standing in thin spruce woodland at the edge of a shrinking grassland in evening '
      'light, far-off hunters on a ridge watching it, a snowy range behind. Russet fur, dark green spruce, '
      'amber evening.')

story('T3', 3, 'during', 'LAKE_IN_THE_TENERE', 'The lake in the Tenere',
      'Gobero, Tenere desert, Niger; Kiffian occupation about 7550-6250 BC',
      'w_Gobero',
      'freshwater Lake Gobero about 3 km across and 3 m deep; found 13 Oct 2000 by a team led by a paleontologist; '
      'Phase II 7700-6200 BCE wet climate, Kiffian fisher-gatherers 7550-6250 BCE; bone harpoons and hooks, dotted '
      'wavy-line pottery; middens with catfish, tilapia, hippos, crocodile; dry interruption 6200-5200 BCE; Tenerians '
      'from 5200 BCE with domesticated cattle (a different group: "second main occupation ... by a group known as the Tenerians")',
      'The people of the %s1_civ_adjective city of %s2_city camp beside a lake where the desert used to be.',
      'In 2000 a team led by a paleontologist found human graves on dunes in the Tenere desert of Niger. Gobero had '
      'been a freshwater lake about three kilometres across. From about 7550 BC, in a wet phase of the Sahara, '
      'fisher-hunters lived on its shore with bone harpoons and hooks and pottery pressed with wavy lines; catfish, '
      'tilapia, hippos and crocodiles lived in the water. Around 6200 BC the dry came back and the shore stood empty for '
      'a thousand years, until other people came with cattle. The people of %s2_city camp beside a lake where the desert used '
      'to be.',
      [ev('Fish the lake while the rains hold.', **gold('T3')),
       ev('Bury the dead on the dune above the water.', culture=CULT['T3'])],
      'A green lake in a ring of grassy dunes under a bright sky, reed boats and fishers with bone harpoons, a '
      'hippopotamus surfacing, a crocodile on the bank, a few round huts on the dune. Sky blue, green grass, '
      'golden sand.')

# ------------------------------------------------------------------ T4 The Great Drowning
story('T4', 0, 'during', 'WAVE_FROM_THE_NORTH', 'The wave from the north',
      'The Storegga slide, about 6200 BC; Scotland; Doggerland',
      'w_Storegga_Slide, w_Doggerland',
      'around 6200 BCE three underwater landslides at the Norwegian shelf edge (Storegga, Great Edge), about 290 km '
      'of shelf, 3,500 cubic km of debris; tsunami deposits in Montrose Basin and Firth of Forth up to 29 km inland; '
      '2021 study: about 600 km of Scotland\'s coastline affected; Doggerland hypothesised inundated; 2014 study: only '
      'low-lying islands remained, area abandoned about the same time; Storegga impact on Doggerland "controversial" (w_Doggerland)',
      'The watchers of the %s1_civ_adjective city of %s2_city see the sea draw back from the shore.',
      'Around 6200 BC the edge of the Norwegian shelf gave way. At Storegga, the Great Edge, some 3,500 cubic '
      'kilometres of sediment slid into the deep, and the slides raised tsunamis across the North Atlantic. In '
      'Scotland the waves laid sea sand up to 29 kilometres inland in the Montrose Basin and the Firth of Forth, and '
      'some 600 kilometres of coast were struck. What they did to Doggerland, the low country then left between '
      'Britain and the continent, is argued: perhaps the wave swept over its last low islands; at least they were '
      'abandoned at about that time. The watchers of %s2_city see the sea draw back.',
      [ev('Run for the hills, and rebuild the camps up high.', spec=(ENGINEER, 1)),
       ev('Salvage what the wave leaves on the shore.', **gold('T4'))],
      'A grey northern sea drawn far back from a wide muddy shore, stranded fish and boats on the mud, a huge dark '
      'wave rising on the horizon, small figures running up a green hillside. Slate grey, mud brown, green.')

story('T4', 1, 'during', 'THE_PLAIN_BECOMES_A_STRAIT', 'The plain that became a strait',
      'The Bassian Plain and Bass Strait; about 8,000 years ago',
      'w_Bass_Strait',
      'Aboriginal Tasmanians arrived about 40,000 years ago across the Bassian Plain, a broad land bridge from '
      'southern Victoria; sea level rise flooded it to form Bass Strait about 8,000 years ago, leaving them isolated '
      'from the mainland; people lived on Flinders Island until about 4,000 years ago',
      'The people of the %s1_civ_adjective city of %s2_city watch the sea close the road behind them.',
      'About 40,000 years ago, in the last glacial period, people walked into Tasmania across the Bassian Plain, a '
      'broad land bridge from the coast of what is now Victoria. When the ice sheets melted the sea flooded the '
      'plain, and around 8,000 years ago it became Bass Strait. The people of Tasmania were left on their island, '
      'cut off from the mainland, and lived on there in their own way for thousands of years. On Flinders Island, in '
      'the strait, people stayed until about 4,000 years ago. The people of %s2_city watch the sea close the road '
      'behind them.',
      [ev('Stay on the island, and keep the old ways.', culture=CULT['T4']),
       ev('Cross back while the shallows still allow it.', **gold('T4'))],
      'A chain of low green hills becoming islands in a rising grey-blue sea, a narrow strip of shallow water '
      'between them, a family wading across with bundles towards the larger island, gulls overhead. Grey blue, '
      'green, white surf.')

story('T4', 2, 'during', 'BLACK_SEA_QUESTION', 'The Black Sea question',
      'The Black Sea deluge hypothesis (1997; revised 2003)',
      'w_Black_Sea_deluge_hypothesis',
      'Bosporus 110 m and Dardanelles 103 m deep, above LGM ocean level about 125 m lower; hypothesis first '
      'published 1997 by a team of marine geologists; catastrophic inflow about 7,600 years ago (c. 5600 BCE), '
      'revised in 2003 to 8,800 years ago; suggested basis of the Noah flood myth; controversial, others argue for '
      'gradual inundation; three flood scenarios proposed since 1997',
      'The fishers of the %s1_civ_adjective city of %s2_city taste salt where the great lake was sweet.',
      'At the glacial maximum the ocean stood some 125 metres lower than now, below the sills of the Bosporus and the '
      'Dardanelles, and the Black Sea was a lake. In 1997 a team of marine geologists proposed that the rising '
      'Mediterranean at last spilled over the Bosporus and filled the lake in a catastrophic rush, dated first to '
      'about 5600 BC and later to around 6800 BC, and suggested that the deluge might lie behind tales of a great '
      'flood. Other scientists argue for a slow, gradual rise. The question is still open. The fishers of %s2_city '
      'taste salt where the lake was sweet.',
      [ev('Learn to fish the salt water.', **gold('T4')),
       ev('Tell the children of the lake that was.', culture=CULT['T4'])],
      'A narrow rocky gorge seen from above with sea water pouring through it in a long white cascade into a calm '
      'dark lake below, a fishing camp of reed huts on the lake shore, people looking up. Foam white, dark '
      'blue-green water, brown rock.')

story('T4', 3, 'during', 'LAKE_AS_LARGE_AS_A_SEA', 'The lake as large as a sea',
      'Lake Agassiz; its final drainage about 8,200 years ago and the 8.2-kiloyear event',
      'w_Lake_Agassiz, w_8.2-kiloyear_event',
      'largest extent perhaps 440,000 km2, larger than any lake today incl. the Caspian, about the area of the Black '
      'Sea; outlets south (Warren / Mississippi), east (Superior), north-west (Mackenzie); last major shift about '
      '8,200 years ago, Hudson Bay ice melted and the lake drained nearly completely; 8.2 event probably caused by '
      'Agassiz / Ojibway drainage into the North Atlantic, affecting the thermohaline circulation; in Greenland '
      'cooling 3.3 C in less than 20 years, duration about 150 years',
      'The people of the %s1_civ_adjective city of %s2_city find their great lake falling fast.',
      'Melting ice once held a lake over central North America larger than any lake on Earth today: Lake Agassiz, at '
      'its greatest perhaps 440,000 square kilometres, the size of the Black Sea. As the ice retreated the lake found '
      'new outlets, south to the Mississippi, east to the Great Lakes, north-west to the Arctic. Around 8,200 years '
      'ago the last ice over Hudson Bay gave way and the lake drained almost completely into the ocean. The fresh '
      'water probably slowed the warm Atlantic current: within twenty years Greenland cooled by more than three '
      'degrees, for about a century and a half. The people of %s2_city find their lake falling fast.',
      [ev('Hunt birds and fish on the new mud flats.', **gold('T4')),
       ev('Dig a well where the shore used to be.', spec=(ENGINEER, 1))],
      'An enormous lake shore at low water, wide grey mud flats with flocks of birds, the old beach ridges high '
      'above, a band of people walking out over the mud with spears and baskets, a far-off rim of white ice. '
      'Grey, silver water, white ice.')

# ------------------------------------------------------------------ T5 The Climatic Optimum
story('T5', 0, 'during', 'LARGEST_LAKE_ON_EARTH', 'The lake without a far shore',
      'Lake Megachad in the African Humid Period (about 14,500 to roughly 5,500 years ago)',
      'w_African_humid_period, w_Lake_Mega-Chad',
      'AHP began about 14,600-14,500 years ago, ended in steps, some evidence 5,500 years ago; Lake Chad at least ten '
      'times its present size, Lake Megachad, "then the largest lake on Earth" (w_African_humid_period; NOT used: '
      'the same page gives 330,000 km2, w_Lake_Mega-Chad about 400,000 km2, the Caspian has 371,000 km2), 1,000 by 600 km, covering the Bodele '
      'Depression; depth more than 180 m, flowed into the Benue to the Niger and the Atlantic; simulating the Green '
      'Sahara is a problem for Earth system models',
      'The fishers of the %s1_civ_adjective city of %s2_city sail a lake that reaches the horizon.',
      'In the African Humid Period, from about 14,500 years ago until roughly 5,500, the monsoon rains reached deep '
      'into the Sahara. Lake Chad grew to at least ten times its present size: Lake Megachad, some 1,000 by 600 '
      'kilometres and more than 180 metres deep at its deepest, one of the largest lakes on Earth, overflowing south to '
      'the Benue, the Niger and the Atlantic. Its dry bed, the Bodele Depression, is today the largest single source of dust on Earth. Climate models '
      'still struggle to make the Sahara as green as the evidence says it was. The fishers of %s2_city sail a lake '
      'without a far shore.',
      [ev('Fish and trade along the endless shore.', **gold('T5')),
       ev('Map the lake through wet years and dry.', spec=(SCIENTIST, 1))],
      'A vast calm lake stretching to the horizon under tall monsoon clouds, green grassland and acacias on the '
      'shore, reed canoes with fishers, a herd of giraffes drinking. Deep blue, bright green, white clouds.')

story('T5', 1, 'during', 'WELL_THAT_TURNED_SALT', 'The well that turned salt',
      'Atlit Yam off the Carmel coast, Israel; about 8,100-7,900 years ago',
      'w_Atlit_Yam',
      'submerged PPNC site 300-400 m off Atlit; 8-12 m deep; radiocarbon 8100-7900 BP; earliest evidence of '
      'pastoralism, agriculture and fishing together on the Levantine coast; stone semicircle of seven 600 kg '
      'megaliths; dry-stone well 1.5 m wide, 5.5 m deep; upper layers a refuse pit after rising sea level salinised '
      'the water; completely submerged by about 7000 BP; spotted 1984 by a marine archaeologist surveying for wrecks',
      'The well-diggers of the %s1_civ_adjective city of %s2_city taste salt in the drinking water.',
      'Off the Carmel coast of Israel, eight to twelve metres under the sea, lie the houses, the ring of standing '
      'stones and the well of Atlit Yam, a village of farmers, herders and fishers from about 8,000 years ago. The '
      'sea was still rising after the ice age, and by about 7,000 years ago it had covered the village. Its '
      'stone-lined well tells the end: as salt water seeped in, the villagers stopped drawing from it and filled it '
      'with rubbish. An underwater archaeologist found the site in 1984 while looking for shipwrecks. The '
      'well-diggers of %s2_city taste salt in the water.',
      [ev('Dig a new well farther inland.', spec=(ENGINEER, 1)),
       ev('Sell salt fish, and buy fresh water.', **gold('T5'))],
      'A round stone-lined well in a small coastal village of stone houses, sea water lapping close behind, a '
      'villager tipping a basket of rubbish into the well while another looks out at the advancing sea, a ring of '
      'tall standing stones on the shore. Stone beige, turquoise sea, white foam.')

story('T5', 2, 'during', 'THE_LOBSTERS_FLINTS', "The lobster's flints",
      'Bouldnor Cliff in the Solent, Isle of Wight; about 8,000 years ago',
      'w_Bouldnor_Cliff',
      'Mesolithic site in about 11 m of water off Bouldnor; found by divers in 1999 when a lobster was seen '
      'discarding worked flints from its burrow; settlement about 8,000 years ago when the Solent was a river valley; '
      'between 8000 and 4000 BC a sheltered wooded river basin; rising water deposited silt that preserved it; burnt '
      'flints, mounds of worked timber, pits; organic material that does not survive on land; split oak, perhaps boats',
      'The fishers of the %s1_civ_adjective city of %s2_city bring up worked stone in their nets.',
      'In 1999 divers eleven metres down in the Solent, off the Isle of Wight, watched a lobster throw worked flints '
      'out of its burrow. It had dug through the sea mud into an old land surface: Bouldnor Cliff, where people lived '
      'about 8,000 years ago, when the Solent was a wooded river valley. As the sea rose it flooded the valley and laid '
      'silt over the camp, and the silt kept what rarely survives on dry land: mounds of worked timber, burnt flint, '
      'charcoal and split oak that may have been for boats. The fishers of %s2_city bring up worked stone in their '
      'nets.',
      [ev('Fish the drowned valley.', **gold('T5')),
       ev('Keep the stones of the old camp as a memory.', culture=CULT['T5'])],
      'Underwater scene in green filtered light: a lobster at the mouth of its burrow in a muddy slope, flint '
      'tools scattered in front of it, dark old timbers sticking out of the mud above. Sea green, brown mud, '
      'grey flint.')

story('T5', 3, 'after', 'THE_LAST_MAMMOTHS', 'The last mammoths',
      'Wrangel Island; mammoths until about 4,000 years ago',
      'w_Wrangel_Island, w_Woolly_mammoth',
      'mainland mammoths gone about 10,000 years ago; about 500-1,000 (300-1,000) isolated on Wrangel, survived '
      'another 6,000 years, until about 2000 BC, after the Great Pyramid; isolated for 5,000 years by rising '
      'post-ice-age sea level; inbreeding, loss of diversity; genes for olfactory receptors and urinary proteins '
      'became nonfunctional; not true dwarfs',
      'Travellers tell the %s1_civ_adjective city of %s2_city of great hairy beasts on an island in the far north.',
      'When the rising sea cut Wrangel Island off from Siberia, a herd of woolly mammoths was left on it. On the '
      'mainland the mammoths died out around 10,000 years ago; on the island a few hundred to a thousand of them '
      'lived on for six thousand years more, until about 4,000 years ago, when the Great Pyramid of Giza had already '
      'stood for centuries. Their DNA shows the cost of a small herd: diversity was lost, and genes such as some for '
      'the sense of smell had stopped working. Travellers tell %s2_city of great hairy beasts on an island far north.',
      [ev('Leave the island beasts in peace.', culture=CULT['T5']),
       ev('Send hunters across the ice for ivory.', **gold('T5'))],
      'A small herd of woolly mammoths walking along a grey Arctic beach below low snowy hills, drift ice on a dark '
      'sea, a pale midnight sun. Russet brown fur, grey, white, pale gold.')


# ====================================================================================== WONDERS
WONDERS = []


def wonder(key, cls, name, tech, gate, reason, pedia, strategy, help_, icon, splash, src, adv, flav, **fx):
    WONDERS.append(dict(key=key, cls=cls, name=name, tech=tech, gate=gate, reason=reason, pedia=pedia,
                        strategy=strategy, help=help_, icon=icon, splash=splash, src=src, adv=adv, flav=flav, fx=fx))


ICE_HELP = 'Requires an Ice Age world: a game whose map began at the last glacial maximum (a World age option of the C2C_Sol map).'

wonder('HZ_OHALO_II', 'WW', 'Ohalo II', 'TECH_GATHERING', ICE,
       'Gathering: its people gathered over a hundred kinds of wild seeds and fruits and left some of the oldest evidence of '
       'small-scale cultivation',
       'On the south-west shore of the Sea of Galilee lie the remains of Ohalo II, a camp of hunter-gatherers from the '
       'Last Glacial Maximum, about 23,000 years ago. Six huts of branches and brushwood stood there, with hearths '
       'outside. Remains of hundreds of species of birds, fish, fruits and grains show how widely its people gathered, '
       'and its excavators read the weeds among its wild grain as among the earliest evidence of small-scale plant '
       'cultivation, some 11,000 years before '
       'farming began. After a few generations the camp burned, and the rising lake sealed it under silt and water. '
       'It came to light in 1989, when a long drought lowered the lake by nine metres.',
       'Food from every lake shore plot of the city, and health: the oldest camp of gatherers by a glacial-age lake.',
       ICE_HELP,
       'Six small oval brushwood huts on a lake shore at dawn, smoke from hearths, one bold hut silhouette in front of '
       'the water.',
       'A calm blue lake below dry hills at dawn, six small oval huts of branches and brushwood on the shore, people '
       'grinding seeds on a flat stone, bundles of wild barley, fish drying on racks, smoke rising from hearths '
       'outside the huts.',
       'w_Ohalo_II', 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 8)],
       tyc=[(['TERRAIN_LAKE_SHORE'], (1, 0, 0))], ints=[('iHealth', 1)])

wonder('HZ_XIANREN_CAVE', 'WW', 'Xianren Cave', 'TECH_COOKING', ICE,
       'Cooking: the oldest known pottery, scorched from use over the fire, made by foragers at the end of the glacial '
       'maximum',
       'In Xianren Cave, a limestone cave in Wannian County in the Jiangxi province of southern China, archaeologists '
       'found sherds of pottery that radiocarbon dates from the surrounding layers place between 20,000 and 19,000 '
       'years ago, at the end of the glacial maximum. Announced in 2012, they are the earliest pottery yet known '
       'anywhere. Many sherds bear scorch marks, so the pots were probably used for cooking. They were made not by '
       'farmers but by mobile foragers who hunted and gathered, thousands of years before agriculture; the site '
       'later also gave evidence of early rice. Pottery, it seems, came before farming, not after it.',
       'Food, health, culture and Great Engineer points: the first cooking pots of the ice age.',
       ICE_HELP,
       'A round-bottomed clay pot with scorch marks standing in a small fire, one bold shape.',
       'Inside the wide mouth of a limestone cave in green karst hills, a group of foragers in hides around a fire, '
       'a round-bottomed clay pot sitting in the embers with steam rising, broken sherds on the floor, a rocky '
       'landscape beyond under a cold grey sky.',
       'w_Xianrendong_Cave', 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 6), ('FLAVOR_CULTURE', 3)],
       yields=(2, 0, 0), ints=[('iHealth', 2)], commerce=(0, 0, 3), gp=('UNIT_GREAT_ENGINEER', 2))

wonder('HZ_CHAUVET_CAVE', 'WW', 'Chauvet Cave', 'TECH_NATURAL_PIGMENTS', ICE,
       'Natural Pigments: charcoal and ochre paintings among the oldest and best-preserved in the world',
       'Above the old bed of the Ardeche in southern France, the Chauvet-Pont d\'Arc Cave holds some of the '
       'best-preserved figurative paintings in the world. Radiocarbon dates show two periods of use, 37,000 to 33,500 '
       'and 31,000 to 28,000 years ago, most black drawings belonging to the first. Unlike later caves, its walls are '
       'full of predators: cave lions, leopards, bears and cave hyenas, and two woolly rhinoceroses butting horns. '
       'Cave bears left their paw prints and the hollows where they slept. Rockfalls closed the entrance, and no '
       'human or large animal went in again until the cave was found in December 1994.',
       'Culture, happiness and Great Artist points: the painted cave of the ice age beasts.',
       ICE_HELP,
       'Two black-drawn cave lion heads on a pale rock wall, one bold silhouette.',
       'A torch-lit limestone cave wall covered with black charcoal drawings of cave lions, woolly rhinoceroses '
       'butting horns and horses, red ochre marks, paw prints of a cave bear in the clay floor below, the light of a '
       'single torch.',
       'w_Chauvet_Cave', 'ADVISOR_CULTURE', [('FLAVOR_CULTURE', 9)],
       commerce=(0, 0, 5), ints=[('iHappiness', 2)], gp=('UNIT_ARTIST', 3))

wonder('HZ_MEZHYRICH', 'WW', 'Mammoth-Bone Huts of Mezhyrich', 'TECH_BONE_WORKING', ICE,
       'Bone Working: houses built of mammoth bones by the hunters of the late ice-age plain',
       'In 1965 a farmer in Mezhyrich, in central Ukraine near the meeting of the Rosava and the Ros, dug up the jaw of '
       'a mammoth while enlarging his cellar. Excavation revealed four huts built of mammoth bones, about 15,000 years '
       'old, raised by hunters of the late ice age. Around them lay a bone engraved with what may be a map of the '
       'land around the settlement, a mammoth skull painted with red ochre dots and lines that may have been a drum, '
       'and ornaments of amber and fossil shells. Other dwellings of mammoth bone are known from the Ukrainian plain, '
       'at Mezin, Gontsy and Dobranichevka.',
       'Food and production from tundra and production from permafrost in the city, with health and happiness: life '
       'on the cold plains of the mammoth.',
       ICE_HELP,
       'A dome hut built of mammoth tusks and bones, one bold silhouette.',
       'A dome-shaped hut built of stacked mammoth jaws, long bones and curved tusks arching over the doorway, on a '
       'cold grassy river plain in winter light, smoke from the roof, a painted mammoth skull by the entrance, people '
       'in furs carrying bones.',
       'w_Mezhyrich', 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 5), ('FLAVOR_PRODUCTION', 5)],
       tyc=[(['TERRAIN_TUNDRA'], (1, 1, 0)), (['TERRAIN_PERMAFROST'], (0, 1, 0))],
       ints=[('iHealth', 1), ('iHappiness', 1)])

wonder('HZ_SUNGIR', 'WW', 'Sungir Burials', 'TECH_BEAD_MAKING', ICE,
       'Bead Making: more than 13,000 ivory beads, some 10,000 hours of work, in three graves',
       'Sungir, on the Klyazma river near Vladimir about 200 kilometres east of Moscow, is one of the earliest records '
       'of modern humans in Eurasia, dated to between about 32,000 and 28,500 BC, probably in a warm spell of the ice '
       'age. Its graves are among the most spectacular of their time. A man, and in a second grave two children laid '
       'head to head, were buried with spears and red ochre, adorned with more than 13,000 ivory beads, '
       'which would have taken some 10,000 hours to make. Whether the children were a sacrifice, as some suggest, '
       'remains unknown.',
       'Culture, happiness, gold, a trade route and Great Prophet points: the wealth of the ice-age dead.',
       ICE_HELP,
       'Strands of small white ivory beads coiled in a circle, one bold shape.',
       'A burial by firelight on a cold river bank: two children laid head to head in a grave sprinkled with red '
       'ochre, their clothing covered in rows of thousands of small white ivory beads, long ivory spears beside '
       'them, mourners in furs standing around.',
       'w_Sungir', 'ADVISOR_RELIGION', [('FLAVOR_CULTURE', 6), ('FLAVOR_RELIGION', 4)],
       commerce=(3, 0, 5), ints=[('iHappiness', 3), ('iTradeRoutes', 1)], gp=('UNIT_PROPHET', 3))

wonder('HZ_SHIGIR_IDOL', 'WW', 'Shigir Idol', 'TECH_WOODWORKING', ICE,
       'Woodworking: the oldest known wooden sculpture, carved from a larch trunk with stone tools',
       'On 24 January 1890 a carved wooden figure was found four metres down in the peat bog of Shigir, on the eastern '
       'slope of the Middle Urals, where gold workings had turned up ancient objects. Pieced together it stands 2.8 '
       'metres high, and drawings of lost fragments suggest that it was once 5.3 metres tall. Carved from larch with '
       'stone tools and covered with faces and markings, it is the oldest known wooden sculpture: the wood is about '
       '12,000 years old and the carving about 11,500, from the first centuries of the Holocene, twice the age of the '
       'Great Pyramid. The acid, airless peat preserved it.',
       'Culture, happiness, production and Great Artist points, and production from taiga: the forest spirits of the '
       'first warm age.',
       ICE_HELP,
       'A tall narrow carved wooden post with a face at the top, one bold silhouette.',
       'A tall carved larch post covered with faces and zigzag lines standing at the edge of a young larch forest by a '
       'peat bog, early morning mist, hunters in hides laying offerings at its foot.',
       'w_Shigir_Idol', 'ADVISOR_CULTURE', [('FLAVOR_CULTURE', 6), ('FLAVOR_PRODUCTION', 4)],
       tyc=[(['TERRAIN_TAIGA'], (0, 1, 0))], yields=(0, 3, 0), commerce=(0, 0, 5), ints=[('iHappiness', 2)],
       gp=('UNIT_ARTIST', 3))

wonder('HZ_CAVE_OF_SWIMMERS', 'WW', 'Cave of Swimmers', 'TECH_PICTOGRAPHS', ICE,
       'Pictographs: rock paintings of swimmers, giraffes and hippopotamuses from the green Sahara',
       'In a rock shelter of the Gilf Kebir plateau, in the desert of south-western Egypt, painted figures float with '
       'bent limbs as if swimming. The explorer Laszlo Almasy found them in October 1933 and argued that they showed '
       'real swimmers, painted when the Sahara was wetter; his editor added footnotes to disown the idea. The '
       'paintings are several thousand years old, from the African Humid Period, when the '
       'giraffes and hippopotamuses also painted there lived in a green Sahara. Whether the figures swim at all is '
       'argued: some scholars read them as souls of the dead.',
       'Food from desert and scrub in the city, with culture, happiness, health and Great Artist points: the green '
       'Sahara remembered.',
       ICE_HELP,
       'A small red-painted human figure with bent limbs as if swimming, one bold silhouette.',
       'The underside of a sandstone rock shelter painted with small red human figures floating with bent limbs as if '
       'swimming, a giraffe and a hippopotamus among them; beyond the shelter a green Sahara with a lake and grass '
       'where the desert lies today.',
       'w_Cave_of_Swimmers', 'ADVISOR_CULTURE', [('FLAVOR_CULTURE', 7), ('FLAVOR_GROWTH', 3)],
       tyc=[(['TERRAIN_DESERT'], (1, 0, 0)), (['TERRAIN_SCRUB'], (1, 0, 0))], commerce=(0, 0, 5),
       ints=[('iHappiness', 2), ('iHealth', 2)], gp=('UNIT_ARTIST', 3))

wonder('HZ_STAR_CARR', 'WW', 'Star Carr', 'TECH_HZ_RITUAL_MASKS', ICE,
       'Ritual Masks: 21 red deer skull-caps with antlers, worked to be worn',
       'Star Carr, near Scarborough in North Yorkshire, was a camp on the shore of Lake Flixton, used between about '
       '9300 and 8500 BC. The ice age had ended, but the sea had not yet risen enough to part Britain from the '
       'continent. Waterlogged peat kept what usually rots: Britain\'s oldest known house, a timber platform called '
       'the earliest carpentry in Europe, nearly 200 barbed points of red deer antler, and 21 red deer skull-caps '
       'with the antlers still attached, pierced with two holes and smoothed inside. Whether these frontlets were '
       'hunting disguises or ritual headdresses is still argued.',
       'Food, production, health, culture, happiness, gold and Great Hunter points: the lake camp of the first '
       'warm age.',
       ICE_HELP,
       'A red deer skull-cap with antlers, worn as a headdress, one bold silhouette.',
       'A lakeside camp among reeds and birch in early summer, a timber platform reaching into the water, a figure '
       'wearing a red deer skull-cap with antlers standing at its end, hunters with barbed antler spears in dugout '
       'boats.',
       'w_Star_Carr', 'ADVISOR_RELIGION', [('FLAVOR_CULTURE', 5), ('FLAVOR_GROWTH', 4)],
       yields=(3, 2, 0), commerce=(1, 0, 6), ints=[('iHappiness', 3), ('iHealth', 2)], gp=('UNIT_GREAT_HUNTER', 4))

wonder('HZ_YANA_SITE', 'NW', 'Yana Rhinoceros Horn Site', 'TECH_SEWING', ICE,
       'Sewing: bone needles from the oldest known camp north of the Arctic Circle; life there needed sewn clothing',
       'On a terrace of the lower Yana river in north-eastern Siberia, north of the Arctic Circle, thaw and erosion '
       'exposed a camp about 32,000 years old, discovered in 2001: the earliest evidence of people living north of '
       'the Arctic Circle, more than twice the age of any settlement known there before. Its people lived through '
       'extreme cold and hunted many animals, among them the mammoth. They left spear foreshafts of woolly '
       'rhinoceros horn and mammoth ivory, bone and ivory points, ornaments and bone needles. Teeth from the site '
       'belong to a people geneticists call the Ancient North Siberians.',
       'Food from permafrost in the city, health and happiness: the art of living in the Arctic cold.',
       ICE_HELP,
       'A bone needle with an eye beside a curved horn foreshaft, one bold shape.',
       'A hunters\' camp on a river terrace in the Arctic twilight, low hide tents half buried in snow, a woman '
       'sewing fur clothing with a bone needle by a fire, spears with foreshafts of rhinoceros horn leaning on a '
       'mammoth tusk, frozen river beyond.',
       'w_Yana_Rhinoceros_Horn_Site', 'ADVISOR_GROWTH', [('FLAVOR_GROWTH', 6)],
       tyc=[(['TERRAIN_PERMAFROST'], (1, 0, 0))], ints=[('iHealth', 2), ('iHappiness', 1)])

wonder('HZ_CANTRER_GWAELOD', 'NW', "Cantre'r Gwaelod", 'TECH_ORAL_TRADITION', DROWNED,
       'Oral Tradition: the legend of a drowned land, told and retold for centuries',
       'Cantre\'r Gwaelod, the Lowland Hundred, is the sunken land of Welsh legend beneath Cardigan Bay. In the '
       'oldest version, a poem in the thirteenth-century Black Book of Carmarthen, the Plain of Gwyddno drowned when a '
       'well-maiden, Mererid, let her well overflow; later tellings blame Seithenyn, a drunken prince who left the '
       'sea gates open. Its church bells are said to ring beneath the waves. At low tide the stumps of a drowned '
       'forest of oak, pine, birch, willow and hazel show on the sands near Borth, drowned thousands '
       'of years ago as the sea rose. Whether the legend remembers a real loss is unknown; the stumps may have inspired '
       'it.',
       'Culture, happiness and gold: the memory of the land the sea took back.',
       'Requires Drowned land: your civilization has lost part of its own shelf land to the returning sea (an Ice '
       'Age world only).',
       'A church bell under green water, one bold silhouette.',
       'A wide beach at low tide in grey evening light, dark stumps of an ancient drowned forest standing in the wet '
       'sand, a long stony ridge running out into the sea, and under the clear shallow water the faint shape of a '
       'sunken bell.',
       "w_Cantrer_Gwaelod, w_Borth", 'ADVISOR_CULTURE', [('FLAVOR_CULTURE', 6), ('FLAVOR_GOLD', 2)],
       commerce=(1, 0, 2), ints=[('iHappiness', 1)])


# ====================================================================================== XML
def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals, ind=3):
    out = ['\t' * ind + '<%s>' % tag]
    for v in trim(vals):
        out.append(tagline(ind + 1, child, v))
    out.append('\t' * ind + '</%s>' % tag)
    return out


ORDER = WR.schema_order()
SCHEMA_ALIAS = {'TerrainYieldChanges': 'TerrainYieldChange'}     # as KB (gen_kb.py sort_schema)


def sort_schema(key, S):
    tags = [s[0] for s in S]
    missing = [g for g in tags if SCHEMA_ALIAS.get(g, g) not in ORDER]
    assert not missing, (key, missing)
    assert len(tags) == len(set(tags)), (key, tags)
    S.sort(key=lambda s: ORDER.index(SCHEMA_ALIAS.get(s[0], s[0])))
    return S


def btype(w):
    return 'BUILDING_' + w['key']


def building_xml(w):
    t = btype(w)
    x, era, cc, src = resolve(w['tech'])
    w['_x'], w['_era'], w['_cc'], w['_src'] = x, era, cc, src
    ww = w['cls'] == 'WW'
    w['cost'] = RULES[cc]['WW' if ww else 'NW']
    fx = w['fx']
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    def blist(tag, child, vals):
        S.append((tag, ['\t\t\t<%s>' % tag] + [tagline(4, child, v) for v in vals] + ['\t\t\t</%s>' % tag]))

    if ww:
        one('iMaxGlobalInstances', 1)
    else:
        one('iMaxPlayerInstances', 1)
    blist('MapCategoryTypes', 'MapCategoryType', EARTH)
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Help', 'TXT_KEY_' + t + '_HELP')
    one('Advisor', w['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('MovieDefineTag', 'ART_DEF_MOVIE_' + w['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', w['tech'])
    # DROWNED_LAND exists only in an Ice Age game, but the Ice Age marker is named as well (validate_r13 R13-ICE:
    # every FD buildable names it; the two markers are an AND list, both always present together)
    blist('PrereqInCityBuildings', 'BuildingType', [ICE] if w['gate'] == ICE else [ICE, w['gate']])
    one('iCost', w['cost'])
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), (2, 0, 1, 2) if ww else (1, 0, 0, 1)):
        one(nm, v)
    one('iHurryCostModifier', 100)
    for nm, v in fx.get('ints', []):
        one(nm, v)
    if fx.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', fx['yields'])))
    if fx.get('tyc'):
        L = ['\t\t\t<TerrainYieldChanges>']
        for terrains, ys in fx['tyc']:
            for tr in terrains:
                L += ['\t\t\t\t<TerrainYieldChange>', tagline(5, 'TerrainType', tr)]
                L += vec('YieldChanges', 'iYield', ys, 5)
                L += ['\t\t\t\t</TerrainYieldChange>']
        S.append(('TerrainYieldChanges', L + ['\t\t\t</TerrainYieldChanges>']))
    if fx.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', fx['commerce'])))
        if ww and fx['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if fx.get('gp'):
        one('GreatPeopleUnitType', fx['gp'][0])
        one('iGreatPeopleRateChange', fx['gp'][1])
    one('iAsset', 10 if ww else 6)
    L = ['\t\t\t<Flavors>']
    for f, n in w['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    if ww:
        one('iConquestProb', 100)
        one('bNukeImmune', 1)
    else:
        one('bNeverCapture', 1)
    sort_schema(w['key'], S)
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(w, lines):
    el = ET.fromstring('\n'.join(lines))
    k = WR.kids(el)
    e = WR.era_index(w['_era'])
    v, parts = WR.value(k, e)
    tgt = TARGETS.get(w['_era'], 0.0)
    per = 1000.0 * v / w['cost']
    return v, tgt, per, parts


def describe_fx(w):
    fx = w['fx']
    out = []
    y = fx.get('yields')
    if y:
        out += ['%s %d' % (n, v) for n, v in zip(('food', 'production', 'commerce'), y) if v]
    for terrains, ys in fx.get('tyc', []):
        out.append('%s +%s' % ('/'.join(t.replace('TERRAIN_', '').lower() for t in terrains),
                               ' '.join('%d %s' % (v, n) for n, v in zip(('food', 'prod', 'comm'), ys) if v)))
    c = fx.get('commerce')
    if c:
        out += ['%s %d' % (n, v) for n, v in zip(('gold', 'research', 'culture', 'espionage'), c) if v]
    for nm, v in fx.get('ints', []):
        out.append('%s %d' % (nm, v))
    if fx.get('gp'):
        out.append('%s %d' % (fx['gp'][0].replace('UNIT_', '').lower(), fx['gp'][1]))
    return ', '.join(out)


# ---------------------------------------------------------------- stories
def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_%s_%s' % (BATCH, s['state'], s['name'])


def etype(s, i):
    return 'EVENT_HZ_%s_%s_%s_%d' % (BATCH, s['state'], s['name'], i)


def k_news(s):
    return 'TXT_KEY_' + ttype(s)


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_%s_%s_1' % (BATCH, s['state'], s['name'])


def k_desc(s, i):
    return 'TXT_KEY_' + etype(s, i)


def art_id(s):
    return 'hz_fd_%s' % s['name'].lower()


def emit_trigger(s):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a(tagline(3, 'Type', ttype(s)))
    a('\t\t\t<WorldNewsTexts>')
    a(tagline(4, 'Text', k_news(s)))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a(tagline(5, 'Text', k_text(s)))
    a(tagline(5, 'Era', 'NONE'))
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a(tagline(3, 'EventArt', 'Art/Event_Images/Horizons/%s.dds' % art_id(s)))
    a(tagline(3, 'iPercentGamesActive', 100))
    a(tagline(3, 'iWeight', -1))
    a(tagline(3, 'iMinPopulation', MIN_POP[s['state']]))
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a(tagline(4, 'Event', etype(s, i)))
    a('\t\t\t</Events>')
    a('\t\t\t<ObsoleteTechs>')
    a(tagline(4, 'ObsoleteTech', OBSOLETE))
    a('\t\t\t</ObsoleteTechs>')
    a(tagline(3, 'bPickCity', 1))
    a(tagline(3, 'bShowPlot', 0))
    a(tagline(3, 'PythonCanDo', HOOK))
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(s, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a(tagline(3, 'Type', etype(s, i)))
    a(tagline(3, 'Description', k_desc(s, i)))
    a(tagline(3, 'bPickCity', 1))
    if e.get('gold'):
        a(tagline(3, 'iGold', e['gold']))
    if e.get('rgold'):
        a(tagline(3, 'iRandomGold', e['rgold']))
    if e.get('gold') or e.get('rgold'):
        a(tagline(3, 'bGameSpeedScale', 1))
    if e.get('culture'):
        a(tagline(3, 'iCulture', e['culture']))
    if e.get('spec'):
        sp, n = e['spec']
        a('\t\t\t<FreeSpecialistCounts>')
        a('\t\t\t\t<FreeSpecialistCount>')
        a(tagline(5, 'SpecialistType', sp))
        a(tagline(5, 'iFreeSpecialistCount', n))
        a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    a(tagline(3, 'Button', BUTTON))
    a(tagline(3, 'iAIValue', 1))
    a('\t\t</EventInfo>')
    return L


def describe_ev(e):
    parts = []
    if e.get('gold'):
        parts.append('gold %d-%d' % (e['gold'], e['gold'] + (e.get('rgold') or 0)))
    if e.get('culture'):
        parts.append('%d culture' % e['culture'])
    if e.get('spec'):
        parts.append('free %s' % e['spec'][0].replace('SPECIALIST_', '').title())
    return ', '.join(parts)


def kind_of(e):
    if e.get('culture'):
        return 'culture'
    if e.get('spec'):
        return e['spec'][0]
    if e.get('gold'):
        return 'gold'
    return 'nothing'


def is_free(e):
    return not e.get('culture')


def texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news'))
        out.append((k_text(s), s['text'], 'body'))
        for i, e in enumerate(s['events'], 1):
            out.append((k_desc(s, i), e['desc'], 'button'))
    for w in WONDERS:
        t = btype(w)
        out.append(('TXT_KEY_' + t, w['name'], 'name'))
        out.append(('TXT_KEY_' + t + '_PEDIA', w['pedia'], 'pedia'))
        out.append(('TXT_KEY_' + t + '_STRATEGY', w['strategy'], 'strategy'))
        out.append(('TXT_KEY_' + t + '_HELP', w['help'], 'help'))
    return out


def esc(s):
    return s.replace("'", "&apos;") if False else s     # apostrophes are legal XML text; kept as typed


def build():
    gen = 'Generated by HorizonsDev/staging/FD/_work/gen_fd.py - do not edit by hand.'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch FD (round 13 Deep Time, Act I The Thaw): 24 stories of the Ice Age and the '
            'thaw, four per state T0-T5. iWeight -1; PythonCanDo %s (DT) reads state / phase / rank from '
            'stories_FD.tsv; only an Ice Age game ever reaches an Act I state. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch FD (round 13 Deep Time): the choices of each story (city effects on the '
           'picked city; at least one costs nothing). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- FD %s rank %d (%s): %s -->' % (s['state'], s['rank'], s['phase'], s['title'].replace("'", ''))
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    bld = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch FD (round 13 Deep Time, Act I): 8 World Wonders and 2 National Wonders of the '
           'Ice Age world, each gated on a DT marker in PrereqInCityBuildings (never granted outside an Ice Age game). '
           '%s -->' % gen,
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for w in WONDERS:
        bld += w['_xml']
    bld += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for w in WONDERS:
        aid = w['key'].lower()
        era = 'Prehistoric; Ice Age world'
        art.append('%s\ticon\t%s\t%s; %s Button icon: one bold silhouette, readable at 64 px; no text.' % (
            aid, w['name'], era, w['icon']))
        art.append('%s\tsplash\t%s\t%s; %s %s splash 720 x 480; no readable text, no portrait of a real person.' % (
            aid, w['name'], era, w['splash'], 'World Wonder' if w['cls'] == 'WW' else 'National Wonder'))
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s; 256x256)\t%s No text in the picture.' % (art_id(s), s['title'], ttype(s),
                                                                                       s['art']))
    pace = ['trigger\tstate\tphase\trank']
    for s in STORIES:
        pace.append('%s\t%s\t%s\t%d' % (ttype(s), s['state'], s['phase'], s['rank']))
    mk = ['marker\twhat FD needs\twonders that name it',
          '%s\tin every city of an Ice Age game (DT grants it; decision 11)\t%s' % (
              ICE, ', '.join(btype(w) for w in WONDERS if w['gate'] == ICE)),
          '%s\tin every city of a civilization that lost owned shelf land to the sea (DT, DROWNED_LAND_MIN)\t%s' % (
              DROWNED, ', '.join(btype(w) for w in WONDERS if w['gate'] == DROWNED))]
    tab = ['type\tclass\tname\ttech\tcol\tcost_col\tera\tiCost\tgate\tvalue\tper1000\tera_median\tratio\treason\teffect']
    for w in WONDERS:
        tab.append('\t'.join(str(x) for x in (
            btype(w), w['cls'], w['name'], w['tech'], w['_x'], w['_cc'], w['_era'].replace('C2C_ERA_', '').title(),
            w['cost'], w['gate'].replace('BUILDING_HZ_MARK_', ''), '%.1f' % w['_v'], '%.1f' % w['_per'],
            '%.1f' % w['_tgt'], '%.2f' % w['_ratio'], w['reason'], describe_fx(w))))
    st = ['trigger\tstate\trank\tphase\tmin_pop\ttitle\tdate_and_place\tchoices\tbody_words\tsources\tfacts']
    for s in STORIES:
        st.append('\t'.join(str(x) for x in (
            ttype(s), s['state'], s['rank'], s['phase'], MIN_POP[s['state']], s['title'], s['place'],
            ' / '.join('%s (%s)' % (e['desc'], describe_ev(e)) for e in s['events']), words(s['text']), s['src'],
            s['facts'])))
    return {
        os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_FD_CIV4EventTriggerInfos.xml'): trig,
        os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_FD_CIV4EventInfos.xml'): evs,
        os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_FD_CIV4BuildingInfos.xml'): bld,
        os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FD_CIV4GameText.xml'): txt,
        os.path.join(OUT, 'art_FD.tsv'): art,
        os.path.join(HERE, 'art_FD.tsv'): art,
        os.path.join(OUT, 'stories_FD.tsv'): pace,
        os.path.join(HERE, 'markers_for_DT.tsv'): mk,
        os.path.join(HERE, 'table_FD.tsv'): tab,
        os.path.join(HERE, 'stories_table_FD.tsv'): st,
    }


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


# ====================================================================================== SELF-CHECK
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}}
WORDS = {'body': (60, 110), 'pedia': (60, 120)}


def words(x):
    return len(x.split())


def staged_keys():
    p = os.path.join(HERE, 'dup_index_fd.json')
    if not os.path.isfile(p):
        return set()
    return set(json.load(open(p))['texts'].keys())


def check():
    P = []
    mine_types = set()
    for s in STORIES:
        mine_types.add(ttype(s))
        for i in range(1, len(s['events']) + 1):
            mine_types.add(etype(s, i))
    for w in WONDERS:
        mine_types.add(btype(w))
    for t in mine_types:
        if t in LIVE_TYPES:
            P.append('%s: Type already in the live game' % t)
    # every Type named exists (live, decided or ours)
    named = set([OBSOLETE, 'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER'])
    for w in WONDERS:
        named |= {w['tech'], w['gate'], w['adv']} | set(f for f, _ in w['flav'])
        for terrains, _ in w['fx'].get('tyc', []):
            named |= set(terrains)
        if w['fx'].get('gp'):
            named.add(w['fx']['gp'][0])
    for t in sorted(named):
        if t not in LIVE_TYPES and t not in DECIDED_TYPES and t not in mine_types:
            P.append('unknown Type %s' % t)
    # texts
    seen = set()
    sk = staged_keys()
    for k, eng, kind in texts():
        if k in seen:
            P.append('duplicate text key %s' % k)
        seen.add(k)
        if k in LIVE_KEYS:
            P.append('%s: text key already live' % k)
        if k in sk:
            P.append('%s: text key already used in another staged batch' % k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            P.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                P.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED.get(kind, set()):
            P.append('%s: placeholder(s) not allowed: %s' % (k, sorted(ph - ALLOWED.get(kind, set()))))
        if '%' in PLACEHOLDER.sub('', eng):
            P.append('%s: bare percent sign' % k)
        if '  ' in eng or eng != eng.strip() or '--' in eng:
            P.append('%s: stray whitespace or double hyphen' % k)
        n = words(eng)
        if kind in WORDS and not (WORDS[kind][0] <= n <= WORDS[kind][1]):
            P.append('%s: %s has %d words (want %d-%d)' % (k, kind, n, WORDS[kind][0], WORDS[kind][1]))
        if kind == 'body':
            if eng.count('%s2_city') != 1 or '%s2_city' not in eng.split('. ')[-1]:
                P.append('%s: the city must be named once, in the last sentence' % k)
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            P.append('%s: button text %d words or no full stop' % (k, n))
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or not (8 <= n <= 30)):
            P.append('%s: news must name civilization and city in 8-30 words' % k)
    # stories
    if len(STORIES) != 24:
        P.append('%d stories (want 24)' % len(STORIES))
    for st in STATES:
        ranks = sorted(s['rank'] for s in STORIES if s['state'] == st)
        if ranks != [0, 1, 2, 3]:
            P.append('state %s ranks %s (want four, 0-3)' % (st, ranks))
    for x in ('name', 'title'):
        vals = [s[x].lower() for s in STORIES]
        if len(set(vals)) != len(vals):
            P.append('duplicate story %s' % x)
    for s in STORIES:
        nm = s['state'] + '_' + s['name']
        if s['phase'] not in ('during', 'after'):
            P.append('%s: phase %s' % (nm, s['phase']))
        if not (2 <= len(s['events']) <= 3):
            P.append('%s: %d choices' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            P.append('%s: two choices of the same kind %s' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            P.append('%s: no choice that can always be applied' % nm)
        for i, e in enumerate(s['events'], 1):
            if (e.get('gold') or 0) + (e.get('rgold') or 0) > GOLD_GAIN_MAX:
                P.append('%s_%d: gold above the Prehistoric envelope' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX:
                P.append('%s_%d: culture above the Prehistoric envelope' % (nm, i))
            if set(e) - {'desc', 'gold', 'rgold', 'culture', 'spec'}:
                P.append('%s_%d: unknown effect' % (nm, i))
        if not (20 <= words(s['art']) <= 90):
            P.append('%s: art brief %d words' % (nm, words(s['art'])))
        if re.search(r'\b(text|letters|inscription|flag|logo|portrait)\b', s['art'] + ' ', re.I):
            P.append('%s: art brief asks for text / flag / logo / portrait' % nm)
        for f in s['src'].split(', '):
            if not os.path.isfile(os.path.join(HERE, 'src', f + '.txt')):
                P.append('%s: source file %s missing' % (nm, f))
    # wonders
    if sum(1 for w in WONDERS if w['cls'] == 'WW') != 8 or sum(1 for w in WONDERS if w['cls'] == 'NW') != 2:
        P.append('want 8 World Wonders and 2 National Wonders')
    if sum(1 for w in WONDERS if w['gate'] == DROWNED) != 1:
        P.append('want exactly one wonder on DROWNED_LAND (a National Wonder)')
    techs = [w['tech'] for w in WONDERS]
    if len(set(techs)) != len(techs):
        P.append('two wonders share a technology')
    for w in WONDERS:
        if w['_era'] != 'C2C_ERA_PREHISTORIC' and not (w['_era'] == 'C2C_ERA_ANCIENT' and w['_x'] <= 22):
            P.append('%s: %s is not Prehistoric / early Ancient' % (w['key'], w['tech']))
        lo, hi = (1.0, 1.35) if w['cls'] == 'WW' else (1.6, 2.4)
        if not (lo <= w['_ratio'] <= hi):
            P.append('%s: value ratio %.2f outside %.2f-%.2f' % (w['key'], w['_ratio'], lo, hi))
        if re.search(r'\b(text|letters|inscription|flag|logo|portrait)\b', w['icon'] + ' ' + w['splash'], re.I):
            P.append('%s: art brief asks for text / flag / logo / portrait' % w['key'])
        for f in w['src'].split(', '):
            if not os.path.isfile(os.path.join(HERE, 'src', f + '.txt')):
                P.append('%s: source file %s missing' % (w['key'], f))
        try:
            ET.fromstring('\n'.join(w['_xml']))
        except ET.ParseError as e:
            P.append('%s: XML does not parse: %s' % (w['key'], e))
    return P


def prepare():
    for w in WONDERS:
        w['_xml'] = building_xml(w)
        v, tgt, per, parts = value_of(w, w['_xml'])
        w['_v'], w['_tgt'], w['_per'] = v, tgt, per
        w['_ratio'] = per / tgt if tgt else 0.0


if __name__ == '__main__':
    prepare()
    probs = check()
    files = build()
    if '--check' not in sys.argv:
        for p, lines in files.items():
            write(p, lines)
        for p in [p for p in files if p.endswith('.xml')]:
            ET.parse(p)
    print('stories %d, events %d, wonders %d, text keys %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(WONDERS), len(texts())))
    bw = [words(s['text']) for s in STORIES]
    print('popup words min %d max %d' % (min(bw), max(bw)))
    for w in WONDERS:
        print('%-2s %-32s %-26s col %2d cc %2d cost %4d value %5.1f /1000 %5.1f x%.2f  %s' % (
            w['cls'], w['name'][:32], w['tech'], w['_x'], w['_cc'], w['cost'], w['_v'], w['_per'], w['_ratio'],
            describe_fx(w)))
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  ' + p)
        sys.exit(1)
    print('self-check OK' + (' (nothing written)' if '--check' in sys.argv else ''))
