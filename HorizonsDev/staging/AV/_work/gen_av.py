# -*- coding: utf-8 -*-
"""gen_av.py - single source of truth for Horizons batch AV (round 6 "Atlas": Voices of the wild, Earth).

One true story (random event trigger, three choices) per new Earth natural wonder of batch AN, for the city that keeps
the wonder's own "Wonder of Nature" building (batch AB).  Writes, relative to the batch folder (the parent of this
_work folder):
    Modules/Horizons/Horizons_AV_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_AV_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_AV_CIV4GameText.xml
    art_AV.tsv, notes_AV.md

Derived from staging/QA/_work/gen_qa.py (round 4).  Trigger shape (team-lead decision after review A, no map scans):
bPickCity 1 + BuildingsRequired BUILDING_HZ_WONDER_OF_NATURE_<NAME> + iNumBuildings 1 (pickTriggerCity draws among the
player's cities with that building ACTIVE), iNumPlotsRequired 1 + FeaturesRequired the wonder (searched only among
that city's 37 plots, so PlotExtraYields lands on the wonder), no bOwnPlot, iWeight -1, PythonCanDo hzAtlasStoryTurn
(batch AY's turn-slot pacer), not recurring.  Every choice is a city event (bPickCity 1 on the EventInfo) acting on
the picked city.  Line numbers: see notes_AV.md.
Never iFeatureChange (C10).  Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_av.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
# Review A, AV-1: a weighted story for the single owner of one plot would wait hundreds of turns (one event drawn on
# 7-10 percent of turns from a pool of thousands).  So every trigger is iWeight -1 (tested every turn outside the random
# roll, CvPlayer::doEvents) and paced by batch AY's stateless hook: a story may fire only on its own turn slot,
# gameTurn % 12 == rank % 12, rank = position in XML file order among the EVENTTRIGGER_HZ_AV_* triggers.  A False from
# PythonCanDo deletes the trigger data at once (CvPlayer::initTriggeredData 21337-21342: no leak).
WEIGHT = -1
HOOK = 'hzAtlasStoryTurn'
SLOTS = 12
# File order = pacing rank.  Slot k holds ranks k, k+12 (and k+24 for k < 4).  Wonders that share terrain (and so are
# likely to sit in one region of a map: cold / dry / wet-tropical) are spread over different slots: slots 0-3 hold one
# cold, one dry and one wet story each, slots 4-7 a cold and a wet one, slots 8-9 a dry and a wet one, slots 10-11 two
# dry ones that share no terrain (Cappadocia rocky/plains/barren vs Sossusvlei dunes/desert; Baobabs scrub/plains vs
# Salar salt flats/desert).
ORDER = ['GREAT_GEYSIR', 'KAILASH', 'EREBUS', 'MAELSTROM', 'PERITO_MORENO', 'TORRES_DEL_PAINE', 'MATTERHORN',
         'HEAVEN_LAKE', 'MONUMENT_VALLEY', 'BUNGLE_BUNGLE', 'CAPPADOCIA', 'BAOBABS',
         'RICHAT', 'DALLOL', 'GRAND_CANYON', 'ZHANGYE_DANXIA', 'ZHANGJIAJIE', 'GREAT_BLUE_HOLE', 'TSINGY',
         'TWELVE_APOSTLES', 'BEAR_LODGE', 'GIANT_SEQUOIAS', 'SOSSUSVLEI', 'SALAR_DE_UYUNI',
         'GALAPAGOS', 'IGUAZU_FALLS', 'HA_LONG_BAY', 'CHOCOLATE_HILLS']
CLIMATE = {'C': {'GREAT_GEYSIR', 'KAILASH', 'EREBUS', 'MAELSTROM', 'PERITO_MORENO', 'TORRES_DEL_PAINE', 'MATTERHORN',
                 'HEAVEN_LAKE'},
           'D': {'RICHAT', 'DALLOL', 'GRAND_CANYON', 'ZHANGYE_DANXIA', 'MONUMENT_VALLEY', 'BUNGLE_BUNGLE', 'CAPPADOCIA',
                 'BAOBABS', 'SOSSUSVLEI', 'SALAR_DE_UYUNI'},
           'W': {'GALAPAGOS', 'IGUAZU_FALLS', 'HA_LONG_BAY', 'CHOCOLATE_HILLS', 'ZHANGJIAJIE', 'GREAT_BLUE_HOLE', 'TSINGY',
                 'TWELVE_APOSTLES', 'BEAR_LODGE', 'GIANT_SEQUOIAS'}}
ERA_TITLES = collections.OrderedDict([
    ('P', 'Prehistoric'), ('A', 'Ancient'), ('C', 'Classical'), ('M', 'Medieval'), ('R', 'Renaissance'),
    ('I', 'Industrial'), ('T', 'Atomic'), ('N', 'Information'),
])
# Envelope per era (round-4 QA envelope; a gold COST is at most half the era's gain)
GOLD_GAIN_MAX = {'P': 60, 'A': 120, 'C': 250, 'M': 350, 'R': 1000, 'I': 1800, 'T': 2500, 'N': 5000}
CULTURE_MAX = {'P': 120, 'A': 200, 'C': 300, 'M': 300, 'R': 800, 'I': 1000, 'T': 1500, 'N': 3000}
PEAKS = {'TORRES_DEL_PAINE', 'MATTERHORN', 'KAILASH', 'EREBUS'}   # bCountsAsPeak in AN: no plot-yield rewards (0 yield w/o Mountaineering)
FOOD, PROD, COMM = 'YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER = ('SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST',
                                                 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER')

STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent, city), happyturns, spec=(specialist, n) (permanent free specialist in the city),
    plot=(yield, n) (permanent PlotExtraYields on the wonder's plot).  No effect at all = the free choice."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(name, era, techs, obsolete, title, people, source, news, text, events, why_obsolete=''):
    STORIES.append(dict(name=name, era=era, techs=techs, obsolete=obsolete, title=title, people=people,
                        source=source, news=news, text=text, events=events, why_obsolete=why_obsolete))


# ====================================================================================== DATA (the one table)
# name = the AN wonder NAME (feature FEATURE_PLATY_HZ_NW_<name>); techs = AndPreReqs; obsolete = ObsoleteTechs.
# ------------------------------------------------------------------ Prehistoric
story('BEAR_LODGE', 'P', ['TECH_ORAL_TRADITION'], [],
      'Seven sisters and the bear',
      'Lakota (Mato Tipila), Kiowa and more than twenty Plains peoples',
      'Kiowa story as told by N. Scott Momaday (The Way to Rainy Mountain, 1969); Lakota name Mato Tipila; National '
      'Park Service, Devils Tower: American Indian sacred site, voluntary June climbing closure (since 1995).',
      'The storytellers of the %s1_civ_adjective camp at %s2_city are telling the tale of the great rock, Bear Lodge.',
      'The storytellers of %s2_city have brought the children to the foot of Bear Lodge, the grey tower of fluted stone '
      'that stands alone above the grass. They tell how seven sisters, chased by a bear, jumped onto a rock and begged '
      'it to save them. The rock grew up into the sky, the bear clawed at it and left the long grooves down its sides, '
      'and the sisters became stars. The Lakota call the tower Mato Tipila, the Bear Lodge; the Kiowa tell the story '
      'of the sisters.',
      [ev('Hold the summer gathering at the foot of the rock.', culture=100),
       ev('Let no one climb the rock while the ceremonies last.'),
       ev('Teach every child to find the seven sisters in the night sky.', plot=(COMM, 1))])

story('RICHAT', 'P', ['TECH_FLINT_KNAPPING'], [],
      'The camps of the first toolmakers',
      'Acheulean toolmakers of the deep past; today the Adrar of Mauritania',
      'Richat Structure (Guelb er Richat), Adrar, Mauritania: an eroded dome about 40 km across, not an impact crater; '
      'Acheulean sites (hand axes, cleavers) lie along the wadis of its outer ring, made from local quartzite and read as '
      'short-term hunting and toolmaking camps; few or none in the innermost hollows; first documented by Theodore '
      'Monod in 1974 (Wikipedia, Richat Structure, and the surveys it cites). Retold for review A (AV-2) as the finding '
      'of old camps, so that it never dates.',
      'Travellers of the %s1_civ_adjective people near %s2_city have found old stone tools by the thousand in the desert rings.',
      'Travellers from %s2_city have crossed a land of rings in the desert: ridge after ridge of rock curving round in '
      'great circles, so wide that it takes days to walk across. Along the dry stream beds of the outer ring the ground '
      'is strewn with worked stone: hand axes, cleavers and scrapers shaped from the local quartzite by people who '
      'camped, hunted and made their tools there long before anyone can remember. At the Richat Structure in the Sahara, '
      'now called the Eye of the Sahara, Theodore Monod recorded such camps in 1974, among the richest of their kind.',
      [ev('Carry the finest hand axes home to show the elders.', culture=100),
       ev('Quarry the same good stone the old makers chose.', plot=(PROD, 1)),
       ev('Camp where the old makers camped, and feast.', happyturns=5)])

story('CHOCOLATE_HILLS', 'P', ['TECH_CELEBRATION'], [],
      'The giants who left a mess',
      'the people of Bohol (Boholano)',
      'Bohol legends of the Chocolate Hills (two quarrelling giants; Arogo and Aloya) as recorded by the Philippine '
      'tourism authorities and the National Geological Monument citation (1988); over 1,200 hills, brown in the dry '
      'season.',
      'Travellers of the %s1_civ_adjective camp at %s2_city have come home from a plain of a thousand round hills.',
      'Travellers from %s2_city have come home with a riddle: more than a thousand round grassy hills, all alike, '
      'scattered over a plain as if somebody had spilled them. The old people have two answers. In one, two giants '
      'fought for days, hurling rocks and sand at each other, then made peace and went home without tidying up. In the '
      'other, the giant Arogo loved a mortal woman, Aloya, and when she died his tears hardened into the hills. On '
      'Bohol they are the Chocolate Hills: the grass turns brown in the dry season.',
      [ev('Tell both stories at the harvest feast.', culture=80),
       ev('Leave the giants\' mess where it lies.'),
       ev('Let the herds graze between the hills.', plot=(FOOD, 1))])

# ------------------------------------------------------------------ Ancient
story('SALAR_DE_UYUNI', 'A', ['TECH_SALT_PROCESSING'], [],
      'The tears of Tunupa',
      'Aymara and Quechua salt workers of the altiplano',
      'Aymara legend of Tunupa (the volcano on the north shore of the salar), Kusku and Kusina; salt raked into cones '
      'and cut into blocks by the workers of Colchani; about 10,000 square km, the largest salt flat on Earth.',
      'Salt cutters of the %s1_civ_adjective city of %s2_city have walked out onto a white plain without end.',
      'Salt cutters from %s2_city have walked out onto the Salar de Uyuni, the great white plain, flat as still water and so wide that its '
      'far edge is lost in the glare. They rake the crust into little cones to dry, then cut blocks to carry home. '
      'The Aymara say the plain was made by Tunupa, the mountain on its northern shore: left by her husband, she wept as '
      'she nursed her child, and her tears and milk spread out into the salt. Many still call it the Salar de Tunupa.',
      [ev('Load the llamas with salt blocks for the markets.', gold=80, rgold=40),
       ev('Pour an offering to Tunupa before every cutting.', culture=150),
       ev('Salt the meat for the hungry months.', health=1)])

story('BAOBABS', 'A', ['TECH_AGRICULTURE'], [],
      'The mothers of the forest',
      'the Sakalava of Menabe',
      'Avenue of the Baobabs (Adansonia grandidieri) near Morondava, Menabe: the trees are what remains of a forest '
      'cleared for farming; Malagasy renala = mother of the forest; some trees are several hundred years old.',
      'The farmers of the %s1_civ_adjective city of %s2_city have cleared the forest but spared its giants.',
      'The farmers of %s2_city have cleared the forest along the road for rice and pasture, but they would not cut the '
      'baobabs. Now the giants stand in a line on open ground: bare trunks thick as houses, each with a little crown of '
      'branches on top, like roots held up to the sky. In Malagasy the baobab is renala, the mother of the forest. The '
      'baobabs along the road near Morondava are what is left of a forest that once stood all around them, and some '
      'have stood there for centuries.',
      [ev('Leave gifts at the foot of the oldest tree.', culture=150),
       ev('Twist rope from the bark and press oil from the seeds.', plot=(PROD, 1)),
       ev('Let the cattle rest in their shade.', happyturns=5)])

story('TSINGY', 'A', ['TECH_ANCESTOR_WORSHIP'], [],
      'Where one cannot walk barefoot',
      'the Sakalava; the Vazimba of tradition',
      'Tsingy de Bemaraha: "tsingy" is usually glossed as "where one cannot walk barefoot"; Vazimba burial caves '
      'along the Manambolo gorge are fady (taboo) and visitors ask the ancestors\' permission (park and travel '
      'literature; Malagasy tradition names the Vazimba as the first inhabitants).',
      'Honey hunters of the %s1_civ_adjective city of %s2_city have found old tombs in the stone forest.',
      'Honey hunters of %s2_city have climbed into the stone forest of the Tsingy, a maze of grey limestone blades so '
      'sharp that its name is said to mean the place where one cannot walk barefoot. In a cave above the river gorge '
      'they found old bones laid in a niche under the rock. The Sakalava say such caves hold the tombs of the Vazimba, '
      'the first people of the island, and that nobody may enter without first asking the ancestors\' leave. The '
      'hunters came home in a hurry.',
      [ev('Send an elder to ask the ancestors\' pardon, and keep the taboos.', happy=1),
       ev('Never go near the caves again.'),
       ev('Pay guides to mark a safe path through the blades.', gold=-50, plot=(COMM, 1))])

# ------------------------------------------------------------------ Classical
story('ZHANGJIAJIE', 'C', ['TECH_TAOISM'], [],
      'The strategist who went away',
      'Tujia and Han villagers of the Wuling mountains',
      'Local legend (told by the park and the city) that Zhang Liang (died 186 BC), strategist of Liu Bang, withdrew '
      'to Qingyan Mountain, the old name of the area, and that his descendants gave Zhangjiajie ("the Zhang family\'s '
      'home") its name; the earliest written record of the name is a Zhang family genealogy of 1631 about a Ming '
      'officer, Zhang Wancong. Sima Qian, Records of the Grand Historian, ch. 55: Zhang Liang withdrew from affairs '
      'to follow the Way.',
      'A famous stranger has gone to live among the stone pillars above the %s1_civ_adjective city of %s2_city.',
      'A stranger has come to live among the stone pillars above %s2_city, thousands of sandstone columns rising out of '
      'the mist with pine trees on their tops. The villagers say he was once the cleverest adviser of an emperor, and '
      'that when the empire was won he left the court to learn the Way, far out of reach. Local legend tells this of '
      'Zhang Liang, strategist of the first Han emperor, and says his descendants gave Zhangjiajie, the home of the '
      'Zhang family, its name. The written records name a later Zhang, but the legend is the one the villages tell.',
      [ev('Leave the old man in peace.'),
       ev('Ask him to teach the young officials.', spec=(SCIENTIST, 1)),
       ev('Build a shrine to him on the highest pillar.', culture=250)])

story('ZHANGYE_DANXIA', 'C', ['TECH_ROAD_BUILDING'], [],
      'The arm stretched west',
      'travellers of the Hexi Corridor',
      'Han Shu: Emperor Wu set up Zhangye commandery in the Hexi Corridor (2nd century BC); the name is explained as '
      '"to stretch out the arm of the state to reach the Western Regions"; the Danxia landform term dates from the '
      '1920s-30s.',
      'Surveyors of the %s1_civ_adjective road west from %s2_city have come to hills striped like a banner.',
      'Surveyors marking the road west from %s2_city have reached hills striped like a silk banner: bands of red, '
      'orange, yellow and pale green laid one on another and folded by the earth. Caravans already stop to stare. When '
      'the Han emperor Wu set up a frontier command in this corridor more than two thousand years ago, he named it '
      'Zhangye, to stretch out the arm of the empire towards the lands of the west, and every traveller on the road '
      'passed these hills.',
      [ev('Build a post station where the caravans halt.', gold=150, rgold=80),
       ev('Paint the striped hills on a scroll for the court.', culture=250),
       ev('Set a stone where travellers stop to look.', plot=(COMM, 1))])

story('HA_LONG_BAY', 'C', ['TECH_SHIP_BUILDING'], [],
      'The descending dragon',
      'the Viet fishing families of Quang Ninh',
      'Vietnamese legend of the dragon mother and her children sent by the Jade Emperor; Ha Long = descending dragon, '
      'Bai Tu Long = the dragon\'s children; UNESCO World Heritage listing: about 1,600 islands and islets.',
      'The fishing families of the %s1_civ_adjective city of %s2_city tell how their islands came out of a dragon\'s mouth.',
      'The fishing families of %s2_city live among the limestone islands of Ha Long Bay, some sixteen hundred green '
      'towers standing in the sea. Their grandparents tell how, when the Viet were young and enemies came by sea, the '
      'Jade Emperor sent a mother dragon and her children. The dragons spat out jewels and jade, which fell into the '
      'water as islands and broke the invaders\' fleet; then they liked the place and stayed. Ha Long means the '
      'descending dragon.',
      [ev('Build floating villages in the sheltered water.', plot=(FOOD, 1)),
       ev('Carve the dragon on the prow of every boat.', culture=250),
       ev('Pray to the dragon before every voyage.', happyturns=8)])

# ------------------------------------------------------------------ Medieval
story('DALLOL', 'M', ['TECH_MEDIEVAL_LIFESTYLE', 'TECH_SALT_PROCESSING'], [],
      'Money from the salt pan',
      'the Afar salt cutters; Tigrayan caravan traders',
      'Afar salt cutters cut slabs from the Danakil salt flat near Dallol and camel caravans carry them to the '
      'highlands (Berahile, Mekele); salt bars (amole) served as money in Ethiopia for centuries, into the 20th century.',
      'A salt caravan of the %s1_civ_adjective city of %s2_city has come up out of the burning lowland.',
      'Salt cutters of %s2_city work below sea level in the hottest land they know, beside Dallol, where springs of '
      'acid water bubble up through crusts of yellow, green and white. With axes and poles they lever the salt flat into '
      'slabs and trim them into bars of the same size, and long camel caravans carry the bars up into the highlands. '
      'Among the Afar this is ancient work, and for centuries bars of this salt passed as money across the Ethiopian '
      'highlands.',
      [ev('Tax the salt caravans at the city gate.', gold=200, rgold=100),
       ev('Keep the caravan songs and the cutters\' customs.', culture=250),
       ev('Share the salt with every household.', health=1)])

story('KAILASH', 'M', ['TECH_MEDIEVAL_LIFESTYLE', 'TECH_MEDITATION'], [],
      'The race on a sunbeam',
      'Tibetan pilgrims; Hindus, Buddhists, Jains and followers of Bon',
      'Mount Kailash (Kang Rinpoche): kora of about 52 km; sacred to four religions; Tibetan legend of Milarepa and '
      'Naro Bonchung (Milarepa, 1052-1135, won the race to the summit riding the first ray of the sun); no recorded ascent.',
      'Pilgrims of the %s1_civ_adjective city of %s2_city have walked round the holy snow mountain.',
      'Pilgrims from %s2_city have walked the kora, the path of about fifty kilometres round Mount Kailash, over a high '
      'pass, the snow pyramid always at their side. Hindus know it as the home of Shiva, and it is holy to Buddhists, '
      'Jains and the followers of Bon. Tibetans tell how the yogi Milarepa and the Bon master Naro Bonchung raced to the '
      'summit: Naro flew up on his drum, but Milarepa rode the first ray of the morning sun and was there first. No one is '
      'known to have climbed it since.',
      [ev('Walk the kora with them, and come home changed.', spec=(PRIEST, 1)),
       ev('Let no one set foot on the mountain itself.'),
       ev('Build a guesthouse for pilgrims at the start of the path.', gold=200, rgold=100)])

story('GREAT_GEYSIR', 'M', ['TECH_MEDIEVAL_LIFESTYLE'], [],
      'The Gusher',
      'Icelandic farmers and annalists of Haukadalur',
      'Icelandic annals record earthquakes in 1294 in the south of Iceland that changed the hot springs at Haukadalur; '
      'Geysir ("gusher", from geysa, to gush) gave its name to all geysers.',
      'The earth shook near the %s1_civ_adjective city of %s2_city, and a hot spring has begun to gush.',
      'The earth shook in the valley near %s2_city, and when it was still, a hot spring that had only steamed began to '
      'gush. Every few hours its pool swells, heaves, and throws a column of boiling water higher than a church tower, '
      'then sinks back as if nothing had happened. Icelandic annals record earthquakes in 1294 that changed the hot '
      'springs of Haukadalur, and one of them, Geysir, the Gusher, gave its name to every spring of its kind in the world.',
      [ev('Write it in the annals.', culture=250),
       ev('Bathe in the warm pools below the spring.', health=1),
       ev('Keep well back. The water is boiling.')])

# ------------------------------------------------------------------ Renaissance
story('MAELSTROM', 'R', ['TECH_NAVIGATION'], [],
      'The hole in the sea',
      'the fishermen of Lofoten',
      'Olaus Magnus, Carta Marina (1539), shows the Maelstrom off Lofoten swallowing ships; Athanasius Kircher, Mundus '
      'Subterraneus (1665), thought it an abyss draining under the land to the Gulf of Bothnia; Poe (1841) and Verne '
      '(1870) made it world-famous.',
      'The pilots of the %s1_civ_adjective city of %s2_city have learned to cross the great whirlpool of the north.',
      'The pilots of %s2_city have learned to cross the Maelstrom, the tidal current that races between two islands '
      'and twists into whirlpools strong enough to swamp a boat: they go only at slack water. The old charts drew it '
      'with a ship going down and a whale being swallowed, and learned men once insisted it was a hole draining under '
      'the land. Olaus Magnus drew it like this in 1539, and a century later Athanasius Kircher believed in the hole. '
      'The fishermen of Lofoten simply learned its tides.',
      [ev('Reprint the old chart, sea monsters and all.', culture=600),
       ev('Sell tide tables for the strait to every captain.', gold=500, rgold=300),
       ev('Let the fishermen teach the pilots when to cross.', plot=(FOOD, 1))])

story('GALAPAGOS', 'R', ['TECH_ASTROLABE'], [],
      'The bishop who drifted',
      'none before the sailors: the islands had no people',
      'Letter of Fray Tomas de Berlanga, Bishop of Panama, to Emperor Charles V, 1535: becalmed on the way to Peru and '
      'carried by currents to the islands; giant tortoises, iguanas, tame birds; no water, two men and ten horses died, '
      'the crew squeezed prickly-pear pads (letter of 26 April 1535, English text at whalesite.org).',
      'A ship of the %s1_civ_adjective city of %s2_city, carried off by the current, has found islands of tortoises.',
      'A ship taking a bishop from %s2_city to a far post was becalmed and carried off by the current to islands nobody '
      'aboard had ever seen: black lava, cactus, and no fresh water. The sailors found tortoises big enough to carry a '
      'man, lizards like little dragons, and birds so tame they could be taken by hand. The water ran out, and the '
      'crew squeezed cactus pads for their juice. In 1535 Tomas de Berlanga, Bishop of Panama, drifted to the '
      'Galapagos like this and wrote to his emperor about what he saw.',
      [ev('Publish the bishop\'s letter.', culture=500),
       ev('Mark the islands and the one spring on the charts.', plot=(COMM, 1)),
       ev('Leave the tortoises alone.')])

story('IGUAZU_FALLS', 'R', ['TECH_COLONIALISM'], [],
      'Great water',
      'the Guarani',
      'Alvar Nunez Cabeza de Vaca, Comentarios (1555): the march of 1541-42 from the coast to Asuncion through Guarani '
      'country (the year at the falls is given as 1541 or January 1542), first European description of the falls; Guarani y guasu = great water; Guarani legend of the serpent '
      'M\'Boi, Naipi and Taroba.',
      'An expedition of the %s1_civ_adjective city of %s2_city has heard the roar of great water.',
      'An expedition from %s2_city, marching inland through Guarani country, heard the roar long before it saw the '
      'river: the falls of Iguazu. The water drops over a long horseshoe of cliffs in hundreds of separate cascades, and the spray rises '
      'like smoke above the forest. The Guarani call it great water, and say that the serpent god M\'Boi split the river '
      'in his rage when the girl Naipi fled from him by canoe with her lover Taroba. Alvar Nunez Cabeza de Vaca, on his '
      'march through Guarani country in 1541-42, was the first European to describe the falls.',
      [ev('Write the falls into the expedition\'s report.', culture=600),
       ev('Pay the Guarani well for their help, and trade with them.', spec=(MERCHANT, 1)),
       ev('Carry the canoes round by the Guarani path.', plot=(FOOD, 1))])

story('HEAVEN_LAKE', 'R', ['TECH_CARTOGRAPHY', 'TECH_RENAISSANCE_LIFESTYLE'], [],
      'The lake at the top of the world',
      'Manchu and Korean peoples',
      'Kangxi Emperor sent the official Umuna (Wumuna) in 1677 to find Changbai Shan, the sacred ancestral mountain of '
      'the Manchu; he reached the summit and saw the crater lake; rites to the mountain followed. Korean Paektu-san, '
      'Cheonji (Heaven Lake), Chinese Tianchi. Sources: Mark C. Elliott, The Limits of Tartary, Journal of Asian Studies '
      '59 (2000), on the narrative of Umuna; Wang Hsueh-ling, Bulletin of the Institute of History and Philology 27, on the '
      'sacrifices of 1677.',
      'Officials of the %s1_civ_adjective city of %s2_city have climbed the ancestral mountain and seen the lake of heaven.',
      'The rulers at %s2_city sent officials to find the mountain that the old founding legends call home. After '
      'weeks in the forests they climbed through cloud to a ring of bare peaks and looked down on a lake in the crater, '
      'deep blue and still. They knelt, and came back to report. In 1677 the Kangxi emperor sent Umuna to Changbai, the '
      'Ever-White Mountain of the Manchu, in just this way. Koreans know the same mountain as Paektu, and its lake as '
      'Cheonji, Heaven Lake.',
      [ev('Hold rites to the mountain every year.', culture=600),
       ev('Have the survey drawn into the maps of the empire.', spec=(SCIENTIST, 1)),
       ev('Close the forests round the mountain to settlers.', health=1)])

# ------------------------------------------------------------------ Industrial
story('MATTERHORN', 'I', ['TECH_INDUSTRIAL_LIFESTYLE'], [],
      'The rope that broke',
      'the Valais and Valtournenche mountain guides',
      'Edward Whymper, Scrambles Amongst the Alps (1871): first ascent 14 July 1865 by seven men; on the descent '
      'Douglas Hadow slipped, four fell (Croz, Hadow, Hudson, Lord Francis Douglas) and the rope broke; Jean-Antoine '
      'Carrel\'s party reached the summit from Breuil on 17 July; the broken rope is in the Matterhorn Museum, Zermatt.',
      'Climbers of the %s1_civ_adjective city of %s2_city have reached the top of the Matterhorn. Not all came back.',
      'Seven climbers from %s2_city stood on the summit of the Matterhorn this morning, the first ever to reach it, '
      'after years in which the sheer pyramid had beaten everyone who tried. On the way down the least experienced of '
      'them slipped, four men fell, and the rope that should have held them broke. Three came home. Edward Whymper\'s '
      'party climbed it on 14 July 1865 and lost four on the descent; three days later Jean-Antoine Carrel\'s party '
      'reached the top from the Italian side. The broken rope is kept in a museum in Zermatt.',
      [ev('Mourn the dead, and keep the broken rope for all to see.', culture=800),
       ev('Build a hotel for the climbers who will come now.', gold=1000, rgold=500),
       ev('Close the mountain for a season.')])

story('GRAND_CANYON', 'I', ['TECH_INDUSTRIAL_LIFESTYLE', 'TECH_PHOTOGRAPHY'], [],
      'The Great Unknown',
      'the Havasupai, Hualapai, Hopi, Navajo, Paiute and Zuni',
      'John Wesley Powell, Report on the Exploration of the Colorado River (1875): ten men in four boats left Green '
      'River, Wyoming, on 24 May 1869; Powell had lost his right arm at Shiloh; "We are now ready to start on our way '
      'down the Great Unknown"; three men left at Separation Rapid and never returned; photographs of the second '
      'expedition by Jack Hillers.',
      'Boats of the %s1_civ_adjective city of %s2_city have come out of the great canyon at last.',
      'Ten men from %s2_city set out in four wooden boats to run the river through the Grand Canyon, led by a '
      'one-armed veteran who had left the other on a battlefield. Nobody knew what waited between the walls. Three '
      'months later the boats came out at the far end, battered, with a survey of the whole canyon; three men who had '
      'climbed out near the end never came home. John Wesley Powell led this voyage in 1869 into what he called the '
      'Great Unknown, a canyon the Havasupai and Hopi had always known.',
      [ev('Publish the survey and its maps.', culture=900),
       ev('Sell the expedition\'s photographs back home.', gold=1000, rgold=500),
       ev('Ask the Havasupai to show visitors the trail to the river.', plot=(COMM, 1))])

story('GIANT_SEQUOIAS', 'I', ['TECH_WILDLIFE_CONSERVATION'], [],
      'The tree nobody believed',
      'the Miwok and Western Mono peoples',
      'Augustus T. Dowd, 1852, found the Calaveras grove while hunting a bear; the "Discovery Tree" was felled in 1853 '
      'and its stump used as a dance floor; bark of the "Mother of the Forest" shown in New York and London was called '
      'a hoax; Lincoln signed the Yosemite Grant (Yosemite Valley and the Mariposa Grove) on 30 June 1864.',
      'Visitors from the %s1_civ_adjective city of %s2_city are quarrelling over a grove of giant trees.',
      'Visitors from %s2_city have walked into a grove of giant sequoias, trunks as wide as a house and taller than '
      'any steeple, and a quarrel has begun: a showman wants to cut one down and send its bark on tour; others want the '
      'grove protected by law. In 1852 the hunter Augustus Dowd found the Calaveras grove while chasing a bear, and '
      'nobody believed him; soon one giant was felled and its stump made a dance floor, and bark from '
      'another was called a hoax in the cities. In 1864 Lincoln signed the law that protected the Mariposa Grove. The '
      'Miwok always knew the trees.',
      [ev('Protect the grove by law, for ever.', happy=1),
       ev('Send painters and photographers to the grove.', culture=900),
       ev('Open a hotel at the edge of the grove.', gold=1000, rgold=500)])

story('TORRES_DEL_PAINE', 'I', ['TECH_INDUSTRIAL_LIFESTYLE', 'TECH_JOURNALISM'], [],
      'The lady who rode to the towers',
      'the Aonikenk (Tehuelche)',
      'Lady Florence Dixie, Across Patagonia (1880): her ride of 1879 through southern Patagonia and her description of '
      'the towers; "Paine" is usually derived from the Tehuelche (Aonikenk) word for blue.',
      'A traveller of the %s1_civ_adjective city of %s2_city writes home of three granite towers at the end of the world.',
      'A traveller from %s2_city, tired of balls and dinners, has ridden for weeks across the windy southern grasslands '
      'with a few companions and hunters, sleeping in the open, and writes home of three granite towers rising sheer out '
      'of the plain; she calls them Cleopatra\'s Needles. Her letters are read aloud in every drawing room. Lady Florence Dixie rode through Patagonia in 1879, '
      'and her book brought the towers, the Torres del Paine, to readers in Europe. Paine is said to be the Aonikenk word for blue.',
      [ev('Publish her letters as a book.', culture=800),
       ev('Open an estancia for the travellers who follow her.', gold=900, rgold=400),
       ev('Leave the guanacos and the condors in peace.')])

# ------------------------------------------------------------------ Atomic
story('MONUMENT_VALLEY', 'T', ['TECH_ATOMIC_LIFESTYLE', 'TECH_MOTION_PICTURES'], [],
      'The trader and the film crews',
      'the Dine (Navajo)',
      'Harry Goulding, trader in Monument Valley from the 1920s, went to Hollywood in 1938 with photographs (by Josef '
      'Muench) and persuaded John Ford to film there, bringing paid work to Navajo families in hard years; Navajo '
      'name Tse Bii\' Ndzisgaii; Monument Valley Navajo Tribal Park, 1958.',
      'Film crews have come to the red buttes near the %s1_civ_adjective city of %s2_city.',
      'Hard years have come to the Dine families of the valley near %s2_city: drought, and herds cut down. A trader at '
      'the valley\'s edge took a binder of photographs of the red buttes to the film studios and, the story goes, would not '
      'leave until somebody looked at them. Now the film crews have come to Monument Valley, and they hire Navajo riders, cooks and builders. In 1938 '
      'Harry Goulding did just this, and for decades westerns were filmed in Tse Bii\' Ndzisgaii, the valley of the rocks.',
      [ev('Hire the valley\'s families for the film crews.', gold=1500, rgold=700),
       ev('Hold the premiere in the town by the valley.', culture=1200),
       ev('Make the valley a park run by its own people.', happy=1)])

story('CAPPADOCIA', 'T', ['TECH_ATOMIC_LIFESTYLE'], [],
      'The city behind the cellar wall',
      'the villagers of Derinkuyu',
      'Derinkuyu underground city, Cappadocia: found in 1963 when a resident renovating his house broke through a wall '
      'into a tunnel; many levels (8 open to visitors, more estimated), about 85 m deep, room for thousands of people '
      'with their animals (History.com; Turkish tourism sources). The opening year to visitors varies between sources '
      '(1965 / 1969) and is left out.',
      'A householder of the %s1_civ_adjective city of %s2_city knocked through a wall and found a city.',
      'A man of %s2_city, mending his house among the fairy chimneys, knocked through a wall and found a passage behind '
      'it. It led down into rooms cut from the soft rock, then stables, wells, wine presses, chapels and air shafts, '
      'level below level, with round stone doors that roll across the passages from inside. Thousands of people could '
      'once hide there with their animals. In 1963 a resident of Derinkuyu in Cappadocia found an underground city in '
      'just this way, some eighty metres deep.',
      [ev('Call in the archaeologists.', spec=(SCIENTIST, 1)),
       ev('Open it to visitors, with lights and guides.', gold=1500, rgold=700),
       ev('Brick up the wall and say nothing.')])

story('TWELVE_APOSTLES', 'T', ['TECH_TOURISM'], [],
      'The Sow and Piglets',
      'the Eastern Maar peoples',
      'Twelve Apostles, Port Campbell, Victoria: limestone stacks once called the Sow and Piglets, renamed The Apostles '
      'about 1922 to draw tourists and the Twelve Apostles later (there were never twelve, but nine); the Great Ocean '
      'Road was built by returned soldiers of the First World War, 1919-1932, as a memorial.',
      'Returned soldiers of the %s1_civ_adjective army are cutting a coast road near %s2_city, and the sightseers are coming.',
      'Soldiers back from the war are cutting a road along the cliffs near %s2_city, by hand, as a memorial to those '
      'who did not come back, and the first sightseers are already coming to look at a row of limestone stacks standing '
      'in the surf. The locals call them the Sow and Piglets. Somebody wants a grander name to draw the visitors, and '
      'proposes the Apostles. So it went on the coast of Victoria: returned soldiers built the Great Ocean Road, the '
      'stacks became the Apostles, and later the Twelve Apostles, although there were only ever nine.',
      [ev('Call them the Apostles. Someone will add a number.', culture=1000),
       ev('Keep the old name. The piglets have earned it.'),
       ev('Build a car park and a tea room at the lookout.', plot=(COMM, 1))])

story('GREAT_BLUE_HOLE', 'T', ['TECH_DEEP_SEA_EXPLORATION'], [],
      'Stalactites under the sea',
      'Belizean and Maya fishing communities',
      'Jacques Cousteau surveyed the Great Blue Hole, Lighthouse Reef, Belize, with the Calypso in 1971; stalactites '
      'at about 40 m show it was a dry cave when sea level was lower; about 300 m across and 125 m deep.',
      'Divers of the %s1_civ_adjective city of %s2_city have gone down into the blue hole in the reef.',
      'Divers from %s2_city have gone down into the blue hole: a perfect circle of deep dark water in the middle of the '
      'reef, ringed by coral. Under an overhang, far below the surface, they found stalactites hanging from the rock. '
      'Stalactites grow only in air. The hole was once a dry cave, and the sea rose into it when the ice ages ended. '
      'Jacques Cousteau brought his ship Calypso to the Great Blue Hole of Belize in 1971 and made it famous among '
      'divers.',
      [ev('Make a film of the dive.', culture=1200),
       ev('Open a diving school on the reef.', gold=1500, rgold=700),
       ev('Make the atoll a marine reserve.', plot=(FOOD, 1))])

# ------------------------------------------------------------------ Information
story('BUNGLE_BUNGLE', 'N', ['TECH_INFORMATION_LIFESTYLE'], [],
      'The domes the world had missed',
      'the Gija (Kija) and Jaru peoples',
      'Purnululu National Park, Western Australia: Gija and Jaru country; little known outside the Kimberley until a '
      'documentary film crew flew over in 1983; national park 1987, World Heritage 2003; the dark bands are '
      'cyanobacteria, the orange bands iron oxides.',
      'A film crew flying over the %s1_civ_adjective outback near %s2_city has found a range of striped domes.',
      'A television crew flying over the outback near %s2_city came back with pictures that stopped the country: '
      'hundreds of beehive domes of sandstone, banded orange and black like tigers, with palm-filled gorges between '
      'them. The Gija and Jaru people have always lived there, and stockmen knew the range, but almost no one else '
      'did. Purnululu, the Bungle Bungle Range, was shown to the world by a documentary crew in 1983. Its dark stripes '
      'are living crusts of bacteria.',
      [ev('Make it a national park run with its Gija and Jaru owners.', happy=1),
       ev('Broadcast the film across the world.', culture=2000),
       ev('Let only walkers in. No roads into the domes.')])

story('EREBUS', 'N', ['TECH_INFORMATION_LIFESTYLE', 'TECH_ROBOTICS'], [],
      'The robot in the volcano',
      'none: Antarctica has no native people',
      'James Clark Ross named Mount Erebus after his ship in 1841 and saw it erupting; in 1992-93 Carnegie Mellon\'s '
      'eight-legged robot Dante tried to descend into its crater on a tether and a communications cable failed (CMU '
      'Robotics Institute, Wettergreen, Thorpe and Whittaker 1993); the volcano holds a long-lived '
      'lava lake.',
      'Engineers of the %s1_civ_adjective research station near %s2_city have sent a robot into a volcano.',
      'Engineers at the station near %s2_city have sent a walking robot down the inner wall of Mount Erebus, the '
      'southernmost active volcano, to study the lava lake that has bubbled in its crater for as long as anyone has '
      'looked. The robot let itself down a short way on its tether, and then a cable failed and the attempt was over. '
      'In 1841 James Clark Ross named the mountain after his ship; in 1992-93 the robot Dante from Carnegie Mellon '
      'tried to climb down into its crater, and a failed cable ended the attempt.',
      [ev('Build a better robot and try again.', spec=(ENGINEER, 1)),
       ev('Show the robot\'s last pictures from the crater.', culture=1500),
       ev('Leave the volcano to the instruments and the snow.')])

story('SOSSUSVLEI', 'N', ['TECH_BIOMATERIALS'], [],
      'The beetle that drinks fog',
      'the Nama and the people of the Namib',
      'Namib fog-basking beetles stand head-down on dune crests to collect fog (Onymacris unguicularis); Parker and '
      'Lawrence, Nature 414 (2001): the bumpy back of a Namib Stenocara beetle inspired fog-harvesting surfaces.',
      'Scientists near the %s1_civ_adjective city of %s2_city have learned to drink fog from a beetle.',
      'On the red dunes above %s2_city, where it almost never rains, scientists have watched a black beetle climb the '
      'crest at dawn and stand on its head in the sea fog. Droplets gather on its back and run down to its mouth. Its '
      'back has tiny bumps that catch water and smooth channels that carry it away, and engineers are copying it to '
      'make fog nets. A paper of 2001 on a Namib beetle set off just this work, and the dunes of Sossusvlei are among '
      'the tallest on Earth.',
      [ev('Copy the beetle\'s back for fog nets.', plot=(FOOD, 1)),
       ev('Photograph the dead trees of the white pan.', culture=2000),
       ev('Let the beetles drink in peace.')])

story('PERITO_MORENO', 'N', ['TECH_COMMUNICATION_NETWORKS'], [],
      'The ice bridge falls',
      'Patagonians of Santa Cruz province and El Calafate',
      'Perito Moreno Glacier, named after Francisco "Perito" (expert) Moreno of the Chile-Argentina boundary case; '
      'the glacier dams the Brazo Rico arm of Lago Argentino and the ice dam ruptures every few years; the rupture of '
      '14 March 2004 drew some ten thousand onlookers (MercoPress, 15 March 2004; Journal of Glaciology '
      'correspondence on the 2004 outburst flood); in March 2006 Argentine television interrupted its programmes to '
      'show the next collapse live (Reuters / NBC News, 14 March 2006); first recorded rupture 1917.',
      'The ice dam of the glacier near the %s1_civ_adjective city of %s2_city has burst before a crowd of thousands.',
      'The glacier near %s2_city pushes its blue wall of ice across the lake until it dams one arm of it. Behind the '
      'dam the water rises for years, then tunnels under the ice, and the ice bridge above the tunnel sags and falls '
      'with a roar. Ten thousand people waited on the shore to see it fall. The Perito Moreno Glacier, named after the '
      'explorer who argued Argentina\'s boundary case, did this in March 2004; when it fell again two years later, '
      'television broke into its programmes to show it live.',
      [ev('Build walkways for the crowds on the shore.', gold=2500, rgold=1500),
       ev('Broadcast it to the world.', culture=2000),
       ev('Watch from a safe distance.', happyturns=8)])


# File order = pacing rank (see ORDER); the era groups above are for reading only.
if sorted(ORDER) == sorted(x['name'] for x in STORIES):
    STORIES.sort(key=lambda x: ORDER.index(x['name']))


# ====================================================================================== EMITTERS
def feature(s):
    return 'FEATURE_PLATY_HZ_NW_' + s['name']


def keeper(s):
    """The wonder's own 'Wonder of Nature' building (batch AB): the city that keeps it is the story's city."""
    return 'BUILDING_HZ_WONDER_OF_NATURE_' + s['name']


def ttype(s):
    return 'EVENTTRIGGER_HZ_AV_' + s['name']


def etype(s, i):
    return 'EVENT_HZ_AV_%s_%d' % (s['name'], i)


def art_id(s):
    return 'hz_av_' + s['name'].lower()


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_AV_' + s['name']


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_AV_%s_1' % s['name']


def k_desc(s, i):
    return 'TXT_KEY_EVENT_HZ_AV_%s_%d' % (s['name'], i)


def emit_trigger(s):
    L = []
    a = L.append
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(s))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(s))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(s))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(s))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % WEIGHT)
    a('\t\t\t<BuildingsRequired>')
    a('\t\t\t\t<Building>%s</Building>' % keeper(s))
    a('\t\t\t</BuildingsRequired>')
    a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    a('\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>')
    a('\t\t\t<FeaturesRequired>')
    a('\t\t\t\t<FeatureType>%s</FeatureType>' % feature(s))
    a('\t\t\t</FeaturesRequired>')
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    a('\t\t\t</Events>')
    a('\t\t\t<AndPreReqs>')
    for x in s['techs']:
        a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % x)
    a('\t\t\t</AndPreReqs>')
    if s['obsolete']:
        a('\t\t\t<ObsoleteTechs>')
        for x in s['obsolete']:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<PythonCanDo>%s</PythonCanDo>' % HOOK)
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(s, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(s, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(s, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('spec'):
        sp, n = e['spec']
        a('\t\t\t<FreeSpecialistCounts>')
        a('\t\t\t\t<FreeSpecialistCount>')
        a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % sp)
        a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
        a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if e.get('plot'):
        y, n = e['plot']
        a('\t\t\t<PlotExtraYields>')
        a('\t\t\t\t<PlotExtraYield>')
        a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
        a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
        a('\t\t\t\t</PlotExtraYield>')
        a('\t\t\t</PlotExtraYields>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news', s))
        out.append((k_text(s), s['text'], 'body', s))
        for i, e in enumerate(s['events'], 1):
            out.append((k_desc(s, i), e['desc'], 'button', s))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/AV/_work/gen_av.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch AV (round 6 Atlas): Voices of the wild, one true story per new Earth natural wonder, for the city that keeps the wonder\'s Wonder of Nature building (batch AB; no map scan). iWeight -1, paced by the PythonCanDo hook %s of batch AY (a story may fire only on its own turn slot: game turn modulo %d == file rank modulo %d): KEEP THE FILE ORDER. %s -->' % (HOOK, SLOTS, SLOTS, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch AV (round 6 Atlas): the three choices of each Voices of the wild story (city effects on the nearest city, plot yields on the wonder\'s own plot). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for rank, s in enumerate(STORIES):
        c = '\t\t<!-- rank %d (turn slot %d of %d): %s, %s -->' % (rank, rank % SLOTS, SLOTS, s['name'], ERA_TITLES[s['era']])
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t= hz_nw_%s\tThe discovery picture of the natural wonder (hz_nw_%s, batch AN) cropped '
                   'square to 256x256 for the event popup of %s; no new painting. File: '
                   'Art/Event_Images/Horizons/%s.dds' % (art_id(s), s['name'].lower(), s['name'].lower(), ttype(s), art_id(s)))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AV_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_AV_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AV_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_AV.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (50, 105)
AN_NAMES = ['GRAND_CANYON', 'MONUMENT_VALLEY', 'BEAR_LODGE', 'GIANT_SEQUOIAS', 'GREAT_GEYSIR', 'TORRES_DEL_PAINE',
            'SALAR_DE_UYUNI', 'IGUAZU_FALLS', 'PERITO_MORENO', 'GALAPAGOS', 'MATTERHORN', 'MAELSTROM', 'CAPPADOCIA',
            'TSINGY', 'RICHAT', 'DALLOL', 'SOSSUSVLEI', 'BAOBABS', 'ZHANGJIAJIE', 'ZHANGYE_DANXIA', 'KAILASH',
            'HA_LONG_BAY', 'CHOCOLATE_HILLS', 'HEAVEN_LAKE', 'BUNGLE_BUNGLE', 'TWELVE_APOSTLES', 'EREBUS',
            'GREAT_BLUE_HOLE']
# the wonder's name as the popup must say it (AN display names, or their core part)
NAMED = {'GRAND_CANYON': 'Grand Canyon', 'MONUMENT_VALLEY': 'Monument Valley', 'BEAR_LODGE': 'Bear Lodge',
         'GIANT_SEQUOIAS': 'sequoia', 'GREAT_GEYSIR': 'Geysir', 'TORRES_DEL_PAINE': 'Torres del Paine',
         'SALAR_DE_UYUNI': 'Salar de Uyuni', 'IGUAZU_FALLS': 'Iguazu', 'PERITO_MORENO': 'Perito Moreno',
         'GALAPAGOS': 'Galapagos', 'MATTERHORN': 'Matterhorn', 'MAELSTROM': 'Maelstrom', 'CAPPADOCIA': 'Cappadocia',
         'TSINGY': 'Tsingy', 'RICHAT': 'Richat', 'DALLOL': 'Dallol', 'SOSSUSVLEI': 'Sossusvlei',
         'BAOBABS': 'baobab', 'ZHANGJIAJIE': 'Zhangjiajie', 'ZHANGYE_DANXIA': 'Zhangye', 'KAILASH': 'Kailash',
         'HA_LONG_BAY': 'Ha Long Bay', 'CHOCOLATE_HILLS': 'Chocolate Hills', 'HEAVEN_LAKE': 'Heaven Lake',
         'BUNGLE_BUNGLE': 'Bungle Bungle', 'TWELVE_APOSTLES': 'Twelve Apostles', 'EREBUS': 'Erebus',
         'GREAT_BLUE_HOLE': 'Great Blue Hole'}
EFFECT_KEYS = ('gold', 'rgold', 'culture', 'happy', 'health', 'happyturns', 'spec', 'plot')


def words(x):
    return len(x.split())


def kind_of(e):
    """Coarse kind of a choice, for the 'three different kinds' rule."""
    if e.get('culture'):
        return 'culture'
    if e.get('plot'):
        return 'plot'
    if e.get('spec'):
        return 'specialist'
    if (e.get('gold') or 0) > 0:
        return 'gold'
    if e.get('happy') or e.get('health'):
        return 'happy/health'
    if e.get('happyturns'):
        return 'festival'
    if not any(e.get(k) for k in EFFECT_KEYS):
        return 'nothing'
    return 'other'


def is_free(e):
    return ((e.get('gold') or 0) >= 0 and (e.get('rgold') or 0) >= 0 and not e.get('culture'))


def check():
    problems = []
    seen = set()
    for k, eng, kind, s in texts():
        if k in seen:
            problems.append('duplicate text key %s' % k)
        seen.add(k)
        try:
            eng.encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII' % k)
        for ch in '<>&"[]':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - ALLOWED[kind]:
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - ALLOWED[kind])))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind == 'body' and not (BODY_WORDS[0] <= n <= BODY_WORDS[1]):
            problems.append('%s: popup body has %d words (want %d-%d)' % (k, n, BODY_WORDS[0], BODY_WORDS[1]))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng):
            problems.append('%s: world news should name the civilization and the city' % k)
    names = [s['name'] for s in STORIES]
    if WEIGHT != -1 or HOOK != 'hzAtlasStoryTurn':
        problems.append('review A AV-1: iWeight -1 and the PythonCanDo pacer are required')
    if sorted(ORDER) != sorted(AN_NAMES) or len(set(ORDER)) != len(ORDER):
        problems.append('ORDER does not list each AN wonder once')
    elif names != ORDER:
        problems.append('stories are not emitted in ORDER')
    else:
        for k in range(SLOTS):
            group = [n for r, n in enumerate(ORDER) if r % SLOTS == k]
            cl = [c for n in group for c, ms in CLIMATE.items() if n in ms]
            if len(cl) != len(group):
                problems.append('slot %d: a wonder without a climate class' % k)
            elif len(set(cl)) != len(cl) and k not in (10, 11):
                problems.append('slot %d holds two wonders of one climate: %s' % (k, group))
    if sorted(names) != sorted(AN_NAMES):
        problems.append('stories do not match the AN wonder list: missing %s, extra %s' % (
            sorted(set(AN_NAMES) - set(names)), sorted(set(names) - set(AN_NAMES))))
    if len(set(names)) != len(names):
        problems.append('duplicate story')
    per_era = collections.Counter(s['era'] for s in STORIES)
    for era in ERA_TITLES:
        if not (3 <= per_era[era] <= 4):
            problems.append('era %s has %d stories (want 3-4)' % (era, per_era[era]))
    for s in STORIES:
        nm = s['name']
        if not s['techs']:
            problems.append('%s: no technology prerequisite' % nm)
        if s['obsolete'] and not s['why_obsolete']:
            problems.append('%s: obsolete tech without a reason' % nm)
        if len(s['events']) != 3:
            problems.append('%s: %d choices (want 3)' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            problems.append('%s: choices are not of three different kinds (%s)' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            problems.append('%s: no choice that costs nothing' % nm)
        if s['text'].count(s['title'].split()[0]) and False:
            pass
        for i, e in enumerate(s['events'], 1):
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold differ in sign' % (nm, i))
            gain = max(0, (e.get('gold') or 0)) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[s['era']]:
                problems.append('%s_%d: gold gain %d above the era envelope' % (nm, i, gain))
            if (e.get('gold') or 0) < 0 and -e['gold'] > GOLD_GAIN_MAX[s['era']] // 2:
                problems.append('%s_%d: gold cost above half the era envelope' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX[s['era']]:
                problems.append('%s_%d: culture above the era envelope' % (nm, i))
            if (e.get('happy') or 0) > 1 or (e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy / health above 1' % (nm, i))
            if e.get('spec') and e['spec'][1] != 1:
                problems.append('%s_%d: more than one free specialist' % (nm, i))
            if e.get('plot'):
                if e['plot'][1] != 1:
                    problems.append('%s_%d: plot yield other than +1' % (nm, i))
                if nm in PEAKS:
                    problems.append('%s_%d: plot yield on a peak wonder' % (nm, i))
            if (e.get('happyturns') or 0) > 10:
                problems.append('%s_%d: more than 10 festival turns' % (nm, i))
        for x in (s['title'], s['people'], s['source']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
        if NAMED[nm] not in s['text']:
            problems.append('%s: the popup does not name the wonder (%r)' % (nm, NAMED[nm]))
    return problems


def describe(e):
    parts = []
    if e.get('gold'):
        g = e['gold']
        parts.append(('gold %d-%d' % (g, g + (e.get('rgold') or 0))) if g > 0 else ('costs %d gold' % -g))
    if e.get('culture'):
        parts.append('%d culture' % e['culture'])
    if e.get('happy'):
        parts.append('+1 happy')
    if e.get('health'):
        parts.append('+1 health')
    if e.get('happyturns'):
        parts.append('%d festival turns' % e['happyturns'])
    if e.get('spec'):
        parts.append('free %s' % e['spec'][0].replace('SPECIALIST_', '').title())
    if e.get('plot'):
        parts.append('+1 %s on the wonder' % e['plot'][0].replace('YIELD_', '').lower())
    return ', '.join(parts) or 'nothing'


def table():
    rows = ['| Wonder | Story | Era | Prereq / obsolete | Choices | People | Source |', '|---|---|---|---|---|---|---|']
    for s in STORIES:
        rows.append('| %s | %s | %s | %s / %s | %s | %s | %s |' % (
            s['name'], s['title'], ERA_TITLES[s['era']], ', '.join(t[5:] for t in s['techs']),
            ', '.join(t[5:] for t in s['obsolete']) or '-',
            ' / '.join('%s (%s)' % (e['desc'], describe(e)) for e in s['events']), s['people'], s['source']))
    return '\n'.join(rows)


NOTES_HEAD = '''# Batch AV - Voices of the wild, Earth (round 6 "Atlas")

Generated by `_work/gen_av.py` (the one table); checked by `_work/verify_av.py`. Do not hand-edit.

## What it is

28 random event triggers `EVENTTRIGGER_HZ_AV_<NAME>`, one per new Earth natural wonder of batch AN
(`FEATURE_PLATY_HZ_NW_<NAME>`), each with three choices `EVENT_HZ_AV_<NAME>_1..3` (84 events, 140 text keys).
Each tells one true story of the place - or a legend of its people, told as a legend - as if it happened now to the
city that keeps the wonder: the city with the wonder's own "Wonder of Nature" building of batch AB
(`BUILDING_HZ_WONDER_OF_NATURE_<NAME>`, 10 hammers, Language, `PrereqOrFeature` = that wonder, never obsolete, never
replaced).

## Engine pattern (ENGINE_FACTS_R6 C9 / C10; line numbers of `HZ\\engine\\c2c\\Sources`, read 2026-11-13)

* Trigger shape (team-lead decision after review A and AY's cost note - no whole-map scans): `bPickCity 1`,
  `BuildingsRequired` = exactly `BUILDING_HZ_WONDER_OF_NATURE_<NAME>`, `iNumBuildings 1`, `iNumPlotsRequired 1`,
  `FeaturesRequired` = exactly that wonder, NO `bOwnPlot`, `iWeight -1`, `PythonCanDo hzAtlasStoryTurn`, not recurring.
* How the engine runs it (`CvPlayer::initTriggeredData`, `CvPlayer.cpp` 20911):
  * 20956-20975: `bPickCity` -> `pickTriggerCity` (22971-22999) loops over the player's cities and keeps those whose
    `CvCity::getTriggerValue` (`CvCity.cpp` 18494-18504) is not MIN_INT, i.e. `CvCity::isEventTriggerPossible`
    (18322) passes; its building test (18341-18355) needs the listed building ACTIVE (`isActiveBuilding`, 14239). A
    civilization without the building returns NULL here, before any plot is looked at or anything is allocated.
  * 20966-20973: with `iNumPlotsRequired` the plots searched are ONLY that city's 37 (`pCity->plots(NUM_CITY_PLOTS,
    true)`, `NUM_CITY_PLOTS` 37 in `CvDefines.h` 111, home plot skipped), each through `CvPlot::canTrigger`
    (`CvPlot.cpp` 11996; without `bOwnPlot` any owner passes). The building's `PrereqOrFeature` (current radius, at
    construction) puts the wonder among them. No qualifying plot -> NULL at 21110-21116 (tried again next turn).
  * 21104: the plot is drawn among the qualifying plots (only the wonder's own plot can qualify); the city stays the
    picked one (21106 only fills a missing city).
  * 21205-21223: the required building is recorded as the trigger's building (unused by the texts).
  * 21337-21342: then `PythonCanDo` (the pacer); False deletes the trigger data at once (`deleteEventTriggered`), so
    waiting for the turn slot leaks nothing.
  * 21374: `%s2_city` = the picked city's name; city effects (`CvPlayer::canDoEvent` 21528-21535, `applyEvent`
    22032-22035) act on that city; `PlotExtraYields` acts on the trigger plot = the wonder (21895-21901).
* Consequences: a civilization without the building costs one loop over its cities per eligible story per turn; the
  story's city is the one beside the wonder (not merely the nearest); with two keeper cities one is drawn at random.
  Without `bOwnPlot`, a wonder plot that has fallen inside another civilization's borders still qualifies, and a
  plot-yield reward would then improve that foreign plot - a rare case, accepted (the building rule itself accepts an
  unowned wonder plot).
* Wording: the stories are told by and to the people of the keeper city. Stories of first sight (Galapagos, Iguazu,
  Bungle Bungle, Chocolate Hills, Richat) are about particular travellers, crews and outsiders, which still reads true
  for a city that already honours the place.
* Choices are city events (`bPickCity 1` on each EventInfo): culture, happiness, health, festival turns and free
  specialists land in that city. `PlotExtraYields` lands on the wonder's own plot (always applicable, additive,
  permanent) - offered only on non-peak wonders (Matterhorn, Torres del Paine, Kailash and Mount Erebus are
  `bCountsAsPeak` in AN and yield nothing until Mountaineering, so they get no plot reward).
* Never `iFeatureChange`, no bonus / improvement / route change, nothing that can touch the wonder.
* Round-4 hazards: no `iFood`, no `BuildingExtra*`, no `iTechPercent` at all (so the int32 guard is not needed),
  every trigger has at least one choice that costs nothing (no gold cost, culture, tech, population, building) - in
  most stories the "leave it be" choice, sometimes a free yield, specialist or festival. Culture choices may be greyed
  out in a city at the culture ceiling; a free choice always remains.
* Firing (review A, AV-1): `iPercentGamesActive 100`, `iWeight -1`, not recurring, and
  `<PythonCanDo>hzAtlasStoryTurn</PythonCanDo>` - batch AY's stateless pacer in HzAtlas: a story may fire only on
  its own turn slot, game turn modulo 12 == its rank modulo 12, where the rank is its position in XML FILE ORDER among
  the `EVENTTRIGGER_HZ_AV_*` triggers. A weighted story (the first version had 60) would have waited hundreds of turns:
  one event is drawn on 7-10 percent of turns from a pool weighing thousands. Now every owner sees each story once,
  within twelve turns of holding the wonder and knowing the tech; at most a few stories share a turn, even right after
  a Great Survey. A False from the hook deletes the trigger data at once (`CvPlayer::initTriggeredData` 21337-21342),
  so waiting for the slot leaks nothing. The -1 leak rule (ROUND5_GUIDE rule 9) holds: every story keeps a choice that
  is always applicable (no gold cost, culture, tech or population).
* File order: generated from `ORDER` in the generator, not by era. Slot k holds ranks k, k+12 (and k+24 for k < 4).
  Wonders that share terrain, and so tend to sit in one region of a map (cold / dry / wet-tropical), are spread over
  different slots: slots 0-3 hold one cold, one dry and one wet story, slots 4-7 a cold and a wet one, slots 8-9 a dry
  and a wet one, slots 10-11 two dry wonders that share no terrain. DO NOT REORDER the XML by hand.
* No `ObsoleteTechs` any more (review A, AV-2): with the pacer a story fires within twelve turns of eligibility, and a
  window would only hide stories from a civilization that receives its wonders late through the Great Survey. The
  stories that dated were retold so that they read true in any age: Richat is now the finding of the old toolmakers'
  camps; the Maelstrom story is told by pilots who have learned the tides (the old monster charts are history); Dallol
  taxes the caravans instead of minting salt; the Galapagos ship loses no horses; Heaven Lake's officials are sent by
  "the rulers", not a court; the sequoia story is a quarrel over a grove, with Dowd's disbelieved report as history.
* Magnitudes: round-4 QA era envelope (gold gain P 60 ... N 5000, culture P 120 ... N 3000), permanent happy / health
  +1, one free specialist, plot +1, festival up to 8 turns, one gold cost (Tsingy, 50 gold). Since the stories no
  longer expire, an early-age story met late gives small numbers - a story, not a prize.
* AI (review A, AV-3): `AI_eventValue` takes gold at face value, so AI owners usually take the gold choice where there
  is one, else the specialist or the plot yield. Expected; no change.

## Art

`art_AV.tsv`: 28 alias rows `hz_av_<name>  event  = hz_nw_<name>` - the wonder's discovery picture (batch AN)
cropped square to 256x256; no new painting. `EventArt` = `Art/Event_Images/Horizons/hz_av_<name>.dds`.

## Validation

`python HZ\\tools\\hz_validate.py HZ\\staging\\AV` reports 28 errors until batch AY's patch exists, all "Python function
hzAtlasStoryTurn (in <PythonCanDo>) is neither in the live CvRandomEventInterface.py nor added by a staged core-patch
script": the hook is written by author-AY (HzAtlas + a thin wrapper in CvRandomEventInterface.py). The 28 AN features
now resolve. `verify_av.py` requires the -1 weight and the hook on every trigger and prints the rank / slot table.

## Stories (age, choices, people, sources)

'''

NOTES_TAIL = '''

## Doubts and choices made

* Tsingy: the Vazimba-tomb tradition and the fady on the caves of the Manambolo gorge are reported by park and
  travel sources, not by ethnography I could read; told as "the Sakalava say". The honey hunters are framing.
* Zhangjiajie: the Zhang Liang story is a local legend; the oldest written record of the name (1631) concerns a Ming
  officer - the popup says so.
* Heaven Lake: Umuna's 1677 expedition and the sacrifices are in Elliott (2000) and Wang Hsueh-ling; that he knelt
  at the lake is my compression of his report of reaching the summit; the details of his narrative could not be read
  online (paywall).
* Bear Lodge: told in a general form (seven sisters, a bear, the rock that grew, the sisters became stars); Kiowa
  tellings make them the Big Dipper, others the Pleiades - the popup does not name the stars.
* Derinkuyu: the year it opened to visitors differs between sources (1965 / 1969) and is left out.
* Perito Moreno: ten thousand watched the 2004 rupture (MercoPress); the live television coverage is reported for the
  2006 collapse (Reuters), so the popup says "when it happened again two years later".
* Twelve Apostles: renamed "The Apostles" about 1922 (while the road was being built), "Twelve" added later
  (round-6 fact-check, R6_facts_misc.md); the popup gives no year; "the tourist board" is not
  named - "somebody" wanted a grander name.
* Monument Valley: Goulding's refusal to leave the studio is a well-known anecdote, told as "the story goes".
* Richat (retold): "among the richest of their kind" follows the Wikipedia summary ("some of the densest known
  concentrations of Acheulean stone tools"); the travellers are framing.
* Iguazu: "Guarani guides" is only weakly sourced, so the popup says "through Guarani country"; the year at the
  falls is 1541 or January 1542.
* Fact-check by a research subagent (28 items, none false) was applied: no hill count, no Deadvlei age, no
  "stable glacier", no Han founding year beyond "more than two thousand years ago".
* The world-news lines name the event city with `%s2_city`; for a remote wonder that may be a city some way off.
'''


def write_notes():
    with open(os.path.join(OUT, 'notes_AV.md'), 'w', encoding='ascii', newline='\n') as f:
        f.write(NOTES_HEAD + table() + '\n' + NOTES_TAIL)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('per era: %s' % ', '.join('%s %d' % (ERA_TITLES[e], sum(1 for s in STORIES if s['era'] == e)) for e in ERA_TITLES))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
