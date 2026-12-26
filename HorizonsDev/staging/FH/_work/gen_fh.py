# -*- coding: ascii -*-
"""Generator for Horizons batch FH (round 17 "Mosaic", Ancient II, columns 28-34): 24 buildings and wonders on the
thin technologies of research/thin_techs_r17.tsv rows FH.

    python -B gen_fh.py

ONE table (SPEC, below) holds every name, number and text; emit_r17a2.py (same folder) writes
  Modules/Horizons/Horizons_FH_CIV4BuildingInfos.xml, Modules/Horizons/Horizons_FH_CIV4ArtDefines_Building.xml,
  XML/GameText/Modules/Horizons/Horizons_FH_CIV4GameText.xml, _work/art_FH.tsv
Prices: content/r17/tools/cost_r17.py price(kind, tech) at every run. Worth: content/r17/tools/value_r17.py.
Sources of every fact: notes_FH.md section 3 (fetched pages under _work/src). Never hand-edit the generated files.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r17a2 import commerce, yields, props, terrains, specs, bonus_yield  # noqa: E402,F401

BATCH = 'FH'
TITLE = 'Ancient II'
SPEC = []

GP_ENG, GP_PRO, GP_MER, GP_ART, GP_SCI = ('UNIT_GREAT_ENGINEER', 'UNIT_PROPHET', 'UNIT_MERCHANT', 'UNIT_ARTIST',
                                          'UNIT_SCIENTIST')
HILLS = ('PrereqOrTerrain', terrains(['TERRAIN_HILL']))


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('props', [])
    k.setdefault('once', [])
    k.setdefault('obs', None)
    k.setdefault('kind', 'REG')
    SPEC.append(k)


# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- Candle Making (col 28)
B(key='HZ_TALLOW_RENDERING_HOUSE', obs=('TECH_RAPID_PROTOTYPING', None), name='Tallow Rendering House', tech='TECH_CANDLE_MAKING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(2)),
       ('BonusYieldChanges', bonus_yield([('BONUS_COW', (0, 0, 1)), ('BONUS_SHEEP', (0, 0, 1)),
                                          ('BONUS_PIG', (0, 0, 1))]))],
  flav=[('GOLD', 4), ('PRODUCTION', 2)],
  summary='suet melted down for candles and soap: +1 production, +2 gold, +1 commerce with Cow, Sheep, Pig',
  pedia="Tallow is the rendered fat of cattle, sheep or pigs. The suet is melted down, and the solid matter left "
        "behind, the cracklings or greaves, is strained away; what remains sets hard as it cools. Tallow was long used "
        "to make moulded candles, and even after more convenient wax candles became available it stayed the cheaper "
        "choice. For those too poor even for a homemade moulded candle there was the tallow dip, a reed dipped in "
        "melted tallow, or a strip of cloth burning in a saucer of tallow grease, called for its low cost a farthing "
        "dip or a penny dip. Tallow also went into soap and served for frying and, much later, for greasing engines. "
        "A rendering house turned the fat of the butchers' yards into a stock for chandlers and soap makers.",
  strategy="Renders the fat of the herds for candle and soap makers: a little production and gold, more commerce with "
           "Cow, Sheep or Pig.",
  icon='A large iron cauldron of melting fat over a fire, pale blocks of set tallow stacked beside it.')

# ---------------------------------------------------------------- Divination (col 28)
B(key='HZ_ORACLE_BONE_WORKSHOP', name='Oracle Bone Workshop', tech='TECH_DIVINATION', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 2, 2)), ('iHappiness', 1)],
  flav=[('SCIENCE', 3), ('RELIGION', 3)],
  summary='Shang pyromancy on bone and shell: +2 research, +2 culture, +1 happy',
  pedia="In the Late Shang period, in the thirteenth to eleventh centuries BC, diviners at the royal court of China "
        "put questions to the gods and ancestors on ox shoulder blades and turtle shells. The bone was prepared, heat "
        "was applied with a metal rod until it cracked, and the diviner read the pattern of cracks and wrote the "
        "question and the answer on the piece itself. The questions concerned the weather, the planting of crops, the "
        "fortunes of the royal family and the outcome of wars. The bones were rediscovered in 1899, when Wang Yirong, "
        "a collector of bronzes, recognised their marks as ancient Chinese writing; the official excavations at "
        "Anyang between 1928 and 1937 recovered some twenty thousand pieces. They bear the earliest known large body of "
        "Chinese writing.",
  strategy="Diviners who crack and inscribe bone add research, culture and a little happiness.",
  icon='A cracked turtle plastron covered in carved characters, a bronze rod glowing at its edge.')

# ---------------------------------------------------------------- Leisure (col 28)
B(key='HZ_BANQUET_HALL', obs=('TECH_CULTURAL_EVOLUTION', None), name='Banquet Hall', tech='TECH_LEISURE', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 2), ('SpecialistCounts', specs([('SPECIALIST_ARTIST', 1)]))],
  gp=(GP_ART, 1),
  flav=[('CULTURE', 4), ('GROWTH', 2)],
  summary='feasts with music and dance: +2 happy, 1 Artist slot, Great Artist 1',
  pedia="The feast is among the oldest pictures of leisure. On the inlaid box from the Royal Cemetery of Ur called the "
        "Standard of Ur, found in a royal tomb of about 2550 BC, one side shows a war and the other a banquet: seated "
        "men raise their cups while a lyre player and perhaps a singer perform. In Egypt, the painted tomb of Nebamun, a scribe and "
        "grain counter at Thebes around 1350 BC, showed dancing girls at a banquet, a garden with a "
        "pond, and the owner hunting fowl in the marshes; its scenes are now in the British Museum. A banquet hall "
        "gathered the town's notables to eat, drink and listen, and it kept musicians, dancers and singers in work.",
  strategy="Feasts, music and dancing make the city happier, keep an Artist at work and draw a few Great Artist points.",
  icon='A low table laden with bread and fruit, a lyre leaning against it, raised cups around.')

# ---------------------------------------------------------------- Matriarchy (col 29): two ordinary, no true anchor
B(key='HZ_MOTHERS_CLAN_HOUSE', name="Mothers' Clan House", tech='TECH_MATRIARCHY', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(2)), ('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  flav=[('GROWTH', 4), ('CULTURE', 2)],
  summary='a house of families joined through the mothers: +2 food, +1 happy, +1 culture',
  pedia="In many societies kinship is reckoned through the mother: a child is born into its mother's clan, and "
        "property and standing pass down the female line. How old such matrilineal kinship is cannot be read "
        "straight from the ground, but clues exist. In Neolithic China, richly furnished tombs of young women and "
        "the collective burials of the early Yangshao culture have been read as signs of matrilineal clans, which "
        "later gave way to families reckoned through the father. Ancient DNA from Fujia in Shandong, a village of "
        "about 2700 BC, points to wives staying among their own kin and to a preference for the mother's line. The "
        "Greek historian Herodotus is cited as saying that the Lycians of Asia Minor still reckoned descent through "
        "their mothers, as the Carians did, and ancient DNA shows the same pattern among the Celts of Iron Age "
        "Britain. A clan house of one mother line kept its families, its food and its hearths together.",
  strategy="A great house of families joined through their mothers adds food, happiness and a little culture.",
  icon='A long low house of timber, wattle and thatch in a ditched village, women grinding grain at its door.')

B(key='HZ_LADY_PHYSICIANS_HALL', obs=('TECH_NANOTROIDS', None), name="Lady Physicians' Hall", tech='TECH_MATRIARCHY', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 2)],
  props=[('DISEASE', -1)],
  flav=[('GROWTH', 4)],
  summary="women healers and the care of mothers: +2 health, less disease",
  pedia="Egyptian medicine gave much of its attention to women. Gynaecology and obstetrics were among its chief "
        "concerns, and the Kahun Gynaecological Papyrus, written around 1825 BC, is the oldest surviving treatise on "
        "gynaecology, conception and contraception; later papyri dealt with pregnancy and anatomy. Women also "
        "practised. The lady Peseshet, who lived around 2400 BC, may be the first female doctor on record: a stela in "
        "the tomb of Akhethotep, possibly her son, names her with a title that has been translated as Lady Overseer of "
        "the Lady Physicians. The reading is not certain, but it suggests that women physicians formed a body with an "
        "overseer of their own. A hall of such healers tended mothers and children first.",
  strategy="Women healers caring for mothers and children add health and push back disease.",
  icon='A seated woman healer holding a small jar of salve, papyrus scrolls and a basin beside her.')

# ---------------------------------------------------------------- Resurrection (col 29)
B(key='HZ_OSIREION', name='Osireion', kind='WW', tech='TECH_RESURRECTION', adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(3, 0, 5)), ('iHappiness', 2), ('iHealth', 2),
       ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 1)]))],
  gp=(GP_PRO, 2),
  props=[('TOURISM', 2)],
  flav=[('RELIGION', 6), ('CULTURE', 4)],
  summary="Seti I's underground cenotaph for Osiris: +5 culture, +3 gold, +2 happy, +2 health, 1 Priest slot, "
          "Great Prophet 2, visitors",
  pedia="Behind the temple of Seti I at Abydos, far below its foundations, lies the Osireion, believed to be the "
        "cenotaph of that king, who ruled from about 1294 to 1279 BC. It was built of very large blocks, limestone "
        "faced with sandstone, and roofed with great granite beams. In its central hall a stone-paved island rises "
        "from a channel of water that is at least ten metres deep and fed from underground, so that it may also have "
        "served as a well. A mark found by excavators gives its ancient name, Menmaatre is Beneficial to Osiris, the "
        "god of the dead and of rising again, and later priests called it the hidden place of the Underworld. Strabo "
        "saw it in the first century BC. Flinders Petrie and Margaret Murray rediscovered it in 1902 and 1903.",
  strategy="A sunken shrine of Osiris built around a deep spring: culture, gold, happiness, health, a Priest slot "
           "and Great Prophet points.",
  icon='Massive granite pillars around a square stone island ringed by dark water.',
  splash='A sunken hall of colossal granite pillars and beams below desert level, a paved island in the centre '
         'surrounded by a channel of still dark water, light falling in from above, the white columns of a temple '
         'rising behind on higher ground.',
  palette='Red granite, sandstone and deep green water; still, solemn.')

B(key='HZ_FUNERARY_PAPYRUS_WORKSHOP', obs=('TECH_MODERN_SANITATION', None), name='Funerary Papyrus Workshop', tech='TECH_RESURRECTION',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(2, 0, 2)), ('iHappiness', 1),
       ('BonusYieldChanges', bonus_yield([('BONUS_PAPYRUS', (0, 0, 1))]))],
  flav=[('CULTURE', 4), ('GOLD', 2)],
  summary='Books of the Dead made to order: +2 gold, +2 culture, +1 happy, +1 commerce with Papyrus',
  pedia="From the start of the New Kingdom, around 1550 BC, wealthy Egyptians were buried with a Book of the Dead, a "
        "papyrus of spells to guide the dead through the underworld to the judgement before Osiris; its own name was "
        "the Spells of Coming Forth by Day. Such books were made to order by scribes, commissioned for one's own "
        "funeral or by the family of someone just dead. They were costly: one source gives the price of a scroll as a "
        "deben of silver, perhaps half a labourer's yearly pay. Many were made ahead in funerary workshops with spaces "
        "left for the owner's name, which was written in later, in another hand. The finest known example is the "
        "Papyrus of Ani, a scribe.",
  strategy="Scribes copying the spells of the afterlife for paying clients add gold, culture and a little "
           "happiness, more with Papyrus.",
  icon='An unrolled papyrus with painted figures and columns of hieroglyphs, a reed pen and ink palette on it.')

# ---------------------------------------------------------------- Specialization (col 29)
B(key='HZ_CRAFTSMENS_QUARTER', name="Craftsmen's Quarter", tech='TECH_SPECIALIZATION', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1)), ('YieldModifiers', yields(0, 5)),
       ('SpecialistCounts', specs([('SPECIALIST_ENGINEER', 1)]))],
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  summary='each trade to its own street: +2 production, +5 percent production, +1 gold, 1 Engineer slot',
  pedia="When towns grew large enough, no one needed to do every task any more: one family made pots, another wove "
        "cloth, another worked metal, and each grew better at its own work. Division of labour of this kind is seen "
        "in Sumer, where the allotment of jobs in some cities went together with growing trade and dependence of one "
        "household on another. Greek thinkers later explained the city itself this way; in Plato's Republic the state "
        "begins because it needs a farmer, a builder, a weaver, a shoemaker and a few others, each doing one thing. "
        "A quarter of such workshops "
        "let each craft keep to its trade and trade with the rest.",
  strategy="A district of specialised workshops adds production, a little gold and an Engineer slot.",
  icon='A narrow street of open workshop fronts, a potter, a weaver and a smith side by side.')

# ---------------------------------------------------------------- Gears (col 30)
B(key='HZ_SAQIYAH', obs=('TECH_ENVIRONMENTAL_ECONOMICS', None), name='Saqiyah', tech='TECH_GEARS', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(2, 1)), ('iHealth', 1),
       ('BonusYieldChanges', bonus_yield([('BONUS_COW', (1, 0, 0)), ('BONUS_DONKEY', (1, 0, 0))]))],
  flav=[('GROWTH', 5), ('PRODUCTION', 2)],
  summary='animal-turned geared water wheel: +2 food, +1 production, +1 health, +1 food with Cow, Donkey',
  pedia="The saqiyah, also called the Persian wheel, is a machine for lifting water. Draught animals, oxen or donkeys, walk "
        "in a circle turning a horizontal wheel, which drives a vertical wheel through a shaft; the vertical wheel "
        "carries clay pots on its rim or, in the old Middle Eastern form, on a double chain called a pot garland, "
        "which can raise water from ten to twenty metres down. Because animals and not the stream drive it, it can raise water from a still "
        "well, unlike a noria. It may have been invented in Ptolemaic Egypt, Iran, Kush or India, and Kush knew it "
        "from the third century BC; hundreds of thousands once turned in the Nile valley.",
  strategy="Geared wheels turned by draught animals lift water to the fields: food, production and health, more food "
           "with Cow or Donkey.",
  icon='A large wooden wheel hung with clay pots, a pegged gear wheel and a yoked ox walking a circle.')

# ---------------------------------------------------------------- Locks (col 30)
B(key='HZ_STRONG_ROOM', obs=('TECH_BIOMETRIC_WARFARE', None), name='Strong Room', tech='TECH_LOCKS', adv='ADVISOR_ECONOMY',
  eff=[('CommerceModifiers', commerce(10)), ('CommerceChanges', commerce(3))],
  props=[('CRIME', -1)],
  flav=[('GOLD', 5)],
  summary='a locked store for the town\'s valuables: +10 percent gold, +3 gold, less crime',
  pedia="Locks have been in use for more than six thousand years; one early example was found in the ruins of "
        "Nineveh, the capital of ancient Assyria. Locks of this kind were developed into the Egyptian wooden pin "
        "lock, which had a bolt, a fixture on the door and a key. When the key was inserted it lifted pins out of "
        "holes drilled in the bolt so that the bolt could slide; when the key was removed, the pins dropped partway "
        "into the bolt and held it fast. With such a lock a merchant, a temple or a town could keep grain, metal and "
        "records behind one door, and the holder of the key became a person of trust. A strong room made stored "
        "wealth safer to keep and harder to steal.",
  strategy="A locked store for valuables raises gold and cuts crime a little.",
  icon='A heavy wooden door with a long wooden bolt and a large pin-lock key beside it.')

# ---------------------------------------------------------------- Magic (col 30)
B(key='HZ_EXORCISTS_HOUSE', obs=('TECH_CULTURAL_EVOLUTION', None), name="Exorcist's House", tech='TECH_MAGIC', adv='ADVISOR_RELIGION',
  eff=[('iHealth', 1), ('iHappiness', 1), ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 1)]))],
  props=[('DISEASE', -1)],
  flav=[('RELIGION', 3), ('GROWTH', 3)],
  summary='Mesopotamian ashipu healers: +1 health, +1 happy, 1 Priest slot, less disease',
  pedia="In ancient Mesopotamia the ashipu, a word translated as exorcist, was both priest and healer. The ashipu "
        "were scholars and practitioners of diagnosis and treatment, and their craft, called ashiputu, used "
        "incantations and rituals to fight sorcery and to cure disease; Babylonian tradition held that their texts "
        "were very old, written in the end by Enki, the god of wisdom and of exorcism. At the Assyrian court the "
        "ashipu directed medical treatment: they read the signs on a patient's body to predict the course of an "
        "illness, and then offered incantations and magic together with the remedies the diagnosis called for. In "
        "their world science, religion and magic were not yet separated.",
  strategy="Healer-priests who diagnose and chant add health, happiness and a Priest slot and push back disease.",
  icon='A clay tablet of incantations beside a small protective figurine and a bowl of burning herbs.')

# ---------------------------------------------------------------- Monotheism (col 30)
B(key='HZ_GREAT_TEMPLE_OF_THE_ATEN', name='Great Temple of the Aten', kind='WW', tech='TECH_MONOTHEISM',
  adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(3, 0, 5)), ('iHappiness', 3), ('YieldChanges', yields(2)),
       ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 2)]))],
  gp=(GP_PRO, 2),
  props=[('TOURISM', 2)],
  flav=[('RELIGION', 6), ('CULTURE', 4)],
  summary="Akhenaten's open-air temple of the sun disc: +5 culture, +3 gold, +3 happy, +2 food, 2 Priest slots, "
          "Great Prophet 2, visitors",
  pedia="The pharaoh Amenhotep IV, who took the name Akhenaten, closed the worship of the old gods such as Amun-Ra and "
        "turned Egypt for a short time to a seeming monotheism, the worship of the Aten, the disc of the sun. He built "
        "a new capital for his god at Amarna, ancient Akhetaten, and its largest temple of the Aten lay just north "
        "of the city centre. It had no roof: worshippers stood under the sun itself. Through a court called the House "
        "of Rejoicing one entered the Gem-Aten, six courtyards growing ever more open to the light, filled with "
        "altars and offering tables, with storerooms for the offerings. After the king's death the cult was rejected; "
        "the temple was dismantled and paved over, which preserved its plan. Flinders Petrie began excavating there "
        "in 1890.",
  strategy="An open-air temple of offering tables under the sun: culture, gold, happiness, food, Priest slots and "
           "Great Prophet points.",
  icon='A sun disc with long rays ending in small hands, shining down on rows of stone altars.',
  splash='A vast roofless temple of courts and pylons on the desert edge, hundreds of small stone offering tables '
         'heaped with bread and flowers under a blazing sun disc whose rays end in hands; a royal couple raising '
         'offerings at a high altar, the Nile and cliffs beyond.',
  palette='White limestone, sun gold and pale blue sky; bright, open.')

# ---------------------------------------------------------------- Patriarchy (col 30)
B(key='HZ_TREASURY_OF_ATREUS', name='Treasury of Atreus', kind='WW', tech='TECH_PATRIARCHY', adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(3, 0, 5)), ('iHappiness', 2), ('YieldChanges', yields(0, 2))],
  gp=(GP_ENG, 2),
  props=[('TOURISM', 2)],
  flav=[('CULTURE', 5), ('PRODUCTION', 3)],
  summary='the great beehive tomb of Mycenae: +5 culture, +3 gold, +2 production, +2 happy, Great Engineer 2, '
          'visitors',
  pedia="The Treasury of Atreus, also called the Tomb of Agamemnon, is a great tholos or beehive tomb built at "
        "Mycenae in Greece between 1300 and 1250 BC. It is the largest and most elaborate tholos of the Aegean "
        "Bronze Age; its corbelled dome was the largest in the world until Roman times and is still the largest "
        "corbelled dome. Over its doorway lie two lintel blocks, the inner one about eight metres long and weighing "
        "some 120 tons, the heaviest single piece of masonry known from Greek architecture. The names of Atreus and "
        "Agamemnon were attached to it only in modern times; the labour it took suggests a ruler of Mycenae, at the "
        "time of the city's growing power in the later Bronze Age.",
  strategy="The vast domed tomb of a Mycenaean lord: culture, gold, production, happiness and Great Engineer points.",
  icon='A tall stone doorway with a huge lintel and a triangular opening above, set into a grassy mound.',
  splash='A long stone-walled passage cut into a hillside leading to a towering doorway with a colossal lintel and '
         'a relieving triangle above, and inside, the dim beehive dome of fitted stone courses rising to a point.',
  palette='Grey conglomerate, honey stone and shadow; heavy, ancestral.')

B(key='HZ_MEGARON', name='Megaron', tech='TECH_PATRIARCHY', adv='ADVISOR_CULTURE',
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 1)), ('YieldChanges', yields(0, 1))],
  flav=[('CULTURE', 3), ('PRODUCTION', 2)],
  summary='the great hall of the house and its master: +1 happy, +1 culture, +1 gold, +1 production',
  pedia="The megaron was the great hall of the early Greek palace. It was a rectangular room on four columns, entered "
        "through an open porch with two columns, with an open hearth in the middle whose smoke escaped through a hole "
        "in the roof. In the Mycenaean palaces it was also the throne room of the wanax, the ruler, whose throne stood "
        "in the main room beside the hearth. The form is old: halls of the same plan are known in Thessaly from the "
        "Neolithic and grew out of the large hall-centred houses of mainland Greece in the Late Neolithic and Early "
        "Bronze Age. The central hall served the household's ceremonies and the "
        "rooms around it its daily life.",
  strategy="A hearth hall where the head of the house holds court adds happiness, culture, gold and a little "
           "production.",
  icon='A columned porch in front of a long hall, a round hearth glowing inside under a roof smoke hole.')

# ---------------------------------------------------------------- Central Heating (col 31)
B(key='HZ_ONDOL', name='Ondol', tech='TECH_CENTRAL_HEATING', adv='ADVISOR_GROWTH',
  eff=[('iHealth', 1), ('YieldChanges', yields(1, 1)), ('CommerceChanges', commerce(1))],
  flav=[('GROWTH', 5), ('PRODUCTION', 2)],
  summary='kitchen smoke led under a stone floor: +1 health, +1 food, +1 production, +1 gold',
  pedia="Ondol, also called gudeul, is the underfloor heating of the traditional Korean house. A firebox, usually "
        "the kitchen stove in the next room, sends its wood smoke through horizontal passages beneath a thick masonry "
        "floor and out through a chimney standing apart from the house. The floor rests on stone piers or baffles "
        "that spread the smoke, and is covered with stone slabs, clay and a sealing layer such as oiled paper; the "
        "heat stays in the stone long after the fire is out. A Neolithic dwelling of about 5000 BC at Sonbong, in "
        "the far north-east of Korea, shows a clear trace of it, and possible evidence from Unggi may date to around "
        "1000 BC. The same fire that cooked the meal warmed the room.",
  strategy="One fire both cooks and heats the floor, saving fuel: health, a little food, production and gold.",
  icon='A cutaway of a stone floor with smoke flowing through channels beneath it from a kitchen hearth.')

# ---------------------------------------------------------------- Hydraulic Mining (col 31)
B(key='HZ_HUSHING_TANK', obs=('TECH_ATOMIC_SCALE_ENGINEERING', None), name='Hushing Tank', tech='TECH_HYDRAULIC_MINING', adv='ADVISOR_ECONOMY',
  gates=[HILLS],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(2)),
       ('BonusYieldChanges', bonus_yield([('BONUS_GOLD_ORE', (0, 0, 2)), ('BONUS_TIN_ORE', (0, 1, 0))]))],
  props=[('WATER_POLLUTION', 1)],
  flav=[('PRODUCTION', 4), ('GOLD', 4)],
  summary='a flood of stored water strips the hillside: +2 production, +2 gold, more with Gold Ore and Tin Ore; '
          'hills near the city',
  pedia="Hushing is an old way of mining with a flood of water. Miners built tanks and reservoirs above the "
        "suspected veins, filled them from an aqueduct and released the water at once through a sluice gate; the "
        "wave scoured away the soil and laid bare the rock and its veins of ore. It served both to find ore and to work it, often together with fire-setting, "
        "and it was used in the Roman Empire from the first century BC on. Pliny the Elder describes it in his "
        "Natural History, and it was used for alluvial gold and in opencast vein mines to clear away rubble. Its "
        "descendant, hydraulic mining, turned jets of water on alluvial gold and tin. A hushing tank leaves a scarred "
        "gully and a muddy stream behind it.",
  strategy="Releasing stored water down a hillside to expose ore adds production and gold, more with Gold Ore and Tin "
           "Ore, at a cost in clean water. Needs hills near the city.",
  icon='A wooden sluice gate flung open at the foot of a hillside tank, white water racing down a raw gully.')

# ---------------------------------------------------------------- Karma (col 31)
B(key='HZ_BRIHADARANYAKA_UPANISHAD', name='Brihadaranyaka Upanishad', kind='WW', tech='TECH_KARMA',
  adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(0, 5, 5)), ('iHappiness', 2),
       ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 2)]))],
  gp=(GP_PRO, 2),
  props=[('EDUCATION', 2)],
  flav=[('RELIGION', 5), ('SCIENCE', 4)],
  summary='the oldest Upanishad, where deeds outlive death: +5 culture, +5 research, +2 happy, 2 Priest slots, '
          'Great Prophet 2, education',
  pedia="The Brihadaranyaka Upanishad is one of the oldest Upanishads, the philosophical texts of the Vedic "
        "tradition. It was probably composed in the seventh or sixth century BC, before the Buddha, though some "
        "scholars place it earlier. It is credited to the sage Yajnavalkya, and much of it is debate: at the court of "
        "King Janaka of Mithila, Yajnavalkya answers the questions of other learned Brahmins and of Gargi "
        "Vachaknavi, a woman philosopher, and in a dialogue with his wife Maitreyi he speaks of the Self. Its sages "
        "discuss what remains after death and conclude that a person's ideas and actions, karma, go on working in "
        "the world after the body is gone; those freed from desire, the text says, go to "
        "Brahman at death.",
  strategy="The great dialogue on the Self and on deeds that outlive death: culture, research, happiness, Priest slots, "
           "education and Great Prophet points.",
  icon='A palm-leaf manuscript bound between wooden boards, a small oil lamp burning beside it.',
  splash='A royal court in a grove, a gathering of seated sages on mats before a king, an old teacher with raised '
         'hand answering a standing woman philosopher, a sacred fire burning.',
  palette='Saffron, leaf green and lamp-lit gold; contemplative.')

B(key='HZ_FOREST_HERMITAGE', name='Forest Hermitage', tech='TECH_KARMA', adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(0, 1, 2)), ('iHappiness', 1)],
  props=[('EDUCATION', 1)],
  flav=[('RELIGION', 3), ('SCIENCE', 2)],
  summary='a retreat for ritual and reflection in the wilderness: +1 research, +2 culture, +1 happy, education',
  pedia="Much of the thinking of ancient India about deeds and their fruit, karma, was done away from the villages. "
        "The Aranyakas, whose name means belonging to the wilderness, are layers of the Vedas composed in about 700 "
        "BC that discuss the meaning of ritual sacrifice; they are sometimes called the karma-kanda, the part on "
        "ritual action, while the Upanishads that grew out of them form the part on knowledge. The word asrama, "
        "today ashram, first meant, as the scholar Patrick Olivelle explains, a physical hermitage where Vedic "
        "householders lived apart from the settlements, performing their domestic sacrifices and leading a religious "
        "life. From the fifth century BC it also named a way of life, and later the four stages of life of student, "
        "householder, forest dweller and renouncer. The ashrams of today grew out of these woodland hermitages.",
  strategy="A hermitage in the woods where householders keep the rites and ponder their meaning adds culture, "
           "research, happiness and education.",
  icon='A small thatched hut in a forest clearing, a sacred fire burning before it, a seated sage beside it.')

# ---------------------------------------------------------------- Cloud Patterns (col 32)
B(key='HZ_WEATHER_LOOKOUT', obs=('TECH_METEOROLOGY', None), name='Weather Lookout', tech='TECH_CLOUD_PATTERNS', adv='ADVISOR_GROWTH',
  gates=[('bWater', 1)],
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(2)), ('iHappiness', 1),
       ('BonusYieldChanges', bonus_yield([('BONUS_FISH', (1, 0, 0)), ('BONUS_CLAM', (1, 0, 0))]))],
  flav=[('GOLD', 3), ('GROWTH', 3)],
  summary='harbour watch on the sky for boats and fishers: +1 production, +2 gold, +1 happy, +1 food with Fish, '
          'Clam; coast',
  pedia="Long before instruments, farmers, shepherds and sailors read the coming weather in the sky. Their lore was "
        "passed down in sayings: when clouds look like black smoke, a wise man will put on his cloak, for thick, "
        "moisture-laden storm clouds absorb the sunlight; red sky at night, shepherd's delight, red sky in the "
        "morning, shepherd's warning, or in another version, sailor's. The Greek writers Theophrastus of Eresus and "
        "Aratus gathered such signs of wind, cloud and sky into works on weather signs, and some of the lore has a "
        "real basis in how weather moves. A lookout on a harbour wall, kept by those who knew the signs, "
        "told the boats when to put to sea and when to stay ashore.",
  strategy="A harbour lookout that reads the sky before boats put out adds production, gold and happiness, and more "
           "food with Fish or Clam. Needs the coast.",
  icon='A stone lookout tower on a harbour wall under heaped storm clouds, small boats drawn up below.')

# ---------------------------------------------------------------- Linguistics (col 32)
B(key='HZ_ROYAL_ARCHIVES_OF_EBLA', name='Royal Archives of Ebla', kind='WW', tech='TECH_LINGUISTICS',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(2, 6, 4)), ('iHappiness', 1),
       ('SpecialistCounts', specs([('SPECIALIST_SCIENTIST', 2)]))],
  gp=(GP_SCI, 2),
  props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 6), ('CULTURE', 3)],
  summary='the palace library with the oldest bilingual word lists: +6 research, +4 culture, +2 gold, +1 happy, '
          '2 Scientist slots, Great Scientist 2, education',
  pedia="In 1974 and 1975 Italian archaeologists led by Paolo Matthiae found the archives of Palace G at Tell Mardikh "
        "in Syria, ancient Ebla: some 1,800 complete clay tablets, 4,700 fragments and thousands of chips, written "
        "between about 2500 BC and the city's destruction around 2250 BC. The tablets lay where they had fallen when "
        "their wooden shelves burned, and the fire baked them almost as a kiln would. They had been shelved upright "
        "and angled so that the opening line of each could be read at a glance. Beside the accounts were ritual, "
        "literary and teaching texts, and many tablets set Sumerian words beside words of the local language, "
        "Eblaite, in bilingual word lists that have been called the oldest known dictionaries.",
  strategy="A palace archive of tablets and word lists in two languages: research, culture, gold, Scientist slots, "
           "education and Great Scientist points.",
  icon='Rows of clay tablets standing upright and angled on wooden shelves.',
  splash='A long palace storeroom lined with wooden shelves of upright clay tablets, scribes with styluses at work '
         'copying columns of signs in two languages, an official checking a tablet by lamplight, a great audience hall '
         'glimpsed through the door.',
  palette='Baked clay brown, cedar and lamp amber; orderly, learned.')

B(key='HZ_GRAMMARIANS_SCHOOL', obs=('TECH_COMPULSORY_EDUCATION', None), name="Grammarians' School", tech='TECH_LINGUISTICS', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 3, 1))],
  props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 5)],
  summary='the formal study of language: +3 research, +1 culture, education',
  pedia="Panini, the Sanskrit grammarian of ancient India, lived in the middle of the first millennium BC; scholars "
        "date him between the sixth or fifth and the fourth century BC. His masterwork, the Ashtadhyayi, codified "
        "Sanskrit in a compact system of rules with its own technical metalanguage of syntax, morphology and lexicon, "
        "ordered by rules about rules, and it is taken to mark the start of Classical Sanskrit. Grammar, Vyakarana, "
        "was one of the six auxiliary disciplines of ancient Indian scholarship. In the nineteenth century European "
        "scholars came to call Panini the first descriptive linguist, and his method influenced Ferdinand de Saussure "
        "and Leonard Bloomfield.",
  strategy="Teachers of grammar and sound add research, a little culture and education.",
  icon='A teacher seated under a spreading tree, one hand raised, three pupils cross-legged before him.')

# ---------------------------------------------------------------- Reincarnation (col 32): two ordinary
B(key='HZ_ORPHIC_INITIATION_HALL', name='Orphic Initiation Hall', tech='TECH_REINCARNATION', adv='ADVISOR_RELIGION',
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 2),
       ('SpecialistCounts', specs([('SPECIALIST_PRIEST', 1)]))],
  flav=[('RELIGION', 4), ('CULTURE', 3)],
  summary='Greek mysteries of the soul\'s rebirth: +2 culture, +2 happy, 1 Priest slot',
  pedia="The Orphics of ancient Greece taught that the soul is divine and immortal but bound to the body as a "
        "prisoner, and that death frees it only for a while before the wheel of birth binds it into a new body, of a "
        "man or of an animal. The uninitiated, they held, would be reborn without end; release came through "
        "initiation into the mysteries of Dionysus, through ritual purification and an ascetic, pure life, and the "
        "purer the life, the higher the next birth. Poetry with clearly Orphic beliefs goes back to the sixth or "
        "fifth century BC, and Plato speaks of Orpheus-initiators and their rites. Pythagoras, the most famous early "
        "teacher of the soul's migration, was later said to have been initiated.",
  strategy="Initiation into the mysteries of the soul's rebirth adds culture, happiness and a Priest slot.",
  icon='A lyre and a cup of wine on a stone altar, an ivy wreath laid across them.')

B(key='HZ_PYTHAGOREAN_MEETING_HOUSE', name='Pythagorean Meeting House', tech='TECH_REINCARNATION',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 2, 1)), ('iHappiness', 1), ('iHealth', 1)],
  flav=[('SCIENCE', 4), ('RELIGION', 2)],
  summary='a fellowship that believed in the migration of souls: +2 research, +1 culture, +1 happy, +1 health',
  pedia="The earliest surviving source on Pythagoras and his followers is a satire by the poet Xenophanes on their "
        "belief that souls pass from body to body. Passing a puppy that was being whipped, Pythagoras is said to "
        "have cried: Stop, do not beat it, for it is the soul of a friend, which I recognised when I heard it giving "
        "tongue. Born on Samos about 570 BC, Pythagoras founded the first Pythagorean community at Croton in "
        "southern Italy around 530 BC, a society that kept its teachings secret; the word cenobite was first coined "
        "for its members, who shared their goods. The strictest of them kept silence, dressed simply and avoided "
        "meat in the hope of a better afterlife, while others turned to mathematics. Their enemies more than once "
        "set fire to the houses where they met, at Croton around 450 BC, yet the communities lasted into the "
        "fourth century BC.",
  strategy="A house where a fellowship of the soul's migration meets, studies and keeps its rules adds research, "
           "culture, happiness and health.",
  icon='A small courtyard where robed men sit around geometric figures drawn in the sand, a puppy at the gate.')

# ---------------------------------------------------------------- Earthen Dams (col 34)
B(key='HZ_JAWA_DAM', name='Jawa Dam', kind='WW', tech='TECH_HZ_EARTHEN_DAMS', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(5, 2)), ('iHealth', 3), ('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 2))],
  gp=(GP_ENG, 2),
  flav=[('GROWTH', 6), ('PRODUCTION', 3)],
  summary='the oldest known dam, in the Black Desert: +5 food, +2 production, +3 health, +2 happy, +2 culture, '
          'Great Engineer 2',
  pedia="Jawa, in the Black Desert of eastern Jordan, was a walled town of the late fourth millennium BC built in a "
        "basalt waste where water hardly soaks into the ground. Its people harnessed Wadi Rajil, a dry river bed that "
        "floods now and then in winter: earthworks, channels and deflectors turned the floods into a series of "
        "reservoirs. Of three dams across the wadi, two deflected the water into the reservoirs and the third tried "
        "to block the flood entirely. The largest is a masonry gravity dam, the oldest known dam in the world, first "
        "built around 3500 to 3400 BC by radiocarbon dating. The water supported some 3,000 to 5,000 people and their "
        "flocks. Svend Helms excavated the site from 1972 to 1976.",
  strategy="Dams and reservoirs that catch the desert floods give food, health, happiness, production and Great "
           "Engineer points.",
  icon='A low wall of fitted basalt blocks across a dry wadi, a pool of water held behind it.',
  splash='A walled town of black basalt on a desert rise, below it a wadi crossed by stone-faced dams and earthen '
         'banks that turn a brown winter flood into a chain of reservoirs; herders driving sheep and goats to the '
         'water.',
  palette='Basalt black, flood brown and pale desert sky; hard-won, enduring.')


# ====================================================================================== WRITE
def main():
    import emit_r17a2 as X
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_fh', sys.modules[__name__])
    main()
