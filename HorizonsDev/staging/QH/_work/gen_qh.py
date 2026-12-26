# -*- coding: utf-8 -*-
"""gen_qh.py - single source of truth for Horizons batch QH (round 4 "Curiosities": hoaxes, manias and bloodless wars).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_QH_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_QH_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_QH_CIV4GameText.xml
    art_requests_QH.tsv

Derived from staging/EE/_work/gen_ee.py, staging/EL/_work/gen_el.py (round 2) and staging/OE/_work/gen_oe.py (round 3).
Everything is declared in the DATA section; the emitters keep the element order of C2C_CIV4EventSchema.xml and the
self-checks at the end enforce the batch rules (notes_QH.md, memory note c2c-event-authoring-gotchas.md, ROUND4_GUIDE.md).
Run:  python gen_qh.py [--table]
"""
import os, re, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'

TRIGGERS = []
ERA_TITLES = collections.OrderedDict([
    ('A', 'Ancient (C2C_ERA_ANCIENT, x19-31)'),
    ('C', 'Classical (C2C_ERA_CLASSICAL, x32-40)'),
    ('M', 'Medieval (C2C_ERA_MEDIEVAL, x41-49)'),
    ('R', 'Renaissance (C2C_ERA_RENAISSANCE, x50-60)'),
    ('I', 'Industrial (C2C_ERA_INDUSTRIAL, x61-70)'),
    ('T', 'Atomic (C2C_ERA_ATOMIC, x71-85)'),
    ('N', 'Information (C2C_ERA_INFORMATION, x86-98)'),
])
# Same-era live envelope (round-2 notes_EE.md / notes_EL.md, core events of the era): max |gold| + |random gold|, city
# culture burst range, weight band (one-time triggers), max building extra yield/commerce per entry.
BANDS = {
    'A': dict(gold=90, culture=(80, 150), weight=(10, 15), bonus=1),
    'C': dict(gold=240, culture=(120, 260), weight=(10, 15), bonus=1),
    'M': dict(gold=300, culture=(150, 300), weight=(10, 15), bonus=2),
    'R': dict(gold=800, culture=(300, 800), weight=(20, 35), bonus=3),
    'I': dict(gold=1500, culture=(600, 1200), weight=(20, 35), bonus=3),
    'T': dict(gold=2500, culture=(1000, 2000), weight=(20, 35), bonus=3),
    'N': dict(gold=3000, culture=(1500, 3000), weight=(20, 35), bonus=3),
}


def ev(desc, **fx):
    """One choice (or follow-up).  Effects (all city effects; every event carries bPickCity 1):
    gold, rgold (iGold / iRandomGold, game-speed scaled), to_player (bGoldToPlayer: the other civ receives our payment),
    culture, techpct, prereq (PrereqTech), unit=(UNIT, n), bxy=[(building, yield, n)], bxc=[(building, commerce, n)],
    happy, health (permanent), anger (iHurryAnger), happyturns, revolt (iRevoltTurns), spec=[(specialist, n)],
    plot=[(yield, n)] (PlotExtraYields, plot triggers only), attitude (iOurAttitudeModifier + iAttitudeModifier),
    other=text (OtherPlayerPopup), pop, add=[(index, chance)], followup=True, local=text (LocalInfoText), aivalue
    """
    d = dict(fx)
    d['desc'] = desc
    return d


def trigger(name, era, weight, news, text, art, events, buildings=(), techs=(), obsolete=(), minpop=None,
            pickplayer=False, borders=0, plot=None, story='', summary=''):
    TRIGGERS.append(dict(name=name, era=era, weight=weight, news=news, text=text, art=art, events=events,
                         buildings=list(buildings), techs=list(techs), obsolete=list(obsolete), minpop=minpop,
                         pickplayer=pickplayer, borders=borders, plot=plot, story=story, summary=summary))


GOLD, RESEARCH, CULTURE = 'COMMERCE_GOLD', 'COMMERCE_RESEARCH', 'COMMERCE_CULTURE'
FOOD, PROD, COMM = 'YIELD_FOOD', 'YIELD_PRODUCTION', 'YIELD_COMMERCE'
NO_TEXT = 'No letters, numbers or readable writing anywhere in the picture.'

# ====================================================================================== DATA
# ------------------------------------------------------------------ Ancient
trigger('COPPER_COMPLAINT', 'A', 12, buildings=['BUILDING_MARKET'], techs=['TECH_WRITING'], obsolete=['TECH_CURRENCY'],
        story='Ur, about 1750 BC: the customer Nanni complains on a clay tablet (British Museum) that the merchant Ea-nasir '
              'sold him poor copper ingots and sent his messengers home empty-handed; more complaints were found in the '
              'same house.',
        summary='frame the tablet (culture) / refund and send good ingots (gold; +1 gold on the Market) / file it with the '
                'others (gold; anger)',
        news="A customer's furious complaint about bad copper, pressed into clay, is being read aloud in the market of the "
             "%s1_civ_adjective city of %s2_city.",
        text='Ea-nasir, a copper merchant of %s2_city, has received a clay tablet from a customer named Nanni, and half the '
             'market has read it over his shoulder. The ingots were not as promised, Nanni writes. His messengers were sent '
             'home empty-handed, through enemy country. From now on he will choose every ingot himself. What, he asks, does '
             'Ea-nasir take him for? It turns out the merchant keeps a whole pile of letters like this.',
        art=('The complaint tablet',
             'A Bronze Age Mesopotamian merchant house of mud brick, seen from its sunny courtyard: a plump copper merchant in '
             'a fringed wool robe sits sheepishly on a stool holding a small clay tablet, while neighbors crowd round to '
             'read it over his shoulder, grinning. Behind him a wooden shelf sags under dozens more clay tablets. A few dull, '
             'lumpy copper ingots lie on a reed mat at his feet.',
             'Warm afternoon light, ochre, terracotta and dull copper tones, comic faces. ' + NO_TEXT),
        events=[
            ev('Frame the tablet and hang it in the palace.', culture=100),
            ev('Refund the copper, and send him ingots worth the name.', gold=-60, bxc=[('BUILDING_MARKET', GOLD, 1)]),
            ev('File it with the other complaints.', gold=40, rgold=30, anger=1),
        ])

trigger('OLDEST_JOKE', 'A', 12, buildings=['BUILDING_SCHOOL_OF_SCRIBES', 'BUILDING_LIBRARY'], techs=['TECH_WRITING'],
        obsolete=['TECH_DRAMA'],
        story='Sumer, about 1900 BC: the oldest recorded joke, a proverb copied by scribal pupils, about a young woman and '
              'a noise (mentioned, not quoted). The Library is listed because it replaces the School of Scribes.',
        summary='copy it a hundred times (research percent) / tell it at the festival (festival) / a royal joker at court '
                '(gold; 1 free Artist)',
        news='A scribe of the %s1_civ_adjective city of %s2_city has written down a joke, and the whole city is repeating it.',
        text='A teacher at the scribal school of %s2_city has done what nobody has done before: he has written a joke down. '
             'It concerns a young bride and a noise, and it is not suitable for the temple. His pupils have copied it onto '
             'every practice tablet in the school, and by evening the whole city was repeating it. The senior scribes say '
             'that writing was invented for counting barley.',
        art=('The oldest joke',
             'A Bronze Age scribal school in a sunny mud-brick courtyard: rows of boys sit cross-legged with wet clay tablets '
             'on their knees and reed styluses in hand, all laughing helplessly; one has toppled over backwards. At the front '
             'a stern old teacher holds up a tablet and is trying very hard to keep a straight face. In the doorway a priest '
             'in a tall hat looks deeply shocked.',
             'Bright daylight, sand and lapis-blue tones, warm and silly. ' + NO_TEXT),
        events=[
            ev('Have every pupil copy it out a hundred times.', techpct=8),
            ev('Tell it at the harvest festival.', happyturns=8),
            ev('Give the teacher a place at court as the royal joker.', gold=-80, spec=[('SPECIALIST_ARTIST', 1)]),
        ])

trigger('KING_LIST', 'A', 12, buildings=['BUILDING_PALACE'], techs=['TECH_WRITING'], obsolete=['TECH_CALENDAR'],
        story='The Sumerian King List (copies about 2100-1800 BC): Alulim reigned 28,800 years, Alalgar 36,000, '
              'En-men-lu-ana 43,200, then the flood swept over and reigns grew shorter.',
        summary='add our ruler with 10,000 years (culture; anger) / check the numbers (research percent) / read it at New '
                'Year (festival)',
        news='The scribes of the %s1_civ_adjective court at %s2_city have finished a list of kings. The first reigned for '
             '28,800 years.',
        text='The scribes of %s2_city have finished the great list of kings, from the day kingship first came down from '
             'heaven. The first king, it records, reigned for 28,800 years. The second reigned for 36,000. A later king '
             'managed 43,200, before a flood swept over the land and reigns became a good deal shorter. The present reign, '
             'the scribes note respectfully, has some catching up to do.',
        art=('The list of kings',
             'A palace hall of mud brick hung with woven rugs: a proud royal scribe presents a tall four-sided clay prism, '
             'covered top to bottom in tiny wedge-shaped marks, to a young king on a throne, who is counting on his fingers '
             'with a worried frown. On the wall behind them, painted kings with absurdly long white beards that trail across '
             'the floor look down.',
             'Rich lapis blue, gold and brick red, solemn but comic. ' + NO_TEXT),
        events=[
            ev('Add our ruler to the list, with a reign of ten thousand years.', culture=120, anger=1),
            ev('Have the scribes check every number against the temple records.', techpct=8),
            ev('Read the whole list aloud at the New Year festival.', happyturns=8),
        ])

trigger('TOMB_REGISTER', 'A', 12, buildings=['BUILDING_BREWERY'], techs=['TECH_WRITING', 'TECH_MUMMIFICATION'],
        obsolete=['TECH_LITERATURE'],
        story='Deir el-Medina, Egypt, about 1250 BC: an ostracon (British Museum EA 5634) logs why the royal tomb builders '
              'missed work - brewing beer, a scorpion sting, a bad eye, being with the boss.',
        summary='dock the brewers (gold; anger) / accept every excuse (festival) / brew for the crew (gold; +1 food on the '
                'Brewery)',
        news='The work register of the %s1_civ_adjective tomb builders at %s2_city lists some remarkable reasons for '
             'staying home.',
        text='The scribe who keeps the register of the royal tomb builders of %s2_city has brought it to the palace. Beside '
             'every name, for every day, he notes why a man did not come to work. Absent: brewing beer. Absent: stung by a '
             'scorpion. Absent: his eye was bad. Absent: with his boss. Absent: brewing beer, again. The overseer wants the '
             'brewers punished. The brewers have sent him a jar.',
        art=('The register of absences',
             'An ancient Egyptian workmen\'s village of whitewashed stone huts at the foot of desert cliffs: a scribe reads a '
             'long list from a flat pottery shard to a frowning overseer in a white kilt. Around them the excuses are on '
             'show: one workman happily stirs a huge beer jar, another nurses a swollen hand beside a scuttling scorpion, a '
             'third wears a bandage over one eye. The tomb door in the cliff behind stands empty.',
             'Bright ochre desert light, natural relaxed poses, gently comic. ' + NO_TEXT),
        events=[
            ev('Dock the rations of every man who was brewing beer.', gold=40, rgold=20, anger=1),
            ev('Accept every excuse. A scorpion is a scorpion.', happyturns=6),
            ev("Brew for the whole crew, at the palace's expense.", gold=-60, bxy=[('BUILDING_BREWERY', FOOD, 1)]),
        ])

# ------------------------------------------------------------------ Classical
trigger('NAMELESS_ARSONIST', 'C', 12, buildings=['BUILDING_SHRINE', 'BUILDING_TEMPLE_OF_ARTEMIS'],
        techs=['TECH_CLASSICAL_LIFESTYLE'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        story='Ephesus, 356 BC: a man burned the Temple of Artemis to make his name immortal (the motive came out under '
              'torture, says Valerius Maximus); the city forbade anyone to speak his name (the historian Theopompus wrote '
              'it down anyway). Plutarch quotes the quip of Hegesias of Magnesia that the goddess was away that night, '
              'attending the birth of Alexander. The man is not named anywhere in the batch.',
        summary='forbid his name (culture) / rebuild it grander (gold; +1 happy) / welcome the goddess home (festival)',
        news='A man has set fire to a temple in the %s1_civ_adjective city of %s2_city so that his name would live forever. '
             'It will not be given here.',
        text='Last night a man set fire to the %s5_building of %s2_city. He has confessed that he did it so that his name '
             'would be remembered forever. The damage can be mended; what the council is arguing about is the name. Some are already saying that the goddess was away last night, attending a birth somewhere in the '
             'north.',
        art=('The man with no name',
             'A Greek marble temple at night with a thin column of smoke rising from its scorched roof, while a bucket chain '
             'of citizens douses the last embers. In the foreground an ordinary-looking man in a plain tunic stands between '
             'two bored guards, grinning and pointing proudly at himself, while a stern magistrate holds up one hand to stop '
             'him talking. Nobody is hurt.',
             'Deep night blue, orange ember glow, the smug man lit by a torch. ' + NO_TEXT),
        events=[
            ev('Forbid anyone to speak or write his name. That will show him.', culture=150),
            ev('Rebuild it grander than before.', gold=-150, happy=1),
            ev('Hold a festival to welcome the goddess home.', happyturns=10),
        ])

trigger('WALL_WRITERS', 'C', 12, buildings=['BUILDING_TAVERN'], techs=['TECH_ALPHABET'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        story='Pompeii, before AD 79: painted election notices say all the late drinkers (CIL IV 581) and all the '
              'sleepers (CIL IV 575) support Vatia for aedile; a graffito found in several places marvels that the wall has '
              'not collapsed under so much tedious scribbling (CIL IV 1904).',
        summary="back the late drinkers' candidate (+1 happy, -1 health) / leave the walls (culture) / whitewash and rent "
                "them out (gold; anger)",
        news='The walls of the %s1_civ_adjective city of %s2_city have vanished under election notices, love letters and '
             'insults.',
        text='Every wall in %s2_city has disappeared under writing: election notices, love letters, insults, the price of '
             'wine, and a great many men announcing that they were here. One notice declares that all the late drinkers of '
             'the city support Vatia for magistrate. Another says the sleepers support him too. A third, in a weary hand, '
             'wonders how the wall is still standing under so much tedious scribbling.',
        art=('The talking walls',
             'A sunny Roman street of plastered house fronts completely covered in red painted notices, scratched scribbles, '
             'little drawings of gladiators and hearts; a long crack runs down the most crowded wall. A tired man in a toga '
             'stands with a whitewash brush and bucket, unsure where to start, while two cheerful drinkers outside a tavern '
             'door raise their cups and point at one notice.',
             'Pompeian red and ochre, strong sunlight, humorous; all writing as abstract squiggles. ' + NO_TEXT),
        events=[
            ev('Back the candidate of the late drinkers.', happy=1, health=-1),
            ev('Leave the walls alone. They seem to be holding up.', culture=150),
            ev('Whitewash the walls and rent them to the candidates.', gold=120, rgold=60, anger=1),
        ])

trigger('EMPEROR_WINS_RACE', 'C', 12, buildings=['BUILDING_HIPPODROME', 'BUILDING_ATHLETIC_FIELDS', 'BUILDING_OLYMPIC_GAMES'],
        techs=['TECH_ATHLETICS'], obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        story='Olympia, AD 67 (Suetonius, Nero 24): Nero drove a ten-horse chariot, was thrown out, was put back in, gave up '
              'before the end and was crowned anyway; he rewarded the judges with Roman citizenship and money.',
        summary='accept the crown (culture; anger) / crown the real winner (festival) / reward the judges (gold; more culture)',
        news='The %s1_civ_adjective ruler has won the great chariot race at %s2_city without finishing it.',
        text="Our ruler entered the great chariot race at %s2_city in person, driving a team of ten horses. Partway round, "
             "the ruler was thrown from the chariot. Attendants lifted the ruler back in, and the ruler gave up before the finish. The "
             "judges have conferred and awarded the victor's crown to our ruler. The driver who actually finished first is "
             "standing by the track, holding his reins, waiting to see what happens next.",
        art=('The ten-horse race',
             'An ancient racetrack in a cloud of dust: a gilded chariot lies on its side with ten tangled horses, while a '
             'plump, dusty ruler in purple is solemnly crowned with an olive wreath by three judges in white robes. Behind '
             'them a lean charioteer who actually finished stands holding his reins with an incredulous face, and the crowd '
             'in the stands is half cheering, half holding its head.',
             'Bright sun, gold and dust, broad comedy. ' + NO_TEXT),
        events=[
            ev('Accept the crown. Nobody else was driving ten horses.', culture=150, anger=1),
            ev('Give the crown to the driver who finished first.', happyturns=10),
            ev('Thank the judges with citizenship and a generous purse.', gold=-150, culture=250),
        ])

trigger('SEASHELL_WAR', 'C', 12, buildings=['BUILDING_LIGHTHOUSE'], techs=['TECH_MILITARY_TRAINING'],
        obsolete=['TECH_MEDIEVAL_LIFESTYLE'],
        story='The Channel coast, AD 40 (Suetonius, Caligula 46; Cassius Dio 59.25): Caligula drew up his army against the '
              'Ocean, had the trumpets sound, ordered the soldiers to gather seashells as spoils for the Capitol, and built a '
              'tall lighthouse as a monument of the victory.',
        summary='a triumph for the shells (gold; culture) / raise the lighthouse higher (gold; +1 gold, +1 culture on the '
                'Lighthouse) / a shell each and home (festival)',
        news='The %s1_civ_adjective army has won a famous victory over the sea near %s2_city. The spoils are seashells.',
        text='Our ruler has marched the army down to the shore beside %s2_city, drawn it up in battle order facing the sea, '
             'and brought up the catapults. Then the trumpets sounded and the order was given: gather seashells. The '
             'soldiers have filled their helmets and the folds of their cloaks. These, the ruler declares, are the spoils of '
             'the conquered Ocean, and they are to go to the capital in triumph.',
        art=('The war on the sea',
             'A wide gray northern beach under a cloudy sky: a Roman-style army in shining armor stands in perfect battle '
             'lines facing the waves, with standards and catapults, trumpeters blowing; the soldiers in the front rank are '
             'bending down and solemnly filling their helmets with seashells. A ruler in a purple cloak points '
             'triumphantly at the sea. A tall stone lighthouse rises on a headland behind.',
             'Overcast silver light, steel and red, completely deadpan. ' + NO_TEXT),
        events=[
            ev('Carry the shells to the capital in a grand triumph.', gold=-120, culture=250),
            ev('Raise the lighthouse higher, as a monument to the victory.', gold=-150,
               bxc=[('BUILDING_LIGHTHOUSE', GOLD, 1), ('BUILDING_LIGHTHOUSE', CULTURE, 1)]),
            ev('Let every soldier keep one shell, and send them home.', happyturns=8),
        ])

# ------------------------------------------------------------------ Medieval
trigger('PRESTER_JOHN', 'M', 12, buildings=['BUILDING_PALACE'], techs=['TECH_MEDIEVAL_LIFESTYLE'], obsolete=['TECH_NAVIGATION'],
        story='About 1165: a forged letter from "Prester John", priest-king of the three Indias, described the fountain of '
              'youth, a river of gems and fire-proof cloth; Pope Alexander III wrote back in 1177, and explorers looked for '
              'his kingdom for three centuries.',
        summary='send explorers (gold; 1 free Explorer) / copy the letter (culture) / write back warmly (festival)',
        news='A letter from a priest-king called John, who rules a land of marvels somewhere in the east, has reached the '
             '%s1_civ_adjective court at %s2_city.',
        text='A letter has reached our court at %s2_city from a priest-king called John, who rules, he writes, the three '
             'Indias. Kings by the dozen pay him tribute. His lands hold the fountain of youth, a river that runs with '
             'precious stones, and creatures that live in fire and spin a cloth that is washed in flames. He offers us his '
             'friendship. Nobody at court has the least idea where he lives.',
        art=('The letter of the priest-king',
             'A medieval royal court with tapestries: courtiers crowd round an enormously long parchment letter unrolled '
             'across the floor, its margins painted with marvels - a fountain, a river glittering with jewels, a little '
             'lizard sitting happily in flames, a palace of crystal. In the foreground a puzzled scholar turns a big world '
             'map this way and that, unable to find the kingdom anywhere on it.',
             'Rich reds and blues with gold-leaf accents, like an illuminated manuscript come to life. ' + NO_TEXT),
        events=[
            ev('Send our best explorers east to find his kingdom.', gold=-150, prereq='TECH_ROAD_BUILDING',
               unit=('UNIT_EXPLORER', 1)),
            ev('Have the letter copied for every library in the land.', culture=250),
            ev('Write back warmly, and ask for a jar of that fountain water.', happyturns=8),
        ])

# ------------------------------------------------------------------ Renaissance
trigger('DANCING_PLAGUE', 'R', 25, buildings=['BUILDING_GUILD_HALL'], minpop=6, techs=['TECH_RENAISSANCE_LIFESTYLE'],
        obsolete=['TECH_INDUSTRIAL_LIFESTYLE'],
        story='Strasbourg, 1518: a woman began dancing in the street in July and hundreds joined her; physicians blamed hot '
              'blood and prescribed more dancing, so the council opened guildhalls, built a stage and hired musicians, then '
              'banned public music and took the dancers to a healing shrine in the hills, where they were given red shoes.',
        summary='musicians and a stage (gold; culture, 1 turn disorder; 50 percent: 1 more turn and anger) / ban music '
                '(no effect: historically the ban helped) / the healing shrine (gold; +1 health)',
        news='Hundreds of people in the %s1_civ_adjective city of %s2_city have been dancing in the streets for weeks, and '
             'cannot stop.',
        text='One summer morning a woman stepped into a street of %s2_city and began to dance. She did not stop. Within a '
             'week dozens had joined her; now hundreds are dancing in the squares day and night, and none of them can say '
             'why. The physicians blame overheated blood and prescribe more dancing to work it off. The council has offered '
             'to clear the guildhalls, build a stage and hire musicians.',
        art=('The dancing summer',
             'A Renaissance town square of tall half-timbered houses on a hot summer day: dozens of townsfolk of every age '
             'dance wildly and wearily across the cobbles, some barefoot, one asleep on his feet. On a hastily built wooden '
             'stage, hired pipers and drummers play with grim determination. From a balcony, two physicians in black robes '
             'and a councillor watch and nod approvingly, as if this were the cure.',
             'Warm summer light, lively but slightly uncanny, nobody hurt. ' + NO_TEXT),
        events=[
            ev('Clear the guildhalls, build the stage and hire the pipers.', gold=-200, culture=600, revolt=1,
               add=[(4, 50)]),
            ev('Ban music and dancing in public until it passes.'),
            ev('Take the dancers to the healing shrine in the hills, in red shoes.', gold=-250, health=1),
            ev('The music makes it worse.', followup=True, revolt=1, anger=1,
               local='The pipers only made it worse. More of %s2_city has joined the dance, and the council has quietly '
                     'sent the musicians home.'),
        ])

trigger('KETTLE_WAR', 'R', 25, buildings=['BUILDING_COMMERCIAL_PORT'], techs=['TECH_NAVAL_CANNON'],
        obsolete=['TECH_INDUSTRIAL_LIFESTYLE'], pickplayer=True, borders=1,
        story='The Scheldt, 8 October 1784: an Austrian merchant ship sent down the river to break the Dutch closure '
              'surrendered after a Dutch warship fired one shot, which hit the soup kettle; in the peace of 1785 the Dutch '
              'paid Austria a large sum and the river stayed closed.',
        summary='return the ship and a new kettle (relations +1) / pay them to stop asking (gold to them; relations +1; +2 '
                'gold on the Commercial Port) / hang the kettle up (culture; relations -1)',
        news='After a single shot hit its soup kettle, a merchant ship of the %s4_civ_adjective people has surrendered to the '
             '%s1_civ_adjective guardship at %s2_city.',
        text='A merchant ship of the %s1_civ_adjective people, sent to prove that the river below %s2_city is open to their '
             'trade, sailed down it this morning with every flag flying. Our guardship fired one shot. It hit the soup '
             'kettle. The ship surrendered at once. In the %s1_civ_adjective capital there is talk of war; on our quays '
             'there is mostly talk of soup. Their envoy awaits our terms.',
        art=('The soup kettle',
             'A gray-green river estuary in the eighteenth century: a small three-masted merchant ship is lowering its flag '
             'in surrender, while on its deck a big brass soup kettle has been knocked flying, soup splashing everywhere, and '
             'the ship\'s cook stands frozen holding his ladle. In the background a stout warship floats in a single small '
             'puff of cannon smoke.',
             'Wet gray sky, the brass kettle as the bright center of the picture, deadpan comedy, no flags with real '
             'national emblems. ' + NO_TEXT),
        events=[
            ev('Send the ship home with its crew and a brand-new kettle.', attitude=1,
               other='Our merchant ship has come home from %s2_city with its crew, its cargo and a brand-new soup kettle, '
                     'courtesy of the %s1_civ_adjective navy.'),
            ev('Pay them handsomely to stop asking, and keep the river closed.', gold=-500, to_player=True, attitude=1,
               bxc=[('BUILDING_COMMERCIAL_PORT', GOLD, 2)],
               other='The %s1_civ_adjective government has paid us a handsome sum over the ship stopped at %s2_city, on '
                     'condition that we stop trying to sail past it.'),
            ev('Hang the kettle in the harbor office as a trophy.', culture=400, attitude=-1,
               other='The %s1_civ_adjective harbor office at %s2_city has hung the soup kettle from our merchant ship on '
                     'its wall, as a trophy.'),
        ])

# ------------------------------------------------------------------ Industrial
trigger('MOON_HOAX', 'I', 25, buildings=['BUILDING_PRESS_AGENCY'], techs=['TECH_JOURNALISM'], obsolete=['TECH_ATOMIC_LIFESTYLE'],
        story='New York, August 1835: The Sun printed six articles crediting a famous astronomer at the Cape with seeing '
              'bison, blue one-horned goats, upright fire-using beavers and winged bat-people on the Moon; sales soared and '
              'the astronomer had not been asked.',
        summary='six more installments (gold; 35 percent: anger) / ask the astronomer (research percent, free) / buy the '
                'newspaper (gold; +3 gold on the Press Agency)',
        news='A newspaper of the %s1_civ_adjective city of %s2_city reports that winged people like bats have been seen on '
             'the Moon.',
        text='All week a newspaper of %s2_city has been printing the discoveries of a famous astronomer working abroad with a '
             'telescope of unheard-of size. On the Moon, it reports, he has seen herds of bison, blue goats with a single '
             'horn, beavers that walk upright and use fire, and winged people like great bats, who build temples. Sales '
             'have never been better. Nobody has thought to ask the astronomer.',
        art=('Life on the Moon',
             'A busy nineteenth-century street outside a newspaper office: newsboys in caps wave fresh papers at a crowd in '
             'top hats and bonnets who stare, amazed, at a huge painted poster in the window. The poster shows an imaginary '
             'Moon landscape with winged bat-people, a blue one-horned goat and beavers walking upright beside a little '
             'campfire.',
             'Gaslight glow and old-engraving style, sepia with touches of blue. ' + NO_TEXT),
        events=[
            ev('Order six more installments. The bat-people are selling well.', gold=500, rgold=400, add=[(4, 35)]),
            ev('Write to the astronomer and ask him.', techpct=8),
            ev('Buy the newspaper.', gold=-700, bxc=[('BUILDING_PRESS_AGENCY', GOLD, 3)]),
            ev('A rival paper exposes the hoax.', followup=True, anger=1,
               local='A rival newspaper of %s2_city has shown the Moon reports to be invented from start to finish. The '
                     'readers are indignant, and are now buying both papers.'),
        ])

trigger('PIG_WAR', 'I', 25, techs=['TECH_INDUSTRIAL_LIFESTYLE'], obsolete=['TECH_ATOMIC_LIFESTYLE'], pickplayer=True, borders=1,
        story='San Juan Island, 1859: an American farmer shot a British company pig rooting in his potatoes and offered a '
              'fair price; ten times as much was demanded; soldiers and warships gathered with orders not to fire first; '
              'the two sides then kept small camps side by side for twelve years, on friendly terms. The only casualty was '
              'the pig.',
        summary='pay ten times over (gold to them; relations +1) / hold the line (festival) / one camp each '
                'and dinners (gold; culture; relations +1)',
        news='%s1_civ_adjective and %s4_civ_adjective soldiers are facing each other across a potato patch near %s2_city, '
             'over a pig.',
        text="A pig from across the %s1_civ_adjective border has been rooting in a farmer's potato patch near %s2_city. It was "
             "not the first time, and this time the farmer shot it. He offered its owner a fair price; the owner demanded ten "
             "times as much. Now soldiers have arrived on both sides, %s1_civ_adjective warships are anchored offshore, and "
             "both commanders have strict orders not to fire first.",
        art=('The potato patch',
             'A green island meadow by the sea in the nineteenth century: a small fenced potato patch, a stubborn farmer '
             'leaning on an old rifle, and on either side a little line of soldiers in different uniforms, one side in '
             'blue and one in red, standing stiffly and glaring at each other. A warship is anchored offshore. In the '
             'middle of it all a fat, cheerful, very much alive pig trots toward the potatoes.',
             'Fresh daylight, comic standoff, no real national flags or emblems. ' + NO_TEXT),
        events=[
            ev('Pay for the pig. Ten times over, if we must.', gold=-400, to_player=True, attitude=1,
               other='The %s1_civ_adjective government has paid for the pig our farmer lost near %s2_city: ten times its '
                     'price, as he asked.'),
            ev('Hold the line. Nobody fires, and nobody pays.', happyturns=8,
               other='The %s1_civ_adjective government will not pay a single coin for the pig our farmer lost near '
                     '%s2_city, and its soldiers are staying put.'),
            ev('Keep one small camp each, and dine together on feast days.', gold=-250, culture=800, attitude=1,
               other='The %s1_civ_adjective commander near %s2_city proposes that our soldiers and his keep one small camp '
                     'each, and dine together on feast days.'),
        ])

trigger('ONE_MORE_SOLDIER', 'I', 25, buildings=['BUILDING_GARRISON'], techs=['TECH_INDUSTRIAL_LIFESTYLE'],
        obsolete=['TECH_ATOMIC_LIFESTYLE'],
        story='Liechtenstein, 1866: its army of eighty men marched off to guard a mountain pass in the Austro-Prussian War '
              'and never met the enemy; that it came home eighty-one strong is a popular legend, told in the popup as an '
              'in-world story. The army was abolished in 1868.',
        summary='a house for the legendary 81st man (+1 population) / enlist him (needs Rifling; 1 free Rifleman) / disband '
                'the army (gold)',
        news='The little %s1_civ_adjective company sent to guard a mountain pass has marched home to %s2_city with one more '
             'man than it left with.',
        text='Our small company of eighty men marched out of %s2_city to guard a mountain pass for an ally at war. They never '
             'saw the enemy, they ate well, and they have just marched home to cheering crowds and a band. The quartermaster '
             'has counted them three times. There are eighty-one. Nobody is entirely sure who the new one is, but he seems '
             'very pleased to be here.',
        art=('Eighty-one',
             'A small Alpine town square hung with bunting, snowy peaks behind: a little company of nineteenth-century '
             'soldiers in gray marches home behind a brass band, townsfolk cheering. A puzzled quartermaster with a '
             'clipboard counts them on his fingers, and at the very end of the column one extra soldier in a slightly '
             'different uniform waves happily to the crowd.',
             'Crisp mountain light, cheerful and warm. ' + NO_TEXT),
        events=[
            ev('Give the newcomer a house and a job.', pop=1),
            ev('Enlist him. He has clearly got the hang of it.', prereq='TECH_RIFLING', unit=('UNIT_RIFLEMAN', 1)),
            ev('Disband the army. It has never needed to fight anyway.', gold=500, rgold=300),
        ])

# ------------------------------------------------------------------ Atomic
trigger('SPAGHETTI_HARVEST', 'T', 25, buildings=['BUILDING_TV_STUDIO'], techs=['TECH_TELEVISION'],
        obsolete=['TECH_INFORMATION_LIFESTYLE'],
        story='1 April 1957: a serious current-affairs program showed a Swiss family harvesting spaghetti from trees after '
              'a mild winter and the virtual disappearance of the spaghetti weevil; viewers who asked how to grow it were '
              'told to put a sprig in a tin of tomato sauce and hope for the best.',
        summary='a sprig in tomato sauce (festival) / a hoax every first of April (+3 culture on the TV Studio; anger) / sell '
                'saplings (gold; 60 percent: anger)',
        news='The most serious news program in the %s1_civ_adjective city of %s2_city has reported a bumper spaghetti harvest.',
        text='Last night the most respected news program of %s2_city ran a report on the spaghetti harvest. After a mild '
             'winter and the virtual disappearance of the spaghetti weevil, it said, the crop is excellent this year; viewers '
             'watched families picking long strands from the trees and laying them out to dry in the sun. The studio '
             'telephones have not stopped ringing. Many callers want to know how to grow a spaghetti tree of their own.',
        art=('The spaghetti harvest',
             'A sunny Alpine orchard in the 1950s: a family in aprons and headscarves carefully picks long strands of '
             'spaghetti hanging from the branches of small trees and drapes them over wooden racks to dry. In a corner of '
             'the picture, a 1950s television set in a cozy living room shows the same scene to an amazed couple on a sofa, '
             'one of them already dialing the telephone.',
             'Soft 1950s colors, gentle and completely deadpan. ' + NO_TEXT),
        events=[
            ev('Tell them to plant a sprig in a tin of tomato sauce and hope.', happyturns=10),
            ev('Make it a tradition: one report like this every first of April.',
               bxc=[('BUILDING_TV_STUDIO', CULTURE, 3)], anger=1),
            ev('Sell spaghetti saplings to every caller, at a modest price.', gold=1200, rgold=800, add=[(4, 60)]),
            ev('The saplings do not grow.', followup=True, anger=2,
               local='The spaghetti saplings sold in %s2_city have failed to sprout, even in tomato sauce. The buyers would '
                     'like a word.'),
        ])

# ------------------------------------------------------------------ Information
trigger('CROP_CIRCLES', 'N', 25, plot=dict(improvements=['IMPROVEMENT_FARM']), techs=['TECH_INFORMATION_LIFESTYLE'],
        obsolete=['TECH_NANOTECH_LIFESTYLE'],
        story='Southern England, 1976-1991: two men made crop circles at night with a plank, a rope and a cap with a wire '
              'sight, and confessed to a newspaper in 1991, in their sixties; an expert shown one they made for the paper '
              'declared it genuine.',
        summary='parking and postcards (+2 commerce, -1 food on the plot) / the scientists (research percent) / take the two '
                'men up on it (culture)',
        news='A perfect circle has appeared overnight in a wheat field near the %s1_civ_adjective city of %s2_city.',
        text='Overnight a perfect circle has appeared in a wheat field outside %s2_city, the stalks flattened in a neat '
             'spiral. Visitors are arriving by the busload. Some blame whirlwinds; some blame something stranger. This '
             'morning two men in their sixties told a newspaper that they have been making them for years with a plank, a '
             'length of rope and a cap with a wire sight, and offered to make another tonight for the experts to judge.',
        art=('The circle in the wheat',
             'A golden wheat field at dawn seen from a low hill: an enormous, perfect pattern of circles pressed into the '
             'crop. At the edge, a crowd of tourists with cameras and a serious scientist with a measuring instrument. In the '
             'foreground two elderly men in flat caps stroll away very innocently, one carrying a long wooden plank over his '
             'shoulder and the other a coil of rope.',
             'Golden morning light, long crisp shadows, quietly funny. ' + NO_TEXT),
        events=[
            ev('Charge for parking, and sell postcards of the circle.', plot=[(FOOD, -1), (COMM, 2)]),
            ev('Hand the field to the scientists for a proper study.', techpct=6),
            ev('Take the two men up on it, and invite the experts in the morning.', culture=2000),
        ])


# ====================================================================================== EMITTERS
def ttype(t):
    return 'EVENTTRIGGER_HZ_QH_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_QH_%s_%d' % (t['name'], i)


def art_id(t):
    return 'hz_qh_' + t['name'].lower()


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_QH_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_QH_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_QH_%s_%d' % (t['name'], i)


def k_local(t, i):
    return 'TXT_KEY_NEWS_EVENT_HZ_QH_%s_%d' % (t['name'], i)


def k_other(t, i):
    return 'TXT_KEY_EVENTOTHER_HZ_QH_%s_%d' % (t['name'], i)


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
    if t['pickplayer']:
        a('\t\t\t<bPickPlayer>1</bPickPlayer>')
    if t['borders']:
        a('\t\t\t<iOtherPlayerShareBorders>%d</iOtherPlayerShareBorders>' % t['borders'])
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
    if e.get('other'):
        a('\t\t\t<OtherPlayerPopup>%s</OtherPlayerPopup>' % k_other(t, i))
    a('\t\t\t<bPickCity>1</bPickCity>')
    if e.get('gold'):
        a('\t\t\t<iGold>%d</iGold>' % e['gold'])
    if e.get('to_player'):
        a('\t\t\t<bGoldToPlayer>1</bGoldToPlayer>')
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
    if e.get('attitude'):
        a('\t\t\t<iOurAttitudeModifier>%d</iOurAttitudeModifier>' % e['attitude'])
        a('\t\t\t<iAttitudeModifier>%d</iAttitudeModifier>' % e['attitude'])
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
        out.append((k_news(t), t['news'], 'news', t))
        out.append((k_text(t), t['text'], 'body', t))
        for i, e in all_events(t):
            out.append((k_desc(t, i), e['desc'], 'button', t))
            if e.get('local'):
                out.append((k_local(t, i), e['local'], 'local', t))
            if e.get('other'):
                out.append((k_other(t, i), e['other'], 'other', t))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/QH/_work/gen_qh.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch QH (round 4 Curiosities): random event triggers of hoaxes, manias and bloodless wars, one true incident each, Ancient to Information era. Pure XML, no Python hooks. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch QH (round 4 Curiosities): the choices (and chance follow-ups) of the hoax, mania and bloodless-war event triggers. Pure XML, no Python hooks. %s -->' % gen,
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
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QH_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_QH_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_QH_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_requests_QH.tsv'), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')


def allowed(kind, t):
    """Placeholders the DLL fills for each kind of text (CvPlayer::initTriggeredData / applyEvent)."""
    if kind == 'body':      # %s1 = OTHER civ adjective, %s2 = city, %s5 = required building found in the city
        s = {'%s2_city'}
        if t['pickplayer']:
            s.add('%s1_civ_adjective')
        if t['buildings']:
            s.add('%s5_building')
        return s
    if kind == 'news':      # %s1 = our civ adjective, %s2 = city, %s4 = other civ adjective
        return {'%s1_civ_adjective', '%s2_city', '%s4_civ_adjective'} if t['pickplayer'] else {'%s1_civ_adjective', '%s2_city'}
    if kind in ('local', 'other'):      # %s1 = our (event owner's) civ adjective, %s2 = our city
        return {'%s1_civ_adjective', '%s2_city'}
    return set()


def words(s):
    return len(s.split())


def has_cost(e, t):
    """True if a choice costs anything: gold, anger, disorder, happiness, health, relations, population or yields - or
    if any of its chance follow-ups does (a risk counts as a cost)."""
    cost = (e.get('gold') or 0) + min(0, e.get('rgold') or 0)
    if (cost < 0 or e.get('anger') or e.get('revolt') or (e.get('happy') or 0) < 0 or (e.get('health') or 0) < 0
            or (e.get('attitude') or 0) < 0 or (e.get('pop') or 0) < 0
            or any(n < 0 for _, _, n in (e.get('bxc') or []) + (e.get('bxy') or []))
            or any(n < 0 for _, n in (e.get('plot') or []))):
        return True
    return any(has_cost(t['events'][j - 1], t) for j, _ in (e.get('add') or []))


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
        for ch in '<>&"[]!':
            if ch in eng:
                problems.append('%s: forbidden character %r' % (k, ch))
        ph = set(PLACEHOLDER.findall(eng))
        if ph - allowed(kind, t):
            problems.append('%s (%s): placeholder(s) not allowed here: %s' % (k, kind, sorted(ph - allowed(kind, t))))
        if '%' in PLACEHOLDER.sub('', eng):
            problems.append('%s: bare percent sign' % k)
        if re.search(r"%s\d+_[a-z_]+'", eng):
            problems.append('%s: apostrophe directly after a placeholder' % k)
        if re.search(r'\b[Aa]n? %s\d', eng):
            problems.append('%s: indefinite article before a placeholder (a/an cannot agree)' % k)
        if '  ' in eng or eng != eng.strip():
            problems.append('%s: stray whitespace' % k)
        n = words(eng)
        if kind == 'body' and not (40 <= n <= 90):
            problems.append('%s: popup body has %d words (want 40-90)' % (k, n))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind in ('body', 'local', 'other', 'news') and '%s2_city' not in eng:
            problems.append('%s: %s text does not name the city' % (k, kind))
        if kind == 'news' and '%s1_civ_adjective' not in eng:
            problems.append('%s: world news does not name our civilization' % k)
        if kind == 'news' and t['pickplayer'] and '%s4_civ_adjective' not in eng:
            problems.append('%s: pick-player world news does not name the other civilization' % k)
        if kind == 'body' and t['pickplayer'] and '%s1_civ_adjective' not in eng:
            problems.append('%s: pick-player popup does not name the other civilization' % k)
    names = set()
    per_era = collections.Counter()
    for t in TRIGGERS:
        nm = t['name']
        band = BANDS[t['era']]
        per_era[t['era']] += 1
        if nm in names:
            problems.append('duplicate trigger %s' % nm)
        names.add(nm)
        if not (band['weight'][0] <= t['weight'] <= band['weight'][1]):
            problems.append('%s: weight %d outside the %s band %s' % (nm, t['weight'], t['era'], band['weight']))
        if not t['obsolete'] or not t['techs']:
            problems.append('%s: needs AndPreReqs and ObsoleteTechs (era window)' % nm)
        if not t['buildings'] and not t['plot'] and not t['pickplayer']:
            problems.append('%s: no building, plot or other-civ condition (fires in any city)' % nm)
        if len(set(t['buildings'])) != len(t['buildings']):
            problems.append('%s: duplicate required building' % nm)
        if '%s5_building' in t['text'] and not t['buildings']:
            problems.append('%s: %%s5_building without BuildingsRequired' % nm)
        title, subject, notes = t['art']
        if words(subject) < 30 or 'no letters' not in (subject + ' ' + notes).lower():
            problems.append('%s: picture brief too short or does not forbid lettering' % nm)
        for x in (title, subject, notes, t['story'], t['summary']):
            if '\t' in x or '\n' in x:
                problems.append('%s: tab or newline in the art brief or notes' % nm)
        if not t['story']:
            problems.append('%s: no true-story line for the notes' % nm)
        ch = choices(t)
        if len(ch) != 3:
            problems.append('%s: %d choices (want 3)' % (nm, len(ch)))
        free = False
        costless = False
        kinds = []
        for i, e in ch:
            cost = (e.get('gold') or 0) + min(0, e.get('rgold') or 0)
            if cost >= 0 and not e.get('prereq') and not e.get('techpct') and not e.get('culture') and (e.get('pop') or 0) >= 0:
                free = True
            # round-4 rule (independent review finding 4, catalogue cross-check): one choice must cost nothing at all - no
            # gold cost, no downside, and no chance follow-up with a downside (a risk counts as a cost)
            if not has_cost(e, t):
                costless = True
            sig = tuple(sorted(k for k in e if k not in ('desc', 'other', 'to_player', 'aivalue', 'rgold')))
            kinds.append(sig)
        if not free:
            problems.append('%s: no choice free of gold cost, tech, research percent, culture and population loss' % nm)
        if not costless:
            problems.append('%s: no choice that costs nothing (gold, anger, disorder, happiness, health, relations, '
                            'population, yields, or a follow-up risk of any of these)' % nm)
        if len(set(kinds)) != len(kinds):
            problems.append('%s: two choices with exactly the same kinds of effect' % nm)
        idx = dict(all_events(t))
        for i, e in all_events(t):
            tag = '%s_%d' % (nm, i)
            g, rg = e.get('gold') or 0, e.get('rgold') or 0
            if rg and not g:
                problems.append('%s: iRandomGold without iGold does nothing' % tag)
            if g and rg and (g > 0) != (rg > 0):
                problems.append('%s: iGold and iRandomGold have different signs' % tag)
            if abs(g) + abs(rg) > band['gold']:
                problems.append('%s: gold %d/%d above the %s envelope %d' % (tag, g, rg, t['era'], band['gold']))
            if e.get('culture') and not (band['culture'][0] <= e['culture'] <= band['culture'][1]):
                problems.append('%s: culture %d outside the %s band %s' % (tag, e['culture'], t['era'], band['culture']))
            if e.get('techpct') and not (5 <= e['techpct'] <= 10):
                problems.append('%s: iTechPercent %d (keep 5-10)' % (tag, e['techpct']))
            if e.get('techpct') and t['pickplayer']:
                problems.append('%s: iTechPercent on a pick-player trigger (the other civ must know the tech)' % tag)
            if e.get('anger') and not (1 <= e['anger'] <= 2):
                problems.append('%s: anger %d (keep 1-2)' % (tag, e['anger']))
            if e.get('revolt') and not (1 <= e['revolt'] <= 2):
                problems.append('%s: disorder %d (keep 1-2)' % (tag, e['revolt']))
            if e.get('happyturns') and not (5 <= e['happyturns'] <= 15):
                problems.append('%s: festival %d turns (keep 5-15)' % (tag, e['happyturns']))
            for k in ('happy', 'health'):
                if e.get(k) and abs(e[k]) != 1:
                    problems.append('%s: %s %d (keep +-1)' % (tag, k, e[k]))
            if e.get('pop') and e['pop'] != 1:
                problems.append('%s: population change %d' % (tag, e['pop']))
            if e.get('unit') and (e['unit'][1] != 1 or not e.get('prereq')):
                problems.append('%s: free unit must be a single unit behind its own PrereqTech' % tag)
            for s, n in e.get('spec') or []:
                if n != 1:
                    problems.append('%s: free specialists %d' % (tag, n))
            for b, _, n in (e.get('bxc') or []) + (e.get('bxy') or []):
                if t['buildings'] != [b]:
                    problems.append('%s: building bonus on %s but the trigger does not require exactly that building' % (tag, b))
                if not (1 <= abs(n) <= band['bonus']):
                    problems.append('%s: building bonus %d outside 1..%d' % (tag, n, band['bonus']))
            if e.get('plot') and not t['plot']:
                problems.append('%s: PlotExtraYields on a trigger without a plot requirement (would hit the city tile)' % tag)
            if (e.get('attitude') or e.get('other') or e.get('to_player')) and not t['pickplayer']:
                problems.append('%s: relations effect, other-player popup or gold to player without bPickPlayer' % tag)
            if e.get('attitude') and abs(e['attitude']) > 2:
                problems.append('%s: attitude %d' % (tag, e['attitude']))
            if e.get('to_player') and g >= 0:
                problems.append('%s: bGoldToPlayer must pay the other civ (negative iGold)' % tag)
            for j, chance in e.get('add') or []:
                if j not in idx or not idx[j].get('followup'):
                    problems.append('%s: follow-up %d missing' % (tag, j))
                if not (0 < chance < 100):
                    problems.append('%s: follow-up chance %d' % (tag, chance))
            if e.get('followup'):
                if not e.get('local'):
                    problems.append('%s: follow-up without LocalInfoText' % tag)
                if g < 0 or e.get('prereq') or e.get('techpct') or e.get('culture') or (e.get('pop') or 0) < 0 \
                        or e.get('attitude') or e.get('unit') or e.get('other'):
                    problems.append('%s: follow-up could be unavailable when rolled, or reaches the other civ' % tag)
                if e.get('add'):
                    problems.append('%s: follow-up with its own follow-ups (keep chains one level deep)' % tag)
                if not any(j == i for _, x in ch for j, _ in (x.get('add') or [])):
                    problems.append('%s: follow-up not reached by any choice' % tag)
            elif e.get('local'):
                problems.append('%s: LocalInfoText on a button choice' % tag)
            if (e.get('pop') or 0) < 0:
                problems.append('%s: population loss (not used in this batch)' % tag)
    eras_used = set(per_era)
    if len(TRIGGERS) != 16:
        problems.append('%d triggers (want 16)' % len(TRIGGERS))
    if per_era['A'] + per_era['C'] < 8:
        problems.append('fewer than 8 triggers in the Ancient and Classical eras')
    if len(eras_used) < 6:
        problems.append('batch spread over only %d eras' % len(eras_used))
    return problems


SHOWN = {'BUILDING_SCHOOL_OF_SCRIBES': 'School of Scribes', 'BUILDING_TEMPLE_OF_ARTEMIS': 'Temple of Artemis (wonder)',
         'BUILDING_OLYMPIC_GAMES': 'Olympic Games (wonder)', 'BUILDING_TV_STUDIO': 'TV Studio'}


def bname(b):
    return SHOWN.get(b, b[9:].replace('_', ' ').title()).replace(' (wonder)', '')


def describe(e, t):
    """Exact effects of one event, for the notes table."""
    out = []
    g, rg = e.get('gold') or 0, e.get('rgold') or 0
    if g:
        amt = ('%+d' % g) if not rg else ('%+d..%d' % (g, g + rg))
        out.append('%s gold%s' % (amt, ' to them' if e.get('to_player') else ''))
    if e.get('culture'):
        out.append('+%d culture' % e['culture'])
    if e.get('techpct'):
        out.append('+%d percent of the current research' % e['techpct'])
    if e.get('unit'):
        out.append('%d free %s (needs %s)' % (e['unit'][1], e['unit'][0][5:].replace('_', ' ').title(),
                                              e['prereq'][5:].replace('_', ' ').title()))
    for b, y, n in e.get('bxy') or []:
        out.append('%+d %s on the %s' % (n, y[6:].lower(), bname(b)))
    for b, c, n in e.get('bxc') or []:
        out.append('%+d %s on the %s' % (n, c[9:].lower(), bname(b)))
    if e.get('happy'):
        out.append('%+d happy' % e['happy'])
    if e.get('health'):
        out.append('%+d health' % e['health'])
    if e.get('anger'):
        out.append('anger %d' % e['anger'])
    if e.get('happyturns'):
        out.append('festival %d turns' % e['happyturns'])
    if e.get('revolt'):
        out.append('disorder %d turn%s' % (e['revolt'], 's' if e['revolt'] > 1 else ''))
    for s, n in e.get('spec') or []:
        out.append('%d free %s' % (n, s[11:].title()))
    if e.get('plot'):
        out.append(', '.join('%+d %s' % (n, y[6:].lower()) for y, n in e['plot']) + ' on the plot')
    if e.get('attitude'):
        out.append('relations %+d both ways' % e['attitude'])
    if e.get('pop'):
        out.append('%+d population' % e['pop'])
    for j, chance in e.get('add') or []:
        out.append('%d percent: %s' % (chance, describe(t['events'][j - 1], t)))
    return ', '.join(out) or 'nothing'


def xpos():
    try:
        import json
        R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
        return dict((k, v['x']) for k, v in R['techs'].items())
    except Exception:
        return {}


def table():
    X = xpos()
    rows = ['| Trigger (EVENTTRIGGER_HZ_QH_...) | Era / technologies | Conditions | Choices and effects | How often |',
            '|---|---|---|---|---|']
    for t in TRIGGERS:
        era = ERA_TITLES[t['era']].split(' (')[0]
        techs = '%s; needs %s; obsolete with %s' % (era, ' + '.join(x[5:].replace('_', ' ').title() for x in t['techs']),
                                                    ' / '.join(x[5:].replace('_', ' ').title() for x in t['obsolete']))
        if X:
            techs += ' (x%d-%d)' % (max(X[x] for x in t['techs']), min(X[x] for x in t['obsolete']))
        cond = []
        if t['buildings']:
            cond.append(('city has ' if len(t['buildings']) == 1 else 'city has one of ') +
                        ', '.join(SHOWN.get(b, b[9:].replace('_', ' ').title()) for b in t['buildings']))
        if t['plot']:
            cond.append('a ' + ', '.join(x[12:].lower() for x in t['plot']['improvements']) + ' in the city radius')
        if t['minpop']:
            cond.append('size %d+' % t['minpop'])
        if t['pickplayer']:
            cond.append('a met civilization at peace' + (' sharing a border' if t['borders'] else ''))
        often = 'once per player (not recurring), iWeight %d' % t['weight']
        eff = '<br>'.join('%d. %s: %s' % (i, e['desc'].rstrip('.'), describe(e, t)) for i, e in choices(t))
        rows.append('| %s | %s | %s | %s | %s |' % (t['name'], techs, '; '.join(cond), eff, often))
    return '\n'.join(rows)


def stories():
    return '\n'.join('* **%s** - %s' % (t['name'], t['story']) for t in TRIGGERS)


if __name__ == '__main__':
    probs = check()
    build()
    ne = sum(len(t['events']) for t in TRIGGERS)
    nf = sum(1 for t in TRIGGERS for e in t['events'] if e.get('followup'))
    per = collections.Counter(t['era'] for t in TRIGGERS)
    print('triggers %d (%s); events %d (choices %d, follow-ups %d); text keys %d; art rows %d' % (
        len(TRIGGERS), ', '.join('%s %d' % (e, per[e]) for e in ERA_TITLES if per[e]), ne, ne - nf, nf, len(texts()),
        len(TRIGGERS)))
    bw = [words(t['text']) for t in TRIGGERS]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    if '--table' in sys.argv:
        print(table())
        print()
        print(stories())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
