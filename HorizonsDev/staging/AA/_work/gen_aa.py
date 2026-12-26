# -*- coding: utf-8 -*-
"""gen_aa.py - single source of truth for Horizons batch AA (round 6 "Atlas": Spirit of the Age).

On entering each era from Ancient to Stellar every civilization (human and AI) picks one of three spirits. One trigger
per era, EVENTTRIGGER_HZ_AGE_<ERA>: iWeight -1, not recurring, OrPreReqs = the era's gateway tech, ObsoleteTechs = the
next era's gateway tech (none for the Stellar era), capital pattern (bPickCity + BuildingsRequired BUILDING_PALACE +
iNumBuildings 1). Its three free choices EVENT_HZ_AGE_<ERA>_1..3 each grant one event-only building
BUILDING_HZ_SPIRIT_<NAME> (iCost -1, no PrereqTech, bNeverCapture) with ONE empire-wide effect; it goes obsolete at the
gateway tech two eras later (Transhuman and Stellar spirits never).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_AA_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_AA_CIV4EventInfos.xml
    Modules/Horizons/Horizons_AA_CIV4BuildingInfos.xml
    XML/GameText/Modules/Horizons/Horizons_AA_CIV4GameText.xml
    art_AA.tsv
Engine reading and design: ../notes_AA.md. Independent checks: verify_aa.py.
Run:  python gen_aa.py [--table]
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

# "Everywhere" = the 15 map categories the live all-maps buildings list (Pepper2000 BUILDING_EFFECT_GALACTIC_ECONOMY,
# BUILDING_EFFECT_SOLAR_ECONOMY ...: P2K_CIV4BuildingInfos.xml 2378-2394), in their order.
ALL_MAPS = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
            'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC',
            'MAPCATEGORY_INTERSTELLAR', 'MAPCATEGORY_PLASMA', 'MAPCATEGORY_GALACTIC', 'MAPCATEGORY_MILKY_WAY',
            'MAPCATEGORY_UNIVERSAL', 'MAPCATEGORY_DISTANT', 'MAPCATEGORY_HYPERSPACE']

COMMERCE = ['gold', 'research', 'culture', 'espionage']
YIELD = ['food', 'production', 'commerce']


# ------------------------------------------------------------------------------------------------- effect vocabulary
# Every effect tag below is read by CvBuildingInfo::read and applied PLAYER-WIDE in CvPlayer::processBuilding (line
# numbers of HZ/engine/c2c/Sources in notes_AA.md); verify_aa.py re-reads both from the source.
def fx(tag, value, index=None):
    return {'tag': tag, 'value': value, 'index': index}


def phrase(e):
    """The effect in words, for the choice line (the popup hover only says "Receive a Spirit of ...")."""
    t, v, i = e['tag'], e['value'], e['index']
    if t == 'iGlobalHealth':
        return '+%d health in every city' % v
    if t == 'iGlobalHappiness':
        return '+%d happiness in every city' % v
    if t == 'iGlobalTradeRoutes':
        return '+%d trade route%s in every city' % (v, '' if v == 1 else 's')
    if t == 'iGlobalMaintenanceModifier':
        return '%d percent less maintenance in every city' % -v
    if t == 'iWorkerSpeedModifier':
        return 'workers build %d percent faster' % v
    if t == 'iGlobalGreatPeopleRateModifier':
        return '+%d percent Great People birth rate in every city' % v
    if t == 'iGreatGeneralRateModifier':
        return 'Great Generals emerge %d percent faster' % v
    if t == 'GlobalCommerceModifiers':
        return '+%d percent %s in every city' % (v, COMMERCE[i])
    if t == 'GlobalYieldModifiers':
        return '+%d percent %s in every city' % (v, YIELD[i])
    if t == 'iGlobalHurryModifier':
        return 'hurrying production costs %d percent less' % -v
    raise ValueError(t)


def short(e):
    """Compact form for tables."""
    t, v, i = e['tag'], e['value'], e['index']
    if t == 'GlobalCommerceModifiers':
        return '%+d%% %s (%s)' % (v, COMMERCE[i], t)
    if t == 'GlobalYieldModifiers':
        return '%+d%% %s (%s)' % (v, YIELD[i], t)
    unit = '%' if 'Modifier' in t else ''
    return '%+d%s (%s)' % (v, unit, t)


def S(key, name, effect, flavour, advisor, pedia, strategy, icon_subject, icon_brief):
    return dict(key=key, name=name, fx=effect, flavour=flavour, advisor=advisor, pedia=pedia, strategy=strategy,
                icon=(icon_subject, icon_brief))


# ------------------------------------------------------------------------------------------------- THE TABLE
# era code, display, gateway tech (DESIGN_R6.md section 7), chronicle text, event picture, three spirits
ERAS = [
    dict(code='ANCIENT', name='Ancient', gate='TECH_SEDENTARY_LIFESTYLE',
         text="The chronicle of %s2_city begins here, for before this there was little to chronicle. The bands that "
              "followed the herds have stayed: houses of mud brick stand where tents stood, the dead are buried "
              "beneath the floors, and grain is counted into the granary against the lean months. Someone must keep "
              "that count. Obsidian, shells and copper come in from far away. The elders ask which spirit shall guide "
              "our people through this age and the next.",
         art=('Village of the first farmers',
              'Dawn over a cluster of flat-roofed mud-brick houses with hearth smoke rising; in front a woman pours '
              'grain from a basket into a round clay granary while a man drives two oxen pulling a wooden ard through '
              'a dark field. Warm ochre and green, low golden light, no text.'),
         spirits=[
             S('PLOUGH', 'Spirit of the Plough', fx('iGlobalHealth', 1),
               'Trust the field and the granary', 'ADVISOR_GROWTH',
               "The first ploughs were scratch ploughs, or ards: a pointed beam dragged through the soil, first by "
               "people and then by oxen. Signs and pictures of the ox-drawn ard survive from Mesopotamia and Egypt, "
               "some from before 3000 BC. Harnessing an animal to the field let one family till far more land than it "
               "could with a hoe, and the surplus fed potters, priests and soldiers. With the plough came the "
               "ox-team, manure for the fields and stores that could carry a village through a bad year.",
               'Take it when poor health holds your cities back; every city can grow a little larger.',
               'wooden ard and ox yoke',
               'A simple wooden ard (a scratch plough: a forked beam with a pointed share) crossed with a curved ox '
               'yoke, on a background of furrowed brown earth with a green shoot. Earthy browns and leaf green, bold '
               'silhouette, no text.'),
             S('BRONZE', 'Spirit of Bronze', fx('iGlobalTradeRoutes', 1),
               'Send our traders after copper and tin', 'ADVISOR_ECONOMY',
               "Bronze is copper hardened with tin, and the two metals are rarely found together. The tin sources of "
               "the ancient world lay far from its cities, in Cornwall, Iberia, Central Asia and Southeast Asia, so "
               "the Bronze Age was an age of long-distance trade. The ship that sank off Uluburun in Turkey around "
               "1300 BC carried some ten tons of copper ingots and about one ton of tin, the right mix for bronze, "
               "beside ebony, ivory, amber and glass from half a dozen lands.",
               'A good choice for an empire of many connected cities, since trade routes reward roads, rivers and '
               'neighbours.',
               'oxhide copper ingot and tin',
               'A reddish copper ingot in the four-handled oxhide shape of the Bronze Age, with a small grey tin bun '
               'ingot resting on it, over a deep blue sea background. Metallic copper and pewter tones, no text.'),
             S('TABLET', 'Spirit of the Tablet', fx('iGlobalMaintenanceModifier', -10),
               'Write it all down', 'ADVISOR_ECONOMY',
               "Most of the clay tablets that survive from ancient Mesopotamia are not poems or laws but records: "
               "rations of barley and beer for workers, sheep counted at a temple, loans, receipts and contracts. "
               "Writing itself seems to have grown out of such bookkeeping in the cities of Sumer before 3000 BC. A "
               "scribe with a reed stylus could hold an official to his account long after the harvest was eaten, "
               "and a ruler could govern lands he had never seen.",
               'Pick it when the upkeep of many or distant cities weighs on your treasury.',
               'clay tablet and reed stylus',
               'A small pillow-shaped tan clay tablet covered in neat rows of wedge-shaped cuneiform marks, a cut reed '
               'stylus lying across it. Warm clay colours on a dark background, crisp shadows in the wedges, no '
               'letters of any modern alphabet, no text.'),
         ]),
    dict(code='CLASSICAL', name='Classical', gate='TECH_CLASSICAL_LIFESTYLE',
         text="In %s2_city the old kingship has grown into something larger. Paved roads run out of the gates to "
              "cities that speak other tongues, and interpreters stand in the market. The houses of the rich are "
              "warmed by hot air beneath their floors; cooks write down their recipes; citizens argue in the open "
              "square about what justice is, and are paid in coins stamped with a ruler's face. The chroniclers call "
              "it a new age. Which spirit shall carry us through it and the next?",
         art=('The classical city',
              'A straight paved road with a milestone leads to a city gate; inside, a sunlit colonnaded square where '
              'citizens in tunics and cloaks argue around a speaker while a merchant weighs silver coins. Marble '
              'white, terracotta and Mediterranean blue, no text.'),
         spirits=[
             S('EMPIRE', 'Spirit of Empire', fx('iWorkerSpeedModifier', 25),
               'Build the roads of empire', 'ADVISOR_GROWTH',
               "The great empires of the classical world were held together by roads. The Persian Royal Road ran "
               "some 2,500 kilometres from Sardis to Susa, and Herodotus wrote that nothing mortal travelled faster "
               "than its relays of royal couriers. Rome laid more than 80,000 kilometres of paved highway, with "
               "milestones, bridges and way stations, and the Qin and Han built their own network across China. The "
               "same engineers drained marshes, raised aqueducts and cleared land wherever the state needed it.",
               'Best for a growing empire with much land still to improve, as your workers finish farms, mines and '
               'roads sooner.',
               'paved road and milestone',
               'A straight Roman-style road of fitted grey paving stones running to the horizon, with a round '
               'milestone column beside it and a small arched bridge. Stone grey and olive green under a clear sky, no '
               'text or inscription.'),
             S('PHILOSOPHY', 'Spirit of Philosophy', fx('iGlobalGreatPeopleRateModifier', 10),
               'Open the schools to every question', 'ADVISOR_SCIENCE',
               "Within a few centuries of each other, Confucius and Mozi in China, the Buddha in India, and Socrates, "
               "Plato and Aristotle in Greece asked how a person should live and how a state should be ruled. Their "
               "students wrote the questions down and founded schools that outlived them: Plato's Academy taught in "
               "Athens for about three centuries. The German philosopher Karl Jaspers later called this the Axial "
               "Age, a time when many civilizations began to examine themselves.",
               'Choose it to bring more great scientists, artists, prophets and merchants to your cities.',
               'scroll and oil lamp',
               'A half-unrolled papyrus scroll beside a small lit clay oil lamp, its flame casting warm light, on a '
               'dark blue night background. Parchment cream and lamp gold, no readable writing, no text.'),
             S('AGORA', 'Spirit of the Agora', fx('iGlobalHappiness', 1),
               'Let the people meet in the square', 'ADVISOR_CULTURE',
               "The agora of a Greek city was its open heart: a market, a meeting place and a stage. In the agora of "
               "Athens citizens bought bread and pottery, heard lawsuits, read public notices and argued with "
               "Socrates, who is said to have spent his days there. The Roman forum, the bazaar and the town square "
               "played the same part elsewhere. A city where people met freely in public, with their grievances heard "
               "and their festivals shared, was a calmer city.",
               'Take it when unhappiness limits the size of your cities.',
               'colonnade of a market square',
               'A short Greek stoa colonnade of white columns with a striped awning market stall in front of it and '
               'two small figures in conversation. White marble, terracotta red and sky blue, no text.'),
         ]),
    dict(code='MEDIEVAL', name='Medieval', gate='TECH_MEDIEVAL_LIFESTYLE',
         text="Old empires have fallen and risen again, and %s2_city has outlived more than one of them. Bells and "
              "drums mark the hours from the towers, and in monasteries and temples scribes write down music and "
              "scripture so that a chant sung here is sung the same way a month's ride away. Scholars teach that the "
              "heavens turn about the Earth in perfect spheres. Fortresses rise on the hills, and in the town the "
              "crafts are forming their guilds. Which spirit shall guide us through this age and the next?",
         art=('Bells over the walled town',
              'A walled town at dusk seen from a hillside: a stone tower with a bell in its arch, a fortress on the '
              'next hill, and in the foreground a robed scribe at a window desk writing rows of musical notes on ruled '
              'lines. Deep blue sky, warm candlelight, stone grey, no text.'),
         spirits=[
             S('FAITH', 'Spirit of Faith', fx('GlobalCommerceModifiers', 10, 2),
               'Raise the spires higher', 'ADVISOR_RELIGION',
               "For much of the medieval world, faith was the largest undertaking a community knew. Cathedrals took "
               "generations to build; Cologne's, begun in 1248, was finished only in 1880. Monasteries and madrasas "
               "copied and kept books, pilgrims walked to Santiago, Mecca, Varanasi and Jerusalem, and the art of the "
               "age was mostly made for worship. Much of what later centuries treasured from the period, from "
               "illuminated manuscripts to stained glass, was made in the service of belief.",
               'Pick it to spread your borders and your culture faster, above all if you seek a cultural victory.',
               'rose window',
               'A round Gothic rose window of stained glass glowing in deep blue, ruby and gold, seen from inside '
               'with light pouring through it. Jewel colours on dark stone, symmetrical, no figures, no text.'),
             S('CHIVALRY', 'Spirit of Chivalry', fx('iGreatGeneralRateModifier', 25),
               'Swear the knights to the code', 'ADVISOR_MILITARY',
               "Chivalry was the code of the mounted warrior in medieval Europe: courage, loyalty to one's lord, "
               "generosity, and protection of the Church and the weak, at least in the songs. It grew in the eleventh "
               "and twelfth centuries with the knightly orders, the tournaments, the epics of Roland and the romances "
               "of Arthur. "
               "The samurai of Japan and the furusiyya horsemen of the Islamic world had their own codes of the "
               "warrior. Such codes made war a lifelong profession and a school for commanders.",
               'A warlike choice that brings more Great Generals to lead your armies or to settle as instructors.',
               'great helm and lance pennant',
               'A steel knight\'s great helm in profile with a red plume, a lance with a fluttering swallow-tailed '
               'blue and gold pennant behind it. Polished steel, heraldic red, blue and gold, no text, no coat of '
               'arms of any real family.'),
             S('GUILDS', 'Spirit of the Guilds', fx('GlobalYieldModifiers', 5, 1),
               'Charter the crafts', 'ADVISOR_ECONOMY',
               "Medieval guilds were associations of craftsmen and merchants, from weavers and bakers to goldsmiths, "
               "that decided who could practise a trade in a town. They set standards of quality, fixed prices, "
               "trained apprentices for years under a master and looked after members' widows. A journeyman became a "
               "master by presenting a masterpiece, the word's original meaning. Guilds could stifle competition, but "
               "for centuries they were how skill was passed on in the towns of Europe, the Islamic world and China.",
               'A steady choice for any builder, as every city produces a little more.',
               'hanging guild sign',
               'A wrought-iron bracket holding a painted wooden guild sign shaped like a key and a hammer crossed, '
               'hanging over a half-timbered shop front. Dark iron, honey wood, warm red, no text or lettering.'),
         ]),
    dict(code='RENAISSANCE', name='Renaissance', gate='TECH_RENAISSANCE_LIFESTYLE',
         text="Something has loosened in %s2_city. Artists study the bodies of the dead to learn how a hand truly "
              "bends, and draw what they find. Merchants keep their books in Hindu-Arabic numerals and solve for the "
              "unknown with algebra. Pilots steer by the compass needle far out of sight of land and come home with "
              "charts that prove the old maps wrong. Scholars hunt through old libraries for the lost books of the "
              "ancients. Which spirit shall lead us through this age and the next?",
         art=('The workshop of the new age',
              'A painter\'s workshop: on the table a sheet of anatomical drawings of a hand, a brass compass and an '
              'open ledger of numerals; through the open window a domed city and a harbour with a caravel under sail. '
              'Warm umber and gold with sea blue, no readable text.'),
         spirits=[
             S('DISCOVERY', 'Spirit of Discovery', fx('iGlobalTradeRoutes', 1),
               'Fit out the ships and sail beyond the maps', 'ADVISOR_ECONOMY',
               "Between the 1400s and the 1600s sailors joined the oceans of the world into one network of routes. Zheng "
               "He's fleets reached East Africa between 1405 and 1433; Portuguese pilots worked down the African "
               "coast and reached India in 1498; Columbus crossed the Atlantic in 1492, and the survivors of "
               "Magellan's fleet came home around the world in 1522. Trade followed the new routes, and so did "
               "conquest, epidemic and slavery. A world economy was born on these voyages.",
               'Take it to earn more from trade, above all with many coastal or well-connected cities.',
               'compass rose and caravel sail',
               'A compass rose with a gold north point behind a small caravel with triangular sails, riding a blue '
               'wave. Navy blue, gold and white, clean emblem, no text or letters on the compass.'),
             S('HUMANISM', 'Spirit of Humanism', fx('iGlobalGreatPeopleRateModifier', 15),
               'Teach the arts of free people', 'ADVISOR_CULTURE',
               "Renaissance humanists such as Petrarch, Erasmus and Pico della Mirandola wanted to revive the learning "
               "of Greece and Rome and to train people for a full, active life. Their studia humanitatis, grammar, "
               "rhetoric, history, poetry and moral philosophy, became the course of study of schools across Europe. "
               "Patrons in Florence and elsewhere paid painters, sculptors and scholars, and an extraordinary number "
               "of them, from Leonardo to Michelangelo, emerged within a few generations.",
               'Choose it for more great people of every kind while it lasts.',
               'laurel wreath and open book',
               'An open book with blank pages framed by a green laurel wreath tied with a red ribbon. Parchment, '
               'laurel green and red on a warm ochre background, no text on the pages.'),
             S('REASON', 'Spirit of Reason', fx('GlobalCommerceModifiers', 5, 1),
               'Trust observation and experiment', 'ADVISOR_SCIENCE',
               "In 1543 Copernicus put the Sun at the centre of the planets and Vesalius corrected the anatomy of "
               "Galen from his own dissections. Galileo turned a telescope on the sky, Kepler found the laws of "
               "planetary motion, and in 1687 Newton showed that one law of gravity governs a falling stone and the "
               "Moon. Learned societies such as the Royal Society of London, founded in 1660, published their results "
               "for anyone to test. Observation and experiment became the accepted road to knowledge.",
               'A sound choice for any civilization racing ahead in research.',
               'telescope and orbits',
               'A brass refracting telescope on a small tripod pointing up at a diagram of thin golden elliptical '
               'orbits around a bright Sun. Brass, midnight blue and gold, no text.'),
         ]),
    dict(code='INDUSTRIAL', name='Industrial', gate='TECH_INDUSTRIAL_LIFESTYLE',
         text="Smoke stands over %s2_city now on windless days. Machines built of interchangeable parts turn out "
              "muskets, clocks and ploughs faster than any workshop could, and the parts of one fit another. Elected "
              "members argue in parliament about the vote and the price of bread. Armies have grown to a size no king "
              "of old could feed. Children work in the mills, and reformers are counting them. Nothing about this age "
              "is small. Which spirit shall drive us through it and the next?",
         art=('Smoke and steam',
              'An industrial town under a smoky orange sky: rows of brick chimneys, a steam locomotive crossing a '
              'stone viaduct, and in the foreground a crowd of workers and children at a mill gate while a reformer '
              'in a top hat takes notes. Soot black, brick red and furnace orange, no text.'),
         spirits=[
             S('STEAM', 'Spirit of Steam', fx('GlobalYieldModifiers', 10, 1),
               'Fire the boilers', 'ADVISOR_ECONOMY',
               "Thomas Newcomen's engine of 1712 pumped water from mines; James Watt's separate condenser, patented in "
               "1769, made steam power efficient enough to drive factories. Within a century steam engines turned the "
               "spindles of cotton mills, hauled trains between cities and drove ships across oceans against the "
               "wind. A factory no longer had to stand beside a river, and one engine did the work of hundreds of "
               "horses. Coal, iron and steam together made the Industrial Revolution.",
               'The builder\'s choice of the industrial age, as every city produces more.',
               'flywheel and steam plume',
               'A black iron beam-engine flywheel with spokes, a piston rod and a white plume of steam rising behind '
               'it. Iron black, brass highlights and white steam on a grey-orange sky, no text.'),
             S('REFORM', 'Spirit of Reform', fx('iGlobalHealth', 2),
               'Clean the water and the streets', 'ADVISOR_GROWTH',
               "The industrial cities grew faster than anyone could house or drain them, and cholera and typhoid "
               "followed. Reformers answered with evidence: Edwin Chadwick's report of 1842 tied disease to filth and "
               "bad drains, and in 1854 John Snow traced a cholera outbreak in London to a single water pump on Broad "
               "Street. Sewers, clean water, factory acts that limited children's hours and boards of public health "
               "followed, and life in the cities began to lengthen.",
               'Choose it when sickness and pollution hold your growing cities back.',
               'street pump and clean water',
               'A cast-iron street water pump with its handle removed lying beside it, and a stream of clear blue '
               'water from a new brick sewer outlet. Dark green iron, clear blue water, red brick, no text.'),
             S('CAPITAL', 'Spirit of Capital', fx('GlobalCommerceModifiers', 10, 0),
               'Open the exchange and the banks', 'ADVISOR_ECONOMY',
               "The industrial age ran on capital. Early mills grew from their owners' profits, but joint-stock companies sold shares to thousands of investors, "
               "banks lent to railways and mills, and the stock exchanges of Amsterdam, London and New York put a "
               "daily price on the future. Adam Smith had argued in 1776 that self-interest in free markets could "
               "serve the common good; Karl Marx answered with Das Kapital in 1867. Both agreed that capital, money "
               "put to work to make more money, was the engine of the age.",
               'Pick it to fill your treasury for buildings, units and upkeep.',
               'coins and share certificate',
               'A neat stack of gold coins in front of an ornate engraved share certificate with a wax seal and '
               'a decorative border. Gold, cream paper and green engraving, no numbers, no text.'),
         ]),
    dict(code='ATOMIC', name='Atomic', gate='TECH_ATOMIC_LIFESTYLE',
         text="Every evening the same voice reaches every home in %s2_city: the radio has made one nation of a hundred "
              "towns. Infections that killed in a week are cured with a course of pills. Food keeps cold for days, "
              "trams and buses carry workers across the city, every child must go to school, and women vote. In the "
              "laboratories, physicists have learned that the atom can be split, and what that might mean keeps "
              "statesmen awake. Which spirit shall see us through this age and the next?",
         art=('The voice in every home',
              'A family in a 1930s living room gathered around a tall wooden radio set, a tram passing in the street '
              'outside the window, and on the horizon the glowing windows of a laboratory at night. Warm lamp yellow, '
              'walnut brown and blue night, no text.'),
         spirits=[
             S('MOBILIZATION', 'Spirit of Mobilization', fx('iGlobalHurryModifier', -20),
               'Put the whole nation to work', 'ADVISOR_MILITARY',
               "In the world wars whole economies were turned to a single purpose. In the Second World War car "
               "factories built tanks and bombers, and the Willow Run plant in Michigan came to turn out about one "
               "B-24 bomber an hour. Rationing, conscription and war bonds reached every household, and women took "
               "over millions of factory jobs. Never before had states directed so much of their people's labour so "
               "fast. The same methods later built highways, dams and space programmes in peacetime.",
               'Take it if you often buy or rush buildings and units, since every hurry costs less.',
               'gear and assembly line',
               'A large steel gear wheel framing a short assembly line of identical olive-green vehicles moving '
               'under a hoist, with a riveted metal background. Olive drab, steel grey and signal red, no text.'),
             S('WELFARE_STATE', 'Spirit of the Welfare State', fx('iGlobalHappiness', 2),
               'Protect every citizen from cradle to grave', 'ADVISOR_GROWTH',
               "Germany introduced state health and pension insurance for workers in the 1880s, under Bismarck. In "
               "1942 the Beveridge Report in Britain promised to fight the five giants of want, disease, ignorance, "
               "squalor and idleness, and after the war many countries built national health services, pensions, "
               "unemployment insurance and public housing. The phrase from cradle to grave summed it up: security "
               "from birth to old age, paid for together. It changed what citizens expected of their state.",
               'Choose it when unhappiness caps the size of your largest cities.',
               'sheltering hands',
               'Two open cupped hands sheltering a small simple house with a family of three outlined in its doorway. '
               'Soft blue and warm white on a pale background, gentle and clear, no text.'),
             S('BIG_SCIENCE', 'Spirit of Big Science', fx('GlobalCommerceModifiers', 10, 1),
               'Fund the great laboratories', 'ADVISOR_SCIENCE',
               "Big science is research done by thousands rather than a few: the particle accelerators of Berkeley "
               "and CERN, the national laboratories, the radio telescopes and the space programmes. The physicist "
               "Alvin Weinberg made the phrase popular in 1961. Governments paid for such projects on a scale never "
               "seen before, and they returned nuclear power, satellites, computers and much of modern medicine, "
               "along with the weapons that made the age anxious.",
               'The scientist\'s choice of the atomic age, as every city researches faster.',
               'particle accelerator ring',
               'A circular particle accelerator ring seen from above, glowing with a thin blue beam, with a stylised '
               'atom at its centre. Electric blue and white on dark steel, no text.'),
         ]),
    dict(code='INFORMATION', name='Information', gate='TECH_INFORMATION_LIFESTYLE',
         text="The machines of %s2_city have begun to talk to each other. A letter that once took a week arrives in "
              "a second; a library's worth of books fits in a pocket. Robots weld car bodies on the assembly lines, "
              "crews live for months on stations circling the Earth, and aircraft are built of carbon fibre instead "
              "of aluminium. The question is no longer how to make things but what to do with what we know. Which "
              "spirit shall guide us through this age and the next?",
         art=('The connected city',
              'A city at night seen from a hillside, its windows glowing, threads of light running between the '
              'towers like a network, and a bright space station crossing the starry sky above. Deep blue, cyan and '
              'white, no text.'),
         spirits=[
             S('NETWORKS', 'Spirit of Networks', fx('GlobalCommerceModifiers', 10, 1),
               'Connect every desk and every home', 'ADVISOR_SCIENCE',
               "In 1969 the first message travelled between two computers on the ARPANET, a research network paid for "
               "by the United States government. Over the following decades networks joined into one internet, and "
               "in 1989 Tim Berners-Lee at CERN proposed the World Wide Web. By the early twenty-first century "
               "billions of people could reach most of humanity's published knowledge from a pocket. Researchers on "
               "different continents now share data the same day.",
               'Pick it to speed your research through the information age.',
               'glowing node network',
               'A web of glowing cyan nodes joined by thin lines, forming a loose globe shape against a dark '
               'background. Cyan, white and deep navy, crisp and luminous, no text.'),
             S('GLOBALIZATION', 'Spirit of Globalization', fx('iGlobalTradeRoutes', 1),
               'Open the markets of the world', 'ADVISOR_ECONOMY',
               "After the Second World War standard shipping containers, cheap air freight and falling tariffs under "
               "the GATT and later the World Trade Organization tied the economies of the world together. Factories "
               "spread across borders, and a single product might cross a dozen of them before it was finished. "
               "Goods, travel, news and money moved faster and more cheaply than ever before. Globalization helped "
               "lift hundreds of millions of people out of poverty, and was argued over just as fiercely.",
               'Take it if your cities trade widely, since every city opens one more route.',
               'containers around a globe',
               'A blue and green globe with a ring of small stacked shipping containers in red, blue and yellow '
               'circling it like a belt. Bright primary colours on a pale sky background, no text or logos.'),
             S('ECOLOGY', 'Spirit of Ecology', fx('iGlobalHealth', 2),
               'Care for the air, the water and the land', 'ADVISOR_GROWTH',
               "Rachel Carson's Silent Spring of 1962 showed how pesticides moved through the food chain into birds "
               "and people. Pictures of the whole Earth from space, the first Earth Day in 1970 and laws to clean the "
               "air and water followed. Lead was taken out of petrol, the ozone layer was protected by the Montreal "
               "Protocol of 1987, and rivers once declared dead held fish again. Ecology, the study of how living "
               "things depend on one another, became a political idea.",
               'Choose it when pollution and crowding make your cities sick.',
               'leaf over the Earth',
               'A single fresh green leaf curving over a small blue Earth, a drop of clear water on its tip. Leaf '
               'green, ocean blue and white, simple and calm, no text.'),
         ]),
    dict(code='NANOTECH', name='Nanotech', gate='TECH_NANOTECH_LIFESTYLE',
         text="In %s2_city they now build things a molecule at a time. Graphene cables lighter than rope hold up the "
              "bridges; new hearts and kidneys are grown from a patient's own cells; a paralysed woman moves a robot "
              "arm by thinking about it. Whole quarters float on the sea, and machines go into fire and flood where "
              "rescuers once died. Scarcity, the oldest fact of human life, is beginning to look like a choice. Which "
              "spirit shall guide us through this age and the next?",
         art=('A molecule at a time',
              'A gleaming harbour city partly floating on the sea, joined by a slender black graphene suspension '
              'bridge; in the foreground a lab bench where a robot arm holds a small grown organ in a clear vessel. '
              'Silver, sea green and soft white light, no text.'),
         spirits=[
             S('ABUNDANCE', 'Spirit of Abundance', fx('GlobalYieldModifiers', 10, 0),
               'Make plenty the rule', 'ADVISOR_GROWTH',
               "For most of history famine was never far away. Then fertiliser made from the air by the Haber-Bosch "
               "process, from 1913, and the high-yield wheat and rice of the Green Revolution in the 1960s let "
               "farmers feed billions more people. Norman Borlaug, whose wheat helped India and Pakistan nearly double "
               "their harvests within a few years, received the Nobel Peace Prize in 1970. The dream of a "
               "post-scarcity society, where food and goods are as common as air, grew from these harvests.",
               'Take it to grow your cities larger and faster.',
               'overflowing wheat sheaf',
               'A thick golden sheaf of wheat tied with a band, ears spilling over a woven basket brimming with '
               'fruit and grain. Rich gold and harvest orange on a soft green background, no text.'),
             S('LONGEVITY', 'Spirit of Longevity', fx('iGlobalHealth', 3),
               'Conquer the diseases of age', 'ADVISOR_GROWTH',
               "In 1900 a newborn anywhere in the world could expect, on average, to live about thirty-two years; by "
               "2020 the figure was above seventy. Clean water, vaccines, antibiotics and better food did most of it. "
               "Research then turned to the diseases of old age itself, heart disease, cancer and dementia, and to "
               "the biology of ageing, from the telomeres at the ends of chromosomes to drugs that lengthen the lives "
               "of mice and worms. A long and healthy life for everyone is one of the oldest hopes there is.",
               'Choose it when your largest cities struggle with health.',
               'hourglass with a sprout',
               'An hourglass whose lower bulb holds green soil with a young sprout growing out of it, sand still '
               'falling from above. Glass, warm sand and fresh green on a teal background, no text.'),
             S('AUTOMATION', 'Spirit of Automation', fx('GlobalYieldModifiers', 10, 1),
               'Let the machines do the work', 'ADVISOR_ECONOMY',
               "The Jacquard loom of 1804 wove patterns from punched cards; Henry Ford's moving assembly line of 1913 "
               "cut the time to build a car chassis from about twelve hours to about an hour and a half. In 1961 the "
               "first industrial robot, Unimate, began lifting hot metal at a General Motors plant. Each wave of "
               "automation made goods cheaper and more plentiful and changed what work people did, and each set off "
               "the same argument about who should benefit.",
               'The builder\'s choice of the nanotech age, as every city produces more.',
               'robotic arm',
               'A sleek white articulated robotic arm with a gripper placing a small glowing component, on a clean '
               'grey workshop background. White, steel grey and a touch of orange, no text or logos.'),
         ]),
    dict(code='TRANSHUMAN', name='Transhuman', gate='TECH_TRANSHUMAN_LIFESTYLE',
         text="The citizens of %s2_city no longer agree on where a person ends. Many carry machines in their bodies "
              "and minds that read, remember and translate for them; some have rewritten their own genes. Robots keep "
              "the houses, freighters bring ore from the Moon, and the first children have been born in orbit. Old "
              "words like human, citizen and home are being argued over again. Which spirit shall we carry into every "
              "age that follows, for as long as our people last?",
         art=('Where a person ends',
              'A woman at a tall window looking at the Moon, a faint pattern of light under the skin of her temple, '
              'while small freighters trace lines between the Moon and a bright orbital ring around the Earth. Silver, '
              'pearl and deep violet, no text.'),
         spirits=[
             S('MIND', 'Spirit of the Mind', fx('GlobalCommerceModifiers', 10, 1),
               'Extend the mind with the machine', 'ADVISOR_SCIENCE',
               "Writing, printing and computers each widened what a human mind could hold. In 1998 the philosophers "
               "Andy Clark and David Chalmers argued that a notebook or a device we rely on can be part of the mind "
               "itself. Brain-computer interfaces have since let paralysed people move cursors and robot arms by "
               "thought. The transhumanists of the late twentieth century went further and imagined minds enhanced, "
               "networked or one day copied into machines. Whether that is possible is still argued.",
               'Choose it for faster research in every city.',
               'brain with circuit tracery',
               'A human brain in profile drawn in soft violet, its folds traced with fine gold circuit lines that '
               'run out into a glowing node. Violet, gold and dark navy, no text.'),
             S('BODY', 'Spirit of the Body', fx('iGlobalHappiness', 2),
               'Remake the body in health and strength', 'ADVISOR_GROWTH',
               "People have long repaired the body: a wooden toe in ancient Egypt, an iron hand in the sixteenth "
               "century, pacemakers from 1958 and cochlear implants that let deaf people hear. Later came joint "
               "replacements, transplanted organs and gene therapy. Transhumanists such as Julian Huxley, who used the "
               "word in 1957, hoped people would go further and improve on what nature had given them. A body that "
               "does not fail early, and that its owner can shape, became an aim of the age.",
               'Take it for contented cities that can grow without unrest.',
               'hand with a metal joint',
               'An open human hand raised in greeting, one finger joint subtly made of polished silver metal blending '
               'into the skin, with a soft halo behind it. Warm skin tones, silver and soft gold, no text.'),
             S('FRONTIER', 'Spirit of the Frontier', fx('iGlobalMaintenanceModifier', -15),
               'Look outward to the new worlds', 'ADVISOR_ECONOMY',
               "Every age has had a frontier where people went to begin again: the Polynesian voyagers across the "
               "Pacific, the Norse in Iceland and Greenland, the settlers of the steppe and the prairie. In 1975 "
               "Gerard O'Neill and a NASA summer study at Ames described whole towns in rotating habitats in space, "
               "and he argued that the frontier could be reopened above the Earth. Settlements far from the capital "
               "learn to run their own affairs, and to run them cheaply.",
               'Pick it if you run many cities, on Earth or in space, and their upkeep weighs on you.',
               'space habitat against the stars',
               'A rotating wheel-shaped space habitat with green land visible through its windows, set against black '
               'space with stars and the curve of a planet below. Silver, green and black, no text.'),
         ]),
    dict(code='STELLAR', name='Stellar', gate='TECH_GALACTIC_LIFESTYLE',
         text="From %s2_city the night sky is no longer empty. Lights move across it: mirrors, farms and factories "
              "in orbit, and ships driven by pulses of nuclear fire towards the outer planets. Crops grow under domes "
              "on other worlds, and engineers speak calmly of structures the size of continents. Earth is one home "
              "among many in the realm of the Sun. What a people values at this scale will outlast every one of them. "
              "Which spirit shall we carry for all the ages to come?",
         art=('The realm of the Sun',
              'The Earth seen from high orbit with a necklace of mirrors and green farm wheels, a ship riding a '
              'bright pulse of light toward a distant Jupiter, and the Sun ringed by tiny glinting collectors. Black '
              'space, solar gold and Earth blue, no text.'),
         spirits=[
             S('SWARM', 'Spirit of the Swarm', fx('GlobalYieldModifiers', 10, 1),
               'Gather the light of the Sun', 'ADVISOR_ECONOMY',
               "In 1960 the physicist Freeman Dyson suggested that an advanced civilization might surround its star "
               "with collectors to catch most of its light, and that astronomers could look for such civilizations by "
               "their infrared glow. Dyson himself meant a swarm of separate orbiting collectors, not a solid shell, "
               "which could not hold together. The Sun pours out about four hundred trillion trillion watts; "
               "humanity at the start of the twenty-first century used about fourteen trillion.",
               'The builder\'s choice of the Stellar era.',
               'Sun ringed by collectors',
               'A bright golden Sun circled by many tiny dark hexagonal collectors on overlapping orbits, glinting '
               'where they catch the light. Solar gold and orange on black, no text.'),
             S('GARDEN', 'Spirit of the Garden', fx('GlobalYieldModifiers', 10, 0),
               'Make every world a garden', 'ADVISOR_GROWTH',
               "Gardens are among the oldest human works of art: the walled pairidaeza of the Persian kings gave "
               "several languages the word paradise. Gardeners later carried the idea toward space. The Soviet BIOS-3 "
               "experiment of the 1970s and Biosphere 2 in Arizona in the 1990s tried to grow the food and air of "
               "their crews in sealed buildings, and astronauts on the International Space Station have grown and "
               "eaten lettuce since 2015. Turning barren worlds green became the gardener's last ambition.",
               'Take it to feed ever larger cities on every world.',
               'green dome on a red world',
               'A transparent dome full of green trees and terraces standing on red rocky ground under a dark sky '
               'with a small distant Sun. Leaf green, rust red and black, no text.'),
             S('LONG_VIEW', 'Spirit of the Long View', fx('iGlobalGreatPeopleRateModifier', 20),
               'Think in millennia', 'ADVISOR_CULTURE',
               "Some people have planned beyond their own lifetimes on purpose. The great shrine at Ise in Japan has "
               "been rebuilt every twenty years, with one long break in the age of civil wars, for some thirteen centuries, so that each "
               "generation learns the craft from the one before. The Long Now Foundation, founded in 1996, writes "
               "years with five digits and is building a clock meant to run for ten thousand years, and the seed "
               "vault on Svalbard keeps crops against disasters that may never come.",
               'Choose it for a steady stream of great people.',
               'slow clock dial',
               'A large bronze clock dial with a single hand and a ring of tiny star and Sun symbols instead of '
               'numbers, set into dark rock. Bronze, stone grey and starlight white, no numerals or text.'),
         ]),
]

GATES = [e['gate'] for e in ERAS]

# AI nudge (review R6-B, AA-3). AI_eventValue (CvPlayerAI.cpp 20615) values every choice of an era the same (a granted
# iCost -1 building = 300 x hammer-cost percent, 20716-20731) plus rand(iAIValue) (20669), then x(100 + rand 20)/100
# (21151). 5000 against 1 makes an AI take the choice that is useful to any AI about 72 percent of the time at Normal
# speed (two nudged: about 46 percent each, the third 6 percent; simulated). Humans never see iAIValue.
AI_VALUE = {'GUILDS': 5000, 'BIG_SCIENCE': 5000, 'WELFARE_STATE': 5000}


# ------------------------------------------------------------------------------------------------- names and keys
def t_trig(era):
    return 'EVENTTRIGGER_HZ_AGE_%s' % era['code']


def e_choice(era, i):
    return 'EVENT_HZ_AGE_%s_%d' % (era['code'], i)


def b_type(sp):
    return 'BUILDING_HZ_SPIRIT_%s' % sp['key']


def k_body(ttype):
    return 'TXT_KEY_EVENT_TRIGGER_' + ttype[len('EVENTTRIGGER_'):]


def k_desc(etype):
    return 'TXT_KEY_' + etype


def art_event(era):
    return 'hz_age_%s' % era['code'].lower()


def art_icon(sp):
    return b_type(sp)[len('BUILDING_'):].lower()


def trigger_obsolete(i):
    return GATES[i + 1] if i + 1 < len(GATES) else None


def building_obsolete(i):
    return GATES[i + 2] if i + 2 < len(GATES) else None


def strategy_text(i, sp):
    """The spirit's own advice plus one fixed sentence on how spirits come and go (review R6-B, AA-1/2/4): an obsolete
    spirit is removed from its city (CvTeam::changeObsoleteBuildingCount -> changeHasBuilding false, CvTeam.cpp
    4689-4716), an era crossed within one turn brings none, and the No Events option (CvPlayer::doEvents 22617) none."""
    era = ERAS[i]
    if i + 2 < len(ERAS):
        life = 'Chosen on entering the %s era, it is gone when the %s era begins' % (era['name'], ERAS[i + 2]['name'])
    else:
        life = 'Chosen on entering the %s era, it never fades' % era['name']
    return '%s %s; an era crossed within a single turn brings no spirit, and the No Events game option brings none ' \
           'at all.' % (sp['strategy'], life)


def choice_text(sp):
    return '%s: %s.' % (sp['flavour'], phrase(sp['fx']))


# ------------------------------------------------------------------------------------------------- XML
def emit_trigger(i, era):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % t_trig(era))
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_body(t_trig(era)))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_event(era))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>-1</iWeight>')
    a('\t\t\t<BuildingsRequired>')
    a('\t\t\t\t<Building>BUILDING_PALACE</Building>')
    a('\t\t\t</BuildingsRequired>')
    a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    a('\t\t\t<Events>')
    for k in (1, 2, 3):
        a('\t\t\t\t<Event>%s</Event>' % e_choice(era, k))
    a('\t\t\t</Events>')
    a('\t\t\t<OrPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % era['gate'])
    a('\t\t\t</OrPreReqs>')
    ob = trigger_obsolete(i)
    if ob:
        a('\t\t\t<ObsoleteTechs>')
        a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % ob)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bRecurring>0</bRecurring>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_choice(era, k, sp):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % e_choice(era, k))
    a('\t\t\t<Description>%s</Description>' % k_desc(e_choice(era, k)))
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<Building>%s</Building>' % b_type(sp))
    a('\t\t\t<iBuildingChange>1</iBuildingChange>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % AI_VALUE.get(sp['key'], 1))
    a('\t\t</EventInfo>')
    return L


def emit_building(i, sp):
    """Written like the round-5 crowns (HZ/staging/SB, emit_building crown=True): iCost -1, no PrereqTech, no instance
    limits, bNukeImmune, bNeverCapture and no iConquestProb (CvPlayer::acquireCity 2534 drops it on any change of owner,
    so nobody can ever hold a second copy of a spirit), no MovieDefineTag."""
    L = []
    a = L.append
    t = b_type(sp)
    e = sp['fx']
    a('\t\t<BuildingInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<MapCategoryTypes>')
    for c in ALL_MAPS:
        a('\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % c)
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t)
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a('\t\t\t<Advisor>%s</Advisor>' % sp['advisor'])
    a('\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t)
    ob = building_obsolete(i)
    if ob:
        a('\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % ob)
    a('\t\t\t<bNukeImmune>1</bNukeImmune>')
    a('\t\t\t<iCost>-1</iCost>')
    if e['tag'] in ('GlobalCommerceModifiers', 'GlobalYieldModifiers'):
        leaf = 'iCommerce' if e['tag'] == 'GlobalCommerceModifiers' else 'iYield'
        a('\t\t\t<%s>' % e['tag'])
        for j in range(e['index'] + 1):
            a('\t\t\t\t<%s>%d</%s>' % (leaf, e['value'] if j == e['index'] else 0, leaf))
        a('\t\t\t</%s>' % e['tag'])
    else:
        a('\t\t\t<%s>%d</%s>' % (e['tag'], e['value'], e['tag']))
    a('\t\t\t<iAsset>4</iAsset>')
    a('\t\t\t<bNeverCapture>1</bNeverCapture>')
    a('\t\t</BuildingInfo>')
    return L


def texts():
    """(key, english, kind) for every text this batch defines."""
    out = []
    for era in ERAS:
        out.append((k_body(t_trig(era)), era['text'], 'body'))
        for k, sp in enumerate(era['spirits'], 1):
            out.append((k_desc(e_choice(era, k)), choice_text(sp), 'button'))
    for era in ERAS:
        for sp in era['spirits']:
            t = b_type(sp)
            out.append(('TXT_KEY_' + t, sp['name'], 'name'))
            out.append(('TXT_KEY_%s_PEDIA' % t, sp['pedia'], 'pedia'))
            out.append(('TXT_KEY_%s_STRATEGY' % t, strategy_text(ERAS.index(era), sp), 'strategy'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/AA/_work/gen_aa.py.'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch AA (round 6 Atlas): Spirit of the Age. One trigger per era, Ancient to '
            'Stellar: iWeight -1, not recurring, OrPreReqs = the era\'s gateway tech, ObsoleteTechs = the next era\'s '
            'gateway tech, fires once in the capital (BUILDING_PALACE). Pure XML, no Python hooks. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch AA (round 6 Atlas): the three free choices of each era; each grants one '
           'spirit building in the capital. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    bld = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch AA (round 6 Atlas): the 30 spirits of the age. No city can build them '
           '(iCost -1); each is granted only by its era event. One empire-wide effect each; bNeverCapture (lost with '
           'the city, never captured); obsolete at the gateway tech two eras later (Transhuman and Stellar never). '
           '%s -->' % gen,
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for i, era in enumerate(ERAS):
        for blk in (trig, evs, bld):
            blk.append('\t\t<!-- %s era (%s) -->' % (era['name'], era['gate']))
        trig.extend(emit_trigger(i, era))
        for k, sp in enumerate(era['spirits'], 1):
            evs.extend(emit_choice(era, k, sp))
            bld.extend(emit_building(i, sp))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    bld += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    mh = os.path.join(OUT, 'Modules', 'Horizons')
    write(os.path.join(mh, 'Horizons_AA_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(mh, 'Horizons_AA_CIV4EventInfos.xml'), evs)
    write(os.path.join(mh, 'Horizons_AA_CIV4BuildingInfos.xml'), bld)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AA_CIV4GameText.xml'), txt)
    art = ['id\tkind\tsubject\tbrief']
    for era in ERAS:
        art.append('%s\tevent\t%s\t%s Used by %s. File: Art/Event_Images/Horizons/%s.dds (256x256).' % (
            art_event(era), era['art'][0], era['art'][1], t_trig(era), art_event(era)))
    for era in ERAS:
        for sp in era['spirits']:
            art.append('%s\ticon\t%s\t%s Button of %s (%s), 64x64.' % (
                art_icon(sp), sp['icon'][0], sp['icon'][1], b_type(sp), sp['name']))
    write(os.path.join(OUT, 'art_AA.tsv'), art)


# ------------------------------------------------------------------------------------------------- self-check
PLACEHOLDER = re.compile(r'%s\d+_[a-z_]+')


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-,.]*", PLACEHOLDER.sub('X', s)))


def check():
    P = []
    seen = set()
    for k, eng, kind in texts():
        if k in seen:
            P.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            P.append('%s: non-ASCII' % k)
        for chx in '<>&"[]':
            if chx in eng:
                P.append('%s: forbidden character %r' % (k, chx))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ({'%s2_city'} if kind == 'body' else set()):
            P.append('%s: placeholder(s) not allowed: %s' % (k, sorted(ph)))
        if '%' in PLACEHOLDER.sub('', eng):
            P.append('%s: bare percent sign' % k)
        if '  ' in eng or eng != eng.strip():
            P.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind == 'body' and not (60 <= n <= 90):
            P.append('%s: chronicle has %d words (want 60-90)' % (k, n))
        if kind == 'pedia' and not (60 <= n <= 100):
            P.append('%s: pedia has %d words (want 60-100)' % (k, n))
        if kind == 'strategy' and (re.search(r'\d', eng) or eng.count('. ') != 1 or not eng.endswith('.')
                                   or 'No Events' not in eng):
            P.append('%s: strategy must be the advice plus the fixed lifetime sentence, no numbers' % k)
        if kind == 'button' and (n > 20 or not eng.endswith('.')):
            P.append('%s: choice line has %d words or no full stop' % (k, n))
    names = set()
    for i, era in enumerate(ERAS):
        if len(era['spirits']) != 3:
            P.append('%s: %d spirits' % (era['code'], len(era['spirits'])))
        if '%s2_city' not in era['text']:
            P.append('%s: chronicle does not name the capital' % era['code'])
        kinds = [(sp['fx']['tag'], sp['fx']['index']) for sp in era['spirits']]
        if len(set(kinds)) != 3:
            P.append('%s: two spirits share an effect' % era['code'])
        for sp in era['spirits']:
            if not sp['name'].startswith('Spirit of '):
                P.append('%s: name' % sp['name'])
            if sp['name'].lower() in names:
                P.append('duplicate name %s' % sp['name'])
            names.add(sp['name'].lower())
            if words(sp['icon'][1]) < 20 or 'no text' not in sp['icon'][1].lower() and 'no numerals or text' not in sp['icon'][1].lower():
                P.append('%s: icon brief too short or does not say no text' % sp['key'])
        if words(era['art'][1]) < 30 or 'no text' not in era['art'][1].lower() and 'no readable text' not in era['art'][1].lower():
            P.append('%s: event brief too short or does not say no text' % era['code'])
    # an effect type may recur only in eras that are never active together (era N's spirit lives through era N+1)
    for i in range(len(ERAS) - 1):
        a = set((sp['fx']['tag'], sp['fx']['index']) for sp in ERAS[i]['spirits'])
        b = set((sp['fx']['tag'], sp['fx']['index']) for sp in ERAS[i + 1]['spirits'])
        if a & b:
            P.append('note: %s and %s share effect type(s) %s (they can stack while both live)' % (
                ERAS[i]['code'], ERAS[i + 1]['code'], sorted(a & b)))
    return P


def table():
    rows = ['| Era (gateway) | Spirit | Effect, empire-wide | Obsolete at |', '|---|---|---|---|']
    for i, era in enumerate(ERAS):
        for sp in era['spirits']:
            ob = building_obsolete(i)
            rows.append('| %s (%s) | %s | %s | %s |' % (era['name'], era['gate'][len('TECH_'):], sp['name'],
                                                         short(sp['fx']), ob[len('TECH_'):] if ob else 'never'))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    print('eras %d; triggers %d; events %d; buildings %d; text keys %d; art rows %d' % (
        len(ERAS), len(ERAS), 3 * len(ERAS), 3 * len(ERAS), len(texts()), 4 * len(ERAS)))
    for kind in ('body', 'pedia', 'button'):
        w = [words(e) for k, e, kk in texts() if kk == kind]
        print('  %-6s words: min %d max %d mean %.0f' % (kind, min(w), max(w), sum(w) / float(len(w))))
    if '--table' in sys.argv:
        print(table())
    hard = [p for p in probs if not p.startswith('note:')]
    for p in probs:
        print('  - ' + p)
    if hard:
        print('SELF-CHECK PROBLEMS: %d' % len(hard))
        sys.exit(1)
    print('self-check OK')
