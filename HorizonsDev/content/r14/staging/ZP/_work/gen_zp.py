# -*- coding: ascii -*-
"""Generator for Horizons batch ZP (round 14 "Cavalcade", Part III, plan rows W1): seven World Wonders of the
Classical and Medieval eras, placed by date on LIVE technologies (DECISIONS_R14 10).

    python gen_zp.py        (writes the XML, GameText, _work\\art_ZP.tsv, _work\\table_zp.md; prints checks)

ONE table (ITEMS) holds every name, number and text; wlib_r14w.py (same folder) writes and checks. Never hand-edit
the generated files. Numbers: iCost = house World Wonder price at the technology's cost_col (cost_r14.py); effect
strength between the era median and 1.6 x it (wonder_rebalance value()). Sources of every fact: notes_ZP.md.

Effect keys: commerce (gold, research, culture, espionage) / yields (food, production, commerce) per turn;
cmod / ymod percent; ints = scalar tags; specs = specialist slots; gp = (great person, points); props = property
per turn; religion = (religion, building needed in the city); relonly = religion only; bonusprod = production
bonus from a resource; terrain / river / water = gates.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wlib_r14w as L  # noqa: E402

BATCH = 'ZP'
WP = 'https://en.wikipedia.org/wiki/'

ITEMS = [
    # ------------------------------------------------------------------------------------------- Classical
    dict(key='HZ_MOUSEION_OF_ALEXANDRIA', name='Mouseion of Alexandria', tech='TECH_HZ_ACADEMIES',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 9), ('FLAVOR_CULTURE', 4)],
         commerce=(0, 5, 2, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 8)],
         effect='salaried scholars: research 5 +10 percent, culture 2, 2 Scientist slots, Great Scientist 3, education',
         sources=[WP + 'Mouseion'],
         place='Alexandria, Egypt',
         pedia=(
             "The Mouseion, the shrine of the Muses, was a community of scholars in the palace quarter of Alexandria. "
             "Later writers credit its founding to Ptolemy I Soter, but it probably took shape under his son Ptolemy "
             "II Philadelphus in the early third century BC, and it arguably included the famous Library. Its members "
             "were paid by the state and paid no taxes, and according to the geographer Strabo they also received "
             "free board and servants; they shared a covered walk, a hall with seats and a common dining room. "
             "Callimachus, who compiled the Pinakes, a great catalogue of Greek books, belonged to its circle, and so "
             "did Eratosthenes of Cyrene, who measured the circumference of the Earth. The texts of Homer read today "
             "come down through editions corrected by its scholars. The palace quarter was probably burned on the "
             "orders of the emperor Aurelian in AD 272, but the word mouseion lives on as museum."),
         strategy=("A community of paid scholars: research and a research bonus, two Scientist slots, Great Scientist "
                   "points and education in the city."),
         icon="A white marble colonnade with a curved stone bench, scrolls lying open on it.",
         splash=("A Hellenistic palace garden beside the sea: a long colonnaded walk and a curved exedra of stone "
                 "benches where scholars in cloaks argue over open papyrus rolls; a dining hall with a long table "
                 "beyond; pigeonholes of scroll cases in a shaded room; palms and a calm harbour."),
         palette="White marble, sea blue and papyrus cream; learned, calm."),
    dict(key='HZ_RUWANWELISAYA', name='Ruwanwelisaya', plan_name='Ruwanweliseya', tech='TECH_PHILOSOPHY',
         adv='ADVISOR_RELIGION', flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 6)],
         religion=('RELIGION_BUDDHISM', 'BUILDING_BUDDHIST_TEMPLE'),
         commerce=(2, 0, 6, 0), ints=[('iHappiness', 2), ('iStateReligionHappiness', 1), ('iTradeRouteModifier', 25)],
         gp=('UNIT_PROPHET', 2), props=[('PROPERTY_TOURISM', 6)],
         effect='the Great Stupa: culture 6, gold 2, +2 happy (+1 with its faith as state religion), +25 percent trade '
                'route yield, Great Prophet 2, pilgrims; Buddhism and a Buddhist Temple',
         sources=[WP + 'Ruwanwelisaya'],
         place='Anuradhapura, Sri Lanka',
         pedia=(
             "The Ruwanwelisaya, also called the Maha Thupa or Great Stupa, rises at Anuradhapura, the ancient royal "
             "city of Sri Lanka. It was begun about 140 BC by King Dutugemunu, who had become king of the island after "
             "a war against the Chola ruler Elara; the king fell ill and died before the stupa was finished. The "
             "chronicle Mahavamsa describes its building and the opening ceremony at length, and Buddhist tradition "
             "holds that a great share of the relics of the Buddha is enshrined within it. The first dome stood about "
             "55 metres high. Renovated by many kings, damaged in later invasions and overgrown by the nineteenth "
             "century, it was restored in the twentieth century by a society founded in 1902; today it stands 103 "
             "metres high and about 290 metres round. It is counted among the sixteen great places of veneration of "
             "Sri Lankan Buddhism."),
         strategy=("A great relic shrine: culture, gold, happiness, Great Prophet points, pilgrims and richer trade "
                   "routes. Needs Buddhism and a Buddhist Temple in the city."),
         icon="A huge white bell-shaped dome with a slender gilded spire, on a square terrace.",
         splash=("A colossal white hemispherical stupa topped by a square relic chamber and a tall tapering golden "
                 "spire, rising from a broad paved terrace; small figures walking around its base with lotus "
                 "flowers; palm trees and a dry-zone plain under a bright sky."),
         palette="Brilliant white, gold and leaf green under deep blue; serene, vast."),
    dict(key='HZ_GREAT_WALL_OF_GORGAN', name='Great Wall of Gorgan', tech='TECH_HZ_MILITARY_TREATISES',
         adv='ADVISOR_MILITARY', flav=[('FLAVOR_MILITARY', 8), ('FLAVOR_PRODUCTION', 3)],
         yields=(0, 2, 0),
         ints=[('iDefense', 50), ('iBombardDefense', 25), ('iAllCityDefense', 15), ('iExperience', 2),
               ('iHealth', 1)],
         gp=('UNIT_GREAT_GENERAL', 2),
         effect='frontier wall, forts and canal: +50 percent defence here, +15 percent in every city (precedents '
                'Heimdall Sanctuary 20, Pir-e Naraki 25), +25 bombard defence, +2 experience, +1 health, production 2, '
                'Great General 2',
         sources=[WP + 'Great_Wall_of_Gorgan'],
         place='Golestan, Iran',
         pedia=(
             "Across the narrow plain between the south-eastern corner of the Caspian Sea and the mountains of "
             "north-eastern Iran runs a ruined frontier wall about 195 kilometres long, in what is now Golestan "
             "province. It was built of fired bricks made from the local loess and baked in kilns set along its "
             "line, and a ditch about five metres wide carried water beside most of its course. More than thirty "
             "forts stood behind it; models of their barracks suggest a garrison of between 15,000 and 36,000 "
             "soldiers. No ancient text mentions the wall, and Persian tradition called it Alexander's Barrier, but "
             "radiocarbon and luminescence dates from charcoal in the kilns, taken in 2005, place it in the late "
             "fifth or sixth century AD, under the Sasanian kings, probably as a barrier against the White Huns of "
             "the steppe. Archaeologists call it the Red Snake for the colour of its bricks."),
         strategy=("A frontier wall with its forts and canal: strong defence in this city and some in every city, "
                   "experience for new units, a little health and production, and Great General points."),
         icon="A long red-brick wall with a square fort, snaking over a green plain.",
         splash=("A wall of red fired brick snaking across a wide green plain towards wooded mountains, a water "
                 "channel running along it, square forts with corner towers at intervals; brick kilns smoking beside "
                 "the line; mounted lancers patrolling; the grey Caspian shore on the left."),
         palette="Brick red, steppe green and grey sea; vigilant, immense."),
    # ------------------------------------------------------------------------------------------- Medieval
    dict(key='HZ_HIEROGLYPHIC_STAIRWAY', name='Hieroglyphic Stairway of Copan', tech='TECH_HERALDRY',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 9), ('FLAVOR_RELIGION', 3)],
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2)], gp=('UNIT_ARTIST', 3), props=[('PROPERTY_TOURISM', 5)],
         effect='a dynasty written in stone: culture 8, +2 happy, Great Artist 3, visitors',
         sources=[WP + 'Cop%C3%A1n'],
         place='Copan, Honduras',
         pedia=(
             "At Copan, in the west of modern Honduras, a stairway of 62 steps climbs the west side of the temple that "
             "archaeologists call Structure 10L-26. Its risers carry about 2,200 glyphs, the longest known Maya "
             "hieroglyphic text, a history of the city's royal line. The thirteenth king, Uaxaclajuun Ub'aah K'awiil, "
             "first built it in AD 710. In 738 he was captured and beheaded by his former vassal, the king of "
             "Quirigua, and the fifteenth king, K'ak' Yipyaj Chan K'awiil, later began a programme of renewal: in 755 "
             "he set the stairway on a new temple, doubled its length and placed five life-size statues of seated "
             "rulers upon it. When the temple facade later collapsed the glyph blocks fell out of order, and "
             "scholars are still putting the text back together. Copan became a World Heritage Site in 1980."),
         strategy="A royal history carved in stone: culture, happiness, Great Artist points and visitors.",
         icon="A steep stone stairway whose every step is carved with rows of square glyphs.",
         splash=("A steep stairway of grey-green stone climbing the face of a Maya temple pyramid in a forest "
                 "clearing, every riser carved with rows of square hieroglyphs, life-size seated stone rulers at "
                 "intervals up the steps; a carved stela at its foot; scarlet macaws in the trees."),
         palette="Grey-green stone, jungle green and macaw red; solemn, intricate."),
    dict(key='HZ_AL_QARAWIYYIN', name='University of al-Qarawiyyin', tech='TECH_EDUCATION',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_RELIGION', 4)],
         relonly='RELIGION_ISLAM',
         commerce=(0, 6, 4, 0), cmod=(0, 10, 0, 0),
         specs=[('SPECIALIST_SCIENTIST', 1), ('SPECIALIST_PRIEST', 1)],
         gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_EDUCATION', 10)],
         effect='mosque and seat of learning: research 6 +10 percent, culture 4, 1 Scientist 1 Priest slot, Great '
                'Scientist 2, education; Islam in the city',
         sources=[WP + 'University_of_al-Qarawiyyin'],
         place='Fez, Morocco',
         pedia=(
             "Al-Qarawiyyin, in Fez, began as a mosque. The chronicle Rawd al-Qirtas says that Fatima al-Fihri, the "
             "daughter of a merchant whose family had come from Kairouan in Tunisia, founded it in 857 or 859 and "
             "spent her inheritance on it; some modern historians doubt the story, and a carved cedar inscription "
             "found during twentieth-century renovations names Dawud ibn Idris and the year 877. Teaching circles "
             "grew up in the mosque over the following centuries, and the Marinid sultan Abu Inan founded its "
             "library in 1349; it still keeps a copy of the history of Ibn Khaldun, with its Muqaddimah, that the "
             "author gave in 1396. The college joined Morocco's state university system in 1963. UNESCO and Guinness "
             "World Records cite it as the oldest continually operating institution of higher learning, though many "
             "scholars count it a university only from that reform."),
         strategy=("A mosque that became a seat of learning: research and a research bonus, culture, Scientist and "
                   "Priest slots, Great Scientist points and education. Needs Islam in the city."),
         icon="A green-tiled roof over a courtyard of horseshoe arches and a square minaret.",
         splash=("A white-arcaded mosque courtyard with green-tiled roofs, carved plaster and cedar wood, a fountain "
                 "pavilion at one end; students in hooded robes sitting in a circle around a teacher with books; a "
                 "square minaret above the crowded roofs of an old walled city."),
         palette="White plaster, glazed green tile and cedar brown; studious, devout."),
    dict(key='HZ_TEMPLO_MAYOR', name='Templo Mayor', tech='TECH_HZ_CORONATION_RITES',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 7), ('FLAVOR_RELIGION', 5)],
         commerce=(0, 0, 8, 0), yields=(0, 2, 0), ints=[('iHappiness', 2)],
         gp=('UNIT_PROPHET', 2), bonusprod=[('BONUS_STONE', 50)], props=[('PROPERTY_TOURISM', 6)],
         effect='the twin temple of Tenochtitlan: culture 8, production 2, +2 happy, Great Prophet 2, visitors; '
                'stone +50 percent toward it',
         sources=[WP + 'Templo_Mayor'],
         place='Tenochtitlan, Mexico',
         pedia=(
             "The Huey Teocalli, the great temple of the Mexica, stood at the heart of the sacred precinct of "
             "Tenochtitlan, their island capital. A stepped pyramid about 100 by 80 metres at its base carried two "
             "shrines, each with its own stairway: one for Huitzilopochtli, god of war, and one for Tlaloc, god of "
             "rain and farming. The first temple was raised soon after 1325, and it was enlarged by building over "
             "the old one again and again, seven stages in all; the greatest expansion came under Moctezuma I in "
             "1454, and a carved commemorative stone shows two rulers celebrating the opening of the sixth temple, "
             "built under Ahuitzotl, in 1487. The Spanish destroyed it in 1521 and used its stones for their own "
             "city. On 21 February 1978 electricity workers struck a great carved disk of the goddess Coyolxauhqui, "
             "and the excavations that followed recovered more than 7,000 objects."),
         strategy=("The great twin temple of an island capital: culture, happiness, production, Great Prophet points "
                   "and visitors. Stone speeds its construction."),
         icon="A stepped pyramid crowned by two small shrines side by side, one red, one blue.",
         splash=("A massive stepped pyramid with twin stairways rising to two temple shrines, one painted red and white, "
                 "one blue and white, in a walled plaza of an island city on a lake; serpent heads at the foot of the "
                 "stairs; canoes on the canals and snow-capped volcanoes far beyond."),
         palette="Lime white, red ochre, turquoise blue and lake silver; grand, ceremonial."),
    dict(key='HZ_ULUGH_BEG_OBSERVATORY', name='Ulugh Beg Observatory', tech='TECH_HZ_NAKED_EYE_OBSERVATORIES',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 10)],
         commerce=(0, 6, 0, 0), cmod=(0, 15, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 8)],
         effect='a great meridian arc and its star tables: research 6 +15 percent, 2 Scientist slots, Great Scientist '
                '3, education',
         sources=[WP + 'Ulugh_Beg_Observatory'],
         place='Samarkand, Uzbekistan',
         pedia=(
             "Ulugh Beg, grandson of Timur and ruler of Samarkand, was himself a skilled mathematician and "
             "astronomer. In the 1420s he built an observatory there, finished around 1428, and invited more than "
             "sixty mathematicians and astronomers to work in it, among them Jamshid al-Kashi, Qadi Zada al-Rumi and "
             "Ali Qushji. Its chief instrument was a great meridian arc, the Fakhri sextant, partly cut into the rock "
             "beneath the building, on which a single degree took up about 70 centimetres. From its work came the "
             "Zij-i Sultani of 1437, astronomical tables with a catalogue of about a thousand stars, and a length of "
             "the year only about 25 seconds too long. After Ulugh Beg was assassinated by his son around 1449, the "
             "observatory was destroyed and its astronomers driven away. The Russian archaeologist Vassily Vyatkin "
             "uncovered its remains in 1908."),
         strategy=("A great instrument and its star tables: research and a strong research bonus, two Scientist "
                   "slots, Great Scientist points and education."),
         icon="A huge curved marble arc set in a trench, like a giant ruler sweeping down into the earth.",
         splash=("A round three-storey observatory of glazed brick with arched galleries on a rise, cut open to show "
                 "a gigantic curved marble meridian arc descending into the rock below, with graduated markings; "
                 "astronomers in turbans reading the arc by lamplight under a starry night sky; domes of a city far "
                 "off."),
         palette="Turquoise tile, marble white and night indigo; precise, wondering."),
]

# plan rows of W1 that are not written as planned (name -> why); checked by wlib_r14w.run
EXPLAINED = {
    'Ruwanweliseya': 'written as "Ruwanwelisaya" (the spelling of the fetched source page; the plan form is a variant)',
    'Bayeux Tapestry': 'reserve row: not needed - no W1 main row is listed in plan\wonders_taken_by_threads.tsv (checked at every run)',
}

if __name__ == '__main__':
    sys.exit(L.run(BATCH, ITEMS, EXPLAINED, 'Classical and Medieval wonders placed by date'))
