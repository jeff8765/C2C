# -*- coding: ascii -*-
"""Generator for Horizons batch ZQ (round 14 "Cavalcade", Part III, plan rows W2): six World Wonders of the
Renaissance era, placed by date on LIVE technologies (DECISIONS_R14 10).

    python gen_zq.py        (writes the XML, GameText, _work\\art_ZQ.tsv, _work\\table_zq.md; prints checks)

ONE table (ITEMS) holds every name, number and text; wlib_r14w.py (same folder, identical to ZP's) writes and
checks. Never hand-edit the generated files. Effect keys: see gen_zp.py; bonuscom = (resource, commerce
hundredths per copy). Sources of every fact: notes_ZQ.md.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wlib_r14w as L  # noqa: E402

BATCH = 'ZQ'
WP = 'https://en.wikipedia.org/wiki/'

ITEMS = [
    dict(key='HZ_NIKKO_TOSHOGU', name='Nikko Toshogu', tech='TECH_HZ_COURT_SOCIETY',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_RELIGION', 4)],
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2), ('iAnarchyModifier', -25)],
         gp=('UNIT_ARTIST', 2), props=[('PROPERTY_TOURISM', 8)],
         effect="the shogun founder's shrine: culture 8, +2 happy, -25 percent anarchy (empire; precedents Ibadat "
                "Khana, Munster Hall of Peace), Great Artist 2, visitors",
         sources=[WP + 'Nikk%C5%8D_T%C5%8Dsh%C5%8D-g%C5%AB'],
         place='Nikko, Japan',
         pedia=(
             "Nikko Toshogu, in Tochigi Prefecture, is the Shinto shrine dedicated to Tokugawa Ieyasu, founder of "
             "the Tokugawa shogunate, who is enshrined there and whose remains lie in a bronze urn at the top of "
             "hundreds of stone steps through a forest of cryptomeria. It was first built in 1617, while his son "
             "Hidetada was shogun, by the Tokugawa retainer Todo Takatora, and enlarged under the third shogun, "
             "Iemitsu. Its buildings are covered with carving in deep relief, painted in rich colours: people said "
             "one could gaze at the Yomeimon gate until sundown without tiring of it, and the sacred stable carries "
             "the three wise monkeys who hear, speak and see no evil. Through the Edo period the shogunate sent "
             "stately processions from Edo along a road lined with cedars, and the shrine's spring and autumn "
             "festivals still re-enact them. With Futarasan Shrine and Rinno-ji it forms a World Heritage Site."),
         strategy=("The shrine of a dynasty's founder: culture, happiness, Great Artist points and visitors, and "
                   "shorter anarchy whenever the government changes."),
         icon="An ornate gate of white, gold and black lacquer with a curved double roof, carved all over.",
         splash=("A richly carved two-storey shrine gate in white, gold, red and black lacquer with sweeping curved "
                 "roofs, at the top of stone steps in a forest of towering cedars; a five-storey red pagoda among the "
                 "trees; a procession of warriors in armour climbing the steps."),
         palette="Lacquer red, gold leaf, white and deep cedar green; lavish, hushed."),
    dict(key='HZ_MEXICO_CITY_CATHEDRAL', name='Metropolitan Cathedral of Mexico City',
         tech='TECH_HZ_SILVER_AMALGAMATION', adv='ADVISOR_RELIGION',
         flav=[('FLAVOR_RELIGION', 8), ('FLAVOR_CULTURE', 5)],
         religion=('RELIGION_CHRISTIANITY', 'BUILDING_CHRISTIAN_TEMPLE'),
         commerce=(0, 0, 6, 0), ints=[('iHappiness', 1), ('iStateReligionHappiness', 1)],
         gp=('UNIT_PROPHET', 2), bonuscom=[('BONUS_SILVER_ORE', (100,)), ('BONUS_SILVER_WARES', (100,))],
         props=[('PROPERTY_TOURISM', 6)],
         effect='the cathedral of New Spain: culture 6, +1 happy (+1 state religion), Great Prophet 2, visitors, +1 '
                'gold per Silver Ore and per Silver Wares; Christianity and a Christian Temple',
         sources=[WP + 'Mexico_City_Metropolitan_Cathedral'],
         place='Mexico City, Mexico',
         pedia=(
             "The Metropolitan Cathedral of the Assumption stands on the north side of the Zocalo in Mexico City, on "
             "top of the former sacred precinct of Tenochtitlan near the ruins of the Templo Mayor. In 1552 it was "
             "agreed that the Spanish Crown, the comendadores and the Indigenous people under the archbishop would "
             "share the cost of a new cathedral. Building began in 1573 around the first church raised after the "
             "conquest, to plans by the Spanish architect Claudio de Arciniega, and went on until 1813; over those "
             "two and a half centuries nearly every architect, painter, sculptor and gilder of the viceroyalty "
             "worked on it, so that Gothic, Baroque, Churrigueresque and Neoclassical styles meet in one building. "
             "Its towers rise 67 metres and hold 25 bells, and the silversmiths' guild built a chapel inside. The "
             "ground beneath it sinks unevenly, and long restoration work has gone into its foundations."),
         strategy=("The cathedral of a viceroyalty: culture, happiness, Great Prophet points and visitors, and gold "
                   "from silver. Needs Christianity and a Christian Temple in the city."),
         icon="A broad cathedral front with two bell-shaped tower tops and a central dome.",
         splash=("A vast cathedral of grey stone on a great paved square, two tall bell towers capped with bell-shaped "
                 "roofs, a richly carved Baroque central portal and a tiled dome; a crowd and market stalls on the "
                 "square; ruins of an older stepped temple excavated beside it; mountains on the horizon."),
         palette="Grey and rose stone, white trim and bright market colours; monumental, festive."),
    dict(key='HZ_AMSTERDAM_CANAL_RING', name='Amsterdam Canal Ring', tech='TECH_HZ_CANAL_LOCKS',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 9), ('FLAVOR_GROWTH', 3)], water=True,
         commerce=(4, 0, 2, 0), ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 25), ('iHappiness', 1)],
         gp=('UNIT_MERCHANT', 2),
         effect='a planned ring of canals: gold 4, culture 2, +1 trade route, +25 percent trade yield, +1 happy, '
                'Great Merchant 2; coast',
         sources=[WP + 'Canals_of_Amsterdam'],
         place='Amsterdam, Netherlands',
         pedia=(
             "In the early seventeenth century, with newcomers pouring into Amsterdam, the city adopted a plan to "
             "grow in concentric half-rings of canals whose ends rested on the IJ bay. Three were for houses and "
             "business: the Herengracht, named for the patrician governors of the city, the Keizersgracht or "
             "Emperor's Canal and the Prinsengracht for the Prince of Orange. An outer canal served defence and "
             "water management, and radial canals and more than a hundred bridges tied the rings together. Work "
             "began in the north-western sector in 1613 and was finished there around 1625; after 1664 the southern "
             "sector followed, slowly, in a time of economic depression. The three main canals were dug in the "
             "Dutch Golden Age, and about 1,550 monumental buildings line them today. The seventeenth-century "
             "canal ring area became a World Heritage Site in 2010."),
         strategy=("A planned ring of canals and merchant houses: gold, culture, an extra trade route, richer trade, "
                   "happiness and Great Merchant points. The city must be on the coast."),
         icon="Tall narrow gabled brick houses reflected in a curving canal, a hump-backed bridge.",
         splash=("A curving canal lined with elm trees and tall narrow brick merchant houses with stepped and bell "
                 "gables and hoisting beams; barges unloading barrels at the quay; an arched stone bridge; a church "
                 "spire behind; soft northern light on the water."),
         palette="Brick red, canal green, white window frames and pale sky; orderly, prosperous."),
    dict(key='HZ_SI_O_SE_POL', name='Si-o-se-pol', tech='TECH_HZ_RIVER_HYDRAULICS',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_GOLD', 5)], river=True,
         commerce=(2, 0, 4, 0), ints=[('iHappiness', 2)], gp=('UNIT_GREAT_ENGINEER', 2),
         props=[('PROPERTY_TOURISM', 6)],
         effect='bridge, dam and promenade: culture 4, gold 2, +2 happy, Great Engineer 2, visitors; river',
         sources=[WP + 'Si-o-se-pol'],
         place='Isfahan, Iran',
         pedia=(
             "The Allahverdi Khan Bridge, better known as Si-o-se-pol, the bridge of thirty-three spans, crosses the "
             "Zayanderud, the largest river of the Iranian Plateau, at Isfahan, the capital of Safavid Iran. It was "
             "built between 1599 and 1602 in the reign of Shah Abbas the Great, under the supervision of Allahverdi "
             "Khan Undiladze, the Georgian-born commander-in-chief of his armies, whose name it bears. Two rows of "
             "stone arches, one above the other, carry it for nearly 298 metres; it is almost 15 metres wide and "
             "was made to serve as a dam as well as a bridge. It linked the mansions of the elite and the Armenian "
             "quarter of New Julfa to the city, and travellers wrote of the paintings that once decorated its "
             "inner passages. It is the largest of the eleven historic bridges on the river."),
         strategy=("A bridge that is also a dam and a promenade: happiness, culture, gold, Great Engineer points and "
                   "visitors. The city must stand on a river."),
         icon="A long low bridge of two tiers of pointed arches over a river.",
         splash=("A very long, low bridge of buff brick and stone with two tiers of many pointed arches reflected in a "
                 "calm river at sunset, people strolling along its arcaded upper walkway and sitting in its lower "
                 "arches by the water; poplars on the banks; domes of a city behind."),
         palette="Warm buff brick, sunset gold and river blue; graceful, sociable."),
    dict(key='HZ_PALACES_OF_ABOMEY', name='Royal Palaces of Abomey', tech='TECH_MILITARY_TRADITION',
         adv='ADVISOR_MILITARY', flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_MILITARY', 5)],
         commerce=(0, 0, 6, 0), ints=[('iHappiness', 1), ('iExperience', 3), ('iGreatGeneralRateModifier', 15)],
         gp=('UNIT_ARTIST', 3), props=[('PROPERTY_TOURISM', 4)],
         effect='a palace city whose walls record its kings: culture 6, +1 happy, +3 experience, +15 percent Great '
                'General rate, Great Artist 3, visitors',
         sources=[WP + 'Royal_Palaces_of_Abomey'],
         place='Abomey, Benin',
         pedia=(
             "Abomey was the capital of Dahomey, the West African kingdom of the Fon people, founded in 1625. Twelve "
             "kings ruled it until 1900, and the palaces they built within the royal enclosure, ten in all, spread "
             "over 47 hectares; at its height the site could house up to 8,000 people. Dahomey grew into a military "
             "and commercial power that dominated trade with European slave traders on the Slave Coast, selling them "
             "its prisoners of war, until the late nineteenth century. The kingdom kept its official history in "
             "painted bas-reliefs of earth from anthills mixed with palm oil, set into the walls and pillars of the "
             "palaces, which recorded the victories and power of each king. France conquered Dahomey in the war of "
             "1892 to 1894. The palaces of Ghezo and Glele now house the Historical Museum of Abomey, and the site "
             "became a World Heritage Site in 1985."),
         strategy=("A palace city whose walls tell its history: culture, happiness, Great Artist points, veteran "
                   "units trained in the city and faster Great Generals."),
         icon="A red earth palace wall set with square coloured relief panels of animals and warriors.",
         splash=("A long wall of red earth under a deep thatched roof, set with rows of square painted bas-relief "
                 "panels of lions, sharks, warriors and ships; a royal court in the sandy yard with parasols and "
                 "drummers; palms and a hot hazy sky."),
         palette="Red laterite, ochre, indigo and white; proud, storied."),
    dict(key='HZ_JANTAR_MANTAR', name='Jantar Mantar', tech='TECH_HZ_CELESTIAL_MECHANICS',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 10)],
         commerce=(0, 6, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 8)],
         effect='masonry instruments of naked-eye astronomy: research 6 +10 percent, 1 Scientist slot, Great '
                'Scientist 3, education',
         sources=[WP + 'Jantar_Mantar,_Jaipur'],
         place='Jaipur, India',
         pedia=(
             "Sawai Jai Singh II, the Rajput king who founded Jaipur, found that the astronomical tables of his day "
             "did not match what he saw in the sky, and built five observatories in different cities to make better "
             "ones. At Jaipur several instruments stood by 1728, the observatory was essentially complete in 1734, "
             "and in 1735, at the height of the work, at least 23 astronomers were employed there; it replaced Delhi "
             "as his main observatory. Its nineteen instruments of masonry and metal measure time, predict eclipses "
             "and find the positions of stars and planets with the naked eye. The Vrihat Samrat Yantra, a sundial 27 "
             "metres high whose face is set at the latitude of Jaipur, is the largest stone sundial in the world and "
             "marks time in steps of two seconds. The tables of Jai Singh, the Zij-i Muhammad Shahi, drew on older "
             "ones such as those of Ulugh Beg and were used in India for a century."),
         strategy=("Giant instruments of stone: research and a research bonus, a Scientist slot, Great Scientist "
                   "points and education."),
         icon="A giant triangular stone sundial with a staircase hypotenuse and curved quadrant wings.",
         splash=("A courtyard of enormous ochre and white masonry instruments under a blazing sun: a towering "
                 "triangular sundial with a staircase up its slope flanked by vast curved quadrants, sunken bowls "
                 "marked with scales, rings and arcs; small figures of astronomers with plumb lines; a pink palace "
                 "behind."),
         palette="Sandstone ochre, lime white and hard blue sky; geometric, bright."),
]

# plan rows of W2 that are not written as planned (name -> why); checked by wlib_r14w.run
EXPLAINED = {
    'Nikko Toshogu': ('re-homed from TECH_DIVINE_RIGHT (col 64) to TECH_HZ_COURT_SOCIETY (col 75): DECISIONS_R14 10 '
                      'puts it at column 70 or later; court ritual and shogunal processions fit Court Society'),
    'Old Summer Palace (Yuanmingyuan)': ('reserve row: not needed - no W2 main row is listed in '
                                         'plan\\wonders_taken_by_threads.tsv (checked at every run)'),
}

if __name__ == '__main__':
    sys.exit(L.run(BATCH, ITEMS, EXPLAINED, 'Renaissance wonders placed by date'))
