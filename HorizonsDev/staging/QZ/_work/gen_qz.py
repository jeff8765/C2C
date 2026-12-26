# -*- coding: utf-8 -*-
"""gen_qz.py - single source of truth for Horizons batch QZ (round 4 "Curiosities": famous animals).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_QZ_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_QZ_CIV4EventInfos.xml
    Modules/Horizons/Horizons_QZ_CIV4BuildingInfos.xml      (four memorials that only one event each can grant)
    XML/GameText/Modules/Horizons/Horizons_QZ_CIV4GameText.xml
    art_requests_QZ.tsv

Derived from staging/EE/_work/gen_ee.py (round 2, early-era events) and staging/OE/_work/gen_oe.py (round 3).
Everything is declared in the DATA section; the emitters keep the element order of C2C_CIV4EventSchema.xml and the
self-checks at the end enforce the batch rules (notes_QZ.md, memory note c2c-event-authoring-gotchas.md).
Run:  python gen_qz.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

TRIGGERS = []
MEMORIALS = []
ERAS = ['Prehistoric', 'Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information']


def ev(desc, **fx):
    """One choice (or follow-up).  Keyword effects:
    gold, rgold, culture, techpct, unit=(UNIT_X, n) (free units in the picked city), ucp=[(unitcombat, promotion)]
    (UnitCombatPromotions, player-wide and permanent), building=BUILDING_X (granted in the picked city: Building +
    iBuildingChange 1), happy, health (permanent, city), anger (iHurryAnger), happyturns, revolt, plot=[(yield, n)]
    (PlotExtraYields on the plot a plot trigger picked), add=[(index, chance)] (AdditionalEvents), followup=True,
    local=text (LocalInfoText of a follow-up), aivalue
    """
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, era, weight, news, text, events, art, buildings=None, plot=None, techs=None, obsolete=None,
            minpop=None, cond='', summary=''):
    TRIGGERS.append(dict(name=name, era=era, weight=weight, news=news, text=text, events=events, art=art,
                         buildings=buildings or [], plot=plot, techs=techs or [], obsolete=obsolete or [],
                         minpop=minpop, cond=cond, summary=summary))


def memorial(btype, name, pedia, strategy, art, happy=0, commerce=None, xp=None, espdef=0, trade=0):
    MEMORIALS.append(dict(type=btype, name=name, pedia=pedia, strategy=strategy, art=art, happy=happy,
                          commerce=commerce or [], xp=xp or [], espdef=espdef, trade=trade))


FOOD = 'YIELD_FOOD'
WALLS = ['BUILDING_PALISADE', 'BUILDING_EARTH_WALL', 'BUILDING_WALLS', 'BUILDING_HIGH_WALLS']
STABLES = ['BUILDING_STABLE', 'BUILDING_KNIGHTS_STABLE']
BARRACKS = ['BUILDING_BARRACKS', 'BUILDING_GARRISON', 'BUILDING_MILITARY_BASE']

# ====================================================================================== DATA: memorial buildings
# None of them has an <iCost> the city could pay: <iCost>-1 is the DLL default for a building without the tag (the way
# 698 live buildings, e.g. BUILDING_ACADEMY, are kept out of the build queue; CvPlayer::canConstruct refuses cost -1).
# Each is granted by exactly one event choice below (Building + iBuildingChange 1, the live pattern of
# EVENT_CONTROVERSIAL_PHILOSOPHER_3 granting the no-cost Academy).  Effects: small happiness and culture plus one joke.
memorial('BUILDING_HZ_RIDERLESS_MARE_STATUE', 'Statue of the Riderless Mare',
         pedia='Pausanias, the Greek traveler who described Olympia in the second century AD, took care to record the story '
               'behind one of its statues. The mare of Pheidolas of Corinth, called Aura, which means Breeze, threw her '
               'rider at the very start of a horse race. She ran on anyway, rounded the turning post as if she were being '
               'ridden, quickened her pace when the trumpet sounded, reached the judges first and then stopped, as though '
               'she knew she had won. The Eleans who ran the games declared Pheidolas the winner and allowed him to '
               'dedicate a statue of his mare. In Greek horse races the prize went to the owner, not to the rider, so the '
               'rules had nothing to object to. Pausanias does not record what the rider thought.',
         strategy='A lasting touch of extra happiness and culture in the city that honored the mare, and mounted units '
                  'trained there start with a little experience. Young riders come to touch her bronze hoof for luck, and '
                  'fall off less often.',
         art=('Statue of the Riderless Mare',
              'A bronze statue of a galloping mare with no rider, mane and tail streaming, an empty saddle cloth on her '
              'back, standing on a plain block of pale stone. A green laurel wreath hangs on the front of the pedestal. '
              'Seen from the side against a clear blue sky.',
              'Building icon: one bold horse silhouette that reads at 64 px; warm bronze and gold on blue; no text.'),
         happy=1, commerce=[0, 0, 2], xp=[('UNITCOMBAT_MOUNTED', 2)])

memorial('BUILDING_HZ_SACRED_GOOSE_PEN', 'Pen of the Sacred Geese',
         pedia='Livy tells how, after the Gauls had taken Rome, they tried one night to climb the rock of the Capitol, the '
               'last hill still holding out. They came up so quietly that the sentries slept on and not even the dogs '
               'woke. But the sacred geese of Juno, which the hungry garrison had spared because they belonged to the '
               'goddess, heard them. Their honking and beating wings woke Marcus Manlius, who ran to the edge and flung '
               'the leading Gaul off the cliff. Rome did not forget. Plutarch notes that the first contract every new pair '
               'of censors let was the one for feeding the sacred geese, and that in his own day a goose was still carried '
               'through the city on a splendid litter. Nobody ever had to ask who was guarding the guards.',
         strategy='A lasting touch of extra happiness and culture, and foreign spies find the city a little harder to work '
                  'in. Geese hear everything, and tell everyone.',
         art=('Pen of the Sacred Geese',
              'A small stone pen with a red tiled roof built against the corner of a white temple with columns. Three '
              'big white geese stand inside; the front one stretches its neck up and honks with its beak wide open. A '
              'bowl of grain sits by the gate.',
              'Building icon: white geese and red roof must read at 64 px; bright daylight colors; no text.'),
         happy=1, commerce=[0, 0, 1], espdef=5)

memorial('BUILDING_HZ_MARBLE_STALL', 'Marble Stall of Incitatus',
         pedia='Incitatus was the favorite racehorse of the Roman emperor Gaius, better known as Caligula, who reigned from '
               'AD 37 to 41. According to the biographer Suetonius, the horse had a stall of marble, a manger of ivory, '
               'purple blankets and a collar of precious stones, and even a house of his own, with servants and '
               'furniture, so that guests invited in his name could be entertained properly. On the day before a race, '
               'soldiers were sent round the neighborhood to order silence so that he would not be disturbed. Suetonius '
               'adds that the emperor is said to have planned to make him consul. Historians still argue whether this was '
               'madness or a joke at the expense of a senate he despised. The horse kept his opinion to himself.',
         strategy='A lasting touch of extra happiness and a good deal of culture, for a small but endless cost in gold. '
                  'Purple blankets do not pay for themselves.',
         art=('Marble Stall of Incitatus',
              'A luxurious horse stall of polished white and rose marble with a carved ivory manger. A dark racehorse '
              'looks out over the half door wearing a purple blanket and a gold collar set with red and green jewels.',
              'Building icon: the horse head and purple blanket must read at 64 px; marble white, purple and gold; no text.'),
         happy=1, commerce=[-1, 0, 3])

memorial('BUILDING_HZ_HACHIKO_STATUE', 'Statue of Hachiko',
         pedia='Hachiko, a cream-colored Akita, met his master, the agriculture professor Hidesaburo Ueno, at Shibuya '
               'Station in Tokyo at the end of each working day. In May 1925 the professor died suddenly at the university '
               'and never came home. For more than nine years afterwards Hachiko came back to the station every evening '
               'at the time the train was due, and waited. Street sellers near the station fed him, and after a newspaper '
               'told his story in 1932 he became famous throughout Japan. A bronze statue of him was unveiled at the '
               'station in 1934, with Hachiko himself among the guests. The statue that stands there now is a replacement '
               'made after the war, and it is one of the best-known meeting places in Tokyo: people simply say, meet me '
               'at Hachiko.',
         strategy='A lasting touch of extra happiness and culture, and one more trade route for the city. Everybody arranges '
                  'to meet at the dog.',
         art=('Statue of Hachiko',
              'A bronze statue of a sitting Akita dog with pointed ears and a tail curled over his back, on a low granite '
              'plinth beside a station entrance. A few fresh flowers lie at the base; the legs and shoes of passing '
              'travelers are blurred behind.',
              'Building icon: the seated dog silhouette must read at 64 px; bronze on warm evening light; no text.'),
         happy=1, commerce=[0, 0, 3], trade=1)

# ====================================================================================== DATA: triggers
# ------------------------------------------------------------------ Prehistoric
trigger('WOLF_AT_THE_FIRE', 'Prehistoric', 15,
        techs=['TECH_CONTROLLED_FIRE'], obsolete=['TECH_CANINE_DOMESTICATION'],
        cond='Controlled Fire; ends at Canine Domestication',
        summary='let it run with the hunters (free Subdued Wolf) / the children keep it (+1 happy; anger) / the clan takes '
                'its name (culture)',
        news='A young wolf has taken to following the hunters of the %s1_civ_adjective camp at %s2_city.',
        text='For a whole moon a young wolf has hung about the edge of the firelight at %s2_city. It eats the bones the '
             'hunters throw away and growls at anything that comes near the camp after dark. Yesterday it trailed the '
             'hunting party all day, and somehow the hunt went better than usual. The children have given it a name. The '
             'elders say a wolf is a wolf. Nobody here knows it yet, but this may be how dogs begin.',
        art=('The wolf at the fire',
             'Night in an Ice Age hunters\' camp: hide tents and a big crackling fire, people in fur clothes sitting close '
             'to it. At the very edge of the firelight a lean grey young wolf lies with its head on its paws, watching. A '
             'small child crouches and holds out a bone toward it, while an old man with a spear frowns from the other '
             'side of the fire.',
             'Warm amber firelight against deep blue night, tender with a touch of comedy; no text.'),
        events=[
            ev('Throw it the bones, and let it run with the hunters.', unit=('UNIT_SUBDUED_WOLF', 1)),
            ev('Let the children keep it by the fire.', happy=1, anger=1),
            ev('Paint the wolf on every shield, and let the clan take its name.', culture=60),
        ])

trigger('HONEYGUIDE', 'Prehistoric', 15,
        plot=dict(features=['FEATURE_FOREST', 'FEATURE_JUNGLE', 'FEATURE_SAVANNA']),
        techs=['TECH_GATHERING'], obsolete=['TECH_APICULTURE'],
        cond='forest, jungle or savanna in the city radius; Gathering; ends at Apiculture (beekeeping)',
        summary='leave it the wax (+1 food on the honey tree) / take everything (gold; 50 pct: the bird leads them to a '
                'leopard, anger) / learn its call (10 pct research)',
        news='A small bird is leading the gatherers of the %s1_civ_adjective camp at %s2_city to wild honey.',
        text='A small brown bird has been chattering at the gatherers of %s2_city. It flies a little way into the trees, '
             'waits, and chatters again until they follow, and every time it leads them to a wild bees\' nest. The '
             'gatherers smoke out the bees and take the honey while the bird waits on a branch for the wax. The old women '
             'say the bird must always be left its share, or next time it will lead you to something with teeth.',
        art=('The honeyguide',
             'Sunlit African woodland: a small brown bird with a pale chest perches on a low branch, beak open in '
             'mid-chatter, looking down at two honey hunters in simple wraps. One holds a smoking bundle of grass up to a '
             'bees\' nest in the hollow of a big old tree; the other holds a dripping piece of golden honeycomb. On a flat '
             'stone below the branch lies a piece of comb, clearly left for the bird.',
             'Golden afternoon light, honey amber and leaf green, cheerful; no text.'),
        events=[
            ev('Follow the bird, and leave it the wax, as the old women say.', plot=[(FOOD, 1)]),
            ev('Take every scrap of honey and wax. It is only a bird.', gold=25, rgold=15, add=[(4, 50)]),
            ev('Learn its call, and teach it to the children.', techpct=10),
            ev('The bird remembers.', followup=True, anger=2,
               local='The honeyguide of %s2_city has had its revenge. Its last trail ended at a sleeping leopard, and the '
                     'gatherers have only just stopped running.'),
        ])

# ------------------------------------------------------------------ Ancient
trigger('RIDERLESS_MARE', 'Ancient', 20,
        buildings=['BUILDING_HIPPODROME'], obsolete=['TECH_STIRRUP'],
        cond='Hippodrome in the city; ends at Stirrup (riders stop falling off)',
        summary='prize to the owner, statue to the mare (gold; Statue of the Riderless Mare) / crown the mare (festival) / '
                'disqualify her (gold; anger)',
        news='A mare has won the great race at the %s1_civ_adjective city of %s2_city without her rider.',
        text='In the great horse race at the hippodrome of %s2_city, a mare called Aura threw her rider at the start. She '
             'did not stop. She ran the whole course alone, turned neatly at the post, put on speed when the trumpet '
             'sounded, passed the judges first and then stopped, as if she knew she had won. Her owner is claiming the '
             'prize. The crowd is chanting her name. The judges have sent for the rule book.',
        art=('The riderless mare',
             'An ancient Greek hippodrome under a bright summer sky: a chestnut mare gallops alone around a stone turning '
             'post, reins flying loose and ears pricked forward, while far behind her a rider in a short tunic sits in the '
             'dust holding his head. Crowds on the grassy banks leap up cheering; three judges in white robes at a '
             'finishing table stare open-mouthed.',
             'Bright, dusty and joyful, with a sense of speed; no text.'),
        events=[
            ev('Give the prize to her owner, and a bronze statue to her.', gold=-60,
               building='BUILDING_HZ_RIDERLESS_MARE_STATUE'),
            ev('Crown the mare. She did all the running.', happyturns=10),
            ev('Disqualify her, and let the treasury keep the void wagers.', gold=50, rgold=30, anger=1),
        ])

trigger('SACRED_GEESE', 'Ancient', 15,
        buildings=WALLS, techs=['TECH_POULTRY_DOMESTICATION'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='Palisade, Earth Wall, Walls or High Walls in the city; Poultry Domestication; ends at Medieval Lifestyle',
        summary='feed the geese forever (gold; Pen of the Sacred Geese) / a golden litter (festival) / fine the '
                'sentries (gold; anger)',
        news='Temple geese have raised the alarm against a night attack on the walls of the %s1_civ_adjective city of '
             '%s2_city.',
        text='Last night raiders climbed the walls of %s2_city in the dark, so quietly that the sentries slept on and not '
             'one dog barked. But the temple geese heard them. They hissed, honked and beat their wings until a guard woke '
             'up and threw the first climber back over the wall. Those geese were spared in the hungry months because '
             'they were sacred. Nobody in the city has ever been so glad of a goose.',
        art=('The sacred geese',
             'Night on top of a steep rocky citadel: on the stone parapet beside the corner of a small temple, five big '
             'white geese honk with necks stretched and wings spread wide. A sleepy guard in a bronze helmet scrambles up '
             'from his blanket, and just below the edge of the wall the top of a ladder and a startled raider\'s helmet '
             'appear in the moonlight.',
             'Moonlit blues with the white geese glowing, dramatic but comic; no text.'),
        events=[
            ev('Feed the geese at public expense, for as long as there are geese.', gold=-50,
               building='BUILDING_HZ_SACRED_GOOSE_PEN'),
            ev('Carry the bravest goose through the streets on a golden litter.', happyturns=8),
            ev('Fine the sentries who slept, and double the watch.', gold=40, rgold=20, anger=1),
        ])

# ------------------------------------------------------------------ Classical
trigger('BUCEPHALUS', 'Classical', 15,
        buildings=STABLES, techs=['TECH_HORSE_BREEDING'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond="Stable or Knight's Stable in the city; Horse Breeding; ends at Medieval Lifestyle",
        summary='let the boy try (free Subdued Horse; festival) / buy him and teach the trick (gold; all mounted units get '
                'Sentry) / sell him on (gold)',
        news='A horse that nobody can ride has caused a scene at the stables of the %s1_civ_adjective city of %s2_city.',
        text='A dealer has brought a big, fierce horse called Bucephalus to the stables of %s2_city and asks a king\'s '
             'ransom for him. Nobody can mount him: he rears and kicks at every rider, and the grooms want him led away. '
             'But the ruler\'s young son has noticed what the grooms missed. The horse is afraid of his own shadow. The '
             'boy offers to turn him toward the sun and ride him, and to pay for him himself if he fails.',
        art=('Bucephalus',
             'A dusty stable yard in bright afternoon sun: a huge black horse rears up, its long dark shadow stretched '
             'across the ground behind it, while a boy of about twelve in a short tunic holds the bridle and turns the '
             'horse\'s head toward the sun. Grooms with ropes back away; a bearded king in a purple cloak watches from the '
             'side with his arms folded.',
             'Strong sunlight and one long dramatic shadow, tension turning into triumph; no text.'),
        events=[
            ev('Let the boy try. If he falls off, he pays.', unit=('UNIT_SUBDUED_HORSE', 1), happyturns=5),
            ev('Buy the horse, and teach every rider to keep the sun ahead.', gold=-150,
               ucp=[('UNITCOMBAT_MOUNTED', 'PROMOTION_SENTRY')]),
            ev('Sell him to the next kingdom. Let them deal with him.', gold=80, rgold=40),
        ])

trigger('INCITATUS', 'Classical', 12,
        buildings=['BUILDING_PALACE'], techs=['TECH_ARISTOCRACY'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        cond='Palace (capital); Aristocracy; ends at Medieval Lifestyle',
        summary='the marble but not the consulship (gold; Marble Stall of Incitatus) / the senators pay you to drop it '
                '(gold) / a dinner in the horse\'s name (gold; culture, festival)',
        news='A racehorse at the %s1_civ_adjective court in %s2_city is said to be in line for the consulship.',
        text='The keeper of the ruler\'s favorite racehorse, Incitatus, has sent the palace at %s2_city a list of what the '
             'horse requires: a stall of marble, a manger of ivory, purple blankets and a collar of precious stones. '
             'Soldiers already go round the streets on the eve of every race, ordering silence so that he can sleep. '
             'Guests are invited to dine in his name. And it is whispered that the ruler means to make him a consul. The '
             'senators have stopped laughing.',
        art=('Incitatus',
             'Inside a Roman palace: a sleek dark-brown racehorse stands in a stall built of white and rose marble, eating '
             'from a carved ivory manger, wearing a purple blanket and a collar set with jewels. Two servants in tunics '
             'bow to him with a silver dish of oats, while through an archway three men in white togas stare in '
             'disbelief.',
             'Rich marble whites, imperial purple and gold; deadpan comedy; no text.'),
        events=[
            ev('Grant him the marble, the ivory and the purple, but not the consulship.', gold=-120,
               building='BUILDING_HZ_MARBLE_STALL'),
            ev('Announce his candidacy, and let the senators pay to change your mind.', gold=80, rgold=40),
            ev('Invite the whole city to dine in the horse\'s name.', gold=-80, culture=120, happyturns=8),
        ])

# ------------------------------------------------------------------ Renaissance
trigger('DURER_RHINOCEROS', 'Renaissance', 30,
        buildings=['BUILDING_PRINTERS_WORKSHOP'], obsolete=['TECH_ZOOLOGY'],
        cond="Printer's Workshop in the city; ends at Zoology (people know better)",
        summary='print it as it is (gold) / see the real beast first (gold; 10 pct research) / hang the first print '
                '(culture, festival)',
        news='An engraver of the %s1_civ_adjective city of %s2_city has made a famous picture of a rhinoceros he has '
             'never seen.',
        text='A live rhinoceros has reached a distant king\'s court, the first seen in these lands for more than a '
             'thousand years, and everyone wants to know what it looks like. The finest engraver in %s2_city has never '
             'seen it. Working from a rough sketch and a letter, he has carved a beast in riveted armor, with scaly legs '
             'and a small twisted horn on its back for good measure. It is magnificent. It is also wrong.',
        art=('The armored rhinoceros',
             'A Renaissance print shop with a big wooden printing press: a proud engraver in a black cap holds up a large '
             'black-and-white woodcut print of a fantastic rhinoceros covered in riveted armor plates, with scaly legs and '
             'a small twisted horn on its shoulders. Beside him an apprentice compares the print with a tiny scrap of '
             'rough sketch and looks doubtful.',
             'The rhinoceros picture should look like a bold woodcut, black lines on cream paper; warm workshop light; '
             'no letters, monograms or captions, no text.'),
        events=[
            ev('Print it exactly as it is, armor, horn and all.', gold=300, rgold=300),
            ev('Send the engraver to see the real beast before we print anything.', gold=-300, techpct=10),
            ev('Hang the first print in the town hall, and let the city marvel.', culture=500, happyturns=5),
        ])

trigger('BALLOON_PASSENGERS', 'Renaissance', 30,
        buildings=['BUILDING_PALACE'], techs=['TECH_HOT_AIR_BALLOON'], obsolete=['TECH_FLIGHT'],
        cond='Palace (capital); Hot Air Balloon; ends at Flight',
        summary='send up all three (festival) / pension the sheep (gold; +1 happy) / send it up empty (10 pct research; '
                '35 pct: pitchforks, anger)',
        news='The %s1_civ_adjective court at %s2_city is about to send a sheep, a duck and a rooster up in a balloon.',
        text='The balloon makers have come to the palace at %s2_city with a painted bag of cloth and paper as tall as a '
             'house. Nobody knows whether a living creature can breathe up among the clouds, so they propose to send '
             'passengers first: a sheep, because it is said to be built much like a man; a duck, which is used to '
             'heights; and a rooster, which is not. The whole court has come to watch. The sheep looks resigned.',
        art=('The first passengers',
             'A palace courtyard in the 1780s crowded with courtiers in powdered wigs and silk: a tall blue and gold '
             'hot-air balloon painted with ornaments rises from a wooden platform, smoke drifting from below. In a wicker '
             'cage hanging beneath it sit a woolly sheep, a duck and a rooster, peering over the edge. A king and queen '
             'watch from a balcony; a man in the crowd waves his hat.',
             'Pastel blues and golds, festive and funny, the animals\' faces readable; no text.'),
        events=[
            ev('Send up all three, and let the court cheer.', happyturns=10),
            ev('Name the sheep Climb-to-the-Sky, and pension it in the palace gardens.', gold=-300, happy=1),
            ev('Send the balloon up empty, to see how high it goes.', techpct=10, add=[(4, 35)]),
            ev('The balloon comes down.', followup=True, anger=2,
               local='The empty balloon from %s2_city came down in a village field, where the frightened farmers attacked '
                     'it with pitchforks before anyone could explain.'),
        ])

# ------------------------------------------------------------------ Industrial
trigger('CLEVER_HANS', 'Industrial', 30,
        buildings=['BUILDING_UNIVERSITY'], techs=['TECH_INDUSTRIAL_LIFESTYLE'], obsolete=['TECH_PSYCHOLOGY'],
        cond='University in the city; Industrial Lifestyle; ends at Psychology (the lesson is learned)',
        summary='let the student test him (10 pct research) / a grand tour (gold) / the great square, free to all '
                '(culture, festival)',
        news='A horse in the %s1_civ_adjective city of %s2_city is said to do arithmetic.',
        text='A retired schoolmaster in %s2_city has taught his horse, Hans, to count. Ask Hans what three and five make, '
             'and he taps his hoof eight times. He tells the time, knows the calendar and spells out words in a tapping '
             'code. A committee of learned men has examined him and found no trick. Now a young student has noticed '
             'something odd: Hans gets almost every sum wrong when the person asking does not know the answer either.',
        art=('Clever Hans',
             'A sunny courtyard in an old city around 1900: a grey horse with a white mane lifts a front hoof to tap the '
             'ground, while an old man with a white beard, black coat and wide-brimmed hat stands beside him holding up a '
             'small blackboard covered with dots. A crowd of gentlemen in bowler hats and ladies with parasols watches; '
             'one young man with a notebook watches the old man\'s face instead of the horse.',
             'Warm sepia-tinted daylight, gentle humor; no readable numbers, letters or words, no text.'),
        events=[
            ev('Let the student run his tests, and publish whatever he finds.', techpct=10),
            ev('Take Hans on a grand tour. A horse that does sums sells tickets.', gold=600, rgold=400),
            ev('Put Hans in the great square, and let every child ask him a sum.', culture=1000, happyturns=5),
        ])

# ------------------------------------------------------------------ Atomic
trigger('HACHIKO', 'Atomic', 30,
        buildings=['BUILDING_RAILROAD_STATION'], techs=['TECH_ATOMIC_LIFESTYLE'], obsolete=['TECH_INFORMATION_LIFESTYLE'],
        cond='Railroad Station in the city; Atomic Lifestyle; ends at Information Lifestyle',
        summary='a bronze statue while he can see it (gold; Statue of Hachiko) / leave him in peace (festival) / his story '
                'in every school (culture)',
        news='A dog called Hachiko has met every evening train at the station of the %s1_civ_adjective city of %s2_city '
             'for years.',
        text='Every evening a big cream-colored dog called Hachiko trots to the railway station at %s2_city to meet his '
             'master\'s train. His master, a professor at the university, died suddenly at work years ago and never came '
             'home. The dog still comes, every evening, at the same hour, and waits until the last train has gone. The '
             'street sellers feed him. Since a newspaper told his story, the whole country has been watching.',
        art=('Hachiko',
             'Early evening outside a 1920s Japanese railway station with a tiled roof and a wooden ticket gate: a big '
             'cream-colored Akita dog with pricked ears and a curled tail sits alone by the gate, gazing toward the '
             'platform. Commuters in coats and hats hurry past; a street seller in an apron sets down a small bowl of '
             'food beside him.',
             'Soft lamplight and dusk blue, quiet and warm rather than sad; no signs with readable text, no text.'),
        events=[
            ev('Raise a bronze statue of him at the station, while he can see it.', gold=-1000,
               building='BUILDING_HZ_HACHIKO_STATUE'),
            ev('Let the street sellers feed him, and leave him in peace.', happyturns=10),
            ev('Tell his story in every schoolroom in the land.', culture=1200),
        ])

trigger('EMU_WAR', 'Atomic', 30,
        plot=dict(improvements=['IMPROVEMENT_FARM']),
        techs=['TECH_AUTOMATIC_WEAPONS'], obsolete=['TECH_ECOLOGY'],
        cond='a Farm in the city radius; Automatic Weapons; ends at Ecology',
        summary='send in the machine guns (gold; culture; 80 pct: the emus win, anger) / a long fence (gold; +2 food on '
                'the farm) / concede and adopt a mascot (free Subdued Emu)',
        news='Thousands of emus have invaded the wheat farms around the %s1_civ_adjective city of %s2_city.',
        text='After the breeding season, thousands of emus have marched in from the dry country and settled on the wheat '
             'farms around %s2_city. They eat the grain, trample what they do not eat and walk through the fences as if '
             'they were not there. The farmers, many of them old soldiers, have asked for the army. The army has offered '
             'a major, two machine guns and a great deal of ammunition. Nobody has asked the emus.',
        art=('The Great Emu War',
             'A wide golden wheat field under a huge blue outback sky: dozens of emus run off in every direction through '
             'the wheat, while far behind them a small open truck carrying two soldiers in slouch hats and a machine gun '
             'bounces helplessly over the rough ground. In the foreground one emu has stopped and looks back over its '
             'shoulder with an unimpressed expression.',
             'Sunny and comic, like a cartoon chase; no blood and nobody hurt; no text.'),
        events=[
            ev('Send in the major and his machine guns. What could go wrong?', gold=-500, culture=1500, add=[(4, 80)]),
            ev('Build a long fence, and pay the farmers to keep it mended.', gold=-1200, plot=[(FOOD, 2)]),
            ev('Concede, and adopt the boldest emu as the regiment\'s mascot.', unit=('UNIT_SUBDUED_EMU', 1)),
            ev('The emus win.', followup=True, anger=2,
               local='The emus of %s2_city have won. They split into small groups, outran the gun truck and waited out the '
                     'jammed guns, and the major has gone home. The newspapers of the whole world are delighted.'),
        ])

trigger('WOJTEK', 'Atomic', 30,
        buildings=BARRACKS, techs=['TECH_ATOMIC_LIFESTYLE', 'TECH_ARTILLERY'], obsolete=['TECH_INFORMATION_LIFESTYLE'],
        cond='Barracks, Garrison or Military Base in the city; Atomic Lifestyle and Artillery; ends at Information Lifestyle',
        summary='enlist him (gold; all siege units get Combat I) / the company badge (culture, festival) / a quiet zoo '
                '(+1 happy)',
        news='A brown bear has joined the artillery supply company of the %s1_civ_adjective army at %s2_city.',
        text='The supply company at %s2_city has a new recruit: a brown bear called Wojtek, bought as a cub from a boy on '
             'a mountain road and raised on condensed milk from a bottle. He wrestles with the men, drinks their beer and, '
             'they swear, has learned to carry crates of shells. The troopship that will take the company to the front '
             'does not carry pets. The men have a plan: make the bear a soldier.',
        art=('Wojtek',
             'A dusty army camp with olive tents and trucks in warm Mediterranean light: a big brown bear stands upright '
             'on his hind legs, cheerfully carrying a long wooden ammunition crate in his arms, while laughing soldiers in '
             'khaki shirts and berets look on. On the door of a truck is painted a simple emblem of a bear carrying a '
             'shell.',
             'Affectionate and funny; no flags or national insignia, no text.'),
        events=[
            ev('Enlist him as a private, with a rank, a paybook and rations.', gold=-600,
               ucp=[('UNITCOMBAT_SIEGE', 'PROMOTION_COMBAT1')]),
            ev('Paint him on the company badge: a bear carrying a shell.', culture=1200, happyturns=5),
            ev('Find him a quiet zoo with a pool, far from the front.', happy=1),
        ])

# ------------------------------------------------------------------ Information
trigger('MAYOR_STUBBS', 'Information', 30,
        techs=['TECH_ONLINE_COMMUNITY'], obsolete=['TECH_NANOTECH_LIFESTYLE'],
        cond='Online Community; ends at Nanotech Lifestyle',
        summary='confirm the mayor (+1 happy) / the mayor on every poster (gold) / an office, a sash and a press '
                'secretary (gold; culture)',
        news='A ginger cat has been made honorary mayor of a district of the %s1_civ_adjective city of %s2_city.',
        text='The river district of %s2_city has a new honorary mayor, and he is a ginger cat called Stubbs. The story '
             'goes that the voters liked none of the candidates and wrote in the kitten from the general store instead. '
             'His record so far is spotless: no new taxes, no scandals, no broken promises and a long nap every '
             'afternoon. Tourists have started arriving with cameras. The city council would like to know whether any of '
             'this is legal.',
        art=('Mayor Stubbs',
             'Inside a small wooden general store in a snowy mountain town, snowy peaks visible through the window: a big '
             'ginger cat with a stubby tail sits on the shop counter like an official, wearing a little sash, gazing '
             'calmly at a crowd of tourists with cameras squeezing through the door. An old shopkeeper in a plaid shirt '
             'leans on the counter, grinning.',
             'Cozy warm interior against cold blue snow outside, deadpan humor; no readable writing on the sash or '
             'signs, no text.'),
        events=[
            ev('Confirm the mayor. His record speaks for itself.', happy=1),
            ev('Put the mayor on every tourist poster.', gold=1500, rgold=1000),
            ev('Give the mayor an office, a sash and a press secretary.', gold=-1000, culture=2500),
        ])

trigger('MOON_TARDIGRADES', 'Information', 30,
        buildings=['BUILDING_COMMERCIAL_SPACEPORT'], obsolete=['TECH_LUNAR_COLONIZATION'],
        cond='Commercial Spaceport in the city; ends at Lunar Colonization',
        summary='claim the first colony on the Moon (culture, festival) / send a lander to look (gold; 10 pct research) / '
                'leave them be (festival)',
        news='A private lander from the %s1_civ_adjective city of %s2_city has crashed on the Moon with a cargo of '
             'tardigrades.',
        text='The little private lander from %s2_city reached the Moon after all, a little faster than planned and in '
             'several pieces. Among its cargo were a library etched on thin metal discs and a few thousand tardigrades: '
             'water bears, animals about the size of a grain of sand that can survive being dried out, frozen and left in '
             'the vacuum of space. '
             'They traveled dried. Nobody can say whether the Moon now has inhabitants. The newspapers have already '
             'decided that it does.',
        art=('Water bears on the Moon',
             'A split picture: on the left, one tardigrade hugely magnified, a plump translucent eight-legged creature '
             'with tiny claws, like a chubby little bear, drifting among grains of dust; on the right, the grey cratered '
             'surface of the Moon under a black sky with the blue Earth on the horizon, where a small crumpled spacecraft '
             'and a shiny metal disc lie in the dust.',
             'Gentle humor; cool greys and blues with a warm pinkish tardigrade; no text.'),
        events=[
            ev('Claim the first colony on the Moon, population several thousand.', culture=2000, happyturns=5),
            ev('Send the next lander to look for them.', gold=-1500, techpct=10),
            ev('Leave them be. They have survived worse.', happyturns=8),
        ])


# ====================================================================================== EMITTERS
def ttype(t):
    return 'EVENTTRIGGER_HZ_QZ_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_QZ_%s_%d' % (t['name'], i)


def art_id(t):
    return 'hz_qz_' + t['name'].lower()


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_QZ_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_QZ_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_QZ_%s_%d' % (t['name'], i)


def k_local(t, i):
    return 'TXT_KEY_NEWS_EVENT_HZ_QZ_%s_%d' % (t['name'], i)


def m_id(m):
    return m['type'][len('BUILDING_'):].lower()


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
    a('\t\t\t<EventArt>Art/Event_Images/Horizons/%s.dds</EventArt>' % art_id(t))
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
        for blk, item, key in (('FeaturesRequired', 'FeatureType', 'features'),
                               ('ImprovementsRequired', 'ImprovementType', 'improvements')):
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
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('rgold'):
        a('\t\t\t<iRandomGold>%d</iRandomGold>' % e['rgold'])
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
    if e.get('techpct'):
        a('\t\t\t<iTechPercent>%d</iTechPercent>' % e['techpct'])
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
    if e.get('building'):
        a('\t\t\t<Building>%s</Building>' % e['building'])
        a('\t\t\t<iBuildingChange>1</iBuildingChange>')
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
    if e.get('plot'):
        a('\t\t\t<PlotExtraYields>')
        for y, n in e['plot']:
            a('\t\t\t\t<PlotExtraYield>')
            a('\t\t\t\t\t<YieldType>%s</YieldType>' % y)
            a('\t\t\t\t\t<iExtraYield>%d</iExtraYield>' % n)
            a('\t\t\t\t</PlotExtraYield>')
        a('\t\t\t</PlotExtraYields>')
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


def emit_memorial(m):
    L = []
    a = L.append
    t = m['type']
    a('\t\t<BuildingInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<MapCategoryTypes>')
    a('\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>')
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t)
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a('\t\t\t<Advisor>ADVISOR_CULTURE</Advisor>')
    a('\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % t)
    a('\t\t\t<bNukeImmune>1</bNukeImmune>')
    a('\t\t\t<iCost>-1</iCost>')
    a('\t\t\t<iConquestProb>100</iConquestProb>')
    if m['happy']:
        a('\t\t\t<iHappiness>%d</iHappiness>' % m['happy'])
    if m['trade']:
        a('\t\t\t<iTradeRoutes>%d</iTradeRoutes>' % m['trade'])
    if m['espdef']:
        a('\t\t\t<iEspionageDefense>%d</iEspionageDefense>' % m['espdef'])
    a('\t\t\t<iAsset>1</iAsset>')
    if m['commerce']:
        a('\t\t\t<CommerceChanges>')
        for v in m['commerce']:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceChanges>')
    if m['xp']:
        a('\t\t\t<UnitCombatFreeExperiences>')
        for uc, n in m['xp']:
            a('\t\t\t\t<UnitCombatFreeExperience>')
            a('\t\t\t\t\t<UnitCombatType>%s</UnitCombatType>' % uc)
            a('\t\t\t\t\t<iExperience>%d</iExperience>' % n)
            a('\t\t\t\t</UnitCombatFreeExperience>')
        a('\t\t\t</UnitCombatFreeExperiences>')
    a('\t\t</BuildingInfo>')
    return L


def texts():
    out = []
    for t in TRIGGERS:
        out.append((k_news(t), t['news'], 'news'))
        out.append((k_text(t), t['text'], 'body'))
        for i, e in all_events(t):
            out.append((k_desc(t, i), e['desc'], 'button'))
            if e.get('local'):
                out.append((k_local(t, i), e['local'], 'local'))
    for m in MEMORIALS:
        out.append(('TXT_KEY_' + m['type'], m['name'], 'name'))
        out.append(('TXT_KEY_%s_PEDIA' % m['type'], m['pedia'], 'pedia'))
        out.append(('TXT_KEY_%s_STRATEGY' % m['type'], m['strategy'], 'strategy'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/QZ/_work/gen_qz.py.'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch QZ (round 4 Curiosities): famous animals - 14 one-time random event triggers, '
            'one true animal story each, Prehistoric to Information. Pure XML, no Python hooks. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch QZ (round 4 Curiosities): the choices (and chance follow-ups) of the famous-animal '
           'event triggers. Pure XML, no Python hooks. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    era = None
    for t in TRIGGERS:
        if t['era'] != era:
            era = t['era']
            trig.append('\t\t<!-- %s -->' % era)
            evs.append('\t\t<!-- %s -->' % era)
        trig.extend(emit_trigger(t))
        for i, e in all_events(t):
            evs.extend(emit_event(t, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    bld = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch QZ (round 4 Curiosities): four memorials to famous animals. No city can build '
           'them (iCost -1, the DLL default the live mod uses for its 698 unbuildable buildings); each is granted only by '
           'one choice of one QZ event (Building + iBuildingChange 1). %s -->' % gen,
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for m in MEMORIALS:
        bld.extend(emit_memorial(m))
    bld += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\ttitle\tsubject\tnotes\titem']
    for t in TRIGGERS:
        title, subject, notes = t['art']
        art.append('%s\tevent\t%s\t%s\t%s Used by: %s. File: Art/Event_Images/Horizons/%s.dds (256x256).\tevent' % (
            art_id(t), title, subject, notes, ttype(t), art_id(t)))
    for m in MEMORIALS:
        title, subject, notes = m['art']
        art.append('%s\ticon\t%s\t%s\t%s Memorial building %s (granted by an event only).\tbuilding' % (
            m_id(m), title, subject, notes, m['type']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QZ_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QZ_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QZ_CIV4BuildingInfos.xml'), bld)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QZ_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_QZ.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'local': {'%s1_civ_adjective', '%s2_city'},
           'button': set(), 'name': set(), 'pedia': set(), 'strategy': set()}
PERMANENT = ('happy', 'health', 'plot', 'ucp', 'building')
# Effect envelopes per era (EE / EL calibration against same-era core events; see notes_QZ.md)
GOLD_BAND = {'Prehistoric': 40, 'Ancient': 90, 'Classical': 240, 'Renaissance': 1000, 'Industrial': 1800,
             'Atomic': 2500, 'Information': 5000}
CULTURE_BAND = {'Prehistoric': 100, 'Ancient': 150, 'Classical': 200, 'Renaissance': 800, 'Industrial': 1000,
                'Atomic': 1500, 'Information': 3000}


def words(s):
    return len(s.split())


def has_cost(e):
    """True if the event takes anything away: gold, anger, disorder, happiness, health, population or a yield."""
    return ((e.get('gold') or 0) + min(0, e.get('rgold') or 0) < 0 or bool(e.get('anger')) or bool(e.get('revolt'))
            or (e.get('happy') or 0) < 0 or (e.get('health') or 0) < 0 or (e.get('pop') or 0) < 0
            or any(n < 0 for _, n in (e.get('plot') or [])))


def costless(t, e):
    """The round-4 rule for the always-available choice: it costs nothing at all and can never be greyed out - no
    cost of any kind, no research percent (needs a valid tech), no culture (refused near the int32 culture ceiling),
    no building grant (refused if the city has it) and no chance of a follow-up that costs something."""
    if has_cost(e) or e.get('techpct') or e.get('culture') or e.get('building') or e.get('prereq'):
        return False
    idx = dict(all_events(t))
    return not any(j not in idx or has_cost(idx[j]) for j, _ in (e.get('add') or []))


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
        if kind == 'body' and not (40 <= n <= 90):
            problems.append('%s: popup body has %d words (want 40-90)' % (k, n))
        if kind in ('body', 'local') and '%s2_city' not in eng:
            problems.append('%s: %s text does not name the city' % (k, kind))
        if kind == 'button' and (n > 14 or not eng.endswith(('.', '?'))):
            problems.append('%s: button text has %d words or no closing full stop / question mark' % (k, n))
        if kind == 'pedia' and not (90 <= n <= 160):
            problems.append('%s: pedia has %d words (want 90-160)' % (k, n))
        if kind == 'strategy' and (re.search(r'\d', eng) or eng.count('.') > 2):
            problems.append('%s: strategy quotes a number or has more than two sentences' % k)
    names = set()
    memorial_types = set(m['type'] for m in MEMORIALS)
    granted = collections.Counter()
    eras = collections.Counter()
    for t in TRIGGERS:
        nm = t['name']
        eras[t['era']] += 1
        if nm in names:
            problems.append('duplicate trigger %s' % nm)
        names.add(nm)
        if t['era'] not in ERAS:
            problems.append('%s: unknown era %s' % (nm, t['era']))
        if not t['obsolete']:
            problems.append('%s: no ObsoleteTechs (era gating)' % nm)
        if t['weight'] <= 0:
            problems.append('%s: weight %d (one-time triggers here use a positive weight)' % (nm, t['weight']))
        if not t['buildings'] and not t['techs'] and not t['plot']:
            problems.append('%s: no gate at all' % nm)
        title, subject, notes = t['art']
        if words(subject) < 30 or 'no text' not in notes.lower():
            problems.append('%s: picture brief too short or does not say no text' % nm)
        for x in (title, subject, notes):
            if '\t' in x or '\n' in x:
                problems.append('%s: tab or newline in the art brief' % nm)
        ch = choices(t)
        if len(ch) != 3:
            problems.append('%s: %d choices (this batch offers three)' % (nm, len(ch)))
        free = any(costless(t, e) for i, e in ch)
        for i, e in ch:
            if e.get('techpct') and e['techpct'] > 10:
                problems.append('%s_%d: iTechPercent above 10' % (nm, i))
            if e.get('building'):
                granted[e['building']] += 1
                if e['building'] not in memorial_types:
                    problems.append('%s_%d: grants %s, which is not one of this batch\'s memorials' % (nm, i, e['building']))
        if not free:
            problems.append('%s: no choice that costs nothing (gold, anger, disorder, happiness, health, population, '
                            'yields, research percent, culture, a grant or a bad follow-up)' % nm)
        idx = dict(all_events(t))
        n_effects = 0
        for i, e in all_events(t):
            keys = set(e) - {'desc', 'followup', 'local', 'aivalue', 'add'}
            n_effects += 1 if keys else 0
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold does nothing' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold have different signs' % (nm, i))
            g = abs(e.get('gold') or 0) + abs(e.get('rgold') or 0)
            if g > GOLD_BAND[t['era']]:
                problems.append('%s_%d: gold %d above the %s band %d' % (nm, i, g, t['era'], GOLD_BAND[t['era']]))
            if (e.get('culture') or 0) > CULTURE_BAND[t['era']]:
                problems.append('%s_%d: culture above the %s band' % (nm, i, t['era']))
            if abs(e.get('happy') or 0) > 1 or abs(e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy/health above 1 (small, city-local events)' % (nm, i))
            if not (0 <= (e.get('anger') or 0) <= 2) or not (0 <= (e.get('happyturns') or 0) <= 10):
                problems.append('%s_%d: anger or festival outside the house band' % (nm, i))
            if e.get('plot') and not is_plot_trigger(t):
                problems.append('%s_%d: PlotExtraYields on a trigger without a plot requirement (would hit the city tile)' % (nm, i))
            if e.get('unit') and not e['unit'][0].startswith('UNIT_SUBDUED_'):
                problems.append('%s_%d: free unit %s is not a subdued animal' % (nm, i, e['unit'][0]))
            for j, chance in e.get('add') or []:
                if j not in idx or not idx[j].get('followup'):
                    problems.append('%s_%d: follow-up %d missing' % (nm, i, j))
                if not (0 < chance < 100):
                    problems.append('%s_%d: follow-up chance %d' % (nm, i, chance))
            if e.get('followup'):
                if not e.get('local'):
                    problems.append('%s_%d: follow-up without LocalInfoText' % (nm, i))
                if (e.get('gold') or 0) < 0 or e.get('techpct') or (e.get('pop') or 0) < 0 or e.get('culture') \
                        or e.get('building') or e.get('unit'):
                    problems.append('%s_%d: follow-up could be unavailable when rolled' % (nm, i))
                if e.get('add'):
                    problems.append('%s_%d: follow-up with its own follow-ups' % (nm, i))
                if not any(j == i for _, x in ch for j, _ in (x.get('add') or [])):
                    problems.append('%s_%d: follow-up not reached by any choice' % (nm, i))
            elif e.get('local'):
                problems.append('%s_%d: LocalInfoText on a button choice' % (nm, i))
        if n_effects < len(t['events']):
            problems.append('%s: a choice without any effect' % nm)
    for m in MEMORIALS:
        if granted[m['type']] != 1:
            problems.append('memorial %s is granted by %d choices (want exactly one)' % (m['type'], granted[m['type']]))
        if not m['type'].startswith('BUILDING_HZ_'):
            problems.append('memorial %s: Type prefix' % m['type'])
        if m['happy'] > 1 or (m['commerce'] and max(m['commerce']) > 3):
            problems.append('memorial %s: effects larger than a small memorial' % m['type'])
        title, subject, notes = m['art']
        if words(subject) < 25 or 'no text' not in notes.lower():
            problems.append('memorial %s: icon brief too short or does not say no text' % m['type'])
    if len(MEMORIALS) > 4:
        problems.append('more than four memorials')
    if len(TRIGGERS) != 14:
        problems.append('%d triggers (the brief asks for 14)' % len(TRIGGERS))
    early = sum(eras[e] for e in ('Prehistoric', 'Ancient', 'Classical'))
    if early < 6:
        problems.append('only %d triggers in the first three eras' % early)
    ids = [art_id(t) for t in TRIGGERS] + [m_id(m) for m in MEMORIALS]
    if len(set(ids)) != len(ids):
        problems.append('duplicate art id')
    return problems


def table():
    rows = ['| Trigger (EVENTTRIGGER_HZ_QZ_...) | Era | Condition and window | iWeight | Choices: effects |',
            '|---|---|---|---|---|']
    for t in TRIGGERS:
        rows.append('| %s | %s | %s | %d | %s |' % (t['name'], t['era'], t['cond'], t['weight'], t['summary']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    ne = sum(len(t['events']) for t in TRIGGERS)
    nf = sum(1 for t in TRIGGERS for e in t['events'] if e.get('followup'))
    print('triggers %d; events %d (choices %d, follow-ups %d); memorials %d; text keys %d; art rows %d' % (
        len(TRIGGERS), ne, ne - nf, nf, len(MEMORIALS), len(texts()), len(TRIGGERS) + len(MEMORIALS)))
    bw = [words(t['text']) for t in TRIGGERS]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    pw = [words(m['pedia']) for m in MEMORIALS]
    print('memorial pedia words: %s' % pw)
    print('per era: %s' % ', '.join('%s %d' % (e, sum(1 for t in TRIGGERS if t['era'] == e)) for e in ERAS))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
