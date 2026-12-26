# -*- coding: ascii -*-
"""gen_ya.py - single source of truth for Horizons batch YA (round 13 "Deep Time", Act II "The Long Seasons"):
30 true stories of the climate epochs of history (three for each epoch L1-L8, two for each winter W_THERA, W_SAMALAS,
W_TAMBORA) and 12 things that can be built because of an epoch (8 World Wonders, 2 National Wonders, 2 ordinary
buildings), each gated on a marker building of batch DT (DECISIONS_R13 11, 15, 16).

    python gen_ya.py            write everything (below), then check
    python gen_ya.py --check    write nothing; check only (exit 1 on a fault)
    python gen_ya.py --table    also print the story table

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_YA_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_YA_CIV4EventInfos.xml
    Modules/Horizons/Horizons_YA_CIV4BuildingInfos.xml
    XML/GameText/Modules/Horizons/Horizons_YA_CIV4GameText.xml
    stories_YA.tsv              decision 15: trigger, state, phase, rank (DT reads it into HzDeepTimeData.py)
    art_YA.tsv and _work/art_YA.tsv   picture requests (event 256x256, wonder icon 64 + splash 720x480, button 64)
    _work/markers_for_DT.tsv    every marker Type the buildables name (DT creates them)
    _work/table_YA.tsv          the final table of stories and buildables (every field, sources)

Models: round 12's KE (staging/KE/_work/gen_ke.py: stories) and KB (staging/KB/_work/gen_kb.py: marker-gated wonders).
Stories: iWeight -1, PythonCanDo canDoHzDeepTimeStory (DT's wrapper; it reads the trigger Type and decides by the
world state, the phase and the rank), not recurring, bPickCity, no technology and no plot condition (the state is the
gate), ObsoleteTechs = the era gateway two eras after the epoch's era (KE's rule), two or three choices of different
kinds, at least one costs nothing and can always be applied (no culture), KE's reward range.
Never hand-edit the generated files.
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
HZ = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order)

BATCH = 'YA'
HOOK = 'canDoHzDeepTimeStory'
WEIGHT = -1
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
CUTOFF_COL = 34
EARTH = ['MAPCATEGORY_EARTH']


def read_tsv(p):
    with io.open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
LIVE_TYPES = set(REFS['types'])
LIVE_KEYS = set(REFS['text_keys'])
PLAN12 = dict((r['type'], r) for r in read_tsv(os.path.join(HZ, 'content', 'r12', 'TECH_PLAN_R12.tsv')))
COSTCOL = dict((r['type'], int(float(r['cost_col'])))
               for r in read_tsv(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')) if r.get('cost_col'))
RULES = {}
for _r in read_tsv(os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')):
    if _r.get('rule_WW') and _r.get('rule_NW'):
        RULES[int(_r['cost_col'])] = {'WW': int(_r['rule_WW']), 'NW': int(_r['rule_NW']), 'REG': int(_r['rule_REG'])}
TARGETS = dict((r['era'], float(r['core_median']))
               for r in read_tsv(os.path.join(HZ, 'content', 'balance', 'era_targets.tsv')))

# ------------------------------------------------------------------ the states of Act II (DECISIONS_R13 10)
# id: (play name, key column, era of the key column, real dates)
STATES = {
    'L1': ('the Drying', 24, 1, 'about 3500 BC'),
    'L2': ('the Great Drought', 29, 1, 'about 2200 BC'),
    'W_THERA': ('the winter of Thera', 31, 1, 'about 1600 BC'),
    'L3': ('the Bronze Age Crisis', 33, 1, 'about 1200 BC'),
    'L4': ('the Roman Optimum', 38, 2, 'about 250 BC to AD 400'),
    'L5': ('the Dust Veil', 45, 2, 'AD 536 to about 660'),
    'L6': ('the Medieval Warmth', 50, 3, 'about 950 to 1250'),
    'W_SAMALAS': ('the winter of Samalas', 57, 3, '1257'),
    'L7': ('the Little Ice Age', 58, 3, 'about 1300 to 1850'),
    'W_TAMBORA': ('the winter of Tambora', 76, 4, '1815'),
    'L8': ('the Modern Warming', 80, 5, 'from about 1850'),
}
STATE_ORDER = ['L1', 'L2', 'W_THERA', 'L3', 'L4', 'L5', 'L6', 'W_SAMALAS', 'L7', 'W_TAMBORA', 'L8']
PLAN_PER_STATE = dict((s, 2 if s.startswith('W_') else 3) for s in STATE_ORDER)
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE']
MIN_POP = {1: 3, 2: 4, 3: 5, 4: 6, 5: 8}
GOLD_GAIN_MAX = {1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800}
CULTURE_MAX = {1: 200, 2: 300, 3: 300, 4: 800, 5: 1000}
GOLD = {1: (70, 40), 2: (150, 80), 3: (200, 100), 4: (500, 250), 5: (900, 400)}
CULT = {1: 120, 2: 180, 3: 200, 4: 500, 5: 650}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER')
LIVE_SPECS = (PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER)

STORIES = []


def ev(desc, **fx):
    d = dict(fx)
    d['desc'] = desc
    return d


def gold(state):
    g, r = GOLD[STATES[state][2]]
    return dict(gold=g, rgold=r)


def cult(state):
    return dict(culture=CULT[STATES[state][2]])


def story(state, phase, name, title, date_place, people, source, news, text, events, art):
    STORIES.append(dict(state=state, phase=phase, name=name, title=title, date_place=date_place, people=people,
                        source=source, news=news, text=text, events=events, art=art, era=STATES[state][2]))


# ====================================================================================== DATA: the stories
# Texts: museum-label voice; the science and the disagreement in the text; never a plot, never "your land": every
# story reads right whether the epoch's map change touched the player's land or not. Sources: _work/factcheck_YA.md.

# ------------------------------------------------------------------ L1 The Drying
story('L1', 'during', 'ANIMALS_ON_THE_ROCK', 'The animals on the rock',
      '1850 and 1923, the central and eastern Sahara',
      'Heinrich Barth and Ahmed Hassanein, explorers',
      'Wikipedia "African humid period": Barth 1850 petroglyphs in the Murzuq desert, past wetter climate; Hassanein '
      '1923 savanna animals at Gabal El Uweinat; humid period ended 6,000-5,000 years ago, in several steps; caused by '
      'precession (orbit). Wikipedia "Tassili n\'Ajjer": the aoudad is the only extant species of the rock art there.',
      'The herders of the %s1_civ_adjective city of %s2_city tell of pictures on desert rocks.',
      'In 1850 the traveller Heinrich Barth found carvings of animals on rocks in the Murzuq desert and wondered '
      'whether the Sahara had once been wetter. In 1923 Ahmed Hassanein saw savanna animals painted at Gabal El '
      'Uweinat, deep in the desert. Science has since agreed: a slow wobble of the Earth\'s orbit had once carried '
      'the monsoon rains north, and when it ended, between 6,000 and 5,000 years ago, the green land turned to sand. '
      'Herders now tell the same of the dry country near %s2_city.',
      [ev('Copy the pictures and keep them in the temple.', **cult('L1')),
       ev('Ask the herders where the old water holes were.', **gold('L1'))],
      'A sandstone cliff in a sandy desert under a hard blue sky, carved and painted with giraffes, cattle and a '
      'hippopotamus; a robed traveller with a notebook and a camel looking up at it. Ochre rock, pale sand, blue sky.')

story('L1', 'during', 'CATTLE_TO_CAMELS', 'From cattle to camels',
      'about 10,000 BC to the first millennium BC, Tassili n\'Ajjer, Algeria',
      'the painters of the Tassili and the archaeologists who date them',
      'Wikipedia "Tassili n\'Ajjer": about 15,000 engravings; wild animals incl. antelopes and crocodiles, cattle herds; '
      'five traditions: Archaic (10,000-7500 BCE, wild animals), Round Head, Bovidian or Pastoral (with the aridification '
      'of the Sahara; herding in response to an increasingly unpredictable climate), Horse (complete desertification; '
      'chariots), Camel (1000 BCE onward; caravans); timeframes flexible and constantly reconstructed; Lhote\'s '
      'expeditions accused of damaging paintings when brightening them for tracing.',
      'Caravan men of the %s1_civ_adjective city of %s2_city tell of painted rocks where cattle give way to camels.',
      'On the sandstone plateau of Tassili n\'Ajjer in the Sahara, some 15,000 engravings and paintings record a green '
      'land drying out. The oldest show wild beasts such as antelopes and crocodiles. Then come herds of cattle, as '
      'people turned to herding while the rains grew uncertain; then horses and chariots, as the desert closed in; last '
      'of all the camel of the caravans, from about 1000 BC. Archaeologists keep revising the dates, and one expedition '
      'was accused of damaging panels to copy them. The herders of %s2_city change their animals too.',
      [ev('Buy camels for the caravan road.', **gold('L1')),
       ev('Copy the oldest panels with care.', **cult('L1')),
       ev('Send a trader with the first caravan.', spec=(MERCHANT, 1))],
      'A sandstone rock face on a desert plateau painted with a sequence of animals: wild antelopes, a herd of spotted '
      'cattle, a horse-drawn chariot and a line of camels; a herder with goats passing below. Ochre, red, dusk sand.')

story('L1', 'after', 'GATHERING_ON_THE_RIVER', 'The gathering on the river',
      'from about 5,500 years ago, the Nile valley and Mesopotamia',
      'herders who left the drying plains',
      'Wikipedia "African humid period": when it ended, humans gradually abandoned the desert for regions with more '
      'secure water such as the Nile Valley and Mesopotamia, where they gave rise to early complex societies; ended '
      '6,000-5,000 years ago in several steps; marine cores usually show an abrupt change, pollen data do not; threshold '
      'behaviour and feedbacks.',
      'New families arrive at the river city of %s2_city of the %s1_civ_adjective people, driven by drought.',
      'When the African humid period ended, the herders of the Sahara did not vanish: over many generations they moved '
      'to the places where water was sure, the valley of the Nile and the plains of Mesopotamia, and there the first '
      'cities and kingdoms grew. Scholars still argue whether the drying came within decades, as sea cores suggest, or '
      'over centuries, as the pollen says. Families from the dry country now stand at the gates of %s2_city.',
      [ev('Give them land along the canals.', spec=(MERCHANT, 1)),
       ev('Take their cattle as the price of entry.', **gold('L1'))],
      'A broad river valley with green fields and palms, a long file of herders with cattle, goats and donkeys coming '
      'down from a pale desert plateau toward a small mud-brick town. Desert beige, river blue, field green.')

# ------------------------------------------------------------------ L2 The Great Drought
story('L2', 'during', 'REPELLER_OF_THE_AMORITES', 'The Repeller of the Amorites',
      'about 2200-2000 BC, Mesopotamia',
      'the farmers of the northern plains and the rulers of the south',
      'Wikipedia "4.2-kiloyear event": began about 2200 BC; hypothesised to have caused the collapse of Akkad, the Old '
      'Kingdom, Liangzhu; abandonment of the agricultural plains of northern Mesopotamia and refugees into the south '
      'about 2170 BC; a 180-km wall, the Repeller of the Amorites; "it has been claimed"; Tell Leilan EB IV climate '
      'change c. 2200 BC.',
      'Refugees from the dry north crowd the roads to the %s1_civ_adjective city of %s2_city.',
      'Around 2200 BC the rains that fed the plains of northern Mesopotamia failed for generations. The farmers of '
      'the north left their fields, and refugees streamed south to the rivers. A wall 180 kilometres long was built '
      'across the land to hold back the nomads and named the Repeller of the Amorites. The drought has been put forward '
      'as a cause of the fall of the empire of Akkad, but it remains a hypothesis, and other causes are weighed too. The roads to %s2_city fill with people.',
      [ev('Open the gates and put them to work.', spec=(ENGINEER, 1)),
       ev('Build a wall and sell grain over it.', **gold('L2'))],
      'A long mud-brick wall running across a dusty plain to the horizon, a gate with guards, and a crowd of families '
      'with bundles and donkeys waiting outside; withered fields behind them. Dust brown, mud brick, pale hot sky.')

story('L2', 'during', 'ANKHTIFI', 'The nomarch who fed the south',
      'about 2150 BC, El-Moalla, Upper Egypt',
      'Ankhtifi, nomarch of Hierakonpolis and Edfu',
      'Wikipedia "Ankhtifi": tomb autobiography at El-Moalla, quotation "The whole of Upper Egypt died of hunger ... I '
      'refused to see anyone die of hunger and gave to the north grain of Upper Egypt" (Vandier 1950). Wikipedia '
      '"4.2-kiloyear event": about 2150 BC a series of exceptionally low Nile floods may have influenced the collapse '
      'of the Old Kingdom after a famine.',
      'A governor of the %s1_civ_adjective city of %s2_city asks what the old tombs say about famine.',
      'Around 2150 BC the Nile rose too little, year after year, and the Old Kingdom of Egypt fell apart. In his tomb '
      'at El-Moalla the governor Ankhtifi had it written that the whole of Upper Egypt died of hunger, while he alone '
      'refused to see anyone die and gave grain to the north. A boast, perhaps, but scholars now link the low floods '
      'of those years to a drought felt from Mesopotamia to the Indus. The governor of '
      '%s2_city reads it.',
      [ev('Fill the granaries in the good years.', spec=(MERCHANT, 1)),
       ev('Sell the surplus while prices are high.', **gold('L2'))],
      'Inside a rock-cut Egyptian tomb lit by a lamp, painted walls with rows of people carrying sacks of grain, '
      'boats on a thin river, and a tall official figure handing out bread. Ochre, black, faded red and blue.')

story('L2', 'after', 'AGE_NAMED_BY_A_CAVE', 'An age named after a cave',
      '2018, Mawmluh Cave, Meghalaya, India',
      'the International Commission on Stratigraphy',
      'Wikipedia "Meghalayan": named 2018 by the ICS; begins 4,200 years BP; boundary stratotype a speleothem in '
      'Mawmluh Cave; began with a 200-year drought affecting the eastern Mediterranean, Mesopotamia, the Indus and the '
      'Yangtze. Wikipedia "4.2-kiloyear event": the division is debated, the event was not a global drought; Indus '
      'population moved southeast (the drought "may also have initiated" the Indus collapse, usually dated about '
      '1900 BC). Wikipedia "Mawmluh Cave": 7.2 km long.',
      'Scholars of the %s1_civ_adjective city of %s2_city learn that a stone in a cave marks an age.',
      'In 2018 geologists divided the Holocene, the age of farming and cities, into three, and named the youngest the '
      'Meghalayan after a state of north-east India. Its boundary is a stalagmite in Mawmluh Cave, whose layers record '
      'the drought of about 2200 BC, which some link to the thinning of the Indus cities as their people moved east '
      'toward the Ganges. Critics answer that the drought was neither global nor sudden enough to mark an age. The scholars of '
      '%s2_city take sides.',
      [ev('Send a scholar to read the stone.', spec=(SCIENTIST, 1)),
       ev('Record the old famines in the city chronicle.', **cult('L2'))],
      'A dark limestone cave lit by headlamps, a tall glistening stalagmite with fine growth bands, a small drill core '
      'laid on a cloth beside it. Wet grey stone, warm lamp light, deep black.')

# ------------------------------------------------------------------ W_THERA
story('W_THERA', 'during', 'TEMPEST_STELE', 'The tempest stele',
      'about 1550 BC, Thebes, Egypt',
      'Ahmose I, king of Egypt',
      'Wikipedia "Tempest Stele": erected by Ahmose I early in the 18th Dynasty, c. 1550 BC; a great storm, darkness, '
      'houses and tombs destroyed, things floating like papyrus barks, no one could light a torch; restoration with '
      'silver, gold, copper, oil, clothing; pieces found in the third pylon at Karnak 1947-1951; some argue it reflects '
      'the Thera eruption, others that this is unlikely. Wikipedia "Minoan eruption": disputed by carbon dating.',
      'The priests of the %s1_civ_adjective city of %s2_city read an old stone about a storm.',
      'King Ahmose of Egypt set up a stone at Thebes around 1550 BC that tells of a tempest sent by the gods: the sky '
      'darkened, houses and tombs were swept away and floated like papyrus boats, and no one could light a torch. The '
      'king gave silver, gold, oil and clothing to repair the land. Some scholars think the stone remembers the far-off '
      'eruption of Thera, whose ash dimmed the sky; others think the dates do not fit. In %s2_city the sky is strange.',
      [ev('Repair the shrines as Ahmose did.', **cult('W_THERA')),
       ev('Keep watch on the sky and write down what is seen.', spec=(SCIENTIST, 1))],
      'A broken grey stone stele carved with columns of signs, standing in a temple court under a darkened, ash-brown '
      'sky with a strange low sun; priests with lamps. No readable writing. Slate grey, ash brown, lamp gold.')

story('W_THERA', 'after', 'CENTURY_IN_DISPUTE', 'A century in dispute',
      'about 1600 BC, Thera (Santorini); studies from 1988 to 2020',
      'archaeologists and radiocarbon scientists',
      'Wikipedia "Minoan eruption": circa 1600 BC; destroyed Akrotiri; archaeological dating roughly a century younger '
      'than the radiocarbon age, a fierce debate; 1627 BC frost ring found 1988; 1644 BC sulfate spike, ash did not '
      'match; 2018 tree-ring team reported a possible offset of a few decades in the calibration curve, IntCal20; the olive branch wiggle-match '
      'questioned.',
      'Learned men of the %s1_civ_adjective city of %s2_city quarrel over the date of an old catastrophe.',
      'The eruption of Thera, about 1600 BC, buried the town of Akrotiri and dimmed skies far away, yet no one can '
      'agree when it happened. Pottery styles and the lists of Egyptian kings point to a date about a century later '
      'than radiocarbon does. A frost ring found in old trees for 1627 BC and an acid layer in the Greenland ice were '
      'claimed as its mark; the ash in the ice turned out not to match. In 2018 tree-ring scientists reported a possible '
      'error of a few decades in the radiocarbon curve itself, and the gap narrowed. %s2_city keeps its own records.',
      [ev('Fund the archive and keep every date.', spec=(SCIENTIST, 1)),
       ev('Tell the old story at the festival.', **cult('W_THERA'))],
      'A volcanic island ring in a blue sea seen from a cliff, a tall grey ash column rising from its centre, a small '
      'Bronze Age town of flat-roofed houses on the near slope. Sea blue, ash grey, white walls.')

# ------------------------------------------------------------------ L3 Bronze Age Crisis
story('L3', 'during', 'GRAIN_FOR_UGARIT', 'Grain for Ugarit',
      'about 1210 BC, Ugarit, Syria',
      'the king of Ugarit and the pharaoh Merneptah',
      'Wikipedia "Ugarit": the kings of Ugarit, a major supplier and transporter of foodstuffs, received desperate pleas '
      'for food; eventually Ugarit itself faced hunger; Merneptah (r. 1213-1203 BC) letter quoting Ugarit: "In the land '
      'of Ugarit there is a severe hunger: May my lord save the land of Ugarit, and may the king give grain". Wikipedia '
      '"Late Bronze Age collapse": drought among the proposed causes.',
      'Letters reach the %s1_civ_adjective city of %s2_city from a port that once sold grain and now begs for it.',
      'Ugarit, on the Syrian coast, grew rich carrying grain to the kings of the Bronze Age. Around 1210 BC its own '
      'fields failed. A letter from the pharaoh Merneptah repeats the plea Ugarit had sent him: in the land of Ugarit '
      'there is a severe hunger; may the king give grain to save my life and the citizens of the land. Pollen and tree '
      'rings show a long drought in the east of the Mediterranean; historians add war, earthquakes and broken trade. '
      'Such a letter now reaches %s2_city.',
      [ev('Send grain without asking a price.', **cult('L3')),
       ev('Sell grain to the hungry port.', **gold('L3'))],
      'A Bronze Age harbour town of pale stone houses above a turquoise bay, a single merchant ship being loaded with '
      'grain sacks and storage jars while thin people wait on the quay. Pale stone, turquoise sea, dusty gold grain.')

story('L3', 'during', 'SEVEN_SHIPS', 'The seven ships',
      'about 1185 BC, Ugarit and Alashiya',
      'Ammurapi, last king of Ugarit, and Eshuwara of Alashiya',
      'Wikipedia "Ugarit": Ammurapi (c. 1215-1180 BC) to the king of Alashiya: "the enemy\'s ships came; my cities were '
      'burned ... my troops and chariots are in the Land of Hatti, and all my ships are in the Land of Lukka ... the '
      'seven ships of the enemy that came here inflicted much damage upon us"; Eshuwara\'s reply; a letter after the '
      'destruction: "Our food in the threshing floors was burnt and the vineyards were also destroyed".',
      'A warning from the coast reaches the %s1_civ_adjective city of %s2_city: strange ships have been seen.',
      'The last king of Ugarit, Ammurapi, wrote to the king of Alashiya that enemy ships had burned his towns while his '
      'army stood far away in the land of the Hittites and his fleet off Lukka: seven ships had done great damage. '
      'Help came too late. A later letter says that the food on the threshing floors was burnt and the vineyards '
      'destroyed. Drought, hunger and raiders came together in those years, and historians still weigh which mattered '
      'most. %s2_city looks to its coast.',
      [ev('Keep the soldiers at home this year.', spec=(ENGINEER, 1)),
       ev('Pay the sailors to watch the sea.', **gold('L3'))],
      'Night over a Bronze Age port: seven dark ships with bird-headed prows on a black sea, fires on the hills behind '
      'a small walled town, a lone watchman on a tower. Black sea, orange fire, cold moonlight.')

story('L3', 'after', 'THREE_DRY_YEARS', 'Three dry years',
      'about 1198-1196 BC, Anatolia; studies of juniper wood',
      'tree-ring scientists',
      'Wikipedia "Late Bronze Age collapse": juniper tree-ring measurements in Anatolia show a severe dry period from '
      'c. 1198 to c. 1196 BC; midwinter storms diverted north of the Pyrenees and Alps, drought in the eastern '
      'Mediterranean; Dead Sea water level dropped; many causes proposed. Wikipedia "Minoan eruption": juniper wood at '
      'Gordion.',
      'Scholars of the %s1_civ_adjective city of %s2_city ask whether old trees can tell why a kingdom fell.',
      'The kingdom of the Hittites vanished soon after 1200 BC, and its archives say little about why. Juniper beams '
      'from Anatolia, measured ring by ring, now record a severe dry spell from about 1198 to 1196 BC, three years in '
      'a row, while the winter storms seem to have turned north and fallen on central Europe instead. Most historians '
      'still name no single cause: drought came with war, hunger and broken trade. The scholars of %s2_city ask what '
      'their own timbers would say.',
      [ev('Keep a sample of every great beam.', spec=(SCIENTIST, 1)),
       ev('Plant juniper groves on the hills.', **gold('L3'))],
      'A wooden laboratory table with a polished cross-section of a juniper log showing fine rings, a hand lens and a '
      'measuring needle; through a window, a dry Anatolian plateau. Warm wood brown, dry ochre, white light.')

# ------------------------------------------------------------------ L4 The Roman Optimum
story('L4', 'during', 'VINES_FURTHER_NORTH', 'Vines further north',
      'first century BC to first century AD, Italy',
      'the agricultural writers Saserna and Columella',
      'Columella, De Re Rustica 1.1.4-5 (Loeb 1941, LacusCurtius, fetched): Saserna concluded "that regions which '
      'formerly, because of the unremitting severity of winter, could not safeguard any shoot of the vine or the olive '
      'planted in them, now that the earlier coldness has abated and the weather is becoming more clement, produce '
      'olive harvests and the vintages of Bacchus in the greatest abundance"; Columella leaves it to astronomy. '
      'Wikipedia "Roman Warm Period": about 250 BC to AD 400; 2019 analysis: regional, not globally coherent.',
      'Farmers of the %s1_civ_adjective city of %s2_city try vines where none would grow before.',
      'The Roman farmer Saserna wrote that lands where the hard winters had once killed every vine and olive now gave '
      'olive harvests and wine in the greatest abundance, because the old cold had eased. Columella, who repeats him, '
      'left the reason to the astronomers. Climate scientists call those centuries the Roman Warm Period, though they '
      'now find it was a warmth of Europe and the North Atlantic, not of the whole world. The farmers of %s2_city plant '
      'experimental rows.',
      [ev('Plant the vines and see.', **gold('L4')),
       ev('Copy Saserna into the library.', spec=(SCIENTIST, 1)),
       ev('Offer the first wine at the temple.', **cult('L4'))],
      'A sunny hillside of young vines and olive trees in neat rows, a Roman farmer in a tunic tying a vine to a stake '
      'while another writes on a wax tablet; snowy mountains far behind. Vine green, olive silver, terracotta.')

story('L4', 'during', 'ICE_ON_THE_PASS', 'What the ice gave back',
      'September 2003, the Schnidejoch, Bernese Alps',
      'walkers and the archaeologists of the canton of Bern',
      'Wikipedia "Schnidejoch": pass at 2,756 m; artifacts spread over six millennia found near the pass; discovered '
      'September 2003 when the ice field melted in the hot summer; more than 400 objects 2004-2005; a yew bow taken home '
      'by a tourist was returned in 2005. Wikipedia "Roman Warm Period": Schnidejoch artifacts taken as evidence for '
      'the Bronze Age, Roman and Medieval warm periods.',
      'Herders of the %s1_civ_adjective city of %s2_city find old things where the snow has melted from a pass.',
      'In the hot summer of 2003 an ice field below the Schnidejoch, a pass high in the Bernese Alps, melted away and '
      'gave up things lost there long ago: a yew bow, hunting weapons, clothing, more than 400 objects in the end, '
      'spread over six thousand years. They have been taken as evidence of warm centuries, among them the Roman ones, '
      'when the ice shrank and people walked across; when the ice came back, it kept what lay there. Herders of '
      '%s2_city bring a find.',
      [ev('Hand the finds to the scholars.', spec=(SCIENTIST, 1)),
       ev('Open the pass road for traders.', **gold('L4'))],
      'A rocky high mountain pass with a shrinking patch of grey ice and meltwater, a hiker kneeling beside an old '
      'wooden bow lying on the wet stones, snow peaks around. Granite grey, ice blue, pale sky.')

story('L4', 'after', 'WEATHER_DIARY_OF_ALEXANDRIA', 'The weather diary of Alexandria',
      'about AD 120, Alexandria, Egypt',
      'Claudius Ptolemy, astronomer',
      'Wikipedia "Climate of ancient Rome": a weather diary compiled by Ptolemy in Alexandria around 120 mentioned rain '
      'in every month except August and thunder throughout the summer; helps explain the prosperity of Roman Africa '
      '(the granary of Rome); from 30 BC to 155 AD favourable Nile floods occurred more frequently; some controversy '
      'about a moister eastern Mediterranean; the empire\'s greatest extent coincided with the climatic optimum.',
      'Astronomers of the %s1_civ_adjective city of %s2_city begin to write down the weather every day.',
      'Around AD 120 the astronomer Ptolemy kept a diary of the weather at Alexandria. It records rain in every month '
      'but August and thunder all through the summer. In the same centuries favourable '
      'floods of the Nile came more often, and the farms of Roman Africa fed the city of Rome. Historians link '
      'the empire\'s greatest years to this kind climate, though some studies of the eastern Mediterranean disagree. '
      'The astronomers of %s2_city open a diary.',
      [ev('Keep the diary every day for a hundred years.', spec=(SCIENTIST, 1)),
       ev('Use the record to set the grain price.', **gold('L4'))],
      'A Greek scholar on a flat roof in Alexandria at dawn, writing on a papyrus roll beside a sundial and a bronze '
      'bowl catching rain, a lighthouse tower on the harbour behind. Dawn pink, limestone, papyrus yellow.')

# ------------------------------------------------------------------ L5 The Dust Veil
story('L5', 'during', 'SUN_WITHOUT_BRIGHTNESS', 'The sun without brightness',
      'AD 536, Constantinople and Africa',
      'Procopius of Caesarea, historian',
      'Wikipedia "Volcanic winter of 536": Procopius: "during this year a most dread portent took place. For the sun '
      'gave forth its light without brightness ... and it seemed exceedingly like the sun in eclipse"; summer '
      'temperatures 2.5 C below normal in 536, another eruption 539-540; ice cores from Greenland and Antarctica show '
      'sulfate deposits about 534 +- 2. Wikipedia "Late Antique Little Ice Age": 536 to about 660.',
      'The %s1_civ_adjective city of %s2_city wakes to a sun that gives light but no warmth.',
      'In AD 536 the historian Procopius, writing of the wars in Africa, recorded a dread portent: the sun gave its '
      'light without brightness and seemed exceedingly like the sun in eclipse. That summer Europe was as much as two '
      'and a half degrees colder than normal. The ice of Greenland and Antarctica holds the answer: acid from a great volcanic '
      'eruption, and another a few years later, veiled the sky. Where the volcano stood is still not settled. Over '
      '%s2_city the sun is pale.',
      [ev('Pray in the temples for the sun.', **cult('L5')),
       ev('Buy grain abroad before others do.', **gold('L5'))],
      'A Byzantine city of domes and walls under a flat, milky sky in which a dim white sun hangs like the moon; '
      'people in cloaks looking up from a market. Pale grey, milky white, muted gold domes.')

story('L5', 'during', 'LETTER_OF_THE_PREFECT', 'The letter of the prefect',
      'AD 538, Ravenna',
      'Cassiodorus, praetorian prefect of Italy',
      'Wikipedia "Volcanic winter of 536": Cassiodorus, letter 25 (538): the sun\'s rays weak and bluish, at noon no '
      'shadows, a winter without storms, a spring without mildness, a summer without heat; frosts at harvest, apples '
      'hard and grapes sour; the need to use stored food; letters 26 and 27 plan to relieve a widespread famine.',
      'An official of the %s1_civ_adjective city of %s2_city reads an old letter about a bluish sun.',
      'In 538 Cassiodorus, the chief minister of Italy, wrote to an official that the sun had a bluish colour, that '
      'men cast no shadow at noon, and that the year had brought a winter without storms, a spring without mildness '
      'and a summer without heat. Frost at harvest had made the apples hard and the grapes sour. He ordered that '
      'stored food be used, and his next letters plan relief for the famine. The officials of %s2_city read his letter.',
      [ev('Open the public granaries.', spec=(PRIEST, 1)),
       ev('Store this year\'s surplus against the next.', **gold('L5'))],
      'A late Roman official in a dark cloak at a writing desk by a window, a bluish pale sun outside over a frosty '
      'orchard with shrivelled apples on the trees. Cold blue, parchment, dark wood.')

story('L5', 'after', 'FAILURE_OF_BREAD', 'A failure of bread',
      'AD 536-539, Ireland',
      'the annalists of Ireland and the tree-ring scientists of Belfast',
      'Wikipedia "Volcanic winter of 536": Annals of Ulster "A failure of bread in AD 536"; Annals of Inisfallen "A '
      'failure of bread from AD 536-539"; tree-ring analysis at Queen\'s University Belfast shows abnormally little '
      'growth in Irish oak in 536 and another sharp drop in 542. Wikipedia "Late Antique Little Ice Age": term coined '
      'February 2016; cooling 536 to about 660; contributed to change - linked by some to migrations and the Arab '
      'expansion; also no decline in parts of the east.',
      'The chroniclers of the %s1_civ_adjective city of %s2_city find three words in an old book.',
      'The monks who kept the annals of Ireland wrote three words for AD 536: a failure of bread. Another book says the '
      'failure lasted until 539. Fourteen centuries later, tree-ring scientists in Belfast found that Irish oaks had '
      'barely grown in 536 and again in 542. In 2016 the cold decades after 536 were named the Late Antique Little Ice '
      'Age; some historians link them to plague, migration and the fall of empires, others argue that its '
      'effects were limited. The chroniclers of %s2_city read on.',
      [ev('Copy the old annals before they are lost.', **cult('L5')),
       ev('Count the rings of the oldest timbers.', spec=(SCIENTIST, 1))],
      'An early Irish monastery scriptorium: a monk writing in a small book by a narrow window, and on the table a slice '
      'of oak trunk with tightly packed rings; grey rain outside. Grey stone, oak brown, candle yellow.')

# ------------------------------------------------------------------ L6 The Medieval Warmth
story('L6', 'during', 'A_GOOD_NAME', 'A good name for a land',
      'about AD 985, Greenland',
      'Erik the Red, settler',
      'Wikipedia "Greenland": Saga of Erik the Red: "In the summer, Erik left to settle in the country he had found, '
      'which he called Greenland, as he said people would be attracted there if it had a favourable name". Wikipedia '
      '"Eastern Settlement": settled c. 985-1000 from Iceland; peak about 4,000 inhabitants; livestock farming. '
      'Wikipedia "Medieval Warm Period": about 950-1250, exceptionally warm in western Europe, Iceland and Greenland; not '
      'globally uniform.',
      'The %s1_civ_adjective city of %s2_city hears of a cold coast where new farms are being founded.',
      'Around 985 Erik the Red led settlers from Iceland to the sheltered fjords of south-west Greenland. The saga says '
      'he called the land Greenland because people would be drawn there if it had a good name. For three centuries '
      'their farms kept cattle and sheep at the edge of the ice; the larger settlement held some 4,000 people at its peak. Those '
      'centuries were warm around the North Atlantic, though not everywhere on Earth. Settlers of %s2_city ask about '
      'the northern shores.',
      [ev('Send settlers north with cattle.', spec=(MERCHANT, 1)),
       ev('Trade for walrus ivory and furs.', **gold('L6'))],
      'A green fjord meadow below bare mountains with an ice cap glinting far behind, a Norse ship drawn up on the '
      'shore and settlers leading cattle to a turf longhouse. Grass green, fjord blue, ice white.')

story('L6', 'during', 'BEAM_HH_39', 'The beam that dated the pueblos',
      '22 June 1929, Show Low, Arizona',
      'A. E. Douglass, astronomer and founder of dendrochronology',
      'Wikipedia "Andrew Ellicott Douglass": beam HH-39 extracted on 22 June 1929 at Show Low, Arizona, bridged the gap '
      'between the floating chronology and the Flagstaff chronology; continuous record back to 700; cliff dwellings of '
      'Mesa Verde dated to the 13th century (Mesa Verde NP: cliff dwellings begun toward the end of the 12th '
      'century); Douglass called HH-39 comparable to the Rosetta Stone. Wikipedia "Mesa '
      'Verde National Park": by 1285, after severe prolonged droughts, people migrated south. Wikipedia "Ancestral '
      'Puebloans": a 300-year period of aridity called the Great Drought.',
      'Builders of the %s1_civ_adjective city of %s2_city are asked to save the old beams of a ruined house.',
      'For years the astronomer A. E. Douglass matched the growth rings of old beams from the ruins of the American '
      'Southwest, but one gap kept his chronology from reaching the present. On 22 June 1929 a charred beam labelled '
      'HH-39 closed it, and the ruins had calendar dates at last: the cliff houses of Mesa Verde were built in the '
      'late 12th and the 13th centuries. The same rings show the long droughts after which their people moved south by about 1285. The '
      'builders of %s2_city bring an old beam.',
      [ev('Keep the beams and learn to read them.', spec=(SCIENTIST, 1)),
       ev('Build with the old timber.', spec=(ENGINEER, 1)),
       ev('Sell the old timber to the shipyards.', **gold('L6'))],
      'A dusty excavation in a ruined adobe village on a dry plateau, a man in a hat holding up a charred log section '
      'with visible rings, a mule and a camp tent behind. Adobe red, charcoal black, pale desert sky.')

story('L6', 'during', 'RAIN_FOR_THE_KHAN', 'Rain for the khan',
      '1211-1225, central Mongolia',
      'the herders of the Mongol steppe',
      'Pederson et al., PNAS 111 (2014) 4375-4379, "Pluvials, droughts, the Mongol Empire, and modern Mongolia" (PMC, '
      'fetched): 1,112-year reconstruction from Siberian pine on the Khorgo lava flow; climate during the conquests of '
      'Chinggis Khan warm and persistently wet; 15 consecutive years of above-average moisture 1211-1225, unprecedented; '
      '"We propose that these climate conditions promoted high grassland productivity and favored the formation of '
      'Mongol political and military power".',
      'The herders of the %s1_civ_adjective city of %s2_city have never seen the grass so tall.',
      'Old pines growing on a lava field in central Mongolia keep a record of rain eleven centuries long. It shows that '
      'from 1211 to 1225, the years when Genghis Khan\'s armies rode out across Asia, the steppe had fifteen wet and '
      'warm summers in a row, a run unmatched in the whole record. The scientists propose that the rich grass fed the '
      'horses that made the conquests possible; historians answer that it was the people who made the empire. The '
      'grass stands tall around %s2_city.',
      [ev('Breed more horses while the grass lasts.', **gold('L6')),
       ev('Store hay against the dry years to come.', spec=(MERCHANT, 1))],
      'A vast green steppe after rain under a broad sky, herds of horses grazing, white felt tents in the distance and a '
      'few gnarled pine trees on a black lava ridge. Grass green, storm grey, black rock.')

# ------------------------------------------------------------------ W_SAMALAS
story('W_SAMALAS', 'during', 'LONDON_1258', 'London, 1258',
      '1258, London',
      'Matthew Paris, chronicler of St Albans',
      'Wikipedia "1257 Samalas eruption": famine in London linked to the event; not extraordinary, harvest problems '
      'before the eruption; political crisis between Henry III and the magnates; witnesses reported 15,000-20,000 '
      'dead in London; a mass burial of famine victims found in the 1990s in central London; Matthew Paris: until '
      'mid-August 1258 cold and strong rain, high mortality; grain imported from Germany and Holland; dry fog reported '
      'in France and England.',
      'Cold rain falls on the fields of the %s1_civ_adjective city of %s2_city in the middle of summer.',
      'The summer of 1258 never came to England. The chronicler Matthew Paris wrote that until the middle of August '
      'cold alternated with heavy rain, and that many died; witnesses spoke of 15,000 or more dead in London alone, and '
      'grain had to be brought from Germany and Holland. In the 1990s a mass grave of the famine was found in the '
      'heart of London. The harvests had been poor before, and the king quarrelled with his barons, but the sky itself '
      'had changed. Over %s2_city the rain will not stop.',
      [ev('Buy grain from the merchants of other lands.', **gold('W_SAMALAS')),
       ev('Open a hospital for the hungry.', spec=(PRIEST, 1))],
      'A medieval town under heavy grey rain clouds, flooded strip fields with flattened grain, and a merchant cog '
      'unloading sacks at a wooden wharf while a thin crowd waits. Rain grey, mud brown, dull gold.')

story('W_SAMALAS', 'after', 'MYSTERY_ERUPTION', 'The mystery eruption',
      'ice cores from 1980; Lombok, Indonesia, 2013',
      'glaciologists, volcanologists and the writers of the Babad Lombok',
      'Wikipedia "1257 Samalas eruption": first discovered in ice cores - sulfate found in 1980 in the Crete core '
      '(Greenland, drilled 1974), called the "mystery eruption"; 1988 also in Antarctic cores (Byrd, South Pole), so a '
      'tropical volcano; El Chichon and Quilotoa did not match; link to Samalas 2013 by radiocarbon, tephra and the '
      'Babad Lombok on palm leaves; the city of Pamatan destroyed; may have helped trigger the Little Ice Age.',
      'Scholars of the %s1_civ_adjective city of %s2_city learn that the ice remembers a volcano no one could name.',
      'In 1980 scientists found in a Greenland ice core a thick layer of volcanic acid from about 1257, one of the '
      'largest of the last thousand years. In 1988 the same layer turned up in the ice of Antarctica, so the volcano '
      'must have stood near the equator, but none fitted. Only in 2013 was it named: Samalas on Lombok, whose fall is '
      'told in the Babad Lombok, written on palm leaves, with the burying of the city of Pamatan. The scholars of '
      '%s2_city take note.',
      [ev('Collect the old chronicles of distant lands.', **cult('W_SAMALAS')),
       ev('Send a scholar to the far islands.', spec=(SCIENTIST, 1))],
      'A long cylinder of clear ice on a laboratory bench with one thin dark layer across it, and beside it an old '
      'palm-leaf manuscript bound with string; a volcano with a collapsed crater on a poster behind. Ice white, '
      'palm-leaf tan.')

# ------------------------------------------------------------------ L7 The Little Ice Age
story('L7', 'during', 'WEDDING_AT_HVALSEY', 'The wedding at Hvalsey',
      'September 1408, Hvalsey, Greenland',
      'Thorstein Olafsson and Sigrid Bjornsdottir',
      'Wikipedia "Hvalsey Church": wedding of Thorstein Olafsson and Sigrid Bjornsdottir on 14 or 16 September 1408, '
      'the last written record of the Greenlandic Norse; the couple settled in Iceland; no sign of a conflagration. '
      'Wikipedia "Eastern Settlement": Little Ice Age in the 14th century increased demand for winter fodder; diet from '
      '20 percent marine to 50-80 percent from the sea by the 14th century; other explanations (overgrazing, Black '
      'Death). Wikipedia "Little Ice Age": gradual withdrawal, mainly economic factors; about 1300-1850.',
      'A couple from the far north asks to be married in the %s1_civ_adjective city of %s2_city.',
      'In September 1408 Thorstein Olafsson and Sigrid Bjornsdottir were married in the stone church of Hvalsey, in '
      'Norse Greenland. It is the last written word of the colony; the couple settled in Iceland, and the farms fell '
      'silent within decades. As the summers cooled and the hay ran short, more and more of their food '
      'came from the sea. Whether cold, trade, disease or the pull of empty farms at home ended Norse Greenland is still argued. '
      'A northern couple now comes to %s2_city.',
      [ev('Marry them in the great church.', **cult('L7')),
       ev('Give them land and a house.', spec=(MERCHANT, 1)),
       ev('Buy their walrus ivory.', **gold('L7'))],
      'A roofless stone church of fitted grey fieldstones beside a cold fjord, a small wedding party in wool cloaks '
      'standing at the door, ice floes on the water. Granite grey, fjord blue, wool brown.')

story('L7', 'during', 'VOW_AGAINST_THE_GLACIER', 'A vow against the glacier',
      '1678, Fiesch and Fieschertal, Valais',
      'the villagers of Fiesch and Fieschertal',
      'Wikipedia "Little Ice Age": farms and villages in the Swiss Alps destroyed by encroaching glaciers during the '
      'mid-17th century; Grindelwald Fluctuation 1560-1630. phys.org (AP, 2009) and swissinfo (fetched): since 1678 '
      'the villagers of Fiesch and Fieschertal vowed to lead virtuous lives and pray against the advancing Aletsch '
      'glacier; a procession on 31 July every year since 1862; in 2009 they sought the pope\'s permission to change the '
      'prayer, because the glacier now retreats. Wikipedia "Aletsch Glacier": lost 3.2 km since 1870.',
      'The villagers of the %s1_civ_adjective city of %s2_city watch the ice come down the valley toward their fields.',
      'In the coldest centuries of the Little Ice Age the glaciers of the Alps pushed down their valleys and buried '
      'farms and villages. In 1678 the people of Fiesch and Fieschertal, below the great Aletsch glacier, made a vow '
      'to lead virtuous lives and pray that the ice come no further, and since 1862 they have also held a yearly procession. The '
      'glacier has since shrunk by kilometres, and in 2009 their descendants asked the pope to let them pray against '
      'its melting instead. The ice is near %s2_city.',
      [ev('Walk in procession and make the vow.', **cult('L7')),
       ev('Move the farms down the valley.', spec=(ENGINEER, 1))],
      'A procession of villagers with a cross and banners climbing a mountain path toward a small chapel, a huge '
      'glacier tongue filling the valley above them. Ice white, larch green, dark wood.')

story('L7', 'after', 'DRY_FOG_OF_1783', 'The dry fog of 1783',
      'June 1783 - 1784, Iceland, England and France',
      'Gilbert White of Selborne and Benjamin Franklin',
      'Wikipedia "Laki": eight months from June 1783; 120 million tonnes of sulfur dioxide; the Laki haze across '
      'Europe; about 20 percent of Iceland\'s people died in the famine; about 23,000 British deaths from the poisoning '
      '(estimate); Gilbert White: "The sun, at noon, looked as blank as a clouded moon"; winter 1783-84 very severe. '
      'Wikipedia "Benjamin Franklin": after Laki and the harsh winter Franklin made observations on the causal link and '
      'wrote about them in a lecture series.',
      'A strange haze hangs over the %s1_civ_adjective city of %s2_city, and no wind will move it.',
      'In June 1783 a fissure called Laki split open in Iceland and poured out lava and poison gas for eight months. '
      'About a fifth of the Icelanders died in the famine that followed. Over Europe hung a dry fog; the naturalist '
      'Gilbert White wrote that the sun at noon looked as blank as a clouded moon. The next winter was bitter, and '
      'Benjamin Franklin, then in France, suggested that the fog and the cold were connected. The haze now lies over '
      '%s2_city.',
      [ev('Ask the learned society to study the fog.', spec=(SCIENTIST, 1)),
       ev('Send relief to the island where the fire broke out.', **cult('L7'))],
      'An English village church and meadow under a strange copper-coloured haze, a pale rust-red sun at noon, a man '
      'in an eighteenth-century coat looking up with a notebook. Rust red, haze yellow, faded green.')

# ------------------------------------------------------------------ W_TAMBORA
story('W_TAMBORA', 'during', 'LAKE_BEHIND_THE_ICE', 'The lake behind the ice',
      '1816-1818, Val de Bagnes, Valais',
      'Ignaz Venetz, engineer, and the people of the valley',
      'Wikipedia "Year Without a Summer": 1816; Tambora April 1815 the main cause; coldest European summers between 1766 '
      'and 2000; in western Switzerland the summers of 1816 and 1817 were so cold that an ice dam formed below the '
      'Gietro Glacier in the Val de Bagnes, creating a lake; despite engineer Ignaz Venetz\'s efforts to drain it, the '
      'ice dam collapsed in June 1818, killing forty people; snow at Albany 6 June 1816.',
      'Engineers of the %s1_civ_adjective city of %s2_city warn of a lake rising behind a wall of ice.',
      'In April 1815 Mount Tambora in the East Indies exploded, and 1816 became the year without a summer: snow fell in '
      'June in New England, and harvests failed across Europe. In the Val de Bagnes in Switzerland the cold summers let '
      'ice from the Gietro glacier dam the valley, and a lake grew behind it. The engineer Ignaz Venetz worked to drain '
      'it, but in June 1818 the dam broke and the flood killed forty people. A lake rises '
      'above %s2_city.',
      [ev('Cut a tunnel through the ice at once.', spec=(ENGINEER, 1)),
       ev('Move the people out of the valley.', **gold('W_TAMBORA'))],
      'A narrow Alpine valley blocked by a jagged wall of glacier ice, a dark lake behind it, workers with lanterns '
      'cutting a tunnel into the ice. Ice blue, lake black, lantern orange.')

story('W_TAMBORA', 'after', 'RUNNING_MACHINE', 'The running machine',
      '12 June 1817, Mannheim, Baden',
      'Karl Drais, forester and inventor',
      'Wikipedia "Karl Drais": first ride with the Laufmaschine on 12 June 1817 from Mannheim to the Schwetzinger '
      'Relaishaus, about 7 km, a little over an hour for the round trip; later banned from pavements in several '
      'countries. Wikipedia "Year Without a Summer": "The lack of oats to feed horses may have inspired ... Drais". '
      'Wikipedia "Dandy horse": deaths of tens of thousands of horses after Tambora; inspired at least in part by the '
      'need for transport without horses; patented in France 1818.',
      'An inventor of the %s1_civ_adjective city of %s2_city shows a wooden machine with two wheels.',
      'On 12 June 1817 the forester Karl Drais rode out of Mannheim on a machine of his own: two wooden wheels in line '
      'and a seat, pushed along by the feet. The ride to a coaching inn and back took him little more than an hour. '
      'After the year without a summer, oats were scarce and many horses had starved or been slaughtered, and some '
      'historians think this set Drais thinking of a carriage without a horse; it remains a guess. An inventor of '
      '%s2_city builds one.',
      [ev('Give the inventor a workshop.', spec=(ENGINEER, 1)),
       ev('Sell the machines to young men of fashion.', **gold('W_TAMBORA'))],
      'A man in a top hat and long coat riding a wooden two-wheeled running machine without pedals along a tree-lined '
      'country road, feet pushing on the ground, a coaching inn ahead. Wood brown, road dust, summer green.')

# ------------------------------------------------------------------ L8 The Modern Warming
story('L8', 'during', 'LAST_FROST_FAIR', 'The last frost fair',
      'February 1814 and after, London',
      'the people of London and the bridge builders',
      'Wikipedia "River Thames frost fairs": 1814 fair from 1 February, four days, an elephant led across below '
      'Blackfriars; printing presses on the ice; the river was wider and slower, impeded by the 19 piers of Old London '
      'Bridge removed in 1831; yet to be embanked; froze less often than legend suggests; 24 freezes 1400-1831. '
      'Wikipedia "Little Ice Age": ended in the latter half of the 19th century.',
      'Old people of the %s1_civ_adjective city of %s2_city remember when the river froze hard enough to dance on.',
      'In February 1814 London held a fair on the frozen Thames for four days; an elephant was led across the ice, and '
      'printers sold verses printed on the river. It was the last. The narrow arches of Old London Bridge, which had '
      'slowed the river enough to let it freeze, were pulled down in 1831, and the winters '
      'grew milder as the Little Ice Age ended. Hard winters and the old bridge had made the ice together. The river of %s2_city '
      'runs free.',
      [ev('Hold a summer fair on the river bank.', **cult('L8')),
       ev('Rebuild the bridge with wide arches for the ships.', **gold('L8'))],
      'A frozen river in a city of church spires, crowds among tents and booths on the ice, an elephant led across '
      'by a keeper, an old bridge of many narrow arches in the background. Ice white, tent stripes, smoky sky.')

story('L8', 'during', 'STAIRS_TO_THE_ICE', 'The stairs to the ice',
      '1863 to the 2020s, the Mer de Glace, Chamonix',
      'the people of Chamonix and the diggers of the ice cave',
      'Wikipedia "Mer de Glace ice cave": dug every year since the middle of the 19th century because the glacier flows; '
      'first cave April-June 1863 at the glacier foot (Glacier des Bois); rapid retreat, from 1872 dug in the Bossons '
      'glacier; from 1946 dug below the Montenvers viewpoint; ice level fairly stable in the first forty years, rapid '
      'melt from 1983 mainly due to a 1.5 C rise in summer temperatures; about a hundred metres of thickness lost; '
      'staircase 580 steps by the early 2020s; a new site is sought. Wikipedia "Mer de Glace": maximum extent mid-19th '
      'century; 1939-2001 surface lowered 30 cm a year on average.',
      'Guides of the %s1_civ_adjective city of %s2_city add more steps to the path down to the shrinking ice.',
      'Since 1863 the people of Chamonix have dug a cave into the ice for visitors, anew each year because the ice '
      'flows. The first lay at the foot of the Mer de Glace in the valley; within ten years the glacier had drawn '
      'back so far that the cave moved to another. From 1946 it was dug in the Mer de Glace again, below the '
      'Montenvers viewpoint, and for forty years the ice held its level. From 1983 it melted fast, mainly because '
      'summers had grown warmer: it lost about a hundred metres of thickness, and the stairs down grew to 580 steps. '
      'The guides of %s2_city count their own steps.',
      [ev('Build a longer stair and charge the visitors.', **gold('L8')),
       ev('Measure the ice every year.', spec=(SCIENTIST, 1)),
       ev('Hang the old pictures of the glacier in the hall.', **cult('L8'))],
      'A long steel staircase climbing down a bare grey rock wall to a dirty, shrunken glacier far below, painted marks '
      'on the rock showing where the ice once reached, a cave mouth cut into the ice, visitors on the steps. Rock grey, '
      'ice blue, steel.')

story('L8', 'after', 'RETURN_OF_THE_GLACIERS', 'The return of the deadly glaciers',
      '1938, London',
      'Guy Stewart Callendar, steam engineer',
      'Wikipedia "Guy Stewart Callendar": steam engineer and amateur climatologist; in 1938 compiled temperature records '
      'from the 19th century on and showed that land temperatures had risen over the previous fifty years, explained '
      'by the increase in carbon dioxide; climate sensitivity 2 C; met with scepticism (Sir George Simpson thought it '
      'a coincidence); thought warming beneficial, delaying a "return of the deadly glaciers".',
      'A clerk of the %s1_civ_adjective city of %s2_city has added up a hundred years of thermometer readings.',
      'In 1938 Guy Callendar, an engineer who studied steam for a living, gathered temperature records back to the '
      'nineteenth century and found that the land had grown warmer over fifty years. He blamed the carbon dioxide that '
      'people were adding to the air. His findings met with scepticism; a leading meteorologist called them a coincidence. Callendar himself welcomed '
      'the warming, which would delay, he wrote, the return of the deadly glaciers. A clerk in %s2_city has done the '
      'same sums.',
      [ev('Keep the weather stations running.', spec=(SCIENTIST, 1)),
       ev('Print the sums in the almanac.', **gold('L8'))],
      'A 1930s study with a desk covered in ledgers and hand-drawn graphs of temperature rising, a slide rule and a '
      'desk lamp; through the window factory chimneys smoking. Lamp yellow, ink blue, smoky grey.')


# ====================================================================================== DATA: the buildables
GP_ENG, GP_MER, GP_SCI, GP_ART = 'UNIT_GREAT_ENGINEER', 'UNIT_MERCHANT', 'UNIT_SCIENTIST', 'UNIT_ARTIST'


def mark(kind, state):
    return 'BUILDING_HZ_MARK_%s_%s' % (kind, state)


# key, name, cls WW | NW | REG, tech, gate: (op, [(kind, state)]) kind EPOCH (while it lasts) | SEEN (because it
# happened); effects as in KB's generator
ITEMS = [
    dict(key='HZ_NILOMETER_OF_RODA', name='Nilometer of Roda', cls='WW', tech='TECH_SURVEYING',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_GOLD', 4)], gate=('and', [('SEEN', 'L2')]),
         river=True, riverplot=(1, 0, 0), commerce=(6, 3, 0, 0), ints=[('iFoodKept', 10)], gp=(GP_SCI, 2),
         effect='river plots +1 food, gold 6, research 3, 10 percent food kept, Great Scientist 2; river'),
    dict(key='HZ_TEMPLE_OF_RAMESSES_III', name='Temple of Ramesses III', cls='WW', tech='TECH_HZ_HISTORIOGRAPHY',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 7), ('FLAVOR_MILITARY', 4)], gate=('and', [('SEEN', 'L3')]),
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2), ('iMilitaryProductionModifier', 15)], gp=(GP_ART, 2),
         effect='culture 8, +2 happiness, +15 percent military production, Great Artist 2'),
    dict(key='HZ_VIA_CLAUDIA_AUGUSTA', name='Via Claudia Augusta', cls='WW', tech='TECH_ROAD_BUILDING',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 7), ('FLAVOR_PRODUCTION', 3)], gate=('and', [('SEEN', 'L4')]),
         commerce=(6, 0, 0, 0), ymod=(0, 10, 0), ints=[('iTradeRoutes', 2)], gp=(GP_MER, 2),
         effect='+2 trade routes, gold 6, +10 percent production, Great Merchant 2'),
    dict(key='HZ_NORTHERN_VINEYARD', name='Northern Vineyard', cls='REG', tech='TECH_CALENDAR',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 3), ('FLAVOR_CULTURE', 2)],
         gate=('or', [('EPOCH', 'L4'), ('EPOCH', 'L6')]),
         commerce=(2, 0, 1, 0), ints=[('iHappiness', 1)],
         effect='+1 happiness, gold 2, culture 1 (ordinary building; only while a warm epoch lasts)'),
    dict(key='HZ_BRATTAHLID', name='Brattahlid', cls='WW', tech='TECH_HZ_THING_ASSEMBLIES',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 7), ('FLAVOR_CULTURE', 3)], gate=('and', [('SEEN', 'L6')]),
         yields=(2, 0, 0), tyc=[(['TERRAIN_TUNDRA', 'TERRAIN_TAIGA'], (1, 0, 0))], commerce=(0, 0, 3, 0),
         ints=[('iHealth', 2)],
         effect='food 2, Tundra and Taiga +1 food, +2 health, culture 3'),
    dict(key='HZ_LANSE_AUX_MEADOWS', name="L'Anse aux Meadows", cls='WW', tech='TECH_RUDDER',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 5), ('FLAVOR_MILITARY', 3)], gate=('and', [('SEEN', 'L6')]),
         water=True, commerce=(3, 5, 3, 0), domprod=[('DOMAIN_SEA', 25)], gp=(GP_SCI, 2),
         effect='ships built 25 percent faster, research 5, gold 3, culture 3, Great Scientist 2; coast'),
    dict(key='HZ_FROST_FAIR', name='Frost Fair', cls='REG', tech='TECH_HZ_TRADE_FAIRS',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 3), ('FLAVOR_CULTURE', 2)], gate=('and', [('EPOCH', 'L7')]),
         river=True, commerce=(3, 0, 1, 0), ints=[('iHappiness', 2)],
         effect='+2 happiness, gold 3, culture 1; river (ordinary building; only while the Little Ice Age lasts)'),
    dict(key='HZ_HUNTERS_IN_THE_SNOW', name='The Hunters in the Snow', cls='WW', tech='TECH_OIL_PAINTING',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 9)], gate=('and', [('SEEN', 'L7')]),
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 1)], gp=(GP_ART, 3),
         effect='culture 8, +1 happiness, Great Artist 3'),
    dict(key='HZ_ICE_PALACE', name='Ice Palace of Saint Petersburg', cls='WW', tech='TECH_DIVINE_RIGHT',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_SCIENCE', 3)], gate=('and', [('SEEN', 'L7')]),
         commerce=(2, 2, 4, 0), ints=[('iHappiness', 2)], gp=(GP_ENG, 2),
         effect='+2 happiness, culture 4, gold 2, research 2, Great Engineer 2'),
    dict(key='HZ_SUMMIT_STATION', name='Summit Station', cls='WW', tech='TECH_CLIMATE_MODELS',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 9)], gate=('and', [('SEEN', 'W_SAMALAS')]),
         commerce=(0, 30, 0, 0), cmod=(0, 20, 0, 0), gp=(GP_SCI, 3),
         effect='research 30 +20 percent, Great Scientist 3'),
    dict(key='HZ_HOHENHEIM_ACADEMY', name='Hohenheim Academy', cls='NW', tech='TECH_HZ_RESEARCH_UNIVERSITIES',
         adv='ADVISOR_GROWTH', flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_SCIENCE', 4)], gate=('and', [('SEEN', 'W_TAMBORA')]),
         ymod=(10, 0, 0), commerce=(0, 3, 0, 0), ints=[('iWorkerSpeedModifier', 10), ('iFoodKept', 10)],
         gp=(GP_SCI, 2),
         effect='+10 percent food, 10 percent food kept, research 3, workers 10 percent faster (all cities), '
                'Great Scientist 2'),
    dict(key='HZ_GLACIER_SURVEY', name='Glacier Survey', cls='NW', tech='TECH_PHOTOGRAPHY',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 7), ('FLAVOR_GROWTH', 2)], gate=('and', [('SEEN', 'L8')]),
         commerce=(0, 4, 0, 0), cmod=(0, 5, 0, 0), tyc=[(['TERRAIN_ICE', 'TERRAIN_TUNDRA'], (0, 0, 1))],
         gp=(GP_SCI, 2),
         effect='research 4 +5 percent, Ice and Tundra +1 commerce, Great Scientist 2'),
]

# pedia (60-120 words) and strategy (no numbers); sources in factcheck_YA.md
T = {}
T['HZ_NILOMETER_OF_RODA'] = (
    "At the southern tip of Roda Island in Cairo a marked stone column stands in a well that fills from the Nile. A "
    "nilometer was first built there in 715 under the Umayyad caliph Sulayman; the one that stands today was built in "
    "861 for the Abbasid caliph al-Mutawakkil under the eye of the astronomer al-Farghani, known in Europe as "
    "Alfraganus. Its readings decided how good the year's flood would be, and so how much tax the land could pay. Too "
    "little water meant famine, too much washed away the dykes: the records of 622 to 999 show a flood that fell short "
    "of hopes in more than one year in four.",
    "A gauge for the river that feeds a nation: more food from the river plots, gold, research and part of the harvest "
    "kept. The city must stand on a river, and the world must once have known the Great Drought.")
T['HZ_TEMPLE_OF_RAMESSES_III'] = (
    "Medinet Habu, on the west bank of the Nile at Thebes, is the mortuary temple of Ramesses III, who reigned about "
    "1186 to 1155 BC. Its walls carry more than 7,000 square metres of reliefs, and the most famous of them tell of the "
    "eighth year of his reign: foreign countries made a conspiracy in their islands, no land could stand before their "
    "arms, from Hatti onward, and they came toward Egypt, until the king defeated them in the Delta. These Sea Peoples "
    "are the best known image of the end of the Bronze Age. Drought, hunger, earthquakes and war are all named as "
    "causes; the temple shows only the war.",
    "The great record of the age of collapse: culture, happiness and Great Artist points, and the city's armies are "
    "trained faster. Only once the Bronze Age Crisis has struck the world.")
T['HZ_VIA_CLAUDIA_AUGUSTA'] = (
    "In 15 BC Augustus ordered his stepson Drusus to improve the passage through the Alps, to tighten Rome's hold on "
    "Raetia and Noricum. Drusus' son, the emperor Claudius, finished the work in AD 46 or 47 and gave the road his "
    "name: a pack trail turned into a road for wheeled traffic, from the Po valley by Trento and Bolzano over the "
    "Reschen Pass and down the valleys of the Inn and the Lech to Augsburg and the Danube frontier. Two milestones "
    "survive, at Rabland near Merano and at Cesiomaggiore. It was built in the mild centuries that climate scientists "
    "now call the Roman Warm Period.",
    "A road over the mountains, opened in a mild age: trade routes, gold, production and Great Merchant points. It "
    "can be built once the world has known the Roman Optimum.")
T['HZ_NORTHERN_VINEYARD'] = (
    "The Romans brought winemaking to Britain in a period with a relatively warm climate, and their vineyards reached "
    "as far north as Northamptonshire and Lincolnshire. Winemaking lasted into Norman times, in the mild centuries now "
    "called the Medieval Warm Period: the Domesday Book of 1086 names more than forty vineyards, much of their wine for "
    "the Eucharist. Later the English drank the claret of Bordeaux, ruled for centuries by their own kings, and the "
    "northern vineyards dwindled. A vineyard at the edge of the "
    "grape's range is a bet on the weather: in warm centuries it pays, in cold ones the frost takes the harvest.",
    "Wine at the edge of the world: a little happiness, gold and culture. It can only be planted while a warm epoch, "
    "the Roman Optimum or the Medieval Warmth, lasts; work unfinished when the epoch ends stops and waits, and a "
    "finished vineyard stays.")
T['HZ_BRATTAHLID'] = (
    "Brattahlid, the steep slope, was the farm of Erik the Red at the head of Eriksfjord in the Eastern Settlement of "
    "Norse Greenland, founded toward the end of the tenth century. Sheltered from the cold fogs of the outer coast, it "
    "still has some of the best farmland in Greenland, and Erik's descendants lived there until about the middle of the "
    "fifteenth century. In 1961 builders of a school found the remains of a tiny church of wood and turf, perhaps the "
    "first church in the Americas, called after Erik's wife Thjodhild, with 144 graves around it. The site is part of "
    "the World Heritage of Kujataa since 2017.",
    "A farm at the edge of the ice: food, health and culture, and the cold lands near the city yield more. It can "
    "be built once the world has known the Medieval Warmth.")
T['HZ_LANSE_AUX_MEADOWS'] = (
    "On the northern tip of Newfoundland lie the remains of eight Norse buildings of sod over wooden frames, found in "
    "the 1960s, with more than 800 Norse objects and traces of iron working. It is the only undisputed site of Norse "
    "America outside Greenland, a base camp for voyages further south: butternuts in its bog show they reached the lands of wild grapes. "
    "In 2021 scientists dated it to the year: a sudden burst of radiocarbon in the air in 993 left its mark in tree "
    "rings, and counting rings from it showed wood was cut there in 1021. It is a World Heritage Site since 1978.",
    "The furthest voyage of a warm age: ships are built faster, with research, gold, culture and Great Scientist "
    "points. The city must be on the coast, and it can be built once the world has known the "
    "Medieval Warmth.")
T['HZ_FROST_FAIR'] = (
    "In the hardest winters of the Little Ice Age the Thames froze at London, slowed by the many piers of the old "
    "bridge, and the city held a fair on the ice. The greatest came in the Great Frost of 1683 to 1684, when the river "
    "was frozen for two months: coaches drove on the ice, there were horse races, puppet plays, skating and stalls, and "
    "the diarist John Evelyn called it a carnival on the water. A printer sold cards printed on the Thames with the "
    "buyer's name; King Charles II bought one. Evelyn also wrote of fuel so dear that great collections were needed "
    "to keep the poor alive.",
    "A fair on the frozen river: happiness, gold and a little culture. The city must stand on a river, and it can only "
    "be set up while the Little Ice Age lasts; work unfinished when the epoch ends stops and waits, and a finished "
    "fair stays.")
T['HZ_HUNTERS_IN_THE_SNOW'] = (
    "Pieter Bruegel the Elder painted The Hunters in the Snow in 1565, one of a series of the times of the year of "
    "which five survive. Three hunters with lean dogs trudge home through deep snow with a single fox; below them "
    "skaters play on frozen ponds, a mill wheel stands frozen stiff, and crows sit in the bare trees. Bruegel painted it "
    "as the long hard winters of the Little Ice Age were beginning, and it has become the picture of that age, though "
    "it belongs to a cycle of the months, not to the weather of one year. It hangs in the Kunsthistorisches "
    "Museum in Vienna.",
    "The picture of a cold age: much culture, happiness and Great Artist points. It can be built once the world "
    "has known the Little Ice Age.")
T['HZ_ICE_PALACE'] = (
    "In the bitterly cold winter of 1739 to 1740 the Empress Anna of Russia had a palace built of ice at Saint "
    "Petersburg, to celebrate Russia's victory over the Ottoman Empire. The architect Pyotr Yeropkin designed it, "
    "and the scientist Georg Wolfgang Krafft, who supervised the work, left a detailed description. Great blocks of "
    "ice were joined with water; ice trees with ice birds stood in the garden, guns of ice before the front, an ice "
    "elephant, and inside even the bed was ice. The festivities included a cruel mock wedding of two court jesters. "
    "The empress died the next year, and the palace did not survive the next summer.",
    "A palace from a cold age: much happiness, culture, gold, research and Great Engineer points. It can be "
    "built once the world has known the Little Ice Age.")
T['HZ_SUMMIT_STATION'] = (
    "Summit Station stands at 3,216 metres near the highest point of the Greenland ice sheet. It was set up in April "
    "1989 for the second Greenland Ice Sheet Project, whose drill reached bedrock on 1 July 1993: a core of ice 3,053 "
    "metres long, at the time the deepest recovered anywhere, laid down snowfall by snowfall. Each layer keeps a little of the "
    "air and dust of its year, and the acid of great eruptions; in 1980 an earlier Greenland core, from Crete station, "
    "had shown the mark of a mystery eruption of about 1257. Summit is now staffed all year as a climate observatory.",
    "The archive in the ice: much research and Great Scientist points. Only once the winter of Samalas has struck the "
    "world.")
T['HZ_HOHENHEIM_ACADEMY'] = (
    "The eruption of Mount Tambora in 1815 brought the year without a summer, and the kingdom of Wurttemberg suffered "
    "famine. In 1818 King William I founded an agricultural academy at Hohenheim, near Stuttgart, to improve the "
    "nourishment of his people through teaching, experiment and example. It opened in Hohenheim Palace with 18 "
    "students and three professors, under its first director Johann Nepomuk Schwerz. The same year the first agricultural "
    "festival was held at Cannstatt, a celebration of farming after the famine. The academy grew into the University of Hohenheim, "
    "Stuttgart's oldest university, still famous for its agricultural science.",
    "A school born of a famine: more food and part of the harvest kept, research, Great Scientist points, and workers "
    "of the whole empire work faster. Only once the winter of Tambora has struck the world.")
T['HZ_GLACIER_SURVEY'] = (
    "When the Little Ice Age ended, about 1850, the glaciers of the Alps began to shrink, and people began to measure "
    "them. The Rhone Glacier, easy to reach from the Furka road, has been observed since the nineteenth century; in the "
    "last 120 years it has retreated about 1,300 metres and since 1850 lost about 60 percent of its volume. Glaciers "
    "retreated worldwide until about 1940, paused, and since 1980 have shrunk ever faster; some scientists think soot "
    "from industry darkened the Alpine ice and started the retreat early. The World Glacier Monitoring Service in "
    "Zurich now collects such measurements from across the world.",
    "Measuring the retreat of the ice: research, Great Scientist points and more commerce from ice and tundra near the "
    "city. It can be founded once the Modern Warming has "
    "begun.")

# art: (icon brief, splash brief or '' for ordinary buildings, palette)
A = {}
A['HZ_NILOMETER_OF_RODA'] = (
    "A tall marble column marked with lines standing in a square stone well with steps down to water.",
    "Inside a square stone well open to the sky on an island in a broad river, a tall octagonal marble column marked "
    "with measuring lines rising from green water; stone stairs down the walls; a small domed pavilion above and palms "
    "outside.", "Nile green, marble white and sandstone; calm, exact.")
A['HZ_TEMPLE_OF_RAMESSES_III'] = (
    "A massive temple gate tower with carved battle reliefs of ships.",
    "A huge Egyptian temple with a towering gateway, its walls covered in carved reliefs of a sea battle with ships "
    "and warriors; a great mud-brick enclosure wall; desert cliffs of Thebes behind under a clear sky.",
    "Sandstone gold, relief shadow and pale blue sky; monumental.")
A['HZ_VIA_CLAUDIA_AUGUSTA'] = (
    "A paved Roman road with a milestone climbing to a mountain pass.",
    "A paved Roman road winding up through larch woods to a high Alpine pass with small grey glaciers far above, a "
    "stone milestone at the roadside, an ox cart and soldiers on the road, a lake in the valley below.",
    "Stone grey, larch green and sky blue; purposeful.")
A['HZ_NORTHERN_VINEYARD'] = (
    "Rows of grapevines on a gentle green hillside under a cloudy northern sky.", "",
    "Vine green, grape purple and grey sky.")
A['HZ_BRATTAHLID'] = (
    "A small turf church beside a long turf farmhouse on a green fjord slope.",
    "A green slope above a calm fjord with icebergs, a long stone-and-turf Norse farmhouse, a tiny turf church with a "
    "wooden gable, cattle and sheep grazing, a Norse ship on the shore and an ice cap on the far mountains.",
    "Grass green, fjord blue and turf brown; hardy, hopeful.")
A['HZ_LANSE_AUX_MEADOWS'] = (
    "Low sod houses beside a grassy bay with a Norse ship.",
    "Low grass-covered sod houses on a meadow beside a cold grey-blue bay, a Norse ship with a square sail drawn up "
    "on the beach, men repairing it, smoke from a small forge, dark spruce forest behind.",
    "Meadow green, sea grey and sod brown; remote.")
A['HZ_FROST_FAIR'] = (
    "Striped booths and skaters on a frozen river below a bridge of many arches.", "",
    "Ice white, tent red and smoky grey.")
A['HZ_HUNTERS_IN_THE_SNOW'] = (
    "Three hunters with dogs on a snowy hill above frozen ponds.",
    "A wintry landscape seen from a snowy hilltop: hunters with lean dogs walking past bare trees with crows, below "
    "them a village with frozen ponds full of tiny skaters, a frozen mill wheel and jagged snowy peaks far away.",
    "Snow white, ice green-grey and dark brown; quiet, cold.")
A['HZ_ICE_PALACE'] = (
    "A small palace of translucent blue ice blocks with an ice elephant.",
    "A palace built entirely of translucent blue-white ice blocks on a frozen river at dusk, lit from within by "
    "candles, ice trees and an ice elephant in front, ice cannon at the gate, crowds in fur coats and a city of domes "
    "behind.", "Ice blue, candle gold and dusk violet; dazzling.")
A['HZ_SUMMIT_STATION'] = (
    "A small research station on a flat white ice sheet with a drill tower.",
    "A cluster of research buildings and a tall drilling tent on an endless flat white ice sheet under a low sun, "
    "scientists lifting a long cylinder of ice from a drill, a ski aircraft parked nearby.",
    "Snow white, low-sun orange and polar blue; patient.")
A['HZ_HOHENHEIM_ACADEMY'] = (
    "A palace front with fields and a plough in the foreground.",
    "A long baroque palace front with students in nineteenth-century coats, demonstration fields of grain and potatoes "
    "laid out before it in neat plots, a new iron plough, and teachers showing seeds.",
    "Palace cream, field green and coat brown; hopeful.")
A['HZ_GLACIER_SURVEY'] = (
    "A surveyor's tripod before a shrinking glacier tongue.",
    "A surveyor with a theodolite on a tripod and an assistant with a camera on a rocky moraine, in front of a "
    "retreating glacier tongue with marker stakes showing where the ice reached in earlier years.",
    "Rock grey, ice blue and brass; careful.")

PLACE = {
    'HZ_NILOMETER_OF_RODA': 'Roda Island, Cairo, Egypt', 'HZ_TEMPLE_OF_RAMESSES_III': 'Thebes (Luxor), Egypt',
    'HZ_VIA_CLAUDIA_AUGUSTA': 'Po valley to Augsburg over the Reschen Pass', 'HZ_NORTHERN_VINEYARD': 'England',
    'HZ_BRATTAHLID': 'Qassiarsuk, Greenland', 'HZ_LANSE_AUX_MEADOWS': 'Newfoundland, Canada',
    'HZ_FROST_FAIR': 'London, England', 'HZ_HUNTERS_IN_THE_SNOW': 'Vienna (Kunsthistorisches Museum)',
    'HZ_ICE_PALACE': 'Saint Petersburg, Russia', 'HZ_SUMMIT_STATION': 'Greenland ice sheet',
    'HZ_HOHENHEIM_ACADEMY': 'Stuttgart, Germany', 'HZ_GLACIER_SURVEY': 'Rhone Glacier and Zurich, Switzerland',
}


# ====================================================================================== helpers
def resolve(tech):
    """(live column, era, cost column, source) of a technology"""
    info = REFS['techs'][tech]
    if tech in COSTCOL:
        return info['gx'], info['era'], COSTCOL[tech], 'live'
    p = PLAN12.get(tech)
    if p and p.get('cost_col'):
        return info['gx'], info['era'], int(float(p['cost_col'])), 'plan r%s' % p.get('round', '')
    raise KeyError('no cost column for %s' % tech)


ORDER = WR.schema_order()
SCHEMA_ALIAS = {'TerrainYieldChanges': 'TerrainYieldChange'}


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals, ind=3):
    return ['\t' * ind + '<%s>' % tag] + [tagline(ind + 1, child, v) for v in trim(vals)] + ['\t' * ind + '</%s>' % tag]


def sort_schema(key, S):
    tags = [s[0] for s in S]
    missing = [g for g in tags if SCHEMA_ALIAS.get(g, g) not in ORDER]
    assert not missing, (key, missing)
    assert len(tags) == len(set(tags)), (key, tags)
    keys = dict((g, float(ORDER.index(SCHEMA_ALIAS.get(g, g)))) for g in tags)
    S.sort(key=lambda s: keys[s[0]])
    return S


def gate_types(b):
    return [mark(k, s) for k, s in b['gate'][1]]


def building_xml(b):
    t = 'BUILDING_' + b['key']
    x, era, cc, src = resolve(b['tech'])
    b['_x'], b['_era'], b['_cc'], b['_src'] = x, era, cc, src
    cls = b['cls']
    b['cost'] = RULES[cc][cls]
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    def blist(tag, child, vals):
        S.append((tag, ['\t\t\t<%s>' % tag] + [tagline(4, child, v) for v in vals] + ['\t\t\t</%s>' % tag]))

    if cls == 'WW':
        one('iMaxGlobalInstances', 1)
    elif cls == 'NW':
        one('iMaxPlayerInstances', 1)
    blist('MapCategoryTypes', 'MapCategoryType', EARTH)
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Help', 'TXT_KEY_' + t + '_HELP')      # decision 22: the two EPOCH buildings say what happens at its end
    if cls != 'REG':
        one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('fVisibilityPriority', 1)
    one('PrereqTech', b['tech'])
    op = b['gate'][0]
    blist('PrereqInCityBuildings' if op == 'and' else 'PrereqOrBuildings', 'BuildingType', gate_types(b))
    if b.get('river'):
        one('bRiver', 1)
    if b.get('water'):
        one('bWater', 1)
        one('iMinAreaSize', 10)
    one('iCost', b['cost'])
    ratings = {'WW': (2, 0, 1, 2), 'NW': (1, 0, 0, 1), 'REG': (1, 1, 1, 1)}[cls]
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), ratings):
        one(nm, v)
    one('iHurryCostModifier', 100)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('riverplot'):
        S.append(('RiverPlotYieldChanges', vec('RiverPlotYieldChanges', 'iYield', b['riverplot'])))
    if b.get('tyc'):
        L = ['\t\t\t<TerrainYieldChanges>']
        for terrains, ys in b['tyc']:
            for tr in terrains:
                L += ['\t\t\t\t<TerrainYieldChange>', tagline(5, 'TerrainType', tr)]
                L += vec('YieldChanges', 'iYield', ys, 5)
                L += ['\t\t\t\t</TerrainYieldChange>']
        S.append(('TerrainYieldChanges', L + ['\t\t\t</TerrainYieldChanges>']))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if cls == 'WW' and b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('domprod'):
        L = ['\t\t\t<DomainProductionModifiers>']
        for d, n in b['domprod']:
            L += ['\t\t\t\t<DomainProductionModifier>', tagline(5, 'DomainType', d),
                  tagline(5, 'iProductionModifier', n), '\t\t\t\t</DomainProductionModifier>']
        S.append(('DomainProductionModifiers', L + ['\t\t\t</DomainProductionModifiers>']))
    if b.get('gp'):
        one('GreatPeopleUnitType', b['gp'][0])
        one('iGreatPeopleRateChange', b['gp'][1])
    one('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[cls])
    L = ['\t\t\t<Flavors>']
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    if cls == 'WW':
        one('iConquestProb', 100)
        one('bNukeImmune', 1)
    elif cls == 'NW':
        one('bNeverCapture', 1)
    else:
        one('iConquestProb', 75)
    sort_schema(b['key'], S)
    L = ['\t\t<!-- YA: %s (%s; gate %s %s) -->' % (b['name'], cls, op.upper(), ' + '.join(gate_types(b))),
         '\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(b, lines):
    el = ET.fromstring('\n'.join(l for l in lines if not l.strip().startswith('<!--')))
    k = WR.kids(el)
    e = WR.era_index(b['_era'])
    v, parts = WR.value(k, e)
    tgt = TARGETS.get(b['_era'], 0.0)
    return v, tgt, 1000.0 * v / b['cost']


def help_line(b):
    parts = []
    for kind, s in b['gate'][1]:
        if kind == 'EPOCH':
            parts.append('while %s lasts' % STATES[s][0])
        else:
            parts.append('once the world has known %s' % STATES[s][0])
    s = 'Can only be built %s.' % ' or '.join(parts)
    if b['gate'][1][0][0] == 'EPOCH':
        s += ' Work still unfinished when the epoch ends stops and waits; once built it stays.'
    return s


# ====================================================================================== story emitters
def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_%s_%s' % (BATCH, s['state'], s['name'])


def etype(s, i):
    return 'EVENT_HZ_%s_%s_%s_%d' % (BATCH, s['state'], s['name'], i)


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_%s_%s_%s' % (BATCH, s['state'], s['name'])


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_%s_%s_1' % (BATCH, s['state'], s['name'])


def k_desc(s, i):
    return 'TXT_KEY_EVENT_HZ_%s_%s_%s_%d' % (BATCH, s['state'], s['name'], i)


def art_id(s):
    return 'hz_ya_%s' % s['name'].lower()


def obsolete(s):
    n = s['era'] + 2
    return [GATEWAYS[n]] if n < len(GATEWAYS) else []


def emit_trigger(s):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(s))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(s))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(s))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(s))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % WEIGHT)
    a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % MIN_POP[s['era']])
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    a('\t\t\t</Events>')
    obs = obsolete(s)
    if obs:
        a('\t\t\t<ObsoleteTechs>')
        for x in obs:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t\t<PythonCanDo>%s</PythonCanDo>' % HOOK)
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(s, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(s, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(s, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('spec'):
        sp, n = e['spec']
        a('\t\t\t<FreeSpecialistCounts>')
        a('\t\t\t\t<FreeSpecialistCount>')
        a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
        a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
        a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')
    return L


def story_texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news', s))
        out.append((k_text(s), s['text'], 'body', s))
        for i, e in enumerate(s['events'], 1):
            out.append((k_desc(s, i), e['desc'], 'button', s))
    return out


def describe(e):
    parts = []
    if e.get('gold'):
        parts.append('gold %d-%d' % (e['gold'], e['gold'] + (e.get('rgold') or 0)))
    if e.get('culture'):
        parts.append('%d culture' % e['culture'])
    if e.get('spec'):
        sp = e['spec'][0].replace('SPECIALIST_', '').title()
        parts.append('free %s (%s)' % (sp, 'production' if e['spec'][0] == ENGINEER else 'great people points'))
    return ', '.join(parts) or 'nothing'


def kind_of(e):
    if e.get('culture'):
        return 'culture'
    if e.get('spec'):
        return e['spec'][0]
    if e.get('gold'):
        return 'gold'
    return 'nothing'


def is_free(e):
    return not e.get('culture') and all((e.get(k) or 0) >= 0 for k in ('gold', 'rgold'))


def words(x):
    return len(x.split())


def clean(x):
    return x.replace('\t', ' ').replace('\n', ' ')


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


# ====================================================================================== order and ranks
STORIES.sort(key=lambda s: (STATE_ORDER.index(s['state']), 0 if s['phase'] == 'during' else 1))
_rank = {}
for _s in STORIES:
    _s['rank'] = _rank.get(_s['state'], 0)
    _rank[_s['state']] = _s['rank'] + 1


# ====================================================================================== build
def build():
    gen = 'Generated by HorizonsDev/staging/YA/_work/gen_ya.py - do not edit by hand.'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch YA (round 13 "Deep Time", Act II "The Long Seasons"): thirty true stories of '
            'the climate epochs. iWeight -1; each is gated and paced by the PythonCanDo hook %s of batch DT (world '
            'state, phase, rank: stories_YA.tsv). No technology, no plot condition. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch YA (round 13): the choices of each story (city effects on the picked city; at '
           'least one costs nothing). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- YA %s %s rank %d: %s -->' % (s['state'], s['phase'], s['rank'], s['title'])
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    bxml = []
    texts = [(k, v) for k, v, _, _ in story_texts()]
    for b in ITEMS:
        lines = building_xml(b)
        bxml += lines
        b['_value'], b['_target'], b['_per'] = value_of(b, lines[1:])
        t = 'TXT_KEY_BUILDING_' + b['key']
        texts += [(t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])]
        b['_help'] = help_line(b)
        texts.append((t + '_HELP', b['_help']))
    nww = sum(1 for b in ITEMS if b['cls'] == 'WW')
    nnw = sum(1 for b in ITEMS if b['cls'] == 'NW')
    bfile = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch YA (round 13 "Deep Time", Act II): %d World Wonders, %d National Wonders and '
             '%d ordinary buildings, each gated on a marker of batch DT (BUILDING_HZ_MARK_EPOCH_<state> while the epoch '
             'lasts, BUILDING_HZ_MARK_SEEN_<state> once it has happened). %s -->'
             % (nww, nnw, len(ITEMS) - nww - nnw, gen),
             '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    bfile += bxml + ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons batch YA (round 13): texts of the stories and the epoch builds. %s -->' % gen,
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in texts:
        tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx.append('</Civ4GameText>')
    return trig, evs, bfile, tx, texts


def art_rows():
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s; 256x256)\t%s No text, no portrait of a real person.'
                   % (art_id(s), s['title'], ttype(s), s['art']))
    for b in ITEMS:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        pre = '%s; %s; ' % (b['_era'].replace('C2C_ERA_', '').title(), PLACE[b['key']])
        art.append('\t'.join((i, 'icon', b['name'], pre + icon + ' ' + pal +
                              ' Button icon 64 x 64: one bold silhouette, readable at 64 px; no text.')))
        if b['cls'] != 'REG':
            kind = 'World Wonder' if b['cls'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', b['name'], pre + splash + ' ' + pal +
                                  ' %s splash 720 x 480; no readable text, no portrait of a real person.' % kind)))
    return art


def markers_rows():
    need = {}
    for b in ITEMS:
        for kind, s in b['gate'][1]:
            need.setdefault((kind, s), []).append(b['name'])
    L = ['marker_type\tkind\tstate\tstate_name\trule\trequired_by']
    for (kind, s) in sorted(need, key=lambda x: (STATE_ORDER.index(x[1]), x[0])):
        rule = ('in every city while the state lasts (granted at its start and in new / acquired cities, withdrawn at '
                'its end)' if kind == 'EPOCH' else
                'in every city from the start of the state for the rest of the game (also when the state was marked '
                'past at activation)')
        L.append('\t'.join((mark(kind, s), kind, s, STATES[s][0], rule, ', '.join(need[(kind, s)]))))
    return L


def stories_rows():
    L = ['trigger\tstate\tphase\trank']
    for s in STORIES:
        L.append('%s\t%s\t%s\t%d' % (ttype(s), s['state'], s['phase'], s['rank']))
    return L


def table_rows():
    L = ['kind\ttype\tstate\tphase_or_gate\trank\ttitle_or_name\tdate_and_place\tpeople\tchoices_or_effect\t'
         'words\tcol\tcost\tvalue_per1000\tera_median\tsource']
    for s in STORIES:
        ch = ' / '.join('%s%s (%s)' % ('*' if is_free(e) else '', e['desc'], describe(e)) for e in s['events'])
        L.append('\t'.join(clean(str(x)) for x in (
            'story', ttype(s), s['state'], s['phase'], s['rank'], s['title'], s['date_place'], s['people'], ch,
            words(s['text']), '-', '-', '-', '-', s['source'])))
    for b in ITEMS:
        L.append('\t'.join(clean(str(x)) for x in (
            b['cls'], 'BUILDING_' + b['key'], '+'.join(s for _, s in b['gate'][1]),
            b['gate'][0].upper() + ' ' + ' '.join(gate_types(b)), '-', b['name'], PLACE[b['key']], '-', b['effect'],
            words(T[b['key']][0]), b['_x'], b['cost'], '%.2f' % b['_per'], '%.2f' % b['_target'],
            'factcheck_YA.md')))
    return L


# ====================================================================================== checks
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (60, 120)


def check(texts):
    errs, warns = [], []
    seen = set()
    kinds = dict((k, kind) for k, _, kind, _ in story_texts())
    for k, v in texts:
        if k in seen:
            errs.append('text key %s twice' % k)
        seen.add(k)
        if k in LIVE_KEYS:
            errs.append('text key %s exists live' % k)
        try:
            v.encode('ascii')
        except UnicodeEncodeError:
            errs.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in v:
                errs.append('%s: forbidden character %r' % (k, ch))
        if '%' in PLACEHOLDER.sub('', v):
            errs.append('%s: bare percent sign' % k)
        if '  ' in v or v != v.strip() or '--' in v:
            errs.append('%s: stray whitespace or double hyphen' % k)
        kind = kinds.get(k)
        if kind:
            ph = set(PLACEHOLDER.findall(v))
            if ph - ALLOWED[kind]:
                errs.append('%s: placeholder(s) not allowed: %s' % (k, sorted(ph - ALLOWED[kind])))
            if re.search(r"%s\d+_[a-z_]+'", v):
                errs.append('%s: apostrophe directly after a placeholder' % k)
            n = words(v)
            if kind == 'body':
                if not BODY_WORDS[0] <= n <= BODY_WORDS[1]:
                    errs.append('%s: popup body has %d words (want %d-%d)' % (k, n, BODY_WORDS[0], BODY_WORDS[1]))
                if v.count('%s2_city') != 1 or '%s2_city' not in v.split('. ')[-1]:
                    errs.append('%s: body names the city once, in its last sentence' % k)
            if kind == 'button' and (n > 14 or not v.endswith('.')):
                errs.append('%s: button has %d words or no full stop' % (k, n))
            if kind == 'news' and ('%s2_city' not in v or '%s1_civ_adjective' not in v or not 8 <= n <= 30):
                errs.append('%s: world news must name civilization and city in 8-30 words' % k)
    if len(STORIES) != 30:
        errs.append('%d stories (want 30)' % len(STORIES))
    per = {}
    for s in STORIES:
        per[s['state']] = per.get(s['state'], 0) + 1
    if per != PLAN_PER_STATE:
        errs.append('stories per state %s (plan %s)' % (per, PLAN_PER_STATE))
    for x in ('name', 'title'):
        vals = [s[x].lower() for s in STORIES]
        if len(set(vals)) != len(vals):
            errs.append('duplicate story %s' % x)
    for s in STORIES:
        nm = s['name']
        if s['phase'] not in ('during', 'after'):
            errs.append('%s: phase %s' % (nm, s['phase']))
        if not re.match(r'^[A-Z0-9]+(_[A-Z0-9]+)*$', nm):
            errs.append('%s: name not upper-case ASCII' % nm)
        if not 2 <= len(s['events']) <= 3:
            errs.append('%s: %d choices' % (nm, len(s['events'])))
        ks = [kind_of(e) for e in s['events']]
        if len(set(ks)) != len(ks):
            errs.append('%s: two choices of the same kind %s' % (nm, ks))
        if not any(is_free(e) for e in s['events']):
            errs.append('%s: no choice that costs nothing' % nm)
        era = s['era']
        for i, e in enumerate(s['events'], 1):
            if (e.get('gold') or 0) + (e.get('rgold') or 0) > GOLD_GAIN_MAX[era]:
                errs.append('%s_%d: gold above the era envelope' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX[era]:
                errs.append('%s_%d: culture above the era envelope' % (nm, i))
            if e.get('spec') and (e['spec'][1] != 1 or e['spec'][0] not in LIVE_SPECS):
                errs.append('%s_%d: one free live specialist only' % (nm, i))
            if not any(e.get(k) for k in ('gold', 'culture', 'spec')):
                errs.append('%s_%d: no effect' % (nm, i))
        if not 20 <= words(s['art']) <= 90:
            errs.append('%s: art brief %d words' % (nm, words(s['art'])))
        if re.search(r'\b(text|letters|inscription|flag|logo|portrait)\b', s['art'], re.I):
            errs.append('%s: art brief asks for text, flag, logo or portrait' % nm)
        for fld in ('title', 'source', 'art', 'date_place', 'people'):
            try:
                s[fld].encode('ascii')
            except UnicodeEncodeError:
                errs.append('%s: non-ASCII in %s' % (nm, fld))
    # buildables
    mine = set('BUILDING_' + b['key'] for b in ITEMS)
    techs = [b['tech'] for b in ITEMS]
    if len(set(techs)) != len(techs):
        errs.append('two buildables on one technology (one wonder per tech)')
    late = [b for b in ITEMS if any(s in ('L4', 'L5', 'L6', 'L7', 'L8', 'W_SAMALAS', 'W_TAMBORA')
                                    for _, s in b['gate'][1])]
    if len(late) < 9:
        errs.append('only %d buildables gated on L4-L8 / Samalas / Tambora (want 9)' % len(late))
    cnt = dict((c, sum(1 for b in ITEMS if b['cls'] == c)) for c in ('WW', 'NW', 'REG'))
    if len(ITEMS) != 12 or cnt['NW'] != 2 or cnt['REG'] != 2:
        warns.append('mix %s (plan: about 8 WW, 2 NW, 2 ordinary)' % cnt)
    for b in ITEMS:
        t = 'BUILDING_' + b['key']
        if t in LIVE_TYPES:
            errs.append('%s exists live' % t)
        for d in ('ART_DEF_' + t, 'ART_DEF_MOVIE_' + b['key']):
            if d in LIVE_TYPES:
                errs.append('art define %s exists live' % d)
        if b['tech'] not in LIVE_TYPES or not REFS['techs'][b['tech']].get('enabled', True):
            errs.append('%s: technology %s not live or disabled' % (t, b['tech']))
        if b['_x'] <= CUTOFF_COL:
            errs.append('%s: technology at column %d (cut-off %d)' % (t, b['_x'], CUTOFF_COL))
        n = words(T[b['key']][0])
        if not 60 <= n <= 120:
            errs.append('%s: pedia %d words (60-120)' % (t, n))
        if re.search(r'\d', T[b['key']][1]):
            errs.append('%s: strategy text holds a number' % t)
        if b['cls'] == 'WW' and b['_per'] < b['_target']:
            errs.append('%s: value %.2f per 1000 below the era median %.2f' % (t, b['_per'], b['_target']))
        if b['cls'] == 'WW' and b['_per'] > 1.6 * b['_target']:
            warns.append('%s: value %.2f per 1000 above 1.6 x the era median %.2f' % (t, b['_per'], b['_target']))
        if b['cls'] == 'NW' and b['_per'] < 1.5 * b['_target']:
            warns.append('%s: NW value %.2f per 1000 below 1.5 x the era median' % (t, b['_per']))
        for kind, s in b['gate'][1]:
            if kind not in ('EPOCH', 'SEEN') or s not in STATES:
                errs.append('%s: bad gate %s %s' % (t, kind, s))
    # every Type named in the XML exists live, is mine, or is a DT marker of decision 11 / 15
    mark_re = re.compile(r'^BUILDING_HZ_MARK_(EPOCH|SEEN)_(%s)$' % '|'.join(STATES))
    return errs, warns, mine, mark_re


def check_types(docs, mine, mark_re, errs):
    own = set(ttype(s) for s in STORIES) | set(etype(s, i) for s in STORIES for i in range(1, len(s['events']) + 1))
    for doc in docs:
        body = re.sub(r'<!--.*?-->', '', doc, flags=re.S)
        for t in sorted(set(re.findall(r'>([A-Z][A-Z0-9_]+)<', body))):
            if t.startswith(('TXT_KEY_', 'ART_DEF_', 'MAPCATEGORY_')) and not t.startswith('MAPCATEGORY_'):
                continue
            if t in mine or t in own or t in LIVE_TYPES or mark_re.match(t) or t == 'NONE':
                continue
            errs.append('unknown Type %s' % t)
        try:
            ET.fromstring(doc.split('?>', 1)[1])
        except ET.ParseError as e:
            errs.append('XML not well formed: %s' % e)


def main(argv):
    trig, evs, bfile, tx, texts = build()
    errs, warns, mine, mark_re = check(texts)
    check_types(['\n'.join(trig), '\n'.join(evs), '\n'.join(bfile)], mine, mark_re, errs)
    if '--check' not in argv:
        write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_YA_CIV4EventTriggerInfos.xml'), trig)
        write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_YA_CIV4EventInfos.xml'), evs)
        write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_YA_CIV4BuildingInfos.xml'), bfile)
        write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_YA_CIV4GameText.xml'), tx)
        art = art_rows()
        write(os.path.join(OUT, 'art_YA.tsv'), art)
        write(os.path.join(HERE, 'art_YA.tsv'), art)
        write(os.path.join(OUT, 'stories_YA.tsv'), stories_rows())
        write(os.path.join(HERE, 'markers_for_DT.tsv'), markers_rows())
        write(os.path.join(HERE, 'table_YA.tsv'), table_rows())
    bw = [words(s['text']) for s in STORIES]
    print('YA: %d stories (%d events, body words %d-%d), %d buildables, %d text keys %s' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), min(bw), max(bw), len(ITEMS), len(texts),
        'checked' if '--check' in argv else 'written'))
    for s in STORIES:
        print('  %-9s %-6s r%d %-30s body %3d news %2d' % (s['state'], s['phase'], s['rank'], s['name'][:30],
                                                         words(s['text']), words(s['news'])))
    for b in ITEMS:
        print('  %-3s %-28s %-28s col %3d cc %3d cost %5d v %6.1f /1000 %5.2f x%.2f %s' % (
            b['cls'], b['key'][3:][:28], b['tech'][5:][:28], b['_x'], b['_cc'], b['cost'], b['_value'], b['_per'],
            b['_per'] / b['_target'] if b['_target'] else 0, b['_era'].replace('C2C_ERA_', '')[:10]))
    if '--table' in argv:
        print('\n'.join(table_rows()))
    for w in warns:
        print('WARN', w)
    for e in errs:
        print('ERROR', e)
    print('ERRORS: %d  WARNINGS: %d' % (len(errs), len(warns)))
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
