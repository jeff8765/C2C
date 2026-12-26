# -*- coding: utf-8 -*-
"""gen_sb.py - single source of truth for Horizons batch SB (round 5 "Epics": Sagas II, the wide world).

Three sagas, The Silk Road (SILK), The Map (MAP) and Healing (HEAL). Each saga is one opening trigger and six chapters;
every chapter is a quest (bQuest) in the quest log and a "done" trigger (iWeight -1) whose three choices clear the quest
and open the next one (AdditionalEvents at 100). The last chapter's three choices all lead, through one 100-percent
follow-up, to the saga's crown (an event-only building). Up to three relics (event-only buildings) per saga.

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_SB_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_SB_CIV4EventInfos.xml
    Modules/Horizons/Horizons_SB_CIV4BuildingInfos.xml
    XML/GameText/Modules/Horizons/Horizons_SB_CIV4GameText.xml
    art_requests_SB.tsv
Engine rules: HZ/content/ROUND5_GUIDE.md ("How the engine runs quests"); checked independently by verify_sb.py.
Run:  python gen_sb.py [--table]
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
SAGAS = []


def ch(desc, **fx):
    """One choice.  Effects: building (relic grant, city chapters only), unit (FreeUnit type, one unit), golden (golden
    age), happy / health (permanent, city), happyturns (city), culture (city), spec=[(SPECIALIST, n)] (free specialists,
    city), ucp=[(UNITCOMBAT, PROMOTION)], bhappy=[(BUILDING, n)] / bhealth=[(BUILDING, n)] (player-wide extra happiness /
    health per building, empire chapters only), bcomm=[(BUILDING, COMMERCE, n)] (player event: every current city)."""
    d = dict(fx)
    d['desc'] = desc
    return d


def chapter(title, techs, goal, quest_goal, popup, art, choices, relic=None, news=None):
    return dict(title=title, techs=techs, goal=goal, quest_goal=quest_goal, news=news, popup=popup, art=art,
                choices=choices, relic=relic)


def city(buildings, pop, angry=0, unhealthy=0, religions=0):
    """City goal (bPickCity): one city with an active building of the list, population, happy / health surplus,
    religions in that city."""
    return dict(kind='city', buildings=buildings, num=1, pop=pop, angry=angry, unhealthy=unhealthy, religions=religions)


def empire(buildings, num, religions=0):
    """Empire goal (no city recorded): the empire owns num copies of the listed buildings in all, and religions."""
    return dict(kind='empire', buildings=buildings, num=num, pop=0, angry=0, unhealthy=0, religions=religions)


def building(btype, name, pedia, strategy, art, cats=None, advisor='ADVISOR_ECONOMY', asset=5, **fx):
    """Event-only building (iCost -1). Effects (tag: value): trade, gtrade, trademod, foreigntrade, happy, health,
    ghealth, ghappy, gpmod (global GP rate), workerspeed, commerce [g,r,c], commod [g,r,c], yields [f,p,c],
    props [(PROPERTY, n)], gp (UNIT, points), freespec [(SPECIALIST, n)], domainxp [(DOMAIN, n)]."""
    d = dict(fx)
    d.update(type=btype, name=name, pedia=pedia, strategy=strategy, art=art, cats=cats or ['MAPCATEGORY_EARTH'],
             advisor=advisor, asset=asset)
    return d


def saga(code, name, start_tech, start_popup, start_art, fail, chapters, crown, crown_event, crown_local, finale_cats):
    SAGAS.append(dict(code=code, name=name, start_tech=start_tech, start_popup=start_popup, start_art=start_art,
                      fail=fail, chapters=chapters, crown=crown, crown_event=crown_event, crown_local=crown_local,
                      finale_cats=finale_cats))


# Building lists used by the goals.  Every list holds the whole forward replacement chain of its members (verify_sb.py
# recomputes the closure from the live XML), because a replaced building is no longer ACTIVE and BuildingsRequired only
# counts active buildings.
MARKETS = ['BUILDING_MARKET', 'BUILDING_BAZAAR', 'BUILDING_EMPORIUM', 'BUILDING_SUPERMARKET', 'BUILDING_MALL',
           'BUILDING_HYPERMARKET']
PORTS = ['BUILDING_PORT', 'BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT', 'BUILDING_OCEAN_ADMINISTRATION']
RIVER_PORTS = ['BUILDING_RIVER_AUTHORITY', 'BUILDING_STEAMBOAT_PORT', 'BUILDING_FERRY_TERMINAL',
               'BUILDING_RIVER_ADMINISTRATION']
SOL_TRADE = ['BUILDING_FB8_GEOSYNC_EXCHANGE', 'BUILDING_FB6_ORBITAL_CHARTERED_EXCHANGE', 'BUILDING_FB9_FREIGHT_CUSTOMS_HOUSE',
             'BUILDING_STARPORT', 'BUILDING_ORBITAL_LOGISTICS_EXCHANGE', 'BUILDING_ASTEROID_CERES_TRADING_POST',
             'BUILDING_MARTIAN_TRADING_POST', 'BUILDING_VENUS_TRADING_POST', 'BUILDING_FB5_JOVIAN_VOLATILES_EXCHANGE']
CARTOGRAPHERS = ['BUILDING_CARTOGRAPHERS_SHOP', 'BUILDING_MODERN_CARTOGRAPHER']
SOL_SURVEY = ['BUILDING_FB9_OUTER_SYSTEM_INSTITUTE', 'BUILDING_FB4_BELT_SURVEY_DUST', 'BUILDING_VENUS_SURFACE_PROBE',
              'BUILDING_FB8_CLIMATE_TELEMETRY', 'BUILDING_FB8_SURVEY_RELAY_CLUSTER', 'BUILDING_DEEP_SKY_SURVEY_NEXUS']
HEALERS = ['BUILDING_HEALERS_HUT', 'BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE', 'BUILDING_MEDICAL_CLINIC',
           'BUILDING_HEALTHCARE_MEGACOMPLEX']
DOCTORS = ['BUILDING_DOCTORS_OFFICE', 'BUILDING_SURGEONS_OFFICE', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HOSPITAL',
           'BUILDING_HEALTHCARE_MEGACOMPLEX']
SOL_CLINICS = ['BUILDING_FB11_FREEFALL_PHYSIOLOGY_CLINIC', 'BUILDING_FB12_FREEFALL_NEUROLOGY_CLINIC',
               'BUILDING_FB6_HABITAT_IMMUNITY_BAY', 'BUILDING_FB6_MICROGRAVITY_PHARMACOPOEIA',
               'BUILDING_FB8_MICROGRAVITY_CLINIC', 'BUILDING_FB12_LOW_G_PHYSIOLOGY_INSTITUTE',
               'BUILDING_FB12_SOMATIC_ADAPTATION_CLINIC', 'BUILDING_CISLUNAR_MEDICAL_LAB',
               'BUILDING_XENOPHYSIOLOGY_INSTITUTE', 'BUILDING_HEALTHCARE_MEGACOMPLEX']
SPACE_CATS = ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
              'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC', 'MAPCATEGORY_SOLAR_SYSTEM']

# ====================================================================================== THE SILK ROAD
ENVOYS_TALLY = building(
    'BUILDING_HZ_ENVOYS_TALLY', "The Envoy's Tally",
    pedia='When Zhang Qian set out from the Han capital in about 138 BC, he carried the tally of an imperial envoy, a '
          'staff of office hung with tufts of yak hair. The Xiongnu held him for ten years, gave him a wife and watched '
          'him closely, yet according to the historian Sima Qian he never let the tally go. When he finally came home, '
          'with only one companion of the hundred who had left with him, the alliance he had been sent to make had '
          'failed. His knowledge had not. His account of Ferghana, Bactria and the lands beyond led the Han to send '
          'envoys and caravans west year after year, and later ages remembered him as the man who opened the Silk Road.',
    strategy='An extra trade route, richer trade with foreign cities, culture and a steady flow of Great Statesman points. '
             'Keep it where foreign caravans arrive.',
    art=("The Envoy's Tally",
         'A tall bamboo staff of office, topped with three tiers of black yak-hair tufts and a red silk cord, standing '
         'upright against a pale desert sky with a mud-brick watchtower far behind.',
         'Building icon: the staff and its tufts must read at 64 px; black, red and sand; no text.'),
    trade=1, foreigntrade=25, commerce=[0, 0, 3], gp=('UNIT_GREAT_STATESMAN', 2))

RIHLA = building(
    'BUILDING_HZ_RIHLA', 'The Rihla',
    pedia='Ibn Battuta was a young legal scholar from Tangier when he set out for Mecca in 1325. He kept going for almost '
          'thirty years, through Egypt and Syria, East Africa, Anatolia, the steppes of the Golden Horde, India, the '
          'Maldives and, by his own account, China, and later crossed the Sahara to Mali. In Delhi he served the sultan as '
          'a judge for years, and in the Maldives he was a judge again. At the command of the sultan of Morocco he '
          'dictated his memories to the scholar Ibn Juzayy, who finished the book in Fez in 1355. Its title promises a '
          'gift to those who contemplate the wonders of cities and the marvels of travelling, and it keeps that promise '
          'still.',
    strategy='Culture, happiness, tourism, an extra trade route and Great Merchant points for the city that keeps it. '
             'Travellers come to hear it read and stay to spend.',
    art=('The Rihla',
         'An open hand-written book with a richly decorated border, lying on a red cushion beside a traveller\'s staff '
         'and a brass lantern; behind it the silhouette of a minaret against a warm evening sky.',
         'Building icon: book, lantern and staff must read at 64 px; red, gold and evening blue; no readable script, '
         'no text.'),
    trade=1, happy=2, commerce=[0, 0, 6], props=[('PROPERTY_TOURISM', 6)], gp=('UNIT_MERCHANT', 2))

IDEAL_X = building(
    'BUILDING_HZ_IDEAL_X', 'The Ideal X',
    pedia='The Ideal X was a tanker built during the Second World War and bought by the trucking businessman Malcom '
          'McLean. On 26 April 1956 she left Newark for Houston with fifty-eight containers, each the size of a truck '
          'trailer body, carried on a deck built over her tanks. Loading her cost a small fraction of what it cost to '
          'load loose cargo by hand. McLean\'s engineer Keith Tantlinger designed the corner fittings and locks that let '
          'boxes be stacked and lifted safely, and the company later released the patents so that every port could use '
          'one standard. Within a generation the standard box had remade the docks of the world, and the largest ships '
          'now carry the equivalent of more than twenty thousand twenty-foot containers.',
    strategy='Two extra trade routes, much richer trade, production and Great Merchant points for the port that '
             'raises it.',
    art=('The Ideal X',
         'A small 1950s tanker seen from the side on a calm blue harbour, a row of identical grey metal boxes on a raised '
         'deck over her hull, and a dock crane lifting one more box aboard.',
         'Building icon: the ship and her boxes must read at 64 px; steel grey, rust red and harbour blue; no letters or '
         'logos, no text.'),
    trade=2, trademod=50, yields=[0, 6], commerce=[10], gp=('UNIT_MERCHANT', 3), asset=6)

CARAVANSERAI = building(
    'BUILDING_HZ_CARAVANSERAI_OF_SOL', 'The Caravanserai of Sol',
    pedia='A caravanserai was a walled inn on the old trade roads: a square courtyard open to the sky, stables and '
          'storerooms below, rooms for travellers above, and a single great gate that was shut at night. They stood about '
          'a day\'s journey apart from Anatolia to Central Asia, and some still stand. The Caravanserai of Sol keeps the plan and '
          'changes the scale. Its courtyard is a docking ring, its storerooms are pressurised holds for water ice, '
          'deuterium and freefall alloys, and its rooms house the agents of merchant houses from Mercury to the Kuiper '
          'Belt. Its gate is never shut. Every price in the Sun\'s worlds is quoted here first, and every caravan from '
          'every world stops here, as the old ones did, for a night and a bargain.',
    strategy='The crown of the Silk Road saga: more trade routes in every city of your empire, far richer trade with '
             'foreign partners, a great deal of gold and culture, a little happiness everywhere and many Great Merchant '
             'points. It can never be captured: if its city falls, the crown is lost.',
    art=('The Caravanserai of Sol',
         'A square fortress-like caravanserai with arched walls and one great arched gate, floating in orbit above a '
         'blue planet; its open courtyard glows gold and small cargo ships queue at the gate.',
         'Building icon: the square courtyard and gate must read at 64 px; black space, warm gold and blue; no text.'),
    gtrade=2, trade=3, foreigntrade=50, commerce=[60, 0, 30], commod=[25], ghappy=1, gp=('UNIT_MERCHANT', 4), asset=10)

saga(
    'SILK', 'The Silk Road', 'TECH_SERICULTURE',
    start_popup='Your weavers have learned the secret of the silkworm: boil the cocoon, find the end of its single '
                'thread and reel off a filament hundreds of metres long. The cloth it makes is light, lustrous and very '
                'precious. Long before anyone named a road, precious things already crossed half a continent from hand to '
                'hand: lapis lazuli from the mountains of Badakhshan reached the royal tombs of Ur and the workshops of '
                'Egypt, and jade, probably from the rivers of Khotan, reached the court of the Shang kings. A road is '
                'waiting to be travelled.',
    start_art=('hz_sb_silk_start', 'Silk and lapis',
               'A sunlit Bronze Age workshop courtyard: a woman reels a fine glossy thread from boiling silk cocoons in a '
               'bronze basin, while on a cloth beside her lie deep blue lapis lazuli stones and pale green jade carvings, '
               'goods that came from far away. Through the open gate a line of pack donkeys sets off toward distant blue '
               'mountains.',
               'Warm golden light; silk sheen, lapis blue and jade green; no text.'),
    fail='The city that carried the saga of the Silk Road has been lost to us, and the saga ends there.',
    chapters=[
        chapter(
            'The Envoy to the West', ['TECH_DIPLOMACY', 'TECH_HORSE_BREEDING'],
            city(MARKETS + ['BUILDING_SILK_ROAD'], 8),
            quest_goal='Know Diplomacy and Horse Breeding, and have a city of at least 8 citizens with a Market, Bazaar '
                       'or Emporium (a later Supermarket, Mall or Hypermarket, or the Silk Road wonder, also counts).',
            popup='In about 138 BC the Han emperor Wu sent an officer named Zhang Qian west to seek allies against the '
                  'Xiongnu. He was captured and held for ten years, escaped, crossed to Ferghana and Bactria, was captured '
                  'again on the way home, and came back thirteen years after he set out, with one companion out of a '
                  'hundred. Through it all he kept the tally that marked him as the emperor\'s envoy. His reports of fine '
                  'horses, walled cities and busy markets beyond the mountains are the talk of the market of %s2_city.',
            art=('hz_sb_silk_envoy', 'The envoy returns',
                 'A weathered Han dynasty envoy in a travel-stained robe walks through a great city gate holding upright a '
                 'tall bamboo staff of office hung with tufts of yak hair, followed by a single companion leading a horse. '
                 'Courtiers in Han robes come out to meet him, and beyond them stretches a busy market street.',
                 'Dramatic dusk light, earthy reds and blacks of Han lacquer; dignified; no text.'),
            relic=ENVOYS_TALLY,
            choices=[
                ch('Keep the envoy\'s tally in the city, as a sign that our word is kept.', building=ENVOYS_TALLY['type']),
                ch('Send him west again, with gifts for every court on the road.', unit='UNIT_GREAT_STATESMAN'),
                ch('Plant the vines and the alfalfa that the envoys brought home.', health=2),
            ]),
        chapter(
            'The Sogdian Caravans', ['TECH_GUILDS'], empire(MARKETS, 3, religions=3),
            quest_goal='Know Guilds, have at least 3 religions present in your empire, and own at least 3 Markets, '
                       'Bazaars or Emporiums in all (later Supermarkets, Malls and Hypermarkets also count).',
            popup='From Samarkand and Bukhara, Sogdian merchant families sent sons and agents along the whole road, as far '
                  'as the cities of China. A bag of their letters, lost near Dunhuang early in the fourth century and '
                  'found in a ruined watchtower in 1907, is full of prices, debts and news, and of one wife\'s furious '
                  'letter to the husband who had left her stranded. They carried faiths as well as silk: Buddhist, '
                  'Manichaean, Christian and Zoroastrian teachings all travelled with their caravans. Now that kind of '
                  'trade has reached your markets.',
            art=('hz_sb_silk_sogdians', 'The Sogdian caravan',
                 'A camel caravan of Sogdian merchants in long belted coats and tall felt hats crosses golden dunes toward '
                 'a walled oasis city, bales of silk tied on the camels. In the foreground stands a ruined watchtower of '
                 'rammed earth, and a leather mailbag of folded letters lies on its sill.',
                 'Wide desert at low sun with long shadows; ochre and turquoise; no text.'),
            choices=[
                ch('Welcome their merchant houses into our cities.', unit='UNIT_MERCHANT'),
                ch('Open every market to foreign goods and foreign gods.', bhappy=[(b, 1) for b in MARKETS]),
                ch('Hold a great fair for the caravans.', golden=True),
            ]),
        chapter(
            'The Great Travellers', ['TECH_HUMANISM'],
            city(['BUILDING_HOSTEL', 'BUILDING_HOTEL', 'BUILDING_MARCO_POLOS_EMBASSY'], 14, angry=-3),
            quest_goal='Know Humanism, and have a city of at least 14 citizens, at least 3 more happy than unhappy, with '
                       'a Hostel or a Hotel (Marco Polo\'s Embassy also counts).',
            popup='Two travellers made the road famous in books. Marco Polo of Venice said he spent seventeen years in the '
                  'service of Kublai Khan; his account, dictated in a Genoese prison to a writer of romances, made Europe '
                  'dream of the East, and Columbus annotated his own copy. Ibn Battuta of Tangier set out in 1325 on '
                  'pilgrimage to Mecca and came home twenty-four years later, having served as a judge in Delhi and the '
                  'Maldives and, he said, reached China. His Rihla was written down in Fez in 1355. The hostels of %s2_city now '
                  'fill with travellers and their tales.',
            art=('hz_sb_silk_travellers', 'The travellers\' inn',
                 'The arcaded courtyard of a medieval caravanserai at night, lit by lanterns: travellers from many lands sit '
                 'around a fire, a young Moroccan scholar in white robes writing in a book, a Venetian merchant in a red '
                 'cap telling a story with his hands, and camels resting under the arches.',
                 'Lantern-lit amber against a deep blue night sky; storytelling mood; no text.'),
            relic=RIHLA,
            choices=[
                ch('Copy the Rihla for the city, and read it aloud to travellers.', building=RIHLA['type']),
                ch('Make the guild of guides and interpreters an honoured house.',
                   spec=[('SPECIALIST_GREAT_MERCHANT', 1)]),
                ch('Hold a night of tales, with every traveller as our guest.', happyturns=12, happy=1),
            ]),
        chapter(
            'The Treasure Fleets', ['TECH_NAVIGATION'],
            empire(PORTS + RIVER_PORTS + ['BUILDING_ZHENG_HES_VOYAGE'], 2),
            quest_goal='Know Navigation, and own at least 2 Ports, Commercial Ports, International Ports or Ocean '
                       'Administrations in all; river realms may count River Authorities, Steamboat Ports, Ferry '
                       'Terminals and River Administrations, and Zheng He\'s Voyage also counts.',
            popup='Between 1405 and 1433 the Ming court sent the admiral Zheng He on seven voyages into the Western Ocean, '
                  'with fleets of hundreds of ships and tens of thousands of sailors and soldiers. The great treasure '
                  'ships were built on the Yangtze at Nanjing. They called at Champa, Java, Calicut and Hormuz, and reached '
                  'Mogadishu and Malindi; envoys of many states came back with them, and a giraffe from Malindi was '
                  'welcomed at court as a qilin. Then the voyages ended. Your own harbours now look out to sea.',
            art=('hz_sb_silk_fleets', 'The treasure fleet',
                 'A vast Ming treasure fleet under full red-brown junk sails crosses a turquoise tropical sea, the huge '
                 'flagship in front with painted eyes on its bow. On its deck a giraffe stands calmly among sailors, its '
                 'head above the rail, and a palm-fringed African coast lies in the distance.',
                 'Bright tropical light, red sails, turquoise sea; grand and a little wondrous; no text.'),
            choices=[
                ch('Give the fleets an admiral worthy of them.', unit='UNIT_GREAT_ADMIRAL'),
                ch('Teach every captain to steer by the star charts of the Western Ocean.',
                   ucp=[('UNITCOMBAT_WOODEN_SHIPS', 'PROMOTION_NAVIGATION1')]),
                ch('Welcome the envoys of every port with a season of feasts.', golden=True),
            ]),
        chapter(
            'The Container Ship', ['TECH_LOGISTICS'],
            city(['BUILDING_INTERNATIONAL_PORT', 'BUILDING_OCEAN_ADMINISTRATION', 'BUILDING_FERRY_TERMINAL',
                  'BUILDING_RIVER_ADMINISTRATION', 'BUILDING_COMMERCIAL_AIRPORT'], 20),
            quest_goal='Know Logistics, and have a city of at least 20 citizens with an International Port or Ocean '
                       'Administration; inland, a Ferry Terminal, River Administration or Commercial Airport also '
                       'counts.',
            popup='On 26 April 1956 an old tanker called the Ideal X sailed from Newark to Houston with fifty-eight '
                  'truck-sized metal boxes on her deck. The trucking businessman Malcom McLean had worked out that it '
                  'was far cheaper to lift a sealed box from a truck onto a ship than to unload it crate by crate. '
                  'Standard containers, stacked by crane in hours instead of days, within a generation carried most of the world\'s '
                  'manufactured goods, and the old dockside trades vanished with them. The docks of %s2_city have learned '
                  'the new way.',
            art=('hz_sb_silk_container', 'The first container ship',
                 'A 1950s harbour: a converted tanker with dozens of identical metal truck-trailer boxes on a deck built '
                 'over her tanks, while a big dockside crane swings one more box aboard. Dockworkers in caps watch from '
                 'the quay and a line of trucks waits behind them.',
                 'Mid-century industrial palette of steel grey, rust red and harbour blue; no letters or logos on the '
                 'boxes, no text.'),
            relic=IDEAL_X,
            choices=[
                ch('Raise a monument to the Ideal X on the quay.', building=IDEAL_X['type']),
                ch('Share the box design freely with every port, as McLean did.', unit='UNIT_MERCHANT'),
                ch('Retrain the dockers to run the cranes.', happy=2),
            ]),
        chapter(
            'The Road Between Worlds', ['TECH_PLANETARY_TRADE'], city(SOL_TRADE, 25),
            quest_goal='Know Planetary Trade, and have a city of at least 25 citizens with a Geosynchronous Trade '
                       'Exchange, Orbital Chartered Exchange, Orbital Freight Customs House, Starport or Orbital Logistics '
                       'Exchange, or with the Asteroid Ceres, Martian or Venus Trading Post or the Jovian Volatiles '
                       'Exchange.',
            news='The %s1_civ_adjective merchants of %s2_city have completed the saga of the Silk Road: the Caravanserai '
                 'of Sol opens its gates to every world.',
            popup='Two thousand years after Zhang Qian walked west, the road runs between worlds. Ice from the shadowed '
                  'craters of the Moon, deuterium from the giant planets, alloys and glass fibre made in free fall and '
                  'polymers from the dunes of Titan pass from hand to hand as silk and lapis once did, and the merchants '
                  'who move them meet in %s2_city. As in every caravanserai of the old road, there is a courtyard for '
                  'every traveller and a price for everything. The last stage of the road is open.',
            art=('hz_sb_silk_sol', 'The road between worlds',
                 'A giant orbital trading station built like an old caravanserai, a square courtyard of docking bays open '
                 'to space, with cargo ships from many worlds queuing at its single great gate. A crescent Earth hangs '
                 'behind it, and tiny shuttles carry containers and gleaming blocks of ice.',
                 'Deep space black, warm gold station lights, a sense of bustle and scale; no text.'),
            choices=[
                ch('Open the gates of the caravanserai to every ship of the Sun\'s worlds.', golden=True),
                ch('Give the great merchant houses of every world a seat in the caravanserai.',
                   spec=[('SPECIALIST_GREAT_MERCHANT', 2)]),
                ch('Hold a fair in the courtyard, as the old caravans did.', happyturns=20, happy=2),
            ]),
    ],
    crown=CARAVANSERAI,
    crown_event='The crown of the Silk Road saga: the Caravanserai of Sol.',
    crown_local='The Caravanserai of Sol has opened its courtyards in %s2_city.',
    finale_cats=SPACE_CATS)

# ====================================================================================== THE MAP
WELL_OF_SYENE = building(
    'BUILDING_HZ_WELL_OF_SYENE', 'The Well of Syene',
    pedia='Syene, the modern Aswan, lies almost on the Tropic of Cancer, and ancient writers told of a well there into '
          'which the midsummer sun shone straight down at noon, lighting the water at the bottom. Eratosthenes of Cyrene, '
          'head of the library at Alexandria in the third century BC, used that fact for one of the most elegant '
          'measurements in history. At the same hour in Alexandria a vertical rod cast a shadow showing that the sun stood '
          'about one fiftieth of a circle from the zenith, so the Earth\'s circumference had to be fifty times the '
          'distance from Alexandria to Syene. His answer, 250,000 stadia, was close to the truth. Eratosthenes also coined '
          'the word geography and drew a map of the known world on a grid of parallels and meridians.',
    strategy='Research, education and Great Scientist points for the city that holds it. Keep it beside your library.',
    art=('The Well of Syene',
         'A deep round stone well seen from slightly above, the noon sun shining straight down onto bright water at the '
         'bottom, with an upright measuring rod beside the rim that casts no shadow.',
         'Building icon: the well and the shaft of sunlight must read at 64 px; sandstone, gold and deep blue; no text.'),
    advisor='ADVISOR_SCIENCE',
    commerce=[0, 3], commod=[0, 10], props=[('PROPERTY_EDUCATION', 5)], gp=('UNIT_SCIENTIST', 2))

MERCATORS_ATLAS = building(
    'BUILDING_HZ_MERCATORS_ATLAS', "Mercator's Atlas",
    pedia='Gerardus Mercator, born in Flanders in 1512, was the most famous map-maker of his age. His world map of 1569 '
          'introduced the projection that still bears his name, on which every straight line is a course of constant '
          'compass bearing, so that navigators could plot a voyage with a ruler. Near the end of his life he began a great '
          'collection of maps and called it an Atlas, explaining that he named it after Atlas, a legendary king of '
          'Mauretania, philosopher and astronomer, who was said to have made the first celestial globe. Mercator died in '
          '1594, and his son Rumold published the completed Atlas the following year. Ever since, a book of maps has been '
          'called an atlas.',
    strategy='Ships built here start with extra experience, and the city gains research, culture, education and Great '
             'Scientist points.',
    art=("Mercator's Atlas",
         'A thick leather-bound atlas lying open on a wooden desk, showing a world map drawn on a grid of straight lines, '
         'with a pair of brass dividers resting across the page.',
         'Building icon: open book, map grid and dividers must read at 64 px; leather brown, parchment and brass; no '
         'readable writing, no text.'),
    advisor='ADVISOR_SCIENCE',
    domainxp=[('DOMAIN_SEA', 3)], commerce=[0, 4, 3], props=[('PROPERTY_EDUCATION', 8)], gp=('UNIT_SCIENTIST', 2))

GREAT_THEODOLITE = building(
    'BUILDING_HZ_GREAT_THEODOLITE', 'The Great Theodolite',
    pedia='The Great Theodolite was made in London for the survey of India. It weighed about half a ton, its horizontal '
          'circle was three feet across, and a dozen men were needed to carry it from hilltop to hilltop. With it William '
          'Lambton began the Great Trigonometrical Survey in 1802, a chain of triangles measured with extraordinary care '
          'that eventually ran from the southern tip of India to the Himalaya. When the instrument was badly damaged in '
          '1808, Lambton is said to have repaired it himself. The survey helped to fix the shape of the Earth, '
          'and its later instruments measured the heights of the Himalayan peaks.',
    strategy='Much research and production for the city that keeps it, and Great Engineer points. Keep it in a city '
             'that builds wonders.',
    art=('The Great Theodolite',
         'A huge brass surveying theodolite with a large engraved horizontal circle and a long telescope, mounted on a '
         'stone pillar on a hilltop, with distant blue hills behind.',
         'Building icon: the brass instrument must read at 64 px; brass gold, stone grey and sky blue; no text.'),
    advisor='ADVISOR_SCIENCE',
    commerce=[0, 8], yields=[0, 6], gp=('UNIT_GREAT_ENGINEER', 2))

GREAT_ATLAS = building(
    'BUILDING_HZ_GREAT_ATLAS_OF_SOL', 'The Great Atlas of Sol',
    pedia='Map-makers have always built on one another. The Babylonian scribe copied an older tablet; al-Idrisi kept only '
          'what witnesses agreed on; Mercator spent the last decades of his life on his Atlas. The Great Atlas of Sol is '
          'the last and largest of that line: a single map of every surface in the Sun\'s family, from the cratered plains '
          'of Mercury to the nitrogen glaciers of Pluto, built from radar, laser altimetry and the footsteps of surveyors, '
          'and updated whenever a crater is mined or a dome is raised. Pilots consult it before every landing, children '
          'on Mars learn their geography from it, and the oldest page in it, kept behind glass at the entrance, is a copy '
          'of a small clay tablet from Babylon.',
    strategy='The crown of the saga of the Map: a great deal of research and education, faster Great People everywhere in '
             'your empire, a little happiness in every city and many Great Scientist points. It can never be captured: if '
             'its city falls, the crown is lost.',
    art=('The Great Atlas of Sol',
         'A glowing book of light lying open in space, with small globes of planets and moons rising from its pages like '
         'a model of the Solar System, the Sun shining at its spine.',
         'Building icon: the open book and its planets must read at 64 px; deep blue, gold and white; no text.'),
    advisor='ADVISOR_SCIENCE',
    commerce=[0, 60, 20], commod=[0, 25], props=[('PROPERTY_EDUCATION', 50)], gpmod=15, ghappy=1,
    gp=('UNIT_SCIENTIST', 4), asset=10)

saga(
    'MAP', 'The Map', 'TECH_EXPLORATION',
    start_popup='On a clay tablet no bigger than a hand, a Babylonian scribe drew the world as his people knew it: '
                'Babylon on the Euphrates near the centre, other cities and canals around it, and the whole enclosed by a '
                'ring of salt water called the Bitter River. Beyond the ring rise distant regions like the points of a '
                'star, where, the text says, a bird cannot finish its flight and the sun is never seen. Your own scouts '
                'have begun to scratch the paths they know into the dust. Every people begins its map at home.',
    start_art=('hz_sb_map_start', 'The Babylonian map of the world',
               'A small sun-baked clay tablet held in a scribe\'s hand, showing a circle crossed by a river, a ring of '
               'water around it and pointed triangles radiating outward like a star, with rows of wedge-shaped marks '
               'around it. Behind, mud-brick walls and the Euphrates at dusk.',
               'Warm clay ochre and dusk blue; the tablet must be clear; no readable script, no text.'),
    fail='The city that carried the saga of the Map has been lost to us, and the saga ends there.',
    chapters=[
        chapter(
            'The Measure of the Earth', ['TECH_GEOMETRY', 'TECH_CALENDAR'],
            city(['BUILDING_SUNDIAL', 'BUILDING_TOWNCLOCK', 'BUILDING_LIBRARY'], 8),
            quest_goal='Know Geometry and Calendar, and have a city of at least 8 citizens with a Sundial (or a later '
                       'Townclock) or a Library.',
            popup='Eratosthenes of Cyrene, keeper of the great library at Alexandria, knew that at noon on midsummer day '
                  'the sun stood straight overhead at Syene, far up the Nile, where, ancient writers said, it lit the water '
                  'at the bottom of a deep well, while at Alexandria an upright rod still cast a short shadow. The shadow\'s angle was about a fiftieth of a full circle, so the Earth\'s '
                  'circumference must be fifty times the distance between the two cities: about 250,000 stadia, '
                  'remarkably close to the truth, though no one now knows exactly how long his stadion was. The scholars '
                  'of %s2_city have repeated his measurement.',
            art=('hz_sb_map_eratosthenes', 'Measuring the Earth',
                 'Noon in a sunny Alexandrian courtyard with Greek columns: an old scholar in a draped cloak kneels beside '
                 'a tall upright rod and measures its short shadow on a marked stone bowl, while a young assistant holds a '
                 'scroll. Far in the background, sunlight falls straight down into a deep stone well.',
                 'Bright Mediterranean light, crisp shadows, white and gold; no letters, no text.'),
            relic=WELL_OF_SYENE,
            choices=[
                ch('Dig a well like the well of Syene, with a measuring rod beside it.',
                   building=WELL_OF_SYENE['type']),
                ch('Ask our scholars to draw the whole known world on a grid.', unit='UNIT_SCIENTIST'),
                ch('Celebrate midsummer noon, when the shadows vanish.', happyturns=10, happy=1),
            ]),
        chapter(
            'The Book of Roger', ['TECH_CARTOGRAPHY'], empire(CARTOGRAPHERS, 2),
            quest_goal='Know Cartography, and own at least 2 Cartographer\'s Shops in all (Modern Cartographers also '
                       'count).',
            popup='In about 1138 King Roger II of Sicily invited the geographer Muhammad al-Idrisi to his court at Palermo, '
                  'where Latin, Greek and Arabic scholars worked side by side. For some fifteen years they questioned '
                  'merchants, pilgrims and sailors, and kept only what the witnesses agreed on. In 1154 al-Idrisi finished '
                  'the Book of Roger: seventy sectional maps of the known world with a description of every region, and a '
                  'great disc of silver engraved with the whole map. The silver was lost in a revolt a few years later; '
                  'the book survives. Your cartographers have taken up the work.',
            art=('hz_sb_map_idrisi', 'The Book of Roger',
                 'In a Norman-Arab palace hall at Palermo with pointed arches and gilded mosaics, a geographer in a turban '
                 'and a crowned king examine a huge silver disc engraved with a map of the world, while scholars and a '
                 'weathered sailor stand by with charts and notes.',
                 'Gold mosaic glow and silver sheen; harmony of cultures; no readable writing, no text.'),
            choices=[
                ch('Bring the geographer to our court.', unit='UNIT_SCIENTIST'),
                ch('Question every sailor who comes to port, and correct the charts.',
                   bcomm=[(b, 'COMMERCE_RESEARCH', 2) for b in CARTOGRAPHERS]),
                ch('Engrave the world on a great disc of silver for the palace.', golden=True),
            ]),
        chapter(
            "Mercator's Atlas", ['TECH_NAVIGATION', 'TECH_PRINTING_PRESS'], city(CARTOGRAPHERS, 14, religions=2),
            quest_goal='Know Navigation and Printing Press, and have a city of at least 14 citizens with at least 2 '
                       'religions and a Cartographer\'s Shop (or a later Modern Cartographer).',
            popup='Gerardus Mercator was jailed for months in 1544 on suspicion of heresy and later settled in tolerant '
                  'Duisburg, where in 1569 he printed a world map on eighteen sheets. On it a straight line was a course of '
                  'constant compass bearing, so a navigator could steer by a ruler laid from port to port, at the price of '
                  'lands near the poles swelling into giants. Late in life he began a collection of maps that he named an '
                  'Atlas, after a legendary king of Mauretania said to have made the first globe of the heavens. The '
                  'printers of %s2_city, a city of more than one faith, want to publish one of their own.',
            art=('hz_sb_map_mercator', 'Mercator\'s map',
                 'A sixteenth-century printing workshop: a bearded cartographer in a black cap inspects a freshly printed '
                 'large world map hanging up to dry, its grid of straight lines and its swollen polar lands clearly '
                 'visible, with a globe and a copper engraving plate on the table.',
                 'Warm workshop light, sepia, black ink and copper; no readable letters, no text.'),
            relic=MERCATORS_ATLAS,
            choices=[
                ch('Print the Atlas, and keep the first copy in the city.', building=MERCATORS_ATLAS['type']),
                ch('Invite the mathematician to stay and teach.', spec=[('SPECIALIST_GREAT_SCIENTIST', 1)]),
                ch('Hang the great wall map in the town hall for every citizen to see.', culture=400, happyturns=5),
            ]),
        chapter(
            'The Great Arc', ['TECH_STATISTICS'],
            city(['BUILDING_SURVEYORS_OFFICE', 'BUILDING_CONSTRUCTION_FIRM'], 16),
            quest_goal='Know Statistics, and have a city of at least 16 citizens with a Surveyor\'s Office (or a later '
                       'Construction Firm).',
            popup='In 1802 William Lambton began to measure a meridian arc down the length of India with a theodolite that '
                  'weighed about half a ton and took a dozen men to carry. George Everest carried the Great Arc north to '
                  'the Himalaya, and in 1852 the survey\'s chief computer, Radhanath Sikdar, worked out from its '
                  'observations that Peak XV was the highest mountain yet measured. Surveyors known as pundits, among them '
                  'Nain Singh Rawat, mapped Tibet by counting their paces on rosaries of a hundred beads. The surveyors of '
                  '%s2_city carry the work on.',
            art=('hz_sb_map_arc', 'The Great Arc',
                 'A hilltop in southern India: Indian and British surveyors in nineteenth-century dress gather round an '
                 'enormous brass theodolite on a stone platform, a dozen bearers resting beside its carrying poles, while '
                 'far away the snowy Himalaya rise on the horizon.',
                 'Clear morning light, brass gleam, green hills and white peaks; respectful; no flags, no text.'),
            relic=GREAT_THEODOLITE,
            choices=[
                ch('Keep the great theodolite in the city as the survey\'s treasure.',
                   building=GREAT_THEODOLITE['type']),
                ch('Honour the computers who did the arithmetic, and hire more of them.',
                   spec=[('SPECIALIST_SCIENTIST', 3)]),
                ch('Call the highest peak by the names its own people give it.', happyturns=10, happy=1),
            ]),
        chapter(
            'The Whole Earth From Orbit', ['TECH_SATELLITES'],
            empire(['BUILDING_MODERN_CARTOGRAPHER', 'BUILDING_CLIMATE_SATELLITE', 'BUILDING_COMMUNICATIONS_SATELLITE'], 2),
            quest_goal='Know Satellites, and own at least 2 Modern Cartographers, Climate Satellites or Communications '
                       'Satellites in all.',
            popup='In 1972 the satellite later named Landsat 1 began photographing the land surface of the Earth in strips '
                  '185 kilometres wide, over and over, so that maps could show not only where things were but how they '
                  'changed. In 1978 the first satellite of the Global Positioning System was launched, and by 1995 a full '
                  'constellation of two dozen could tell a receiver anywhere on Earth where it stood. Your map-makers no '
                  'longer need to climb the hills to see the land.',
            art=('hz_sb_map_orbit', 'The whole Earth from orbit',
                 'A satellite with gold foil and solar panels passes over the curve of the Earth, while below it a long '
                 'strip of land is laid onto a map as a band of false-colour images; faint rings of a navigation '
                 'satellite constellation circle the planet.',
                 'Space black, Earth blues and greens, false-colour reds; no logos, no text.'),
            choices=[
                ch('Train a new generation of map-makers to read the images.', unit='UNIT_SCIENTIST'),
                ch('Open the satellite archive to every farmer and planner.',
                   bcomm=[('BUILDING_MODERN_CARTOGRAPHER', 'COMMERCE_RESEARCH', 4)]),
                ch('Celebrate the first picture of the whole land from space.', golden=True),
            ]),
        chapter(
            'Every World Mapped', ['TECH_KUIPER_BELT_EXPLORATION'], city(SOL_SURVEY, 25),
            quest_goal='Know Kuiper Belt Exploration, and have a city of at least 25 citizens with an Outer System Survey '
                       'Institute, Belt Survey Dust Constellation, Venus Surface Probe, Terrestrial Climate Telemetry '
                       'Array, Deep Survey Relay Cluster or Deep Sky Survey Nexus.',
            news='The %s1_civ_adjective geographers of %s2_city have completed the saga of the Map: the Great Atlas of '
                 'Sol charts every world of the Sun.',
            popup='The radar of the Magellan orbiter mapped nearly all of Venus through its clouds between 1990 and 1994, '
                  'and laser altimeters charted the heights of Mars and the Moon better than much of Earth\'s own ocean '
                  'floor. Now your surveyors have finished the work the Babylonian scribe began. Every world of the Sun\'s '
                  'family is charted, from the scorched plains of Mercury to the nitrogen glaciers beyond Neptune, and '
                  '%s2_city has gathered the maps into one atlas.',
            art=('hz_sb_map_sol', 'Every world mapped',
                 'A great domed map hall of the future: a floating atlas of light shows the planets and moons of the Solar '
                 'System with their surfaces mapped in colour, among them red Mars, cloudy Venus, icy moons and a '
                 'heart-shaped plain on Pluto. On a pedestal under glass lies a tiny clay tablet.',
                 'Cool blues and warm amber, a sense of wonder; no text.'),
            choices=[
                ch('Open the atlas to every school and every ship.', golden=True),
                ch('Give the atlas a college of geographers of its own.', spec=[('SPECIALIST_GREAT_SCIENTIST', 2)]),
                ch('Show the whole map at once, in a hall as large as a hill.', happyturns=20, happy=2),
            ]),
    ],
    crown=GREAT_ATLAS,
    crown_event='The crown of the saga of the Map: the Great Atlas of Sol.',
    crown_local='The Great Atlas of Sol now lies open in %s2_city.',
    finale_cats=['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM'])

# ====================================================================================== HEALING
HOUSE_OF_LIFE = building(
    'BUILDING_HZ_HOUSE_OF_LIFE', 'The House of Life',
    pedia='Ancient Egyptian temples kept a House of Life, the Per Ankh, a workshop and school where scribes copied the '
          'sacred and learned books on which the temple depended: rituals, astronomy, the reading of dreams and medicine. '
          'Physicians, among them the priests of the lion goddess Sekhmet, drew on its learning, and some of the '
          'medical papyri that survive are thought to come from such collections. The Edwin Smith papyrus describes '
          'forty-eight injuries, from head wounds to a dislocated jaw and crushed vertebrae, each examined, diagnosed and '
          'judged treatable or not; the Ebers papyrus lists hundreds of remedies and charms. Later peoples admired the '
          'skill of Egyptian physicians, and Homer called Egypt a land where every man is a physician.',
    strategy='Health, a little research and culture, less disease and Great Doctor points for the city that founds it.',
    art=('The House of Life',
         'An Egyptian temple doorway of pale sandstone with a rolled papyrus scroll and a bowl of herbs on the threshold, '
         'and an ankh sign carved above the lintel.',
         'Building icon: doorway, scroll and ankh must read at 64 px; sandstone gold, papyrus cream and deep blue; no '
         'readable hieroglyphs, no text.'),
    advisor='ADVISOR_GROWTH', asset=4,
    health=2, commerce=[0, 2, 2], props=[('PROPERTY_DISEASE', -10), ('PROPERTY_EDUCATION', 3)], gp=('UNIT_DOCTOR', 2))

CANON = building(
    'BUILDING_HZ_CANON_OF_MEDICINE', 'The Canon of Medicine',
    pedia='Abu Ali al-Husayn ibn Abd Allah ibn Sina, known in Latin as Avicenna, was born near Bukhara in 980 and became '
          'physician to princes across Iran. His Canon of Medicine, finished in about 1025, gathered Greek, Persian, '
          'Indian and Arabic medicine into five great books: general principles, simple medicines, diseases of each part '
          'of the body, conditions that affect the whole body, and compound drugs. It insisted that a new drug be tested '
          'as a pure substance, on a simple disease and in more than one case before it was trusted. Gerard of Cremona '
          'translated it into Latin in the twelfth century, and it remained a set text in some European universities '
          'until the seventeenth.',
    strategy='Much health, research, education, less disease and many Great Doctor points for the city whose university '
             'keeps it.',
    art=('The Canon of Medicine',
         'A large illuminated manuscript book bound in tooled leather with a geometric star pattern, lying beside a glass '
         'flask and a bundle of dried herbs on a carved wooden stand.',
         'Building icon: the book and flask must read at 64 px; turquoise, gold and leather brown; no readable writing, '
         'no text.'),
    advisor='ADVISOR_GROWTH',
    health=5, commerce=[0, 5], props=[('PROPERTY_DISEASE', -20), ('PROPERTY_EDUCATION', 10)],
    gp=('UNIT_DOCTOR', 3))

VACCINIA = building(
    'BUILDING_HZ_TEMPLE_OF_VACCINIA', 'The Temple of Vaccinia',
    pedia='Long before Edward Jenner, people in China, India, Africa and the Ottoman lands protected their children '
          'against smallpox by variolation, giving them a mild case from the scabs or pus of a patient. In 1721 Lady Mary '
          'Wortley Montagu, who had seen it done in Constantinople, had her daughter inoculated in London, and in Boston, '
          'during that year\'s epidemic, the minister Cotton Mather urged inoculation, which Onesimus, an enslaved man '
          'from West Africa, had described to him years before. In 1796 Jenner, a country doctor at Berkeley in '
          'Gloucestershire, tested the old country belief that cowpox protected against smallpox. Vaccination, named from '
          'the Latin for cow, was far safer than variolation. In his garden stood a small rustic hut, designed by his '
          'friend the Reverend Robert Ferryman, which Jenner called the Temple of Vaccinia; there he vaccinated the poor '
          'for nothing. Smallpox was declared eradicated in 1980.',
    strategy='Much health, far less disease, a little happiness and Great Doctor points for the city that keeps it.',
    art=('The Temple of Vaccinia',
         'A small rustic garden hut with a pointed roof and rough wooden pillars, standing among flowering shrubs in an '
         'English garden with a cow grazing beyond the hedge.',
         'Building icon: the little hut must read at 64 px; soft greens, browns and cream; no text.'),
    advisor='ADVISOR_GROWTH',
    health=5, happy=1, props=[('PROPERTY_DISEASE', -40)], gp=('UNIT_DOCTOR', 2))

ASCLEPIEION = building(
    'BUILDING_HZ_ASCLEPIEION_OF_SOL', 'The Asclepieion of Sol',
    pedia='The ancient Greeks went to the temples of Asclepius, the god of healing, to be cured. The asklepieion of Kos, '
          'where tradition says the followers of Hippocrates worked, had terraces, baths, gardens and long porticoes where '
          'patients slept, hoping that the god would visit them in a dream. The Asclepieion of Sol borrows the old name '
          'for the greatest hospital in the Sun\'s worlds. Its wards turn at every gravity a patient might need, from free '
          'fall to a full Earth gravity; its laboratories have learned how bodies change when they are born on Mars or '
          'raised in a spinning habitat; and its gardens grow the same herbs that healers gathered in the hills before '
          'anyone could write. Healers from every world come to train there.',
    strategy='The crown of the saga of Healing: health and a little happiness in every city of your empire, a great '
             'hospital for this city with far less disease, and many Great Doctor points. It can never be captured: if its '
             'city falls, the crown is lost.',
    art=('The Asclepieion of Sol',
         'A staff with a single serpent coiled around it, the ancient sign of the healer, standing in front of a '
         'glowing ring-shaped space habitat against a starry sky.',
         'Building icon: staff, serpent and ring must read at 64 px; white, green and deep blue; no text.'),
    advisor='ADVISOR_GROWTH',
    ghealth=3, ghappy=1, health=10, commerce=[0, 30], props=[('PROPERTY_DISEASE', -200)],
    freespec=[('SPECIALIST_DOCTOR', 3)], gp=('UNIT_DOCTOR', 4), asset=10)

saga(
    'HEAL', 'Healing', 'TECH_NATUROPATHY',
    start_popup='Long before writing, healers set bones, dressed wounds with herbs and even opened the skull. Skulls '
                'from Neolithic Europe, and much later from the Andes of Peru, show holes cut by human hands whose edges '
                'had healed smoothly, so many patients lived on for months or years. The Iceman who died in the Alps some 5,300 years ago carried '
                'pieces of a birch fungus on leather thongs, perhaps as medicine. Your own healers know the herbs of the '
                'hills, and their art will be handed down, generation after generation.',
    start_art=('hz_sb_heal_start', 'The first healers',
               'Inside a Neolithic hut by firelight, an old healer grinds herbs in a stone bowl while bundles of dried '
               'plants hang from the rafters. On a mat a patient rests with a clean bandage round the head, and a woman '
               'ties a piece of birch fungus on a leather thong to her belt.',
               'Firelight amber and earth browns, calm and caring, no blood; no text.'),
    fail='The city that carried the saga of Healing has been lost to us, and the saga ends there.',
    chapters=[
        chapter(
            'The House of Life', ['TECH_WRITING', 'TECH_FOLK_MEDICINE'], city(HEALERS, 6, unhealthy=-2),
            quest_goal='Know Writing and Folk Medicine, and have a city of at least 6 citizens, at least 2 more healthy '
                       'than unhealthy, with a Healer\'s Hut (a later Doctor\'s Office, Surgeon\'s Office, Medical Clinic or '
                       'Healthcare Megacomplex also counts).',
            popup='Egyptian physicians are thought to have drawn on the House of Life, the temple workshop where sacred '
                  'and learned books were copied. Several of their medical papyri survive, and two are the most famous. '
                  'The Edwin Smith papyrus, copied about 1600 BC '
                  'from older texts, sets out forty-eight injuries from the head downwards, each with its examination, '
                  'diagnosis and treatment, and honestly marks some as an ailment not to be treated. The Ebers papyrus '
                  'lists hundreds of remedies. The healers of %s2_city have begun to write down what they know.',
            art=('hz_sb_heal_papyri', 'The House of Life',
                 'An Egyptian temple scriptorium: scribes in white linen sit cross-legged copying a long medical papyrus '
                 'with columns of signs and red headings, while nearby a physician-priest examines a worker\'s bandaged '
                 'arm; jars of remedies stand on the shelves.',
                 'Sandstone gold, papyrus cream, red and black ink; no readable hieroglyphs, no text.'),
            relic=HOUSE_OF_LIFE,
            choices=[
                ch('Found a House of Life beside the temple.', building=HOUSE_OF_LIFE['type']),
                ch('Train a physician to serve the whole kingdom.', unit='UNIT_DOCTOR'),
                ch('Dig clean wells and drains in every quarter of the city.', health=2),
            ]),
        chapter(
            'The Physician of Kos', ['TECH_ANCIENT_MEDICINE', 'TECH_SANITATION'],
            empire(['BUILDING_APOTHECARY_SHOP', 'BUILDING_PHARMACY', 'BUILDING_HEALTHCARE_MEGACOMPLEX',
                    'BUILDING_HIPPOCRATIC_OATH'], 3),
            quest_goal='Know Ancient Medicine and Sanitation, and own at least 3 Apothecary Shops in all (later '
                       'Pharmacies and Healthcare Megacomplexes, and the Hippocratic Oath, also count).',
            popup='On the island of Kos, around 400 BC, Hippocrates and his followers taught that illness has natural '
                  'causes, not divine ones, and that a physician must watch, record and, in the words of the Epidemics, '
                  'help, or at least do no harm. The books '
                  'gathered under his name describe patients day by day, and one of them, Airs, Waters and Places, tells '
                  'a doctor arriving in a strange town to study its winds, its water and the way its people live. Your '
                  'apothecaries have taken the lesson to heart.',
            art=('hz_sb_heal_kos', 'The physician of Kos',
                 'A grey-bearded Greek physician sits by a patient\'s couch in a sunny colonnade on an island, writing on '
                 'a wax tablet as he watches; between the columns lie the blue Aegean and a small white coastal town.',
                 'Bright Aegean light, white marble and blue sea; calm and attentive; no text.'),
            choices=[
                ch('Invite a physician of the school of Kos to our capital.', unit='UNIT_DOCTOR'),
                ch('Teach every apothecary to study the airs and the waters.',
                   bhealth=[('BUILDING_APOTHECARY_SHOP', 1), ('BUILDING_PHARMACY', 1)]),
                ch('Hold a festival in honour of Asclepius, the god of healing.', golden=True),
            ]),
        chapter(
            'The Canon of Medicine', ['TECH_EDUCATION'], city(['BUILDING_UNIVERSITY'], 12, unhealthy=-3),
            quest_goal='Know Education, and have a city of at least 12 citizens, at least 3 more healthy than unhealthy, '
                       'with a University.',
            popup='Ibn Sina of Bukhara, known in Europe as Avicenna, was treating patients while still a teenager, and in '
                  'about 1025 he finished the Canon of Medicine: five books that tried to put all of medicine in order, '
                  'from anatomy and fevers to rules for testing new drugs. Translated into Latin in the twelfth century, '
                  'it was taught in European universities until the seventeenth century. In the great hospitals of the '
                  'Islamic world, the bimaristans, physicians taught such books at the bedside. The scholars of %s2_city '
                  'are reading it now.',
            art=('hz_sb_heal_canon', 'The Canon of Medicine',
                 'The courtyard of a medieval bimaristan hospital with a fountain and pointed arches: a Persian physician '
                 'in a turban teaches students at a patient\'s bedside, an open illuminated book of medicine on a stand '
                 'beside him.',
                 'Turquoise tiles, warm stone and soft daylight; scholarly; no readable writing, no text.'),
            relic=CANON,
            choices=[
                ch('Copy the Canon for the university, chapter by chapter.', building=CANON['type']),
                ch('Build a bimaristan where any sick person is treated free.',
                   spec=[('SPECIALIST_DOCTOR', 2)], health=1),
                ch('Send for a physician trained in the Canon.', unit='UNIT_DOCTOR'),
            ]),
        chapter(
            'Vaccination', ['TECH_MICROBIOLOGY'], city(DOCTORS, 14, unhealthy=-4),
            quest_goal='Know Microbiology, and have a city of at least 14 citizens, at least 4 more healthy than '
                       'unhealthy, with a Doctor\'s Office, Surgeon\'s Office, Medical Clinic, Hospital or Healthcare '
                       'Megacomplex.',
            popup='Smallpox killed about three in ten of those it struck and scarred many of the rest. Healers in China, '
                  'India and Africa had long protected children by giving them a mild case on purpose, and in 1721 Lady '
                  'Mary Wortley Montagu in London and, in Boston, the minister Cotton Mather, who had learned of it from '
                  'Onesimus, an enslaved West African man, brought the old practice to wider notice. In 1796 Edward Jenner '
                  'showed that matter from cowpox, a mild disease caught from cows, protected as well and far more safely. '
                  'He vaccinated the poor of Berkeley free, in a garden hut he called the Temple of Vaccinia. The '
                  'physicians of %s2_city are ready.',
            art=('hz_sb_heal_vaccinia', 'The Temple of Vaccinia',
                 'A small rustic garden hut in eighteenth-century England, where a country doctor in a frock coat gently '
                 'vaccinates a child\'s arm while mothers with children wait their turn in the garden; a cow grazes '
                 'beyond the hedge.',
                 'Soft English morning light, greens and browns; reassuring, no close-up of the needle; no text.'),
            relic=VACCINIA,
            choices=[
                ch('Build a Temple of Vaccinia, and vaccinate the poor for nothing.', building=VACCINIA['type']),
                ch('Train vaccinators, and send them across the ocean with the vaccine.', unit='UNIT_DOCTOR'),
                ch('Make vaccination free for every child in the city.', health=3),
            ]),
        chapter(
            'Penicillin for Millions', ['TECH_ANTIBIOTICS'],
            empire(['BUILDING_FACTORY_PHARMACEUTICALS', 'BUILDING_CHEMICALS_DISTRICT', 'BUILDING_PENICILLIN'], 2),
            quest_goal='Know Antibiotics, and own at least 2 Factories (Pharmaceuticals) in all (later Chemicals '
                       'Districts and the Penicillin wonder also count).',
            popup='Alexander Fleming saw a mould kill bacteria in 1928, but it took a team at Oxford led by Howard Florey '
                  'and Ernst Chain to make a medicine of it. In wartime, short of everything, Norman Heatley grew the '
                  'mould in bedpans and milk churns, and in 1941 a policeman named Albert Alexander became the first '
                  'patient treated for an infection with the Oxford penicillin; he began to recover, and died only when '
                  'the tiny supply ran out. Then laboratories and '
                  'factories in America and Britain learned to grow it in vast tanks, and by 1944 there was penicillin '
                  'for the wounded and soon for everyone. Your chemists are ready to make it.',
            art=('hz_sb_heal_penicillin', 'Penicillin for millions',
                 'A 1940s laboratory: rows of flat ceramic culture vessels and glass flasks of golden liquid, and a '
                 'scientist in a white coat holding one flask up to the light; through a doorway behind him stand the '
                 'tall steel fermentation tanks of a factory.',
                 'Wartime laboratory palette of cream, steel and warm gold; hopeful; no text.'),
            choices=[
                ch('Send the first penicillin to every hospital.',
                   bhealth=[('BUILDING_HOSPITAL', 2), ('BUILDING_MEDICAL_CLINIC', 2)]),
                ch('Honour the team that made the mould a medicine.', unit='UNIT_SCIENTIST'),
                ch('Celebrate the end of the old fear of every cut and every fever.', golden=True),
            ]),
        chapter(
            'Medicine of the Sol Age', ['TECH_SPECULATIVE_PHYSIOLOGY'], city(SOL_CLINICS, 25, unhealthy=-5),
            quest_goal='Know Speculative Physiology, and have a city of at least 25 citizens, at least 5 more healthy '
                       'than unhealthy, with a Freefall Physiology Clinic, Freefall Neurology Clinic, Habitat Immunity '
                       'Bay, Microgravity Pharmacopoeia, Microgravity Augmentation Clinic, Low-Gravity Physiology '
                       'Institute, Somatic Adaptation Clinic, Cislunar Medical Lab, Xenophysiology Institute or '
                       'Healthcare Megacomplex.',
            news='The %s1_civ_adjective physicians of %s2_city have completed the saga of Healing: the Asclepieion of '
                 'Sol opens its halls to every world.',
            popup='In free fall, bones lose strength month by month, fluids drift towards the head and even the shape of '
                  'the eye can change; space station crews learned all of this the hard way. In the Sol age, children '
                  'are born in a little more than a third of Earth\'s gravity on Mars and people live whole lives in '
                  'spinning habitats. The physicians of %s2_city have learned to keep them well on every world of the '
                  'Sun, and their hospital has become a place of pilgrimage for healers everywhere.',
            art=('hz_sb_heal_sol', 'Medicine of the Sol age',
                 'A bright hospital ward inside a rotating space habitat, the curved floor rising behind: a doctor checks '
                 'a child with the help of a glowing image of bones, while Mars hangs in black space beyond a window and '
                 'a garden of healing herbs grows along the wall.',
                 'Clean whites and soft greens with Mars red; gentle; no text.'),
            choices=[
                ch('Open the healing halls to the people of every world.', golden=True),
                ch('Seat the greatest physicians of the Sun\'s worlds in the city.',
                   spec=[('SPECIALIST_GREAT_DOCTOR', 2)]),
                ch('Plant a garden of healing herbs, as the first healers did.', health=3, happyturns=10),
            ]),
    ],
    crown=ASCLEPIEION,
    crown_event='The crown of the saga of Healing: the Asclepieion of Sol.',
    crown_local='The Asclepieion of Sol has opened its halls in %s2_city.',
    finale_cats=SPACE_CATS)

# ====================================================================================== NAMES
LABEL = {'SILK': 'the saga of the Silk Road', 'MAP': 'the saga of the Map', 'HEAL': 'the saga of Healing'}


def t_start(s):
    return 'EVENTTRIGGER_HZ_SB_%s_START' % s['code']


def t_chap(s, k):
    return 'EVENTTRIGGER_HZ_SB_%s_C%d' % (s['code'], k)


def e_quest(s, k):
    return 'EVENT_HZ_SB_%s_Q%d' % (s['code'], k)


def e_choice(s, k, i):
    return 'EVENT_HZ_SB_%s_C%d_%d' % (s['code'], k, i)


def e_crown(s):
    return 'EVENT_HZ_SB_%s_CROWN' % s['code']


def k_body(ttype):
    return 'TXT_KEY_EVENT_TRIGGER_' + ttype[len('EVENTTRIGGER_'):]


def k_news(ttype):
    return 'TXT_KEY_' + ttype


def k_desc(etype):
    return 'TXT_KEY_' + etype


def k_local(etype):
    return 'TXT_KEY_NEWS_' + etype


def k_fail(s):
    return 'TXT_KEY_EVENT_HZ_SB_%s_QUEST_FAIL' % s['code']


def nchap(s):
    return len(s['chapters'])


def quest_desc(s, k):
    c = s['chapters'][k - 1]
    return '%s (%d of %d): %s[PARAGRAPH:1]%s' % (s['name'], k, nchap(s), c['title'], c['quest_goal'])


def quest_local(s, k):
    c = s['chapters'][k - 1]
    if k == 1:
        return 'A new saga, %s, has begun in your quest log. Its first chapter is %s.' % (s['name'], c['title'])
    return '%s%s continues in your quest log: %s.' % (LABEL[s['code']][0].upper(), LABEL[s['code']][1:], c['title'])


def relics(s):
    return [c['relic'] for c in s['chapters'] if c['relic']]


def all_buildings():
    out = []
    for s in SAGAS:
        out += relics(s) + [s['crown']]
    return out


def art_id_building(b):
    return b['type'][len('BUILDING_'):].lower()


# ====================================================================================== EMITTERS
def emit_trigger(s, k):
    """k = 0 -> the opening trigger; k >= 1 -> the trigger that completes chapter k."""
    L = []
    a = L.append
    if k == 0:
        ttype, body, art_id = t_start(s), s['start_popup'], s['start_art'][0]
        goal, techs, events, prereq = None, [s['start_tech']], [e_quest(s, 1)], None
    else:
        c = s['chapters'][k - 1]
        ttype, body, art_id = t_chap(s, k), c['popup'], c['art'][0]
        goal, techs, events, prereq = c['goal'], c['techs'], [e_choice(s, k, i) for i in (1, 2, 3)], e_quest(s, k)
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype)
    if k and s['chapters'][k - 1].get('news'):
        # world news only for the finale: every civilization that has met the saga-runner hears it (review R5, note 3)
        a('\t\t\t<WorldNewsTexts>')
        a('\t\t\t\t<Text>%s</Text>' % k_news(ttype))
        a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_body(ttype))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id)
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>-1</iWeight>')
    if goal:
        if goal['pop']:
            a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % goal['pop'])
        if goal['angry']:
            a('\t\t\t<iAngry>%d</iAngry>' % goal['angry'])
        if goal['unhealthy']:
            a('\t\t\t<iUnhealthy>%d</iUnhealthy>' % goal['unhealthy'])
        a('\t\t\t<BuildingsRequired>')
        for b in goal['buildings']:
            a('\t\t\t\t<Building>%s</Building>' % b)
        a('\t\t\t</BuildingsRequired>')
        a('\t\t\t<iNumBuildings>%d</iNumBuildings>' % goal['num'])
        if goal['religions']:
            a('\t\t\t<iNumReligions>%d</iNumReligions>' % goal['religions'])
    a('\t\t\t<Events>')
    for e in events:
        a('\t\t\t\t<Event>%s</Event>' % e)
    a('\t\t\t</Events>')
    if prereq:
        a('\t\t\t<PrereqEvents>')
        a('\t\t\t\t<Event>%s</Event>' % prereq)
        a('\t\t\t</PrereqEvents>')
    a('\t\t\t<AndPreReqs>')
    for t in techs:
        a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % t)
    a('\t\t\t</AndPreReqs>')
    if goal and goal['kind'] == 'city':
        a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def tail(a):
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>1</iAIValue>')
    a('\t\t</EventInfo>')


def emit_quest(s, k):
    L = []
    a = L.append
    e = e_quest(s, k)
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % e)
    a('\t\t\t<Description>%s</Description>' % k_desc(e))
    a('\t\t\t<LocalInfoText>%s</LocalInfoText>' % k_local(e))
    a('\t\t\t<QuestFailText>%s</QuestFailText>' % k_fail(s))
    a('\t\t\t<bQuest>1</bQuest>')
    tail(a)
    return L


def emit_choice(s, k, i, c):
    L = []
    a = L.append
    chap = s['chapters'][k - 1]
    is_city = chap['goal']['kind'] == 'city'
    last = k == nchap(s)
    e = e_choice(s, k, i)
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % e)
    a('\t\t\t<Description>%s</Description>' % k_desc(e))
    if is_city:
        a('\t\t\t<bPickCity>1</bPickCity>')
    if c.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % c['culture'])
    if c.get('golden'):
        a('\t\t\t<bGoldenAge>1</bGoldenAge>')
    if c.get('unit'):
        a('\t\t\t<FreeUnit>%s</FreeUnit>' % c['unit'])
        a('\t\t\t<iNumFreeUnits>1</iNumFreeUnits>')
    if c.get('ucp'):
        a('\t\t\t<UnitCombatPromotions>')
        for uc, pr in c['ucp']:
            a('\t\t\t\t<UnitCombatPromotion>')
            a('\t\t\t\t\t<UnitCombat>%s</UnitCombat>' % uc)
            a('\t\t\t\t\t<Promotion>%s</Promotion>' % pr)
            a('\t\t\t\t</UnitCombatPromotion>')
        a('\t\t\t</UnitCombatPromotions>')
    if c.get('building'):
        a('\t\t\t<Building>%s</Building>' % c['building'])
        a('\t\t\t<iBuildingChange>1</iBuildingChange>')
    if c.get('bcomm'):
        a('\t\t\t<BuildingExtraCommerces>')
        for b, cm, n in c['bcomm']:
            a('\t\t\t\t<BuildingExtraCommerce>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<CommerceType>%s</CommerceType>' % cm)
            a('\t\t\t\t\t<iExtraCommerce>%d</iExtraCommerce>' % n)
            a('\t\t\t\t</BuildingExtraCommerce>')
        a('\t\t\t</BuildingExtraCommerces>')
    if c.get('bhappy'):
        a('\t\t\t<BuildingExtraHappies>')
        for b, n in c['bhappy']:
            a('\t\t\t\t<BuildingExtraHappy>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<iHappy>%d</iHappy>' % n)
            a('\t\t\t\t</BuildingExtraHappy>')
        a('\t\t\t</BuildingExtraHappies>')
    if c.get('bhealth'):
        a('\t\t\t<BuildingExtraHealths>')
        for b, n in c['bhealth']:
            a('\t\t\t\t<BuildingExtraHealth>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<iHealth>%d</iHealth>' % n)
            a('\t\t\t\t</BuildingExtraHealth>')
        a('\t\t\t</BuildingExtraHealths>')
    if c.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % c['happy'])
    if c.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % c['health'])
    if c.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % c['happyturns'])
    if c.get('spec'):
        a('\t\t\t<FreeSpecialistCounts>')
        for sp, n in c['spec']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    nxt = e_crown(s) if last else e_quest(s, k + 1)
    a('\t\t\t<AdditionalEvents>')
    a('\t\t\t\t<EventChance>')
    a('\t\t\t\t\t<Event>%s</Event>' % nxt)
    a('\t\t\t\t\t<iEventChance>100</iEventChance>')
    a('\t\t\t\t</EventChance>')
    a('\t\t\t</AdditionalEvents>')
    a('\t\t\t<ClearEvents>')
    a('\t\t\t\t<EventChance>')
    a('\t\t\t\t\t<Event>%s</Event>' % e_quest(s, k))
    a('\t\t\t\t\t<iEventChance>100</iEventChance>')
    a('\t\t\t\t</EventChance>')
    a('\t\t\t</ClearEvents>')
    tail(a)
    return L


def emit_crown_event(s):
    L = []
    a = L.append
    e = e_crown(s)
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % e)
    a('\t\t\t<Description>%s</Description>' % k_desc(e))
    a('\t\t\t<LocalInfoText>%s</LocalInfoText>' % k_local(e))
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<Building>%s</Building>' % s['crown']['type'])
    a('\t\t\t<iBuildingChange>1</iBuildingChange>')
    tail(a)
    return L

def emit_building(b, cats, crown=False):
    """Relics change hands with their city (iConquestProb 100). Crowns are bNeverCapture, like the live Stellar National
    Wonders of FutureBuildings3: CvPlayer::acquireCity drops a bNeverCapture building on every change of owner
    (conquest, trade or culture flip), so no player can hold a second copy of a crown's empire-wide effects."""
    L = []
    a = L.append
    t = b['type']
    a('\t\t<BuildingInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<MapCategoryTypes>')
    for c in cats:
        a('\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % c)
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t)
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a('\t\t\t<Advisor>%s</Advisor>' % b['advisor'])
    a('\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t)
    a('\t\t\t<bNukeImmune>1</bNukeImmune>')
    a('\t\t\t<iCost>-1</iCost>')
    if not crown:
        a('\t\t\t<iConquestProb>100</iConquestProb>')
    for key, tag in (('happy', 'iHappiness'), ('health', 'iHealth'), ('trade', 'iTradeRoutes'),
                     ('gtrade', 'iGlobalTradeRoutes'), ('trademod', 'iTradeRouteModifier'),
                     ('foreigntrade', 'iForeignTradeRouteModifier'), ('ghealth', 'iGlobalHealth'),
                     ('ghappy', 'iGlobalHappiness'), ('workerspeed', 'iWorkerSpeedModifier'),
                     ('gpmod', 'iGlobalGreatPeopleRateModifier')):
        if b.get(key):
            a('\t\t\t<%s>%d</%s>' % (tag, b[key], tag))
    a('\t\t\t<iAsset>%d</iAsset>' % b['asset'])
    if crown:
        a('\t\t\t<bNeverCapture>1</bNeverCapture>')
    for key, tag, leaf in (('commerce', 'CommerceChanges', 'iCommerce'), ('commod', 'CommerceModifiers', 'iCommerce'),
                           ('yields', 'YieldChanges', 'iYield')):
        if b.get(key):
            a('\t\t\t<%s>' % tag)
            for v in b[key]:
                a('\t\t\t\t<%s>%d</%s>' % (leaf, v, leaf))
            a('\t\t\t</%s>' % tag)
    if b.get('props'):
        a('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            a('\t\t\t\t<PropertySource>')
            a('\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>')
            a('\t\t\t\t\t<PropertyType>%s</PropertyType>' % p)
            a('\t\t\t\t\t<iAmountPerTurn>%d</iAmountPerTurn>' % n)
            a('\t\t\t\t</PropertySource>')
        a('\t\t\t</PropertyManipulators>')
    if b.get('domainxp'):
        a('\t\t\t<DomainFreeExperiences>')
        for d, n in b['domainxp']:
            a('\t\t\t\t<DomainFreeExperience>')
            a('\t\t\t\t\t<DomainType>%s</DomainType>' % d)
            a('\t\t\t\t\t<iExperience>%d</iExperience>' % n)
            a('\t\t\t\t</DomainFreeExperience>')
        a('\t\t\t</DomainFreeExperiences>')
    if b.get('freespec'):
        a('\t\t\t<FreeSpecialistCounts>')
        for sp, n in b['freespec']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if b.get('gp'):
        a('\t\t\t<GreatPeopleUnitType>%s</GreatPeopleUnitType>' % b['gp'][0])
        a('\t\t\t<iGreatPeopleRateChange>%d</iGreatPeopleRateChange>' % b['gp'][1])
    a('\t\t</BuildingInfo>')
    return L


def texts():
    """(key, english, kind) for every text this batch defines."""
    out = []
    for s in SAGAS:
        out.append((k_body(t_start(s)), s['start_popup'], 'body0'))
        out.append((k_fail(s), s['fail'], 'fail'))
        for k, c in enumerate(s['chapters'], 1):
            tt = t_chap(s, k)
            out.append((k_body(tt), c['popup'], 'body' if c['goal']['kind'] == 'city' else 'body0'))
            if c.get('news'):
                out.append((k_news(tt), c['news'], 'news' if c['goal']['kind'] == 'city' else 'news0'))
            out.append((k_desc(e_quest(s, k)), quest_desc(s, k), 'quest'))
            out.append((k_local(e_quest(s, k)), quest_local(s, k), 'qlocal'))
            for i, x in enumerate(c['choices'], 1):
                out.append((k_desc(e_choice(s, k, i)), x['desc'], 'button'))
        out.append((k_desc(e_crown(s)), s['crown_event'], 'crowndesc'))
        out.append((k_local(e_crown(s)), s['crown_local'], 'local'))
    for b in all_buildings():
        out.append(('TXT_KEY_' + b['type'], b['name'], 'name'))
        out.append(('TXT_KEY_%s_PEDIA' % b['type'], b['pedia'], 'pedia'))
        out.append(('TXT_KEY_%s_STRATEGY' % b['type'], b['strategy'], 'strategy'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/SB/_work/gen_sb.py.'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch SB (round 5 Epics): Sagas II, the wide world - The Silk Road, The Map and '
            'Healing. Per saga one opening trigger and six chapter triggers (iWeight -1); each chapter is a quest in the '
            'quest log. Pure XML, no Python hooks. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch SB (round 5 Epics): the quests, chapter choices and crown grants of the three '
           'sagas of Sagas II. Pure XML, no Python hooks. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    bld = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch SB (round 5 Epics): the relics and crowns of Sagas II. No city can build them '
           '(iCost -1); each is granted only by a saga event (Building + iBuildingChange 1). Relics change hands with '
           'their city (iConquestProb 100); crowns are bNeverCapture and are lost with their city. %s -->' % gen,
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for s in SAGAS:
        trig.append('\t\t<!-- %s -->' % s['name'])
        evs.append('\t\t<!-- %s -->' % s['name'])
        bld.append('\t\t<!-- %s -->' % s['name'])
        for k in range(0, nchap(s) + 1):
            trig.extend(emit_trigger(s, k))
        for k, c in enumerate(s['chapters'], 1):
            evs.extend(emit_quest(s, k))
            for i, x in enumerate(c['choices'], 1):
                evs.extend(emit_choice(s, k, i, x))
        evs.extend(emit_crown_event(s))
        for r in relics(s):
            bld.extend(emit_building(r, r['cats']))
        bld.extend(emit_building(s['crown'], s['finale_cats'], crown=True))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    bld += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\ttitle\tsubject\tnotes\titem']
    for s in SAGAS:
        rows = [(t_start(s), s['start_art'])] + [(t_chap(s, k), c['art']) for k, c in enumerate(s['chapters'], 1)]
        for tt, (aid, title, subject, notes) in rows:
            art.append('%s\tevent\t%s\t%s\t%s Used by %s. File: Art/Event_Images/Horizons/%s.dds (256x256).\tevent' % (
                aid, title, subject, notes, tt, aid))
        for b in relics(s) + [s['crown']]:
            title, subject, notes = b['art']
            kind = 'crown' if b is s['crown'] else 'relic'
            art.append('%s\ticon\t%s\t%s\t%s Saga %s of %s, building %s (granted by an event only).\tbuilding' % (
                art_id_building(b), title, subject, notes, kind, s['name'], b['type']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SB_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SB_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_SB_CIV4BuildingInfos.xml'), bld)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_SB_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_SB.tsv'), art)

# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body0': set(), 'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'},
           'news0': {'%s1_civ_adjective'}, 'quest': set(), 'qlocal': set(), 'button': set(), 'crowndesc': set(),
           'local': {'%s1_civ_adjective', '%s2_city'}, 'fail': set(), 'name': set(), 'pedia': set(), 'strategy': set()}
CITY_FX = ('building', 'happy', 'health', 'happyturns', 'culture', 'spec')
PLAYER_BUILDING_FX = ('bhappy', 'bhealth', 'bcomm')


def words(s):
    return len(PLACEHOLDER.sub('X', s).replace('[PARAGRAPH:1]', ' ').split())


def free(c):
    """Rule 9 of the round-5 guide: applicable whatever happens - no culture (refused near the culture ceiling), no
    building grant (refused if the city has it), no cost of any kind (this batch has no costs at all)."""
    return not (c.get('culture') or c.get('building'))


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
        rest = eng.replace('[PARAGRAPH:1]', '') if kind == 'quest' else eng
        for chx in '<>&"[]':
            if chx in rest:
                P.append('%s: forbidden character %r' % (k, chx))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED[kind]:
            P.append('%s (%s): placeholder(s) not allowed: %s' % (k, kind, sorted(ph - ALLOWED[kind])))
        if '%' in PLACEHOLDER.sub('', eng):
            P.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            P.append('%s: apostrophe directly after a placeholder' % k)
        if re.search(r'%s1_civ_adjective (have|has|are|is|now)\b', eng):
            P.append('%s: %%s1 is an adjective ("Roman"), not a people - write "the ... merchants of" etc.' % k)
        if '  ' in eng or eng != eng.strip():
            P.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind in ('body', 'body0') and not (50 <= n <= 115):
            P.append('%s: popup has %d words (want 50-115)' % (k, n))
        if kind == 'body' and '%s2_city' not in eng:
            P.append('%s: city chapter popup does not name the city' % k)
        if kind == 'quest' and (n > 80 or eng.count('[PARAGRAPH:1]') != 1):
            P.append('%s: quest line has %d words or not exactly one paragraph break' % (k, n))
        if kind == 'button' and (n > 16 or not eng.endswith('.')):
            P.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'pedia' and not (90 <= n <= 160):
            P.append('%s: pedia has %d words (want 90-160)' % (k, n))
        if kind == 'strategy' and (re.search(r'\d', eng) or eng.count('. ') > 1):
            P.append('%s: strategy quotes a number or has more than two sentences' % k)
        if kind in ('news', 'news0', 'local', 'qlocal', 'fail') and eng.count('. ') > 1:
            P.append('%s: one or two sentences expected' % k)
    names = set()
    for s in SAGAS:
        code = s['code']
        if len(s['chapters']) not in (5, 6):
            P.append('%s: %d chapters' % (code, len(s['chapters'])))
        if len(relics(s)) > 3:
            P.append('%s: more than three relics' % code)
        last = s['chapters'][-1]
        if last['goal']['kind'] != 'city' or last['relic']:
            P.append('%s: the last chapter must be a city goal without a relic (the crown is its prize)' % code)
        if not last.get('news') or any(c.get('news') for c in s['chapters'][:-1]):
            P.append('%s: world news belongs to the finale only' % code)
        for k, c in enumerate(s['chapters'], 1):
            tag = '%s C%d' % (code, k)
            g = c['goal']
            if len(c['choices']) != 3:
                P.append('%s: %d choices' % (tag, len(c['choices'])))
            if not any(free(x) for x in c['choices']):
                P.append('%s: no choice free of every cost' % tag)
            if g['kind'] == 'city' and g['pop'] < 1:
                P.append('%s: city goal without a population' % tag)
            if g['kind'] == 'empire' and (g['pop'] or g['angry'] or g['unhealthy'] or g['num'] < 1):
                P.append('%s: empire goal with city conditions' % tag)
            if c['relic'] and g['kind'] != 'city':
                P.append('%s: relic on a chapter without a city' % tag)
            grants = [x['building'] for x in c['choices'] if x.get('building')]
            if c['relic'] and grants != [c['relic']['type']]:
                P.append('%s: the relic must be granted by exactly one choice' % tag)
            if not c['relic'] and grants:
                P.append('%s: a building grant without a relic' % tag)
            for i, x in enumerate(c['choices'], 1):
                if g['kind'] == 'empire' and any(x.get(f) for f in CITY_FX):
                    P.append('%s_%d: city effect on an empire chapter' % (tag, i))
                if g['kind'] == 'city' and any(x.get(f) for f in PLAYER_BUILDING_FX):
                    P.append('%s_%d: per-building player effect on a city chapter (city semantics differ)' % (tag, i))
                fx = set(x) - {'desc'}
                if not fx:
                    P.append('%s_%d: no effect' % (tag, i))
                if (x.get('happy') or 0) > 2 or (x.get('health') or 0) > 3 or (x.get('happyturns') or 0) > 20:
                    P.append('%s_%d: city effect above the house band' % (tag, i))
        for b in relics(s) + [s['crown']]:
            if b['name'].lower() in names:
                P.append('duplicate building name %s' % b['name'])
            names.add(b['name'].lower())
            if not b['type'].startswith('BUILDING_HZ_'):
                P.append('%s: Type prefix' % b['type'])
            if words(b['art'][1]) < 20 or 'no text' not in b['art'][2].lower():
                P.append('%s: icon brief too short or does not say no text' % b['type'])
        arts = [s['start_art']] + [c['art'] for c in s['chapters']]
        for aid, title, subject, notes in arts:
            if not aid.startswith('hz_sb_') or aid != aid.lower():
                P.append('%s: art id' % aid)
            if words(subject) < 30 or 'no text' not in notes.lower():
                P.append('%s: picture brief too short or does not say no text' % aid)
    ids = [s['start_art'][0] for s in SAGAS] + [c['art'][0] for s in SAGAS for c in s['chapters']] + \
          [art_id_building(b) for b in all_buildings()]
    if len(set(ids)) != len(ids):
        P.append('duplicate art id')
    return P


def table():
    rows = []
    for s in SAGAS:
        rows.append('\n### %s (opens at %s)\n' % (s['name'], s['start_tech']))
        rows.append('| Ch | Chapter | Techs | Goal | Choices |')
        rows.append('|---|---|---|---|---|')
        for k, c in enumerate(s['chapters'], 1):
            g = c['goal']
            if g['kind'] == 'city':
                goal = 'city: pop %d%s%s%s; one of %d buildings' % (
                    g['pop'], ', happy surplus %d' % -g['angry'] if g['angry'] else '',
                    ', health surplus %d' % -g['unhealthy'] if g['unhealthy'] else '',
                    ', %d religions' % g['religions'] if g['religions'] else '', len(g['buildings']))
            else:
                goal = 'empire: %d of %d buildings%s' % (g['num'], len(g['buildings']),
                                                         ', %d religions' % g['religions'] if g['religions'] else '')
            ch_txt = []
            for x in c['choices']:
                fx = []
                if x.get('building'):
                    fx.append('relic ' + x['building'][len('BUILDING_HZ_'):].lower())
                if x.get('unit'):
                    fx.append('free ' + x['unit'][len('UNIT_'):].lower())
                if x.get('golden'):
                    fx.append('golden age')
                for key, lab in (('happy', 'happy'), ('health', 'health'), ('happyturns', 'happy turns'),
                                 ('culture', 'culture')):
                    if x.get(key):
                        fx.append('+%d %s' % (x[key], lab))
                for sp, n in x.get('spec', []):
                    fx.append('%d free %s' % (n, sp[len('SPECIALIST_'):].lower()))
                for uc, pr in x.get('ucp', []):
                    fx.append('%s for %s' % (pr[len('PROMOTION_'):].lower(), uc[len('UNITCOMBAT_'):].lower()))
                for key, lab in (('bhappy', 'happy'), ('bhealth', 'health')):
                    if x.get(key):
                        fx.append('+%d %s per %s' % (x[key][0][1], lab, '/'.join(b[len('BUILDING_'):].lower()
                                                                             for b, n in x[key])))
                for b, cm, n in x.get('bcomm', []):
                    fx.append('+%d %s per %s' % (n, cm[len('COMMERCE_'):].lower(), b[len('BUILDING_'):].lower()))
                if k == nchap(s):
                    fx.append('crown')
                ch_txt.append(', '.join(fx))
            rows.append('| %d | %s | %s | %s | %s |' % (k, c['title'], ', '.join(t[len('TECH_'):].lower()
                                                                              for t in c['techs']),
                                                       goal, ' / '.join(ch_txt)))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    nt = sum(nchap(s) + 1 for s in SAGAS)
    ne = sum(nchap(s) * 4 + 1 for s in SAGAS)
    print('sagas %d; triggers %d; events %d; buildings %d (relics %d, crowns %d); text keys %d' % (
        len(SAGAS), nt, ne, len(all_buildings()), sum(len(relics(s)) for s in SAGAS), len(SAGAS), len(texts())))
    for kind in ('body0', 'body', 'pedia', 'quest'):
        w = [words(e) for k, e, kk in texts() if kk == kind]
        print('  %-6s words: min %d max %d mean %.0f' % (kind, min(w), max(w), sum(w) / float(len(w))))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
