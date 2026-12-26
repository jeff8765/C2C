# -*- coding: ascii -*-
"""Generator for Horizons batch JL (round 14 "Cavalcade", Part I): the thread "the Carillon" - bells and bell-founding.

    python gen_jl.py          writes the XML, GameText, techs_JL.tsv, _work/art_JL.tsv; prints the list and own checks

ONE table (below) holds every name, number and text; emit_r14t.py (same folder, shared with JT / JF) writes it.
Prices come from content/r14/tools/cost_r14.py at every run. Never hand-edit the generated files. Sources: notes_JL.md.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emit_r14t as X  # noqa: E402
from emit_r14t import commerce, yields, blist, bonuses, gbec, amount, specialists, bprod  # noqa: E402,F401

BATCH = 'JL'
TITLE = 'the Carillon'
FOUND, CHIME, RING, TUNED = ('TECH_HZ_BELL_FOUNDING', 'TECH_HZ_CLOCK_CHIMES', 'TECH_HZ_CHANGE_RINGING',
                             'TECH_HZ_TUNED_CARILLONS')
ORDER = [FOUND, CHIME, RING, TUNED]
NAMES = {FOUND: 'Bell Founding', CHIME: 'Clock Chimes', RING: 'Change Ringing', TUNED: 'Tuned Carillons'}


def tech_name(t):
    return NAMES[t]


# ====================================================================================== THE TABLE
TECHS = {}
TECHS[FOUND] = dict(
    adv='ADVISOR_ECONOMY', flav='FLAVOR_PRODUCTION:4;FLAVOR_CULTURE:3;FLAVOR_MILITARY:2',
    qsrc='Friedrich Schiller, "Das Lied von der Glocke" (1799), translated by Sir Edward Bulwer Lytton as "The Lay of '
         'the Bell", The Poems and Ballads of Schiller (1844); wording as in Project Gutenberg eBook 6796 and in the '
         'Cornell copy of the 1880 edition, title page "translated by Sir Edward Bulwer Lytton, Bart." '
         '(archive.org/details/cu31924075748529, fetched by the reviewer 2026-12-05)',
    pedia="Bells were cast in East Asia by about 2000 BC, and in Europe from the fourth or fifth century AD. In "
          "medieval Britain they were often cast on the spot, in a pit dug in a church or its grounds, where "
          "archaeologists still find the traces of the furnaces. The method has hardly changed since the twelfth "
          "century. A bell is cast mouth down in a mould of two parts, a core and a cope, shaped with wooden "
          "templates called strickle boards; between them sits a false bell of loam, sometimes mixed with straw and "
          "horse manure, which carries the wax lettering and is broken away before the bronze is poured. The best "
          "bell metal is about four parts copper to one of tin. A founder who could cast a bell could cast a gun, and "
          "many founders combined bell-making with other metalwork and gunmaking; in war, bells were melted down for "
          "cannon.",
    quote='"Fast, in its prison-walls of earth, / Awaits the mould of baked clay. / Up, comrades, up, and aid the birth '
          '/ The bell that shall be born to-day!" - Friedrich Schiller, tr. Edward Bulwer Lytton',
    strategy="Bell Founding brings the Bell Foundry, the Church Bell Tower, the Curfew Bell and the Bellfounders' Loam "
             "Yard, and the founders' skill leads on to Gunpowder.",
    icon='A newly cast bronze church bell hanging from a wooden frame above an open casting pit. Bronze gold, loam '
         'brown and ember orange.')
TECHS[CHIME] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:4;FLAVOR_GOLD:3;FLAVOR_SCIENCE:2',
    qsrc='Prayer on the plaque in the clock room of the Elizabeth Tower (Big Ben), Palace of Westminster, the words of '
         'the Westminster Quarters, as printed in Wikipedia "Westminster Quarters" (fetched 2026-12-05); an epigraph '
         'from an inscription',
    pedia="The first mechanical clocks of Europe had no faces: they told the time by striking a bell. Monasteries "
          "needed bells rung at the canonical hours, and from the fourteenth century the new escapement clocks spread "
          "through the towers of churches and town halls, where their bells could be heard far away. Clockmakers soon "
          "added a warning before the hour, the forestrike, called voorslag in Dutch, first one or two bells and by "
          "the middle of the fifteenth century three to seven bells that played a simple tune. Mechanical figures "
          "joined in: the jacquemart that Philip the Bold of Burgundy set on the church of Notre-Dame at Dijon in "
          "1383 still strikes the hours with its hammer. Later clocks struck the quarters as well. The most famous "
          "quarter chime was written in 1793 for a new clock at Great St Mary's, the university church of Cambridge, "
          "and became known as the Westminster Quarters when the great clock at Westminster took it up.",
    quote='"All through this hour / Lord be my guide / That by Thy power / No foot shall slide." - prayer in the clock '
          'room of Big Ben',
    strategy="Clock Chimes brings the Chiming Tower, the Clock Jack House and the Belfry of Bruges.",
    icon='A tower clock dial with a single bell above it and a small bronze hammer raised to strike. Bronze, stone grey '
         'and dark blue.')
TECHS[RING] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:5;FLAVOR_SCIENCE:3',
    qsrc='Dorothy L. Sayers, The Nine Tailors (1934), foreword; text as printed at en.wikiquote.org/wiki/Dorothy_L._Sayers '
         '(fetched 2026-12-05)',
    pedia="In England in the early seventeenth century ringers learned to swing a church bell through a full circle, "
          "mouth up to mouth up, on a wheel and rope. A bell swung so can be held for a moment at the balance, so the "
          "ringer controls exactly when it strikes, and a band of ringers can make the bells change their order at "
          "every stroke. Ringing ceased to be a tune and became a series of permutations, worked out by rule. "
          "Societies of ringers were founded, among them the Ancient Society of College Youths in "
          "London in 1637. Richard Duckworth's Tintinnalogia, published by the printer and ringer Fabian Stedman in "
          "the late 1660s, was the first book on the art; Stedman's own Campanalogia followed in 1677, and he devised "
          "fifty-three methods of his own. He is counted a pioneer of the mathematics of permutation groups. A full peal of 5,040 changes takes a band "
          "about three hours, and peal boards in the towers record the bands that rang them.",
    quote='"The art of change-ringing is peculiar to the English, and, like most English peculiarities, unintelligible '
          'to the rest of the world." - Dorothy L. Sayers',
    strategy="Change Ringing brings the Ringing Chamber and the Ringers' Society; two Ringing Chambers are needed for the "
             "Royal Carillon School, which comes with National Symbols.",
    icon='Six bell ropes with striped woollen grips hanging in a circle in a tower room. Red, white and blue sallies, '
         'oak brown and stone.')
TECHS[TUNED] = dict(
    adv='ADVISOR_CULTURE', flav='FLAVOR_CULTURE:6;FLAVOR_GOLD:2',
    qsrc='Henry Wadsworth Longfellow, "Carillon", in The Belfry of Bruges and Other Poems (1845); text as printed in The '
         'Complete Poetical Works of Henry Wadsworth Longfellow, Project Gutenberg eBook 1365 (fetched 2026-12-05)',
    pedia="A bell sounds many notes at once, and the old bells of the Low Countries, played together, often clashed. "
          "In 1633 the blind carillonneur Jacob van Eyck of Utrecht learned to pick out a bell's five main partial "
          "tones and found that they could be brought into harmony by changing the thickness of the bell. In 1644 the "
          "brothers Pieter and Francois Hemony, founders from Levecourt in France, cast nineteen bells for the Wijnhuistoren at "
          "Zutphen with Van Eyck as their adviser, giving them a careful profile and tuning them by cutting metal from "
          "the inside: the first carillon in the modern sense. Two full octaves, twenty-three bells, became the "
          "smallest true carillon, and the Hemonys made fifty-one more. The French Revolutionary Wars melted many "
          "carillons into cannon, and the art of tuning was forgotten until Arthur Simpson and John William Taylor "
          "recovered it in England around 1900. UNESCO lists the carillon culture of Belgium as intangible heritage.",
    quote='"Low at times and loud at times, / And changing like a poet\'s rhymes, / Rang the beautiful wild chimes / From '
          'the Belfry in the market..." - Henry Wadsworth Longfellow',
    strategy="Tuned Carillons brings the Tuning Foundry, the City Carillon and the Tsar Bell, and gives a nation its "
             "voice on the way to National Symbols.",
    icon='A curved row of tuned bronze bells of falling size hung in a tower frame, small to large. Bronze, gold and '
         'stone grey.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    SPEC.append(k)


FOUNDRY, TOWER, CURFEW, LOAM, CHIMING, JACK, CHAMBER, SOCIETY, TUNING, CARILLON = (
    'BUILDING_HZ_BELL_FOUNDRY', 'BUILDING_HZ_CHURCH_BELL_TOWER', 'BUILDING_HZ_CURFEW_BELL',
    'BUILDING_HZ_BELLFOUNDERS_LOAM_YARD', 'BUILDING_HZ_CHIMING_TOWER', 'BUILDING_HZ_CLOCK_JACK_HOUSE',
    'BUILDING_HZ_RINGING_CHAMBER', 'BUILDING_HZ_RINGERS_SOCIETY', 'BUILDING_HZ_TUNING_FOUNDRY',
    'BUILDING_HZ_CITY_CARILLON')
BELFRY, TSAR = 'BUILDING_HZ_BELFRY_OF_BRUGES', 'BUILDING_HZ_TSAR_BELL'
FOUNDRY_LINE = [FOUNDRY, TUNING]      # Bell Foundry is replaced by the Tuning Foundry
TOWER_LINE = [TOWER, CHIMING]         # Church Bell Tower is replaced by the Chiming Tower
BELL_METAL = ['BONUS_COPPER_ORE', 'BONUS_COPPER_INGOTS', 'BONUS_TIN_ORE', 'BONUS_TIN_INGOTS']

# ------------------------------------------------------------------ Bell Founding (Medieval, column 61)
B(key='HZ_BELL_FOUNDRY', kind='REG', name='Bell Foundry', tech=FOUND, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(BELL_METAL))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 0, 1)), ('iMilitaryProductionModifier', 10)],
  props=[('AIR_POLLUTION', 1)], replaced_by=[TUNING], flav=[('PRODUCTION', 4), ('CULTURE', 2), ('MILITARY', 2)],
  summary='+2 production, +1 culture, +10 percent military production, air pollution 1; needs Copper or Tin (ore or '
          'ingots); replaced by the Tuning Foundry',
  pedia="A bell foundry needed a furnace for bronze, a pit deep enough to take the mould of the largest bell it would "
        "cast, and men who knew the profiles of bells by heart. Before the railways made it easy to move heavy bells, "
        "many founders travelled from church to church and cast on the spot; later the trade settled into a few "
        "great foundries. A founder's craft was never only bells. Many combined bell-founding with other metalware "
        "and with gunmaking, for a bronze gun is cast much as a bell is, and when war came, the bells of a city "
        "could be melted down for its cannon. Old bells were valued for their metal, and the bronze of a cracked bell "
        "was usually melted into the new one.",
  strategy="A foundry for bronze bells adds production and culture to a city with copper or tin, and its founders "
           "can cast guns too. The Tuning Foundry later replaces it.",
  icon='A bronze bell being lifted by chains out of a smoking casting pit in a brick foundry hall. Bronze, brick red '
       'and smoke grey.')

B(key='HZ_CHURCH_BELL_TOWER', kind='REG', name='Church Bell Tower', tech=FOUND, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1),
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('HZ_PREPAREDNESS', 2)], replaced_by=[CHIMING], flav=[('CULTURE', 3), ('RELIGION', 2), ('MILITARY', 1)],
  summary='+1 happiness, +1 culture, preparedness 2; replaced by the Chiming Tower',
  pedia="For centuries the church bell was the voice of the parish. It called the faithful to prayer at the "
        "canonical hours and, in many Catholic churches, three times a day for the Angelus; it was tolled for the "
        "dying, rang the knell for the dead and the lych bell for the funeral. It also warned. Bells were rung to "
        "give the alarm of fire or of an enemy approaching, and in the days before clocks and newspapers the "
        "pattern of strokes told everyone in earshot what had happened. A town that could hear its bells could "
        "gather quickly, and in some Christian traditions the sound of the bell was even believed to drive away "
        "demons.",
  strategy="A tower with bells adds happiness and culture and warns the city of fire and attack. The Chiming Tower "
           "later replaces it.",
  icon='A square stone church tower with open arched windows and a dark bell visible inside. Grey stone, bronze and '
       'pale blue sky.')

B(key='HZ_CURFEW_BELL', kind='REG', name='Curfew Bell', tech=FOUND, adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  eff=[('CommerceChanges', commerce(1))],
  once=[('FLAMMABILITY', -10)], props=[('CRIME', -3)], flav=[('GROWTH', 3), ('GOLD', 1)],
  summary='+1 gold, flammability -10, crime -3',
  pedia="The word curfew comes from the Old French couvre-feu, cover the fire. It goes back to a law ascribed to "
        "William the Conqueror that all lights and fires were to be covered at the ringing of a bell at eight in "
        "the evening, so that sparks from an untended hearth would not burn down a town of timber houses; the same "
        "word named the metal cover put over the embers for the night. The evening bell also closed the town. In "
        "medieval Galway a curfew bell rang every night before the gates were locked, and in Kilkenny the watchmen "
        "guarded the market stalls from curfew to cockcrow. A town that rang its curfew had fewer fires and fewer "
        "people abroad in the dark.",
  strategy="An evening bell that covers the fires and closes the gates makes the city less likely to burn and cuts "
           "crime.",
  icon='A small bell in a stone gable above a town gate at dusk, a hooded watchman with a lantern below. Dusk blue, '
       'stone and lantern gold.')

B(key='HZ_BELLFOUNDERS_LOAM_YARD', kind='REG', name="Bellfounders' Loam Yard", tech=FOUND, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1),
  eff=[('YieldChanges', yields(0, 1)),
       ('BuildingProductionModifiers', bprod([(TOWER, 25), (CHIMING, 25), (CARILLON, 25), (BELFRY, 10), (TSAR, 10)]))],
  flav=[('PRODUCTION', 3), ('CULTURE', 2)],
  summary='+1 production; +25 percent production of Church Bell Towers, Chiming Towers and City Carillons, +10 '
          'percent of the Belfry of Bruges and the Tsar Bell',
  pedia="A bell is cast in loam. On a core of brick or stone the founders built up an exact model of the inside of "
        "the bell in sand or loam, sometimes mixed with straw and horse manure, and turned it smooth against a "
        "wooden template, the strickle board. On this they laid a false bell, the bell's own shape, with its "
        "lettering and figures in wax, and over that the cope of fireproof clay, strengthened with iron rings and "
        "hemp. Then the cope was lifted off, the false bell broken away, the cope lowered again and the mould dried "
        "over a fire before the metal was poured. In the loam yard the clay was mixed and the moulds were built and "
        "dried, and the whole profile of the bell, and so its voice, was decided there.",
  strategy="A yard where bell moulds are built of loam adds production and makes bell towers, carillons and the great "
           "bell wonders quicker to build.",
  icon='A bell-shaped loam mould on a turning wooden template board, a heap of straw beside it. Earth brown, straw '
       'yellow and pale wood.')

# ------------------------------------------------------------------ Clock Chimes (Medieval, column 62)
B(key='HZ_CHIMING_TOWER', kind='REG', name='Chiming Tower', tech=CHIME, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2, 0, 2))],
  props=[('HZ_PREPAREDNESS', 2)], flav=[('CULTURE', 4), ('GOLD', 3)],
  summary='+2 gold, +2 culture, +1 happiness, preparedness 2; replaces the Church Bell Tower',
  pedia="When the clock came to the tower, the bells began to keep the town's time. The earliest tower clocks "
        "struck the hour on a single bell; then a warning tune was added before the hour, and in time the quarters "
        "were struck too, on bells tuned to each other. The bells now told the town when markets opened and closed, "
        "when the working day began and ended, and when the gates were shut, and in many towns they still rang the "
        "alarm for fire. A chiming tower put the whole city on one clock, which suited the merchants, the guilds and "
        "the magistrates as well as the clergy.",
  strategy="A tower whose bells strike the hours and quarters adds gold, culture and happiness and still warns of "
           "danger. It replaces the Church Bell Tower.",
  icon='A tall town tower with a large clock face and a cluster of bells in its open lantern top. Stone, gold and '
       'blue.')

B(key='HZ_CLOCK_JACK_HOUSE', kind='REG', name='Clock Jack House', tech=CHIME, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(1, 0, 1))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 3), ('GOLD', 2)],
  summary='+1 happiness, +1 gold, +1 culture, tourism 2',
  pedia="A jacquemart, or clock jack, is an automaton: a figure of wood or metal that strikes the hours on a bell "
        "with its hammer. One of the oldest and best known was set on the south tower of Notre-Dame at Dijon by "
        "Philip the Bold, Duke of Burgundy, in 1383, and others still strike on the Zytglogge in Bern and, as a "
        "pair of bronze Moors, on the clock tower of Saint Mark's square in Venice. The origin of the name is "
        "disputed; one theory links it to the jacke, a tool of the steeplejacks who built church towers. Jacks "
        "also strike on astronomical clocks such as those of Wimborne Minster and Norwich Cathedral, and a figure "
        "turning as the hour strikes still draws people into the square.",
  strategy="Mechanical figures that strike the hours bring visitors, a little gold and culture and make the people "
           "happier. Two of them are needed for the Royal Carillon School.",
  icon='A painted wooden knight automaton raising a hammer beside a bell on a clock tower ledge. Red, gold and stone '
       'grey.')

B(key='HZ_BELFRY_OF_BRUGES', kind='WW', name='Belfry of Bruges', tech=CHIME, adv='ADVISOR_ECONOMY', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 6), ('PrereqOrBuildings', blist(TOWER_LINE))],
  eff=[('CommerceChanges', commerce(4, 0, 3)), ('CommerceModifiers', commerce(10)), ('iHappiness', 2),
       ('iTradeRoutes', 1)],
  gp=('UNIT_MERCHANT', 2), props=[('HZ_PREPAREDNESS', 5), ('TOURISM', 3)],
  flav=[('GOLD', 5), ('CULTURE', 4)], nuke=False,
  summary='+4 gold, +3 culture, +10 percent gold, +2 happiness, +1 trade route, Great Merchant points, preparedness 5, '
          'tourism 3; needs pop 6 and a Church Bell Tower or Chiming Tower',
  pedia="The belfry was added to the market square of Bruges around 1240, when the city was a great centre of the "
        "Flemish cloth trade. It held the city's treasury and archives and served as a lookout for fire and other "
        "dangers. Fire took the upper half in 1280 and the archives with it; the octagonal top was added between "
        "1483 and 1487, and wooden spires burned in 1493 and 1741. Its bells told the town the time, the working "
        "hours and the alarm of fire, and in the sixteenth century they became a carillon, played from a keyboard; "
        "from 1604 the city paid a carillonneur to play on Sundays, holidays and market days. Today forty-seven "
        "bells hang in the eighty-three metre tower above the old market hall, and the belfry is part of the "
        "World Heritage listing of the belfries of Belgium and France.",
  strategy="The bell tower of a great cloth town brings gold, culture, a trade route and Great Merchants and keeps "
           "the city prepared. It needs a Church Bell Tower or Chiming Tower in the city.",
  icon='A tall brown medieval brick belfry with an octagonal top stage rising above a market hall. Brown brick, '
       'stone and sky blue.',
  splash='The market square of Bruges in the sixteenth century: the tall brown belfry with its octagonal crown rises '
         'above the market hall, merchants in fur-trimmed gowns and cloth traders with bales crowd the stalls, and a '
         'carillonneur can be glimpsed at the keyboard high in the tower while pigeons scatter. Brown brick, stone, '
         'wool colours and blue sky.')

# ------------------------------------------------------------------ Change Ringing (Renaissance, column 79)
B(key='HZ_RINGING_CHAMBER', kind='REG', name='Ringing Chamber', tech=RING, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 3))],
  flav=[('CULTURE', 4)],
  summary='+3 culture, +1 happiness',
  pedia="Change ringers stand in a circle in the ringing chamber, a room in the tower below the bells, each holding "
        "one rope. The ropes drop through the floors above from the wheels of the bells and end in a woollen grip, "
        "the sally, at about the height of a ringer's hands; the bells are rung up until they rest mouth upwards, "
        "and from then on every pull sends a bell round through a full circle. The walls of the chamber carry the "
        "tower's history in peal boards that record each full peal, the method, the changes, the time it took and "
        "the names of the band; at Chatteris one board records 5,040 changes rung in two hours and forty-nine "
        "minutes in 1910.",
  strategy="A ringing room with its band and peal boards adds culture and happiness. Two of them are needed for the "
           "Royal Carillon School.",
  icon='A wooden peal board with gilded lettering on a stone wall above a circle of hanging bell ropes. Dark wood, '
       'gold and red.')

B(key='HZ_RINGERS_SOCIETY', kind='REG', name="Ringers' Society", tech=RING, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 1),
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  gp=('UNIT_ARTIST', 2), props=[('CRIME', -3)], flav=[('CULTURE', 4), ('GROWTH', 1)],
  summary='+1 happiness, +1 culture, Great Artist points, crime -3',
  pedia="Change ringing grew up in societies. The Ancient Society of College Youths, founded in London in 1637, and "
        "the Scholars of Cheapside, who rang at Saint Mary-le-Bow, gathered young men who met to ring and to work out "
        "new methods, and they played a leading part in the early growth of the art. Fabian Stedman, a printer's "
        "apprentice from Herefordshire, joined the Scholars of Cheapside and was their treasurer in 1662, was "
        "accepted by the College Youths in 1664 and became their Master in 1682. The College Youths still exist and "
        "still provide ringers for the bells of the City of London.",
  strategy="A society of ringers makes the city happier and more orderly and brings Great Artists.",
  icon='A group of men in seventeenth-century coats raising tankards round a table under a painted bell sign. Dark '
       'green, brown and gold.')

# Reviewer r14-rev-t2: decision 17 - the school dates from 1922, two eras after the plan's Renaissance tech, and the
# thread has no later technology; homed on the live Industrial tech National Symbols (live column 92), the tech
# that the thread's last technology (Tuned Carillons) feeds, within one era of 1922; re-priced by the capstone rule.
B(key='HZ_CAPSTONE_CARILLON', kind='NW', name='Royal Carillon School', tech='TECH_HZ_NATIONAL_SYMBOLS',
  home_note='decision 17: 1922 institution; moved from Change Ringing (Renaissance) to National Symbols (Industrial)',
  adv='ADVISOR_CULTURE',
  capstone='CARILLON', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(JACK, 2), (CHAMBER, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('GlobalBuildingExtraCommerces', gbec([(CHIMING, (1, 0, 2)), (CHAMBER, (0, 0, 2)), (JACK, (1, 0, 2))])),
       ('CommerceModifiers', commerce(0, 0, 10))],
  flav=[('CULTURE', 5), ('GOLD', 1)],
  summary='capstone: every Chiming Tower +1 gold +2 culture, every Ringing Chamber +2 culture, every Clock Jack House +1 '
          'gold +2 culture; +10 percent culture; needs 2 Clock Jack Houses and 2 Ringing '
          'Chambers (not scaled by map size)',
  pedia="Jef Denyn of Mechelen, born in 1862, studied to be an engineer but in 1881 took over the carillon of Saint "
        "Rumbold's Cathedral when his father, the city carillonneur, went blind; he was appointed to the post in "
        "1887. He improved the transmission of the instrument so that a player could control loud and soft, fast "
        "passages and the tremolo, and his playing drew worldwide interest to the instrument. In 1922 he founded in Mechelen "
        "the first higher school for carillon players in the world, later named the Royal Carillon School Jef "
        "Denyn, an international institute of campanology. During the First World War Denyn and his family were "
        "refugees in England. He died in 1941.",
  strategy="The school of the tower players strengthens every Chiming Tower, Ringing Chamber and "
           "Clock Jack House you own. It needs two Clock Jack Houses and two Ringing Chambers in your empire.",
  icon='A tall stepped-gable school front of red brick with a single bronze bell framed in a laurel wreath above its '
       'door. Red brick, bronze and green.',
  splash='The cathedral tower of Saint Rumbold in Mechelen around 1925: in the playing cabin high in the tower a '
         'student in a waistcoat strikes the wooden batons of the carillon keyboard with closed fists while a teacher '
         'stands listening behind, the great bells hanging above them and the roofs of the city below. Grey stone, '
         'bronze, oak brown and evening gold.')

# ------------------------------------------------------------------ Tuned Carillons (Renaissance, column 80)
B(key='HZ_TUNING_FOUNDRY', kind='REG', name='Tuning Foundry', tech=TUNED, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqBonuses', bonuses(BELL_METAL))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 0, 1)), ('CommerceModifiers', commerce(0, 0, 10)),
       ('iMilitaryProductionModifier', 10)],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 4), ('CULTURE', 4)],
  summary='+3 production, +1 culture, +10 percent culture, +10 percent military production, air pollution 1; needs '
          'Copper or Tin (ore or ingots); replaces the Bell Foundry',
  pedia="A tuning foundry casts its bells a little thick on purpose and then takes metal away until they sing. The "
        "Hemony brothers gave their bells a careful profile, thickened in certain places, and then hollowed ridges "
        "from the inner wall until the first few partial tones agreed with one another; later founders did the same "
        "work on a lathe, shaving metal from the inside of the bell as it turned. Each bell had to agree not only "
        "with itself but with every other bell of its carillon. The method was lost in the eighteenth century, and "
        "bells grew worse, until founders in England recovered true harmonic tuning in the years around 1900, and "
        "with it began the revival of the carillon.",
  strategy="A foundry that tunes its bells adds production and culture to a city with copper or tin. It replaces the "
           "Bell Foundry.",
  icon='A bronze bell turned upside down on a large lathe while a craftsman shaves metal from inside it. Bronze, '
       'steel grey and warm brown.')

B(key='HZ_CITY_CARILLON', kind='REG', name='City Carillon', tech=TUNED, adv='ADVISOR_CULTURE', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(TOWER_LINE))],
  eff=[('iHappiness', 2), ('CommerceChanges', commerce(0, 0, 4))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 5), ('GOLD', 1)],
  summary='+4 culture, +2 happiness, tourism 2; needs a Church Bell Tower or Chiming Tower',
  pedia="A carillon is an instrument of at least twenty-three bronze bells, hung fixed in a tower and tuned in "
        "chromatic order, so that they sound well together. The player sits at a keyboard of wooden batons struck "
        "with the hands, with pedals for the feet, and the batons pull the clappers through a linkage of wires; an "
        "automatic drum can play tunes and announce the time without a player. Standard instruments have about fifty "
        "bells. Carillons are usually owned by towns, churches or universities, and in the Low Countries, where they "
        "first grew up, towns competed to own the largest and the best. The belfry of Bruges today has forty-seven "
        "bells.",
  strategy="A carillon of tuned bells in the city tower adds culture and happiness and draws visitors. It needs a "
           "Church Bell Tower or Chiming Tower.",
  icon='A keyboard of wooden batons and pedals in a small tower cabin, wires rising to bells above. Oak, bronze and '
       'stone.')

B(key='HZ_TSAR_BELL', kind='WW', name='Tsar Bell', tech=TUNED, adv='ADVISOR_CULTURE', sizes=(2, 0, 2, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqOrBuildings', blist(FOUNDRY_LINE))],
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 0, 8)), ('CommerceModifiers', commerce(0, 0, 10))],
  gp=('UNIT_ARTIST', 1), props=[('TOURISM', 5)], flav=[('CULTURE', 6), ('GROWTH', 2)], nuke=True,
  summary='+8 culture, +10 percent culture, +3 happiness, Great Artist points, tourism 5; needs pop 8 and a Bell '
          'Foundry or Tuning Foundry',
  pedia="The Tsar Bell in the Moscow Kremlin is the largest bell in the world: about 202 tonnes of bell bronze, 6.14 "
        "metres high and 6.6 metres across. The Empress Anna ordered it from the pieces of an earlier giant, and in "
        "1733 the work went to the founders Ivan Motorin and his son Mikhail, who knew how to cast bronze cannon. "
        "They dug a pit ten metres deep, and after Ivan's death in 1735 Mikhail poured the bell on 25 November 1735. "
        "In the Kremlin fire of 29 May 1737, before it had ever been hung, guards threw cold water on the hot metal, "
        "which cracked it and broke off a slab of more than ten tonnes. The bell was never rung. It lay in the pit for almost a "
        "century until Auguste de Montferrand raised it onto a stone pedestal in 1836.",
  strategy="The great bell that was never rung brings culture, a culture bonus, happiness and visitors. It needs a "
           "Bell Foundry or Tuning Foundry in the city.",
  icon='An enormous bronze bell on a stone pedestal with a large broken slab leaning against its side. Bronze green, '
       'grey stone and white.',
  splash='The Moscow Kremlin on a winter day: the colossal ornamented bronze Tsar Bell sits on its stone pedestal '
         'beside the white Ivan the Great Bell Tower, the great broken slab resting against its base, while '
         'visitors in fur hats look tiny beside it under golden onion domes. Bronze green, white, gold and snow.')


def summary_table():
    for e in SPEC:
        print('  %-3s %-34s %-24s %5d  %s' % (e['kind'], e['key'], e['tech'], X.price(e['kind'], e['tech']), e['summary']))


def main():
    X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d techs' % (len(SPEC), len(ORDER)))
    summary_table()
    probs = X.check(sys.modules[__name__])
    for p in probs:
        print('CHECK:', p)
    print('own checks: %d problem(s)' % len(probs))


if __name__ == '__main__':
    sys.modules.setdefault('gen_jl', sys.modules[__name__])
    main()
