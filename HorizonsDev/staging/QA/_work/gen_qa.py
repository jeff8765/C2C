# -*- coding: utf-8 -*-
"""gen_qa.py - single source of truth for Horizons batch QA (round 4 "Curiosities": happy accidents).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_QA_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_QA_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_QA_CIV4GameText.xml
    art_requests_QA.tsv

Derived from staging/EE/_work/gen_ee.py (round 2, plot triggers) and staging/OE/_work/gen_oe.py (round 3).  Everything is
declared in the DATA section; the emitters keep the element order of C2C_CIV4EventSchema.xml and the self-checks at the
end enforce the batch rules (notes_QA.md, memory note c2c-event-authoring-gotchas.md, ROUND4_GUIDE.md "Tools for fun
events").  Do not hand-edit the XML.
Run:  python gen_qa.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

TRIGGERS = []
ERA_TITLES = collections.OrderedDict([
    ('P', 'Prehistoric'), ('A', 'Ancient'), ('C', 'Classical'), ('M', 'Medieval'), ('R', 'Renaissance'),
    ('I', 'Industrial'), ('T', 'Atomic'), ('N', 'Information'), ('F', 'Nanotech to Stellar (invented)'),
])
WANT_PER_ERA = {'P': 3, 'A': 3, 'C': 2, 'M': 2, 'R': 1, 'I': 1, 'T': 1, 'N': 1, 'F': 2}


def ev(desc, **fx):
    """One choice (or follow-up).  Keyword effects:
    gold, rgold (iGold / iRandomGold, game-speed scaled), culture (city culture burst), techpct (iTechPercent),
    tech (named Tech for techpct; default = current research), happy, health (permanent, city), anger (iHurryAnger),
    happyturns (iHappyTurns), spec=[(specialist, n)] (permanent free specialists in the city),
    bxc=[(building, commerce, n)] (BuildingExtraCommerces, picked city only), bonus (BonusType + iBonusChange 1 on the
    trigger's plot), plot=[(yield, n)] (PlotExtraYields on the trigger's plot), add=[(index, chance)] (AdditionalEvents),
    followup=True, local=text (LocalInfoText of a follow-up), aivalue
    """
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, era, weight, news, text, events, art, history, cond, summary, buildings=None, techs=None,
            obsolete=None, plot=None):
    TRIGGERS.append(dict(name=name, era=era, weight=weight, news=news, text=text, events=events, art=art,
                         history=history, cond=cond, summary=summary, buildings=buildings or [], techs=techs or [],
                         obsolete=obsolete or [], plot=plot))


CULTURE, GOLD, RESEARCH = 'COMMERCE_CULTURE', 'COMMERCE_GOLD', 'COMMERCE_RESEARCH'
COMMERCE_Y = 'YIELD_COMMERCE'
# Placement of the resources an event can make appear (CvPlot::canHaveBonus): the trigger's plot conditions are set so
# that a picked plot can host the resource unless it already carries one (verify_qa.py re-derives this from the XML).
SILK_FEATURES = ['FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT', 'FEATURE_JUNGLE', 'FEATURE_BAMBOO']
SILK_TERRAINS = ['TERRAIN_GRASSLAND', 'TERRAIN_MARSH', 'TERRAIN_PLAINS', 'TERRAIN_LUSH', 'TERRAIN_MUDDY']
IRON_HILL_TERRAINS = ['TERRAIN_ROCKY', 'TERRAIN_BADLAND', 'TERRAIN_JAGGED', 'TERRAIN_BARREN', 'TERRAIN_DESERT',
                      'TERRAIN_SCRUB', 'TERRAIN_PLAINS', 'TERRAIN_GRASSLAND', 'TERRAIN_LUSH', 'TERRAIN_TAIGA',
                      'TERRAIN_TUNDRA']
# Overflow guard for a current-research iTechPercent that could still be offered in the Stellar era: a mandatory
# prerequisite of TECH_KARDASHEV_ASCENSION (gotchas note).
GUARD = 'TECH_STELLAR_ENGINE'

# ====================================================================================== DATA
# ------------------------------------------------------------------ Prehistoric
trigger('QA_FOOLS_GOLD', 'P', 25,
        buildings=['BUILDING_FLINT_KNAPPER', 'BUILDING_FIRE_PIT'], obsolete=['TECH_FIRE_MAKING'],
        cond='Flint Knapper or Fire Pit in the city; until Fire Making',
        summary='throw the yellow stone away (nothing) / strike it again and teach the knappers (10 pct of current research) / a striker and tinder for every hunter (+1 happy)',
        history='The usual account of how people learned to make fire on demand: flint struck against pyrite (fool\'s '
                'gold) throws sparks hot enough to light dry tinder such as tinder fungus. Sorensen, Claud and Soressi '
                '(Scientific Reports, 2018) found wear on Neanderthal hand axes from France, about 50,000 years old, that '
                'they read as the marks of striking pyrite to make fire. Who first did it, and how, nobody knows.',
        news='A flint knapper of the %s1_civ_adjective camp at %s2_city struck the wrong stone and made fire without a '
             'hearth.',
        text='A flint knapper of %s2_city picked up the wrong stone: a glittering yellow lump that looks like gold and is '
             'worth nothing. He struck it with his flint, and the sparks set a tuft of dry fungus smoldering. Until now '
             'the camp kept its fire alive night and day, and begged embers when it died. Now a child can make fire '
             'anywhere. So goes the usual story of how fire-making began, and some Neanderthal hand axes, about fifty '
             'thousand years old, seem to carry the wear of it.',
        art=('Fool\'s gold', 'Inside a Stone Age camp of hide tents at dusk, a startled flint knapper sits cross-legged on '
             'the ground holding a glittering brassy-yellow lump of fool\'s gold in one hand and a flint in the other. A '
             'bright shower of sparks has just fallen into a little heap of dry fungus at his feet, which is starting to '
             'smoke. The camp\'s people stare in amazement, and the old fire-keeper beside the big hearth clutches her '
             'ember pot and looks deeply offended.',
             'Dusk blues with bright orange sparks and the golden glint of the stone; comic; no text.'),
        events=[
            ev('Throw the yellow stone away. Fire lives in the hearth.'),
            ev('Strike it again, and teach every knapper the trick.', techpct=10),
            ev('Give every hunter a striker and a pouch of tinder.', happy=1),
        ])

trigger('QA_HOT_STONES', 'P', 25,
        buildings=['BUILDING_BUTCHERY'], obsolete=['TECH_POTTERY'],
        cond='Butchery in the city; until Pottery',
        summary='fish the stones out (nothing) / try every kind of stone (10 pct of current research) / boil the elders\' meat soft every day (+1 health)',
        history='Stone boiling: water in a hide, a skin, a basket or a pit is brought to the boil by dropping in stones '
                'heated in the fire, a method recorded among many peoples. Archaeologists think it is older than pottery; '
                'the fire-cracked rock it leaves behind is one of the commonest finds at prehistoric camps. How it was first '
                'found is not recorded; the popup tells the obvious story.',
        news='A cook of the %s1_civ_adjective camp at %s2_city has made water boil without a pot.',
        text='A cook of %s2_city, tired of waiting for a hide bag of water to warm beside the fire, dropped in a hot stone '
             'from the hearth to hurry it. The water hissed. She dropped in another, and another, until it rolled and '
             'bubbled, and the tough meat she threw in came out soft enough for the oldest grandmother to chew. '
             'Archaeologists think people boiled water this way long before anyone made a pot, and the cracked stones it '
             'leaves behind turn up at old camps all over the world.',
        art=('Hot stones', 'A Stone Age camp beside a river: a woman cook uses two forked sticks to lift a glowing red-hot '
             'stone out of the hearth and drop it into a sagging leather bag of water slung from a frame of poles; the '
             'water is bubbling furiously and steam pours off it. A pile of cracked stones lies beside the bag, children '
             'crowd round in amazement, and a smiling grandmother happily chews a piece of soft meat.',
             'Warm firelight and white steam, earthy browns and river greens; cheerful; no text.'),
        events=[
            ev('Fish the stones out. Cold water never burned anyone.'),
            ev('Try it with every kind of stone, and see which ones crack.', techpct=10),
            ev('Boil the elders\' meat soft, every day.', health=1),
        ])

trigger('QA_STOMACH_BAG', 'P', 25,
        buildings=['BUILDING_DAIRY_BARN'], obsolete=['TECH_CUISINE'],
        cond='Dairy Barn in the city; until Cuisine',
        summary='throw it out (nothing) / ask how it happened (10 pct of current research) / make more for the winter (+1 health)',
        history='The traditional tale of the first cheese: a traveler (usually an Arab merchant) carried milk in a pouch '
                'made from an animal stomach and found it split into curds and whey. Rennet, the enzyme that curdles milk, '
                'does come from the stomach of a young calf; some of the oldest chemical traces of cheese making are on '
                'pottery sieves from Kuyavia, Poland, about 7,000 years old.',
        news='A herder of the %s1_civ_adjective camp at %s2_city has come home from the pastures with milk that turned '
             'into something new.',
        text='A herder of %s2_city came home from the summer pastures with his milk spoiled. He had carried it in a bag '
             'sewn from a calf\'s stomach, and the sun and the bag between them had split it into sour water and soft '
             'white lumps. He ate the lumps anyway, being hungry, and has talked of nothing else since. They keep for '
             'weeks, he says. The old story of the first cheese goes just like this, and chemistry agrees: a calf\'s '
             'stomach holds the very thing that curdles milk.',
        art=('The stomach bag', 'A sunburnt herder in a simple wool tunic sits on a rock among grazing cattle on a summer '
             'hillside, holding open a leather pouch. Inside the pouch the milk has turned into white curds swimming in '
             'pale whey; he is popping a curd into his mouth with a look of surprised delight, while his dog sits beside '
             'him watching hopefully.',
             'Bright summer greens and blues, warm sunlight; cheerful; no text.'),
        events=[
            ev('Tell him to throw it out and wash that bag.'),
            ev('Ask him exactly which bag, how warm and how long.', techpct=10),
            ev('Make more on purpose and keep it for the winter.', health=1),
        ])

# ------------------------------------------------------------------ Ancient
trigger('QA_COCOON_IN_THE_CUP', 'A', 50,
        plot=dict(features=SILK_FEATURES, terrains=SILK_TERRAINS),
        techs=['TECH_APICULTURE', 'TECH_TEXTILE_LOOM'], obsolete=['TECH_SERICULTURE'],
        cond='a forest, jungle or bamboo plot on grassland, plains, lush, marsh or muddy land in the city radius; '
             'while Sericulture can be researched (Apiculture and Textile Loom known)',
        summary='a fresh cup (nothing) / reel the thread (10 pct toward Sericulture) / plant mulberries (a Silk resource appears on the plot)',
        history='Chinese legend: Leizu (Xiling Shi), wife of the Yellow Emperor, found silk when a cocoon fell into her '
                'cup of hot water (tea in many versions) under a mulberry tree, and taught people to raise silkworms and '
                'reel silk.',
        news='A cocoon that fell into a cup of hot water has started something new in the %s1_civ_adjective city of '
             '%s2_city.',
        text='The wife of the chief of %s2_city was sipping a cup of hot water in the mulberry grove when a white cocoon '
             'dropped from the branches into it. Fishing it out, she caught a loose end, and a single thread came away, '
             'and kept coming: finer than a hair, stronger than it had any right to be, and long enough to wind around '
             'the whole courtyard. Chinese legend tells much the same of Leizu, wife of the Yellow Emperor, and credits '
             'her with the first silk.',
        art=('The cocoon in the cup', 'In a shady grove of mulberry trees, an elegant woman in long ancient Chinese robes '
             'sits on a low stool with a steaming cup. She is drawing a single impossibly long, gleaming white thread out '
             'of a small cocoon floating in the cup; the thread loops across the grass and around a tree trunk. Fat '
             'silkworms munch the leaves above her, and a young maid watches open-mouthed.',
             'Soft green shade, silver-white thread catching the light; delicate and wondering; no text.'),
        events=[
            ev('Fish it out and pour her a fresh cup.'),
            ev('Wind the thread on a reel and see how far it runs.', tech='TECH_SERICULTURE', techpct=10),
            ev('Plant mulberries in the grove and keep the worms.', bonus='BONUS_SILK'),
        ])

trigger('QA_LEAVES_IN_THE_POT', 'A', 50,
        buildings=['BUILDING_HEALERS_HUT'],
        techs=['TECH_CONSCIOUSNESS', 'TECH_STANDARDIZATION', 'TECH_FERMENTATION'], obsolete=['TECH_FOLK_MEDICINE'],
        cond='Healer\'s Hut in the city; while Folk Medicine can be researched (Consciousness, Standardization and '
             'Fermentation known)',
        summary='boil it again (nothing) / taste every leaf (10 pct toward Folk Medicine) / boil every drink with leaves (+1 health)',
        history='Chinese legend: the Divine Farmer, Shen Nong, who tasted every herb, discovered tea when leaves blew into '
                'water he was boiling. Lu Yu\'s Classic of Tea (eighth century) says that tea as a drink began with Shen '
                'Nong.',
        news='Leaves blown into a healer\'s pot have given the %s1_civ_adjective city of %s2_city a new drink.',
        text='The old healer of %s2_city, who insists that every drop the sick drink must first be boiled, was heating '
             'water under a wild bush when the wind blew a few leaves into his pot. The water turned the color of amber '
             'and smelled of hay and flowers. He drank it, naturally, since he tastes everything, and declares that it '
             'clears the head and settles the stomach. The Classic of Tea, written in the eighth century, says tea as a '
             'drink began with the legendary Divine Farmer, Shen Nong.',
        art=('Leaves in the pot', 'Under a wild tea bush on a misty green hillside, an old healer with a long white beard '
             'kneels beside a small bronze pot steaming over a little fire. A gust of wind is blowing a few green leaves '
             'into the pot, and the water has turned amber. He sniffs it with an expression of enormous interest; beside '
             'him his basket overflows with dozens of different herbs, roots and mushrooms.',
             'Misty greens, warm amber in the pot; calm and a little comic; no text.'),
        events=[
            ev('Fish out the leaves and boil the water again.'),
            ev('Let him taste every leaf in the hills, as he insists.', tech='TECH_FOLK_MEDICINE', techpct=10),
            ev('Boil every drink in the city, with a few leaves in it.', health=1),
        ])

trigger('QA_NATRON_BEACH', 'A', 50,
        buildings=['BUILDING_BEACH_SAND_GATHERER'],
        techs=['TECH_BRONZE_WORKING', 'TECH_CENTRAL_HEATING'], obsolete=['TECH_GLASS_BLOWING'],
        cond='Beach Sand Gatherer in the city; while Glass Blowing can be researched (Bronze Working and Central '
             'Heating known)',
        summary='let them sail on (nothing) / find out what melted (10 pct toward Glass Blowing) / sell the lumps as jewels (gold 50-90)',
        history='Pliny the Elder, Natural History 36.191: natron merchants landed at the mouth of the river Belus, propped '
                'their cooking pots on lumps of natron, and found streams of glass in the sand; he tells it as hearsay. '
                'Modern writers doubt a cooking fire gets hot enough; glass was being made in Mesopotamia long before.',
        news='Merchants cooking supper on the beach below the %s1_civ_adjective city of %s2_city have melted the sand '
             'into glass.',
        text='A ship of natron merchants put in below %s2_city last night. Finding no stones on the beach to prop up their '
             'cooking pots, they used lumps of their own cargo. By morning the natron and the sand under the fire had run '
             'together into streaks of something hard, clear and faintly green, like water that had forgotten to flow. '
             'Pliny the Elder tells this story of merchants on a Phoenician beach. Modern historians doubt that '
             'a cooking fire ever gets that hot.',
        art=('The natron beach', 'Dawn on a sandy Mediterranean beach: a beached wooden merchant ship with a striped '
             'square sail, and the smoking remains of a campfire where the cooking pots stand propped on white lumps of '
             'mineral. Around the ashes the sand has melted into glistening streaks of green glass. One sailor pokes at '
             'it with a stick, another holds a glassy lump up to the rising sun, and a third is still asleep.',
             'Pink and gold dawn light, glittering green glass; quietly comic; no text.'),
        events=[
            ev('Scrape the pots and let the merchants sail on.'),
            ev('Find out what melted, and how hot the fire was.', tech='TECH_GLASS_BLOWING', techpct=10),
            ev('Buy the clear lumps and sell them as jewels.', gold=50, rgold=40),
        ])

# ------------------------------------------------------------------ Classical
trigger('QA_EUREKA', 'C', 30,
        buildings=['BUILDING_JEWELER'], techs=['TECH_MATHEMATICS'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='Jeweler in the city; Mathematics; until Medieval Lifestyle',
        summary='let him run (5 festival turns) / a stipend and a bath (1 free Scientist) / test every crown in water (+1 gold on the Jeweler)',
        history='Vitruvius, On Architecture IX, preface: King Hiero of Syracuse suspected that the contractor had mixed '
                'silver into a gold crown vowed to a temple as an offering; Archimedes noticed the bath overflowing as he '
                'got in and ran home naked '
                'shouting heureka. Vitruvius wrote some two centuries later; Galileo doubted the method.',
        news='A philosopher of the %s1_civ_adjective city of %s2_city has run naked through the market, shouting that '
             'he has found it.',
        text='A crown of pure gold was made as an offering for the temple of %s2_city, and rumor says the goldsmith kept '
             'some of the gold and made up the weight with silver. The city\'s cleverest philosopher was asked to find out '
             'without melting the crown. This morning he stepped into a full bath, watched the water spill over, and ran home '
             'through the market without his clothes, shouting that he had found it. He asks for the crown, a bowl of '
             'water and a towel. Vitruvius tells this of Archimedes.',
        art=('Eureka', 'A busy ancient Greek marketplace of white stone and colorful stalls: a bearded philosopher, '
             'dripping wet and wearing only a towel that is slipping, runs through the crowd with his arms raised in '
             'triumph and his mouth open in a shout, a golden laurel crown in one hand. Traders and shoppers stare, a '
             'woman covers a child\'s eyes, and a small dog chases after him.',
             'Bright Mediterranean daylight; slapstick but tasteful (towel, no nudity); no text.'),
        events=[
            ev('Let him run. The city has not laughed like this in years.', happyturns=5),
            ev('Give the philosopher a stipend, and a bath of his own.', spec=[('SPECIALIST_SCIENTIST', 1)]),
            ev('Test every crown and every coin in water from now on.', bxc=[('BUILDING_JEWELER', GOLD, 1)]),
        ])

trigger('QA_STICKY_SANDALS', 'C', 30,
        plot=dict(plot_type=1, terrains=IRON_HILL_TERRAINS),
        techs=['TECH_CLASSICAL_LIFESTYLE'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='hills (not marsh, dunes, frozen or salt land) in the city radius; Classical Lifestyle; until Medieval '
             'Lifestyle',
        summary='fetch his sandals (nothing) / does the stone have a soul (10 pct of current research) / dig into the hill (an Iron resource appears on the plot)',
        history='Pliny the Elder, Natural History 36.127, citing the poet Nicander: the magnet is named after its '
                'discoverer, the herdsman Magnes, who found it on Mount Ida when the nails of his shoes and the tip of '
                'his staff stuck to it. Aristotle reports that Thales said the lodestone has a soul because it moves iron.',
        news='A shepherd of the %s1_civ_adjective city of %s2_city has been held fast to a hillside by his own sandals.',
        text='A shepherd grazing his flock in the hills above %s2_city found himself stuck to the mountain. The iron nails '
             'in his sandals and the iron tip of his staff clung to a dark rock so hard that he had to unlace his sandals '
             'and walk home barefoot. A crowd has gone up to look, and their needles and knife blades cling to the rock '
             'too. Pliny, quoting an older poet, says the magnet takes its name from just such a shepherd, Magnes.',
        art=('Sticky sandals', 'On a dry rocky hillside, a young shepherd in a short tunic is stuck: one hobnailed sandal '
             'and the iron tip of his staff are clamped to a dark, glinting boulder, and he leans back pulling with both '
             'arms, red in the face. His sheep watch with mild interest. A knife, a few nails and a bronze-and-iron '
             'brooch cling to the side of the rock.',
             'Dry Mediterranean hills, blue sky, dark metallic rock; comic; no text.'),
        events=[
            ev('Fetch his sandals and leave the rock in peace.'),
            ev('Let the philosophers argue whether the stone has a soul.', techpct=10),
            ev('Dig into the hill. A rock that loves iron may be iron.', bonus='BONUS_IRON_ORE'),
        ])

# ------------------------------------------------------------------ Medieval
trigger('QA_DANCING_GOATS', 'M', 40,
        plot=dict(bonuses=['BONUS_COFFEE']),
        techs=['TECH_MEDIEVAL_LIFESTYLE'], obsolete=['TECH_RENAISSANCE_LIFESTYLE'],
        cond='a Coffee resource in the city radius; Medieval Lifestyle; until Renaissance Lifestyle',
        summary='fence off the bushes (nothing) / the brew for the night prayers (1 free Priest) / roast and sell the beans (+1 commerce on the coffee plot)',
        history='The legend of the goatherd (usually called Kaldi) whose goats danced after eating coffee berries, and of '
                'the monks who used the brew to stay awake through night prayers; first written down by Antoine Faustus '
                'Nairon in the seventeenth century.',
        news='The goats of a %s1_civ_adjective herder near %s2_city have taken to dancing all night.',
        text='A goatherd came running down from the hills above %s2_city to report that his goats have gone mad. They have '
             'been eating the red berries of a glossy bush on the slope, and now they leap, butt and dance on their hind '
             'legs half the night. He tried the berries himself, and danced too. The monks he told were scandalized, '
             'then curious, and then awake until dawn. The story of the dancing goats was first written down in the '
             'seventeenth century, and coffee houses still tell it.',
        art=('The dancing goats', 'A sunny green highland slope dotted with glossy dark-leaved shrubs heavy with red '
             'berries. Several goats are dancing on their hind legs, leaping and spinning with comic glee. A young '
             'goatherd in a white cloth wrap stares at them in disbelief, a red berry halfway to his mouth, while in the '
             'background a robed monk with a lantern climbs the path toward them.',
             'Bright highland greens and bright red berries, sunny; joyful slapstick; no text.'),
        events=[
            ev('Fence off the bushes. Goats should sleep at night.'),
            ev('Give the berries to the monks for their night prayers.', spec=[('SPECIALIST_PRIEST', 1)]),
            ev('Roast the beans and sell the brew in the market.', plot=[(COMMERCE_Y, 1)]),
        ])

trigger('QA_BOOK_OF_WARNINGS', 'M', 30,
        buildings=['BUILDING_ALCHEMISTS_LAB'], obsolete=['TECH_GUNPOWDER'],
        cond='Alchemist\'s Lab in the city; until Gunpowder',
        summary='write it in the book of warnings (nothing) / make it again outdoors (10 pct of current research; 30 pct: 1 anger) / fireworks for the new year (200 culture, 10 festival turns)',
        history='The Chinese Daoist text Zhenyuan miaodao yaolue (usually dated to the mid-ninth century) warns alchemists that heating '
                'saltpeter, sulfur and realgar with honey makes smoke and flames that burn hands and faces and can burn '
                'down the house: one of the oldest known mentions of gunpowder is a warning (it gives no proportions; '
                'an alchemical formula dated 808 is older).',
        news='The alchemists of the %s1_civ_adjective city of %s2_city, seeking an elixir of life, have blown the roof '
             'off their workshop.',
        text='The alchemists of %s2_city, still searching for an elixir of life, heated saltpeter, sulfur and '
             'honey in a closed pot. The result was a roar, a sheet of flame and a workshop with no roof. Nobody '
             'was badly hurt, though several beards are gone. The senior alchemist proposes to enter the recipe in the '
             'book of warnings, so that nobody is ever foolish enough to make it again. One of the oldest known mentions '
             'of gunpowder, in a Chinese text of the ninth century, is just such a warning.',
        art=('The book of warnings', 'A medieval Chinese alchemist\'s workshop whose roof has just been blown off: smoke '
             'billows from a cracked clay pot on a brazier, roof tiles are still falling, and three alchemists in '
             'scorched robes sit stunned on the floor with sooty faces and singed beards. One of them is already writing '
             'calmly in an open book with a brush. Through the hole in the roof, the night sky.',
             'Warm orange glow and grey smoke, ink-painting flavor; comic, nobody hurt; no text or written characters.'),
        events=[
            ev('Write it in the book of warnings, and mend the roof.'),
            ev('Make it again, outdoors, with a much longer fuse.', techpct=10, add=[(4, 30)]),
            ev('Pack it into bamboo tubes and light up the new year.', culture=200, happyturns=10),
            ev('The fuse was not long enough.', followup=True, anger=1,
               local='The alchemists of %s2_city made the powder again, outdoors, with a longer fuse. It was not long '
                     'enough. Their neighbors now want the workshop moved out of town.'),
        ])

# ------------------------------------------------------------------ Renaissance
trigger('QA_TWITCHING_FROGS', 'R', 25,
        buildings=['BUILDING_ANATOMY_LAB'], obsolete=['TECH_ELECTRICITY'],
        cond='Anatomy Lab in the city; until Electricity',
        summary='send them to the kitchen (nothing) / fund the railing of legs (+2 research on the Anatomy Lab) / a public debate (500 culture)',
        history='Luigi Galvani, Bologna, 1780s (published 1791): dissected frog legs kicked when a nerve was touched with '
                'a scalpel while an electrical machine sparked, and when legs on brass hooks touched an iron railing. He '
                'called it animal electricity; Alessandro Volta said the two metals made the current and built the '
                'voltaic pile (1800), the first battery. The frog-broth story is a later legend.',
        news='Frog legs on a dissecting table have started kicking in the anatomy theater of the %s1_civ_adjective city '
             'of %s2_city.',
        text='A professor of anatomy at %s2_city was preparing frogs, some say for his wife\'s broth, when his assistant '
             'touched a nerve with a scalpel just as a spark leapt from the electrical machine across the room. The '
             'legs kicked. Now the professor hangs frog legs on brass hooks along an iron balcony, and they '
             'twitch whenever they touch the rail. He calls it animal electricity. A rival says it is the metals. Galvani '
             'and Volta had this very quarrel, and Volta built the first battery to win it.',
        art=('The twitching frogs', 'An eighteenth-century anatomy laboratory with a tall window and an iron balcony '
             'railing, along which a neat row of small frog legs hangs from brass hooks, all kicking at once. A '
             'bewigged professor in a long coat leans in with a magnifying glass, fascinated, while a cook in an apron '
             'stands in the doorway holding an empty soup pot, looking very annoyed. A glass-disc electrical machine '
             'sparks on a table.',
             'Warm candle and daylight, polished wood and brass; comic, not gory; no text.'),
        events=[
            ev('Send the frog legs to the kitchen, as planned.'),
            ev('Fund the professor and his railing of twitching legs.', bxc=[('BUILDING_ANATOMY_LAB', RESEARCH, 2)]),
            ev('Invite the rival to argue it out in public.', culture=500),
        ])

# ------------------------------------------------------------------ Industrial
trigger('QA_MAUVE', 'I', 50,
        buildings=['BUILDING_CHEMISTRY_LAB'],
        techs=['TECH_ELIXIRS_AND_TONICS', 'TECH_THERMODYNAMICS'], obsolete=['TECH_ORGANIC_CHEMISTRY'],
        cond='Chemistry Lab in the city; while Organic Chemistry can be researched (Elixirs and Tonics and '
             'Thermodynamics known)',
        summary='back to the quinine (nothing) / teach every chemist (10 pct toward Organic Chemistry) / patent and a dye works (gold 700-1200)',
        history='William Henry Perkin, aged 18, at Easter 1856 in his home laboratory in London, tried to make quinine '
                'from coal-tar aniline and got mauveine, one of the first synthetic dyes (the purples of the day were '
                'lichen dyes and murexide; Tyrian purple had ended with Byzantium); he patented it and built a dye works. '
                'By 1859 the craze was so great that Punch wrote of the mauve measles. Quinine was not synthesized until '
                '1944.',
        news='A young chemist of the %s1_civ_adjective city of %s2_city, trying to make a fever medicine, has made a '
             'purple instead.',
        text='An eighteen-year-old chemistry student of %s2_city spent his holidays in a home laboratory trying to make '
             'quinine, the fever medicine, out of coal tar. He got a black sludge. Cleaning the flask with spirit, he '
             'found the spirit turned a startling purple, and that the purple dyed silk and would not wash out. The old '
             'royal purple came from sea snails, a few drops each. This one came out of a gas works. William Perkin did this in '
             '1856, and within three years a magazine diagnosed London with mauve measles.',
        art=('Mauve', 'A cluttered Victorian attic laboratory full of glass flasks and tubing: a teenage chemist in '
             'shirtsleeves holds up a flask of vivid purple liquid, astonished, with a cleaning rag in his other hand '
             'stained the same purple. Behind him on a string hang strips of silk dyed brilliant mauve. Through the '
             'window, a sooty gasworks chimney.',
             'Gaslight and soot greys against one shockingly bright purple; no text.'),
        events=[
            ev('Pour it away and get back to the quinine.'),
            ev('Teach every chemist in the city how it was done.', tech='TECH_ORGANIC_CHEMISTRY', techpct=10),
            ev('Patent the purple and open a dye works.', gold=700, rgold=500),
        ])

# ------------------------------------------------------------------ Atomic
trigger('QA_MELTED_CHOCOLATE', 'T', 60,
        buildings=['BUILDING_RADAR_STATION', 'BUILDING_LABORATORY'],
        techs=['TECH_RADAR', 'TECH_MODERN_PHYSICS', 'TECH_MASS_MEDIA'], obsolete=['TECH_MICROWAVES'],
        cond='Radar Station or Laboratory in the city; Radar; while Microwaves can be researched (Modern Physics and '
             'Mass Media known)',
        summary='a new chocolate bar (nothing) / try popcorn in a metal box (10 pct toward Microwaves; 30 pct: 1 anger) / sell radar ranges (gold 1200-2000)',
        history='Percy Spencer, engineer at Raytheon, noticed in the 1940s that a candy bar in his pocket had melted near '
                'a working magnetron; popcorn kernels popped, and an egg exploded, by most accounts in the face of a '
                'colleague. Raytheon filed a patent for microwave cooking in 1945 and sold the first ovens, nearly as '
                'tall as a man, to restaurants, ships and railways.',
        news='An engineer at the radar works of the %s1_civ_adjective city of %s2_city has cooked an egg with radar. It '
             'exploded.',
        text='An engineer at the radar works of %s2_city was standing beside a live magnetron, the tube that powers the '
             'radar, when he found that the chocolate bar in his pocket had melted. He sent out for corn kernels, held '
             'them near the tube, and popcorn sprayed across the laboratory. Next he tried an '
             'egg. It exploded, by most accounts in the face of a colleague who leaned in to look. Percy Spencer\'s '
             'chocolate bar is the reason kitchens have microwave ovens.',
        art=('The melted chocolate bar', 'A 1940s radar laboratory with racks of glowing valves, cables and a big metal '
             'waveguide horn. An engineer in a white shirt and tie looks down in astonishment at his trouser pocket, '
             'from which melted chocolate is dripping; on the bench beside him popcorn bursts out of a paper bag in all '
             'directions, and a curious colleague in round glasses leans close to an egg that is just starting to burst.',
             'Green-grey laboratory with warm highlights; 1940s slapstick; no text or labels.'),
        events=[
            ev('Buy him a new chocolate bar and keep the radar secret.'),
            ev('Try popcorn again, in a metal box with a door.', tech='TECH_MICROWAVES', techpct=10, add=[(4, 30)]),
            ev('Sell radar ranges to the shipping lines and the railways.', gold=1200, rgold=800),
            ev('Somebody tried another egg.', followup=True, anger=1,
               local='Somebody at the radar works of %s2_city put an egg in the new box anyway. The laboratory will '
                     'smell of it for a month.'),
        ])

# ------------------------------------------------------------------ Information
trigger('QA_PIGEONS_IN_THE_HORN', 'N', 40,
        buildings=['BUILDING_RADIO_TELESCOPE'], obsolete=['TECH_SUPERSTRING_THEORY'],
        cond='Radio Telescope (National Wonder) in the city; until Superstring Theory',
        summary='accept the hiss (nothing) / ask the cosmologists (+4 research on the Radio Telescope) / pigeons on the stamps (2000 culture, 5 festival turns)',
        history='Arno Penzias and Robert Wilson, Bell Labs horn antenna at Holmdel, New Jersey, 1964-65: an excess noise '
                'from every direction was only slightly reduced (Wilson\'s Nobel lecture) when a pair of pigeons and what '
                'Penzias called a white dielectric material were removed; physicists at nearby Princeton recognized it as '
                'the cosmic microwave background, '
                'the afterglow of the Big Bang (Nobel Prize in Physics 1978).',
        news='Astronomers at the %s1_civ_adjective radio telescope of %s2_city are blaming the pigeons for a hiss from '
             'the sky.',
        text='The great horn antenna of %s2_city has a hiss in it. It comes from every direction, day and night, summer '
             'and winter, and no adjustment will cure it. The astronomers blamed the pigeons nesting in the throat of '
             'the horn, and what they politely call a white dielectric material. The pigeons were moved out, the horn was '
             'scrubbed, and the hiss barely changed. The same hiss, heard by two radio astronomers in New '
             'Jersey, turned out to be the afterglow of the birth of the universe.',
        art=('Pigeons in the horn', 'A giant horn-shaped radio antenna, like an enormous metal ear trumpet lying on its '
             'side on a turntable in a green field. Two radio astronomers in 1960s shirts and ties stand at the open '
             'mouth of the horn holding brooms and a bucket, while two indignant pigeons flap out past them. Faint '
             'concentric rings of light fill the whole sky behind, as if the sky itself were humming.',
             'Clear blue daylight, aluminum sheen; gently funny; no text.'),
        events=[
            ev('Accept the hiss. Every instrument has its faults.'),
            ev('Ask the cosmologists across town what a hiss from everywhere means.',
               bxc=[('BUILDING_RADIO_TELESCOPE', RESEARCH, 4)]),
            ev('Put the pigeons on the city\'s postage stamps.', culture=2000, happyturns=5),
        ])

# ------------------------------------------------------------------ Nanotech to Stellar (invented, in the same spirit)
trigger('QA_GLOWING_MOSS', 'F', 30,
        buildings=['BUILDING_GENE_FARMING_LAB'], techs=['TECH_NANOTECH_LIFESTYLE'], obsolete=['TECH_TRANSHUMAN_LIFESTYLE'],
        cond='Gene Farming Lab in the city; Nanotech Lifestyle; until Transhuman Lifestyle',
        summary='scrape it off (nothing) / find the faulty edit (8 pct of current research) / plant it in every street (+2 happy)',
        history='Invented. Glowing plants are real research (bioluminescent petunias were sold from 2024); a pollution '
                'sensor that fails into a streetlamp is in the spirit of the batch.',
        news='A moss engineered to warn of foul air has made the %s1_civ_adjective city of %s2_city glow green at night.',
        text='The gene farm of %s2_city engineered a moss to glow whenever the air turns foul: a living smoke alarm for '
             'every wall. Something in the edit went wrong. The moss glows all the time, in clean air and dirty, a soft '
             'green light that never goes out, and it has crept up every wall in the old quarter. Couples walk there at '
             'night now, and the street lamps have nothing left to do. As a pollution alarm it is useless. As a '
             'streetlamp it is perfect.',
        art=('The glowing moss', 'A narrow old-town street at night where every wall, step and archway is furred with '
             'soft moss glowing bright green, lighting the whole scene. A couple strolls hand in hand, their faces lit '
             'green; a maintenance worker stands beside a switched-off street lamp, scratching his head, a small '
             'blinking sensor box in his hand.',
             'Deep night blues and luminous greens; romantic and wry; no text.'),
        events=[
            ev('Scrape it off. An alarm that always rings is no alarm.'),
            ev('Find out exactly which edit went wrong.', techpct=8),
            ev('Plant it along every street and switch off the lamps.', happy=2),
        ])

trigger('QA_ACCIDENTAL_LENS', 'F', 40,
        buildings=['BUILDING_DEEP_SPACE_FOCUSED_SUNLIGHT_PLANT'], obsolete=[GUARD],
        cond='Deep Space Focused Sunlight Plant in the city (deep-space colonies); until Stellar Engine (a mandatory '
             'prerequisite of Kardashev Ascension: overflow guard)',
        summary='grind it back to sand (nothing) / how did it cool without a flaw (8 pct of current research) / polish it into a lens (+200 research on the plant)',
        history='Invented. In freefall a melt is shaped only by surface tension, so molten glass forms a sphere; quartz '
                'sand gives clear silica glass. A quiet nod to Pliny\'s natron beach.',
        news='A sunbeam that nobody remembered to switch off has made a glass moon at the %s1_civ_adjective colony of '
             '%s2_city.',
        text='The focusing mirrors of %s2_city spent a night with nobody minding them, and the beam they had been '
             'testing on a floating load of quartz sand, meant for mirror glass, never switched off. By morning the sand '
             'had melted. In '
             'freefall the molten glass pulled itself into a perfect ball and cooled: a sphere of clear glass '
             'as big as a house, without a bubble or a flaw. Glass, it seems, is still discovered the way the old story '
             'says: by accident, in a fire lit for something else.',
        art=('The accidental lens', 'In space beside a vast array of tilted focusing mirrors floats a huge, flawless '
             'sphere of clear glass as big as a house, catching the sunlight and showing a magnified, upside-down image '
             'of the stars behind it. Tiny astronauts in white suits drift around it with measuring instruments, one '
             'pressing a gloved hand against it in awe; in the background, a station with a telescope dome.',
             'Black space, sharp white sunlight, glass refractions and rainbows; wondrous; no text.'),
        events=[
            ev('Grind it back to sand. Mirrors were the order.'),
            ev('Find out how a ball that size cooled without a flaw.', techpct=8),
            ev('Polish it into a lens and point it at the sky.', bxc=[('BUILDING_DEEP_SPACE_FOCUSED_SUNLIGHT_PLANT', RESEARCH, 200)]),
        ])


# ====================================================================================== EMITTERS
def ttype(t):
    return 'EVENTTRIGGER_HZ_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_%s_%d' % (t['name'], i)


def art_id(t):
    return 'hz_' + t['name'].lower()


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_%s_%d' % (t['name'], i)


def k_local(t, i):
    return 'TXT_KEY_NEWS_EVENT_HZ_%s_%d' % (t['name'], i)


def choices(t):
    return [(i + 1, e) for i, e in enumerate(t['events']) if not e.get('followup')]


def all_events(t):
    return [(i + 1, e) for i, e in enumerate(t['events'])]


def emit_trigger(t):
    L = []
    a = L.append
    p = t['plot'] or {}
    a('\t\t<EventTriggerInfo>')
    a('\t\t\t<Type>%s</Type>' % ttype(t))
    a('\t\t\t<WorldNewsTexts>')
    a('\t\t\t\t<Text>%s</Text>' % k_news(t))
    a('\t\t\t</WorldNewsTexts>')
    a('\t\t\t<TriggerTexts>')
    a('\t\t\t\t<TriggerText>')
    a('\t\t\t\t\t<Text>%s</Text>' % k_text(t))
    a('\t\t\t\t\t<Era>NONE</Era>')
    a('\t\t\t\t</TriggerText>')
    a('\t\t\t</TriggerTexts>')
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(t))
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % t['weight'])
    if t['buildings']:
        a('\t\t\t<BuildingsRequired>')
        for b in t['buildings']:
            a('\t\t\t\t<Building>%s</Building>' % b)
        a('\t\t\t</BuildingsRequired>')
        a('\t\t\t<iNumBuildings>1</iNumBuildings>')
    if p:
        a('\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>')
        a('\t\t\t<bOwnPlot>1</bOwnPlot>')
        if p.get('plot_type') is not None:
            a('\t\t\t<iPlotType>%d</iPlotType>' % p['plot_type'])
        for blk, item, key in (('FeaturesRequired', 'FeatureType', 'features'), ('TerrainsRequired', 'TerrainType', 'terrains'),
                               ('ImprovementsRequired', 'ImprovementType', 'improvements'), ('BonusesRequired', 'BonusType', 'bonuses')):
            if p.get(key):
                a('\t\t\t<%s>' % blk)
                for v in p[key]:
                    a('\t\t\t\t<%s>%s</%s>' % (item, v, item))
                a('\t\t\t</%s>' % blk)
    a('\t\t\t<Events>')
    for i, e in choices(t):
        a('\t\t\t\t<Event>%s</Event>' % etype(t, i))
    a('\t\t\t</Events>')
    if t['techs']:
        a('\t\t\t<AndPreReqs>')
        for x in t['techs']:
            a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % x)
        a('\t\t\t</AndPreReqs>')
    a('\t\t\t<ObsoleteTechs>')
    for x in t['obsolete']:
        a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
    a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    if not p:
        a('\t\t\t<bShowPlot>0</bShowPlot>')
    a('\t\t</EventTriggerInfo>')
    return L


def emit_event(t, i, e):
    L = []
    a = L.append
    a('\t\t<EventInfo>')
    a('\t\t\t<Type>%s</Type>' % etype(t, i))
    a('\t\t\t<Description>%s</Description>' % k_desc(t, i))
    if e.get('local'):
        a('\t\t\t<LocalInfoText>%s</LocalInfoText>' % k_local(t, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('tech'):
        a('\t\t\t<Tech>%s</Tech>' % e['tech'])
    if e.get('techpct'):
        a('\t\t\t<iTechPercent>%d</iTechPercent>' % e['techpct'])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('bxc'):
        a('\t\t\t<BuildingExtraCommerces>')
        for b, c, n in e['bxc']:
            a('\t\t\t\t<BuildingExtraCommerce>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<CommerceType>%s</CommerceType>' % c)
            a('\t\t\t\t\t<iExtraCommerce>%d</iExtraCommerce>' % n)
            a('\t\t\t\t</BuildingExtraCommerce>')
        a('\t\t\t</BuildingExtraCommerces>')
    if e.get('happy'):
        a('\t\t\t<iHappy>%d</iHappy>' % e['happy'])
    if e.get('health'):
        a('\t\t\t<iHealth>%d</iHealth>' % e['health'])
    if e.get('anger'):
        a('\t\t\t<iHurryAnger>%d</iHurryAnger>' % e['anger'])
    if e.get('happyturns'):
        a('\t\t\t<iHappyTurns>%d</iHappyTurns>' % e['happyturns'])
    if e.get('revolt'):
        a('\t\t\t<iRevoltTurns>%d</iRevoltTurns>' % e['revolt'])
    if e.get('spec'):
        a('\t\t\t<FreeSpecialistCounts>')
        for s, n in e['spec']:
            a('\t\t\t\t<FreeSpecialistCount>')
            a('\t\t\t\t\t<SpecialistType>%s</SpecialistType>' % s)
            a('\t\t\t\t\t<iFreeSpecialistCount>%d</iFreeSpecialistCount>' % n)
            a('\t\t\t\t</FreeSpecialistCount>')
        a('\t\t\t</FreeSpecialistCounts>')
    if e.get('bonus'):
        a('\t\t\t<BonusType>%s</BonusType>' % e['bonus'])
        a('\t\t\t<iBonusChange>1</iBonusChange>')
    if e.get('plot'):
        a('\t\t\t<PlotExtraYields>')
        for y, n in e['plot']:
            a('\t\t\t\t<PlotExtraYield>')
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</PlotExtraYield>')
        a('\t\t\t</PlotExtraYields>')
    if e.get('add'):
        a('\t\t\t<AdditionalEvents>')
        for j, chance in e['add']:
            a('\t\t\t\t<EventChance>')
            a('\t\t\t\t\t<Event>%s</Event>' % etype(t, j))
            a('\t\t\t\t\t<iEventChance>%d</iEventChance>' % chance)
            a('\t\t\t\t</EventChance>')
        a('\t\t\t</AdditionalEvents>')
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for t in TRIGGERS:
        out.append((k_news(t), t['news'], 'news', t))
        out.append((k_text(t), t['text'], 'body', t))
        for i, e in all_events(t):
            out.append((k_desc(t, i), e['desc'], 'button', t))
            if e.get('local'):
                out.append((k_local(t, i), e['local'], 'local', t))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/QA/_work/gen_qa.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch QA (round 4 Curiosities): happy accidents, one serendipitous discovery per random event trigger, Prehistoric to Stellar. Pure XML, no Python hooks. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch QA (round 4 Curiosities): the choices (and chance follow-ups) of the happy-accident event triggers. Pure XML, no Python hooks. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    era = None
    for t in TRIGGERS:
        if t['era'] != era:
            era = t['era']
            trig.append('\t\t<!-- %s -->' % ERA_TITLES[era])
            evs.append('\t\t<!-- %s -->' % ERA_TITLES[era])
        trig.extend(emit_trigger(t))
        for i, e in all_events(t):
            evs.extend(emit_event(t, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, t in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\ttitle\tsubject\tnotes']
    for t in TRIGGERS:
        title, subject, notes = t['art']
        art.append('%s\tevent\t%s\t%s\t%s Used by: %s. File: Art/Event_Images/Horizons/%s.dds (256x256).' % (
            art_id(t), title, subject, notes, ttype(t), art_id(t)))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QA_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QA_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QA_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_QA.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'local': {'%s1_civ_adjective', '%s2_city'},
           'button': set()}
PERMANENT = ('happy', 'health', 'spec', 'bxc', 'bonus', 'plot')
# Envelope per era (same-era live and Horizons events, see notes_QA.md "Magnitudes")
GOLD_GAIN_MAX = {'P': 60, 'A': 120, 'C': 250, 'M': 350, 'R': 1000, 'I': 1800, 'T': 2500, 'N': 5000, 'F': 24000}
CULTURE_MAX = {'P': 120, 'A': 200, 'C': 300, 'M': 300, 'R': 800, 'I': 1000, 'T': 1500, 'N': 3000, 'F': 8000}


def words(s):
    return len(s.split())


def check():
    problems = []
    seen = set()
    for k, eng, kind, t in texts():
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
        if kind == 'body' and not (40 <= n <= 90):
            problems.append('%s: popup body has %d words (want 40-90)' % (k, n))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind in ('body', 'local') and '%s2_city' not in eng:
            problems.append('%s: %s text does not name the city' % (k, kind))
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng):
            problems.append('%s: world news should name the civilization and the city' % k)
    names = set()
    per_era = collections.Counter()
    for t in TRIGGERS:
        nm = t['name']
        if nm in names:
            problems.append('duplicate trigger %s' % nm)
        names.add(nm)
        if not nm.startswith('QA_'):
            problems.append('%s: trigger names of this batch start with QA_' % nm)
        per_era[t['era']] += 1
        if not (10 <= t['weight'] <= 100):
            problems.append('%s: weight %d outside 10-100 (one-time, rare)' % (nm, t['weight']))
        if not t['obsolete']:
            problems.append('%s: no ObsoleteTechs (era gating)' % nm)
        if not t['buildings'] and not t['plot']:
            problems.append('%s: neither a building nor a plot condition picks the city' % nm)
        title, subject, notes = t['art']
        if words(subject) < 30 or 'no text' not in (subject + ' ' + notes).lower():
            problems.append('%s: picture brief too short or does not say no text' % nm)
        for x in (title, subject, notes, t['history'], t['cond'], t['summary']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a brief / table field' % nm)
        ch = choices(t)
        if len(ch) != 3:
            problems.append('%s: %d choices (this batch offers three: throw away / look closer / cash in)' % (nm, len(ch)))
        free = False
        techpct_current = False
        for i, e in ch:
            cost = (e.get('gold') or 0) + min(0, e.get('rgold') or 0)
            if cost >= 0 and not e.get('techpct') and not e.get('culture') and (e.get('pop') or 0) >= 0 \
                    and not e.get('bonus'):
                free = True
            if e.get('techpct'):
                if e['techpct'] > 10:
                    problems.append('%s_%d: iTechPercent above 10' % (nm, i))
                if e.get('tech'):
                    if e['tech'] not in t['obsolete']:
                        problems.append('%s_%d: named tech %s is not the trigger\'s obsolete tech' % (nm, i, e['tech']))
                else:
                    techpct_current = True
            elif e.get('tech'):
                problems.append('%s_%d: Tech without iTechPercent' % (nm, i))
        if not free:
            problems.append('%s: no choice free of gold cost, tech, culture, population loss and plot change' % nm)
        idx = dict(all_events(t))
        for i, e in all_events(t):
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold does nothing' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold have different signs' % (nm, i))
            gain = (e.get('gold') or 0) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[t['era']]:
                problems.append('%s_%d: gold gain %d above the era envelope %d' % (nm, i, gain, GOLD_GAIN_MAX[t['era']]))
            if (e.get('culture') or 0) > CULTURE_MAX[t['era']]:
                problems.append('%s_%d: culture %d above the era envelope' % (nm, i, e['culture']))
            for b, _, _ in (e.get('bxc') or []):
                if t['buildings'] != [b]:
                    problems.append('%s_%d: building bonus on %s but the trigger does not require exactly that building' % (nm, i, b))
            if (e.get('bonus') or e.get('plot')) and not t['plot']:
                problems.append('%s_%d: plot effect on a trigger without a plot requirement (it would hit the city tile)' % (nm, i))
            for j, chance in e.get('add') or []:
                if j not in idx or not idx[j].get('followup'):
                    problems.append('%s_%d: follow-up %d missing' % (nm, i, j))
                if not (0 < chance < 100):
                    problems.append('%s_%d: follow-up chance %d' % (nm, i, chance))
            if e.get('followup'):
                if not e.get('local'):
                    problems.append('%s_%d: follow-up without LocalInfoText' % (nm, i))
                if (e.get('gold') or 0) < 0 or e.get('techpct') or e.get('culture') or (e.get('pop') or 0) < 0 \
                        or e.get('bonus') or e.get('plot'):
                    problems.append('%s_%d: follow-up could be unavailable when rolled' % (nm, i))
                if e.get('add'):
                    problems.append('%s_%d: follow-up with its own follow-ups (keep chains one level deep)' % (nm, i))
                for perm in PERMANENT:
                    if e.get(perm):
                        problems.append('%s_%d: permanent effect in a follow-up' % (nm, i))
                if not any(j == i for _, x in ch for j, _ in (x.get('add') or [])):
                    problems.append('%s_%d: follow-up not reached by any choice' % (nm, i))
            elif e.get('local'):
                problems.append('%s_%d: LocalInfoText on a button choice' % (nm, i))
            if (e.get('happy') or 0) > 2 or (e.get('health') or 0) > 2 or (e.get('anger') or 0) > 2:
                problems.append('%s_%d: happy / health / anger above 2' % (nm, i))
            if e.get('happy', 0) < 0 or e.get('health', 0) < 0:
                problems.append('%s_%d: negative permanent happy / health in a happy-accident batch' % (nm, i))
        if techpct_current and t['era'] == 'F' and GUARD not in t['obsolete'] and 'TECH_TRANSHUMAN_LIFESTYLE' not in t['obsolete']:
            problems.append('%s: current-research iTechPercent late in the tree without an overflow guard' % nm)
    for era, n in WANT_PER_ERA.items():
        if per_era[era] != n:
            problems.append('era %s has %d triggers (want %d)' % (era, per_era[era], n))
    if len(TRIGGERS) != 16:
        problems.append('%d triggers (want 16)' % len(TRIGGERS))
    return problems


def table():
    rows = ['| Trigger (EVENTTRIGGER_HZ_...) | Era | Conditions | iWeight | Choices: effects | Real history |',
            '|---|---|---|---|---|---|']
    for t in TRIGGERS:
        rows.append('| %s | %s | %s | %d, once per game | %s | %s |' % (
            t['name'], ERA_TITLES[t['era']], t['cond'], t['weight'], t['summary'], t['history']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    ne = sum(len(t['events']) for t in TRIGGERS)
    nf = sum(1 for t in TRIGGERS for e in t['events'] if e.get('followup'))
    print('triggers %d; events %d (choices %d, follow-ups %d); text keys %d; art rows %d' % (
        len(TRIGGERS), ne, ne - nf, nf, len(texts()), len(TRIGGERS)))
    bw = [words(t['text']) for t in TRIGGERS]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('per era: %s' % ', '.join('%s %d' % (ERA_TITLES[e], sum(1 for t in TRIGGERS if t['era'] == e)) for e in ERA_TITLES))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
