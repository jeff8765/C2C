"""gen_ab.py - Horizons round 6 "Atlas", batch AB: landmark buildings (53).

ONE table below holds every name, number and text. Run:  python gen_ab.py
Writes (relative to HZ\staging\AB):
  Modules\Horizons\Horizons_AB_CIV4BuildingInfos.xml
  XML\GameText\Modules\Horizons\Horizons_AB_CIV4GameText.xml
  art_AB.tsv

Units: TechYieldChanges / TechCommerceChanges values are hundredths (live convention: 1000 = +10).
Positional lists: yields F/P/C, commerce gold/research/culture/espionage; trailing zeros dropped.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
AB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(AB))
REFS = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))

# ----------------------------------------------------------------------------------------------------------
# Features (fixed by ROUND6_GUIDE, tables AN / AS) and the 22 old ones (SURVEY_R6 section c)
OLD_FEATURES = ['AUYANTEPUI', 'GREAT_BARRIER', 'EVEREST', 'FUJI', 'AURORA', 'BAIKAL', 'BARRINGER_CRATER', 'BASALT_ORGAN',
                'DEVILS_TABLE', 'SOPKA', 'KRAKATOA', 'NGORONGORO_CRATER', 'NUKUORO', 'PAMUKKALE', 'PRAVCICKA_BRANA',
                'SHARK_BAY', 'SINAI', 'SUGARLOAF', 'ULURU', 'VICTORIA_FALLS', 'KILIMANJARO', 'DEAD_SEA']
# the reef with a beacon / lighthouse built on it is still the reef (live WoN Great Barrier lists both)
REEF_VARIANTS = ['FEATURE_GREAT_BARRIER_REEF_BEACON', 'FEATURE_GREAT_BARRIER_REEF_LIGHTHOUSE']


def nw(name):
    return 'FEATURE_PLATY_HZ_NW_' + name


def tourism3():
    """The exact block all 21 live Wonder of Nature buildings carry."""
    return ('PropertyManipulators', [('PropertySource', [
        ('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_TOURISM'), ('iAmountPerTurn', 3),
        ('Active', [('Has', [('GOMType', 'GOM_TECH'), ('ID', 'TECH_EXPLORATION')])])])])


# ----------------------------------------------------------------------------------------------------------
# 28 Earth "Wonder of Nature" buildings. All: TECH_LANGUAGE, iCost 10, cost ratings 1/1/1/1, iConquestProb 70,
# iAsset 4, MAPCATEGORY_EARTH, the live tourism block, Advisor CULTURE (exactly as the 21 live ones).
# gp = (great person, rate); y = F/P/C; c = gold/research/culture; ty / tc = tech ladders (hundredths);
# th = tech happiness, thl = tech health, ts = tech specialist slots, fs = free specialists.
EARTH = [
    dict(n='GRAND_CANYON', short='Grand Canyon', gp=('SCIENTIST', 2), happy=3, trade=1, y=(0, 2, 2), c=(0, 1, 4),
         tc=[('GEOLOGY', (0, 500)), ('PALEONTOLOGY', (0, 500)), ('TOURISM', (1000,)), ('VERTICAL_FLIGHT', (700,))],
         pedia="The Havasupai have farmed the floor of a side canyon for centuries and still live there, in the village of "
               "Supai. The Hopi place their emergence into this world in the gorge of the Little Colorado, a side canyon, and the Hualapai, Navajo, Paiute and "
               "Zuni hold the canyon sacred too. For geologists it is a book of rock nearly two billion years old, read "
               "layer by layer.",
         strat="Culture and a trade route from the start, research once Geology and Paleontology are known, and steady gold "
               "from sightseers and canyon flights in the age of tourism."),
    dict(n='MONUMENT_VALLEY', short='Monument Valley', gp=('ARTIST', 2), happy=2, trade=1, y=(0, 1, 3), c=(1, 0, 5),
         ty=[('ANIMAL_HUSBANDRY', (200,))],
         tc=[('CULTURAL_IDENTITY', (0, 0, 300)), ('MOTION_PICTURES', (600,)), ('TOURISM', (1000,))],
         pedia="To the Dine (Navajo) it is Tse Bii' Ndzisgaii, usually translated as the valley of the rocks, and it lies "
               "inside the Navajo Nation, which runs it as a tribal park. Families still herd sheep and weave beneath the "
               "buttes. Film crews have come since the 1920s, and after Stagecoach in 1939 the two Mittens became, for "
               "much of the world, the picture of the American West.",
         strat="A culture building with a little food from herding; it pays gold twice in the modern age, first from "
               "the film crews and then from tourists."),
    dict(n='BEAR_LODGE', short='Bear Lodge', gp=('PROPHET', 3), happy=3, trade=1, defense=25, y=(0, 2, 2), c=(0, 0, 6),
         th=[('CULTURAL_IDENTITY', 2)],
         tc=[('MYSTICISM', (0, 0, 500)), ('MOUNTAINEERING', (400,)), ('TOURISM', (700,))],
         pedia="The Lakota call it Mato Tipila, the bear's lodge. Kiowa, Cheyenne, Crow, Arapaho and other nations tell "
               "of a giant bear clawing the rock while the children it chased were lifted to the sky. Prayer cloths still "
               "hang in the trees around its base. In 1906 it became the first national monument of the United States, "
               "and each June climbers are asked to stay off it out of respect.",
         strat="A sacred place: strong culture, happiness and prophet points, and a defensive bonus for the city that "
               "shelters under it. Visitors bring some gold later, fewer than at other wonders."),
    dict(n='GIANT_SEQUOIAS', short='Giant Sequoias', gp=('SCIENTIST', 2), health=2, happy=3, trade=0, y=(1, 2, 1),
         c=(0, 1, 3), ty=[('ECOLOGY', (0, -200))],
         tc=[('BIOLOGY', (0, 500)), ('ECOLOGY', (0, 700)), ('TOURISM', (1000,))],
         pedia="The Western Mono and Yokuts lived among these groves in the foothills of the Sierra Nevada long before "
               "loggers arrived in the 1800s and found the giant trunks too brittle for most uses. Some trees alive today "
               "were seedlings more than two thousand years ago. Their rings record old droughts and fires, and their "
               "protection in 1864 and 1890 helped begin the idea of the national park.",
         strat="Health and happiness from the groves; the timber is given up with Ecology, which turns the trees' rings "
               "into research. Good for a growing forest city."),
    dict(n='GREAT_GEYSIR', short='Great Geysir', gp=('SCIENTIST', 2), health=1, happy=3, trade=1, y=(1, 2, 2), c=(0, 1, 3),
         thl=[('ANCIENT_MEDICINE', 1)],
         tc=[('GEOLOGY', (0, 500)), ('VOLCANOLOGY', (0, 700)), ('TOURISM', (1000,))],
         pedia="Every geyser on Earth is named after this one: Geysir, in Haukadalur in southern Iceland, from the old "
               "word geysa, to gush. Icelandic annals of 1294 tell of earthquakes that opened new hot springs in the valley. Today it erupts "
               "rarely, but its neighbour Strokkur throws up boiling water every few minutes, and the people of the valley "
               "bathe, bake and heat their homes with the same fire beneath.",
         strat="Production and health from hot ground and hot springs, research from the earth sciences, and gold from "
               "visitors in the modern age."),
    dict(n='TORRES_DEL_PAINE', short='Torres del Paine', gp=('ARTIST', 2), happy=3, trade=1, y=(0, 2, 3), c=(0, 0, 5),
         ty=[('HUNTING', (200,))],
         tc=[('MOUNTAINEERING', (400,)), ('EXTREME_SPORTS', (700,)), ('TOURISM', (1000,))],
         pedia="Three granite towers rise above the Patagonian steppe where the Aonikenk (Tehuelche) hunted guanaco; paine "
               "is usually explained as their word for blue, for the lakes and the ice. Sheep farmers came later with "
               "their estancias, and since 1959 the land has been a national park. Walkers from every continent now follow "
               "its trails for days, and the wind is the first thing they talk about.",
         strat="Culture from the start and a little food from the hunt; climbers, trekkers and tourists make it a gold "
               "earner from the Medieval era to the modern age."),
    dict(n='SALAR_DE_UYUNI', short='Salar de Uyuni', gp=('SCIENTIST', 2), happy=2, trade=2, y=(0, 3, 1), c=(2, 0, 2),
         tc=[('SALT_PROCESSING', (300,)), ('SATELLITES', (0, 500)), ('TOURISM', (1000,))],
         pedia="The Aymara and Quechua of the Bolivian altiplano tell that the volcano Tunupa, left by her husband, "
               "wept as she nursed her child, and her tears and milk became the salt. Families still cut salt by hand, once traded by llama caravan "
               "for maize. In the rainy season a film of water turns the flat into a "
               "mirror of the sky, and satellites use it to check their instruments.",
         strat="A salt-trade city: production, gold and two trade routes, research once satellites are calibrated over "
               "the flat, and gold from tourists."),
    dict(n='IGUAZU_FALLS', short='Iguazu Falls', gp=('ARTIST', 2), health=1, happy=3, trade=1, fresh=1, y=(2, 2, 1),
         c=(2, 0, 3), ty=[('SPEARFISHING', (200,))],
         tc=[('ANIMISM', (0, 0, 500)), ('ECOLOGY', (0, 500)), ('TOURISM', (1000,))],
         pedia="In Guarani the name means big water. A Guarani legend says the serpent M'boi split the river to keep two "
               "lovers apart, and the falls are the crack it made. Some 150 to 300 separate drops, as the water rises and falls, stretch for nearly three "
               "kilometres along the border of Argentina and Brazil, round the Devil's Throat, and their "
               "mist waters a rainforest full of swifts and butterflies.",
         strat="Gives the city fresh water, food from fishing and health, culture from the falls' legends, and gold once the "
               "world comes to see them."),
    dict(n='PERITO_MORENO', short='Perito Moreno', gp=('SCIENTIST', 2), health=1, happy=3, trade=1, fresh=1, y=(0, 1, 2),
         c=(0, 2, 3), tc=[('GEOLOGY', (0, 500)), ('ECOLOGY', (0, 700)), ('TOURISM', (1000,))],
         pedia="The glacier ends in a wall of blue ice some seventy metres high across Lago Argentino in southern Patagonia. "
               "Every few years it dams one arm of the lake until the water bursts through, and people from El Calafate "
               "come to watch the ice arch fall. It is named after the explorer Francisco Moreno, and for most of the "
               "last century it held its ground while its neighbours retreated.",
         strat="Gives the city fresh water, and research from the ice, which glaciologists read as a climate record; tourists add gold in "
               "the modern age."),
    dict(n='GALAPAGOS', short='Galapagos', gp=('SCIENTIST', 3), happy=2, trade=1, y=(2, 0, 2), c=(0, 2, 2),
         ty=[('FISHING', (300,)), ('COMMERCIAL_WHALING', (200,)), ('ECOLOGY', (-500,))], th=[('ECOLOGY', 2)],
         tc=[('BIOLOGY', (0, 1000)), ('MARINE_BIOLOGY', (0, 600)), ('TOURISM', (700,))],
         pedia="Whalers and sealers stocked their ships with giant tortoises here; in 1835 a young Charles Darwin "
               "noticed that tortoises and small birds differed from island to island. Ecuador made the islands a national "
               "park in 1959. Islanders now live from fishing and visitors under some of the strictest conservation rules "
               "on Earth, and scientists still watch the finches change from one dry year to the next.",
         strat="Food from the sea until Ecology closes the fishery; above all a great research building once Biology is "
               "known, with the most scientist points of any landmark."),
    dict(n='MATTERHORN', short='Matterhorn', gp=('ARTIST', 2), happy=3, trade=2, y=(0, 2, 3), c=(2, 0, 4),
         ts=[('TOURISM', 'MERCHANT', 1)],
         tc=[('MOUNTAINEERING', (400,)), ('EXTREME_SPORTS', (700,)), ('TOURISM', (1000,))],
         pedia="Zermatt on the Swiss side and Breuil on the Italian side share the mountain, which Italians call Monte "
               "Cervino. For centuries traders and herders crossed the Theodul Pass at its foot. Since the first ascent in "
               "1865 it has drawn climbers and the guides who lead them, and its sharp four-sided horn has become the very "
               "picture of a mountain on posters and in schoolbooks.",
         strat="Two trade routes from the pass, culture and gold; mountaineering, extreme sports and tourism each add more "
               "gold, and the age of tourism opens a merchant's post."),
    dict(n='MAELSTROM', short='Maelstrom', gp=('ARTIST', 2), happy=1, trade=1, y=(3, 0, 1), c=(2, 0, 2),
         ty=[('FISHING', (200,))],
         tc=[('LITERATURE', (0, 0, 500)), ('CARTOGRAPHY', (0, 300)), ('TOURISM', (700,))],
         pedia="Between the tip of Moskenesoya and the islet of Mosken, at the end of the Lofoten chain, the tide pours "
               "through a narrow strait and spins into one of the strongest whirlpool systems in the open sea, the "
               "Moskstraumen. Lofoten fishermen learned its hours and fished the winter cod at slack water. Olaus Magnus "
               "drew it swallowing a ship, and Poe and Verne made the word maelstrom known everywhere.",
         strat="A fishing city's landmark: food from the strait, culture once writers take up its legend, and some gold "
               "from visitors."),
    dict(n='CAPPADOCIA', short='Cappadocia', gp=('PROPHET', 2), happy=3, trade=1, defense=25, y=(1, 2, 2), c=(0, 0, 5),
         tc=[('MONOTHEISM', (0, 0, 500)), ('ARCHEOLOGY', (0, 500)), ('TOURISM', (1000,))],
         pedia="Wind and rain cut the soft volcanic tuff into cones capped with harder stone, and the people of Cappadocia "
               "cut back: houses, dovecotes and, over many centuries, hundreds of painted rock churches and monasteries "
               "around Goreme. Underground towns such as Derinkuyu sheltered whole villages and their animals in times of "
               "raids. Farmers still store fruit in the cool caves, and balloons rise over the chimneys at dawn.",
         strat="A refuge and a holy landscape: defence for the city, culture from its rock churches, research once "
               "archaeologists arrive, and gold from tourists."),
    dict(n='TSINGY', short='Tsingy', gp=('SCIENTIST', 2), happy=2, trade=0, defense=25, y=(1, 1, 2), c=(0, 2, 3),
         tc=[('BIOLOGY', (0, 500)), ('ECOLOGY', (0, 700)), ('TOURISM', (700,))],
         pedia="Tsingy is a Malagasy word usually explained as the place where one cannot walk barefoot: a forest of grey "
               "limestone blades in western Madagascar. Local tradition says the Vazimba, the island's first people, once "
               "lived among the rocks. Between the blades grow dry forests with lemurs and plants found nowhere else, and "
               "naturalists are still describing new ones.",
         strat="Almost impassable ground makes the city hard to attack; the forests between the blades are a research "
               "treasure for biologists and ecologists."),
    dict(n='RICHAT', short='Richat Structure', gp=('SCIENTIST', 2), happy=2, trade=2, y=(0, 2, 2), c=(2, 1, 2),
         tc=[('TRADE', (300,)), ('GEOLOGY', (0, 500)), ('SPACE_STATIONS', (0, 1000))],
         pedia="From the ground it is hard to see at all: low rings of rock some forty kilometres across in the Adrar of "
               "Mauritania. From orbit it is a giant eye, and astronauts have long used it as a landmark. Geologists once "
               "took it for a crater; it is a worn-down dome of layered rock. Nearby, the caravan towns of Ouadane "
               "and Chinguetti keep manuscripts carried across the desert.",
         strat="Two caravan trade routes and gold for a desert city; geology and, much later, the view from orbit turn it "
               "into research. It draws few tourists."),
    dict(n='DALLOL', short='Dallol', gp=('SCIENTIST', 2), happy=1, trade=2, y=(0, 3, 1), c=(3, 1, 2),
         tc=[('SALT_PROCESSING', (300,)), ('CHEMISTRY', (0, 500)), ('ASTROBIOLOGY', (0, 700))],
         pedia="In the Danakil Depression, more than a hundred metres below sea level, hot springs stain the salt yellow, "
               "green and orange with sulphur and iron. The Afar have mined salt here for centuries: men cut it into slabs "
               "called amole, and camel caravans carry them up to the highlands, where the slabs once served as money. "
               "Scientists come to ask what life can survive in its acid pools.",
         strat="A hard place that pays: production and gold from the salt caravans, two trade routes, and research from "
               "chemistry and the search for life in extreme places."),
    dict(n='SOSSUSVLEI', short='Sossusvlei', gp=('ARTIST', 2), happy=3, trade=1, y=(0, 1, 2), c=(1, 0, 4),
         tc=[('PHOTOGRAPHY', (0, 0, 500)), ('ECOLOGY', (0, 500)), ('TOURISM', (1000,))],
         pedia="In the Namib, red star dunes more than three hundred metres high close round a white clay pan where the "
               "Tsauchab river runs out. The name joins a Nama word usually explained as dead end and the Afrikaans vlei, "
               "a marsh. In nearby Deadvlei black camel-thorn trees died centuries ago and never rotted. Fog from the "
               "Atlantic gives beetles and lizards their water, and photographers their dawn.",
         strat="Culture and happiness; photography makes it famous, ecology studies its fog-drinking life, and tourism "
               "brings gold."),
    dict(n='BAOBABS', short='Avenue of the Baobabs', gp=('PROPHET', 2), health=1, happy=3, trade=1, y=(2, 1, 1),
         c=(0, 0, 4), ty=[('GATHERING', (200,))],
         tc=[('ANIMISM', (0, 0, 500)), ('PHOTOGRAPHY', (0, 0, 300)), ('TOURISM', (700,))],
         pedia="Along a dirt road in Menabe, western Madagascar, a line of Grandidier's baobabs up to thirty metres tall "
               "stands over the rice fields, survivors of a forest cleared long ago. The Malagasy call the tree renala, "
               "mother of the forest. People of the nearby villages use its fruit, seeds and bark and guard the trees; in "
               "2007 the avenue was given legal protection.",
         strat="Food and health from the trees from the earliest days, culture from the spirits people see in them, and "
               "gold from visitors in the modern age."),
    dict(n='ZHANGJIAJIE', short='Zhangjiajie', gp=('ARTIST', 2), happy=3, trade=1, y=(1, 1, 3), c=(0, 0, 6),
         ts=[('AESTHETICS', 'ARTIST', 1)],
         tc=[('AESTHETICS', (0, 0, 300)), ('MOTION_PICTURES', (600,)), ('TOURISM', (1000,))],
         pedia="Over three thousand pillars of quartz sandstone rise from the forests of Wulingyuan in Hunan, many more "
               "than two hundred metres high. The Tujia and other peoples of the valleys farmed the narrow floors between "
               "them. In 1982 the area became China's first national forest park, and visitors found in it the misty "
               "mountains of classical Chinese landscape painting, made real.",
         strat="An artists' landmark: strong culture, an artist's post with Aesthetics, and gold from film-makers and "
               "tourists in the modern age."),
    dict(n='ZHANGYE_DANXIA', short='Zhangye Danxia', gp=('ARTIST', 2), happy=2, trade=2, y=(0, 2, 2), c=(2, 0, 3),
         tc=[('TRADE', (300,)), ('GEOLOGY', (0, 500)), ('TOURISM', (1000,))],
         pedia="Bands of red, orange, yellow and green sandstone ripple across the hills at the foot of the Qilian "
               "Mountains in Gansu, laid down over millions of years and then folded and worn into ridges. Below them runs "
               "the Hexi Corridor, the Silk Road's passage between China and Central Asia, where caravans rested at "
               "Zhangye. In the evening light, when the colours deepen, the hill paths fill with visitors.",
         strat="A Silk Road landmark: two trade routes and gold for a caravan city, research from geology, and gold from "
               "tourists later."),
    dict(n='KAILASH', short='Mt. Kailash', gp=('PROPHET', 4), happy=3, trade=1, y=(0, 2, 3), c=(0, 0, 8),
         th=[('MEDITATION', 2)],
         tc=[('MYSTICISM', (0, 0, 500)), ('MONOTHEISM', (0, 0, 500))],
         pedia="For Hindus it is the home of Shiva, for Buddhists the abode of Demchok, for Jains the place where the "
               "first tirthankara found release, and for followers of Bon the seat of their founder; Tibetans call it Gang "
               "Rinpoche, precious jewel of snows. Pilgrims walk the 52 kilometre kora around it, some prostrating the whole "
               "way. Nobody is known to have climbed it, and nobody is allowed to try.",
         strat="The great pilgrim mountain: the most culture and prophet points of any landmark, and more happiness with "
               "Meditation. Nobody climbs it and it earns no tourist gold."),
    dict(n='HA_LONG_BAY', short='Ha Long Bay', gp=('ARTIST', 2), happy=3, trade=2, y=(2, 0, 2), c=(2, 0, 3),
         ty=[('FISHING', (200,))],
         tc=[('CULTURAL_IDENTITY', (0, 0, 300)), ('TOURISM', (1000,))],
         pedia="About 1,600 limestone islets and pillars rise from the Gulf of Tonkin in northern Vietnam. The "
               "name means where the dragon descends: a legend tells that dragons sent from heaven spat out jewels that "
               "became the islands, a wall against invaders. Fishing families lived for generations in floating villages "
               "among them, and the sheltered water has served fleets in war and trade.",
         strat="A sheltered harbour: food from fishing, two trade routes and gold for a coastal city, and gold from "
               "tourists in the modern age."),
    dict(n='CHOCOLATE_HILLS', short='Chocolate Hills', gp=('PROPHET', 2), happy=3, trade=1, y=(1, 1, 2), c=(0, 0, 4),
         ty=[('AGRICULTURE', (200,))],
         tc=[('ORAL_TRADITION', (0, 0, 300)), ('TOURISM', (1000,))],
         pedia="More than twelve hundred grassy, almost identical cones cover the centre of Bohol in the Philippines. In "
               "the dry season the grass turns brown, which gave them their name. Boholanos tell of two giants who fought "
               "with rocks and sand for days and left without cleaning up, or of a giant whose tears for a lost love "
               "dried into hills. Rice grows in the hollows between them.",
         strat="Food from the rice fields between the hills, culture from the giants' stories, and gold once tourists "
               "come."),
    dict(n='HEAVEN_LAKE', short='Heaven Lake', gp=('PROPHET', 3), health=2, happy=3, trade=1, fresh=1, y=(1, 1, 2),
         c=(0, 0, 5), tc=[('CULTURAL_IDENTITY', (0, 0, 500)), ('VOLCANOLOGY', (0, 500)), ('TOURISM', (700,))],
         pedia="The crater lake on the summit of Paektu Mountain, which the Chinese call Changbai, lies on the border of "
               "China and North Korea. Many Koreans identify it with the mountain where Dangun, founder of the "
               "first kingdom, was born, and the Manchu told that their ancestor was born to a heavenly maiden bathing in a lake beneath "
               "it. Its great eruption of about 946 spread ash to Japan.",
         strat="Gives the city fresh water and health from the crater lake, culture and prophet points from a mountain "
               "two peoples call their birthplace, and research from volcanology."),
    dict(n='BUNGLE_BUNGLE', short='Bungle Bungle', gp=('PROPHET', 2), happy=3, trade=1, y=(0, 2, 2), c=(0, 1, 4),
         tc=[('ANIMISM', (0, 0, 500)), ('VERTICAL_FLIGHT', (700,)), ('TOURISM', (700,))],
         pedia="For the Gija and Jaru people the range is Purnululu, and the gorges between its domes hold their stories "
               "and rock art. The sandstone beehives are striped orange with iron and dark grey with living "
               "cyanobacteria. Stockmen ran cattle in the Kimberley for a century, but most Australians first saw the "
               "range in a television documentary in 1983, and it became a national park in 1987.",
         strat="Culture from the Dreaming stories of the range; scenic flights and tourism bring gold in the modern "
               "age."),
    dict(n='TWELVE_APOSTLES', short='Twelve Apostles', gp=('ARTIST', 2), happy=3, trade=1, y=(1, 0, 3), c=(2, 0, 3),
         ty=[('FISHING', (200,))],
         tc=[('PHOTOGRAPHY', (0, 0, 300)), ('TOURISM', (1000,))],
         pedia="Limestone stacks stand in the surf off the Port Campbell coast of Victoria, cut from the cliffs by the "
               "Southern Ocean. There were never twelve: they were called the Sow and Piglets until a grander name was "
               "chosen for visitors in the 1920s, and one of them fell in 2005. This is Eastern Maar country, and the "
               "wild coast around it wrecked many sailing ships, the Loch Ard among them.",
         strat="A coastal landmark with food from the sea, gold and culture; the stacks are made for photographs and "
               "tourists."),
    dict(n='EREBUS', short='Mt. Erebus', gp=('SCIENTIST', 3), happy=1, trade=0, y=(0, 2, 1), c=(0, 2, 2),
         tc=[('GEOLOGY', (0, 500)), ('VOLCANOLOGY', (0, 700)), ('ASTROBIOLOGY', (0, 500))],
         pedia="The southernmost active volcano on Earth rises 3,794 metres over Ross Island in Antarctica and keeps one "
               "of the world's few long-lived lava lakes in its crater. James Clark Ross named it in 1841 after his ship, "
               "and members of Shackleton's expedition first climbed it in 1908. Scientists from the nearby stations "
               "study its lava, its gases and the warm ice caves on its flanks.",
         strat="A scientists' mountain: little culture or happiness, but research that keeps growing with geology, "
               "volcanology and the study of life in extreme places."),
    dict(n='GREAT_BLUE_HOLE', short='Great Blue Hole', gp=('SCIENTIST', 2), happy=3, trade=1, y=(1, 0, 3), c=(2, 1, 2),
         ty=[('FISHING', (200,))],
         tc=[('DEEP_SEA_EXPLORATION', (0, 700)), ('EXTREME_SPORTS', (700,)), ('TOURISM', (1000,))],
         pedia="A dark blue circle about three hundred metres across and over a hundred metres deep sits in "
               "Lighthouse Reef, off Belize. In the ice ages, when the sea was low, a limestone cave on dry land "
               "lost its roof; the rising sea then filled it, and divers find stalactites far below the surface. Jacques Cousteau made it famous in "
               "1971; divers and fishermen now live from it.",
         strat="Food from the reef, research from deep-sea exploration, and gold from divers and tourists in the modern "
               "age."),
]

# ----------------------------------------------------------------------------------------------------------
# 18 space "Wonder of Nature" buildings: body -> map categories and colony core (see notes_AB.md section 3).
BODY = {
    'Moon': (['MAPCATEGORY_LUNAR'], 'BUILDING_SPACE_COLONY_LUNAR_BASE'),
    'Mars': (['MAPCATEGORY_MARTIAN'], 'BUILDING_SPACE_COLONY_MARTIAN'),
    'Venus': (['MAPCATEGORY_VENUSIAN'], 'BUILDING_SPACE_COLONY_VENUS'),
    'Titan': (['MAPCATEGORY_TITANIC'], 'BUILDING_SPACE_COLONY_TITAN_BASE'),
    'Mercury': (['MAPCATEGORY_SOLAR_SYSTEM'], 'BUILDING_SPACE_COLONY_DEEP_SPACE'),
    'Jovian': (['MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM'], 'BUILDING_SPACE_COLONY_DEEP_SPACE'),
    'Outer': (['MAPCATEGORY_SOLAR_SYSTEM'], 'BUILDING_SPACE_COLONY_DEEP_SPACE'),
}
# r = research, cu = culture, g = gold, happy, health, tour = tourism per turn, gp = great person points,
# spec = specialist slot, rmod = research percent, prod = production
SPACE = [
    dict(n='TYCHO', short='Tycho Crater', body='Moon', tech='LUNAR_TOURISM', r=8, cu=14, g=4, happy=2, tour=8,
         gp=('ARTIST', 2), adv='CULTURE',
         pedia="Tycho's rays can be seen from Earth with the naked eye at full Moon: streaks of pale rock thrown out by the "
               "impact that made the crater, roughly a hundred million years ago. In 1968 the Surveyor 7 lander set down "
               "on its ejecta just north of the crater. For lunar settlers the bright young crater with its sharp central peak is the Moon's "
               "postcard, and a newcomer's first outing.",
         strat="A lunar city's showpiece: culture, happiness and some gold from visitors, with artist points."),
    dict(n='SHACKLETON', short='Shackleton Crater', body='Moon', tech='LUNAR_COLONIZATION', r=14, cu=8, happy=1, health=1,
         tour=4, gp=('SCIENTIST', 2), adv='SCIENCE',
         pedia="Shackleton Crater, about 21 kilometres across, sits almost exactly on the Moon's south pole. Its floor "
               "has probably not seen sunlight for billions of years and may hold water ice: orbiters have measured signs of it, "
               "but nobody has dug there yet. Parts of its rim are lit nearly all the time. Lunar settlers value it for "
               "water, for steady solar power and for the long shadows.",
         strat="The first lunar landmark: research and scientist points, and a little health from the ice of the "
               "shadowed floor."),
    dict(n='CALORIS', short='Caloris Basin', body='Mercury', tech='THERMAL_NEGATION', r=22, cu=14, happy=2, tour=6,
         rmod=5, adv='SCIENCE',
         pedia="Caloris Basin, about 1,550 kilometres across, is one of the largest impact basins in the Solar System. It "
               "lies at one of Mercury's two hot poles, which face the Sun when the planet is nearest to it - hence the "
               "Latin name, heat. The impact seems to have shattered the ground on the far side of the planet. Settlers "
               "study it, but never stand in it at noon.",
         strat="Research for a Mercury colony, with a small boost to all its science once heat rejection makes the basin "
               "safe to work in."),
    dict(n='MAXWELL_MONTES', short='Maxwell Montes', body='Venus', tech='LEVITATION', r=14, cu=10, happy=1, tour=4,
         rmod=5, adv='SCIENCE',
         pedia="The highest mountains on Venus rise about eleven kilometres above the planet's mean level. Radar shows "
               "their summits unusually bright, which many scientists explain as a frost of metal compounds settling in "
               "the slightly cooler heights. Known only by radar through the clouds, they are named after James Clerk "
               "Maxwell, the only Venus feature named after a man, and they are the coolest ground on a burning world.",
         strat="Research for a Venus colony, with a small boost to all its science; the cooler highlands are where "
               "surface probes last longest."),
    dict(n='OLYMPUS_MONS', short='Olympus Mons', body='Mars', tech='PLANETARY_COLONIZATION', r=10, cu=12, happy=2,
         tour=6, spec=('ARTIST', 1), adv='CULTURE',
         pedia="The tallest volcano known in the Solar System rises more than twenty kilometres above the Martian plains "
               "and spreads about six hundred kilometres wide; cliffs up to eight kilometres high ring its base. Its "
               "slopes are so gentle that a walker would hardly notice the climb. Mariner 9 mapped it in 1971 as a "
               "global dust storm cleared. For Martian settlers it is the edge of the sky.",
         strat="The first Martian landmark: culture, happiness and an artist's post for a young colony."),
    dict(n='VALLES_MARINERIS', short='Valles Marineris', body='Mars', tech='PLANETARY_EXTRACTION', r=16, cu=8, happy=1,
         tour=4, spec=('SCIENTIST', 1), adv='SCIENCE',
         pedia="A system of canyons more than four thousand kilometres long and up to seven kilometres deep cuts across "
               "the face of Mars, long enough to cross North America. Named for Mariner 9, which revealed it in 1971, it "
               "is a crack in the crust widened by collapse and landslides rather than carved by one river. Its walls "
               "expose kilometres of layered rock, the best history book on the planet.",
         strat="Research and a scientist's post: the canyon walls are Mars's geological archive."),
    dict(n='GREAT_RED_SPOT', short='Great Red Spot', body='Jovian', tech='DEEP_SPACE_COLONIES', r=18, cu=14, happy=2,
         tour=8, gp=('SCIENTIST', 2), adv='SCIENCE',
         pedia="A storm wider than the Earth has turned in Jupiter's southern clouds for at least 190 years, and perhaps "
               "since the 1660s, when a spot was seen there; nobody can be sure it is the same storm. Since the 1880s it "
               "has shrunk to less than half its old length, and nobody knows how long it will last. Jovian settlers "
               "measure it daily, as farmers watch the weather.",
         strat="Research and scientist points for a Jovian colony, and a sight that lifts spirits and draws visitors."),
    dict(n='LOKI_PATERA', short='Loki Patera', body='Jovian', tech='SHIELDING', r=20, cu=12, happy=1, tour=6, prod=4,
         adv='SCIENCE',
         pedia="Loki Patera, a dark horseshoe of lava some two hundred kilometres across, is the most powerful volcano on "
               "Io, perhaps a lava lake whose crust founders and sinks in waves every year or two. Io's volcanoes were found "
               "in 1979, when Linda Morabito saw a plume on a Voyager image. Settlers who brave Io's radiation come for "
               "the heat, the sulphur and the most active ground in the Solar System.",
         strat="Research and a little production from the heat of the lava; only with radiation shielding can people "
               "work beside it."),
    dict(n='CONAMARA_CHAOS', short='Conamara Chaos', body='Jovian', tech='SUBTERRANEAN_EXPLORATION', r=26, cu=12,
         happy=2, tour=6, spec=('SCIENTIST', 1), rmod=5, adv='SCIENCE',
         pedia="On Europa's ice shell, Conamara Chaos is a jumble of crustal rafts, some kilometres across, broken apart, "
               "turned and frozen again in darker, reddish ice. Most scientists read it as a place where warmth or water "
               "from below softened the shell. The ocean under Europa's ice is inferred from magnetic measurements and "
               "has not yet been seen. For settlers it is the nearest door to that ocean.",
         strat="A strong research landmark with a scientist's post, at its best once drilling into the ice is "
               "possible."),
    dict(n='VALHALLA', short='Valhalla Basin', body='Jovian', tech='DEEP_SPACE_COLONIES', r=14, cu=16, happy=2, tour=6,
         gp=('ARTIST', 2), adv='CULTURE',
         pedia="Valhalla is the largest multi-ring impact structure known: a bright central plain some six hundred "
               "kilometres across, ringed by ridges and troughs; the whole structure spans about 3,800 kilometres. Callisto's "
               "ancient ice crust rang like a struck bell and froze that way. Callisto lies outside the worst of "
               "Jupiter's radiation, so it is where Jovian settlers can best live and look.",
         strat="Culture and artist points for a Callisto colony, the calmest home in the Jovian system."),
    dict(n='SATURN_HEXAGON', short="Saturn's Hexagon", body='Jovian', tech='WEATHER_CONTROL', r=22, cu=22, happy=3,
         tour=10, gp=('ARTIST', 2), adv='CULTURE',
         pedia="Around Saturn's north pole a jet stream runs in a six-sided path, each side longer than the Earth is wide, "
               "with a vortex at its centre. Voyager images of 1980-81 showed it; Cassini watched its colour change from blue to "
               "gold with the seasons. Spinning tanks of fluid in laboratories can make similar shapes; why Saturn keeps "
               "this one so steady is still argued. Settlers watch it from above.",
         strat="Culture, research and happiness in equal measure for a Saturn colony, with artist points and many "
               "visitors."),
    dict(n='SHANGRI_LA', short='Shangri-La', body='Titan', tech='ABYSS_COLONIZATION', r=16, cu=18, happy=3, tour=8,
         adv='CULTURE',
         pedia="Shangri-La is a dark plain on Titan crossed by long, straight dunes about a hundred metres high, made not "
               "of quartz but probably of grains of frozen organic material driven by Titan's winds. The Huygens probe landed "
               "near its edge in 2005, on damp ground strewn with pebbles of ice. For Titan's settlers the dunes are open "
               "country under an orange sky, and what makes the sand is still unknown.",
         strat="Culture and happiness for a Titan colony, with research from its strange sands."),
    dict(n='TIGER_STRIPES', short='Tiger Stripes', body='Jovian', tech='SMART_DUST', r=22, cu=10, happy=1, tour=4,
         spec=('SCIENTIST', 1), adv='SCIENCE',
         pedia="Four parallel fractures near the south pole of Enceladus, each about 130 kilometres long, vent jets of "
               "water vapour and ice grains that feed one of Saturn's rings. Cassini found the plumes in 2005 and later "
               "flew through them, tasting salt, silica and organic molecules from an ocean beneath the ice. For settlers "
               "on this small white moon the stripes are a water supply and a window.",
         strat="Research and a scientist's post: clouds of tiny sensors sample the ocean that the plumes bring up."),
    dict(n='WUNDA', short='Wunda Crater', body='Jovian', tech='DEEP_SPACE_COLONIES', r=16, cu=12, happy=2, tour=6,
         adv='SCIENCE',
         pedia="Wunda is a dark crater about 130 kilometres across near Umbriel's equator, with a bright ring on its floor "
               "that Voyager 2 photographed in 1986 and nobody has explained since. Umbriel is the darkest of Uranus's "
               "large moons, and its features are named after dark spirits; Wunda is one from Aboriginal Australian "
               "tradition. For the few settlers here the bright ring is a lamp in the gloom.",
         strat="A modest mix of research, culture and happiness for an Umbriel outpost."),
    dict(n='GREAT_DARK_SPOT', short='Great Dark Spot', body='Jovian', tech='PHOTONIC_SATELLITES', r=22, cu=16, happy=2,
         tour=6, gp=('SCIENTIST', 2), adv='SCIENCE',
         pedia="Voyager 2 found a dark storm the size of the Earth in Neptune's southern clouds in 1989, with bright "
               "methane clouds trailing it like companions. When the Hubble telescope looked in 1994 it was gone, and "
               "other dark spots have formed and faded since. A spot on Neptune is weather, not a landmark that stays: "
               "settlers watch for each new storm from orbit and give it a name.",
         strat="Research and scientist points for a Neptune colony; satellites keep watch on the storms that come and "
               "go."),
    dict(n='TRITON_GEYSERS', short='Geysers of Triton', body='Jovian', tech='KUIPER_BELT_EXPLORATION', r=20, cu=12,
         happy=2, tour=6, rmod=5, adv='SCIENCE',
         pedia="Voyager 2 saw dark plumes rising some eight kilometres above Triton's southern ice cap in 1989, leaving "
               "dark streaks downwind across pink nitrogen frost. Many scientists think sunlight warms dark material under "
               "clear nitrogen ice until gas bursts out; others suspect heat from within. Triton orbits Neptune backwards "
               "and was probably captured from the Kuiper belt. Its seasons last decades, and settlers wait out the long winters for the plumes.",
         strat="Research for a Triton colony, with a small boost to all its science: a captured Kuiper body is a sample "
               "of the outer dark."),
    dict(n='HALLEY', short="Halley's Comet", body='Outer', tech='ASTROGATION_CONSTELLATION', r=14, cu=18, g=6, happy=3,
         tour=8, gp=('ARTIST', 2), adv='CULTURE',
         pedia="Halley's Comet returns about every 76 years. Chinese astronomers recorded it in 240 BC, the Bayeux "
               "Tapestry shows it over England in 1066, and Edmond Halley predicted its return of 1758, the first time a "
               "comet was shown to come back. In 1986 the Giotto probe photographed its dark nucleus, about fifteen "
               "kilometres long. Out in the cold it is a slow, dark wanderer, and outer settlers keep its calendar.",
         strat="The most storied object in the sky: culture, happiness, gold and artist points for a deep-space "
               "colony."),
    dict(n='ARROKOTH', short='Arrokoth', body='Outer', tech='COSMIC_PERSPECTIVE', r=34, cu=24, happy=3, tour=10,
         spec=('SCIENTIST', 1), rmod=10, adv='SCIENCE',
         pedia="Arrokoth is two lumps of reddish ice joined at a neck, about 36 kilometres long, that came together so "
               "gently billions of years ago that neither broke. New Horizons flew past it on the first day of 2019, the "
               "most distant world ever visited. Its name comes from the Powhatan language and means sky. Untouched "
               "since the planets formed, it is the oldest record a settler can stand on.",
         strat="A late, strong research landmark with a scientist's post and a boost to all science: a pristine sample "
               "of how the planets began."),
]

# ----------------------------------------------------------------------------------------------------------
# The generic line (7). feats: 'earth' = 22 old + reef variants + 28 new; 'space18' = all 18; 'space_solid' = the 15
# on solid ground (no rover drives on a cloud top: Great Red Spot, Saturn's Hexagon, Great Dark Spot left out).
SPACE_CATS = ['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC',
              'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_SOLAR_SYSTEM']
GAS_STORMS = ['GREAT_RED_SPOT', 'SATURN_HEXAGON', 'GREAT_DARK_SPOT']
GENERIC = [
    dict(n='PILGRIMS_REST', name="Pilgrims' Rest", tech='MEDITATION', feats='earth', adv='CULTURE', happy=1, c=(1, 0, 2),
         gp=('PROPHET', 1), flav=[('FLAVOR_CULTURE', 3), ('FLAVOR_RELIGION', 2)],
         pedia="Wherever a mountain, a spring or a rock was holy, people walked to it, and someone along the way gave them "
               "a roof. The monasteries on the pilgrim circuit around Kailash, the pilgrim lodges at the foot of Mount "
               "Fuji, the rest houses on the roads to sacred lakes and springs: the pilgrims' rest is one of the oldest "
               "kinds of guest house. It brought news, coins and stories from far away into small places, and gave the "
               "people who lived beside a wonder a reason, and a way, to share it.",
         strat="Build it in any city with a natural wonder in its radius: cheap happiness, a little gold and culture, "
               "and prophet points. Pilgrims keep coming, so it never goes out of date."),
    dict(n='LANDSCAPE_PAINTERS_COLONY', name="Landscape Painters' Colony", tech='OIL_PAINTING', feats='earth',
         adv='CULTURE', c=(0, 0, 3), spec=('ARTIST', 1), tc=[('ROMANTICISM', (0, 0, 200))],
         flav=[('FLAVOR_CULTURE', 4)],
         pedia="Painters went out to wild places long before photography. Chinese masters walked the mountains they "
               "would later paint in ink, and European painters of the 1400s were already putting real Alpine peaks into "
               "their backgrounds. In the 1800s whole colonies of artists grew up near striking country: Barbizon beside "
               "the forest of Fontainebleau, the Hudson River painters in the Catskills. Thomas Moran's pictures of "
               "Yellowstone helped persuade the United States Congress to protect it in 1872.",
         strat="Culture and an artist's post for a city near a natural wonder, with more culture once Romanticism turns "
               "wild places into the great subject of art."),
    dict(n='SCENIC_RAILWAY', name='Scenic Railway', tech='RAILROAD', feats='earth', adv='ECONOMY',
         happy=1, c=(3, 0, 1), tour=3, flav=[('FLAVOR_GOLD', 3), ('FLAVOR_GROWTH', 2)],
         pedia="In the age of steam, railways began to climb not to mines or markets but to views. The Mount Washington "
               "Cog Railway reached its summit in 1869 and the Vitznau-Rigi line above Lake Lucerne opened in 1871; soon "
               "trains crawled up gorges, over viaducts and through tunnels built for nothing but the pleasure of looking "
               "out of the window. They brought city people to wild places in comfort and safety, and made the wonders of "
               "nature a holiday for ordinary families.",
         strat="Gold, happiness and tourism for a city near a natural wonder, from the age of steam on; visitors "
               "still ride the old lines long after faster ways exist."),
    dict(n='VISITOR_CENTRE', name='Visitor Centre', tech='TOURISM', feats='earth', adv='ECONOMY', happy=1, c=(3, 0, 3),
         tour=6, edu=2, flav=[('FLAVOR_GOLD', 3), ('FLAVOR_CULTURE', 3)],
         pedia="When mass tourism reached the great natural places in the twentieth century, park services learned that "
               "crowds needed guiding as much as wild places needed guarding. The visitor centre - an exhibition hall, a "
               "ranger's desk, maps, talks and car parks set a little back from the view - became the front door of "
               "national parks around the world. It explains what people are about to see, tells them how not to harm it, "
               "and sends them home knowing a little more than when they came.",
         strat="Gold, culture and tourism for a city near a natural wonder, plus a little education from its exhibits; "
               "best where the landmark's own tourism income is already high."),
    dict(n='FIELD_RESEARCH_STATION', name='Field Research Station', tech='ECOLOGICAL_ENGINEERING', feats='earth',
         adv='SCIENCE', c=(-2, 5, 0), spec=('SCIENTIST', 1), edu=4, flav=[('FLAVOR_SCIENCE', 4)],
         pedia="Much of the most valuable field science of the late twentieth century came from small huts and bunkhouses "
               "far from any university: the camp on a Galapagos islet where the same finches were measured for decades, "
               "research stations on glaciers, volcano observatories, forest plots where every tree is counted each year. "
               "Joined to the world by satellite links and automatic sensors, a field station beside a natural wonder "
               "turns it into a laboratory that never closes, and its long records show how the planet is changing.",
         strat="Research, a scientist's post and education for a city near a natural wonder; it costs a little gold to "
               "run."),
    dict(n='ROVER_TRAIL', name='Rover Trail', tech='LUNAR_TOURISM', feats='space_solid', adv='CULTURE', happy=2,
         c=(6, 0, 8), tour=6, flav=[('FLAVOR_CULTURE', 4), ('FLAVOR_GOLD', 3)],
         pedia="The first wheeled visitors to other worlds were robots - Lunokhod 1 on the Moon in 1970, Sojourner on Mars "
               "in 1997, then Spirit, Opportunity, Curiosity, China's Yutu rovers, Zhurong and Perseverance - while astronauts drove Lunar "
               "Roving Vehicles in 1971 and 1972. Once settlements exist, the same idea becomes a road: beacons, charging "
               "points and pressurised shelters leading from a colony to its nearest natural wonder - or, for a habitat "
               "in orbit, a landing pad and remote-driven rovers - so that people can go out, look and come home safely.",
         strat="Culture, gold, happiness and tourism for a surface colony or an orbiting habitat with a natural wonder "
               "on solid ground in its radius (not the storms of the giant planets)."),
    dict(n='PLANETARY_PARK', name='Planetary Park', tech='GAIA_ECOLOGY', feats='space18', adv='CULTURE', happy=3,
         health=1, c=(0, 6, 16), tour=8, flav=[('FLAVOR_CULTURE', 5), ('FLAVOR_SCIENCE', 2)],
         pedia="Protecting a landscape for its own sake began with the Yosemite Grant of 1864 and Yellowstone, the "
               "first national park, in 1872, and grew into parks on every continent. The Outer Space Treaty of 1967 already asks nations to avoid harmful "
               "contamination of other worlds, and in 2004 Charles Cockell and Gerda Horneck proposed a system of "
               "planetary parks for Mars. A planetary park makes the idea law in a settled Solar System: mining, building "
               "and traffic are kept away from one great natural feature, so that it stays as the first explorers found it.",
         strat="Culture, happiness, health, research and tourism for any space colony with one of the Solar System's "
               "natural wonders in its radius."),
]

# ----------------------------------------------------------------------------------------------------------
# cost helpers
X = dict((t[5:], v['x']) for t, v in REFS['techs'].items())


def earth_cost(tech):
    return REFS['cost_base'][str(X[tech])] if str(X[tech]) in REFS['cost_base'] else REFS['cost_base'][X[tech]]


ERA_COST = {  # FutureBuildings house style for ordinary space buildings (ROUND3_GUIDE): (x0, x1, lo, hi)
    'Nanotech': (99, 109, 4500, 5900), 'Transhuman': (110, 122, 5900, 8800), 'Stellar': (123, 137, 10800, 15200)}


def space_cost(tech):
    x = X[tech]
    for era, (x0, x1, lo, hi) in ERA_COST.items():
        if x0 <= x <= x1:
            v = lo + (hi - lo) * (x - x0) / float(x1 - x0)
            return int(round(v / 100.0)) * 100 + 55
    raise ValueError(tech)


# ----------------------------------------------------------------------------------------------------------
# XML writer
def el(tag, val, ind):
    t = '\t' * ind
    if isinstance(val, list):
        out = [t + '<%s>' % tag]
        for k, v in val:
            out += el(k, v, ind + 1)
        out.append(t + '</%s>' % tag)
        return out
    return [t + '<%s>%s</%s>' % (tag, val, tag)]


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def poslist(tag, child, vals):
    return (tag, [(child, v) for v in trim(vals)])


def tech_yields(ty):
    return ('TechYieldChanges', [('TechYieldChange', [('PrereqTech', 'TECH_' + t), poslist('TechYield', 'iYield', v)])
                                 for t, v in ty])


def tech_comm(tc):
    return ('TechCommerceChanges', [('TechCommerceChange', [('TechType', 'TECH_' + t),
                                                            poslist('CommercePercents', 'iCommercePercent', v)])
                                    for t, v in tc])


def feat_list(feats):
    return ('PrereqOrFeature', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in feats])


def specs(tag, inner, cnt, pairs):
    return (tag, [(inner, [('SpecialistType', 'SPECIALIST_' + s), (cnt, n)]) for s, n in pairs])


def flavors(pairs):
    return ('Flavors', [('Flavor', [('FlavorType', f), ('iFlavor', n)]) for f, n in pairs])


def props(tour=0, edu=0):
    src = []
    if tour:
        src.append(('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                       ('PropertyType', 'PROPERTY_TOURISM'), ('iAmountPerTurn', tour)]))
    if edu:
        src.append(('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                       ('PropertyType', 'PROPERTY_EDUCATION'), ('iAmountPerTurn', edu)]))
    return ('PropertyManipulators', src)


def head(t, adv):
    return [('Type', t), ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
            ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', 'ADVISOR_' + adv), ('ArtDefineTag', 'ART_DEF_' + t)]


def cost_block(cost, hurry, conquest):
    return [('iCost', cost), ('iCostSizeModifier', 1), ('iCostCountModifier', 1), ('iCostMaterialsModifier', 1),
            ('iCostComplexityModifier', 1), ('iHurryCostModifier', hurry), ('iConquestProb', conquest)]


def earth_entry(d):
    t = 'BUILDING_HZ_WONDER_OF_NATURE_' + d['n']
    e = head(t, 'CULTURE')
    e.insert(1, ('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    e += [('PrereqTech', 'TECH_LANGUAGE'), feat_list([nw(d['n'])])]
    if d.get('fresh'):
        e.append(('bProvidesFreshWater', 1))
    e += [('GreatPeopleUnitType', 'UNIT_' + d['gp'][0]), ('iGreatPeopleRateChange', d['gp'][1])]
    e += cost_block(10, 100, 70)
    if d.get('health'):
        e.append(('iHealth', d['health']))
    e.append(('iHappiness', d['happy']))
    if d.get('trade'):
        e.append(('iTradeRoutes', d['trade']))
    if d.get('defense'):
        e.append(('iDefense', d['defense']))
    e.append(('iAsset', 4))
    e.append(poslist('YieldChanges', 'iYield', d['y']))
    e.append(poslist('CommerceChanges', 'iCommerce', d['c']))
    if d.get('ty'):
        e.append(tech_yields(d['ty']))
    e.append(tech_comm(d['tc']))
    if d.get('th'):
        e.append(('TechHappinessChanges', [('TechHappinessChange', [('PrereqTech', 'TECH_' + a), ('iHappiness', b)])
                                           for a, b in d['th']]))
    if d.get('thl'):
        e.append(('TechHealthChanges', [('TechHealthChange', [('PrereqTech', 'TECH_' + a), ('iHealth', b)])
                                        for a, b in d['thl']]))
    if d.get('ts'):
        e.append(('TechSpecialistChanges', [('TechSpecialistChange', [
            ('PrereqTech', 'TECH_' + a), specs('SpecialistCounts', 'SpecialistCount', 'iSpecialistCount', [(s, n)])[0:2]])
            for a, s, n in d['ts']]))
    if d.get('fs'):
        e.append(specs('FreeSpecialistCounts', 'FreeSpecialistCount', 'iFreeSpecialistCount', d['fs']))
    e.append(tourism3())
    fl = {'PROPHET': [('FLAVOR_CULTURE', 4), ('FLAVOR_RELIGION', 2)], 'SCIENTIST': [('FLAVOR_CULTURE', 3), ('FLAVOR_SCIENCE', 3)],
          'ARTIST': [('FLAVOR_CULTURE', 5)]}[d['gp'][0]]
    e.append(flavors(fl))
    return t, e


def space_entry(d):
    t = 'BUILDING_HZ_WONDER_OF_NATURE_' + d['n']
    cats, core = BODY[d['body']]
    e = head(t, d['adv'])
    e += [('PrereqTech', 'TECH_' + d['tech'])]
    e += cost_block(space_cost(d['tech']), 10000, 66)
    e += [('MapCategoryTypes', [('MapCategoryType', c) for c in cats]), feat_list([nw(d['n'])]),
          ('PrereqInCityBuildings', [('BuildingType', core)])]
    if d.get('gp'):
        e += [('GreatPeopleUnitType', 'UNIT_' + d['gp'][0]), ('iGreatPeopleRateChange', d['gp'][1])]
    if d.get('health'):
        e.append(('iHealth', d['health']))
    e.append(('iHappiness', d['happy']))
    e += [('iAsset', 6), ('fVisibilityPriority', 1)]
    if d.get('prod'):
        e.append(poslist('YieldChanges', 'iYield', (0, d['prod'], 0)))
    e.append(poslist('CommerceChanges', 'iCommerce', (d.get('g', 0), d['r'], d['cu'], 0)))
    if d.get('rmod'):
        e.append(poslist('CommerceModifiers', 'iCommerce', (0, d['rmod'], 0, 0)))
    if d.get('spec'):
        e.append(specs('SpecialistCounts', 'SpecialistCount', 'iSpecialistCount', [d['spec']]))
    e.append(props(tour=d['tour']))
    e.append(flavors([('FLAVOR_SCIENCE', 7), ('FLAVOR_CULTURE', 4)] if d['adv'] == 'SCIENCE'
                     else [('FLAVOR_CULTURE', 7), ('FLAVOR_SCIENCE', 4)]))
    return t, e


def generic_feats(kind):
    if kind == 'earth':
        return ['FEATURE_PLATY_' + f for f in OLD_FEATURES] + REEF_VARIANTS + [nw(d['n']) for d in EARTH]
    if kind == 'space18':
        return [nw(d['n']) for d in SPACE]
    if kind == 'space_solid':
        return [nw(d['n']) for d in SPACE if d['n'] not in GAS_STORMS]
    raise ValueError(kind)


def generic_entry(d):
    t = 'BUILDING_HZ_' + d['n']
    space = d['feats'] != 'earth'
    e = head(t, d['adv'])
    e += [('PrereqTech', 'TECH_' + d['tech'])]
    if d.get('obsolete'):
        e.append(('ObsoleteTech', 'TECH_' + d['obsolete']))
    if space:
        e += cost_block(space_cost(d['tech']), 10000, 66)
        e.append(('MapCategoryTypes', [('MapCategoryType', c) for c in SPACE_CATS]))
    else:
        e += cost_block(earth_cost(d["tech"]), 100, 30)
        e.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    e.append(feat_list(generic_feats(d['feats'])))
    if d.get('gp'):
        e += [('GreatPeopleUnitType', 'UNIT_' + d['gp'][0]), ('iGreatPeopleRateChange', d['gp'][1])]
    if d.get('health'):
        e.append(('iHealth', d['health']))
    if d.get('happy'):
        e.append(('iHappiness', d['happy']))
    if space:
        e += [('iAsset', 6), ('fVisibilityPriority', 1)]
    e.append(poslist('CommerceChanges', 'iCommerce', d['c']))
    if d.get('tc'):
        e.append(tech_comm(d['tc']))
    if d.get('spec'):
        e.append(specs('SpecialistCounts', 'SpecialistCount', 'iSpecialistCount', [d['spec']]))
    if d.get('tour') or d.get('edu'):
        e.append(props(tour=d.get('tour', 0), edu=d.get('edu', 0)))
    e.append(flavors(d['flav']))
    return t, e


# ----------------------------------------------------------------------------------------------------------
def esc(s):
    assert all(ord(ch) < 128 for ch in s), s
    assert not any(ch in s for ch in '<>&%'), s
    return s


def main():
    entries, texts = [], []
    for d in EARTH:
        t, e = earth_entry(d)
        entries.append(e)
        texts.append((t, 'Wonder of Nature (%s)' % d['short'], d['pedia'], d['strat']))
    for d in SPACE:
        t, e = space_entry(d)
        entries.append(e)
        texts.append((t, 'Wonder of Nature (%s)' % d['short'], d['pedia'], d['strat']))
    for d in GENERIC:
        t, e = generic_entry(d)
        entries.append(e)
        texts.append((t, d['name'], d['pedia'], d['strat']))

    lines = ["<?xml version='1.0' encoding='UTF-8'?>",
             '<!-- Horizons module, batch AB (round 6 "Atlas"): a Wonder of Nature building for each of the 46 new natural '
             'wonders, and the landmark line any city beside a natural wonder can build. Generated by HorizonsDev\\staging'
             '\\AB\\_work\\gen_ab.py - edit the table there, not this file. -->',
             '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in entries:
        lines += el('BuildingInfo', e, 2)
    lines += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    p = os.path.join(AB, 'Modules', 'Horizons', 'Horizons_AB_CIV4BuildingInfos.xml')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\r\n').write('\n'.join(lines))

    tl = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for t, name, pedia, strat in texts:
        for key, val in (('TXT_KEY_' + t, name), ('TXT_KEY_' + t + '_PEDIA', pedia), ('TXT_KEY_' + t + '_STRATEGY', strat)):
            tl += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % key, '\t\t<English>%s</English>' % esc(val), '\t</TEXT>']
    tl += ['</Civ4GameText>', '']
    p = os.path.join(AB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AB_CIV4GameText.xml')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\r\n').write('\n'.join(tl))

    # art requests
    art = ['id\tkind\tsubject\tbrief']
    for d in EARTH + SPACE:
        n = d['n'].lower()
        art.append('hz_wonder_of_nature_%s\ticon\t= hz_nw_%s\tAlias: the button of the natural wonder itself '
                   '(hz_nw_%s), reused unchanged; nothing to paint.' % (n, n, n))
    for d in GENERIC:
        art.append('hz_%s\ticon\t%s\t%s' % (d['n'].lower(), ART[d['n']][0], ART[d['n']][1]))
    open(os.path.join(AB, 'art_AB.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(art) + '\n')

    for t, name, pedia, strat in texts:
        print('%-52s %-38s pedia %3d words  strat %2d words' % (t, name, len(pedia.split()), len(strat.split())))
    print('buildings: %d' % len(entries))


ART = {
    'PILGRIMS_REST': ("stone guest house, walking staffs",
                      "A low whitewashed stone guest house with a wide doorway and a lantern, three wooden walking staffs "
                      "leaning by the door, and a snowy sacred peak rising behind it. Warm lamp-light against a cool dusk "
                      "sky; one strong silhouette, readable at 64 px, no text."),
    'LANDSCAPE_PAINTERS_COLONY': ("easel before dramatic waterfall",
                                  "A wooden field easel holding a half-finished landscape canvas, a palette hooked on it, "
                                  "set on a grassy ledge in front of a tall waterfall between cliffs. Warm golden light, "
                                  "the canvas echoing the real view; no text."),
    'SCENIC_RAILWAY': ("small train on viaduct",
                       "A small red steam train with a plume of white smoke crossing a high curved stone viaduct over a "
                       "deep green gorge, mountain peaks behind. Bright clear daylight; strong diagonal composition, "
                       "readable at 64 px; no text."),
    'VISITOR_CENTRE': ("timber visitor hall, overlook",
                       "A low modern timber-and-glass hall with a broad roof, a flagpole and a large information board "
                       "with a stylised map, set at the edge of a cliff overlook with a canyon view beyond. Earthy wood "
                       "browns, sky blue, park green; no text."),
    'FIELD_RESEARCH_STATION': ("field hut with instruments",
                               "A small prefabricated field hut on stilts with a satellite dish, a solar panel and a "
                               "weather mast with a spinning anemometer, a ring of instrument posts in the grass, and a "
                               "glacier-capped volcano in the distance. Cool clear colours, a lit window; no text."),
    'ROVER_TRAIL': ("rover tracks toward crater",
                    "Twin wheel tracks running across grey lunar dust past small glowing beacon posts toward a bright "
                    "crater rim, a six-wheeled pressurised rover with lit windows on the trail, black sky with the blue "
                    "Earth low on the horizon. No text."),
    'PLANETARY_PARK': ("ringed boundary around Martian volcano",
                       "A vast Martian shield volcano under a butterscotch sky, encircled by a thin ring of small white "
                       "boundary markers glowing softly, with nothing built inside the ring and a tiny domed settlement "
                       "far outside it. Calm, protective, readable at 64 px; no text."),
}

if __name__ == '__main__':
    main()
