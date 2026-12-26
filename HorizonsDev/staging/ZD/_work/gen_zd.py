# -*- coding: utf-8 -*-
"""gen_zd.py - single source of truth for Horizons batch ZD (round 8 "Crescendo": stories of the threads CA the Arena,
CB the Brush, CS the Stage, CT the Tale, CI the Inn).

15 true stories (random event triggers, three choices each), three per thread, each tied to ONE technology of the
thread (TECH_HZ_*, content/r8/TECH_PLAN_R8.tsv rows of round 8; while the plan has none, content/r8/TECH_DRAFT_R8.tsv,
whose Types, names and eras are final) and spread over three eras of the thread.  Writes, relative to the batch
folder (the parent of this _work folder):
    Modules/Horizons/Horizons_ZD_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_ZD_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_ZD_CIV4GameText.xml
    art_ZD.tsv, notes_ZD.md

Pattern: staging/ZA/_work/gen_za.py (round 7), with the round-8 rules of ROUND8_GUIDE.md section 11:
  * Type EVENTTRIGGER_HZ_ZD_E<nn>_<NAME>, choices EVENT_HZ_ZD_E<nn>_<NAME>_1..3, <nn> = era number of the technology
    (read from the plan / draft, never typed by hand);
  * iWeight -1, PythonCanDo hzCrescendoStoryTurn (batch DA's stateless pacer, PYTHON_SPEC_R8 section 4), not
    recurring, iPercentGamesActive 100;
  * AndPreReqs = exactly the one TECH_HZ_* technology; ObsoleteTechs = the gateway two eras later (none for the last
    two eras);
  * bPickCity 1 + iMinPopulation by era (the city is drawn at random among the player's cities that are large enough);
    stories of the sea also need a coast plot among the picked city's plots (iNumPlotsRequired 1 + TerrainsRequired
    TERRAIN_COAST, no bOwnPlot); no building of any kind is required;
  * every choice is a city event (bPickCity 1) on the picked city: gold, culture, permanent +1 happy / health,
    festival turns, one free specialist (live specialists only - the round's new Athlete / Envoy belong to the
    thread batches); one choice costs nothing; never iTechPercent, iFood, plot changes.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_zd.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R8 = os.path.join(HZ, 'content', 'r8')
PLAN = os.path.join(R8, 'TECH_PLAN_R8.tsv')
DRAFT = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
BATCH = 'ZD'
THREADS = ['CA', 'CB', 'CS', 'CT', 'CI']
THREAD_NAMES = {'CA': 'the Arena', 'CB': 'the Brush', 'CS': 'the Stage', 'CT': 'the Tale', 'CI': 'the Inn'}
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzCrescendoStoryTurn'
COAST = 'TERRAIN_COAST'
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
# The picked city: drawn among the player's cities with at least this many citizens (by era number) - as round 7.
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Envelope per era number (round-4 QA envelope as used by round 7's ZA).  A gold COST is at most half the era's gain.
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
CULTURE_MAX = {0: 120, 1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 4000, 9: 6000, 10: 6000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, CELEBRITY = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER',
    'SPECIALIST_CELEBRITY')


def read_techs():
    """Round-8 technologies: the coordinator's draft (Types, names, eras final) overlaid by the plan's rows of round 8
    (authoritative once the architect has written them).  Returns the rows and, per Type, where the row came from."""
    rows, src = {}, {}
    with open(DRAFT, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if (r.get('type') or '').strip():
                rows[r['type'].strip()] = r
                src[r['type'].strip()] = 'draft'
    if os.path.isfile(PLAN):
        with open(PLAN, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                if (r.get('round') or '').strip() == '8' and (r.get('type') or '').strip():
                    rows[r['type'].strip()] = r
                    src[r['type'].strip()] = 'plan'
    return rows, src


PLANROWS, PLANSRC = read_techs()
STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent +1, city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the
    city).  No effect at all = the free choice."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, events, art, coast=False):
    p = PLANROWS[tech]
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=ERAS.index(p['era'].strip().upper()), title=title,
                        people=people, source=source, news=news, text=text, events=events, art=art, coast=coast))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ CA the Arena
story('CA', 'TECH_HZ_BALL_GAMES', 'GAMES_AGAINST_HUNGER', 'Play today, eat tomorrow',
      'the Lydians, as Herodotus heard their story',
      'Herodotus, Histories 1.94 (Macaulay translation, Wikisource): in the reign of Atys son of Manes a famine came '
      'upon Lydia; the Lydians say they then invented dice, knucklebones, the ball and all other games except '
      'draughts; on one day they played all day so as not to feel the want of food, on the next they ate and did not '
      'play, and so for eighteen years; then the king divided the people and half sailed from Smyrna under his son '
      'Tyrsenos (the Etruscan origin story). Herodotus reports it as the Lydians\' own claim.',
      'The hungry people of the %s1_civ_adjective city of %s2_city play ball and dice every other day to forget the '
      'famine.',
      'The harvests of %s2_city have failed again, and the granaries are nearly empty. So the elders have made a '
      'strange law. On one day everybody plays, with balls, dice and knucklebones, from morning to night, so that '
      'nobody thinks of food; on the next day they eat, and the games are put away. Herodotus heard the Lydians claim '
      'that they lived like this through eighteen years of famine, and that this is how they invented the ball game '
      'and the dice.',
      [ev('Keep the law: play one day, eat the next.', happyturns=5),
       ev('Sell balls and dice to the neighbours for grain.', gold=80, rgold=40),
       ev('Teach the new games at every festival.', culture=150)],
      'An Iron Age town square in Anatolia under a dry pale sky: children and old men throwing a stitched leather '
      'ball, men squatting over knucklebones and dice, empty grain jars stacked against a mud-brick wall. Dusty ochre '
      'and olive, the one bright thing is the ball in the air.')

story('CA', 'TECH_HZ_HORSE_RACING', 'ECLIPSE_FIRST', 'The rest nowhere',
      'Dennis O\'Kelly and the racehorse Eclipse',
      'Wikipedia, Eclipse (horse): foaled 1 April 1764, named after the solar eclipse of that day; first race 3 May '
      '1769 at Epsom; Dennis O\'Kelly is said to have bet "Eclipse first, the rest nowhere" (some sources place it at '
      'the second heat of the debut): a horse beaten by about 240 yards was distanced and not placed; 18 starts, 18 '
      'wins; O\'Kelly bought him in two halves (1769, 1770); retired 1771 for lack of opponents; sired 344 winners; '
      'tail-male ancestor of most modern Thoroughbreds (an estimate of 95 percent is quoted); portrait by George Stubbs; '
      'skeleton at the Royal Veterinary College.',
      'A colt of the %s1_civ_adjective city of %s2_city left the whole field so far behind that no other horse was '
      'placed.',
      'A chestnut colt foaled on the day of a great eclipse has run his first race at %s2_city and won without being '
      'asked. Before the next heat a gambler bet that he could name the order of the finish: the colt first, the rest '
      'nowhere. He won, for every other horse came in so far behind that by the rules of the course it was not placed '
      'at all. Dennis O\'Kelly is said to have made this bet on Eclipse in England in 1769; Eclipse won all eighteen '
      'of his races, and most Thoroughbreds alive today descend from him.',
      [ev('Bet on him: the colt first, the rest nowhere.', gold=600, rgold=300),
       ev('Have the colt painted for the town hall.', culture=600),
       ev('Make race day a holiday for the whole town.', happyturns=5)],
      'An 18th-century English racecourse on open chalk downs: a chestnut racehorse with a white blaze and a jockey in '
      'bright silks far ahead, the rest of the field tiny in the distance; spectators on horseback and in carriages '
      'along the rail. Green turf, a big sky, the chestnut coat glowing.')

story('CA', 'TECH_HZ_ELECTRONIC_GAMES', 'TENNIS_ON_A_SCREEN', 'The longest queue at the open day',
      'visitors to the open day of Brookhaven National Laboratory',
      'Wikipedia, Tennis for Two; Brookhaven National Laboratory history pages: William Higinbotham, head of the '
      'instrumentation division, designed it in a few hours and built it with technician Robert V. Dvorak in about '
      'three weeks from a Donner Model 30 analog computer and a 5-inch oscilloscope; shown at the laboratory\'s annual '
      'visitors\' day on 18 October 1958; hundreds lined up ("the high schoolers liked it best"); shown again in 1959 '
      'with a larger screen and Moon and Jupiter gravity, then dismantled for its parts; Higinbotham thought it not '
      'worth patenting.',
      'Visitors to the open day of the %s1_civ_adjective laboratory at %s2_city are queueing to play tennis on a '
      'screen.',
      'Every autumn the physics laboratory of %s2_city opens its doors, and every year the visitors file past rows of '
      'dull instruments. This year the head of instruments has wired a calculating machine to a small round screen: '
      'a dot of light flies over a line that is the net, and two players with a knob and a button hit it back and '
      'forth. The queue reaches the door. At Brookhaven in October 1958 William Higinbotham built Tennis for Two in '
      'about three weeks; a year later it was taken apart for its parts.',
      [ev('Patent it, and sell the game to every family.', gold=1500, rgold=700),
       ev('Let the visitors play until closing time.', happyturns=5),
       ev('Let him build a bigger one for next year.', spec=(ENGINEER, 1))],
      'A 1950s laboratory open day: a crowd of teenagers and families around a small round oscilloscope screen on a '
      'bench, showing a glowing green tennis court seen from the side with a bright dot; two players gripping small '
      'metal boxes with a knob and a button; racks of valve electronics behind. Grey-green steel, white coats, the '
      'green glow.')

# ------------------------------------------------------------------ CB the Brush
story('CB', 'TECH_HZ_FRESCO_PAINTING', 'WALL_IN_A_CRATE', 'A painting with a wall attached',
      'the painters of Sparta and the aediles of Rome',
      'Vitruvius, De architectura 2.8.9 (Gwilt translation, LacusCurtius): pictures painted on brick walls at Sparta '
      'were cut out, packed in wooden cases and brought to the Comitium in Rome to grace the aedileship of Varro and '
      'Murena; Pliny, Natural History 35.173 tells the same (Kelsey Museum, Ornament and Empire, items on HN 35.173 and '
      'De arch. 2.8.9: figural painting on plaster and brick, cut from the wall and set in a wooden frame). The date '
      '(perhaps 59 BC) is a scholarly guess, so the popup gives none.',
      'An envoy wants to buy a painted wall of the %s1_civ_adjective city of %s2_city, plaster, bricks and all.',
      'The painted hall of %s2_city has a new admirer: an envoy of a rich and distant city who wants its pictures. '
      'But the colours were laid into the wet lime plaster and cannot be peeled away; the painting is the wall. So he '
      'offers to cut the wall out, bricks and all, pack it in a wooden case and carry it home. Vitruvius tells that '
      'paintings were cut out of brick walls at Sparta in just this way and shipped in wooden frames to Rome, to adorn '
      'the Comitium for the magistrates Varro and Murena.',
      [ev('Sell him the wall. Our painters will make another.', gold=80, rgold=40),
       ev('The wall stays where our grandfathers painted it.', culture=150),
       ev('Teach his painters to paint into wet plaster.', spec=(ARTIST, 1))],
      'Workmen in tunics lowering a large slab of brick wall bearing a bright painted figure scene into a wooden crate '
      'with ropes and a timber hoist; a Greek colonnade behind, a Roman envoy in a toga watching with his hands '
      'clasped. Red ochre, Egyptian blue, raw timber.')

story('CB', 'TECH_HZ_LITHOGRAPHY', 'LAUNDRY_LIST', 'The laundry list on the stone',
      'Alois Senefelder, actor and playwright of Munich',
      'Senefelder\'s own account, A Complete Course of Lithography (1819; German 1818), quoted in Household Words vol. '
      '5 (djo.org.uk): he was polishing a stone when his mother asked him to write a bill for the washerwoman, who '
      'was waiting for the linen; he had not the smallest slip of paper and not a drop of ink in the inkstand, so he '
      'wrote the list on the stone with his ink of wax, soap and lamp-black; then he thought of biting the stone with '
      'aquafortis, charged the lines with printing ink and took impressions: "Thus the new art was invented". '
      'Wikipedia, Alois Senefelder: actor and playwright in debt from printing his plays; Solnhofen limestone; music '
      'publishing with Franz Gleissner from 1796. Sources date the laundry list 1795-1798, so the popup says the '
      '1790s.',
      'A young playwright of the %s1_civ_adjective city of %s2_city has learnt to print from stone, thanks to a laundry '
      'list.',
      'A young actor of %s2_city, too poor to print his own plays, has been trying to etch writing into polished '
      'limestone. Yesterday his mother asked him to write down the washing for the laundress, who was waiting. There '
      'was no paper and no ink, so he wrote the list on the stone in his own ink of wax, soap and lampblack, and then '
      'thought of etching around the writing. Alois Senefelder told in his own book how he invented lithography this '
      'way in Munich in the 1790s.',
      [ev('Print sheet music from stone and sell it cheaply.', gold=600, rgold=300),
       ev('Print pictures and maps in colour for everyone.', culture=600),
       ev('Give the actor a workshop and apprentices.', gold=-300, spec=(ENGINEER, 1))],
      'A cramped Munich workshop of the 1790s: a young man at a bench writing a list on a polished grey slab of '
      'limestone with a quill and black greasy ink, his mother in the doorway with a basket of linen and a laundress '
      'waiting behind her; stacked stones and a small wooden press. Grey stone, white linen, candlelight.')

story('CB', 'TECH_HZ_GENERATIVE_ART', 'SIGNED_WITH_A_FORMULA', 'Signed with a formula',
      'bidders, painters and programmers at a New York auction',
      'Wikipedia, Edmond de Belamy: a GAN print on canvas (70 x 70 cm) from the series La Famille de Belamy by a Paris '
      'collective, trained on about 15,000 portraits of the 14th-19th centuries from WikiArt; signed in the lower right '
      'with the GAN loss function; Christie\'s New York, estimate 7,000-10,000 dollars, sold 25 October 2018 for '
      '432,500 dollars to an anonymous telephone bidder; the code came largely from an open-source program published by '
      'another young AI artist, which started the dispute over authorship. Living people are not named in the popup.',
      'A portrait painted by no one and signed with a formula has sold in the %s1_civ_adjective city of %s2_city for '
      'a fortune.',
      'The auction house of %s2_city has sold a blurred portrait of a gentleman in a dark coat. No hand painted it: a '
      'program that had studied fifteen thousand old portraits made it, and in the corner, where the name should be, '
      'stands the program\'s formula. It was expected to fetch seven to ten thousand; the bidding ended at over forty '
      'times that. '
      'In New York on 25 October 2018 the print Edmond de Belamy sold this way for 432,500 dollars, and artists asked '
      'whose work it was.',
      [ev('Buy the next one for the city gallery.', gold=-2000, culture=2000),
       ev('Sell prints of every face the machine imagines.', gold=3000, rgold=1500),
       ev('Give the programmer whose code it was a studio.', spec=(ARTIST, 1))],
      'An auction room: a gilt-framed, blurred portrait of a man in a dark coat and white collar, his face smeared like '
      'wet paint, a line of mathematical symbols written in ink in the lower right corner where a signature should be; '
      'an auctioneer with a raised gavel, telephone bidders at a long desk. Dark gold and grey, a cold screen glow.')

# ------------------------------------------------------------------ CS the Stage
story('CS', 'TECH_HZ_PUPPETRY', 'FOOLS_ARE_MY_LIVING', 'The showman who lives on fools',
      'a Syracusan showman at a banquet in Athens',
      'Xenophon, Symposium (Dakyns translation, Project Gutenberg 1181), chapters 2 and 4: at Callias\'s banquet for '
      'the Panathenaea a Syracusan brings a flute girl, a dancing girl and a boy who plays the harp and dances; asked '
      'by Charmides and Socrates what he prides himself on, he answers "on the silly fools who come and see my puppet '
      'show; I live on them" (4.55; Greek neurospasta, figures worked by strings); Philip the jester adds that he heard '
      'him pray for great store of corn and wine but dearth of wits.',
      'A puppet showman at a banquet in the %s1_civ_adjective city of %s2_city says he is proudest of his fools.',
      'A travelling showman from across the sea has brought a flute girl, a dancer and a boy to a rich man\'s banquet '
      'in %s2_city; his real trade is a show of little figures worked by strings. When each guest had to say what he '
      'was proudest of, the showman answered: the fools who come to see my puppets, for I live on them. The jester '
      'said he had heard him pray for plenty of corn and wine and a shortage of wits. Xenophon set this exchange in '
      'his Symposium, at a banquet in the Piraeus, the port of Athens.',
      [ev('Pay him to play at the city festival.', happyturns=4),
       ev('Rent him a booth in the market and take a share.', gold=200, rgold=50),
       ev('Have the scribes write down his jokes.', culture=250)],
      'A Greek banquet by lamplight: guests reclining on couches, a girl dancing to a flute, and beside them a '
      'showman holding up a jointed wooden puppet on strings as he answers the guests; a jester laughing with his '
      'head thrown back. Terracotta red, olive, lamplight gold.')

story('CS', 'TECH_HZ_STAGECRAFT', 'PAINTING_AND_CARPENTRY', 'Painting and carpentry',
      'Ben Jonson and Inigo Jones at the court of Charles I',
      'Jonson, An Expostulation with Inigo Jones (early 1631), line 50 "Painting and carpentry are the soul of masque", '
      'line 39 "Oh shows! Shows! Mighty shows!" (Cambridge Edition of the Works of Ben Jonson Online, with the '
      'editor\'s note: Jones objected to his name standing second on the title page of Love\'s Triumph through '
      'Callipolis and was angered when it was left off Chloridia, 1631; Jonson wrote no more court masques; the poem '
      'circulated only in manuscript). Wikipedia, Inigo Jones: brought movable scenery and the proscenium to the '
      'English stage; the long dispute over whether words or spectacle were the soul of the masque.',
      'The poet and the scene designer of the %s1_civ_adjective court at %s2_city have quarrelled over a masque.',
      'The court masque of %s2_city was a triumph: clouds that opened, a sea that rolled, a temple that turned on its '
      'pivot. Now its two makers are not speaking. The designer of the machines is furious that the poet\'s name stood '
      'before his in the printed book, and the poet answers with verses that mock the whole spectacle: painting and '
      'carpentry, he sneers, are the soul of masque. Ben Jonson wrote that line against Inigo Jones in 1631. The court '
      'kept the designer.',
      [ev('Side with the poet. Words are the soul of the play.', culture=600),
       ev('Side with the designer. The people want wonders.', happyturns=5),
       ev('Keep them both, and print both names alike.', gold=-300, spec=(ARTIST, 1))],
      'A Stuart court masque seen from the wings: painted cloud flats parting, a wave machine of rolling painted '
      'cylinders, stagehands hauling ropes, a temple set turning on a pivot; in the foreground an elegant architect '
      'holding drawings and a stout bearded poet glaring at each other. Gold, sky blue, candlelight.')

story('CS', 'TECH_HZ_IMMERSIVE_CINEMA', 'ROLLER_COASTER_SCREEN', 'The screen that went round the hall',
      'the first audience of Cinerama in New York',
      'Wikipedia, This Is Cinerama: premiere 30 September 1952 at the Broadway Theatre, New York; the film opens in '
      'black and white in the ordinary frame with Lowell Thomas lecturing for 12 minutes; at "This Is Cinerama" the '
      'picture widens to the full screen in colour, with the point-of-view ride on the Atom Smasher roller coaster at '
      'Rockaways\' Playland. Wikipedia, Cinerama: three interlocked 35 mm cameras and projectors, a curved screen of 146 '
      'degrees, seven-track sound; Bosley Crowther in the New York Times on the roller coaster: "the shrill screams of '
      'the ladies and the pop-eyed amazement of the men".',
      'The first audience of the curved screen in the %s1_civ_adjective city of %s2_city screamed on a roller coaster.',
      'The new picture palace of %s2_city opened tonight. For twelve minutes a famous broadcaster talked in black and '
      'white on an ordinary screen. Then he spoke the name of the new process, the picture spread across a screen '
      'curved around the front of the hall, three projectors lit it at once, and the audience was on the front seat '
      'of a roller coaster. On 30 September 1952 This Is Cinerama opened this way in New York, and the critic of the '
      'New York Times wrote of screams and pop-eyed amazement.',
      [ev('Sell the tickets months in advance.', gold=1500, rgold=700),
       ev('Build a curved screen for the people of the city.', culture=1000),
       ev('Hire the broadcaster to narrate our own films.', spec=(CELEBRITY, 1))],
      'A 1950s picture palace seen from the back rows: a huge, deeply curved screen made of vertical strips showing a '
      'roller coaster plunging down from the rider\'s view, three projection beams from three booths crossing the '
      'dark; the audience in suits and dresses leaning back, hands raised. Red velvet, black, a blinding white screen.')

# ------------------------------------------------------------------ CT the Tale
story('CT', 'TECH_HZ_HISTORIOGRAPHY', 'BOY_WHO_WEPT', 'The boy who wept at the reading',
      'Herodotus and the young Thucydides, as later Greek writers told it',
      'Lucian, Herodotus or Aetion 1-2: Herodotus read his Histories aloud at Olympia before the assembled Greeks. '
      'Marcellinus, Life of Thucydides, the Suda (s.v. Thoukydides) and Photius: the boy Thucydides, hearing Herodotus '
      'recite, was moved to tears, and Herodotus said to his father Olorus that the boy\'s nature yearned for '
      'learning. The tale is late and doubtful (Smith, Dictionary of Greek and Roman Biography, Thucydides; '
      'Encyclopaedia Britannica 1810), so the popup says "later Greek writers told".',
      'A traveller has read his history aloud at the festival of the %s1_civ_adjective city of %s2_city.',
      'A traveller who spent years asking questions in foreign lands has read his book aloud at the great festival of '
      '%s2_city: the wars of our grandfathers, the customs of distant peoples, and the reasons why things happened. '
      'The crowd listened all day. In the front sat a boy who wept, and the author told the boy\'s father that his '
      'son was hungry for learning. Later Greek writers told that Herodotus read his Histories at Olympia, and that '
      'the weeping boy was Thucydides, who would write the history of his own war.',
      [ev('Invite him to read again at every festival.', happyturns=4),
       ev('Ask him to write the history of our own city.', culture=250),
       ev('Send the boy to study with him.', spec=(SCIENTIST, 1))],
      'A crowded Greek festival ground before a temple colonnade: a bearded traveller in a cloak reading aloud from a '
      'long papyrus scroll to a seated crowd; in the front row a boy in tears beside his father. Marble white, olive '
      'green, the yellow scroll.')

story('CT', 'TECH_HZ_SCIENCE_FICTION', 'CHERRY_TREE', 'The boy in the cherry tree',
      'Robert Goddard, aged seventeen, of Worcester, Massachusetts',
      'Wikipedia, Robert H. Goddard: on 19 October 1899, aged 17, he climbed a tall cherry tree behind the barn to cut '
      'off dead limbs and imagined a device that could ascend to Mars; "I was a different boy when I descended the '
      'tree from when I ascended"; he kept 19 October as his private Anniversary Day for the rest of his life; he had '
      'read H. G. Wells\'s The War of the Worlds at about 16, when it was new; first liquid-fuelled rocket 16 March '
      '1926 at Auburn, Massachusetts. Clark University news (2024): the tree was lost in a storm in 1938.',
      'A boy of the %s1_civ_adjective city of %s2_city climbed a cherry tree and came down wanting to go to Mars.',
      'A seventeen-year-old of %s2_city, sent up the cherry tree behind the barn to saw off the dead branches, has come '
      'down a different boy. He had been reading a new novel about Martians invading the Earth, and up in the tree he '
      'began to picture a machine that could rise from the meadow all the way to Mars. Robert Goddard climbed such a '
      'tree on 19 October 1899, kept the day as his private anniversary all his life, and in 1926 flew the first '
      'rocket driven by liquid fuel.',
      [ev('Buy the boy every book of scientific romance.', gold=-600, spec=(SCIENTIST, 1)),
       ev('Print such stories in cheap magazines and sell them.', gold=1200, rgold=500),
       ev('Tell him to finish pruning the tree.')],
      'A New England farm in autumn: a lanky teenage boy sitting high in a cherry tree with a saw in his lap, gazing at '
      'the evening sky where a small red planet shines; a red barn and fields below, a dog-eared novel lying in the '
      'grass. Autumn browns and golds, the red dot of Mars.')

story('CT', 'TECH_HZ_DEEP_TIME_ARCHIVES', 'SEALED_UNTIL_8113', 'Not to be opened for six thousand years',
      'the archivists of Oglethorpe University and their successors',
      'Wikipedia, Crypt of Civilization: conceived by Thornwell Jacobs, president of Oglethorpe University (Brookhaven, '
      'Georgia, near Atlanta), built in a former swimming pool under Phoebe Hearst Hall from 1937 with archivist Thomas '
      'K. Peters; sealed 25 May 1940, the stainless-steel door welded shut; to be opened in 8113, as many years after '
      '1936 (6,177) as had passed since the start of the Egyptian calendar (4241 BC); over 600,000 pages on microfilm, a '
      'hand-cranked "Language Integrator" to teach English, a typewriter, a toaster, toys, recordings of the leaders of '
      'the day. Quartz-glass storage by laser: University of Southampton (2013-16). Brand names in the crypt are not '
      'named in the popup.',
      'The archivists of the %s1_civ_adjective city of %s2_city have sealed a vault for readers six thousand years from '
      'now.',
      'The archivists of %s2_city have sealed a vault to be opened six thousand years from now: the city\'s books '
      'written by laser into quartz glass, a primer that teaches our language with pictures, and a box of ordinary '
      'things, a toy, a kitchen gadget, a bottle. The door is welded shut. The idea is old. On 25 May 1940 Oglethorpe '
      'University near Atlanta sealed its Crypt of Civilization, with more than 600,000 pages on microfilm, a machine '
      'to teach English and a toaster, to be opened in the year 8113.',
      [ev('Lay down a copy in every province, in case one is lost.', culture=4000),
       ev('Let each family place a letter in the vault, for a fee.', gold=5000, rgold=2000),
       ev('Make the sealing day a holiday every year.', happyturns=6)],
      'A deep vault cut into rock: a heavy stainless-steel door being welded shut in a shower of sparks; on shelves '
      'behind it glass discs, sealed jars, a hand-cranked viewing machine and an old toaster; a plaque with a long '
      'inscription beside the door. Cold steel, white sparks, warm amber light inside.')

# ------------------------------------------------------------------ CI the Inn
story('CI', 'TECH_HZ_PUBLIC_BATHS', 'NOISE_OF_THE_BATHS', 'The philosopher above the baths',
      'Seneca the Younger in Rome',
      'Seneca, Moral Letters to Lucilius 56 (Gummere translation, Wikisource): "I have lodgings right over a bathing '
      'establishment"; the grunting of the men lifting lead weights, the crack of the masseur\'s hand on the shoulders, '
      'the ball player shouting the score, the arrest of a roysterer or pickpocket, the man who likes to hear his own '
      'voice in the bath, the plunge into the tank, the hair-plucker with his shrill voice, the cake-seller, the '
      'sausage-man and the confectioner; after arguing that noise cannot disturb a settled mind: "Accordingly, I shall '
      'change from my present quarters."',
      'A philosopher of the %s1_civ_adjective city of %s2_city has written a letter about the noise of the baths.',
      'A philosopher has taken rooms right above the new public baths of %s2_city, and he is writing a letter about '
      'the noise. The strongmen grunt over their lead weights; the masseur slaps shoulders; a ball player shouts the '
      'score; a thief is caught; a man sings in the bath because he loves his own voice; the hair-plucker shrieks for '
      'customers; the cake seller and the sausage man cry their wares. Seneca described this din to his friend '
      'Lucilius, insisted that it could not disturb a settled mind, and then announced that he was moving out.',
      [ev('Open the baths to everyone, noise and all.', health=1),
       ev('Rent stalls at the door to the sausage and cake sellers.', gold=80, rgold=40),
       ev('Find the philosopher a quiet garden to write in.', culture=150)],
      'Inside a Roman bath hall: a muscular man lifting lead weights, a masseur slapping a bather\'s back, men playing '
      'ball, a vendor with a tray of sausages and cakes, steam rising from a pool; through a window of the upper '
      'storey a philosopher at his writing desk holding his head. Warm marble, steam, terracotta.')

story('CI', 'TECH_HZ_MERCHANT_INNS', 'THREE_PURSES', 'The inn of the three purses',
      'the Van der Buerse innkeepers and the foreign merchants of Bruges',
      'National Bank of Belgium Museum (museum.nbb.be/en/node/242): the Van der Buerse family ran the Ter Buerse inn '
      'in Bruges for five generations, "as early as 1285, Robrecht Van der Buerse was operating the inn"; their coat '
      'of arms showed three purses (Flemish beurzen); in the 14th century the square before the inn became the '
      'commercial and financial centre of Bruges, where merchants met daily to deal in bills of exchange, goods and '
      'news; exchange rates of several cities were posted there from 1370; nation houses of the Venetians (1322), '
      'the Genoese (1397) and the Florentines (15th century) stood on the square; a bailiff kept beggars off it in '
      'trading hours; the Nuremberg physician Hieronymus Muenzer wrote in 1495 that the merchants assemble in a square '
      'called De Beurs; from Antwerp the word spread as bourse, borsa, bolsa, Boerse. Wikipedia, Bourse at Bruges: '
      'the inn operated from 1285; the word "is commonly said to derive" from the family and their inn (a rival '
      'etymology takes it straight from Latin bursa, purse), so the popup says "is said to".',
      'Foreign merchants meet every morning in the square before an inn of the %s1_civ_adjective city of %s2_city.',
      'For generations a family of %s2_city has kept an inn for foreign merchants under a sign of three purses. Now '
      'the merchants of the Italian cities, and soon traders of every nation, gather each morning in the square before '
      'it to buy and sell bills of exchange, compare the rates of distant cities and trade the news, and they have '
      'begun to call their meeting by the innkeepers\' name. In Bruges the Van der Buerse family kept such an inn from 1285 at the '
      'latest, and the merchants\' square before it is said to have given Europe the word bourse.',
      [ev('Charge the foreign nations rent for houses on the square.', gold=250, rgold=100),
       ev('Let the nations build fine houses around the square.', culture=300),
       ev('Let the innkeeper broker the bills of his guests.', spec=(MERCHANT, 1))],
      'A late medieval Flemish square: a tall brick inn with a stepped gable and a painted sign of three purses over '
      'the door; merchants in Italian and Flemish dress standing in groups, handing over letters and counting coins; '
      'a bailiff with a staff at the corner; a board of exchange rates on the wall. Brick red, grey sky, gilded purses.')

story('CI', 'TECH_HZ_SEASIDE_RESORTS', 'ROYAL_DIP', 'The anthem in the bathing machine',
      'George III, the bathing women and the townspeople of Weymouth',
      'Fanny Burney, Diary and Letters of Madame D\'Arblay, vol. 2 (Project Gutenberg 6042), Weymouth, July 1789: '
      '"God save the king" on every street, shop and cap; "The bathing-machines make it their motto over the windows; '
      'and those bathers that belong to the royal dippers wear it in bandeaus on their bonnets ... and have it again, '
      'in large letters, round their waists"; "the first time of his bathing, he had no sooner popped his royal head '
      'under water than a band of music, concealed in a neighbouring machine, struck up" the anthem. Regency History '
      '(regencyhistory.net): the king came to Weymouth at the end of June 1789 to recover from the illness of '
      '1788-89, on the advice of a doctor who had written on sea bathing.',
      'The ruler is taking the sea cure at the %s1_civ_adjective resort of %s2_city, and the town is overjoyed.',
      'The ruler, recovering from a long illness, has come to the seaside at %s2_city for the sea cure, and the town '
      'is loyal to the point of comedy. The motto is printed in gold over the windows of the bathing machines, and the '
      'sturdy bathing women who dip the royal party wear it on their bonnets and round their waists. At the first '
      'bathe, the moment the royal head went under, a band hidden in the next bathing machine struck up the anthem. '
      'Fanny Burney recorded this at Weymouth in July 1789, when George III came to bathe.',
      [ev('Build bathing machines for every visitor.', gold=1200, rgold=500),
       ev('Prescribe sea bathing for the sick of the city.', health=1),
       ev('Let the band play whenever the ruler bathes.', happyturns=5)],
      'An 18th-century English beach: a row of wooden bathing machines on high wheels at the water\'s edge with gold '
      'lettering over their windows; a portly king in a flannel gown ducking under a wave, held by stout bathing women '
      'in bonnets; from the next machine a band of fiddlers and horn players bursts out playing. Sea green, white, gold.',
      coast=True)


# ====================================================================================== ORDER
# File order = pacing rank within each era (all round-8 story batches together, by trigger index): era first, then
# the thread order of the guide's table.
STORIES.sort(key=lambda s: (s['era'], THREADS.index(s['thread'])))


# ====================================================================================== EMITTERS
def tname(s):
    return 'E%02d_%s' % (s['era'], s['name'])


def ttype(s):
    return 'EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def etype(s, i):
    return 'EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def art_id(s):
    return 'hz_%s_%s' % (BATCH.lower(), s['name'].lower())


def k_news(s):
    return 'TXT_KEY_EVENTTRIGGER_HZ_%s_%s' % (BATCH, tname(s))


def k_text(s):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_%s_1' % (BATCH, tname(s))


def k_desc(s, i):
    return 'TXT_KEY_EVENT_HZ_%s_%s_%d' % (BATCH, tname(s), i)


def obsolete(s):
    n = s['era'] + 2
    return [GATEWAYS[n]] if n < len(GATEWAYS) else []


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
    a('\t\t\t<iMinPopulation>%d</iMinPopulation>' % MIN_POP[s['era']])
    if s['coast']:
        a('\t\t\t<iNumPlotsRequired>1</iNumPlotsRequired>')
        a('\t\t\t<TerrainsRequired>')
        a('\t\t\t\t<TerrainType>%s</TerrainType>' % COAST)
        a('\t\t\t</TerrainsRequired>')
    a('\t\t\t<Events>')
    for i in range(1, len(s['events']) + 1):
        a('\t\t\t\t<Event>%s</Event>' % etype(s, i))
    a('\t\t\t</Events>')
    a('\t\t\t<AndPreReqs>')
    a('\t\t\t\t<PrereqTech>%s</PrereqTech>' % s['tech'])
    a('\t\t\t</AndPreReqs>')
    obs = obsolete(s)
    if obs:
        a('\t\t\t<ObsoleteTechs>')
        for x in obs:
            a('\t\t\t\t<ObsoleteTech>%s</ObsoleteTech>' % x)
        a('\t\t\t</ObsoleteTechs>')
    a('\t\t\t<bPickCity>1</bPickCity>')
    a('\t\t\t<bShowPlot>0</bShowPlot>')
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
    gen = 'Generated by HorizonsDev/staging/ZD/_work/gen_zd.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch ZD (round 8 Crescendo): stories of the threads CA CB CS CT CI, one true episode per trigger, each tied to one round-8 technology. iWeight -1, paced by the PythonCanDo hook %s of batch DA (a story may fire only on its own turn slot within its era, round 7 slot rule computed over the round-8 stories of the era): KEEP THE FILE ORDER. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ZD (round 8 Crescendo): the three choices of each story (city effects on the picked city). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- %s %s: %s (%s, %s) -->' % (s['thread'], THREAD_NAMES[s['thread']], s['title'], s['tech'],
                                                ERAS[s['era']].title())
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
        art.append('%s\tevent\t%s (story %s)\t%s' % (art_id(s), s['title'], ttype(s), s['art']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % BATCH), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % BATCH), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (50, 105)
EFFECT_KEYS = ('gold', 'rgold', 'culture', 'happy', 'health', 'happyturns', 'spec')
LIVE_SPECS = (PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, CELEBRITY)


def words(x):
    return len(x.split())


def kind_of(e):
    """Coarse kind of a choice, for the 'three different kinds' rule."""
    if e.get('culture'):
        return 'culture'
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
    """Costs nothing at all and is always applicable (ROUND5_GUIDE rule 9): no gold cost, no culture."""
    return (e.get('gold') or 0) >= 0 and (e.get('rgold') or 0) >= 0 and not e.get('culture')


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
        if '  ' in eng or eng != eng.strip() or '--' in eng:
            problems.append('%s: stray whitespace or double hyphen' % k)
        n = words(eng)
        if kind == 'body' and not (BODY_WORDS[0] <= n <= BODY_WORDS[1]):
            problems.append('%s: popup body has %d words (want %d-%d)' % (k, n, BODY_WORDS[0], BODY_WORDS[1]))
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or not (8 <= n <= 30)):
            problems.append('%s: world news should name the civilization and the city in 8-30 words' % k)
    if WEIGHT != -1 or HOOK != 'hzCrescendoStoryTurn':
        problems.append('iWeight -1 and the pacer hzCrescendoStoryTurn are required')
    names = [s['name'] for s in STORIES]
    if len(set(names)) != len(names):
        problems.append('duplicate story name')
    titles = [s['title'].lower() for s in STORIES]
    if len(set(titles)) != len(titles):
        problems.append('duplicate story title')
    per_thread = collections.defaultdict(list)
    for s in STORIES:
        per_thread[s['thread']].append(s)
    for th in THREADS:
        got = per_thread.get(th, [])
        if len(got) != 3:
            problems.append('thread %s has %d stories (want 3)' % (th, len(got)))
        elif len(set(x['era'] for x in got)) != 3:
            problems.append('thread %s: the three stories are not in three different eras' % th)
    if set(per_thread) - set(THREADS):
        problems.append('stories of threads outside ZD: %s' % sorted(set(per_thread) - set(THREADS)))
    for s in STORIES:
        nm = s['name']
        if not re.match(r'^[A-Z0-9]+(_[A-Z0-9]+)*$', nm):
            problems.append('%s: name is not upper-case ASCII with underscores' % nm)
        p = PLANROWS.get(s['tech'])
        if p is None or p['thread'].strip() != s['thread']:
            problems.append('%s: %s is not a technology of thread %s in the plan or draft' % (nm, s['tech'], s['thread']))
        if len(s['events']) != 3:
            problems.append('%s: %d choices (want 3)' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            problems.append('%s: choices are not of three different kinds (%s)' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            problems.append('%s: no choice that costs nothing' % nm)
        era = s['era']
        for i, e in enumerate(s['events'], 1):
            if set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'}:
                problems.append('%s_%d: unknown effect %s' % (nm, i, sorted(set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'})))
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            if e.get('gold') and e.get('rgold') and (e['gold'] > 0) != (e['rgold'] > 0):
                problems.append('%s_%d: iGold and iRandomGold differ in sign' % (nm, i))
            gain = max(0, (e.get('gold') or 0)) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[era]:
                problems.append('%s_%d: gold gain %d above the era envelope' % (nm, i, gain))
            if (e.get('gold') or 0) < 0 and -e['gold'] > GOLD_GAIN_MAX[era] // 2:
                problems.append('%s_%d: gold cost above half the era envelope' % (nm, i))
            if (e.get('gold') or 0) < 0 and not any(e.get(k) for k in ('culture', 'happy', 'health', 'happyturns', 'spec')):
                problems.append('%s_%d: a gold cost that buys nothing' % (nm, i))
            if (e.get('culture') or 0) > CULTURE_MAX[era]:
                problems.append('%s_%d: culture above the era envelope' % (nm, i))
            if (e.get('happy') or 0) > 1 or (e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy / health above 1' % (nm, i))
            if e.get('spec') and (e['spec'][1] != 1 or e['spec'][0] not in LIVE_SPECS):
                problems.append('%s_%d: one free LIVE specialist only' % (nm, i))
            if (e.get('happyturns') or 0) > 10:
                problems.append('%s_%d: more than 10 festival turns' % (nm, i))
        for x in (s['title'], s['people'], s['source'], s['art']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
        if not (20 <= words(s['art']) <= 90):
            problems.append('%s: art brief has %d words (want 20-90)' % (nm, words(s['art'])))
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
    return ', '.join(parts) or 'nothing'


def table():
    rows = ['| Thread | Technology (era) | Story | City | Choices (free one marked *) | People | Source |',
            '|---|---|---|---|---|---|---|']
    for s in STORIES:
        city = 'pop >= %d%s' % (MIN_POP[s['era']], ', coast' if s['coast'] else '')
        ch = ' / '.join('%s%s (%s)' % ('*' if is_free(e) else '', e['desc'], describe(e)) for e in s['events'])
        rows.append('| %s | %s (%s; until %s) | %s | %s | %s | %s | %s |' % (
            s['thread'], s['tech'][len('TECH_HZ_'):], ERAS[s['era']].title(),
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], city, ch, s['people'], s['source']))
    return '\n'.join(rows)


NOTES_PATH_HEAD = os.path.join(HERE, 'notes_head_zd.md')
NOTES_PATH_TAIL = os.path.join(HERE, 'notes_tail_zd.md')


def write_notes():
    head = open(NOTES_PATH_HEAD, encoding='ascii').read() if os.path.isfile(NOTES_PATH_HEAD) else '# Batch ZD\n\n'
    tail = open(NOTES_PATH_TAIL, encoding='ascii').read() if os.path.isfile(NOTES_PATH_TAIL) else ''
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(head.rstrip('\n') + '\n\n' + table() + '\n\n' + tail)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('technologies of the stories read from: %s' % ', '.join(
        '%s=%s' % (s['tech'][len('TECH_HZ_'):], PLANSRC[s['tech']]) for s in STORIES))
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    for s in STORIES:
        print('  %-44s body %3d words, news %2d words' % (tname(s), words(s['text']), words(s['news'])))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
