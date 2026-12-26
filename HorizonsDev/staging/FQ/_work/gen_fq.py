# -*- coding: ascii -*-
"""Generator for Horizons batch FQ (round 17 "Mosaic", Ancient I, columns 21-27): 22 buildings and wonders on the thin
technologies of research/thin_techs_r17.tsv rows FQ.

    python -B gen_fq.py

ONE table (SPEC, below) holds every name, number and text; emit_r17a2.py (same folder) writes
  Modules/Horizons/Horizons_FQ_CIV4BuildingInfos.xml, Modules/Horizons/Horizons_FQ_CIV4ArtDefines_Building.xml,
  XML/GameText/Modules/Horizons/Horizons_FQ_CIV4GameText.xml, _work/art_FQ.tsv
Prices: content/r17/tools/cost_r17.py price(kind, tech) at every run. Worth: content/r17/tools/value_r17.py.
Sources of every fact: notes_FQ.md section 3 (fetched pages under _work/src). Never hand-edit the generated files.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r17a2 import commerce, yields, props, terrains, specs, domxp, bonus_yield, bonus_commerce  # noqa: E402

BATCH = 'FQ'
TITLE = 'Ancient I'
SPEC = []

GP_ENG, GP_PRO, GP_MER, GP_ART = 'UNIT_GREAT_ENGINEER', 'UNIT_PROPHET', 'UNIT_MERCHANT', 'UNIT_ARTIST'
FRESH = ('bFreshWater', 1)          # continuous gate (memory note): river, lake or oasis next to the city
WATER = ('bWater', 1)
RIVER = ('bRiver', 1)
HILLS = ('PrereqOrTerrain', terrains(['TERRAIN_HILL']))


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('props', [])
    k.setdefault('once', [])
    k.setdefault('obs', None)
    k.setdefault('kind', 'REG')
    SPEC.append(k)


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- Bread Making (col 21)
B(key='HZ_HEIT_EL_GHURAB', name='Heit el-Ghurab', kind='WW', tech='TECH_BREAD_MAKING', adv='ADVISOR_GROWTH',
  gates=[RIVER],
  eff=[('YieldChanges', yields(4, 4)), ('iHappiness', 1)],
  gp=(GP_ENG, 2),
  flav=[('GROWTH', 6), ('PRODUCTION', 5)],
  summary='the pyramid builders\' town: +4 food, +4 production, +1 happy, Great Engineer 2; river',
  pedia="Beside the pyramids of Giza, behind a great stone wall known as the Wall of the Crow, lie the remains of "
        "Heit el-Ghurab, the town of the people who built the pyramids. It flourished in the Fourth Dynasty of Egypt, "
        "some 4,500 years ago, and the seal impressions found there name the kings Khafre and Menkaure. Archaeologists "
        "led by Mark Lehner have excavated it since 1988: paved roads, long barrack-like galleries that each housed a "
        "work crew of up to forty, houses for officials and scribes, and rows of industrial bakeries, dozens of "
        "household-size kitchens set side by side, with querns for grinding grain all around them. Cattle, sheep and "
        "goats arrived in great numbers; one estimate puts the daily meat at eleven cattle and thirty sheep and goats. "
        "The town was a state-run hub that fed and housed a great workforce, and its people left it and stripped its "
        "buildings soon after the reign of Menkaure.",
  strategy="The bakeries and barracks that fed the pyramid builders: food, production, a little happiness and Great "
           "Engineer points. Needs a river.",
  icon='Rows of round clay bread pots stacked over a glowing fire, a long mud-brick gallery behind.',
  splash='A walled workers\' town of mud brick beside a great pyramid: long barrack galleries, smoke rising from rows '
         'of bakeries with conical bread pots in the embers, women grinding grain on querns, cattle being driven in '
         'through a gate in a massive stone wall; the Nile valley green beyond.',
  palette='Mud-brick ochre, ember orange and limestone white; busy, provident.')

# ---------------------------------------------------------------- Caste System (col 21)
B(key='HZ_ARTISANS_VILLAGE', name="Artisans' Village", kind='NW', tech='TECH_CASTE_SYSTEM', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 0, 2)),
       ('SpecialistCounts', specs([('SPECIALIST_ENGINEER', 1)]))],
  gp=(GP_ENG, 2),
  flav=[('PRODUCTION', 6), ('CULTURE', 3)],
  summary='hereditary crews of craftsmen: +2 production, +2 culture, 1 Engineer slot, Great Engineer 2',
  pedia="On the west bank of the Nile, across the river from modern Luxor, the builders of the royal tombs of the New "
        "Kingdom lived in a walled village of their own. They called it Set Maat, the Place of Truth, and called "
        "themselves Servants in the Place of Truth; today it is known as Deir el-Medina. Its first datable remains "
        "belong to the reign of Thutmose I, and at its peak it held about 68 houses. Stone-cutters, plasterers, "
        "scribes and painters worked in two gangs, the left and the right, each under a foreman. They were paid in "
        "rations at up to three times the rate of farm labourers, and their posts were passed down through the "
        "generations. When the grain rations failed under Ramesses III, the crews laid down their tools in what may be "
        "the first recorded strike. Thousands of ostraca from the village record their lives in rare detail.",
  strategy="A village of hereditary master craftsmen: production, culture, an Engineer slot and Great Engineer "
           "points in one city of the nation.",
  icon='A cluster of flat-roofed white houses inside a low wall, with a chisel and a paint brush crossed above.',
  splash='A walled village of flat-roofed whitewashed houses packed along one street in a bare desert valley, '
         'craftsmen with chisels and paint pots setting out at dawn for the royal tombs in the cliffs beyond.',
  palette='Limestone white, desert ochre and tomb-paint blue; diligent, close-knit.')

B(key='HZ_MEDJAY_POST', obs=('TECH_WARRANTS_AND_DECREES', None), name='Medjay Post', tech='TECH_CASTE_SYSTEM', adv='ADVISOR_MILITARY',
  eff=[],
  props=[('CRIME', -2)],
  flav=[('MILITARY', 2), ('GROWTH', 2)],
  summary='desert police: crime -2 a turn',
  pedia="The Medjay were first a people of the Eastern Desert of Nubia. They appear in the autobiography of Weni, a "
        "general of the Old Kingdom king Pepi I, among other Nubian peoples, and like the rest of Nubia, which the "
        "Egyptians called the Land of the Bow, they were known for their skill as archers. By the New Kingdom the "
        "name had lost its link with Nubia and become an occupational title for policemen and desert rangers. At "
        "Deir el-Medina, the village of the royal tomb builders, the Medjay kept law and order and controlled access "
        "to the tombs in the Valley of the Kings. A Medjay post is the small station of such a force, whose rangers "
        "know the desert tracks, watch the roads and the cemeteries and keep the peace of the town.",
  strategy="A post of desert police lowers crime in the city.",
  icon='A Nubian archer-policeman with a staff and a bow standing at a small mud-brick guard post.')

# ---------------------------------------------------------------- Consciousness (col 21)
B(key='HZ_DREAM_INCUBATION_HALL', obs=('TECH_NANOTROIDS', None), name='Dream Incubation Hall', tech='TECH_CONSCIOUSNESS', adv='ADVISOR_RELIGION',
  eff=[('iHappiness', 1), ('iHealth', 1), ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 1)]))],
  flav=[('RELIGION', 3), ('GROWTH', 2)],
  summary='sleeping in a holy place for a dream: +1 happy, +1 health, 1 Priest slot',
  pedia="To sleep in a holy place and wait for a dream was one of the oldest ways of asking the unseen for help. In "
        "the ancient world people slept at sacred sites in the hope of receiving healing or a divinely inspired "
        "dream, above all in the Greek and Roman worlds, and Aristotle mentions a Sardinian custom of sleeping beside "
        "the heroes. A sick person or a troubled one came with a question and spent the night in a hall set aside for "
        "the sleepers, and in the morning looked for the meaning of what the dream had shown. The practice has a "
        "modern echo: psychologists still study dream incubation, fixing the mind on a problem before sleep in the "
        "hope that a dream will bring the answer, and artists and scientists have described solutions that came to "
        "them that way.",
  strategy="A quiet hall where people sleep in the hope of a guiding dream adds happiness, health and a Priest slot for the dream readers.",
  icon='A sleeper lying on a mat under a starry arch, a faint golden dream swirling above.')

# ---------------------------------------------------------------- Spinning (col 21)
B(key='HZ_FLAX_RETTING_POND', obs=('TECH_RAPID_PROTOTYPING', None), name='Flax Retting Pond', tech='TECH_HZ_SPINNING', adv='ADVISOR_ECONOMY',
  gates=[FRESH],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1)),
       ('BonusYieldChanges', bonus_yield([('BONUS_FLAX', (0, 1)), ('BONUS_HEMP', (0, 1))]))],
  props=[('WATER_POLLUTION', 1)],
  flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='fibre preparation: +2 production (+1 each with Flax, Hemp), +1 gold, water pollution +1; fresh water',
  pedia="Flax gives up its fibre only after it has begun to rot. The plant was first domesticated in the Fertile "
        "Crescent, and fragments of flax fabric from Catalhoyuk are about 9,000 years old. To free the long bast "
        "fibres from the woody stem, the harvested stalks are sunk in ponds, pits or slow water. There bacteria break "
        "down the pectin that binds fibre and wood together, and after some days the stems are lifted out, dried in "
        "the sun and cleaned of their woody core, ready for the spinner. Water retting gives a fine fibre for linen, "
        "but it is quicker and dirtier than dew retting on the open field: it pollutes the water and leaves a lasting "
        "smell. Hemp, nettles and jute are retted in the same way.",
  strategy="Soaking flax and hemp to free their fibres adds production and a little gold to a city by fresh water, "
           "at a small cost in clean water.",
  icon='Bundles of flax stalks weighed down with stones in a muddy pond, a wooden rake beside it.')

# ---------------------------------------------------------------- Ancestor Worship (col 22)
B(key='HZ_HAL_SAFLIENI_HYPOGEUM', name='Hal Saflieni Hypogeum', kind='WW', tech='TECH_ANCESTOR_WORSHIP',
  adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(0, 0, 5)), ('iHappiness', 3)],
  gp=(GP_PRO, 2),
  props=[('TOURISM', 3)],
  flav=[('RELIGION', 6), ('CULTURE', 6)],
  summary='underground sanctuary of the dead: +5 culture, +3 happy, Great Prophet 2, visitors',
  pedia="In 1902 workers cutting cisterns for new houses at Paola, on Malta, broke through the roof of a hidden "
        "world: three levels of halls, chambers and passages cut down into the soft limestone. The Hypogeum of Hal "
        "Saflieni may have been used from as early as 4000 BC until about 2500 BC as a sanctuary and a burial place, "
        "and archaeologists estimate that the remains of some 7,000 people were laid there. Its makers carved "
        "doorways and lintels like those of the island's megalithic temples, painted ceilings with red ochre spirals "
        "and honeycombs, and cut a resonant niche, now called the Oracle Room, that may have carried chanting or "
        "drumming through the halls. The clay figure known as the Sleeping Lady was found inside. To protect its "
        "delicate climate, only about eighty visitors a day may go down into it.",
  strategy="An underground sanctuary of the dead: culture, happiness, Great Prophet points and a few visitors.",
  icon='A dark rock-cut doorway with a carved lintel, red ochre spirals painted on the ceiling above.',
  splash='An underground hall carved from pale limestone, lit by a shaft of daylight from above, with trilithon '
         'doorways and corbelled ceilings painted in red ochre spirals; mourners with oil lamps carrying offerings '
         'down worn steps to chambers below.',
  palette='Honey limestone, red ochre and lamplight gold; hushed, ancient.')

B(key='HZ_ANCESTRAL_HALL', name='Ancestral Hall', tech='TECH_ANCESTOR_WORSHIP', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1),
       ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 1)]))],
  flav=[('CULTURE', 3), ('RELIGION', 2)],
  summary='the lineage honours its forebears: +2 culture, +1 happy, 1 Priest slot',
  pedia="Few customs are older or more widespread than honouring the dead of one's own family. In China, by "
        "traditional accounts, ancestor veneration goes back to the Xia, Shang and Zhou dynasties, and it has been "
        "called the bedrock faith of the Chinese. People who share a surname are organised into lineage societies "
        "that keep ancestral shrines for the rites; descent is traced through the male line and written down in "
        "genealogy books, and the elders of the clan and the parents represent the family in the worship. Ritual "
        "texts of the Zhou laid great weight on scent: sweet-smelling smoke was believed to reach the spirit world "
        "and to drive away the evil influences that caused illness.",
  strategy="A hall for the rites of the family's forebears adds culture, happiness and a Priest slot.",
  icon='A tiled hall with upturned eaves, incense smoke curling from a bronze burner before its door.')

# ---------------------------------------------------------------- Polytheism (col 22)
B(key='HZ_WHITE_TEMPLE_OF_URUK', name='White Temple of Uruk', kind='WW', tech='TECH_POLYTHEISM',
  adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(3, 0, 4)), ('iHappiness', 3),
       ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 1)]))],
  gp=(GP_PRO, 1),
  props=[('TOURISM', 2)],
  flav=[('RELIGION', 6), ('CULTURE', 4), ('GOLD', 2)],
  summary='the shining temple on its terrace: +4 culture, +3 gold, +3 happy, 1 Priest slot, Great Prophet 1, visitors',
  pedia="Uruk, in southern Mesopotamia, may have been the largest city in the world around 3100 BC. Its religious "
        "life gathered in two great precincts: the Eanna, the house of the goddess Inanna, and a district later "
        "named after the sky god Anu, a single massive terrace raised and enlarged through fourteen phases of "
        "building. Towards the end of the fourth millennium BC the White Temple was built on top of it. It stood "
        "about 21 metres above the plain, and its walls were covered with gypsum plaster that reflected the sun like "
        "a mirror, so that it could be seen from far across the land of Sumer; a paved limestone stairway climbed the "
        "terrace. It is often called the temple of Anu, but there is no evidence that he was worshipped there. A city "
        "of many gods gave each its own house, and some of their names are lost.",
  strategy="A gleaming temple raised high over the plain: culture, gold, happiness, a Priest slot, Great Prophet points and visitors.",
  icon='A white rectangular temple gleaming on top of a high sloping mud-brick terrace.',
  splash='A brilliant white-plastered temple with buttressed walls crowning a massive sloping terrace of mud brick, '
         'a long stairway climbing its face; a procession carrying offerings of grain and sheep; the flat green '
         'plain of Sumer with reed houses and canals spreading out below under a hot sky.',
  palette='Gypsum white, mud-brick tan and canal blue; radiant, solemn.')

B(key='HZ_VOTIVE_STATUE_WORKSHOP', obs=('TECH_RAPID_PROTOTYPING', None), name='Votive Statue Workshop', tech='TECH_POLYTHEISM', adv='ADVISOR_CULTURE',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1, 0, 1))],
  flav=[('CULTURE', 3), ('PRODUCTION', 2)],
  summary='carvers of praying figures: +2 production, +1 gold, +1 culture',
  pedia="In the temples of early Sumer a worshipper could leave a statue to pray in his or her place. In the "
        "excavation season of 1933-34, an expedition of the Oriental Institute of Chicago led by Henri Frankfort "
        "found twelve such figures beneath the floor of a temple of the god Abu at Tell Asmar, ancient Eshnunna, "
        "neatly stacked in a pit beside the altar. They date from the Early Dynastic period, between about 2900 and "
        "2550 BC, and stand 21 to 72 centimetres high; most are of gypsum, with clasped hands and huge eyes inlaid "
        "with shell and black limestone, and one has pupils of lapis lazuli. Some carry a name and a prayer on the "
        "back. Frankfort thought that priests buried old or damaged statues to make room for new ones, so there was "
        "always work for the carvers.",
  strategy="Carvers of praying figures for the temples add production, gold and culture.",
  icon='A small stone figure with clasped hands and huge inlaid eyes on a carver\'s bench, chisels beside it.')

# ---------------------------------------------------------------- Standardization (col 23)
B(key='HZ_RATION_BOWL_WORKSHOP', obs=('TECH_ASSEMBLY_LINE', None), name='Ration Bowl Workshop', tech='TECH_STANDARDIZATION', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(1, 2)), ('CommerceChanges', commerce(1))],
  flav=[('PRODUCTION', 4), ('GROWTH', 3)],
  summary='mould-made bowls of one measure: +1 food, +2 production, +1 gold',
  pedia="About three quarters of all the pottery found at the sites of the Uruk culture of Mesopotamia, in the "
        "fourth millennium BC, are plain, coarse bowls with a slanting rim. The first were found at Susa in 1897, "
        "and they turn up by the thousand, often whole, in great discarded heaps. Most scholars think they were "
        "pressed in a mould, which made mass production easy, and at Chogha Mish their volumes cluster around 700 "
        "millilitres. Many archaeologists read them as standard measures for grain rations paid to labourers, used "
        "once or twice and thrown away; others think bread was baked and handed out in them. Either way they are one "
        "of the first signs of a standard measure made by the thousand.",
  strategy="Mass-produced bowls of a standard measure add food, production and a little gold.",
  icon='A stack of identical rough clay bowls with slanting rims beside a mould and a sack of barley.')

# ---------------------------------------------------------------- Lead Working (col 24)
B(key='HZ_CUPELLATION_HEARTH', obs=('TECH_ATOMIC_SCALE_ENGINEERING', None), name='Cupellation Hearth', tech='TECH_LEAD_WORKING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(2)),
       ('BonusYieldChanges', bonus_yield([('BONUS_SILVER_ORE', (0, 0, 1)), ('BONUS_LEAD_ORE', (0, 0, 1))]))],
  props=[('AIR_POLLUTION', 1)],
  flav=[('GOLD', 4), ('PRODUCTION', 2)],
  summary='silver parted from lead: +1 production, +2 gold (+1 commerce each with Silver Ore, Lead Ore), air pollution +1',
  pedia="Pure silver is rare in nature; most of it lies hidden in lead ores such as galena and cerussite. The first "
        "silver known was used in Anatolia and Mesopotamia in the fourth and third millennia BC, and since the Early "
        "Bronze Age it was won by smelting such ores and then refining the lead away. The method is cupellation: the "
        "silver-bearing lead is melted again in a shallow hearth, at about a thousand degrees, in a stream of air. "
        "The lead turns to litharge, a molten oxide that is skimmed off or soaks into the lining of the hearth, and "
        "a bright bead of silver remains. Worked on a great scale at the mines of Laurion, the same process helped "
        "Athens build its fleet of 200 triremes by 480 BC, and on a small scale it became the assayer's test of the "
        "metal in jewellery and coins.",
  strategy="Refining silver out of lead adds gold and a little production, more with Silver Ore or Lead Ore, but "
           "fouls the air a little.",
  icon='A shallow glowing hearth with a bright silver bead at its centre, bellows at the side.')

# ---------------------------------------------------------------- Negotiation (col 24)
B(key='HZ_KARUM_OF_KANESH', name='Karum of Kanesh', kind='WW', tech='TECH_NEGOTIATION', adv='ADVISOR_ECONOMY',
  eff=[('iTradeRoutes', 2), ('CommerceChanges', commerce(6)), ('iTradeRouteModifier', 50),
       ('SpecialistCounts', specs([('SPECIALIST_MERCHANT', 2)]))],
  gp=(GP_MER, 2),
  flav=[('GOLD', 7), ('GROWTH', 2)],
  summary='a merchants\' quarter abroad: +2 trade routes, +50 percent trade route yield, +6 gold, 2 Merchant slots, Great Merchant 2',
  pedia="About 20 kilometres north-east of Kayseri in central Anatolia rises the mound of Kultepe, ancient Kanesh. "
        "At the beginning of the second millennium BC merchants from the city of Assur settled in its lower town and "
        "founded a karum, the Assyrian word for a trading district, below the palaces and temples of the local kings "
        "on the mound. It became the administrative and distribution centre of the whole network of Assyrian trading "
        "colonies in Anatolia. The trade was run by families rather than the state, and the private houses of the "
        "karum have yielded more than 23,000 clay tablets in cuneiform, the records of business between the colony "
        "and Assur and between Assyrian merchants and the local people. Women took part: Zizizi, the wife of a "
        "merchant, became a moneylender there, and her letters home survive. The local names in the tablets are the "
        "oldest record of any Indo-European language.",
  strategy="A foreign merchants' quarter living on agreements with its hosts: extra trade routes, richer trade "
           "routes, gold, Merchant slots and Great Merchant points.",
  icon='A clay tablet in its clay envelope, sealed with a cylinder seal, in front of a loaded donkey.',
  splash='A walled Bronze Age trading quarter at the foot of a great mound crowned by a palace: flat-roofed merchant '
         'houses, donkey caravans with bales of cloth and tin ingots arriving through a gate, scribes in a courtyard '
         'rolling cylinder seals over clay envelopes; the snow-capped cone of a volcano on the horizon.',
  palette='Clay brown, wool white and tin grey under a pale Anatolian sky; bustling, shrewd.')

# ---------------------------------------------------------------- Pulley (col 24)
B(key='HZ_HOISTING_YARD', obs=('TECH_STEAM_POWER', None), name='Hoisting Yard', tech='TECH_PULLEY', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1)), ('iDefense', 10)],
  flav=[('PRODUCTION', 5), ('GOLD', 1)],
  summary='blocks and tackle for builders: +2 production, +1 gold, +10 percent defence',
  pedia="A pulley is a grooved wheel on an axle that carries a rope. With it a load can be lifted by pulling down "
        "instead of heaving up, and several wheels joined in a block and tackle multiply the force of the pull. The "
        "earliest evidence of pulleys comes from Egypt in the Twelfth Dynasty, between 1991 and 1802 BC, and from "
        "Mesopotamia early in the second millennium BC. Hero of Alexandria counted it among the six simple machines "
        "used to lift weights, and Plutarch tells how Archimedes, with a compound pulley, drew a fully laden ship "
        "towards him as if it were gliding through the water. A hoisting yard keeps the ropes, wheels, beams and "
        "trained crews that let builders raise stone, timber and loads to the top of a wall.",
  strategy="Ropes, wheels and trained crews to lift heavy loads add production and stronger walls, and hired out "
           "they earn a little gold.",
  icon='A tall timber shear-leg crane with a three-wheeled block and tackle hoisting a stone block onto a half-built '
       'wall, a crew hauling on the rope.')

B(key='HZ_DRAW_WELL', obs=('TECH_NEW_URBANISM', None), name='Draw Well', tech='TECH_PULLEY', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 2), ('YieldChanges', yields(1))],
  flav=[('GROWTH', 4)],
  summary='rope and wheel over a well shaft: +2 health, +1 food',
  pedia="People have dug down to groundwater since the Neolithic. The oldest reliably dated well, at "
        "Kissonerga-Mylouthkia on Cyprus, was driven through limestone around 8400 BC to reach water eight metres "
        "down, and wood-lined wells of the Linear Pottery culture in central Europe date to about 5300 BC. For "
        "thousands of years the water came up by hand, in buckets on a rope. The pulley, known in Egypt and "
        "Mesopotamia by the early second millennium BC, made the work easier: a wheel set in a frame over the shaft "
        "lets the drawer pull down instead of hauling up, and the bucket rises straight without scraping the walls. "
        "A covered draw well in the middle of a town gives clean water close at hand.",
  strategy="A covered well with a rope and wheel brings clean water close at hand: health and a little food.",
  icon='A round stone well with a wooden frame on top, a rope running over a wheel to a dangling bucket.')

# ---------------------------------------------------------------- Folk Medicine (col 25)
B(key='HZ_HEALING_WELL', obs=('TECH_NANOTROIDS', None), name='Healing Well', tech='TECH_FOLK_MEDICINE', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('iHappiness', 2)],
  flav=[('GROWTH', 3), ('RELIGION', 1)],
  summary='a spring visited for cures: +1 health, +2 happy',
  pedia="Across Europe and far beyond, certain springs and wells were believed to heal. The water of a holy well "
        "was thought to carry the power of a guardian spirit or, later, of a Christian saint, and holy wells "
        "became places of ritual and pilgrimage, where people came to pray and to leave votive offerings. In Celtic "
        "lands strips of cloth are often tied to the trees beside such wells, the so-called clootie wells. In ancient Greece and Rome the springs had their nymphaea, monuments to the nymphs who lived "
        "in them, and in England named springs lie close to Neolithic and Iron Age monuments, such as the "
        "Swallowhead Springs near Silbury Hill, which suggests that their reverence is very old.",
  strategy="A spring visited for its cures adds health and happiness.",
  icon='A small stone-lined spring under an old tree whose branches are hung with strips of cloth.')

# ---------------------------------------------------------------- Fire-Setting (col 25)
B(key='HZ_GREAT_ORME_MINES', name='Great Orme Mines', kind='WW', tech='TECH_HZ_FIRE_SETTING',
  adv='ADVISOR_ECONOMY',
  gates=[HILLS],
  eff=[('YieldChanges', yields(0, 7)), ('CommerceChanges', commerce(3)),
       ('BonusYieldChanges', bonus_yield([('BONUS_COPPER_ORE', (0, 2))]))],
  gp=(GP_ENG, 2),
  flav=[('PRODUCTION', 8), ('GOLD', 2)],
  summary='the great Bronze Age copper mine: +7 production, +3 gold, +2 production more with Copper Ore, Great '
          'Engineer 2; hills near the city',
  pedia="The Great Orme is a limestone headland on the north coast of Wales, beside Llandudno, with rich seams of "
        "copper ore in its dolomite. Large-scale mining began there about 4,000 years ago, in the Bronze Age. Miners "
        "followed the green ore, malachite, deep into the rock with stone hammers and tools of bone, and the "
        "workings were most productive between 1700 and 1400 BC. By about 1600 BC no other copper mine in Britain "
        "was still open, because none could compete with it. Up to 1,760 tonnes of copper are estimated to have "
        "been mined there, enough for about 2,000 tons of bronze. When the easy ore was gone the mine was abandoned, "
        "and it was not worked again until the late seventeenth century.",
  strategy="The great copper mine of the Bronze Age: strong production, some gold and Great Engineer points, more "
           "with Copper Ore. Needs hills near the city.",
  icon='A narrow tunnel in green-streaked rock lit by a tallow lamp, a bone pick and stone hammer on the floor.',
  splash='A grassy limestone headland above a grey sea, its flank opened into pits and dark tunnel mouths; Bronze Age '
         'miners carrying baskets of green malachite ore out by lamplight, others crushing ore with round stone '
         'hammers; smoke from a smelting fire drifting over the bay.',
  palette='Malachite green, limestone grey and fire orange; toiling, rugged.')

# ---------------------------------------------------------------- Falconry (col 27)
B(key='HZ_HAWK_MEWS', obs=('TECH_ENVIRONMENTAL_ECONOMICS', None), name='Hawk Mews', tech='TECH_FALCONRY', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(2)), ('iHappiness', 1)],
  flav=[('GROWTH', 3), ('CULTURE', 2)],
  summary='hawks kept, moulted and trained: +2 food, +1 happy',
  pedia="Falconry, the hunting of wild game with trained birds of prey, may have begun in Mesopotamia; the earliest "
        "accounts date to around 2000 BC, and Chinese records describe it by 680 BC. A falconer's birds need a home "
        "of their own, and the English word for it, mews, comes from the French muer, to moult: the mews was where a "
        "hawk was confined while it moulted. The king's falcons were kept "
        "in the King's Mews at Charing Cross in London from 1377, and when royal stables were later built on the same "
        "site the word passed to stables and then to the lanes behind town houses. Falconers still call their "
        "birds' housing a mews, and in 2010 falconry was added to UNESCO's list of the Intangible Cultural Heritage "
        "of Humanity.",
  strategy="A house for hunting hawks puts game on the table and gives the pleasure of the hunt.",
  icon='A low timber shed with slatted windows beside a sand-floored yard, three hawks tethered on block perches.')

B(key='HZ_ROYAL_HAWK_HOUSE', name="Royal Hawk House", kind='NW', tech='TECH_FALCONRY',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 0, 4)), ('iHappiness', 2),
       ('UnitCombatFreeExperiences', ('raw', [('UnitCombatFreeExperience', [('UnitCombatType', 'UNITCOMBAT_RECON'),
                                                                            ('iExperience', 2)])]))],
  flav=[('CULTURE', 5), ('MILITARY', 2)],
  summary='the king\'s falconers and their birds: +4 culture, +2 happy, +2 experience for recon units',
  pedia="Hunting with trained birds of prey was a sport of rulers almost from the first. The art may have begun in "
        "Mesopotamia, where the earliest accounts date to around 2000 BC, though scholars still argue whether those "
        "early texts and pictures show true falconry or only people with birds; Chinese records describe it by 680 "
        "BC. A court that hunted with hawks needed a house for them and men to keep them: trappers, trainers and "
        "keepers who fed the birds, nursed them through the moult and carried them to the field. In Japan the "
        "chronicle Nihon Shoki says that falconry came from the mainland in 359, brought by Sakenokimi, a noble of "
        "the Korean kingdom of Baekje, in the reign of Emperor Nintoku, and from the outset the court tried to keep "
        "the sport to itself. Its most famous descendant in Europe was the Grand Falconer of France, a great "
        "officer of the royal household from 1406 until the Revolution.",
  strategy="Once in a nation, the ruler's hawk house and its falconers: culture and happiness in its city and "
           "experience for scouts and other recon units trained there.",
  icon='A royal falconer in a rich robe on horseback, a hawk on his raised gloved fist, a palace gate behind.',
  splash='A royal hunting party riding out from a palace gate across open grassland, falconers with hooded hawks on '
         'their gloves, a hawk stooping on a heron in a pale sky, mews of slatted wood beside the gate.',
  palette='Grass green, leather brown and sky grey; brisk, noble.')

# ---------------------------------------------------------------- Abacus (col 27)
B(key='HZ_ROYAL_COUNTING_TABLE', name='Royal Counting Table', kind='NW', tech='TECH_HZ_ABACUS', adv='ADVISOR_ECONOMY',
  eff=[('CommerceModifiers', commerce(20)), ('CommerceChanges', commerce(6)), ('iMaintenanceModifier', -25)],
  flav=[('GOLD', 7)],
  summary='the treasurers reckon the revenue with counters: +6 gold, +20 percent gold, -25 percent maintenance',
  pedia="Before written sums were easy, a treasury counted with stones. The Sumerians may have had a counting board "
        "between 2700 and 2300 BC, and the Greek historian Herodotus wrote that the Egyptians moved their pebbles "
        "from right to left, the opposite of the Greek way. The Greek abacus was a table of wood or marble ruled "
        "with lines, on which counters of wood or metal were laid and moved to add up a reckoning; Persians used "
        "such boards from about 600 BC. The Darius Vase, found in 1851, shows a treasurer holding a wax tablet in "
        "one hand while he moves counters on a table with the other, and the Salamis Tablet, a slab of white marble "
        "about one and a half metres long from about 300 BC, is the oldest counting board yet found. The custom "
        "lasted for two thousand years: the medieval English Exchequer took its name from the chequered cloth on "
        "which its counters were laid.",
  strategy="Once in a nation, the royal table where every collector's money is reckoned with counters: gold, a "
           "strong gold bonus and lower upkeep in its city.",
  icon='A long white marble table ruled with lines and crosses, small bronze counters laid out on it, a wax tablet beside.',
  splash='A columned treasury hall of a Persian palace, a royal treasurer at a long marble counting table moving '
         'bronze counters along ruled lines, tribute bearers with sacks of silver waiting, scribes keeping the tally.',
  palette='Marble white, bronze and royal purple; exact, prosperous.')

# ---------------------------------------------------------------- Piracy (col 27)
B(key='HZ_RAIDERS_BEACH_CAMP', name="Raiders' Beach Camp", tech='TECH_PIRACY', adv='ADVISOR_MILITARY',
  gates=[WATER],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('DomainFreeExperiences', domxp([('DOMAIN_SEA', 2)]))],
  flav=[('MILITARY', 4), ('GOLD', 2)],
  summary='sea raiders\' base: +2 production, +2 gold, +2 experience for ships; coast',
  pedia="Around 1200 BC, at the end of the Late Bronze Age, raiders from the sea fell upon Egypt and the coasts of "
        "the eastern Mediterranean. Egyptian records name some of them, among them the Lukka, the Peleset and the "
        "Sherden, and the reliefs of Ramesses III at Medinet Habu show them in battle; modern scholars call them the "
        "Sea Peoples. Already in the second year of Ramesses II an attack of the Sherden on the Nile Delta was beaten "
        "off and some of the pirates were captured, and a stela from Tanis speaks of the constant threat they posed "
        "to Egypt's coasts. A raiders' beach camp is where such crews drew up their ships, mended them, shared out "
        "what they had taken and waited for the next season of raiding.",
  strategy="A base for sea raiders trains ships, repairs hulls and brings in some loot. Needs the coast.",
  icon='Two long dark ships drawn up on a pebble beach, tents and a camp fire behind them.')

B(key='HZ_PLUNDER_MARKET', name='Plunder Market', tech='TECH_PIRACY', adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(3)), ('iHappiness', 1), ('iTradeRoutes', 1)],
  props=[('CRIME', 1)],
  flav=[('GOLD', 5)],
  summary='spoils sold on: +3 gold, +1 trade route, +1 happy, crime +1',
  pedia="Piracy is robbery by ship-borne attackers, at sea or on a coast, for cargo, valuables or hostages, and "
        "what pirates take they must sell. The earliest documented piracy dates from the fourteenth century BC, "
        "when the raiders now called the Sea Peoples attacked the ships of the Aegean and the Mediterranean. In "
        "early Greece the trade was no disgrace: the Iliad and the Odyssey treat raiding as a normal and even "
        "honourable way of making a living. A plunder market is where the spoils came ashore, to be sold on by "
        "dealers who did not ask too many questions: bronze and cloth, wine and oil, fine goods from distant "
        "workshops. It made some towns rich and drew a dangerous crowd.",
  strategy="Selling the spoils of raiding brings gold, traders who ask no questions and some cheap luxuries, at a "
           "cost in crime.",
  icon='A market stall heaped with bronze vessels, rolled cloth and amphorae, a shady dealer behind it.')

# ---------------------------------------------------------------- Soap Making (col 27)
B(key='HZ_WOOL_SCOURING_YARD', obs=('TECH_NOVUS_CHEMISTRY', None), name='Wool Scouring Yard', tech='TECH_SOAP_MAKING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('BonusYieldChanges', bonus_yield([('BONUS_SHEEP', (0, 1))]))],
  props=[('WATER_POLLUTION', 1)],
  flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='raw wool washed with alkali: +2 production, +2 gold, +1 production more with Sheep, water pollution +1',
  pedia="A fleece fresh from the sheep is greasy wool, coated with grease or yolk, a mixture of dried sweat, oil "
        "and lanolin, together with dirt and burrs. Before it can be spun or dyed it must be "
        "scoured, and the oldest scouring agents were local and humble: stale urine, called lant, and lixivium, a "
        "solution of alkaline salts leached from wood ashes, which turn the fats into soluble salts that wash away. "
        "Soap did the same work better, and early documents from Egypt mention a soap-like substance used in "
        "preparing wool for weaving. In the old cloth trades scouring was part of fulling, in which the woven cloth "
        "was cleaned and then pounded thick. A scouring yard is a place of vats, smells and running water.",
  strategy="Washing raw wool for the spinners adds production and gold, more with Sheep, at a small cost in clean "
           "water.",
  icon='A wooden vat of steaming soapy water with wet white fleece being lifted out on a pole.')


# ====================================================================================== WRITE
def main():
    import emit_r17a2 as X
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_fq', sys.modules[__name__])
    main()
