# -*- coding: ascii -*-
"""Generator of batch FL (round 17 "Mosaic", Classical): buildings and wonders for the thin Classical technologies
of R17\\research\\thin_techs_r17.tsv (batch FL: 18 technologies, 25 items).

    python -B gen_fl.py

ONE table (below) holds every name, number and text. It writes
  Modules\\Horizons\\Horizons_FL_CIV4BuildingInfos.xml, XML\\GameText\\Modules\\Horizons\\Horizons_FL_CIV4GameText.xml,
  _work\\art_FL.tsv
Prices come from content\\r17\\tools\\cost_r17.py at every run (emit_r17.py). Edit here and re-run; never hand-edit the
generated files. notes_FL.md is by hand (list, sources, neighbours, doubts).
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r17 import *  # noqa: F401,F403  (helpers only)
import emit_r17 as X

BATCH, TITLE, ERA_WORD = 'FL', 'Classical', 'Classical'
SPEC = []


def B(**k):
    k.setdefault('kind', 'REG')
    k.setdefault('gates', [])
    k.setdefault('eff', [])
    k.setdefault('props', [])
    SPEC.append(k)


# ====================================================================================== THE TABLE
# ------------------------------------------------------------------ Classical Lifestyle (column 35, need 2)
B(key='HZ_FULLONICA', name='Fullonica', tech='TECH_CLASSICAL_LIFESTYLE', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('BonusYieldModifiers', bonus_yield_mods([('BONUS_WOOL', (0, 10))]))],
  flav=[('PRODUCTION', 3), ('GOLD', 2)],
  summary='+2 production, +2 gold (+10 percent production with Wool)',
  pedia="A fullonica was the workshop of a Roman fuller, the fullo, who cleaned and finished woollen cloth. The "
        "work had three stages: soaping, rinsing and finishing. The fuller stood in a small tub of water mixed with "
        "alkaline agents, sometimes including ammonia from urine, and trampled, scrubbed and wrung the cloth; then "
        "it was rinsed in three or four connected basins, often fed from the town's water supply. Last it was "
        "brushed with thistles and sheared, white cloth was treated with sulphur on a woven frame, and everything "
        "was pressed in a screw press, remains of which survive at Pompeii and Herculaneum. Eleven fulleries are "
        "known at Pompeii, the best known that of Stephanus on the Via dell'Abbondanza, and Ostia has the largest.",
  strategy="A fullers' workshop that washes and finishes cloth adds production and gold, more with Wool to work.",
  icon='A stone-walled workshop yard with a row of round treading tubs, wet cloth hanging on a wicker frame above '
       'them. Pale stone, white wool and water blue.')

B(key='HZ_HADRIANS_VILLA', name="Hadrian's Villa", kind='WW', tech='TECH_CLASSICAL_LIFESTYLE', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2, 0, 6)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 5)],
  flav=[('CULTURE', 7), ('GROWTH', 2)],
  summary='culture 6, gold 2, production 2, +2 happiness, Great Artist 2, tourism 5',
  place='Tivoli, Italy',
  pedia="Hadrian's Villa near Tivoli, about 20 kilometres from Rome, was less a house than a palace town. The "
        "emperor began it at the end of 118 or early in 119, a few months after he reached Rome as emperor; he spent "
        "many years touring the empire, and from about 128 the villa was his official residence. More than thirty buildings stand on terraces over at least a square kilometre, more than the "
        "area of Pompeii, among gardens, pools and fountains. The Canopus, a long pool named after an Egyptian city "
        "and its branch of the Nile, ends in a domed dining hall, and the so-called Maritime Theatre is a round "
        "retreat on an island inside a ring of water. Its curving concrete halls inspired Borromini in the "
        "seventeenth century, and the villa became a World Heritage Site in 1999.",
  strategy="An emperor's palace in the country brings culture, happiness, Great Artists and visitors.",
  icon='A long rectangular pool lined with white statues and columns, ending in a half-domed hall.',
  splash='A long reflecting pool flanked by marble columns and statues, ending in a great half-domed dining hall; '
         'cypress trees and terraced ruins of brick and concrete on the hillside beyond, a round island pavilion '
         'inside a moat in the distance.',
  palette='Marble white, brick red, cypress green and pool turquoise; serene, imperial.')

# ------------------------------------------------------------------ Alphabet (column 36, need 2)
B(key='HZ_LUDUS_LITTERARIUS', name='Ludus Litterarius', tech='TECH_ALPHABET', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 2, 2))], props=[('EDUCATION', 4)],
  flav=[('SCIENCE', 3), ('CULTURE', 1)],
  summary='+2 research, +2 culture, education 4',
  pedia="Children of wealthy Roman families learned their letters from private tutors; most others went to a ludus "
        "litterarius, the primary school of a teacher called the litterator. Nothing stopped a litterator from "
        "opening a school but his meagre wages; teachers rented a room wherever they could, or held class on the "
        "pavement or in a colonnade, and many were educated slaves or freedmen. Boys and girls attended up to the "
        "age of eleven, from around six in the morning until just after midday. Pupils worked their way from "
        "letters to syllables, to lists of words and at last to whole texts, memorised and dictated, much of it "
        "Greek poetry such as Homer and Hesiod, and they were expected to work on their own.",
  strategy="A street-corner school where children learn their letters adds research, culture and education.",
  icon='A wax writing tablet and a bronze stylus lying on a low wooden bench under a striped awning. Honey wax, '
       'bronze and faded red.')

B(key='HZ_GORTYN_CODE', name='Gortyn Code', kind='WW', tech='TECH_ALPHABET', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 2, 4)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('CRIME', -6), ('EDUCATION', 4)],
  flav=[('CULTURE', 5), ('SCIENCE', 2)],
  summary='culture 4, gold 2, research 2, +1 happiness, Great Statesman 2, crime -6, education 4',
  place='Gortyn, Crete',
  pedia="In the agora of Gortyn, in southern Crete, the civil law of the city was cut into the curved wall of a "
        "round public building about 30 metres across, perhaps a council house. The text, in the Dorian dialect "
        "and dated to the first half of the fifth century BC, runs boustrophedon, one line left to right and the "
        "next right to left. Twelve columns survive, each about 1.5 metres high, with some 600 lines on 10 metres of "
        "wall; it is the longest ancient Greek inscription known but one, and seems the work of a single sculptor. "
        "It deals with disputed slaves, the rights of a divorced wife or a widow, the custody of children, "
        "inheritance, the sale and mortgaging of property and adoption. A first fragment was found in 1857; in 1884 "
        "Federico Halbherr found four more columns near a mill.",
  strategy="A city's law written on a wall for all to read adds culture, happiness, Great Statesmen and education "
           "and cuts crime.",
  icon='A curved stone wall covered from end to end with dense lines of carved Greek letters.',
  splash='A curved wall of grey limestone blocks in an open ruin, every block covered in tight rows of carved '
         'letters running back and forth; olive trees, a Roman brick arch and the mountains of Crete behind.',
  palette='Limestone grey, olive green and Cretan sky blue; austere, lawful.')

# ------------------------------------------------------------------ Aristocracy (column 36, need 2)
B(key='HZ_ANDRON', name='Andron', tech='TECH_ARISTOCRACY', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3)), ('iTradeRouteModifier', 10)],
  gp=('UNIT_GREAT_STATESMAN', 1), flav=[('CULTURE', 3), ('GROWTH', 1)],
  summary='+1 happiness, +3 culture, +10 percent trade route yield (guests from other cities), Great Statesman 1',
  pedia="The andron, the men's room, was the part of a Greek house kept for entertaining male guests, and there "
        "the symposium took place: the part of a banquet after the meal, when the company drank together to music, "
        "dancing, recitals or conversation. The room held couches, usually an odd number so as to leave room for the "
        "door, and small tables that could be pushed beneath them. The symposium was a key institution of the "
        "aristocracy, where the sons of respected families debated, plotted, boasted or simply revelled, and it "
        "marked a young man's entry into aristocratic society or a victory in the games. Plato and Xenophon both set "
        "dialogues at one. Not every house had an andron, and at Olynthus rooms identified as andrones held objects of "
        "women's work as well.",
  strategy="A dining room for the drinking parties of the well-born, where the sons of good families talk politics "
           "and guests from other cities are received: happiness, culture, richer trade routes and Great Statesman points.",
  icon='A square room with couches along three walls around a large painted wine bowl on a stand. Terracotta red, '
       'black and lamp gold.')

B(key='HZ_PALACE_OF_AIGAI', name='Palace of Aigai', kind='WW', tech='TECH_ARISTOCRACY', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(3, 0, 5)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)), ('iMaintenanceModifier', -25)],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 4)],
  flav=[('CULTURE', 6), ('GOLD', 2)],
  summary='culture 5, gold 3, +2 happiness, -25 percent maintenance here, Great Statesman 2, tourism 4',
  place='Vergina, Greece',
  pedia="Aigai, near modern Vergina in northern Greece, was the first capital of the Macedonian kings and remained "
        "their sacred city and burial place. Its palace, built under Philip II in the fourth century BC and perhaps "
        "designed by Pytheos of Priene, is counted the largest building of classical Greece and, with the "
        "Parthenon, one of its most important. Two or perhaps three storeys rose around a great courtyard with "
        "Doric colonnades; its floors were laid with mosaics, its walls painted, and a gallery looked over the "
        "neighbouring theatre and the whole Macedonian plain. In that theatre Philip was murdered, and his son "
        "Alexander was proclaimed king there in 336 BC. The Romans burned the city in 168 BC, a landslide later "
        "buried the ruins, and after sixteen years of restoration the palace reopened in January 2024.",
  strategy="The great court of a warrior aristocracy brings culture, happiness, gold, Great Statesmen and "
           "visitors and lowers the upkeep of its city.",
  icon='A wide courtyard ringed by Doric columns on a hillside terrace above a plain.',
  splash='A vast palace courtyard surrounded by tall restored Doric columns and a mosaic floor, on a terrace below '
         'a wooded acropolis; a small theatre below it and the green Macedonian plain stretching away to the '
         'horizon at sunset.',
  palette='Stucco white, mosaic ochre and evening gold; regal, spacious.')

# ------------------------------------------------------------------ Athletics (column 37, need 1)
B(key='HZ_HIPPODROME_OF_CONSTANTINOPLE', name='Hippodrome of Constantinople', kind='WW', tech='TECH_ATHLETICS',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(4, 0, 4)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 2)]))],
  gp=('UNIT_GREAT_GENERAL', 2), props=[('TOURISM', 5)],
  flav=[('CULTURE', 5), ('GOLD', 3), ('MILITARY', 1)],
  summary='+3 happiness, culture 4, gold 4, tourism 5, Great General 2, +2 experience for mounted units',
  place='Istanbul, Turkey',
  pedia="Byzantium had a hippodrome from AD 203, when Septimius Severus rebuilt the town, and Constantine the "
        "Great, refounding the city as his capital in 324, enlarged it to a track about 450 metres long and 130 "
        "wide. Its stands held some 100,000 people, and the emperor watched from his lodge, the Kathisma, reached "
        "by a passage from the Great Palace. Constantine and his successors filled the central barrier with works "
        "brought from across the empire, among them an obelisk of Thutmose III and the bronze Serpent Column cast "
        "for the Greek victory over Persia at Plataea, and four gilded horses stood above the starting gates. The "
        "racing teams, above all the Blues and the Greens, mixed sport with politics, and their rivalry exploded "
        "in the Nika riots of 532, in which some 30,000 people died. The site is now Sultanahmet Square in Istanbul.",
  strategy="The great racecourse of an imperial capital brings happiness, culture, gold and visitors, and "
           "seasons the city's horsemen and generals.",
  icon='A long U-shaped racetrack with an obelisk in the middle, seen from above.',
  splash='A huge U-shaped racecourse packed with spectators, four-horse chariots thundering past a central barrier '
         'with an Egyptian obelisk and a twisted bronze column; four gilded horses above the starting gates and the '
         'domes of a palace behind.',
  palette='Sand gold, bronze, crowd blue and green; roaring, festive.')

# ------------------------------------------------------------------ Democracy (column 38, need 2)
B(key='HZ_DIKASTERION', name='Dikasterion', tech='TECH_DEMOCRACY', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(-1, 0, 2))], props=[('CRIME', -1)],
  flav=[('CULTURE', 2), ('GROWTH', 2)],
  summary='+1 happiness, +2 culture, -1 gold (jurors\' pay), crime -1',
  pedia="Athens judged its citizens by jury. The dikasteria, the popular courts of the fifth and fourth centuries "
        "BC, had no professional judges, prosecutors or lawyers. Every year 6,000 citizens over thirty were drawn "
        "by lot as a pool, and juries of 201, 401 or 501 men, up to 1,500 or more for great political trials, were "
        "assigned to the day's courts by further lotteries to prevent bribery. Jurors were forbidden to discuss the "
        "case among themselves: after strictly timed speeches they voted at once by secret ballot. From the middle of the fifth century they "
        "were paid, first two obols a day and later three, so that poorer citizens could serve. Aristophanes "
        "mocked old, poor jurors in his comedy the Wasps, but surviving juror plaques show citizens taking part "
        "from all over Attica.",
  strategy="Courts of citizen jurors cut crime and add happiness and culture, at a small cost in jurors' pay.",
  icon='A stone bench of jurors seen from behind, a bronze ballot disc held up in one raised hand. Stone grey, '
       'bronze and white himation.')

B(key='HZ_PNYX', name='Pnyx', kind='WW', tech='TECH_DEMOCRACY', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(1, 1, 5)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_GREAT_STATESMAN', 3), props=[('CRIME', -4)],
  flav=[('CULTURE', 6), ('GROWTH', 2)],
  summary='+3 happiness, culture 5, gold 1, research 1, Great Statesman 3, crime -4',
  place='Athens, Greece',
  pedia="West of the Acropolis lies the Pnyx, a rocky hill where the citizens of Athens met in their assembly, the "
        "ekklesia, from about 507 BC, when the reforms of Cleisthenes gave power to the citizen body. The people sat "
        "on the slope facing the bema, the speakers' platform; Pericles, Aristides and Alcibiades spoke there, and "
        "Demosthenes attacked Philip II of Macedon from it. The meeting place was rebuilt more than once: late in "
        "the fifth century the seating was apparently turned round on a terraced wall, and between about 345 and 335 BC it was "
        "enlarged behind a massive curved retaining wall, with the bema quarried out of the bedrock. Scholars "
        "estimate that it held about 6,000 citizens at first and perhaps 8,000 to 13,000 after the enlargement. It "
        "is counted among the earliest and most important sites in the making of democracy.",
  strategy="The hill where the whole citizen body met and voted brings happiness, culture and Great Statesmen and "
           "cuts crime.",
  icon='A rock-cut speakers\' platform with three steps on a bare hillside, the Acropolis behind.',
  splash='A wide rocky hillside packed with seated citizens in cloaks facing a stepped speakers\' platform cut from '
         'the bedrock, an orator with raised arm; across the valley the Acropolis with its temples in morning '
         'light.',
  palette='Limestone ochre, olive drab and Aegean blue; civic, vigorous.')

# ------------------------------------------------------------------ Mounted Archery (column 38, need 2)
B(key='HZ_COMPOSITE_BOW_WORKSHOP', name='Composite Bow Workshop', tech='TECH_MOUNTED_ARCHERY',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_ARCHER', 2), ('UNITCOMBAT_MOUNTED', 1)]))],
  flav=[('MILITARY', 3), ('PRODUCTION', 2)],
  summary='+3 production, +1 gold, +2 experience for archers and +1 for mounted units',
  pedia="A composite bow is laminated from several materials: a wooden core, a thin layer of horn glued to the "
        "belly that faces the archer, and sinew soaked in glue laid along the back. Horn resists compression and "
        "sinew resists tension, so a short composite bow stores as much energy as a much longer bow of plain wood, "
        "and that made it the weapon of archers who shot from horseback or from chariots. The Scythian bow, the "
        "first form well suited to mounted archery, became the dominant shape across Europe and Asia. Making one "
        "took time and skill: the parts were joined with hide glue or glue from fish bladders, bound with more "
        "sinew and left to dry for months, and the finished bow had to be guarded against damp.",
  strategy="A bowyers' workshop of horn, sinew and glue adds production and gives archers and horsemen "
           "experience.",
  icon='A strongly recurved bow of horn and sinew hanging drying above a workbench with glue pots. Horn amber, '
       'sinew cream and dark wood.')

B(key='HZ_ROYAL_STUD', name='Royal Stud', kind='NW', tech='TECH_MOUNTED_ARCHERY', adv='ADVISOR_MILITARY',
  eff=[('iHappiness', 1), ('YieldChanges', yields(3, 3)), ('CommerceChanges', commerce(2)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 3)]))],
  flav=[('MILITARY', 4), ('PRODUCTION', 3)],
  summary='+3 production, +3 food, +2 gold, +1 happiness, +3 experience for mounted units',
  place='Hamadan, Iran',
  pedia="The kings of Persia took their horses from the Nisaean plains of Media, near modern Hamadan in Iran, the "
        "finest horse country of the Achaemenid empire, where the animals of the royal stud were chosen. Herodotus "
        "mentions the Nisaean horses around 430 BC, and the plains are said to have carried some 160,000 horses "
        "under the Achaemenids but only 60,000 in the reign of Alexander. Strabo called them the most elegant "
        "riding horses alive and found them like the horses of the Parthians, whose cavalry destroyed the army of "
        "Crassus at Carrhae in 53 BC. A royal stud of this kind, a great herd kept on good "
        "pasture and bred for war, the hunt and display, gave a kingdom its remounts and its pride.",
  strategy="The king's herd on the best pasture adds food, production, gold and pride and trains mounted units "
           "well.",
  icon='A tall, strong grey stallion standing alone on a green plain with mountains behind.',
  splash='A wide green plain under snow-capped mountains, herds of big glossy horses grazing and galloping, grooms '
         'in tunics and trousers leading a tall grey stallion past a walled royal paddock with a columned gatehouse.',
  palette='Pasture green, horse bay and grey, mountain blue; proud, open.')

# ------------------------------------------------------------------ Stirrup (column 38, need 1)
B(key='HZ_LORINERS_WORKSHOP', name="Loriner's Workshop", tech='TECH_STIRRUP', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1)),
       ('UnitCombatFreeExperiences', ucombat_xp([('UNITCOMBAT_MOUNTED', 2)]))],
  flav=[('MILITARY', 3), ('PRODUCTION', 2)],
  summary='+3 production, +1 gold, +2 experience for mounted units',
  pedia="A loriner, a word that comes from the Latin lorum through the French lormier, made the metal parts of "
        "a horse's gear: the fittings of bridles and harness, spurs and other horse furniture; the iron stirrup is "
        "work of the same kind. Paired stirrups were invented in China. A tomb figurine of 302 AD shows a single mounting "
        "stirrup, a figurine with two follows around 322, and the first precisely dated stirrups come from a burial "
        "in southern Manchuria of 415; their spread coincided with the rise of fully armoured cavalry. Riders of "
        "the steppe carried them west, and by the late sixth or early seventh century the pear-shaped iron stirrups "
        "of the Avars, ancestors of the medieval European kind, were in use in Hungary. In London the loriners' "
        "first ordinances date from 1261.",
  strategy="Smiths of bits, spurs and stirrups add production and give mounted units experience.",
  icon='A pair of iron stirrups and a jointed bit hanging from a leather strap over an anvil. Iron grey, '
       'saddle brown and forge orange.')

# ------------------------------------------------------------------ Calligraphy (column 39, need 1)
B(key='HZ_INK_STICK_WORKSHOP', name='Ink Stick Workshop', tech='TECH_CALLIGRAPHY', adv='ADVISOR_CULTURE',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(1, 1, 3))],
  flav=[('CULTURE', 3), ('PRODUCTION', 1)],
  summary='+1 production, +3 culture, +1 research, +1 gold',
  pedia="Chinese calligraphers wrote with ink ground fresh from a solid stick. An inkstick is made of soot and "
        "animal glue: the soot from slowly burnt pine wood or from oils such as tung oil, the glue from ox hide, "
        "fish skin or egg white, with incense or herbs sometimes added to scent and preserve it. The dough was "
        "kneaded until smooth, pressed into a mould and dried slowly; a badly kneaded or unevenly dried stick would "
        "crack or craze. The writer ground it with water on a flat inkstone, and pine soot ink, with less glue, "
        "spread more and gave a bluish black good for calligraphy. With the inkstone, the brush "
        "and paper, the inkstick is one of the Four Treasures of the Study; inks of soot and glue are known from "
        "tombs of the end of the Warring States period, around 256 BC.",
  strategy="Makers of the black ink that calligraphy needs add culture, a little production, research and gold.",
  icon='A carved black inkstick resting on a dark inkstone with a pool of ink and a brush beside it. Ink black, '
       'grey stone and gold leaf.')

# ------------------------------------------------------------------ Philosophy (column 41, need 1)
B(key='HZ_EXEDRA', name='Exedra', tech='TECH_PHILOSOPHY', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(1, 2, 2))], props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 3), ('CULTURE', 2)],
  summary='+2 research, +2 culture, +1 gold, education 3',
  pedia="The Greek exedra, a seat out of doors, was a room opening on to a colonnaded stoa and ringed with curved, "
        "high-backed stone benches, a place made for conversation. The name passed to any semicircular recess or "
        "platform, sometimes crowned by a half-dome, set into a building or standing free. Free-standing exedrae, "
        "often carrying bronze portrait statues, lined sacred ways and the open spaces of sanctuaries such as Delos "
        "and Epidaurus, and some were built beside a city's agora, as at Priene. Roman builders loved the form: the "
        "architects of Nero's Golden House set exedrae through its rooms for feasting, and Hadrian's Villa has a "
        "Building with Three Exedras. In a curved stone seat in the shade, citizens and their teachers could sit "
        "face to face and talk.",
  strategy="A curved stone seat in the open for talk and teaching adds research, culture, a little gold and "
           "education.",
  icon='A semicircular marble bench with a high back under a pine tree, a bronze bust on a pillar at one end. '
       'White marble, pine green and bronze.')

# ------------------------------------------------------------------ Waterproof Concrete (column 41, need 1)
B(key='HZ_POZZOLANA_PIT', name='Pozzolana Pit', tech='TECH_WATERPROOF_CONCRETE', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2))],
  flav=[('PRODUCTION', 4)],
  summary='+3 production, +2 gold',
  pedia="Pozzolana is volcanic ash that, mixed with lime and water, sets into a hard cement, even under water. It "
        "takes its name from Pozzuoli on the Bay of Naples, where the Romans dug the pulvis puteolanus, the dust of "
        "Puteoli. Greek builders had used such earths, like the Santorin earth of Thera, since about 500 to 400 BC, "
        "but the Romans made lime and pozzolana the binder of their concrete for buildings and for work under "
        "water. Vitruvius describes four kinds, black, white, grey and red, all found in the volcanic country "
        "around Naples; the ash was mixed two parts to one of lime just before the water went in. The harbour of "
        "Cosa was built of pozzolana concrete poured under water, and its three piers still stand after more than "
        "2,100 years.",
  strategy="A pit of volcanic ash for hydraulic concrete adds production and gold.",
  icon='An open pit cut into dark grey volcanic ash, a basket of ash and a lime kiln at its edge. Ash grey, '
       'lime white and terracotta.')

# ------------------------------------------------------------------ Diversion Weirs (column 42, need 1)
B(key='HZ_MILL_RACE', name='Mill Race', tech='TECH_HZ_DIVERSION_WEIRS', adv='ADVISOR_ECONOMY',
  gates=[('bRiver', 1)],
  eff=[('YieldChanges', yields(1, 2)), ('YieldModifiers', yields(0, 15))],
  flav=[('PRODUCTION', 4), ('GROWTH', 1)],
  summary='+2 production, +15 percent production, +1 food; needs a river',
  pedia="A weir does more than lead water into fields; it can also feed a mill. A mill race, or leat, is an "
        "artificial channel dug to carry water to a watermill or its pond. It leaves the river some distance above "
        "the mill, a few hundred metres or several kilometres, at an offtake or sluice where a weir in the stream "
        "holds back enough water, and then runs along the side of the valley at a gentler slope than the river "
        "itself. By the time it reaches the mill it stands well above the stream, and that difference in level is "
        "what turns the wheel; the slope and the smoothness of the channel decide how fast the water flows. Leats "
        "also served mines and dye works, watered meadows and brought drinking water to farms.",
  strategy="A channel led off the river above a weir gives a river city production and a little food.",
  icon='A narrow stone-lined channel running along a hillside above a river towards a small mill house. Stone '
       'grey, water blue and meadow green.')

# ------------------------------------------------------------------ Insurance (column 42, need 2)
B(key='HZ_BOTTOMRY_OFFICE', name='Bottomry Office', tech='TECH_INSURANCE', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1)],
  eff=[('CommerceChanges', commerce(5)), ('iTradeRouteModifier', 15)], props=[('HZ_PREPAREDNESS', 2)],
  flav=[('GOLD', 4)],
  summary='+5 gold, +15 percent trade route yield, preparedness 2; coastal',
  pedia="Long before marine insurance, sea traders shared their risks by bottomry. The master of a ship borrowed "
        "money on the security of its bottom, the keel, and repaid it with a premium only if the ship came safely "
        "home; if she was lost, so was the lender's money. Where both the ship and the cargo were pledged, the "
        "bond was called respondentia. The Code of Hammurabi already describes such a loan, more like a modern "
        "catastrophe bond than an insurance policy. It invited fraud: in the fourth century BC Demosthenes' speech "
        "Against Zenothemis accuses a shipper of borrowing on a valuable cargo, sailing with a cheap one and "
        "scuttling the ship. Plutarch says that Cato the Elder made money in this way, though he called it the most "
        "disreputable form of money-lending.",
  strategy="Lenders who carry the risk of a voyage add gold and richer trade routes to a coastal city.",
  icon='A wax-sealed loan contract and a stack of silver coins on a quay, a merchant ship moored behind. '
       'Parchment cream, silver and sea green.')

B(key='HZ_BURIAL_CLUB', name='Burial Club', tech='TECH_INSURANCE', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 1))], props=[('DISEASE', -1)],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+1 happiness, +1 gold, +1 culture, disease -1',
  pedia="A burial society collects small regular subscriptions from its members and pays for their funerals. Such "
        "societies were precursors of general insurance, and the first known ones are Roman: many collegia, "
        "associations of a fraternal kind, religious groups, political clubs and trade guilds, served the purpose, "
        "and Greek and Latin called such bodies hetaeria, collegium or sodalitas. A lawful collegium could hold "
        "common property, keep a common treasury and be represented at law, and a large part of a town's people "
        "might belong to one. Burial clubs were permitted even when political conflict or unrest led the "
        "authorities to ban other meetings, and one way the Romans made sense of the first Christian groups was to "
        "see them as such societies; Pliny the Younger called them a hetaeria.",
  strategy="A club that pays for its members' funerals adds happiness, a little gold and culture and helps keep "
           "disease down.",
  icon='A small columbarium wall of niches with oil lamps, a club treasury chest at its foot. Brick red, lamp '
       'yellow and stone grey.')

# ------------------------------------------------------------------ Mosaic Working (column 43, need 2)
B(key='HZ_TESSERAE_CUTTERS_YARD', name="Tesserae Cutters' Yard", tech='TECH_MOSAIC_WORKING',
  adv='ADVISOR_CULTURE',
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1, 0, 2))],
  flav=[('PRODUCTION', 3), ('CULTURE', 2)],
  summary='+3 production, +2 culture, +1 gold',
  pedia="A tessera is one small piece of a mosaic, usually cut square. The earliest mosaics were laid with natural "
        "coloured pebbles, but by about 200 BC Hellenistic workshops were cutting stone tesserae, and the floors of "
        "Delos from the late second century BC preserve a great body of such work. Roman floor mosaics followed "
        "from the second century BC at sites such as Antioch and Pompeii, made from marble or limestone cut into "
        "small cubes and set in pictures and geometric patterns. Later the cutters worked coloured glass too, and "
        "clear glass backed with metal foil; the Byzantines sandwiched gold leaf between two thin layers of glass, "
        "so that the light seemed to shine from within the wall. A mosaicist's yard held heaps of stone and glass "
        "sorted by colour, ready for the hammer.",
  strategy="A yard that cuts stone and glass into mosaic cubes adds production, culture and a little gold.",
  icon='Heaps of small coloured stone cubes sorted into baskets around a cutting block with a hammer. Red, ochre, '
       'white and black stone.')

B(key='HZ_VILLA_ROMANA_DEL_CASALE', name='Villa Romana del Casale', kind='WW', tech='TECH_MOSAIC_WORKING',
  adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(3, 0, 9)),
       ('CommerceChangeDoubleTimes', commerce(0, 0, 1000))],
  gp=('UNIT_ARTIST', 3), props=[('TOURISM', 5)],
  flav=[('CULTURE', 8)],
  summary='culture 9, gold 3, +3 happiness, Great Artist 3, tourism 5',
  place='Piazza Armerina, Sicily',
  pedia="Near Piazza Armerina in Sicily lie the ruins of a great country house of the early fourth century AD, "
        "whose floors hold what the Grove Dictionary of Art calls the richest, largest and most varied collection "
        "of Roman mosaics that remains in place. Mosaic and cut-marble floors cover some 3,500 square metres. Their "
        "style and motifs point to North Africa, to Carthage in particular, and either African craftsmen laid them "
        "or taught Sicilian ones. In the Corridor of the Great Hunt men capture wild beasts and transport "
        "them. Who owned the villa is still argued; some scholars have proposed an emperor such as Maximian. The "
        "site was abandoned in the twelfth century after a landslide, and the earth and floods that covered it "
        "preserved the floors. It became a World Heritage Site in 1997.",
  strategy="The richest mosaic floors of the Roman world bring culture, happiness, Great Artists and visitors.",
  icon='A mosaic panel of a hunter on horseback spearing a leopard, framed by a geometric border.',
  splash='A long covered corridor floored with a vast mosaic of hunters, leopards, ostriches and a ship being '
         'loaded with caged beasts; visitors on a walkway above, sunlight falling through a modern roof onto the '
         'stone ruins.',
  palette='Mosaic ochre, terracotta, black and Sicilian sky blue; vivid, abundant.')

# ------------------------------------------------------------------ Weather Lore (column 43, need 1)
B(key='HZ_FISHERMENS_LOOKOUT', name="Fishermen's Lookout", tech='TECH_WEATHER_LORE', adv='ADVISOR_GROWTH',
  gates=[('bWater', 1)],
  eff=[('iHealth', 1), ('YieldChanges', yields(3)), ('CommerceChanges', commerce(1))], props=[('HZ_PREPAREDNESS', 4)],
  flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+3 food, +1 health, +1 gold, preparedness 4; coastal',
  pedia="Before the barometer, those who lived by the weather read it in the sky, the sea and the behaviour of "
        "animals. Theophrastus, Aristotle's colleague and successor at the head of the Lyceum, wrote a work On "
        "Weather Signs, and in the third century BC the poet Aratus of "
        "Soli set such signs in 422 lines of verse, the Diosemeia, drawing on Aristotle's Meteorologica, on Theophrastus "
        "and on Hesiod. Virgil imitated him in the Georgics, and Cicero turned him into Latin. Sailors and "
        "shepherds kept their own rhymes, and the saying of the red sky at night still has two versions, one for "
        "each trade. This building stands for the headland where a harbour town's old fishermen watched the clouds "
        "and the water before the boats went out.",
  strategy="Old fishermen reading the sky from the headland add food, health and a little gold to a coastal "
           "city and warn it of storms.",
  icon='A low stone shelter on a rocky headland, an old fisherman shading his eyes towards a red evening sky. Rock '
       'grey, sunset red and sea blue.')

# ------------------------------------------------------------------ Geocentrism (column 44, need 1)
B(key='HZ_CELESTIAL_GLOBE_WORKSHOP', name='Celestial Globe Workshop', tech='TECH_GEOCENTRISM',
  adv='ADVISOR_SCIENCE',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(0, 3, 1))], props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 4), ('PRODUCTION', 1)],
  summary='+3 research, +1 production, +1 culture, education 2',
  pedia="A celestial globe shows the stars as they would look from outside the sphere of the heavens, which the "
        "astronomers of antiquity believed turned around the Earth. Cicero reports that a Roman astronomer of the "
        "second century BC, Gaius Sulpicius Gallus, credited the first globe to Thales of Miletus, and in Book Eight of the Almagest Claudius "
        "Ptolemy explains how to design and make one, advising that the sphere be given a dark colour like the "
        "night sky. The Farnese Atlas, a Roman marble of about AD 150 now in Naples and probably a copy of a "
        "Hellenistic work, carries such a globe, 65 centimetres across, with 41 of the 48 classical constellations "
        "in low relief, perhaps after the lost star catalogue of Hipparchus.",
  strategy="Makers of star globes for teaching the heavens add research, a little production, culture and "
           "education.",
  icon='A dark blue sphere painted with golden constellation figures, held in a bronze ring stand on a bench. '
       'Night blue, gold and bronze.')

# ------------------------------------------------------------------ Window Glass (column 44, need 1)
B(key='HZ_HELIOCAMINUS', name='Heliocaminus', tech='TECH_HZ_WINDOW_GLASS', adv='ADVISOR_GROWTH',
  eff=[('iHappiness', 1), ('iHealth', 2), ('CommerceChanges', commerce(0, 0, 1))],
  flav=[('GROWTH', 3), ('CULTURE', 1)],
  summary='+1 happiness, +2 health, +1 culture',
  pedia="Window glass let the Romans catch the sun. A heliocaminus, a solar furnace, was a room closed in with "
        "glass and built to grow warmer than the air outside, a sun room for the cold months. The earliest panes, "
        "made from about the beginning of the first century AD, were cast rough in a wooden frame on a bed of sand "
        "or stone; from the late third century glassmakers cut a blown cylinder along its length and flattened it "
        "into a sheet. At Hadrian's Villa near Tivoli the emperor's own baths, begun around 118, had a "
        "Heliocaminus room warmed both by the sun and by a heated floor, and the building is still known as the "
        "Baths with Heliocaminus. A warm, "
        "dry and bright room in winter was a luxury that only glass could give.",
  strategy="A glazed sun room that warms itself adds happiness, health and a little culture.",
  icon='A small vaulted room with large greenish glass panes facing the sun, warm light falling on a couch. '
       'Green glass, warm yellow and brick.')

# ------------------------------------------------------------------ Catoptrics (column 45, need 1)
B(key='HZ_SCHOOL_OF_OPTICS', name='School of Optics', tech='TECH_HZ_CATOPTRICS', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 4))], props=[('EDUCATION', 4)],
  flav=[('SCIENCE', 4)],
  summary='+4 research, education 4',
  pedia="Catoptrics, from the Greek katoptron, a mirror, is the part of optics that deals with reflected light and "
        "the images that mirrors form. Two ancient books carry the name. One, handed down under Euclid's name, sets "
        "out the mathematics of plane mirrors and of concave spherical ones; it mixes knowledge of Euclid's time "
        "with later Roman material, and it may have been compiled by Theon of Alexandria in the fourth century AD. "
        "The other, by Hero of Alexandria, deals with the practical use of mirrors for visual effects and survives "
        "only in a Latin translation and in the Middle Ages was wrongly ascribed to Ptolemy. The line of study they began reached Ibn "
        "al-Haytham, whose work on spherical and parabolic mirrors, translated into Latin, shaped the optics of "
        "Roger Bacon.",
  strategy="A school of the geometry of light and mirrors adds research and education.",
  icon='A concave bronze mirror on a stand throwing a bright beam onto a wax tablet covered in diagrams. Bronze, '
       'white light and wax yellow.')

# ------------------------------------------------------------------ Memory Arts (column 45, need 1)
B(key='HZ_DECLAMATION_HALL', name='Declamation Hall', tech='TECH_HZ_MEMORY_ARTS', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(1, 2, 3))], props=[('EDUCATION', 3)],
  flav=[('CULTURE', 3), ('SCIENCE', 2)],
  summary='+3 culture, +2 research, +1 gold, education 3',
  pedia="Roman orators were trained by declamation. In the schools of rhetoric pupils spoke on invented themes: "
        "the controversia, a speech for the defence or the prosecution in a fictitious lawsuit built on an "
        "imaginary law, and the suasoria, advice to a figure of history or legend at a moment of choice. "
        "Declamation was also a show, and public declamations drew listeners such as Pliny the Elder, Asinius "
        "Pollio, Maecenas and the emperor Augustus; the poet Ovid was a star declaimer. In his old age Seneca the "
        "Elder, who had attended the declaimers' schools in the Rome of Augustus and Tiberius, set down ten books "
        "of Controversiae and at least one of Suasoriae, written, he says, from memory, with portraits of the "
        "speakers and their best phrases.",
  strategy="A hall where speakers practise and perform set speeches adds culture, research, gold and education.",
  icon='A speaker in a toga with one arm raised on a small dais before rows of listening students. Toga white, '
       'wall plaster red and wood brown.')


# ====================================================================================== WRITE
def main():
    X.write_all(sys.modules[__name__])
    return X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_fl', sys.modules[__name__])
    sys.exit(main())
