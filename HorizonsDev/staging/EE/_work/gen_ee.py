# -*- coding: utf-8 -*-
"""gen_ee.py - single source of truth for Horizons batch EE (random events of the early ages).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_EE_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_EE_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_EE_CIV4GameText.xml
    art_requests_EE.tsv

Everything is declared in the DATA section; the emitters keep the order of C2C_CIV4EventSchema.xml and
the self-checks at the end enforce the batch rules (see notes_EE.md).  Run:  python gen_ee.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

TRIGGERS = []
ERA_TITLES = collections.OrderedDict([
    ('P', 'Prehistoric'), ('A', 'Ancient'), ('C', 'Classical'), ('M', 'Medieval'),
])


def ev(desc, **fx):
    """One choice (or follow-up).  Keyword effects:
    gold, rgold, culture, techpct, prereq (tech), bxy=[(building, yield, n)], bxc=[(building, commerce, n)],
    happy, health (permanent, city), anger (iHurryAnger), happyturns, revolt, spec=[(specialist, n)], pop,
    plot=[(yield, n)] (PlotExtraYields on the trigger's plot), unit=(UNIT_X, n) (free units in the city),
    ucp=[(unitcombat, promotion)] (UnitCombatPromotions, player-wide), our_att / their_att (attitude),
    other=text (OtherPlayerPopup), add=[(index, chance)] (AdditionalEvents), followup=True, local=text
    """
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, era, weight, news, text, events, art=None, recurring=False, buildings=None, minpop=None,
            techs=None, obsolete=None, plot=None, pick_player=False, is_global=False, cond='', summary=''):
    TRIGGERS.append(dict(name=name, era=era, weight=weight, news=news, text=text, events=events, art=art,
                         recurring=recurring, buildings=buildings or [], minpop=minpop, techs=techs or [],
                         obsolete=obsolete or [], plot=plot, pick_player=pick_player, is_global=is_global,
                         cond=cond, summary=summary))


# Picture themes (kind "event", 256x256): id -> (title, subject, notes).  Each is shared by the triggers of one theme.
ART = collections.OrderedDict([
    ('hz_ee_hard_winter', ('Hard winter and the mammoth herd',
        'A snow-choked valley at dusk in the Ice Age: a small herd of woolly mammoths, frosted and exhausted, stands '
        'trapped in deep drifts below a ridge. On the ridge, a handful of hunters in fur clothing with long spears watch '
        'them; one old woman leans on a staff. Thin smoke from a camp rises behind them.',
        'Cold blues and greys with the warm orange of the hunters\' furs and a low winter sun; painterly, no text.')),
    ('hz_ee_campfire', ('Night at the hearth fire',
        'A Stone Age camp at night: hide tents around one large stone-ringed hearth fire, people of all ages sitting close '
        'to it, faces lit from below. At the edge of the firelight, figures are arriving out of the dark. Dried herbs hang '
        'from a pole; an old woman holds a bundle of roots.',
        'Deep blue-black night, strong amber firelight, soft shadows; intimate and a little uneasy.')),
    ('hz_ee_cave_painting', ('The painted chamber',
        'The inside of a deep limestone cave lit by a single flickering torch: the walls are covered with red and black '
        'paintings of bison, horses and aurochs in the Lascaux style, overlapping and seeming to move. A young painter with '
        'ochre-stained hands kneels at the wall; two children peer in from a narrow opening behind.',
        'Warm ochre, charcoal black, torch-orange; mysterious, reverent.')),
    ('hz_ee_craft_yard', ('The potter\'s kiln',
        'A Bronze Age artisans\' yard beside mud-brick houses: a domed clay kiln glows at its mouth, a potter in a linen '
        'kilt lifts a black, glossy jar out with tongs, and rows of tall clay jars and beer vats stand in the shade of a '
        'reed awning. Smoke drifts across a clear evening sky.',
        'Earth reds, terracotta, kiln glow; warm and busy, slightly comic surprise on the potter\'s face.')),
    ('hz_ee_river_flood', ('The river changes its course',
        'A wide, muddy river after the spring flood, seen from a low bank: the water has cut a new channel across green '
        'fields of young barley, while the old riverbed curves away empty and cracked. Farmers with wooden hoes stand on '
        'both sides looking at it; a small village of reed huts sits by the dry channel.',
        'Brown water, fresh green fields, pale sky after rain; wide landscape, calm but unsettling.')),
    ('hz_ee_caravan_gate', ('Travelers at the gate',
        'A walled ancient town gate of mud brick and timber at sunset: a long line of laden donkeys and travelers on foot '
        'waits to enter, some with bundles and staffs, a few on crutches or mules. Gatekeepers with tally sticks question '
        'the first arrivals; townspeople watch from the wall.',
        'Golden hour, long shadows, dusty road; crowded and lively. Era-neutral clothing (tunics, cloaks, head cloths).')),
    ('hz_ee_harbor', ('Storm night at the harbor',
        'A rocky Mediterranean harbor at night in a gale: a stone lighthouse tower with a great open fire on top, sparks '
        'streaming in the wind, and wooden sailing ships with square sails fighting their way past the breakwater. One '
        'ship lies at anchor apart from the others, its deck crowded with sick men under blankets.',
        'Storm greys and blacks, fire orange, white spray; dramatic.')),
    ('hz_ee_council', ('A quarrel before the magistrates',
        'A long hall with stone columns and a high window: magistrates seated behind a heavy table piled with clay tablets, '
        'scrolls and a set of scales; before them two groups of citizens argue fiercely, one man waving a document, '
        'another pointing at a stack of coins. A clerk keeps writing, unconcerned.',
        'Cool stone colors, warm skin tones, daylight from the window; serious with a touch of comedy. Era-neutral dress.')),
    ('hz_ee_omen_sky', ('Omen in the sky',
        'A hilltop at dusk with a ring of tall standing stones in silhouette; above them, in a deep blue sky, a great comet '
        'with a long pale tail. A crowd of people in simple robes and cloaks gathers among the stones, some kneeling, some '
        'pointing, one figure with a staff marking the comet\'s position against a stone.',
        'Deep blue and violet sky, silver-white comet, black silhouettes; awe and unease.')),
    ('hz_ee_festival', ('A city celebrates',
        'A crowded town square on a feast day: banners and garlands strung between houses, musicians with drums and pipes, '
        'food stalls, dancing, a man pouring from a large jar. Over the square rises a tall stone tower. People of every '
        'age crowd the balconies.',
        'Bright festive colors in late afternoon sun; joyful and noisy. Era-neutral town (stone and timber houses).')),
])

# Shared constants
COLD = ['TERRAIN_TUNDRA', 'TERRAIN_TAIGA', 'TERRAIN_PERMAFROST']
CULTURE, GOLD, RESEARCH = 'COMMERCE_CULTURE', 'COMMERCE_GOLD', 'COMMERCE_RESEARCH'
FOOD, PROD = 'YIELD_FOOD', 'YIELD_PRODUCTION'

# ====================================================================================== DATA
# ------------------------------------------------------------------ Prehistoric
trigger('LONG_WINTER', 'P', 20, art='hz_ee_hard_winter',
        plot=dict(terrains=COLD), techs=['TECH_PERSISTENCE_HUNTING'], obsolete=['TECH_SEDENTARY_LIFESTYLE'],
        cond='tundra, taiga or permafrost in the city radius; Persistence Hunting',
        summary='kill the whole herd (+1 pop, anger) / take only the weak (festival) / follow the herd (15 pct research)',
        news='A hard winter has driven a mammoth herd to the edge of the %s1_civ_adjective camp at %s2_city.',
        text='The snow came early and has not stopped. Last night a herd of mammoth, starving and slow, came down into the '
             'sheltered valley beside %s2_city, and now it cannot climb out through the drifts. The hunters are already '
             'sharpening their spears. Old Ama, who has seen forty winters, says the herd is a gift, and that gifts must not '
             'be wasted. Everyone agrees with her, and nobody agrees on what she means.',
        events=[
            ev('Drive the whole herd into the ravine.', pop=1, anger=2),
            ev('Take only the old and the lame, as Ama teaches.', happyturns=10),
            ev('Follow the herd when the thaw comes, and learn its paths.', techpct=15),
        ])

trigger('HEARTH_GOES_OUT', 'P', 15, art='hz_ee_campfire',
        buildings=['BUILDING_FIRE_PIT'], obsolete=['TECH_SEDENTARY_LIFESTYLE'],
        cond='Fire Pit in the city',
        summary='borrow an ember (1 turn disorder) / fire from the shaman, with a rite (gold; culture)',
        news='The great hearth fire of the %s1_civ_adjective camp at %s2_city has gone out.',
        text='The boy whose turn it was to feed the fire fell asleep, and by dawn the great hearth of %s2_city was cold ash. '
             'Nobody alive remembers it going out before. Without it there is no cooked meat, no warmth for the old and no '
             'light to keep the wolves back. The elders are arguing about whose fault it is, which is not helping.',
        events=[
            ev('Send runners to beg an ember from the next valley.', revolt=1),
            ev('Carry a coal from the shaman\'s ember horn, and make a rite of it.', gold=-20, culture=50),
        ])

trigger('PAINTED_CHAMBER', 'P', 15, art='hz_ee_cave_painting',
        buildings=['BUILDING_CAVE_PAINTINGS'], obsolete=['TECH_AGRICULTURE'],
        cond='Cave Paintings in the city',
        summary='seal it for the shamans (+1 happy; anger) / open it to all (culture, festival) / send the painter out (10 pct research)',
        news='A painter of the %s1_civ_adjective people has covered a hidden chamber near %s2_city with beasts that seem to move.',
        text='Deep in the cave above %s2_city, past the narrow squeeze where only children fit, a young painter has worked '
             'alone all winter. In the torchlight the bison on the walls breathe and run. The shamans say the chamber is now '
             'a place of power and must be closed to all but them. The young people have already started queuing at the '
             'squeeze.',
        events=[
            ev('Seal the chamber for the shamans alone.', happy=1, anger=1),
            ev('Open it to every band that will make the journey.', culture=80, happyturns=6),
            ev('Send the painter to teach the other camps.', techpct=10),
        ])

trigger('STRANGERS_AT_THE_FIRE', 'P', 12, art='hz_ee_campfire', pick_player=True, obsolete=['TECH_POTTERY'],
        cond='a foreign people met and at peace',
        summary='feed them and send gifts (gold; +1 attitude both ways) / trade for flint and furs (gold)',
        news='Lost %s4_civ_adjective hunters have come to the fire of the %s1_civ_adjective people at %s2_city.',
        text='Five strangers walked out of the dusk to the fire at %s2_city, empty-handed and thin: hunters of the '
             '%s1_civ_adjective people, far from their own grounds. They speak oddly, but well enough to be understood. '
             'They have seen our caches of meat, and our caches have seen them. Our own hunters would like to know what '
             'we intend to do about it.',
        events=[
            ev('Feed them, and send them home with gifts.', gold=-20, our_att=1, their_att=1,
               other='Our lost hunters have come home from the %s1_civ_adjective camp at %s2_city, fed, rested and carrying '
                     'gifts. Our people will not forget it.'),
            ev('Trade with them for flint and furs, and see them off.', gold=25),
        ])

trigger('BITTER_ROOT', 'P', 12, art='hz_ee_campfire',
        buildings=['BUILDING_WILD_HERBS_GATHERER'], obsolete=['TECH_AGRICULTURE'],
        cond='Wild Herbs Gatherer in the city',
        summary='give the root (+1 health; 30 pct: disorder and anger) / isolate the sick (anger) / move the camp (1 turn disorder; +1 health)',
        news='A fever is running through the %s1_civ_adjective camp at %s2_city.',
        text='A fever has gone through %s2_city like wind through dry grass. The herb-woman has dug a bitter root out of the '
             'marsh that she swears will break it. She also admits that it killed a goat. The sick are getting worse, and '
             'the healthy have started looking at the path out of camp.',
        events=[
            ev('Give the sick the bitter root.', health=1, add=[(4, 30)]),
            ev('Move the sick to a shelter downwind, and wait.', anger=1),
            ev('Strike the camp and move it to clean ground.', revolt=1, health=1),
            ev('The root was poison.', followup=True, revolt=1, anger=2,
               local='The bitter root was as bitter as it tasted. Two of the sick at %s2_city died in the night, and the '
                     'camp blames the herb-woman, and the chief who listened to her.'),
        ])

trigger('FLINT_SEAM', 'P', 15,
        plot=dict(plot_type=1), techs=['TECH_FLINT_KNAPPING'], obsolete=['TECH_POTTERY'],
        cond='hills in the city radius; Flint Knapping',
        summary='work the seam (+1 production on the hill) / trade the blades (gold) / arm axemen (needs Axe Making; free Stone Axeman)',
        news='Knappers of the %s1_civ_adjective people have found a seam of flawless flint in the hills near %s2_city.',
        text='A girl chasing a lost goat in the hills near %s2_city came back with a nodule of flint as black and glassy as '
             'still water. Following her trail, the knappers have found a whole seam of it, a hand thick and running deep '
             'into the hill. Flint like this makes blades that cut hide like grass. Every band within a month of walking '
             'will want some.',
        events=[
            ev('Work the seam ourselves, and guard it.', plot=[(PROD, 1)]),
            ev('Trade the blades to every band that comes.', gold=40),
            ev('Arm a band of axemen with the first blades.', prereq='TECH_AXE_MAKING', unit=('UNIT_STONE_AXEMAN', 1)),
        ])

trigger('CHRONICLE_STANDING_STONE', 'P', -1, art='hz_ee_omen_sky',
        techs=['TECH_MEGALITH_CONSTRUCTION'], obsolete=['TECH_WRITING'],
        cond='milestone: Megalith Construction learned',
        summary='midwinter gathering (culture, festival) / sky-watchers keep the stone (free Priest) / raise more stones (15 pct research)',
        news='The %s1_civ_adjective people have raised their first great standing stone, at %s2_city.',
        text='It took two hundred people, a season of hauling and one broken leg, but the great stone stands upright on the '
             'ridge above %s2_city. At midwinter the rising sun will strike its face, and every band within a day of walking '
             'will see it. Nobody quite agrees on what it means. Everybody agrees that it is ours.',
        events=[
            ev('Gather every band at the stone for midwinter.', culture=100, happyturns=10),
            ev('Let the sky-watchers keep the stone and its count of days.', spec=[('SPECIALIST_PRIEST', 1)]),
            ev('Raise a second stone, and a third, while the hauliers remember how.', techpct=15),
        ])

# ------------------------------------------------------------------ Ancient
trigger('BLACK_POTTERY', 'A', 15, art='hz_ee_craft_yard',
        buildings=['BUILDING_POTTERS_HUT'], obsolete=['TECH_CLASSICAL_LIFESTYLE'],
        cond="Potter's Hut in the city",
        summary="learn the secret (gold; +1 gold on the Potter's Hut) / sell it as charms (gold) / give it to the shrine (culture)",
        news='A spoiled firing in the kilns of the %s1_civ_adjective city of %s2_city has produced a strange new ware.',
        text='The kiln at %s2_city was fired too hot, with the wrong wood, by an apprentice who has since gone very quiet. '
             'Every pot in it came out black, glassy and ringing like a bell. The master potter calls it ruin. The traders '
             'who have handled it call it something else, and have started asking the price.',
        events=[
            ev('Find out how it happened, and make it on purpose.', gold=-40, bxc=[('BUILDING_POTTERS_HUT', GOLD, 1)]),
            ev('Sell the whole batch as charms against evil.', gold=40, rgold=30),
            ev('Give the black ware to the shrine.', culture=100),
        ])

trigger('RIVER_NEW_COURSE', 'A', 15, art='hz_ee_river_flood',
        plot=dict(features=['FEATURE_FLOOD_PLAINS']), techs=['TECH_AGRICULTURE'], obsolete=['TECH_CLASSICAL_LIFESTYLE'],
        cond='flood plains in the city radius; Agriculture',
        summary='plant the silt (+1 food on the plot; anger) / resettle the villages (+1 food on the plot; 1 turn disorder) / weir (needs Irrigation; gold; +1 food on the plot)',
        news='The spring flood has moved the river beside the %s1_civ_adjective city of %s2_city into a new bed.',
        text='When the spring flood went down, the river beside %s2_city was no longer where it had been for as long as anyone '
             'remembers. It has cut a new bed across the low fields, leaving fresh black silt on one side and a dry, stinking '
             'channel on the other. The villages on the old channel have no water. The farmers on the new one have never '
             'seen such soil.',
        events=[
            ev('Plant the new silt at once.', plot=[(FOOD, 1)], anger=2),
            ev('Move the old villages onto the new bank.', plot=[(FOOD, 1)], revolt=1),
            ev('Build a weir, and share the water between both.', prereq='TECH_IRRIGATION', gold=-90, plot=[(FOOD, 1)]),
        ])

trigger('CARAVAN_WINTERS', 'A', 10, art='hz_ee_caravan_gate', recurring=True,
        buildings=['BUILDING_CARAVAN_POST'], obsolete=['TECH_CURRENCY'],
        cond='Caravan Post in the city (recurring)',
        summary='charge them (gold; anger) / feast them (gold; culture, festival) / buy the donkeys (gold; free Trade Caravan)',
        news='A caravan from distant lands is wintering at the %s1_civ_adjective city of %s2_city.',
        text='A caravan has come in through the gate of %s2_city: forty donkeys loaded with salt and copper, a dozen drovers, '
             'and a guide who claims to have seen the sea. The passes behind them are closing with snow, and they ask leave '
             'to winter inside our walls. They can pay. They can also eat a great deal.',
        events=[
            ev('Let them stay, at a price.', gold=50, rgold=40, anger=1),
            ev('Feast them as guests, and hear their stories.', gold=-30, culture=100, happyturns=6),
            ev('Buy their donkeys and hire their guide.', gold=-80, unit=('UNIT_TRADE_CARAVAN', 1)),
        ])

trigger('RIVAL_SCRIBES', 'A', 15, art='hz_ee_council',
        buildings=['BUILDING_SCHOOL_OF_SCRIBES'], obsolete=['TECH_ALPHABET'],
        cond='School of Scribes in the city',
        summary='back the old masters (festival) / back the sound-signs (15 pct research; anger) / fund both (gold; culture)',
        news='Two rival schools of scribes are quarreling over the right way to write in the %s1_civ_adjective city of %s2_city.',
        text='There are now two schools of scribes in %s2_city, and they no longer speak to each other. The old masters write '
             'a picture for every word, as their own masters did. The young school writes a sign for every sound, and says '
             'any child can learn it in a season. Each side has accused the other of spoiling the temple accounts. Both are '
             'probably right.',
        events=[
            ev('Back the old masters and their pictures.', happyturns=8),
            ev('Back the young school and its sound-signs.', techpct=15, anger=1),
            ev('Pay both schools, and let them compete for the temple.', gold=-50, culture=100),
        ])

trigger('STRONG_BEER', 'A', 15, art='hz_ee_craft_yard',
        buildings=['BUILDING_BREWERY'], obsolete=['TECH_CLASSICAL_LIFESTYLE'],
        cond='Brewery in the city',
        summary='brew it for all (+1 happy, -1 health) / tax every jar (gold; anger) / festivals only (festival)',
        news='A brewer of the %s1_civ_adjective city of %s2_city has made a drink far stronger than anyone intended.',
        text='A brewer in %s2_city left a vat of barley beer standing in the sun for a month, mostly by forgetting it. What '
             'came out was dark, sweet and about four times as strong as anything brewed before. Half the city has tried it. '
             'The other half has been looking after them. The brewer would like to know whether to make more.',
        events=[
            ev('Brew it for everyone.', happy=1, health=-1),
            ev('Brew it, and tax every jar.', gold=60, rgold=30, anger=1),
            ev('Keep it for the great festivals only.', happyturns=10),
        ])

trigger('MINE_COLLAPSE', 'A', 8, recurring=True,
        plot=dict(improvements=['IMPROVEMENT_MINE', 'IMPROVEMENT_EARLY_MOUNTAIN_MINE']), techs=['TECH_MINING'],
        obsolete=['TECH_CONSTRUCTION'],
        cond='a mine in the city radius; Mining (recurring)',
        summary='every hand digs (1 turn disorder) / hire diggers (gold) / seal the gallery (-1 pop)',
        news='A gallery has collapsed in a mine near the %s1_civ_adjective city of %s2_city.',
        text='The props in the deepest gallery of the mine near %s2_city gave way at midday. Six miners are alive on the far '
             'side of the fall: they can be heard knocking. Digging through will take days and every hand the city has, and '
             'the rest of the hill may come down on the rescuers. Their families are already waiting at the entrance.',
        events=[
            ev('Every hand to the mine. Dig them out.', revolt=1),
            ev('Hire diggers and timber from the next town.', gold=-70, aivalue=400),
            ev('Seal the gallery before it takes the rescuers too.', pop=-1),
        ])

trigger('CHRONICLE_FIRST_WRITING', 'A', -1, art='hz_ee_council',
        techs=['TECH_WRITING'], obsolete=['TECH_LITERATURE'],
        cond='milestone: Writing learned',
        summary='teach the temple children (free Scientist) / write down the laws (culture, festival) / count the granaries (gold)',
        news='The %s1_civ_adjective people have begun to write. The first words were set down at %s2_city.',
        text='The first written words of our people have been pressed into wet clay at %s2_city. They are not a poem or a '
             'prayer. They are a list: so many jars of oil, so many of barley, owed by so-and-so to the temple. But the list '
             'will still say the same thing after everyone who heard it spoken is dead, and that has never been true of '
             'anything before.',
        events=[
            ev('Teach the signs to the children of the temple.', spec=[('SPECIALIST_SCIENTIST', 1)]),
            ev('Write down the laws, and read them aloud in the square.', culture=120, happyturns=10),
            ev('Use the new signs to count every granary and herd.', gold=80),
        ])

# ------------------------------------------------------------------ Classical
trigger('LIGHTHOUSE_KEEPER', 'C', 15, art='hz_ee_harbor',
        buildings=['BUILDING_LIGHTHOUSE'], techs=['TECH_SHIP_BUILDING'], obsolete=['TECH_RUDDER'],
        cond='Lighthouse in the city; Ship Building',
        summary='toll for the light (+2 gold on the Lighthouse; anger) / honor the keeper (culture, festival) / second keeper (gold; +1 food on the Lighthouse)',
        news='The keeper of the lighthouse at the %s1_civ_adjective city of %s2_city kept the light burning through the great storm.',
        text='For three nights the storm drove every ship along the coast toward the rocks off %s2_city, and for three nights '
             'the lighthouse burned. When the oil ran out, the keeper fed the fire with his furniture, then his roof, then '
             'his door. Eleven grain ships came safely in. The keeper is now sleeping in the open and seems quite pleased '
             'with himself.',
        events=[
            ev('Endow the light with a toll on every ship.', bxc=[('BUILDING_LIGHTHOUSE', GOLD, 2)], anger=1),
            ev('Honor the keeper before the whole city.', culture=150, happyturns=8),
            ev('Rebuild his house, and pay for a second keeper.', gold=-100, bxy=[('BUILDING_LIGHTHOUSE', FOOD, 1)]),
        ])

trigger('PLAGUE_SHIP', 'C', 8, art='hz_ee_harbor', recurring=True,
        buildings=['BUILDING_HARBOR', 'BUILDING_PORT'], techs=['TECH_CLASSICAL_LIFESTYLE'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='Harbor or Port in the city; Classical Lifestyle (recurring)',
        summary='turn it away (anger) / let them land (gold; 40 pct: 2 turns disorder and anger) / buy the grain by boat (gold; festival)',
        news='A ship with sickness aboard has asked to land at the %s1_civ_adjective port of %s2_city.',
        text='A grain ship has dropped anchor off %s2_city with her hold full and half her crew lying sick on deck. The master '
             'begs leave to land his cargo and his men. The city needs the grain. The physicians have gone down to the quay, '
             'looked at the crew from a careful distance, and come back with a long list of things they do not like.',
        events=[
            ev('Turn the ship away.', anger=1),
            ev('Let them land. We need the grain.', gold=100, rgold=50, add=[(4, 40)]),
            ev('Hold the ship offshore and buy the grain by boat.', gold=-60, happyturns=6),
            ev('The sickness comes ashore.', followup=True, revolt=2, anger=2,
               local='The sickness came ashore with the grain. The lower town of %s2_city is shut up house by house, and '
                     'those who can are fleeing to the countryside.'),
        ])

trigger('THE_CENSUS', 'C', 12, art='hz_ee_council',
        buildings=['BUILDING_COURTHOUSE'], minpop=6, obsolete=['TECH_FEUDALISM'],
        cond='Courthouse in a city of size 6 or more',
        summary='tax the new rolls (gold; anger) / enroll a levy (needs Copper Working; 2 free Spearmen; anger) / forgive arrears (culture, festival)',
        news='The magistrates of the %s1_civ_adjective city of %s2_city have finished the first full census.',
        text='The census of %s2_city is finished at last, a year late and three clerks the worse for it. There are far more '
             'people in the city than anyone thought, and far fewer of them paying tax. Whole streets have been living for '
             'years without appearing in any record at all. The magistrates have brought their tablets and await '
             'instructions.',
        events=[
            ev('Tax every name on the new rolls.', gold=120, rgold=60, anger=2),
            ev('Enroll the young men in the city levy.', prereq='TECH_COPPER_WORKING', unit=('UNIT_SPEARMAN', 2), anger=1),
            ev('Publish the rolls, and forgive the old arrears.', culture=120, happyturns=10),
        ])

trigger('GREAT_COMET', 'C', 10, art='hz_ee_omen_sky',
        techs=['TECH_CALENDAR'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='Calendar',
        summary='a sign of favor (festival) / offerings (gold; culture) / let the astronomers chart it (12 pct research; anger)',
        news='A great comet hangs in the sky over the %s1_civ_adjective city of %s2_city.',
        text='For eleven nights a comet has hung over %s2_city, its tail as long as a spear held at arm\'s length, and it is '
             'growing. The priests say it is a sword, and the city is wondering whose. The astronomers say it is a star with '
             'hair, and that it is moving exactly as their tables predicted, which has made them very happy.',
        events=[
            ev('Proclaim it a sign of favor on our city.', happyturns=10),
            ev('Make offerings to turn its anger aside.', gold=-60, culture=150),
            ev('Let the astronomers chart it, whatever the priests say.', techpct=12, anger=1),
        ])

trigger('DEBASED_COIN', 'C', 12, art='hz_ee_council',
        buildings=['BUILDING_PALACE'], techs=['TECH_CURRENCY'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='Palace (capital); Currency',
        summary='debase the coin (gold; anger) / keep it honest (+1 gold on the Palace)',
        news='The %s1_civ_adjective treasury at %s2_city is considering a change in the coinage.',
        text='The treasury at %s2_city is nearly empty, and the master of the mint has a suggestion. If a little copper were '
             'melted in with the silver, he says, every bar of silver would make a fifth more coins, and nobody would notice '
             'for years. The older counselors point out that people always notice, and that they notice first in the '
             'price of bread.',
        events=[
            ev('Debase the coin.', gold=180, rgold=60, anger=2),
            ev('Keep the coin honest, and let the merchants trust it.', bxc=[('BUILDING_PALACE', GOLD, 1)]),
        ])

trigger('WATER_THIEVES', 'C', 12,
        buildings=['BUILDING_AQUEDUCT'], obsolete=['TECH_ENGINEERING'],
        cond='Aqueduct in the city',
        summary='fine the thieves (gold; anger) / sell water licenses (+2 gold on the Aqueduct, -1 health) / pipe to the poor (gold; +1 health)',
        news='Water thieves have been draining the aqueduct of the %s1_civ_adjective city of %s2_city.',
        text='The public fountains of %s2_city have been running weak all summer, and the water commissioner has found out '
             'why. Half the great houses of the city have tapped the aqueduct with secret lead pipes, and a few have been '
             'selling the water to their neighbors. The commissioner has a list of names. Some of them sit on the city '
             'council.',
        events=[
            ev('Fine the thieves and cut their pipes.', gold=120, anger=1),
            ev('Sell them licenses for the water they take.', bxc=[('BUILDING_AQUEDUCT', GOLD, 2)], health=-1),
            ev('Extend the conduit to the poor quarter instead.', gold=-150, health=1),
        ])

trigger('CHRONICLE_GREAT_CITY', 'C', -1, art='hz_ee_festival',
        minpop=8, techs=['TECH_CLASSICAL_LIFESTYLE'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='milestone: first city of size 8 or more after Classical Lifestyle',
        summary='games for the city (culture, festival) / great public works (free Engineer) / a city charter (+1 happy)',
        news='%s2_city has become the first great city of the %s1_civ_adjective people.',
        text='The magistrates of %s2_city have counted, checked, and counted a third time: the city now holds more people than '
             'our whole nation did when its first wall was built. Streets have names. Strangers get lost. There are '
             'neighborhoods whose people have never met. It is a city in the full sense now, with all that will come of '
             'that, good and bad.',
        events=[
            ev('Hold games in honor of the city.', culture=150, happyturns=15),
            ev('Raise great public works at the heart of the city.', spec=[('SPECIALIST_ENGINEER', 1)]),
            ev('Grant the city a charter and a council of its own.', happy=1),
        ])

# ------------------------------------------------------------------ Medieval
trigger('GUILD_QUARREL', 'M', 15, art='hz_ee_council',
        buildings=['BUILDING_GUILD_HALL'], obsolete=['TECH_MERCANTILISM'],
        cond='Guild Hall in the city',
        summary='rule for the weavers (+1 production on the Guild Hall; anger) / for the dyers (+1 gold on the Guild Hall; anger) / open the fair (gold; anger)',
        news='The weavers and the dyers of the %s1_civ_adjective city of %s2_city have come to blows over the cloth fair.',
        text='The weavers of %s2_city say that only a weaver may sell finished cloth at the fair. The dyers say that cloth is '
             'not finished until it is dyed, and that weavers sell gray rags. Since Sunday the two guilds have been settling '
             'the question with cudgels in the cloth market. Both have sent their masters to the Guild Hall to demand a '
             'ruling.',
        events=[
            ev('Rule for the weavers.', bxy=[('BUILDING_GUILD_HALL', PROD, 1)], anger=1),
            ev('Rule for the dyers.', bxc=[('BUILDING_GUILD_HALL', GOLD, 1)], anger=1),
            ev('Open the fair to all, guild or no guild.', gold=150, anger=2),
        ])

trigger('PILGRIM_ROAD', 'M', 10, art='hz_ee_caravan_gate', recurring=True,
        buildings=['BUILDING_SHRINE'], techs=['TECH_THEOLOGY'], obsolete=['TECH_HUMANISM'],
        cond='Shrine in the city; Theology (recurring)',
        summary='toll the road (gold; anger) / hostels (gold; culture, festival) / leave it to the shrine keepers (nothing)',
        news='Pilgrims are crowding the roads to the shrine at the %s1_civ_adjective city of %s2_city.',
        text='Word has spread that the old shrine at %s2_city cured a blind miller at midsummer, and now the pilgrims are '
             'coming: on foot, on mules, on crutches, by the hundred. They sleep in the porches and the fields, they buy '
             'everything, and they bring every cough in three kingdoms with them. The innkeepers are delighted. The town '
             'council is less sure.',
        events=[
            ev('Put a toll on the pilgrim road.', gold=100, rgold=60, anger=1),
            ev('Build hostels, and feed the pilgrims for nothing.', gold=-100, culture=200, happyturns=8),
            ev('Let the shrine keepers manage as they can.'),
        ])

trigger('MILL_TOLL', 'M', 12,
        buildings=['BUILDING_WINDMILL'], obsolete=['TECH_MERCANTILISM'],
        cond='Windmill in the city',
        summary='enforce the mill (+1 gold on the Windmill; anger) / lower the toll (gold; +1 happy)',
        news='The peasants around the %s1_civ_adjective city of %s2_city are refusing to grind at the windmill.',
        text='The new windmill at %s2_city grinds faster than ten women with hand-querns, and the miller takes one sack in '
             'sixteen for the lord. The peasants have done the sums and gone back to grinding at home, in secret, by night. '
             'The miller has found three querns under a haystack and wants them broken in the market square as a lesson.',
        events=[
            ev('Break the querns, and make everyone use the mill.', bxc=[('BUILDING_WINDMILL', GOLD, 1)], anger=2),
            ev('Lower the toll to one sack in thirty.', gold=-100, happy=1),
        ])

trigger('TOURNAMENT', 'M', 10, art='hz_ee_festival', is_global=True,
        buildings=['BUILDING_KNIGHTS_STABLE'], techs=['TECH_CHIVALRY'], obsolete=['TECH_GUNPOWDER'],
        cond="Knight's Stable in the city; Chivalry; once in the whole world",
        summary='sharp lances (all mounted units get Combat I; anger) / blunted lances and a feast (gold; culture, festival) / forbid it (gold)',
        news='Knights from every corner of the world are riding to the great tournament of the %s1_civ_adjective people at %s2_city.',
        text='Heralds have cried the tournament at %s2_city in every market for a hundred leagues, and the knights have come: '
             'two hundred of them, with their squires, horses, debts and quarrels. The old knights want the lists fought '
             'with sharp lances, as in their fathers\' day. The bishop wants the whole thing forbidden. The innkeepers want '
             'it to last a month.',
        events=[
            ev('Sharp lances, as in the old days.', ucp=[('UNITCOMBAT_MOUNTED', 'PROMOTION_COMBAT1')], anger=2),
            ev('Blunted lances, and a great feast.', gold=-150, culture=200, happyturns=12),
            ev('Forbid it, and fine the knights who come anyway.', gold=150),
        ])

trigger('TOWN_CHARTER', 'M', 12, art='hz_ee_council',
        minpop=8, techs=['TECH_CHARTERS'], obsolete=['TECH_DIVINE_RIGHT'],
        cond='a city of size 8 or more; Charters',
        summary='grant it (+1 happy) / sell it (gold) / grant it for militia service (needs Engineering; 2 free Crossbowmen; anger)',
        news='The burghers of the %s1_civ_adjective city of %s2_city are demanding a charter of liberties.',
        text='The burghers of %s2_city have come to the castle in their best furs, with a petition and a very large purse. '
             'They ask for a charter: their own council, their own courts, their own walls, and no more tolls to the lord on '
             'goods sold inside them. They are careful to call it a request. They have also bought every crossbow in town.',
        events=[
            ev('Grant the charter freely.', happy=1),
            ev('Sell them the charter for their purse.', gold=200, rgold=100),
            ev('Grant it, if their crossbowmen will march in our wars.', prereq='TECH_ENGINEERING',
               unit=('UNIT_CROSSBOWMAN', 2), anger=1),
        ])

trigger('TOWN_AND_GOWN', 'M', 15, art='hz_ee_council',
        buildings=['BUILDING_UNIVERSITY'], obsolete=['TECH_SCIENTIFIC_METHOD'],
        cond='University in the city',
        summary='side with the scholars (+2 research on the University; anger) / side with the town (festival) / fine both (gold; anger)',
        news='A tavern brawl between students and townsmen has become a riot in the %s1_civ_adjective city of %s2_city.',
        text='It began, as these things do, with two students complaining about the wine in a tavern of %s2_city. By '
             'nightfall the townsmen were ringing the church bell and the students the university bell, and by morning there '
             'were dead on both sides and the masters were packing their books. The town wants the scholars punished. The '
             'masters want the town punished, or they will take the university elsewhere.',
        events=[
            ev('Side with the scholars, and make the town pay.', bxc=[('BUILDING_UNIVERSITY', RESEARCH, 2)], anger=2),
            ev('Side with the town, and let the masters sulk.', happyturns=10),
            ev('Fine both sides heavily, and hang nobody.', gold=150, anger=1),
        ])

trigger('CHRONICLE_CLOCK', 'M', -1, art='hz_ee_festival',
        techs=['TECH_CLOCKWORKS'], obsolete=['TECH_SCIENTIFIC_METHOD'],
        cond='milestone: Clockworks learned',
        summary='clock in the church tower (culture, festival) / workshop for the clockmaker (free Engineer) / regulate the market hours (gold)',
        news='The tower of %s2_city now strikes the hours by machine: a first for the %s1_civ_adjective people.',
        text='For the first time in our lands, a machine of weights and wheels in a tower of %s2_city strikes the hours by '
             'itself, day and night, with no monk to watch it. People stop in the street to listen. The monks say the hours '
             'belong to God. The merchants have already started arranging their meetings by it.',
        events=[
            ev('Hang a great bell for it in the church tower.', culture=300, happyturns=10),
            ev('Give the clockmaker a workshop and apprentices.', spec=[('SPECIALIST_ENGINEER', 1)]),
            ev('Open and close the market by its hours, and fine latecomers.', gold=150),
        ])


# ====================================================================================== EMITTERS
def ttype(t):
    return 'EVENTTRIGGER_HZ_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_%s_%d' % (t['name'], i)


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_%s_%d' % (t['name'], i)


def k_local(t, i):
    return 'TXT_KEY_NEWS_EVENT_HZ_%s_%d' % (t['name'], i)


def k_other(t, i):
    return 'TXT_KEY_EVENTOTHER_HZ_%s_%d' % (t['name'], i)


def choices(t):
    return [(i + 1, e) for i, e in enumerate(t['events']) if not e.get('followup')]


def all_events(t):
    return [(i + 1, e) for i, e in enumerate(t['events'])]


def is_plot_trigger(t):
    return bool(t['plot'])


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
    if t['art']:
        a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % t['art'])
    a('\t\t\t<iPercentGamesActive>100</iPercentGamesActive>')
    a('\t\t\t<iWeight>%d</iWeight>' % t['weight'])
    if t['minpop']:
        a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % t['minpop'])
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
    if t['obsolete']:
        a('\t\t\t<ObsoleteTechs>')
        for x in t['obsolete']:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    if t['recurring']:
        a('\t\t\t<bRecurring>1</bRecurring>')
    if t['is_global']:
        a('\t\t\t<bGlobal>1</bGlobal>')
    if t['pick_player']:
        a('\t\t\t<bPickPlayer>1</bPickPlayer>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    if not is_plot_trigger(t):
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
    if e.get('other'):
        a('\t\t\t<OtherPlayerPopup>%s</OtherPlayerPopup>' % k_other(t, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('techpct'):
        a('\t\t\t<iTechPercent>%d</iTechPercent>' % e['techpct'])
    if e.get('prereq'):
        a('\t\t\t<PrereqTech>%s</PrereqTech>' % e['prereq'])
    if e.get('unit'):
        a('\t\t\t<FreeUnit>%s</FreeUnit>' % e['unit'][0])
        a('\t\t\t<iNumFreeUnits>%d</iNumFreeUnits>' % e['unit'][1])
    if e.get('gold') or e.get('rgold'):
        a('\t\t\t<bGameSpeedScale>1</bGameSpeedScale>')
    if e.get('ucp'):
        a('\t\t\t<UnitCombatPromotions>')
        for uc, pr in e['ucp']:
            a('\t\t\t\t<UnitCombatPromotion>')
            a('\t\t\t\t\t<UnitCombat>%s</UnitCombat>' % uc)
            a('\t\t\t\t\t<Promotion>%s</Promotion>' % pr)
            a('\t\t\t\t</UnitCombatPromotion>')
        a('\t\t\t</UnitCombatPromotions>')
    if e.get('bxy'):
        a('\t\t\t<BuildingExtraYields>')
        for b, y, n in e['bxy']:
            a('\t\t\t\t<BuildingExtraYield>')
            a('\t\t\t\t\t<Building>%s</Building>' % b)
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</BuildingExtraYield>')
        a('\t\t\t</BuildingExtraYields>')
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
    if e.get('plot'):
        a('\t\t\t<PlotExtraYields>')
        for y, n in e['plot']:
            a('\t\t\t\t<PlotExtraYield>')
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</PlotExtraYield>')
        a('\t\t\t</PlotExtraYields>')
    if e.get('our_att'):
        a('\t\t\t<iOurAttitudeModifier>%d</iOurAttitudeModifier>' % e['our_att'])
    if e.get('their_att'):
        a('\t\t\t<iAttitudeModifier>%d</iAttitudeModifier>' % e['their_att'])
    if e.get('pop'):
        a('\t\t\t<iPopulationChange>%d</iPopulationChange>' % e['pop'])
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
        out.append((k_news(t), t['news'], 'news_pp' if t['pick_player'] else 'news'))
        out.append((k_text(t), t['text'], 'body_pp' if t['pick_player'] else 'body'))
        for i, e in all_events(t):
            out.append((k_desc(t, i), e['desc'], 'button'))
            if e.get('local'):
                out.append((k_local(t, i), e['local'], 'local'))
            if e.get('other'):
                out.append((k_other(t, i), e['other'], 'other'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    head = '<!-- Horizons module, batch EE: %s Pure XML, no Python hooks. -->'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            head % 'random event triggers of the early ages (Prehistoric, Ancient, Classical, Medieval; 7 each, one milestone per era).',
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           head % 'the choices (and chance follow-ups) of the Horizons early-age event triggers.',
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
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\ttitle\tsubject\tnotes']
    for aid, (title, subject, notes) in ART.items():
        users = ', '.join(ttype(t) for t in TRIGGERS if t['art'] == aid)
        art.append('%s\tevent\t%s\t%s\t%s Used by: %s.' % (aid, title, subject, notes, users))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EE_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_EE_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_EE_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_EE.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'body_pp': {'%s1_civ_adjective', '%s2_city'},
           'news': {'%s1_civ_adjective', '%s2_city'}, 'news_pp': {'%s1_civ_adjective', '%s2_city', '%s4_civ_adjective'},
           'local': {'%s1_civ_adjective', '%s2_city'}, 'other': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
PERMANENT = ('happy', 'health', 'spec', 'bxc', 'bxy', 'plot', 'ucp')


def words(s):
    return len(s.split())


def check():
    problems = []
    seen = set()
    for k, eng, kind in texts():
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
        if kind.startswith('body') and not (40 <= n <= 85):
            problems.append('%s: popup body has %d words (want 40-85)' % (k, n))
        if kind.startswith('body') and '%s2_city' not in eng:
            problems.append('%s: popup body does not name the city' % k)
        if kind == 'button' and n > 14:
            problems.append('%s: button text has %d words' % (k, n))
    names = set()
    per_era = collections.Counter()
    milestones = collections.Counter()
    for t in TRIGGERS:
        if t['name'] in names:
            problems.append('duplicate trigger %s' % t['name'])
        names.add(t['name'])
        per_era[t['era']] += 1
        if t['weight'] == -1:
            milestones[t['era']] += 1
            if t['recurring']:
                problems.append('%s: -1 weight and recurring' % t['name'])
            if not t['obsolete']:
                problems.append('%s: milestone without ObsoleteTechs (late-spawned civs would replay it)' % t['name'])
        if t['art'] and t['art'] not in ART:
            problems.append('%s: unknown art id %s' % (t['name'], t['art']))
        if not t['obsolete']:
            problems.append('%s: no ObsoleteTechs (era gating)' % t['name'])
        ch = choices(t)
        if not (2 <= len(ch) <= 3):
            problems.append('%s: %d choices' % (t['name'], len(ch)))
        free = False
        for i, e in ch:
            cost = (e.get('gold') or 0) + min(0, e.get('rgold') or 0)
            if cost >= 0 and not e.get('prereq') and not e.get('techpct') and not e.get('culture') and (e.get('pop') or 0) >= 0:
                free = True
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold does nothing' % (t['name'], i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold have different signs' % (t['name'], i))
            if e.get('techpct') and e['techpct'] > 20:
                problems.append('%s_%d: iTechPercent above 20' % (t['name'], i))
            for b, _, _ in (e.get('bxc') or []) + (e.get('bxy') or []):
                if t['buildings'] != [b]:
                    problems.append('%s_%d: building bonus on %s but the trigger does not require exactly that building' % (t['name'], i, b))
            if e.get('plot') and not is_plot_trigger(t):
                problems.append('%s_%d: PlotExtraYields on a trigger without a plot requirement (would hit the city tile)' % (t['name'], i))
            if (e.get('our_att') or e.get('their_att')) and not t['pick_player']:
                problems.append('%s_%d: attitude effect without bPickPlayer' % (t['name'], i))
            if t['pick_player'] and e.get('their_att') and not e.get('our_att'):
                problems.append('%s_%d: iAttitudeModifier without iOurAttitudeModifier is unavailable against a human' % (t['name'], i))
            if t['weight'] == -1:
                if (e.get('gold') or 0) < 0 or (e.get('pop') or 0) < 0 or e.get('anger') or e.get('revolt') or \
                        (e.get('health') or 0) < 0 or (e.get('happy') or 0) < 0:
                    problems.append('%s_%d: milestone choice with a downside' % (t['name'], i))
        if not free:
            problems.append('%s: no choice free of gold cost, tech, tech percent, culture and population loss' % t['name'])
        idx = dict(all_events(t))
        for i, e in all_events(t):
            for j, chance in e.get('add') or []:
                if j not in idx or not idx[j].get('followup'):
                    problems.append('%s_%d: follow-up %d missing' % (t['name'], i, j))
                if not (0 < chance < 100):
                    problems.append('%s_%d: follow-up chance %d' % (t['name'], i, chance))
            if e.get('followup'):
                if not e.get('local'):
                    problems.append('%s_%d: follow-up without LocalInfoText' % (t['name'], i))
                if (e.get('gold') or 0) < 0 or e.get('prereq') or e.get('techpct') or (e.get('pop') or 0) < 0 or e.get('culture'):
                    problems.append('%s_%d: follow-up could be unavailable when rolled' % (t['name'], i))
                if e.get('add'):
                    problems.append('%s_%d: follow-up with its own follow-ups' % (t['name'], i))
            if t['recurring']:
                for perm in PERMANENT:
                    if e.get(perm):
                        problems.append('%s_%d: permanent effect <%s> on a recurring trigger' % (t['name'], i, perm))
    for era in ERA_TITLES:
        if per_era[era] != 7:
            problems.append('era %s has %d triggers (want 7)' % (era, per_era[era]))
        if milestones[era] > 1:
            problems.append('era %s has %d milestones (max 1)' % (era, milestones[era]))
    used_art = set(t['art'] for t in TRIGGERS if t['art'])
    if set(ART) - used_art:
        problems.append('art requested but unused: %s' % sorted(set(ART) - used_art))
    if len(ART) > 10:
        problems.append('more than 10 pictures requested')
    return problems


def table():
    rows = ['| Trigger | Era | Weight | Condition | Choices |', '|---|---|---|---|---|']
    for t in TRIGGERS:
        w = 'milestone (-1)' if t['weight'] == -1 else ('%d%s%s' % (t['weight'], ', recurring' if t['recurring'] else '',
                                                                      ', global' if t['is_global'] else ''))
        rows.append('| %s | %s | %s | %s | %s |' % (t['name'], ERA_TITLES[t['era']], w, t['cond'], t['summary']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    ne = sum(len(t['events']) for t in TRIGGERS)
    print('triggers %d; events %d (follow-ups %d); text keys %d; pictures %d' % (
        len(TRIGGERS), ne, sum(1 for t in TRIGGERS for e in t['events'] if e.get('followup')), len(texts()), len(ART)))
    bw = [words(t['text']) for t in TRIGGERS]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
