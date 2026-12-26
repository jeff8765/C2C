# -*- coding: utf-8 -*-
"""Batch TE (round 7 "Tapestry", thread "the Engine": power and energy) - the generator.

ONE table (TECHS, BUILDINGS, REHOMES, GP_NAMES, HINTS below) holds every name, number and text of the batch.
Running this script writes, under HorizonsDev\\staging\\TE:
    Modules\\Horizons\\Horizons_TE_CIV4BuildingInfos.xml
    XML\\GameText\\Modules\\Horizons\\Horizons_TE_CIV4GameText.xml   (technology texts included)
    techs_TE.tsv, art_TE.tsv, rehome_TE.tsv, gp_names_TE.tsv, hints_TE.json
notes_TE.md is written by hand.  Python 3.11:  python gen_te.py
"""
import json, os, io

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                      # ...\staging\TE
B = 'TE'

EARTH = ['MAPCATEGORY_EARTH']
ORBIT = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']

# ================================================================================================ technologies
# type, advisor, flavors, effects, quote_source, name (= plan), pedia, quote, strategy, icon brief
TECHS = [
    dict(type='TECH_HZ_ATMOSPHERIC_ENGINE', name='Atmospheric Engine', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_PRODUCTION:7;FLAVOR_SCIENCE:4;FLAVOR_GOLD:2', effects='',
         quote_source='Thomas Savery, English patent of 2 July 1698 (wording as quoted in the Wikipedia article "Thomas Savery")',
         quote='"A new invention for raiseing of water and occasioning motion to all sorts of mill work by the impellent force of fire." - Thomas Savery, patent of 1698',
         pedia=("The atmospheric engine was the first machine to turn the heat of a fire into steady, useful work. In 1690 "
                "Denis Papin showed that steam condensed under a piston leaves a near vacuum, so that the weight of the air "
                "drives the piston down, and in 1698 Thomas Savery patented a pump that raised water by fire. Thomas "
                "Newcomen, an ironmonger of Dartmouth, and his partner John Calley joined the two ideas: a large open "
                "cylinder under a rocking beam, steam let in beneath the piston, a jet of cold water to condense it, and "
                "the atmosphere doing the rest, about twelve strokes a minute. Their first successful engine began pumping "
                "the Conygree Coalworks near Dudley Castle in 1712, and more than a hundred were at work by the time "
                "Newcomen died. The engine wasted most of its coal, because each jet of water chilled the cylinder, and in "
                "1769 James Watt's separate condenser began the cure. By then the atmospheric engine had drained deep "
                "mines, fed coal to the furnaces that coke smelting would transform, and taught a generation to reckon "
                "with the weight of the air and the power of heat."),
         strategy=("Unlocks the Engine House, which drains the mines of a coal-burning city and adds production for its coal "
                   "and metal ores, and the Dudley Castle Engine wonder. It leads on to Coke Smelting and the age of steam."),
         icon='A Newcomen beam engine in silhouette: a heavy dark rocking beam on a stone wall, a brass-coloured cylinder '
              'under one end and pump rods hanging from the other. Colours: soot black, brass yellow, a puff of white steam.'),
    dict(type='TECH_HZ_VOLTAIC_PILE', name='Voltaic Pile', advisor='ADVISOR_SCIENCE',
         flavors='FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:2;FLAVOR_GOLD:2', effects='',
         quote_source='Humphry Davy, "The Bakerian Lecture, on some new Phenomena of chemical Changes produced by Electricity", read November 1807, Philosophical Transactions 1808 pt. 1 pp. 4-5 (excerpt as given on Wikiquote "Humphry Davy")',
         quote='"Small globules, having a high metallic lustre, and being precisely similar in visible characters to quicksilver." - Humphry Davy, on the first potassium, 1807',
         pedia=("In the 1780s Luigi Galvani of Bologna made the legs of dissected frogs twitch with a circuit of two metals "
                "and believed he had found an electricity inside living things. Alessandro Volta of Pavia disagreed: the "
                "metals themselves, he argued, made the current. To prove it he stacked discs of zinc and copper or silver, "
                "each pair separated by cloth or card soaked in brine, and the pile gave a steady current for as long as "
                "it held together. He described it in a letter to Joseph Banks of the Royal Society dated 20 March 1800. "
                "The same year William Nicholson and Anthony Carlisle used a pile to split water into hydrogen and oxygen, "
                "and in 1807 Humphry Davy, with large batteries at the Royal Institution, isolated potassium and sodium. "
                "The voltaic pile was the first source of continuous current. Electrochemistry and electroplating began "
                "with it, the early telegraphs ran on its descendants, and the experiments that joined electricity to "
                "magnetism were made with it."),
         strategy=("Unlocks the Electroplating Works, which turns copper wares and silver into plated silverware, and the "
                   "Royal Institution, a wonder of research and great scientists. It opens the way to Electromagnetism."),
         icon='A voltaic pile: a short upright stack of alternating copper-red and zinc-grey discs between three glass rods, '
              'two wires leading off with a small bright spark between them. Colours: copper red, zinc grey, spark blue-white.'),
    dict(type='TECH_HZ_ELECTROMAGNETISM', name='Electromagnetism', advisor='ADVISOR_SCIENCE',
         flavors='FLAVOR_SCIENCE:9;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', effects='',
         quote_source='Michael Faraday, laboratory journal entry 10,040, 19 March 1849, printed in Henry Bence Jones (ed.), The Life and Letters of Faraday (1870), vol. II p. 248 (via Wikiquote "Michael Faraday")',
         quote='"Nothing is too wonderful to be true, if it be consistent with the laws of nature." - Michael Faraday, laboratory journal, 1849',
         pedia=("In 1820 Hans Christian Oersted of Copenhagen saw that a wire carrying current from a voltaic pile "
                "deflected a compass needle: electricity and magnetism were one subject. Andre-Marie Ampere in Paris set "
                "out the same year to measure how currents act on one another, and the electromagnet followed. The reverse "
                "step was taken by Michael Faraday at the Royal Institution in 1831: a changing magnetic field drives a "
                "current in a wire. Joseph Henry found the same effect independently in America. Faraday turned a copper "
                "disc between the poles of a magnet and drew a current from it, the first generator, and Hippolyte Pixii "
                "added a commutator in 1832. In 1866 and 1867 Henry Wilde, Werner Siemens and Charles Wheatstone showed "
                "that a generator could feed its own magnets, and in 1871 Zenobe Gramme's ring dynamo made electricity "
                "a product to be sold. The telegraph, the electric motor, the dynamo and in time the power station all "
                "grew from these discoveries, and Faraday's lines of force became Maxwell's theory of light."),
         strategy=("Unlocks the Dynamo Works for production and the Electrical Laboratory for research. The Telegraph, "
                   "Electricity and Aluminum Smelting all build on it."),
         icon='A horseshoe magnet, red with silver poles, with a coil of copper wire between its arms and curved field lines '
              'around it. Colours: magnet red, copper orange, pale blue field lines.'),
    dict(type='TECH_HZ_ALTERNATING_CURRENT', name='Alternating Current', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_PRODUCTION:7;FLAVOR_GOLD:4;FLAVOR_SCIENCE:4;FLAVOR_GROWTH:2', effects='',
         quote_source='Nikola Tesla, My Inventions (Electrical Experimenter, 1919), chapter III; text as on Wikisource "My Inventions"',
         quote='"The idea came like a flash of lightning and in an instant the truth was revealed." - Nikola Tesla, My Inventions, 1919',
         pedia=("Edison's first central stations of 1882 sent direct current at about a hundred volts and could serve "
                "customers only within about a mile. Alternating current offered a way out: with a transformer its voltage "
                "can be raised for the long journey, where the losses are small, and lowered again at the door. Lucien "
                "Gaulard and John Gibbs showed a transformer in London in 1882; Zipernowsky, Blathy and Deri of the Ganz "
                "works in Budapest patented the efficient closed-core design in 1885; and on 20 March 1886 William Stanley "
                "lit offices and shops along the main street of Great Barrington, Massachusetts, with an alternating "
                "current system built for George Westinghouse. In 1888 Westinghouse licensed Nikola Tesla's patents for "
                "the polyphase induction motor. In 1891 Mikhail Dolivo-Dobrovolsky sent three-phase power 176 kilometres "
                "to the electrical exhibition at Frankfurt, and in 1896 the Adams power plant at Niagara Falls began to "
                "send its power to Buffalo. The war of the currents was over: the grid of transformers, substations and long "
                "lines that followed runs on alternating current to this day."),
         strategy=("Unlocks the Substation, which makes power go further in every city that has it, the Adams Power Plant "
                   "wonder and the Institution of Electrical Engineers, the national wonder that crowns this thread."),
         icon='A sine wave in bright yellow running through a stylised iron transformer core with two coils, one copper, '
              'one silver. Colours: yellow wave, dark iron grey, copper.'),
    dict(type='TECH_HZ_LITHIUM_ION_BATTERIES', name='Lithium-Ion Batteries', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:5;FLAVOR_GOLD:3', effects='',
         quote_source='The Nobel Prize in Chemistry 2019, prize motivation (citation), Royal Swedish Academy of Sciences, 9 October 2019 (as quoted in the Wikipedia article "Lithium-ion battery")',
         quote='"For the development of lithium-ion batteries." - Royal Swedish Academy of Sciences, citation of the Nobel Prize in Chemistry, 2019',
         pedia=("A lithium-ion cell stores energy by moving lithium ions between two electrodes that take them in and give "
                "them up again without being destroyed. In the 1970s a chemist at Exxon built a rechargeable cell with a "
                "titanium disulfide cathode, but its anode of lithium metal could catch fire. In 1980 John Goodenough "
                "and Koichi Mizushima found that lithium cobalt oxide made a cathode of much higher voltage, and in 1985 Akira "
                "Yoshino of Asahi Kasei paired such a cathode with an anode of carbon that held lithium ions instead of "
                "bare metal. Sony sold the first lithium-ion batteries in 1991. Light, rechargeable and dense with "
                "energy, they made mobile telephones and laptop computers practical, and later electric cars; between "
                "1991 and 2024 the price of a cell fell by about 99 percent. Three of its inventors shared the Nobel "
                "Prize in Chemistry in 2019. The same cells, gathered by the thousand, became the storage of the "
                "renewable grid that fuel cells had once been expected to provide."),
         strategy=("Unlocks the Battery Cell Plant, which makes Electrolytic Cells from lithium, and the Battery Recycling "
                   "Plant, which wins lithium back from spent cells. Renewable Energy and wearable computers follow."),
         icon='A single cylindrical battery cell lying at an angle, green body with a silver cap and a bold white plus sign, '
              'a small lightning bolt on its side. Colours: green, silver, white.'),
    dict(type='TECH_HZ_GRID_STORAGE', name='Grid Storage', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_PRODUCTION:6;FLAVOR_GROWTH:3;FLAVOR_GOLD:3', effects='',
         quote_source='Thomas Edison as reported by Elbert Hubbard, The Fra: A Journal of Affirmation, vol. 5 no. 1, April 1910, pp. 6-7 (sourced on Wikiquote "Thomas Edison"); a reported remark, not Edison\'s own writing',
         quote='"When we learn how to store electricity, we will cease being apes ourselves; until then we are tailless orang-outangs." - Thomas Edison, as reported in 1910',
         pedia=("Electricity must be used the moment it is made, so a grid has always had to match supply to demand second "
                "by second. The oldest answer is pumped storage: at the end of the nineteenth century engineers in the "
                "Alps began to pump water uphill when power was cheap and let it run back through turbines when it was "
                "needed, and pumped hydro is still the largest store of grid energy in the world, about 181 gigawatts in "
                "2023. Britain's Dinorwig, opened in 1984 inside a Welsh mountain, goes from idle to full output in about "
                "sixteen seconds. Wind and sunlight vary from second to second and from week to week, and storing their "
                "surplus became a central problem of the twenty-first century. Cheap lithium-ion cells answered much of "
                "it: grid batteries grew from about one gigawatt in 2013 to about 88 gigawatts, with home systems, in "
                "2023. They also steady the grid's frequency within a fraction of a second, and forecasting software "
                "decides from moment to moment whether to charge or to release."),
         strategy=("Unlocks the Battery Storage Farm, which keeps the surplus of a city's wind or solar plants, and "
                   "Dinorwig Power Station, a wonder that raises production across the whole empire."),
         icon='A tall battery gauge, half filled with bright green bars, standing beside a small wind turbine and a sun. '
              'Colours: green charge bars, white turbine, warm yellow sun on dark blue.'),
    dict(type='TECH_HZ_ORBITAL_SOLAR_POWER', name='Orbital Solar Power', advisor='ADVISOR_ECONOMY',
         flavors='FLAVOR_PRODUCTION:7;FLAVOR_SCIENCE:5;FLAVOR_GOLD:3', effects='',
         quote_source='Peter E. Glaser, US patent 3,781,647 "Method and apparatus for converting solar radiation to electrical power", granted 25 December 1973, first sentence of the abstract (Google Patents)',
         quote='"Solar radiation is collected and converted to microwave energy by means maintained in outer space on a satellite system." - Peter Glaser, US patent 3,781,647, 1973',
         pedia=("Above the atmosphere sunlight is never dimmed by cloud, and in high orbit it hardly knows night, so a "
                "collector in space gathers far more over a year than the same panel on the ground. In 1968 the engineer "
                "Peter Glaser proposed the solar power satellite: huge arrays in geosynchronous orbit turning sunlight "
                "into microwaves and beaming them to receiving antennas, rectennas, on Earth; his patent was granted in "
                "1973. William Brown had flown a model helicopter on a microwave beam in 1964. NASA and the Department "
                "of Energy studied the idea from 1978, with a reference design of a transmitting antenna a kilometre "
                "across and a rectenna ten kilometres wide working at 2.45 gigahertz, and Gerard O'Neill argued that such "
                "satellites should be built in space from lunar material. The cost of launch kept it on paper for "
                "decades, but in 2015 Japanese engineers beamed 1.8 kilowatts across fifty metres, and in 2023 a small "
                "Caltech satellite beamed power in orbit and sent a detectable trace of it to the ground."),
         strategy=("Unlocks the Powersat Assembly Yard, which builds the orbital transmitters of beamed power faster in an "
                   "orbital city. Wireless Electricity follows."),
         icon='A solar power satellite: a wide dark-blue solar panel wing with a round white transmitter dish beneath it, '
              'three thin orange beam lines falling from the dish. Colours: deep blue panels, white dish, orange beams.'),
]

# ================================================================================================ buildings
# Each building: identity, class, texts, art brief, and its XML body as an ordered list of (tag, value).
# value: str -> <tag>value</tag>;  list -> nested children;  ('raw', [...]) handled by emit().
def L(*items):
    return list(items)

def yields(*v):                    # positional iYield list
    return [('iYield', str(x)) for x in v]

def commerces(*v):
    return [('iCommerce', str(x)) for x in v]

def prop_src(prop, amount):
    return ('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', prop),
                               ('iAmountPerTurn', str(amount))])

def flavors(*pairs):
    return ('Flavors', [('Flavor', [('FlavorType', f), ('iFlavor', str(v))]) for f, v in pairs])

def bonus_yield(bonus, *v):
    return ('BonusYieldChange', [('BonusType', bonus), ('YieldChanges', yields(*v))])

def extra_commerce(bld, *v):
    return ('BuildingExtraCommerce', [('BuildingType', bld), ('CommerceChanges', commerces(*v))])

def prereq_amount(bld, n):
    return ('PrereqBuilding', [('BuildingType', bld), ('iNumBuildingNeeded', str(n))])

def spec(sp, n):
    return ('SpecialistCount', [('SpecialistType', sp), ('iSpecialistCount', str(n))])

BUILDINGS = [
    # ------------------------------------------------------------------ Atmospheric Engine
    dict(name='ENGINE_HOUSE', disp='Engine House', cls='REG', tech='TECH_HZ_ATMOSPHERIC_ENGINE', cats=EARTH,
         advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_FORGE', cost=535,
         effect='+2 production; +1 production for each of coal, iron, copper, tin and lead ore; -1 health, air pollution',
         body=[('Bonus', 'BONUS_COAL'),
               ('PrereqInCityBuildings', [('BuildingType', 'BUILDING_MINING_CAMP')]),
               ('COST', None),
               ('iHealth', '-1'),
               ('YieldChanges', yields(0, 2)),
               ('BonusYieldChanges', [bonus_yield('BONUS_COAL', 0, 1), bonus_yield('BONUS_IRON_ORE', 0, 1),
                                      bonus_yield('BONUS_COPPER_ORE', 0, 1), bonus_yield('BONUS_TIN_ORE', 0, 1),
                                      bonus_yield('BONUS_LEAD_ORE', 0, 1)]),
               ('iAsset', '4'), flavors(('FLAVOR_PRODUCTION', 8)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('PropertyManipulators', [prop_src('PROPERTY_AIR_POLLUTION', 3)])],
         pedia=("An engine house was the tall stone or brick building that held a beam engine at a mine. The cylinder "
                "stood inside on heavy foundations, and the great beam rocked out through one wall over the shaft, where "
                "it worked the pump rods that lifted water from the workings below. From 1712 Newcomen engines of this "
                "kind stood at coal pits and metal mines across Britain, wherever water had set a limit on how deep men "
                "could dig. Burning the cheap small coal of the pit itself, they let miners go down to depths that hand "
                "pumps and horse gins could never have drained. Later engine houses held the more economical engines of "
                "Watt and his successors, and the ruined houses of the Cornish mines, roofless towers with tall chimneys "
                "beside them, are still the emblem of a mining landscape."),
         strategy=("Build it in a mining city that has coal: it adds production, and more for each of coal, iron, copper, "
                   "tin and lead ore that the city has."),
         art='A tall, narrow, roofless-looking granite engine house with a round-topped window and a heavy wooden beam '
             'projecting from its upper wall over a mine shaft, a slim brick chimney beside it. Grey stone, dark timber, '
             'a wisp of smoke; green moorland around.'),
    dict(name='DUDLEY_CASTLE_ENGINE', disp='Dudley Castle Engine', cls='WW', tech='TECH_HZ_ATMOSPHERIC_ENGINE',
         cats=EARTH, advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_FORGE', cost=3210,
         effect='+4 production, +10 percent production; Engine Houses built 50 percent faster everywhere; Great Engineer points',
         body=[('Bonus', 'BONUS_COAL'),
               ('PrereqInCityBuildings', [('BuildingType', 'BUILDING_HZ_ENGINE_HOUSE')]),
               ('COST', None),
               ('YieldChanges', yields(0, 4)),
               ('YieldModifiers', yields(0, 10)),
               ('GlobalBuildingProductionModifiers', [('BuildingProductionModifier', [
                   ('BuildingType', 'BUILDING_HZ_ENGINE_HOUSE'), ('iProductionModifier', '50')])]),
               ('GreatPeopleUnitType', 'UNIT_GREAT_ENGINEER'), ('iGreatPeopleRateChange', '2'),
               ('iAsset', '12'), flavors(('FLAVOR_PRODUCTION', 10), ('FLAVOR_SCIENCE', 3)),
               ('iConquestProb', '100'), ('iHurryCostModifier', '100'), ('bNukeImmune', '1'),
               ('PropertyManipulators', [prop_src('PROPERTY_TOURISM', 2)])],
         pedia=("The first successful steam engine of Thomas Newcomen and John Calley began work in 1712 at the Conygree "
                "Coalworks at Tipton, near Dudley Castle in the Black Country of England. It pumped water from the coal "
                "workings with a beam rocked by the weight of the atmosphere, about twelve strokes a minute, and it kept "
                "working. Thomas Barney's engraving of 1719 made it known, and engines of the same pattern spread to mine "
                "after mine: more than a hundred were at work by the time of Newcomen's death. They were the first "
                "machines in history to draw steady work from fuel, the beginning of the age of steam. In 1986 a "
                "full-size working replica of the Dudley Castle engine, built from Barney's engraving, was completed at "
                "the Black Country Living Museum."),
         strategy=("A production wonder for a coal-mining city with an Engine House; it also makes Engine Houses quicker "
                   "to build in every city and brings Great Engineers."),
         art='The 1712 Newcomen engine as in Thomas Barney\'s 1719 engraving: a tall brick engine house with a great '
             'timber beam projecting from its top over a pit shaft, a boiler house with a smoking chimney, and the '
             'ruined towers of Dudley Castle on a wooded hill behind. Brick red, soot black, grey sky.'),
    # ------------------------------------------------------------------ Voltaic Pile
    dict(name='ELECTROPLATING_WORKS', disp='Electroplating Works', cls='REG', tech='TECH_HZ_VOLTAIC_PILE', cats=EARTH,
         advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_FORGE', cost=655,
         effect='+3 gold, +1 production; provides Silver Wares; water pollution',
         body=[('Bonus', 'BONUS_COPPER_WARES'),
               ('PrereqBonuses', [('Bonus', 'BONUS_SILVER_INGOTS')]),
               ('COST', None),
               ('YieldChanges', yields(0, 1)),
               ('CommerceChanges', commerces(3)),
               ('ExtraFreeBonuses', [('ExtraFreeBonus', [('FreeBonus', 'BONUS_SILVER_WARES'), ('iNumFreeBonuses', '1')])]),
               ('iAsset', '4'), flavors(('FLAVOR_GOLD', 7), ('FLAVOR_PRODUCTION', 2)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('PropertyManipulators', [prop_src('PROPERTY_WATER_POLLUTION', 3)])],
         pedia=("Electroplating lays a thin coat of one metal on another with an electric current: the object hangs in a "
                "bath of dissolved metal salt, and the current carries the metal onto it. Luigi Brugnatelli first did it "
                "with a voltaic pile in 1805, but his work found no industrial use for some thirty years. In 1840 George and Henry "
                "Elkington of Birmingham, using John Wright's discovery that a bath of potassium cyanide deposits gold and "
                "silver well, took out the first electroplating patents and founded an industry; from 1844 their works "
                "ran on one of the first electrical generators used in industry. Silver-plated spoons, teapots and "
                "candlesticks of base metal brought the look of silver to ordinary tables, and later plating with "
                "nickel, chromium and zinc protected steel from rust."),
         strategy=("Plates copper wares with silver: adds gold and provides Silver Wares for the empire. It needs Copper "
                   "Wares and Silver Ingots, and its baths foul the water."),
         art='A Victorian workshop interior: a row of long tanks of pale green liquid with copper rods across them, '
             'silver spoons and teapots hanging from the rods on wires, a bank of glass battery jars along the wall. '
             'Gleaming silver, copper, pale green.'),
    dict(name='ROYAL_INSTITUTION', disp='Royal Institution', cls='WW', tech='TECH_HZ_VOLTAIC_PILE', cats=EARTH,
         advisor='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY', cost=3930,
         effect='+15 percent research, +3 culture, 2 Scientist places, education; Great Scientist points',
         body=[('iPrereqPopulation', '6'),
               ('PrereqInCityBuildings', [('BuildingType', 'BUILDING_UNIVERSITY')]),
               ('COST', None),
               ('CommerceChanges', commerces(0, 0, 3)),
               ('CommerceModifiers', commerces(0, 15)),
               ('SpecialistCounts', [spec('SPECIALIST_SCIENTIST', 2)]),
               ('GreatPeopleUnitType', 'UNIT_SCIENTIST'), ('iGreatPeopleRateChange', '2'),
               ('iAsset', '12'), flavors(('FLAVOR_SCIENCE', 10), ('FLAVOR_CULTURE', 3)),
               ('iConquestProb', '100'), ('iHurryCostModifier', '100'), ('bNukeImmune', '1'),
               ('PropertyManipulators', [prop_src('PROPERTY_EDUCATION', 15), prop_src('PROPERTY_TOURISM', 2)])],
         pedia=("The Royal Institution of Great Britain was founded in London in 1799 on a proposal by Benjamin Thompson, "
                "Count Rumford, to bring science before the public, and it has stood at 21 Albemarle Street ever since. "
                "Its lectures made Humphry Davy famous, and with its large voltaic batteries he isolated potassium and "
                "sodium in 1807 and soon afterwards calcium, barium, magnesium, strontium and boron. His assistant and "
                "successor Michael Faraday made most of his discoveries in its laboratories, electromagnetic induction "
                "among them. In 1825 the Institution began its Friday Evening Discourses and its Christmas Lectures for "
                "young people, and both still continue. Ten chemical elements were discovered or isolated in its "
                "laboratories, and fifteen scientists connected with it have won Nobel Prizes."),
         strategy=("A research wonder for a university city: more research and culture, two Scientist places, a steady "
                   "flow of education and Great Scientist points."),
         art='The classical facade of the Royal Institution on Albemarle Street, London: a row of tall Corinthian '
             'half-columns across a grey-cream stone front, gas lamps and a crowd in nineteenth-century dress arriving '
             'for an evening lecture. Cream stone, lamplight gold, evening blue.'),
    # ------------------------------------------------------------------ Electromagnetism
    dict(name='DYNAMO_WORKS', disp='Dynamo Works', cls='REG', tech='TECH_HZ_ELECTROMAGNETISM', cats=EARTH,
         advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', cost=680,
         effect='+3 production, +5 percent production, 1 Engineer place; +2 production more with Electricity; air pollution',
         body=[('Bonus', 'BONUS_IRON_WARES'),
               ('PrereqBonuses', [('Bonus', 'BONUS_COPPER_WARES'), ('Bonus', 'BONUS_COPPER_INGOTS')]),
               ('COST', None),
               ('YieldChanges', yields(0, 3)),
               ('YieldModifiers', yields(0, 5)),
               ('TechYieldChanges', [('TechYieldChange', [('PrereqTech', 'TECH_ELECTRICITY'),
                                                          ('TechYield', yields(0, 200))])]),
               ('SpecialistCounts', [spec('SPECIALIST_ENGINEER', 1)]),
               ('iAsset', '4'), flavors(('FLAVOR_PRODUCTION', 9)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('Properties', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', '5')])]),
               ('PropertyManipulators', [prop_src('PROPERTY_AIR_POLLUTION', 3)])],
         pedia=("A dynamo works built the machines that turn motion into electric current. After Siemens and Wheatstone "
                "announced the self-exciting dynamo to the Royal Society in 1867, and Zenobe Gramme's ring armature of "
                "1871 gave a smooth and strong current, the dynamo became an industrial product: iron castings for the "
                "field magnets, laminated armatures, copper windings insulated by hand, commutators built up from copper "
                "bars. The first buyers were electroplaters and arc-lit streets and factories, then the central power "
                "stations of the 1880s. The same works soon built electric motors as well, for a motor is a dynamo run "
                "the other way round, and the electrical engineering firms of the twentieth century grew out of them."),
         strategy=("A production building for an industrial city with iron and copper; it gains more production once "
                   "Electricity arrives and its machines have power stations to serve."),
         art='A high brick machine shop with skylights, rows of half-built dynamos on the floor: round iron field frames, '
             'copper-wound armatures on stands, a travelling crane overhead. Iron black, copper orange, daylight from '
             'above.'),
    dict(name='ELECTRICAL_LABORATORY', disp='Electrical Laboratory', cls='REG', tech='TECH_HZ_ELECTROMAGNETISM',
         cats=EARTH, advisor='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY', cost=680,
         effect='+4 research, -5 gold, 1 Scientist place, education',
         body=[('PrereqInCityBuildings', [('BuildingType', 'BUILDING_UNIVERSITY')]),
               ('COST', None),
               ('CommerceChanges', commerces(-5, 4)),
               ('SpecialistCounts', [spec('SPECIALIST_SCIENTIST', 1)]),
               ('iAsset', '4'), flavors(('FLAVOR_SCIENCE', 8)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('Properties', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', '5')])]),
               ('PropertyManipulators', [prop_src('PROPERTY_EDUCATION', 5)])],
         pedia=("Faraday had worked with little more than batteries, wire, magnets and his own hands. By the 1870s the "
                "science of electricity had become a matter of exact measurement, and universities built laboratories for "
                "it: rooms of benches, galvanometers, standard cells and induction coils, kept free of stray iron so that "
                "delicate magnetic readings could be trusted. The Cavendish Laboratory at Cambridge opened in 1874, paid "
                "for by the Duke of Devonshire, with James Clerk Maxwell as its first professor. Technical colleges across "
                "Europe and America followed with laboratories of their own, where cables and instruments were tested and "
                "the electrical engineers that the telegraph and lighting companies needed were trained."),
         strategy=("A research building for a university city: more research, a Scientist's place and a steady flow of "
                   "education, at a small cost in gold."),
         art='A Victorian laboratory room: long wooden benches with brass galvanometers, glass battery jars and coils of '
             'copper wire, a blackboard with field-line diagrams, tall windows. Polished wood brown, brass, copper, '
             'chalk white.'),
    # ------------------------------------------------------------------ Alternating Current
    dict(name='SUBSTATION', disp='Substation', cls='REG', tech='TECH_HZ_ALTERNATING_CURRENT', cats=EARTH,
         advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', cost=800,
         effect='with power: +5 percent production; needs Power Lines',
         body=[('PrereqInCityBuildings', [('BuildingType', 'BUILDING_POWER_LINES')]),
               ('COST', None),
               ('PowerYieldModifiers', yields(0, 5)),
               ('iAsset', '4'), flavors(('FLAVOR_PRODUCTION', 7), ('FLAVOR_GOLD', 3)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('Properties', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', '2')])])],
         pedia=("A substation is where the high voltage of the transmission lines is stepped down by transformers to the "
                "voltage that streets and factories can use, and where switches and breakers protect the network from "
                "faults. The first came with alternating current in the late 1880s and 1890s; by the twentieth century "
                "every town had them, fenced yards of transformers, insulators and busbars, or a small brick building of "
                "their own on a street corner. Without them a power station could serve only its own neighbourhood. With "
                "them one station can feed a whole region, and many stations can share one grid."),
         strategy=("In a city that has power it adds a little production. It needs Power Lines; the Adams Power Plant "
                   "gives one to every city of yours on its continent."),
         art='A fenced substation yard: two large grey transformers with ribbed cooling fins, white porcelain insulators '
             'on tall bushings, overhead busbars on steel gantries, a small brick switch house behind. Steel grey, '
             'porcelain white, warning yellow signs.'),
    dict(name='ADAMS_POWER_PLANT', disp='Adams Power Plant', cls='WW', tech='TECH_HZ_ALTERNATING_CURRENT', cats=EARTH,
         advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_PLANTHYDRO', cost=4800,
         effect='power; +10 production; a free Substation in every city of the owner on the continent; Great Engineer points',
         body=[('bRiver', '1'),
               ('PrereqInCityBuildings', [('BuildingType', 'BUILDING_HYDRO_PLANT'),
                                          ('BuildingType', 'BUILDING_HZ_SUBSTATION')]),
               ('COST', None),
               ('YieldChanges', yields(0, 10)),
               ('bPower', '1'),
               ('FreeAreaBuilding', 'BUILDING_HZ_SUBSTATION'),
               ('GreatPeopleUnitType', 'UNIT_GREAT_ENGINEER'), ('iGreatPeopleRateChange', '2'),
               ('iAsset', '12'), flavors(('FLAVOR_PRODUCTION', 10), ('FLAVOR_GOLD', 4)),
               ('iConquestProb', '100'), ('iHurryCostModifier', '100'), ('bNukeImmune', '1'),
               ('PropertyManipulators', [prop_src('PROPERTY_TOURISM', 3)])],
         pedia=("The Edward Dean Adams Power Plant at Niagara Falls, New York, began operating on 25 August 1895, the "
                "first large-scale alternating current power station. Its builder, the Cataract Construction Company "
                "under Edward Dean Adams, had been persuaded by George Forbes in 1893 to choose polyphase alternating "
                "current. Westinghouse built ten generators of 5,000 horsepower each on the designs of Nikola Tesla and "
                "Benjamin Lamme, and from November 1896 transformers raised the voltage to 11,000 volts to carry the "
                "power some twenty miles to Buffalo, and later to Lockport and Tonawanda. It proved that a single great station could supply a whole region, which is how "
                "electricity has been made ever since. The plant closed in 1961; its transformer house, designed by "
                "McKim, Mead and White, survives as a National Historic Landmark."),
         strategy=("Power and production for its city, and a free Substation in every city of yours on the continent, "
                   "which adds five percent production in every powered city there. It needs a river, a Hydro Plant "
                   "and a Substation."),
         art='The Adams power house at Niagara: a long stone hall with tall round-arched windows in the style of a '
             'Renaissance palazzo, inside a row of large round dark-green generators with brass rails, the mist of the '
             'falls beyond. Pale stone, dark green, brass, white mist.'),
    dict(name='INSTITUTION_OF_ELECTRICAL_ENGINEERS', disp='Institution of Electrical Engineers', cls='NW',
         tech='TECH_HZ_ALTERNATING_CURRENT', cats=EARTH, advisor='ADVISOR_SCIENCE', sound='AS2D_BUILD_UNIVERSITY',
         cost=1600,
         effect='capstone: +5 research, 2 Engineer places; every Dynamo Works +1 gold, Electrical Laboratory +1 research, '
                'Substation +1 gold +1 research, Battery Storage Farm +1 gold',
         body=[('PrereqAmountBuildings', [prereq_amount('BUILDING_HZ_DYNAMO_WORKS', 2),
                                          prereq_amount('BUILDING_HZ_ELECTRICAL_LABORATORY', 1),
                                          prereq_amount('BUILDING_HZ_SUBSTATION', 2)]),
               ('COST', None),
               ('CommerceChanges', commerces(0, 5)),
               ('SpecialistCounts', [spec('SPECIALIST_ENGINEER', 2)]),
               ('GlobalBuildingExtraCommerces', [extra_commerce('BUILDING_HZ_DYNAMO_WORKS', 1),
                                                 extra_commerce('BUILDING_HZ_ELECTRICAL_LABORATORY', 0, 1),
                                                 extra_commerce('BUILDING_HZ_SUBSTATION', 1, 1),
                                                 extra_commerce('BUILDING_HZ_BATTERY_STORAGE_FARM', 1)]),
               ('iAsset', '8'), flavors(('FLAVOR_SCIENCE', 6), ('FLAVOR_PRODUCTION', 6), ('FLAVOR_GOLD', 4)),
               ('iHurryCostModifier', '100'), ('bNeverCapture', '1'),
               ('PropertyManipulators', [prop_src('PROPERTY_EDUCATION', 5)])],
         pedia=("The Institution of Electrical Engineers began in London in 1871 as the Society of Telegraph Engineers, "
                "when the telegraph was the whole of the electrical industry. As electric lighting and power grew, it "
                "became the Society of Telegraph Engineers and Electricians in 1880 and the Institution of Electrical "
                "Engineers in 1888, with Lord Kelvin as its president the next year. It moved to Savoy Place on the "
                "Victoria Embankment in 1909 and was incorporated by Royal Charter in 1921. It published its members' "
                "papers, set the standards of the profession and published the wiring regulations that are today the "
                "British Standard BS 7671. In 2006 it merged with the Institution of Incorporated Engineers to form the "
                "Institution of Engineering and Technology."),
         strategy=("The national wonder of the Engine thread. It needs Dynamo Works, an Electrical Laboratory and "
                   "Substations in your empire, and pays gold and research on every one of them, and later on every "
                   "Battery Storage Farm."),
         art='Savoy Place on the Victoria Embankment in London: a broad pale stone building with a tall arched entrance '
             'and rows of windows, a statue of Michael Faraday on a pedestal in front, the Thames on the left. Pale '
             'Portland stone, bronze, grey-green river.'),
    # ------------------------------------------------------------------ Lithium-Ion Batteries
    dict(name='BATTERY_CELL_PLANT', disp='Battery Cell Plant', cls='REG', tech='TECH_HZ_LITHIUM_ION_BATTERIES',
         cats=EARTH, advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', cost=1845,
         effect='+3 production, +3 gold; provides Electrolytic Cells; needs Lithium, a Factory and power',
         body=[('bPrereqPower', '1'),
               ('Bonus', 'BONUS_LITHIUM'),
               ('PrereqInCityBuildings', [('BuildingType', 'BUILDING_FACTORY')]),
               ('COST', None),
               ('iHealth', '-1'),
               ('YieldChanges', yields(0, 3)),
               ('CommerceChanges', commerces(3)),
               ('ExtraFreeBonuses', [('ExtraFreeBonus', [('FreeBonus', 'BONUS_ELECTROLYTIC_CELLS'), ('iNumFreeBonuses', '1')])]),
               ('iAsset', '4'), flavors(('FLAVOR_PRODUCTION', 7), ('FLAVOR_GOLD', 3)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('Properties', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', '10')])]),
               ('PropertyManipulators', [prop_src('PROPERTY_AIR_POLLUTION', 3)])],
         pedia=("A cell plant makes lithium-ion cells by the million. The electrode materials are mixed into slurries and "
                "coated onto metal foil, dried, pressed and cut; the electrodes are wound or stacked with a thin "
                "separator between them, sealed in a can or a pouch and filled with electrolyte; and every cell is then "
                "charged slowly for the first time, a step called formation, before it is tested. Much of the work is "
                "done in dry rooms, because moisture ruins the cells. Plants of this kind grew from the 1990s to supply "
                "telephones and laptops, and in the 2010s to the size of whole districts to supply electric cars and "
                "grid storage."),
         strategy=("Makes Electrolytic Cells from Lithium in a powered city with a Factory - the cells that power grids "
                   "and battery storage need - and adds production and gold."),
         art='A long, clean white factory hall seen from inside: a coating line with shining copper and aluminium foil '
             'running over rollers, workers in white suits, rows of green cylindrical cells on trays. White, foil silver '
             'and copper, battery green.'),
    dict(name='BATTERY_RECYCLING_PLANT', disp='Battery Recycling Plant', cls='REG', tech='TECH_HZ_LITHIUM_ION_BATTERIES',
         cats=EARTH, advisor='ADVISOR_GROWTH', sound='AS2D_BUILD_FACTORY', cost=1845,
         effect='+2 production, +2 gold; provides Lithium; less water pollution; needs Electrolytic Cells',
         body=[('Bonus', 'BONUS_ELECTROLYTIC_CELLS'),
               ('PrereqInCityBuildings', [('BuildingType', 'BUILDING_FACTORY')]),
               ('COST', None),
               ('YieldChanges', yields(0, 2)),
               ('CommerceChanges', commerces(2)),
               ('ExtraFreeBonuses', [('ExtraFreeBonus', [('FreeBonus', 'BONUS_LITHIUM'), ('iNumFreeBonuses', '1')])]),
               ('iAsset', '4'), flavors(('FLAVOR_PRODUCTION', 4), ('FLAVOR_GROWTH', 3), ('FLAVOR_GOLD', 2)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('PropertyManipulators', [prop_src('PROPERTY_WATER_POLLUTION', -4)])],
         pedia=("Spent lithium-ion batteries hold lithium, cobalt, nickel, manganese and copper, often in richer "
                "concentrations than the ores they were first won from. A recycling plant discharges and shreds them into "
                "a dark powder, the black mass, and recovers the metals from it, by smelting, by dissolving them out with "
                "acids, or by taking the cathode material apart directly, and returns them to the cell makers. As electric "
                "cars multiplied in the 2010s and 2020s, battery recycling grew from a niche into an industry, and "
                "European law began to require a minimum share of recycled metal in new batteries."),
         strategy=("Wins Lithium back from spent cells, so a city without lithium of its own can keep a Battery Cell Plant "
                   "working; it also keeps heavy metals out of the water."),
         art='A recycling yard and plant: crates of old battery packs and laptop batteries on a conveyor leading into a '
             'shredder housing, a heap of black powder and a row of steel leaching tanks, a green recycling arrow on the '
             'wall. Black, steel grey, recycling green.'),
    # ------------------------------------------------------------------ Grid Storage
    dict(name='BATTERY_STORAGE_FARM', disp='Battery Storage Farm', cls='REG', tech='TECH_HZ_GRID_STORAGE', cats=EARTH,
         advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', cost=2305,
         effect='+5 production, less air pollution; needs Electrolytic Cells, Power Lines and a solar or wind plant',
         body=[('Bonus', 'BONUS_ELECTROLYTIC_CELLS'),
               ('PrereqInCityBuildings', [('BuildingType', 'BUILDING_POWER_LINES')]),
               ('PrereqOrBuildings', [('BuildingType', 'BUILDING_SOLAR_PHOTOVOLTAIC_POWER_PLANT'),
                                      ('BuildingType', 'BUILDING_SOLAR_MIRROR_ARRAY_POWER_PLANT'),
                                      ('BuildingType', 'BUILDING_WIND_FARM')]),
               ('COST', None),
               ('YieldChanges', yields(0, 5)),
               ('iAsset', '4'), flavors(('FLAVOR_PRODUCTION', 7), ('FLAVOR_GROWTH', 2)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '100'),
               ('Properties', [('Property', [('PropertyType', 'PROPERTY_FLAMMABILITY'), ('iPropertyValue', '10')])]),
               ('PropertyManipulators', [prop_src('PROPERTY_AIR_POLLUTION', -6)])],
         pedia=("A battery storage farm is rows of steel containers full of lithium-ion cells, joined to the grid through "
                "inverters and a substation. It charges when wind and sun produce more than the grid needs and discharges "
                "when they fall away, and it can answer the sudden loss of a power station within a fraction of a second. "
                "The Hornsdale Power Reserve in South Australia, connected on 1 December 2017 with 100 megawatts, showed "
                "how fast such a farm could be built and how fast it could act: two weeks later, when a large coal unit "
                "tripped, it was injecting power into the grid seconds before the conventional reserve responded. Larger "
                "farms followed within a few years."),
         strategy=("Keeps the surplus of a city's solar or wind plant: more production and less smoke, since fewer fuel "
                   "plants have to run. It needs Electrolytic Cells and Power Lines."),
         art='Rows of white shipping-container battery units on gravel beside a field of wind turbines, cooling fans on '
             'their roofs, a small substation with transformers at the end of the rows. White containers, green land, '
             'pale blue sky.'),
    dict(name='DINORWIG_POWER_STATION', disp='Dinorwig Power Station', cls='WW', tech='TECH_HZ_GRID_STORAGE', cats=EARTH,
         advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_PLANTHYDRO', cost=13830,
         effect='power; +5 percent production in every city; Great Engineer points',
         body=[('PrereqInCityBuildings', [('BuildingType', 'BUILDING_HZ_BATTERY_STORAGE_FARM')]),
               ('PrereqOrBuildings', [('BuildingType', 'BUILDING_HYDRO_PLANT'),
                                      ('BuildingType', 'BUILDING_RENEWABLE_MEGACOMPLEX')]),
               ('COST', None),
               ('bPower', '1'),
               ('GlobalYieldModifiers', yields(0, 5)),
               ('GreatPeopleUnitType', 'UNIT_GREAT_ENGINEER'), ('iGreatPeopleRateChange', '2'),
               ('iAsset', '12'), flavors(('FLAVOR_PRODUCTION', 10), ('FLAVOR_GROWTH', 3)),
               ('iConquestProb', '100'), ('iHurryCostModifier', '100'), ('bNukeImmune', '1'),
               ('PropertyManipulators', [prop_src('PROPERTY_TOURISM', 4)])],
         pedia=("Dinorwig Power Station, the Electric Mountain, is a pumped-storage scheme built inside Elidir Fawr near "
                "Llanberis in Snowdonia, north Wales. Work began in 1974, and it opened in 1984 at a cost of 425 million "
                "pounds. When power is cheap its six 300-megawatt machines pump water from the lake of Llyn Peris up to "
                "the reservoir of Marchlyn Mawr, more than 500 metres higher; when demand surges they run as turbines and "
                "send it back down. With its machines spinning it can go from nothing to about 1,700 megawatts in some "
                "sixteen seconds, which is what it was built for: the sudden peaks and losses of a national grid. Its "
                "main machine hall, known as the concert hall, is 180 metres long and 51 metres high, cut out of the "
                "rock."),
         strategy=("Power for its city and more production in every city of the empire. It needs a Battery Storage Farm "
                   "and a Hydro Plant (or a Renewable Megacomplex) in the city."),
         art='A bare Welsh mountainside above a dark lake, an upper reservoir dam on the skyline, and a cutaway into the '
             'mountain showing a vast lit cavern with six round turbine-generators in a row. Slate grey, lake blue-black, '
             'cavern light warm yellow.'),
    # ------------------------------------------------------------------ Orbital Solar Power (space)
    dict(name='POWERSAT_ASSEMBLY_YARD', disp='Powersat Assembly Yard', cls='REG', tech='TECH_HZ_ORBITAL_SOLAR_POWER',
         cats=ORBIT, advisor='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', cost=4755,
         effect='(orbital cities) +10 production; Phased-Array Power Transmitter built 50 percent faster here',
         body=[('PrereqOrBuildings', [('BuildingType', 'BUILDING_CISLUNAR_SOLAR_ARRAY'),
                                      ('BuildingType', 'BUILDING_DEEP_SPACE_SOLAR_ARRAY_INNER_SOLAR_SYSTEM'),
                                      ('BuildingType', 'BUILDING_DEEP_SPACE_SOLAR_ARRAY_OUTER_SOLAR_SYSTEM'),
                                      ('BuildingType', 'BUILDING_DEEP_SPACE_SOLAR_ARRAY_TRANSNEPTUNIAN')]),
               ('COST', None),
               ('YieldChanges', yields(0, 10)),
               ('BuildingProductionModifiers', [('BuildingProductionModifier', [
                   ('BuildingType', 'BUILDING_HZ_PHASED_ARRAY_TRANSMITTER'), ('iProductionModifier', '50')])]),
               ('iAsset', '4'), flavors(('FLAVOR_PRODUCTION', 7)),
               ('iConquestProb', '66'), ('iHurryCostModifier', '10000')],
         pedia=("The solar power satellite studies of the 1970s found that the hardest part of the idea was not the "
                "physics but the lifting: every satellite needed an enormous mass of panels, frame and antenna. Gerard "
                "O'Neill proposed to build them in space instead, from lunar and asteroid material, by the people who "
                "lived there. A powersat assembly yard is that proposal at work: a free-fall factory where thin-film "
                "panels are laid across lattice frames kilometres long and transmitter antennas are tiled together, "
                "before each finished satellite is pushed slowly out to its station."),
         strategy=("An orbital city's production building; it also speeds up the Phased-Array Power Transmitter that "
                   "beams power down to the rectennas of Earth, Luna and Mars."),
         art='A free-fall construction yard in orbit: a long open lattice frame with dark-blue solar panels being laid '
             'across it by small robot arms, a round transmitter dish half assembled at one end, Earth curving below. '
             'Deep blue, silver lattice, Earth blue-white, black space.'),
]

# ================================================================================================ re-homes
REHOMES = [
    ('BUILDING_HZ_PHASED_ARRAY_TRANSMITTER', 'building', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER',
     'it IS an orbital solar power transmitter (round 3, batch OP: a solar-array city beams power to rectennas); the thread '
     'brief names it. rehome_check.py: VERDICT: SAFE-EARLIER (105 -> 104, nothing stranded; BONUS_HZ_BEAMED_POWER keeps '
     'TechCityTrade Wireless Electricity, so the bonus works from 105 - see notes)'),
    ('BUILDING_HZ_RECTENNA_FARM', 'building', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER',
     'the Earth receiving end of the same transmitter line (needs the transmitter in the empire); moves together with it. '
     'rehome_check.py: VERDICT: SAFE-EARLIER (105 -> 104, nothing stranded)'),
    ('BUILDING_HZ_LUNAR_NIGHT_RECTENNA', 'building', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER',
     'the Luna receiving end of the transmitter line; moves together with it. rehome_check.py: VERDICT: SAFE-EARLIER '
     '(105 -> 104, nothing stranded)'),
    ('BUILDING_HZ_DUST_STORM_RECTENNA', 'building', 'TECH_WIRELESS_ELECTRICITY', 'TECH_HZ_ORBITAL_SOLAR_POWER',
     'the Mars receiving end of the transmitter line; moves together with it. rehome_check.py: VERDICT: SAFE-EARLIER '
     '(105 -> 104, nothing stranded)'),
    # 2026-11-14 coordinator: NOT accepted (rows removed) - Solar Power Satellite + Microwave Power Plant (11-column
    # delay too disruptive) and Smart Grid (borderline subject). See notes_TE.md.
]

# ================================================================================================ great people
GP_NAMES = [
    ('UNIT_GREAT_ENGINEER', 'Thomas Newcomen', 'ironmonger of Dartmouth; with John Calley built the first successful atmospheric engine, Dudley Castle 1712'),
    ('UNIT_GREAT_ENGINEER', 'Thomas Savery', 'patented the steam pump "to raise water by fire" in 1698; Newcomen worked under his patent'),
    ('UNIT_SCIENTIST', 'Denis Papin', 'showed in 1690 that condensing steam under a piston leaves a vacuum'),
    ('UNIT_SCIENTIST', 'Humphry Davy', 'isolated potassium and sodium with voltaic batteries at the Royal Institution, 1807'),
    ('UNIT_SCIENTIST', 'Hans Christian Oersted', 'found in 1820 that an electric current deflects a compass needle'),
    ('UNIT_SCIENTIST', 'Andre-Marie Ampere', 'founded electrodynamics in Paris in the 1820s; the unit of current bears his name'),
    ('UNIT_SCIENTIST', 'Joseph Henry', 'found electromagnetic induction independently of Faraday; first Secretary of the Smithsonian'),
    ('UNIT_GREAT_ENGINEER', 'Zenobe Gramme', 'Belgian builder of the ring dynamo of 1871, the first commercially successful generator'),
    ('UNIT_GREAT_ENGINEER', 'Werner von Siemens', 'announced the self-exciting dynamo in 1867 and founded an electrical firm'),
    ('UNIT_GREAT_ENGINEER', 'William Stanley', 'built the first practical transformer and lit Great Barrington with AC in March 1886'),
    ('UNIT_SCIENTIST', 'Gaston Plante', 'French physicist who invented the rechargeable lead-acid battery in 1859'),
    ('UNIT_SCIENTIST', 'John Goodenough', 'found the lithium cobalt oxide cathode in 1980; Nobel Prize in Chemistry 2019; died 2023'),
]

HINTS = [
    "The Adams Power Plant gives a free Substation to every city of yours on its continent, and a Substation adds five percent production in every city that has power.",
    "The Battery Cell Plant makes Electrolytic Cells from Lithium, and the Battery Recycling Plant wins Lithium back from spent cells: a pair of cities can keep each other supplied.",
]

# ================================================================================================ writers
COST_TABLE = None   # costs are written as given; verify_te.py and hz_validate.py check them against the mod table


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def emit(out, tag, value, ind):
    pad = '\t' * ind
    if isinstance(value, list):
        out.append('%s<%s>' % (pad, tag))
        for t, v in value:
            emit(out, t, v, ind + 1)
        out.append('%s</%s>' % (pad, tag))
    else:
        out.append('%s<%s>%s</%s>' % (pad, tag, esc(value), tag))


def building_xml(b):
    t = 'BUILDING_HZ_' + b['name']
    o = []
    o.append('\t\t<BuildingInfo>')
    emit(o, 'Type', t, 3)
    if b['cls'] == 'WW':
        emit(o, 'iMaxGlobalInstances', '1', 3)
    elif b['cls'] == 'NW':
        emit(o, 'iMaxPlayerInstances', '1', 3)
    emit(o, 'MapCategoryTypes', [('MapCategoryType', c) for c in b['cats']], 3)
    emit(o, 'Description', 'TXT_KEY_' + t, 3)
    emit(o, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA', 3)
    emit(o, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY', 3)
    emit(o, 'Advisor', b['advisor'], 3)
    emit(o, 'ArtDefineTag', 'ART_DEF_' + t, 3)
    if b['cls'] in ('WW', 'NW'):
        emit(o, 'MovieDefineTag', 'ART_DEF_MOVIE_HZ_' + b['name'], 3)
    emit(o, 'ConstructSound', b['sound'], 3)
    emit(o, 'fVisibilityPriority', '1', 3)
    emit(o, 'PrereqTech', b['tech'], 3)
    space = b['cats'] == ORBIT
    for tag, val in b['body']:
        if tag == 'COST':
            emit(o, 'iCost', str(b['cost']), 3)
            if space:
                mods = ('1', '1', '1', '1')
            elif b['cls'] == 'WW':
                mods = ('3', '0', '2', '2')
            elif b['cls'] == 'NW':
                mods = ('2', '0', '0', '2')
            else:
                mods = ('2', '0', '2', '2')
            for k, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                             'iCostComplexityModifier'), mods):
                emit(o, k, v, 3)
            continue
        emit(o, tag, val, 3)
    o.append('\t\t</BuildingInfo>')
    return '\n'.join(o)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(text)


def main():
    # buildings
    parts = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch TE (round 7 "Tapestry", thread the Engine): buildings and wonders of power and energy. Generated by _work/gen_te.py - edit the table there, not this file. -->',
             '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
             '\t<BuildingInfos>']
    for b in BUILDINGS:
        parts.append(building_xml(b))
    parts += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(ROOT, 'Modules', 'Horizons', 'Horizons_TE_CIV4BuildingInfos.xml'), '\n'.join(parts))

    # texts
    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def text(tag, eng):
        tx.append('\t<TEXT>')
        tx.append('\t\t<Tag>%s</Tag>' % tag)
        tx.append('\t\t<English>%s</English>' % esc(eng))
        tx.append('\t</TEXT>')
    for t in TECHS:
        k = 'TXT_KEY_' + t['type']
        text(k, t['name'])
        text(k + '_PEDIA', t['pedia'])
        text(k + '_QUOTE', t['quote'])
        text(k + '_STRATEGY', t['strategy'])
    for b in BUILDINGS:
        k = 'TXT_KEY_BUILDING_HZ_' + b['name']
        text(k, b['disp'])
        text(k + '_PEDIA', b['pedia'])
        text(k + '_STRATEGY', b['strategy'])
    tx += ['</Civ4GameText>', '']
    write(os.path.join(ROOT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TE_CIV4GameText.xml'), '\n'.join(tx))

    # techs_TE.tsv
    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in TECHS:
        rows.append('\t'.join([t['type'], t['advisor'], t['flavors'], t['effects'], t['quote_source']]))
    write(os.path.join(ROOT, 'techs_TE.tsv'), '\n'.join(rows) + '\n')

    # art_TE.tsv
    rows = ['id\tkind\tsubject\tbrief']
    for t in TECHS:
        nm = t['type'][len('TECH_HZ_'):].lower()
        rows.append('\t'.join(['hz_tech_' + nm, 'icon', 'technology: ' + t['name'], t['icon']]))
    for b in BUILDINGS:
        aid = 'hz_' + b['name'].lower()
        cls = {'REG': 'building', 'WW': 'World Wonder', 'NW': 'National Wonder'}[b['cls']]
        rows.append('\t'.join([aid, 'icon', '%s: %s' % (cls, b['disp']), b['art']]))
        if b['cls'] in ('WW', 'NW'):
            rows.append('\t'.join([aid, 'splash', '%s: %s' % (cls, b['disp']), b['art']]))
    write(os.path.join(ROOT, 'art_TE.tsv'), '\n'.join(rows) + '\n')

    # rehome_TE.tsv
    rows = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOMES]
    write(os.path.join(ROOT, 'rehome_TE.tsv'), '\n'.join(rows) + '\n')

    # gp_names_TE.tsv
    rows = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP_NAMES]
    write(os.path.join(ROOT, 'gp_names_TE.tsv'), '\n'.join(rows) + '\n')

    # hints_TE.json
    write(os.path.join(ROOT, 'hints_TE.json'), json.dumps(HINTS, indent=2) + '\n')
    print('gen_te: %d technologies, %d buildings, %d re-homes, %d great-person names, %d hints written'
          % (len(TECHS), len(BUILDINGS), len(REHOMES), len(GP_NAMES), len(HINTS)))


if __name__ == '__main__':
    main()
