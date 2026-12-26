# -*- coding: ascii -*-
"""Generator for Horizons batch ZR (round 14 "Cavalcade", Part III, plan rows W3): seven World Wonders of the
Industrial era, placed by date on LIVE technologies (DECISIONS_R14 10).

    python gen_zr.py        (writes the XML, GameText, _work\\art_ZR.tsv, _work\\table_zr.md; prints checks)

ONE table (ITEMS) holds every name, number and text; wlib_r14w.py (same folder, identical to ZP's) writes and
checks. Never hand-edit the generated files. Effect keys: see gen_zp.py; free = FreeBuilding (every city of the
owner). Sources of every fact: notes_ZR.md.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wlib_r14w as L  # noqa: E402

BATCH = 'ZR'
WP = 'https://en.wikipedia.org/wiki/'
HILLS = ['TERRAIN_HILL']

ITEMS = [
    dict(key='HZ_HAWA_MAHAL', name='Hawa Mahal', tech='TECH_ROMANTICISM',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_GROWTH', 3)],
         commerce=(0, 0, 8, 0), ints=[('iHappiness', 2), ('iHealth', 2)],
         gp=('UNIT_ARTIST', 1), props=[('PROPERTY_TOURISM', 10)],
         effect='the Palace of Winds: culture 8, +2 happy, +2 health (breeze-cooled), Great Artist 1, many visitors',
         sources=[WP + 'Hawa_Mahal'],
         place='Jaipur, India',
         pedia=(
             "The Hawa Mahal, the Palace of Winds, stands at the edge of the City Palace of Jaipur and reaches to the "
             "zenana, the women's quarters. Maharaja Sawai Pratap Singh, grandson of the city's founder Jai Singh, "
             "built it in 1799 to a design by Lal Chand Ustad, inspired by the Khetri Mahal. Its five-storey front "
             "of red and pink sandstone, about 15 metres high, is a honeycomb of 953 small windows called jharokhas, "
             "screened with fine latticework, so that the royal women could watch the everyday life and festivals "
             "of the street below without being seen. The openings also draw the breeze through the building and "
             "keep its chambers cool in the heat of summer. The famous face that visitors see from the street is in "
             "fact the back of the palace. It was renovated in 2006, after a gap of fifty years."),
         strategy=("A screen of hundreds of little windows that cools the palace: culture, happiness, health, Great "
                   "Artist points and many visitors."),
         icon="A tall pink honeycomb facade of many small latticed bay windows rising to a pointed crest.",
         splash=("A five-storey pyramidal facade of pink and red sandstone covered with hundreds of small projecting "
                 "latticed windows and tiny domed balconies, above a busy street of a pink-walled city with carts, "
                 "camels and festival crowds; curtains stirring in the breeze behind the screens."),
         palette="Rose pink, terracotta and white lattice under a hot blue sky; delicate, airy."),
    dict(key='HZ_LIBRARY_OF_CONGRESS', name='Library of Congress', tech='TECH_HZ_RESEARCH_UNIVERSITIES',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 9), ('FLAVOR_CULTURE', 5)],
         commerce=(0, 11, 4, 0), cmod=(0, 10, 0, 0), gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_EDUCATION', 15)],
         effect='a national library: research 11 +10 percent, culture 4, Great Scientist 2, education (fix list, '
                'decision 18: the free Library in every city is dropped - the live National Library Service gives '
                'it - and replaced by local research)',
         sources=[WP + 'Library_of_Congress'],
         place='Washington, United States',
         pedia=(
             "On 24 April 1800 President John Adams signed an act of Congress that set aside 5,000 dollars for books "
             "for the use of Congress, and when Congress moved to Washington that November a small library was "
             "housed in the Capitol. British forces burned it in August 1814; within a month Thomas Jefferson "
             "offered his own library as a replacement, and in January 1815 Congress bought his 6,487 books, which "
             "ranged far beyond law and politics. A fire on 24 December 1851 destroyed two-thirds of the collection. "
             "From 1870 the Library received two copies of every copyrightable work printed in the United States, "
             "and between 1890 and 1897 it gained a building of its own, now the Thomas Jefferson Building. It "
             "serves as the de facto national library of the United States and is one of the largest libraries in "
             "the world, with about 173 million items in more than 470 languages."),
         strategy=("A national library: much research and a research bonus, culture, Great Scientist points and "
                   "education."),
         icon="A grand domed library building with a gilded dome and a classical portico.",
         splash=("A vast octagonal reading room under a high coffered dome, rings of desks around a central desk, "
                 "galleries of book stacks and marble columns with statues, readers at work under green lamps; "
                 "outside the windows the dome of a great capitol building."),
         palette="Marble cream, gold leaf, mahogany and green lamplight; scholarly, grand."),
    dict(key='HZ_GREAT_WAVE', name='The Great Wave off Kanagawa', tech='TECH_IMPRESSIONISM',
         adv='ADVISOR_CULTURE', flav=[('FLAVOR_CULTURE', 9), ('FLAVOR_GOLD', 3)],
         commerce=(2, 0, 12, 0), cmod=(0, 0, 10, 0),
         ints=[('iHappiness', 1), ('iForeignTradeRouteModifier', 50)],
         gp=('UNIT_ARTIST', 3), props=[('PROPERTY_TOURISM', 10)],
         effect='a print that crossed the world: culture 12 +10 percent, gold 2, +1 happy, +50 percent foreign trade '
                'yield, Great Artist 3, visitors',
         sources=[WP + 'The_Great_Wave_off_Kanagawa'],
         place='Edo (Tokyo), Japan',
         pedia=(
             "Late in 1831 the ukiyo-e artist Hokusai, then past seventy, published The Great Wave off Kanagawa, the "
             "first print of his series Thirty-six Views of Mount Fuji. Three fast barges that carried live fish to "
             "the markets of Edo Bay labour beneath a towering wave whose crest curls into claws of foam, while "
             "Mount Fuji sits small and still in the distance. Hokusai printed it with Prussian blue, a pigment that "
             "resists fading, imported through Holland from 1820, which revolutionised Japanese prints, and he joined "
             "the woodblock tradition to the perspective of European pictures. Many impressions were made; only "
             "about a hundred are thought to survive. Carried to Europe in collections of Japanese prints, it "
             "inspired Claude Monet, Vincent van Gogh and Claude Debussy, and it has been called possibly the most "
             "reproduced image in the history of art."),
         strategy=("The most famous print of Japan: culture and a culture bonus, gold, happiness, richer foreign "
                   "trade, Great Artist points and visitors."),
         icon="A huge curling blue wave with claw-like white foam over a tiny snowy mountain.",
         splash=("A woodblock printer's workshop: a printer lifting a freshly pulled sheet showing a giant curling "
                 "deep-blue wave with white claw-like foam over small boats and a tiny snow-capped mountain; carved "
                 "cherry-wood blocks, brushes and bowls of blue pigment on the low table; prints hung up to dry."),
         palette="Prussian blue, indigo, foam white and paper cream; dynamic, iconic."),
    dict(key='HZ_EASTERN_STATE_PENITENTIARY', name='Eastern State Penitentiary', tech='TECH_CRIMINOLOGY',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_PRODUCTION', 4), ('FLAVOR_GROWTH', 4)],
         yields=(0, 3, 0), ints=[('iEspionageDefense', 25)], specs=[('SPECIALIST_HZ_WARDEN', 2)],
         gp=('UNIT_GREAT_DETECTIVE', 3), props=[('PROPERTY_CRIME', -60)],
         effect='the separate system: crime -60 a turn (live Alcatraz -75, Scotland Yard -33), production 3, 2 Warden '
                'slots, +25 espionage defence, Great Detective 3',
         sources=[WP + 'Eastern_State_Penitentiary'],
         place='Philadelphia, United States',
         pedia=(
             "Eastern State Penitentiary in Philadelphia opened on 25 October 1829 to a design by John Haviland: seven "
             "corridors of heated, skylit cells radiating from a central hub like the spokes of a wheel, built to hold "
             "500 prisoners in isolation. It refined the separate or Pennsylvania system first tried at the Walnut "
             "Street Jail: each prisoner lived and worked alone in a cell, meant to reflect and reform rather than "
             "simply be punished, and the warden was required by law to visit every inmate every day. At its "
             "completion it was the largest and most expensive public building yet raised in the United States, "
             "and it became the model for more than 300 prisons around the world. Charles Dickens and Alexis de "
             "Tocqueville came to see it. Overcrowding ended its solitary system by 1913, it was in use until 1971, "
             "and it is now a National Historic Landmark open to visitors."),
         strategy=("A model prison of the separate system: much less crime, production, Warden slots, espionage "
                   "defence and Great Detective points."),
         icon="A round watch tower at the hub of long stone cell blocks radiating like wheel spokes.",
         splash=("Seen from above: a castle-like grey stone prison with crenellated gate towers, long cell blocks "
                 "radiating from a central rotunda like the spokes of a wheel, each cell with its own small walled "
                 "exercise yard; a nineteenth-century city of brick rowhouses around it; a grey winter sky."),
         palette="Granite grey, soot black and pale winter light; stern, orderly."),
    dict(key='HZ_DARJEELING_RAILWAY', name='Darjeeling Himalayan Railway', tech='TECH_HZ_PACKAGE_TOURS',
         adv='ADVISOR_ECONOMY', flav=[('FLAVOR_GOLD', 8), ('FLAVOR_CULTURE', 4)], terrain=HILLS,
         commerce=(8, 0, 4, 0),
         ints=[('iHappiness', 1), ('iHealth', 1), ('iTradeRoutes', 1), ('iTradeRouteModifier', 25)],
         gp=('UNIT_MERCHANT', 2), props=[('PROPERTY_TOURISM', 20)],
         effect='a toy train to the hill station: gold 8, culture 4, +1 happy, +1 health, +1 trade route, +25 percent '
                'trade yield, Great Merchant 2, crowds of visitors; hills nearby',
         sources=[WP + 'Darjeeling_Himalayan_Railway'],
         place='Darjeeling, India',
         pedia=(
             "In 1879 Franklin Prestage of the Eastern Bengal Railway won approval for a steam tramway from Siliguri, "
             "at the foot of the Himalayas, up to the hill town of Darjeeling, and the line was built between 1879 "
             "and 1881. Its rails are only 610 millimetres, two feet, apart. Extended in 1962 to New Jalpaiguri, it "
             "now climbs over about 88 kilometres from about 100 metres above the sea to about 2,200 metres, gaining "
             "height on zig-zags, where the train runs "
             "forward, reverses and runs forward again, and on loops; Ghum, at 2,260 metres, is the highest railway "
             "station in India, and Jorebungalow station was a storage point for tea bound for Kolkata. Small British-built "
             "B-class steam locomotives, made between 1889 and 1925, still haul special trains, and daily tourist "
             "trains run up from Darjeeling. UNESCO declared the railway a World Heritage Site on 5 December 1999."),
         strategy=("A little mountain railway of loops and zig-zags: gold, culture, an extra trade route, richer "
                   "trade, happiness, health, Great Merchant points and crowds of visitors. The city must have hills "
                   "nearby."),
         icon="A tiny blue steam locomotive puffing round a spiral loop of narrow track on a green hillside.",
         splash=("A tiny blue saddle-tank steam engine with two small carriages climbing a narrow track that loops "
                 "over itself around a garden on a steep ridge; terraced tea gardens falling away into misty valleys; "
                 "snowy Himalayan peaks above the clouds; a hill town of tin roofs on the ridge."),
         palette="Tea green, engine blue, cloud white and snow; cheerful, lofty."),
    dict(key='HZ_ORIGIN_OF_SPECIES', name='On the Origin of Species', tech='TECH_HZ_NATURAL_SELECTION',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 10), ('FLAVOR_GROWTH', 2)],
         commerce=(0, 10, 4, 0), cmod=(0, 15, 0, 0), ints=[('iHealth', 1)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 10)],
         effect='the founding book of evolutionary biology: research 10 +15 percent, culture 4, +1 health, Great '
                'Scientist 3, education',
         sources=[WP + 'On_the_Origin_of_Species'],
         place='London, England',
         pedia=(
             "Charles Darwin was at work on his big book on natural selection, built on evidence gathered since the "
             "voyage of the Beagle in the 1830s, when on 18 June 1858 a parcel from Alfred Russel Wallace in the "
             "Maluku Islands set out a very similar mechanism. On 1 July 1858 papers by both men were read together "
             "at the Linnean Society, drawing little reaction, and Darwin turned his work into what he called an "
             "abstract. John Murray published On the Origin of Species on 24 November 1859, at fifteen shillings, in "
             "a first printing of 1,250 copies that the booksellers had taken up two days before. From a mass of "
             "evidence it argued that the diversity of life arose by common descent, through a branching pattern of "
             "evolution. Darwin revised it through six editions, the last in 1872, and it is considered the "
             "foundation of evolutionary biology."),
         strategy=("The book that founded evolutionary biology: research and a strong research bonus, culture, "
                   "health, Great Scientist points and education."),
         icon="A thick green clothbound book lying open on a branching tree diagram drawn in ink.",
         splash=("A Victorian study with a green clothbound book open on a desk among specimen drawers, beetles "
                 "pinned in cases, finch skulls and a microscope; a sketch of a branching tree of life on the open "
                 "notebook; a greenhouse and a country garden beyond the window."),
         palette="Bottle green, walnut brown and soft daylight; thoughtful, quiet."),
    dict(key='HZ_LICK_OBSERVATORY', name='Lick Observatory', tech='TECH_HZ_ASTROPHOTOGRAPHY',
         adv='ADVISOR_SCIENCE', flav=[('FLAVOR_SCIENCE', 10)], terrain=HILLS + ['TERRAIN_PEAK'],
         commerce=(0, 12, 0, 0), cmod=(0, 15, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 8)],
         effect='the first mountain-top observatory: research 12 +15 percent, 2 Scientist slots, Great Scientist 3, '
                'education; hills or peaks nearby',
         sources=[WP + 'Lick_Observatory'],
         place='Mount Hamilton, California, United States',
         pedia=(
             "James Lick, a carpenter and piano maker who had grown rich in California, left 700,000 dollars for an "
             "observatory and chose its site on the summit of Mount Hamilton, east of San Jose; the county built a "
             "road to the top with a grade gentle enough for horse and mule wagons. The observatory was built "
             "between 1876 and 1887, and Lick was buried in 1887 beneath the site of its great telescope. Its "
             "36-inch lens by Alvan Clark and Sons saw first light on 3 January 1888 and was the largest refracting "
             "telescope in the world until 1897. In May 1888 the observatory passed to the University of California "
             "and became the first permanently occupied mountain-top observatory in the world. Edward Emerson Barnard "
             "photographed comets and nebulae there, and in 1892 found Amalthea, the first new moon of Jupiter since "
             "Galileo."),
         strategy=("A mountain-top observatory: research and a strong research bonus, two Scientist slots, Great "
                   "Scientist points and education. The city must have hills or peaks nearby."),
         icon="A white observatory dome on a bare mountain summit, a long refracting telescope inside.",
         splash=("Two white domes and a long classical-revival building on a bare mountain summit at dusk, a winding "
                 "road climbing the slope; inside the larger dome a very long refracting telescope points at the "
                 "first stars; city lights and a bay far below."),
         palette="Dome white, dusk violet and starlight silver; lofty, patient."),
]

# plan rows of W3 that are not written as planned (name -> why); checked by wlib_r14w.run
EXPLAINED = {
    'Palais Garnier': ('reserve row: not needed - no W3 main row is listed in plan\\wonders_taken_by_threads.tsv '
                       '(checked at every run)'),
}

if __name__ == '__main__':
    sys.exit(L.run(BATCH, ITEMS, EXPLAINED, 'Industrial wonders placed by date'))
