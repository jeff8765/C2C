# -*- coding: utf-8 -*-
"""gen_ze.py - single source of truth for Horizons batch ZE (round 8 "Crescendo": stories of the threads CL Lens,
CF Flask, CM Mine, CW Wheel, CV Wing).

15 true stories (random event triggers, three choices each), three per thread in three different eras, each tied to
ONE technology of the thread (TECH_HZ_*, content/r8/TECH_PLAN_R8.tsv once it holds round-8 rows, until then
content/r8/TECH_DRAFT_R8.tsv, whose Types, names and eras are final).  Writes, relative to the batch folder (the
parent of this _work folder):
    Modules/Horizons/Horizons_ZE_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_ZE_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_ZE_CIV4GameText.xml
    art_ZE.tsv, notes_ZE.md

Pattern: staging/ZA/_work/gen_za.py (round 7), with the round-8 rules of ROUND8_GUIDE.md section 11:
  * Type EVENTTRIGGER_HZ_ZE_E<nn>_<NAME>, choices EVENT_HZ_ZE_E<nn>_<NAME>_1..3, <nn> = era number of the technology
    (read from the plan / draft, never typed by hand);
  * iWeight -1, PythonCanDo hzCrescendoStoryTurn (batch DA's stateless pacer, HzCrescendo.storyTurn: period 8 x
    round-8 stories of the era, slot 8 x rank + 4), not recurring, iPercentGamesActive 100;
  * AndPreReqs = exactly the one TECH_HZ_* technology; ObsoleteTechs = the gateway two eras later (none for the last
    two eras);
  * bPickCity 1 + iMinPopulation by era; a story of the sea also needs a coast plot among the picked city's plots
    (iNumPlotsRequired 1 + TerrainsRequired TERRAIN_COAST, no bOwnPlot); no building of any kind is required or named;
  * every choice is a city event (bPickCity 1) on the picked city: gold, culture, permanent +1 happy / health,
    festival turns, one free specialist; one choice costs nothing; never iTechPercent, iFood, plot changes.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_ze.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R8 = os.path.join(HZ, 'content', 'r8')
PLAN = os.path.join(R8, 'TECH_PLAN_R8.tsv')
DRAFT = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
BATCH = 'ZE'
THREADS = ['CL', 'CF', 'CM', 'CW', 'CV']
THREAD_NAMES = {'CL': 'the Lens', 'CF': 'the Flask', 'CM': 'the Mine', 'CW': 'the Wheel', 'CV': 'the Wing'}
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
# The picked city: drawn among the player's cities with at least this many citizens (by era number) - round 7's table.
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Envelope per era number (round 7's, from the round-4 QA envelope).  A gold COST is at most half the era's gain.
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
CULTURE_MAX = {0: 120, 1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 4000, 9: 6000, 10: 6000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, DOCTOR, SPY = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER',
    'SPECIALIST_DOCTOR', 'SPECIALIST_SPY')


def read_techs():
    """{Type: {'thread', 'era', 'name', 'src'}} of the round-8 technologies: the plan's round-8 rows win; the draft
    fills in what the plan does not hold yet."""
    out = {}
    with open(DRAFT, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r.get('type'):
                out[r['type'].strip()] = {'thread': r['thread'].strip(), 'era': r['era'].strip().upper(),
                                          'name': r['name'].strip(), 'src': 'draft'}
    if os.path.isfile(PLAN):
        with open(PLAN, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                if r.get('type') and (r.get('round') or '').strip() == '8':
                    out[r['type'].strip()] = {'thread': r['thread'].strip(), 'era': r['era'].strip().upper(),
                                              'name': r['name'].strip(), 'src': 'plan'}
    return out


TECHS = read_techs()
STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent +1, city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the
    city).  No effect at all = the free choice."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, events, art, coast=False):
    p = TECHS[tech]
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=ERAS.index(p['era']), title=title,
                        people=people, source=source, news=news, text=text, events=events, art=art, coast=coast))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ CL the Lens
story('CL', 'TECH_HZ_CATOPTRICS', 'SUN_FIRE', 'The fire from the sun',
      'the priestesses of Vesta in Rome',
      'Plutarch, Life of Numa 9.5-7 (Perrin translation, Loeb 1914, LacusCurtius): if the sacred fire goes out it '
      'must not be kindled again from other fire but made fresh by lighting a pure flame from the rays of the sun, '
      'usually with metallic concave mirrors shaped on an isosceles right triangle, whose rays meet at the centre; '
      'Wikipedia, Olympic flame: at Olympia the flame is kindled by the light of the Sun concentrated by a '
      'parabolic mirror, in a ceremony performed by women representing the Vestal Virgins.',
      'The sacred fire of the %s1_civ_adjective city of %s2_city went out, and has been lit again from the sun.',
      'The sacred fire in the temple of %s2_city has gone out, and by ancient law it may not be lit again from any '
      'other flame. The priestesses carried a hollow bowl of polished bronze into the sunlight and turned it until '
      'the rays met at one point in front of it; dry tinder held there smoked, then flared, and a new and pure fire '
      'was born. Plutarch describes such curved mirrors kindling the fire of Vesta in Rome, and the Olympic flame is '
      'still lit from the Sun with a curved mirror at Olympia.',
      [ev('Light the fire from the sun at every new year.', happyturns=5),
       ev('Ask the geometers why a curved mirror burns.', spec=(SCIENTIST, 1)),
       ev('Dedicate the bronze mirror in the temple.', culture=200)],
      'A small round Roman temple with columns at midday: a priestess in white robes and veil holds up a large '
      'concave bronze bowl to the sun, and a bright point of light at its focus sets a bundle of tinder smoking on a '
      'bronze tripod. White marble, gleaming bronze, one bright spark.')

story('CL', 'TECH_HZ_ACHROMATIC_LENSES', 'SECRET_DOUBLET', 'The secret in two halves',
      'Chester Moor Hall, the opticians of London and John Dollond',
      'Wikipedia, Achromatic lens (History): Chester Moor Hall (c. 1733) wished to keep his doublet secret and had '
      'the crown and flint lenses made by Edward Scarlett and James Mann, who both subcontracted the work to George '
      'Bass; Bass saw they were for the same client, fitted them together and later told John Dollond, who patented '
      'the achromatic doublet (19 April 1758) and fought bitterly with other opticians over it. Charles Hutton, '
      'Mathematical and Philosophical Dictionary, "Achromatic": at a trial in Westminster Hall Hall was allowed to be '
      'the inventor, but Lord Mansfield observed that it was not the person who locked up his invention in his '
      'scrutoire that ought to profit by a patent, but he who brought it forth for the benefit of the public; '
      'Britannica 1911 (Dollond): the patent was not set aside. Some modern accounts name Lord Camden as the judge, so '
      'the popup names none.',
      'A lens without coloured fringes has been patented in the %s1_civ_adjective city of %s2_city, and its first maker cries foul.',
      'A gentleman of %s2_city found that a lens of crown glass joined to one of flint glass shows no coloured '
      'fringes. To keep his secret he ordered the two halves from two different opticians, but both gave the work '
      'to the same grinder, who saw that they fitted. Now an optician has patented the lens and sues anyone who copies '
      'it. In London Chester Moor Hall\'s doublet passed so to John Dollond, and the patent stood: the reward, the '
      'judge said, belongs not to the man who locks his invention in his desk, but to the one who brings it out for '
      'the public.',
      [ev('Uphold the patent, and tax the telescopes he sells.', gold=500, rgold=300),
       ev('Honour the gentleman as the first inventor.', culture=600),
       ev('Let every optician grind the new lens for the astronomers.', spec=(SCIENTIST, 1))],
      'An 18th-century London optician\'s shop: a craftsman with a loupe fits together two round lenses, one clear '
      'crown glass and one heavier flint glass, at a workbench; a brass telescope on a stand by the window and a '
      'lawyer\'s paper with a red seal on the counter. Warm wood, brass, a faint rainbow fringe at the edge of one '
      'lens.')

story('CL', 'TECH_HZ_EXO_EARTH_IMAGING', 'LIFE_ON_EARTH', 'Is there life on Earth?',
      'the builders of a planet-finding telescope; Carl Sagan and the Galileo team',
      'Sagan, Thompson, Carlson, Gurnett and Hord, A search for life on Earth from the Galileo spacecraft, Nature '
      '365, 715-721 (21 October 1993), abstract (astrobiology.com): in its December 1990 fly-by Galileo found '
      'abundant oxygen, a widely distributed surface pigment with a sharp absorption edge in the red, and methane in '
      'extreme thermodynamic disequilibrium, together strongly suggestive of life on Earth, and narrow-band pulsed '
      'radio transmission attributable to intelligence; a control experiment for the search for life elsewhere. The '
      'planet finder is the round\'s framing of NASA\'s Habitable Worlds Observatory (Astro2020).',
      'Astronomers of the %s1_civ_adjective city of %s2_city have tested their new planet finder on our own world.',
      'Before the great planet finder of %s2_city is turned on the nearest stars, its builders aimed it at our own '
      'world from far out, to learn what a living planet looks like as a single point of light. The answer was '
      'plain: air full of oxygen, methane that could not last unless something kept making it, a sharp edge in the '
      'red light where green leaves stop absorbing, and radio pulses no rock sends out. In December 1990 the Galileo '
      'probe looked back at Earth in passing, and Carl Sagan and his colleagues found life here strongly suggested.',
      [ev('Publish the light of our own world beside the stars.', culture=2500),
       ev('Turn the telescope on the nearest stars tonight.', spec=(SCIENTIST, 1)),
       ev('Show every school our world as a single point of light.', happyturns=6)],
      'A dark control room with a large screen: on it a tiny pale blue dot beside a spectrum graph with labelled '
      'dips for oxygen, water and methane; through a window a large space telescope with a petal-shaped starshade '
      'floats against black space. Deep black, cool blue screen light, one small blue-white dot.')

# ------------------------------------------------------------------ CF the Flask
story('CF', 'TECH_HZ_PERFUMERY', 'SMOKE_COLUMN', 'Smoke that rises like a staff',
      'the incense makers of the Temple in Jerusalem (the House of Avtinas)',
      'Babylonian Talmud, Yoma 38a (Sefaria, William Davidson translation): the House of Avtinas were expert in '
      'preparing the incense and did not want to teach; the Sages dismissed them and brought craftsmen from '
      'Alexandria in Egypt, whose smoke did not rise like theirs (the smoke of the House of Avtinas rises in a column '
      'like a stick); they were called back and their wages raised from twelve maneh a day to twenty-four; never did '
      'a perfumed bride emerge from their homes, so that none would say they perfumed themselves with the Temple '
      'incense. Also Mishnah Yoma 3:11.',
      'The incense makers of the %s1_civ_adjective city of %s2_city will not teach their art, and foreign perfumers cannot match it.',
      'One family of %s2_city blends the incense for the temple, and its smoke rises straight as a staff. The family '
      'will not teach the art to anyone, so the priests dismissed them and sent abroad for famous perfumers, who '
      'blended the spices as well, but their smoke spread and drifted. Now the family is called back and asks double '
      'wages. No bride of their house, they say, ever goes out perfumed, so that no one can say they took the temple\'s '
      'incense for themselves. The Talmud tells this of the House of Avtinas, incense makers of the Temple in '
      'Jerusalem.',
      [ev('Pay the double wages, and let the secret stay in the family.', gold=-50, culture=100),
       ev('Sell the foreign perfumers\' incense in the market.', gold=70, rgold=40),
       ev('Let the smoke rise as before, and keep the feast.', happyturns=4)],
      'The inner court of an ancient stone temple: a bronze incense altar with a column of white smoke rising '
      'perfectly straight like a staff, an incense maker in a plain robe beside baskets of spices and resins; behind, '
      'a group of foreign perfumers watches their own smoke drift sideways. Golden stone, white smoke, warm resin '
      'browns.')

story('CF', 'TECH_HZ_PNEUMATIC_CHEMISTRY', 'GONESSE_MONSTER', 'The monster that fell from the sky',
      'the villagers of Gonesse; Jacques Charles and the Robert brothers',
      'Wikipedia, Jacques Charles, Gonesse and Balloonomania: the first hydrogen balloon (Charles with Anne-Jean and '
      'Nicolas-Louis Robert) rose from the Champ de Mars, Paris, on 27 August 1783 before a large crowd that included '
      'Benjamin Franklin; the hydrogen was made by pouring sulphuric acid on scrap iron, with daily bulletins on the '
      'inflation; it flew for 45 minutes to Gonesse, about 21 km away, where frightened peasants destroyed it with '
      'pitchforks; prints "Alarme generale des habitants de Gonesse" (Smithsonian NASM, Metropolitan Museum).',
      'A silk globe filled with inflammable air from the %s1_civ_adjective city of %s2_city has been torn apart by frightened villagers.',
      'For days the chemists of %s2_city poured oil of vitriol over iron and led the gas that bubbled off, '
      'inflammable air, the lightest thing known, into a globe of varnished silk. Today it rose before a vast crowd '
      'and vanished into the clouds. Three quarters of an hour later it came down beside a village, where the farmers '
      'took it for a monster, attacked it with pitchforks and dragged the hissing skin through the fields. So ended '
      'the first hydrogen balloon of Jacques Charles and the Robert brothers, launched in Paris on 27 August 1783 and '
      'torn up at Gonesse.',
      [ev('Send criers to tell every village the globes are harmless.', happy=1),
       ev('Fund a larger globe, and a basket for a man.', gold=-400, spec=(SCIENTIST, 1)),
       ev('Charge admission to the next launch.', gold=500, rgold=300)],
      'A French village field in 1783: farmers with pitchforks and flails attacking a half-collapsed balloon of '
      'striped varnished silk lying in the grass, one man dragging it by a rope, a dog barking, a church steeple '
      'behind. Yellow and red silk stripes, green fields, 18th-century country dress.')

story('CF', 'TECH_HZ_MOLECULAR_MACHINES', 'NANOCAR_RACE', 'The smallest race',
      'the chemists and physicists of the first molecule-car race',
      'Wikipedia, Nanocar Race (and CNRS announcements): first race at CEMES-CNRS in Toulouse on 28-29 April 2017; '
      'cars of one to three nanometres built from a few tens to hundreds of atoms, propelled step by step by '
      'electrical impulses and electron transfer from the tip of a scanning tunnelling microscope that never touches '
      'them; a track of about 100 nanometres with two bends on gold, cooled to about minus 269 degrees C under '
      'vacuum; the race lasted 36 hours; the Swiss team crossed the finish first. Nobel Prize in Chemistry 2016 for '
      'the design and synthesis of molecular machines, announced in October 2016 (half a year before the race).',
      'Chemists of the %s1_civ_adjective city of %s2_city have entered a car built of a few hundred atoms in a race.',
      'Teams from many countries have come to %s2_city to race cars, each a single molecule of a few hundred atoms, '
      'some with wheels. The track is a polished gold surface one ten-thousandth of a millimetre long, with two '
      'bends, kept close to absolute zero in a vacuum. No driver touches a car: the tip of a microscope nudges it '
      'forward with pulses of electrons, one hop at a time, and the race lasts a day and a half. The first such race '
      'was run in Toulouse in April 2017, half a year after molecular machines won the Nobel Prize in Chemistry.',
      [ev('Give every team a trophy, and the city a holiday.', happyturns=6),
       ev('Fund motors that can run at room temperature.', gold=-3000, spec=(SCIENTIST, 1)),
       ev('Show the race on every screen in the city.', culture=3000)],
      'A microscope image in false colour filling the picture: a golden surface of atoms with a curving race track '
      'marked by tiny flags, two small molecule-cars of linked carbon rings, one with four round wheels; above, the '
      'sharp tip of a scanning microscope glowing. Gold, cobalt blue, a bright white tip.')

# ------------------------------------------------------------------ CM the Mine
story('CM', 'TECH_HZ_FIRE_SETTING', 'FIRE_AND_VINEGAR', 'Fire and vinegar',
      'the road builders of Hannibal\'s army in the Alps',
      'Livy, History of Rome 21.37 (Spillan and Edmonds translation): a rock blocked the descent; they felled trees, '
      'built a huge pile, set it alight when a strong wind rose, poured vinegar on the heated rock to make it crumble '
      'and opened a way through it with iron tools; Polybius, the earlier historian of the crossing, does not mention '
      'it; Appian and Ammianus Marcellinus repeat it (Stanford Archaeolog, Hannibal\'s Engineers and Livy XXI.36-7 on '
      'Burned Rock - Truth or Legend?). Fire-setting in Bronze Age mines: TECH_DRAFT_R8 row (Mitterberg).',
      'The road builders of the %s1_civ_adjective city of %s2_city have broken a cliff with fire.',
      'A wall of rock blocks the only pass above %s2_city, too hard for any pick. The workmen felled trees, stacked '
      'them against the rock face and waited for a wind to fan the blaze. When the stone glowed, they poured vinegar '
      'over it, and it cracked and crumbled, so that iron tools could cut a path along the slope. Miners have broken '
      'hard rock with fire since the Bronze Age. Livy tells that the army of Hannibal opened its way through the Alps '
      'like this, though Polybius, who wrote earlier, says nothing of it.',
      [ev('Open the pass to merchants, for a toll.', gold=80, rgold=40),
       ev('Set a stone at the pass to remember the work.', culture=150),
       ev('Send the workmen home to rest.', happyturns=3)],
      'A narrow mountain pass: a huge rock face glowing red above a great log fire, workmen in tunics pouring jars of '
      'vinegar onto the hot stone in clouds of steam, others waiting with iron picks; snowy peaks behind. Fire '
      'orange, steam white, grey stone.')

story('CM', 'TECH_HZ_OIL_DRILLING', 'DRAKES_FOLLY', 'The colonel\'s folly',
      'the townspeople of Titusville, Pennsylvania',
      'Wikipedia, Edwin Drake and Drake Well: a former railway clerk, express agent and conductor, sent by the Seneca '
      'Oil Company in 1858, given the title Colonel by its president James Townsend to impress the locals; the '
      'locals called the well Drake\'s Folly; he drilled in the manner of salt-well drillers and devised a cast-iron '
      'drive pipe when the hole caved in; the backers gave up in April 1859 and he borrowed to go on; on 27 August '
      '1859 the bit reached 69.5 feet and next morning the driller Billy Smith saw crude oil rising; Drake failed to '
      'patent his invention, lost his savings in speculation in 1863, ended impoverished; Pennsylvania voted him an '
      'annuity of 1,500 dollars in 1872; died 1880.',
      'The well the people of the %s1_civ_adjective city of %s2_city called a folly has struck oil.',
      'For months the townspeople of %s2_city laughed at the man an oil company sent them, a former railway '
      'conductor whose employers called him colonel to impress the locals. He meant to drill for rock oil the way '
      'salt makers drill for brine, and drove an iron pipe down to stop the hole caving in. His backers gave up. Then '
      'one morning his driller looked into the pipe and saw oil rising. Edwin Drake struck oil at Titusville, '
      'Pennsylvania, on 27 August 1859, at 69 and a half feet; he never patented his method and died poor.',
      [ev('Sell rock oil to every lamp maker in the land.', gold=900, rgold=500),
       ev('Vote the colonel a pension now, not when he is old.', gold=-400, culture=600),
       ev('Hire the salt drillers to teach their craft.', spec=(ENGINEER, 1))],
      'A muddy valley in 1859 Pennsylvania: a small wooden derrick and engine house with a steam engine, a bearded '
      'man in a tall hat and a driller in work clothes staring at black oil welling up from an iron pipe into a tub; '
      'townspeople at a fence, some still laughing. Mud brown, raw timber, glossy black oil.')

story('CM', 'TECH_HZ_MERCURY_DISASSEMBLY', 'ARTISTS_CRATERS', 'The craters of the artists',
      'the astronomers and planet miners of the inner Solar System',
      'IAU naming rule for Mercury: craters are named for deceased artists, musicians, painters and authors '
      'recognised as significant for more than 50 years (JHU APL press releases 2008-2012; Network World on the 2012 '
      'list: Bach, Beethoven, Dali, Hugo, Twain); the Rembrandt basin, about 715 km, name approved 27 February 2009 '
      '(NASA Photojournal); Armstrong and Sandberg, Eternity in six hours, Acta Astronautica 89 (2013) 1-13, and '
      'Armstrong\'s plan as summarised by Gizmodo (2012): self-copying machines dismantle Mercury into solar '
      'collectors for a swarm around the Sun. The living researchers are not named in the popup.',
      'The %s1_civ_adjective machines working Mercury for %s2_city have reached the craters named after Bach and Beethoven.',
      'The self-copying machines sent out by %s2_city have stripped the dark plains of Mercury and flung its rock '
      'into orbit to become collectors of sunlight. Now their maps show the next workings: the craters Bach, '
      'Beethoven, Rembrandt and Mark Twain. The craters of Mercury are named for artists, composers and writers, by '
      'the rule of the astronomers\' union, and people are writing in protest. In 2013 two Oxford '
      'researchers argued that such machines could take the whole planet apart for a swarm of collectors around the '
      'Sun.',
      [ev('Map every named crater in full before the machines come.', culture=4000),
       ev('Mine on. The swarm needs every tonne.', gold=6000, rgold=3000),
       ev('Play their music as the last load leaves each crater.', happyturns=6)],
      'The cratered grey surface of Mercury under a huge white Sun: rows of spidery mining robots and a long '
      'mass-driver rail flinging glowing cargo pods into the black sky; in the foreground a crater rim with a small '
      'marker plaque reading BACH. Harsh white light, black sky, grey dust, the plaque in gold.')

# ------------------------------------------------------------------ CW the Wheel
story('CW', 'TECH_HZ_SLEDGES', 'WATER_POURER', 'The man with the water jar',
      'the haulers of the colossus of Djehutihotep',
      'Wall painting in the tomb of Djehutihotep, nomarch of the Hare nome, at Deir el-Bersha, Egypt (about 1900 BC, '
      'Middle Kingdom): 172 men haul a colossal statue on a sledge while a man on its front pours liquid onto the sand '
      '(Live Science and Christian Science Monitor, May 2014); Fall et al., Sliding Friction on Wet and Dry Sand, '
      'Physical Review Letters 112, 175502 (2014), University of Amsterdam: the right amount of water (about 2-5 '
      'percent) roughly halves the pulling force; the pouring had been read as a ritual.',
      'The haulers of the %s1_civ_adjective city of %s2_city move their great stones over sand that one man keeps wet.',
      'The haulers of %s2_city are dragging a stone figure many times the height of a man across the sand on a '
      'wooden sledge, with more than a hundred and seventy men on the ropes. On the front of the sledge stands one '
      'man who does nothing but pour water from a jar onto the sand. People laugh at him, but when he stops, the '
      'sledge sticks. A painting in the tomb of Djehutihotep in Egypt, nearly four thousand years old, shows such a '
      'man; in 2014 physicists in Amsterdam showed that wet sand halves the pull.',
      [ev('Paint the hauling on the wall of the elders\' house.', culture=100),
       ev('Haul stones for the neighbours, for a price.', gold=40, rgold=20),
       ev('Give the water carrier the place of honour at the feast.', happyturns=3)],
      'In the style of an Egyptian tomb painting: a huge seated stone statue lashed to a wooden sledge, long lines of '
      'men hauling on ropes across yellow sand, and one man standing on the front of the sledge pouring water from a '
      'jar onto the sand just ahead of the runners. Ochre sand, white linen, a dark wet patch on the sand.')

story('CW', 'TECH_HZ_TURNPIKE_ROADS', 'REBECCA_GATES', 'Rebecca and her daughters',
      'the farmers of west Wales',
      'Wikipedia, Rebecca Riots: 1839-1843 in west and mid Wales, attacks on tollgates beginning at Efail-wen, '
      'Carmarthenshire, in 1839, often by men dressed as women, called Rebecca after Genesis 24:60 ("let thy seed '
      'possess the gate of those which hate them", King James Version); Thomas Rees (Twm Carnabwth) the accepted leader '
      'of the first protests; a royal commission led to the South Wales Turnpike Trusts Act 1844, which consolidated '
      'the trusts, simplified the rates and halved the toll on lime.',
      'Men dressed as women have smashed the tollgates around the %s1_civ_adjective city of %s2_city by night.',
      'The roads around %s2_city are kept by toll trusts, and a farmer carting lime to his fields pays again at every '
      'gate. Last night a crowd of men in women\'s dresses and bonnets broke down the tollgates and called their '
      'leader Rebecca, after the blessing in Genesis: let thy seed possess the gate of those which hate them. In west '
      'Wales from 1839 to 1843 such Rebeccas smashed gate after gate, until a royal commission merged the trusts and '
      'the toll on lime was halved.',
      [ev('Merge the trusts, and halve the toll on lime.', happy=1),
       ev('Keep the tolls. The roads must be paid for.', gold=600, rgold=300),
       ev('Send a commission to hear the farmers out.', culture=400)],
      'Night on a Welsh country road about 1840: a crowd of burly men wearing long white dresses and bonnets '
      'smashing a wooden five-bar tollgate, their leader on a horse in a long gown, a lantern lighting the toll '
      'keeper\'s small house. Night blue, lantern yellow, white dresses.')

story('CW', 'TECH_HZ_HIGH_SPEED_RAIL', 'NOT_AT_OPENING', 'Not on the platform',
      'the railwaymen who built the first high-speed line',
      'Vaclav Smil, Fifty Years of the Shinkansen, The Asia-Pacific Journal 12/48 (2014): the actual cost reached '
      'about 380 billion yen, almost double the estimate, and the overruns led JNR president Sogo Shinji and '
      'engineering vice-president Shima Hideo to resign in 1963; the line opened on time on 1 October 1964, just '
      'before the Tokyo Olympics. Wikipedia, Shinji Sogo: he kept the estimates deliberately low so that the '
      'government and the World Bank would back it. Johns Hopkins University Press book excerpt (muse.jhu.edu, ISBN '
      '9781421412672): neither Sogo nor Shima attended the ceremony; they watched it on television. Top speed 210 '
      'km/h: TECH_DRAFT_R8 row.',
      'The first high-speed trains of the %s1_civ_adjective city of %s2_city run today, without the man who built the line.',
      'This morning the first high-speed train left %s2_city at more than two hundred kilometres an hour on its own '
      'track, and the whole country watched. The old president of the railways was not on the platform. He had '
      'pushed the line through by telling the government it would cost about half of what it did, and when the '
      'bills came in he resigned, and his chief engineer with him. The two men watched the opening on television. '
      'So it was on 1 October 1964, when the Tokaido Shinkansen opened without Sogo Shinji and Shima Hideo.',
      [ev('Put both their names on the first train.', culture=1200),
       ev('Run extra trains for the crowds.', gold=1200, rgold=600),
       ev('Invite the two old men to ride the train tomorrow.', happyturns=5)],
      'A 1964 railway platform: a sleek white and blue train with a rounded nose departing among cheering crowds '
      'and flags; in the foreground, in a small living room, two elderly men in suits watching it on a black and '
      'white television. Clean white and blue, a warm interior, grey screen glow.')

# ------------------------------------------------------------------ CV the Wing
story('CV', 'TECH_HZ_KITES', 'BURNING_KITE', 'The star that rose again',
      'the soldiers of Silla and General Kim Yu-sin',
      'Samguk Sagi, vol. 41, Biography of Kim Yu-sin part 1 (Korean Wikisource, classical text "nai zao ou ren, bao '
      'huo zai yu feng yuan er yang zhi, ruo shang tian ran"): during the rebellion of Bidam a great star fell on '
      'Wolseong, the rebels said it foretold the defeat of the female ruler; Kim Yu-sin had a figure made, set fire '
      'to it, mounted it on a kite and flew it so that it seemed to rise into the sky, and next day spread word that '
      'the star had gone back up; Wikipedia, Pidam: the rebellion of 647, Queen Seondeok died, Queen Jindeok had '
      'Bidam executed.',
      'A falling star has frightened the %s1_civ_adjective soldiers at %s2_city, and a kite has given them heart again.',
      'Rebels are camped outside %s2_city, and last night a great star fell over the palace. The rebels shout that it '
      'means the end of the ruler, and our own soldiers are afraid. Our general does not argue with the sky. After '
      'dark he has a straw figure set alight, tied to a great kite and flown high, so that it seems the star is '
      'climbing back to heaven, and in the morning he lets the news spread. The Samguk Sagi tells how General Kim '
      'Yu-sin of Silla did this in 647, during the rebellion of Bidam.',
      [ev('Spread the news: the star has returned.', happyturns=5),
       ev('Have the scribes record the night of the rising star.', culture=250),
       ev('Sell silk kites at the victory fair.', gold=150, rgold=100)],
      'Night over a Korean fortress of the 7th century: a large rectangular kite high in the dark sky carrying a '
      'burning straw figure that glows like a rising star, soldiers on the walls looking up and pointing, a general '
      'in armour holding the kite line. Deep night blue, fiery orange light, dark tiled roofs.')

story('CV', 'TECH_HZ_AIRLINES', 'AIRBOAT_TICKET', 'The first seat',
      'the people of St. Petersburg and Tampa, Florida',
      'Wikipedia, St. Petersburg-Tampa Airboat Line: the first scheduled winged airline service in the United States, '
      '1 January 1914 (not the world\'s first: France\'s Compagnie generale transaerienne flew scheduled fixed-wing '
      'passenger services from 22 March 1913, per the same article; review REVIEW_ZE.md); a '
      'Benoist Type XIV flying boat flown by Tony Jannus; the first ticket auctioned for 400 dollars to Abram C. '
      'Pheil, a former mayor of St. Petersburg; about 23 minutes across about 23 miles of Tampa Bay, against about 2 '
      'hours by boat and 4 to 12 by train; 5 dollars one way; last flight 5 May 1914; 1,205 passengers on 172 '
      'flights.',
      'An airline of the %s1_civ_adjective city of %s2_city has flown its first passenger across the bay in 23 minutes.',
      'A flying boat now crosses the bay from %s2_city in twenty-three minutes, where the steamer takes two hours and '
      'the train far longer. The first seat was sold at auction, and a former mayor paid four hundred dollars for '
      'it, to sit in an open wooden hull beside the pilot. So began the St. Petersburg-Tampa '
      'Airboat Line in Florida on 1 January 1914, the first scheduled airline in the United States to fly winged '
      'aircraft; by the end of its '
      'only season it had carried 1,205 passengers.',
      [ev('Sell a seat to anyone with five dollars.', gold=1000, rgold=500),
       ev('Hang the first ticket in the city hall.', culture=1000),
       ev('Train young mechanics to keep the flying boats running.', spec=(ENGINEER, 1))],
      'A sunny Florida bay in 1914: a small open wooden biplane flying boat taking off in a burst of spray, a pilot in '
      'goggles and a passenger in a suit and hat side by side in the open hull; crowds on a pier with flags and a '
      'banner. Turquoise water, white spray, a cream-coloured biplane.',
      coast=True)

story('CV', 'TECH_HZ_IN_SPACE_ASSEMBLY', 'NEVER_EMPTY', 'The house that is never empty',
      'the first crew of the International Space Station',
      'Wikipedia, Expedition 1: the crew docked to the station on 2 November 2000, the beginning of an uninterrupted '
      'human presence on the station which continues as of 2026; Wikipedia, Assembly of the International Space '
      'Station: Zarya launched 20 November 1998, Unity 4 December 1998, more than 40 assembly flights, about 410,000 '
      'kg.',
      'A crew from the %s1_civ_adjective city of %s2_city has moved into a station built piece by piece in orbit.',
      'No rocket could lift it whole. The station above %s2_city is being put together in orbit from modules '
      'launched one by one, joined by robot arms and by builders in spacesuits, and when it is finished it will '
      'weigh more than four hundred tonnes. Today its first crew moved in, and the plan is that it will never again '
      'be empty: before one crew leaves, the next is already aboard. The first crew of the International Space '
      'Station arrived on 2 November 2000, and the station has been lived in without a break ever since.',
      [ev('Hold a feast whenever the station crosses the night sky.', happyturns=6),
       ev('Train more builders for the next station.', spec=(ENGINEER, 1)),
       ev('Broadcast the crew\'s first evening to every home.', culture=2500)],
      'A large station of white cylinders and wide golden solar wings above the curve of the blue Earth; a robot arm '
      'swings a new module into place while two astronauts in white suits guide it; behind a small window, a lit '
      'cabin with a crew at supper. Black space, white and gold, the blue of Earth.')


# ====================================================================================== ORDER
# File order = pacing rank within each era (all four round-8 story batches together, by trigger index): era first,
# then the thread order of the guide's table.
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


def xml_escape(x):
    return x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/ZE/_work/gen_ze.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch ZE (round 8 Crescendo): stories of the threads CL CF CM CW CV (Lens, Flask, Mine, Wheel, Wing), one true episode per trigger, each tied to one round-8 technology. iWeight -1, paced by the PythonCanDo hook %s of batch DA (a story may fire only on its own turn slot within its era: game turn modulo (8 x round-8 stories of the era) == 8 x its rank in the era + 4, rank = trigger index order of the story batches ZD ZE ZF ZG): KEEP THE FILE ORDER. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ZE (round 8 Crescendo): the three choices of each story (city effects on the picked city). Pure XML. %s -->' % gen,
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
           '<!-- Horizons module, batch ZE (round 8 Crescendo): texts of the stories of the threads CL CF CM CW CV. %s -->' % gen,
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % xml_escape(eng), '\t</TEXT>']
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
        problems.append('stories of threads outside ZE: %s' % sorted(set(per_thread) - set(THREADS)))
    for s in STORIES:
        nm = s['name']
        p = TECHS.get(s['tech'])
        if p is None or p['thread'] != s['thread']:
            problems.append('%s: %s is not a technology of thread %s' % (nm, s['tech'], s['thread']))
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
            if e.get('spec') and e['spec'][1] != 1:
                problems.append('%s_%d: more than one free specialist' % (nm, i))
            if (e.get('happyturns') or 0) > 10:
                problems.append('%s_%d: more than 10 festival turns' % (nm, i))
        for x in (s['title'], s['people'], s['source'], s['art']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
            try:
                x.encode('ascii')
            except UnicodeEncodeError:
                problems.append('%s: non-ASCII in a table field' % nm)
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


NOTES_HEAD = '''# Batch ZE - stories of the Lens, the Flask, the Mine, the Wheel and the Wing (round 8 "Crescendo")

Generated by `_work/gen_ze.py` (the one table: every name, number, text, source and art brief); checked by
`_work/verify_ze.py`. Do not hand-edit the XML, the art file or this file. `_work/dupcheck_ze.py` is the read-only
keyword search used to make sure no story is already told in the mod or the pack.

## What it is

15 random event triggers `EVENTTRIGGER_HZ_ZE_E<nn>_<NAME>`, three per thread (CL CF CM CW CV, ROUND8_GUIDE 11), each
with three choices `EVENT_HZ_ZE_E<nn>_<NAME>_1..3` (45 events, 75 text keys). Each tells one true episode of the
thread's craft as if it happened now to the player's people, then says in one sentence where and when it really
happened. Each needs exactly ONE round-8 technology of its thread; `<nn>` is that technology's era number, taken by
the generator from `content\\r8\\TECH_PLAN_R8.tsv` (its round-8 rows, delivered 2026-11-14 23:43; the
draft `content\\r8\\TECH_DRAFT_R8.tsv` is the fall-back and agrees on every era used here). The three stories of a thread lie in three different
eras (early, middle, late).

## Engine pattern (ROUND7_GUIDE "Stories", ROUND8_GUIDE 11; the same as batch ZA, whose engine reading of
`HZ\\engine\\c2c\\Sources` this batch relies on)

* Firing: `iPercentGamesActive 100`, `iWeight -1` (tested every turn outside the random roll, `CvPlayer::doEvents`),
  not recurring (fires once per civilization), `<PythonCanDo>hzCrescendoStoryTurn</PythonCanDo>` - batch DA's
  stateless pacer (`staging\\DA\\Python\\wrappers_DA.py` defines the wrapper; `staging\\DA\\Python\\Contrib\\HzCrescendo.py`
  `storyTurn` / `_stories`, read 2026-11-14: it takes the triggers whose Type has `ZD ZE ZF ZG` after
  `EVENTTRIGGER_HZ_` (`HzCrescendoData.STORY_BATCHES`), parses `<nn>` (`_storyEra`, the same rule as round 7), and
  gives each its slot `8 x rank + 4` in a period of `8 x` round-8 stories of that era, so round-8 stories never share a
  turn with round 7's). A False from PythonCanDo deletes the trigger data at once (`CvPlayer::initTriggeredData`,
  ENGINE_FACTS_R6 C11), so waiting for the slot leaks nothing.
* Window: `AndPreReqs` = the one `TECH_HZ_*`; `ObsoleteTechs` = the gateway two eras later (`TECH_<ERA+2>_LIFESTYLE`,
  Nanotech -> `TECH_GALACTIC_LIFESTYLE`, Transhuman never), as round 7.
* The city: `bPickCity 1` + `iMinPopulation` (Prehistoric 2, Ancient 3, Classical 4, Medieval 5, Renaissance 6,
  Industrial 8, Atomic 10, Information 12, Nanotech and Transhuman 14); `CvPlayer::pickTriggerCity` draws one at
  random among the cities large enough. No building of any kind is required or named - the thread buildings are being
  written at the same time.
* The one story of the sea (the first seat on the airboat line) also needs one `TERRAIN_COAST` plot among the picked
  city's plots (`iNumPlotsRequired 1` + `TerrainsRequired`, no `bOwnPlot`); every trigger has `bShowPlot 0`.
* Choices are city events (`bPickCity 1`), on the picked city: `iGold` (+ `iRandomGold`, same sign,
  `bGameSpeedScale 1`), `iCulture`, `iHappy` +1 (permanent, safe on a trigger that fires once), `iHappyTurns`, one
  `FreeSpecialistCounts` entry (SCIENTIST, ENGINEER). Never `iTechPercent`, `iFood`, `BuildingExtra*`, plot, feature,
  bonus or route changes, buildings, units, follow-ups or Python. The round's new specialists (Envoy, Athlete,
  Warden) are not used (guide 3.3: only their thread authors use them). The Preparedness rule of guide 11 does not
  apply: none of ZE's threads is Bell, Wall, Shadow, Cloud or Home.
* Every trigger has a choice that costs nothing and can always be applied (no gold cost, no culture).
* Magnitudes: round 7's envelope by era (gold gain Prehistoric 60, Ancient 120, Classical 250, Medieval 350,
  Renaissance 1000, Industrial 1800, Atomic 2500, Information 5000, Nanotech 8000, Transhuman 12000; culture 120 ...
  6000), a gold cost at most half the envelope and always paired with a lasting gain, permanent +1 happy, one
  specialist, festival up to 6 turns.

## Art

`art_ZE.tsv`: one `event` row per trigger, id `hz_ze_<name>` = the file name of the trigger's `EventArt`
(`Art/Event_Images/Horizons/hz_ze_<name>.dds`), with a painter's brief.

## Stories (thread, technology, city, choices, people, sources)

'''

NOTES_TAIL = '''

## Decisions

* Which three technologies: one early, one middle, one late in each thread, where a true, datable episode of the
  technology changing somebody's life exists and nobody in the mod or the pack has told it yet. Checked with
  `_work/dupcheck_ze.py` against every game text of the live mod (all modules) and of every staged batch, by keyword
  (e.g. burning mirror, Vestal, Dollond, achromatic, Galileo / Sagan, Avtinas, Gonesse, nanocar, Hannibal / vinegar,
  Titusville / Drake, Mercury craters, Djehutihotep, Rebecca / tollgate, Shinkansen / Sogo, Kim Yu-sin / kite,
  airboat / Tampa, Expedition 1). Rejected because the pack already tells them: Cayley's coachman (saga Flight, SA
  C4), the Chinese kites of Mozi and Lu Ban (SA C1), the Pale Blue Dot (Cosmic Perspective quote, Overview Institute
  of FW), caesium from the Durkheim spa water (live Caesium Mine pedia).
* Living people are not named (the nanocar teams, the Oxford researchers of 2013, the Galileo co-authors other than
  Carl Sagan); institutions and the dead are.
* Every popup tells the story as happening now in the picked city and closes with one sentence of the real history.
  Late or doubtful accounts are marked: Hannibal's vinegar ("Livy tells ... Polybius says nothing of it"), Kim
  Yu-sin's kite ("the Samguk Sagi tells"), the House of Avtinas ("the Talmud tells"), the judge's words in the
  Dollond case (the judge is not named, see Doubts).
* The incense story follows the Talmud's own telling, respectfully: the family's secret, their modesty, their
  restored wages - nothing is added.
* Future stories: Exo-Earth Imaging (the planet finder is tested on Earth, closing on the Galileo fly-by of 1990),
  Molecular Machines (closing on the 2017 race), Mercury Disassembly (the crater names are real IAU names; the
  machines are the 2013 proposal), In-Space Assembly (closing on the ISS, lived in since 2 November 2000).

## Doubts

* Dollond: Hutton's dictionary gives the remark to Lord Mansfield at a trial in Westminster Hall; other accounts put
  it in Watkin v. Dollond (1766) before Lord Camden. The popup says only "the judge said" and paraphrases.
* Shinkansen: Smil and the JHU Press excerpt agree that Sogo and Shima were absent and watched on television; that
  they were "not invited" rests on one railway website, so the popup does not say it.
* Djehutihotep: the size of the statue (often given as about 7 m) is not used; the popup says "many times the height
  of a man" and "more than a hundred and seventy men" (172 in the painting). That the water halves the pull is the
  Amsterdam physicists' result for the right amount of water.
* Gonesse: a government notice to reassure villagers after the landing is mentioned by one source without its text;
  it is left out. "Three quarters of an hour" = the 45 minutes of every source.
* Drake: "69 and a half feet" is the depth reached on 27 August; the oil was seen the next morning.
* Mercury: the claim that the machines "could take the whole planet apart" is the 2013 paper's; its time scale (a
  few decades) comes from a secondary summary and is not used.
* Pacing: the rank order inside an era depends on module load order (ZD before ZE before ZF before ZG if loaded
  alphabetically). Nothing in this batch depends on that order.

## Validator (`HZ\\tools\\hz_validate.py staging\\ZE`, 2026-11-14)

`ERRORS: 30   WARNINGS: 0`, all of the two kinds the brief says to list and pass:
* 15 x `unknown tech TECH_HZ_<...> in <AndPreReqs/PrereqTech>` - the round-8 technologies of the plan (the weave
  emits them later).
* 15 x `Python function hzCrescendoStoryTurn (in <PythonCanDo>) is neither in the mod's CvRandomEventInterface.py nor
  added by a staged core-patch script` - batch DA defines the wrapper in `staging\\DA\\Python\\wrappers_DA.py`; the
  validator only knows core-patch scripts (round 7's `apply_core_patch_tx.py` pattern). `verify_ze.py` checks the
  wrapper, `HzCrescendo.storyTurn` and `ZE` in `HzCrescendoData.STORY_BATCHES` directly. For DA / the tools engineer.

`content\\r8\\research\\coordinator\\names_r8.py --batch ZE`: 0 clashes; the 15 story titles: all free.
'''


def write_notes():
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(NOTES_HEAD + table() + '\n' + NOTES_TAIL)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    print('technology source: %s' % ', '.join(sorted(set(TECHS[s['tech']]['src'] for s in STORIES))))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
