# -*- coding: utf-8 -*-
"""gen_zf.py - single source of truth for Horizons batch ZF (round 8 "Crescendo": stories of the threads CD Seal,
CH Shadow, CR Wall, CU Bell, CP Altar).

15 true stories (random event triggers, three choices each), three per thread, each tied to ONE round-8 technology of
the thread and spread over three eras of the thread.  Writes, relative to the batch folder (the parent of _work):
    Modules/Horizons/Horizons_ZF_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_ZF_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_ZF_CIV4GameText.xml
    art_ZF.tsv, notes_ZF.md

Pattern: staging/ZA/_work/gen_za.py (round 7), with the round-8 rules of ROUND8_GUIDE.md section 11:
  * Type EVENTTRIGGER_HZ_ZF_E<nn>_<NAME>, choices EVENT_HZ_ZF_E<nn>_<NAME>_1..3, <nn> = era number of the technology
    (read from content/r8/TECH_PLAN_R8.tsv round-8 rows, or TECH_DRAFT_R8.tsv while the plan has none; never typed);
  * iWeight -1, PythonCanDo hzCrescendoStoryTurn (batch DA's stateless pacer), not recurring, iPercentGamesActive 100;
  * AndPreReqs = exactly the one TECH_HZ_* technology; ObsoleteTechs = the gateway two eras later (none for the last
    two eras);
  * bPickCity 1 + iMinPopulation by era; stories of the sea also need a coast plot among the picked city's plots;
    no building of any kind is required;
  * every choice is a city event (bPickCity 1) on the picked city: gold, culture, permanent +1 happy / health,
    festival turns, one free specialist; one choice costs nothing and is always applicable; never iTechPercent.
  * PREPAREDNESS (guide 11, coordinator's go-ahead for at most four Bell / Wall / Shadow stories): in a "prep" story
    the same outcome is offered twice - once free for a prepared city (EventInfo PythonCanDo hzCrescendoPrepared,
    batch DA's wrapper over PROPERTY_HZ_PREPAREDNESS) and once at a gold price for any city; the third choice is
    the free one.  Behind USE_PREPAREDNESS: when False the gated choice is replaced by the story's `alt` choice.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_zf.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R8 = os.path.join(HZ, 'content', 'r8')
PLAN = os.path.join(R8, 'TECH_PLAN_R8.tsv')
DRAFT = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
BATCH = 'ZF'
THREADS = ['CD', 'CH', 'CR', 'CU', 'CP']
THREAD_NAMES = {'CD': 'the Seal', 'CH': 'the Shadow', 'CR': 'the Wall', 'CU': 'the Bell', 'CP': 'the Altar'}
PREP_THREADS = ('CH', 'CR', 'CU')   # guide 11 / the coordinator: Shadow, Wall and Bell stories may use Preparedness
PREP_MAX = 4
USE_PREPAREDNESS = True             # off together with batch YP / DA's wrapper (guide 3.4)
PREP_HOOK = 'hzCrescendoPrepared'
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
# The picked city: drawn among the player's cities with at least this many citizens (by era number) - as ZA.
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Envelope per era number (ZA's, from the round-4 QA envelope).  A gold COST is at most half the era's gain.
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
CULTURE_MAX = {0: 120, 1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 4000, 9: 6000, 10: 6000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, DOCTOR, SPY = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER',
    'SPECIALIST_DOCTOR', 'SPECIALIST_SPY')


def era_index(s):
    s = (s or '').strip().upper()
    if s.startswith('C2C_ERA_'):
        s = s[len('C2C_ERA_'):]
    if s == 'GALACTIC':
        s = 'STELLAR'
    return ERAS.index(s)


def read_techs():
    """Round-8 technologies of the plan (rows with round 8); the draft for any not yet in the plan."""
    out = {}
    if os.path.isfile(DRAFT):
        with open(DRAFT, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                if r.get('type'):
                    out[r['type'].strip()] = dict(thread=r['thread'].strip(), era=r['era'], src='draft')
    if os.path.isfile(PLAN):
        with open(PLAN, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                if r.get('type') and (r.get('round') or '').strip() == '8':
                    out[r['type'].strip()] = dict(thread=r['thread'].strip(), era=r['era'], src='plan')
    return out


TECHS = read_techs()
STORIES = []


def ev(desc, **fx):
    """One choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled; gold < 0 = a cost), culture (city),
    happy, health (permanent +1, city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the
    city); ready=True = offered only to a prepared city (PythonCanDo hzCrescendoPrepared).  No effect = free choice."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, events, art, coast=False, alt=None):
    t = TECHS[tech]
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=era_index(t['era']), title=title, people=people,
                        source=source, news=news, text=text, events=events, art=art, coast=coast, alt=alt))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ CD the Seal
story('CD', 'TECH_HZ_PROVINCIAL_ADMINISTRATION', 'NICOMEDIA_FIRE', 'The fire brigade the emperor refused',
      'Pliny the Younger, governor of Bithynia, and the emperor Trajan',
      'Pliny the Younger, Letters 10.33 and 10.34 (about AD 111; attalus.org translation of Book 10): a fire at '
      'Nicomedia destroyed many private houses and two public buildings, helped by the wind and by bystanders who did '
      'nothing; there was not a single public fire engine or bucket in the place; Pliny asked whether a guild of about '
      '150 firemen might be formed; Trajan refused, because the province and cities like Nicomedia were the prey of '
      'factions and such associations soon became political clubs, and told him to provide equipment and have owners '
      'and the gathering crowd use it.',
      'The governor of the %s1_civ_adjective province of %s2_city asks leave to found a fire brigade, and the ruler says no.',
      'A great fire has swept through %s2_city, the capital of one of our provinces. The wind drove it, the citizens '
      'stood and watched, and in the whole city there was not one public fire pump or bucket. Our governor writes to '
      'ask leave to form a guild of a hundred and fifty firemen. The answer comes back: no. Such guilds turn into '
      'political clubs; give the householders buckets instead. So the emperor Trajan answered Pliny the Younger, '
      'governor of Bithynia, after the fire at Nicomedia.',
      [ev('Let the governor found his fire brigade after all.', gold=-100, happy=1),
       ev('Send buckets and pumps, and no guild.'),
       ev('Rebuild the burnt public halls in stone.', culture=250)],
      'A Roman provincial city at night in the 2nd century AD: fire racing through tiled roofs and a colonnaded public '
      'hall while citizens stand and watch; in the foreground a governor in a toga writes a letter on a wax tablet by '
      'lamplight, one leather bucket at his feet. Orange fire, dark blue night, white marble.')

story('CD', 'TECH_HZ_RESIDENT_EMBASSIES', 'ENVOY_REFUSED', 'The envoy who could not stay',
      'Lord Macartney\'s embassy and the Qianlong Emperor',
      'Wikipedia, Macartney Embassy: the embassy reached Beijing on 21 August 1793 and was received by the Qianlong '
      'Emperor at Chengde on 14 September 1793, Macartney kneeling on one knee instead of performing the kowtow; its '
      'gifts included a planetarium that took 18 days to assemble, clocks and telescopes; it asked for a permanent '
      'embassy in Beijing, new ports and a small island, and all were refused. The emperor\'s edict to George III '
      '(1793; E. Backhouse and J. O. P. Bland translation, 1914, Fordham Internet Modern History Sourcebook) calls a '
      'permanent envoy at court contrary to all usage of the dynasty and says the empire possesses all things; the '
      'popup paraphrases and does not quote the translation.',
      'A great empire has refused to let a %s1_civ_adjective envoy from %s2_city live at its court.',
      'Our envoy from %s2_city crossed half the world with a ship full of gifts: clocks, telescopes, a planetarium that '
      'took his craftsmen eighteen days to assemble. He asked one thing above all, leave to stay at the emperor\'s court '
      'as our permanent ambassador, as envoys now live in every capital of our own part of the world. The answer was '
      'courteous and final: a foreigner living at court was against every custom of the dynasty, and the empire '
      'already had all things. So the Qianlong Emperor answered Lord Macartney in 1793.',
      [ev('Show the returned gifts in the city museum.', culture=600),
       ev('Trade at the one open port, on their terms.', gold=500, rgold=300),
       ev('Thank the envoy, and let the matter rest.')],
      'An 18th-century imperial audience tent in a park at Chengde: a British envoy in a dark velvet court suit kneeling '
      'on one knee before an elderly emperor on a raised throne; behind him servants carry European gifts, a brass '
      'planetarium, telescopes and clocks. Imperial yellow, red lacquer, the envoy\'s dark coat.')

story('CD', 'TECH_HZ_COMMONS_GOVERNANCE', 'ALPINE_RULE', 'The rule from the Alps',
      'settlers sharing the ice of a lunar crater; the villagers of Toerbel in the Valais',
      'Robert McC. Netting, Balancing on an Alp (1981): a regulation of Toerbel (Valais, Switzerland) of 1517 forbade '
      'anyone to send more cows to the alp than he could feed through the winter (secondary: Springer chapter '
      '10.1007/978-3-030-16361-7_4; cited in Elinor Ostrom, Governing the Commons, 1990, ch. 3); Ostrom studied Toerbel '
      'and shared the 2009 Sveriges Riksbank Prize in Economic Sciences in Memory of Alfred Nobel for her work on '
      'commons governed by their users (houseofswitzerland.org, The Swiss village that changed ecology - twice); the '
      'popup says "the Nobel memorial prize in economics", as batch VB\'s Peer Production pedia does. Water ice in the '
      'shadowed craters of the lunar poles is the round\'s hard-SF framing.',
      'The %s1_civ_adjective settlers of %s2_city have agreed among themselves how to share the ice of their crater.',
      'The ice in the dark crater beside %s2_city is all the water the settlement has, and every company wants it '
      'first. So the settlers sat together and wrote their own rule: nobody '
      'may take more ice in a year than it can recycle, every take is metered, and the users keep the meters themselves. '
      'The villagers of Toerbel in the Swiss Alps wrote down a rule like it in 1517: no one may send more cows to the '
      'summer pasture than he can feed through the winter. Elinor Ostrom, who studied such village rules, won the Nobel '
      'memorial prize in economics in 2009.',
      [ev('Send the rule home as a model for every settlement.', culture=3000),
       ev('Let the miners sell the ice they save.', gold=3000, rgold=1500),
       ev('Choose the meter keepers by lot every year.', happy=1)],
      'A lunar settlement at the rim of a dark polar crater: pressurised domes lit by low sunlight, ice-mining rovers at '
      'the edge of the black shadow; through a big window of a common hall, settlers in work suits sit round one table '
      'and sign a short charter. Grey dust, black shadow, warm hall lights.')

# ------------------------------------------------------------------ CH the Shadow
story('CH', 'TECH_HZ_SPYCRAFT', 'BLANK_TABLET', 'The blank tablet',
      'Demaratus, exiled king of Sparta at the Persian court, and Gorgo of Sparta',
      'Herodotus, Histories 7.239: Demaratus, an exiled Spartan king living at the Persian court, learned of Xerxes\' '
      'plan against Greece; he scraped the wax off a folding wooden tablet, wrote the news on the wood and covered it '
      'with wax again; at Sparta nobody could make sense of the blank tablet until Gorgo, daughter of Cleomenes and wife '
      'of Leonidas, told them to scrape off the wax; Herodotus is unsure whether Demaratus acted from goodwill or '
      'gloating (Wikipedia, Gorgo, Queen of Sparta, citing Perseus).',
      'A blank writing tablet sent to the %s1_civ_adjective city of %s2_city has turned out to carry a warning.',
      'A traveller has brought the council of %s2_city a folding writing tablet from an exile who lives at a foreign '
      'king\'s court. The wax is smooth and empty, and the councillors turn it over and over. Then a young woman of the '
      'royal household tells them to scrape the wax away. Underneath, cut into the bare wood, is the news that the king '
      'is gathering an army against us. Herodotus tells how the exiled king Demaratus warned Sparta so, and how Gorgo, '
      'the daughter of King Cleomenes, guessed the secret.',
      [ev('Put her in charge of every message from abroad.', spec=(SPY, 1)),
       ev('Tell the story at the festival, without the exile\'s name.', culture=200),
       ev('Burn the tablet, and trust no exile.')],
      'An ancient Greek room with a stone floor: a young Spartan woman in a plain woollen dress scrapes the wax from a '
      'wooden folding tablet with a bronze stylus, revealing letters cut in the wood beneath, while puzzled bearded '
      'elders in red cloaks look on. Honey-coloured wax, pale wood, Spartan red.')

story('CH', 'TECH_HZ_CRYPTANALYSIS', 'LETTER_SENT_BACK', 'The letter sent back',
      'Antoine Rossignol and the besieged town of Realmont',
      'Wikipedia, Antoine Rossignol and Rossignols; ARCSI bulletins (arcsi.fr): the Prince of Conde, besieging the '
      'Huguenot town of Realmont, intercepted a letter in cipher leaving it; the young Antoine Rossignol deciphered it '
      'quickly: the town was almost out of ammunition and asked its allies for help; Conde sent the deciphered letter '
      'back into the town, which surrendered at once. Sources give 1626, 1627 or April 1628 for the siege, so the popup '
      'says "in the 1620s". Rossignol later served Richelieu and Louis XIV (the Great Cipher).',
      'A young mathematician of the %s1_civ_adjective city of %s2_city has read a besieged town\'s secret letter.',
      'Our army has lain for weeks before a rebel town when the guards catch a messenger slipping out with a letter in '
      'cipher. Nobody can read it, until a young mathematics teacher from %s2_city asks to try. By morning he has it: '
      'the town is almost out of powder and begs its friends for help. The general sends the letter back into the town, '
      'neatly deciphered, and the gates open the same day. So the young Antoine Rossignol read a letter from besieged '
      'Realmont in the 1620s, and the town surrendered.',
      [ev('Give him a post and a pension in a cipher office.', gold=-150, spec=(SPY, 1)),
       ev('Let the townspeople go home in peace.', happy=1),
       ev('Teach his method to every clerk.', culture=250)],
      'A 17th-century French army camp before a small walled town: in a tent by candlelight a young man in a plain black '
      'doublet bends over a letter covered in columns of cipher numbers, writing the plain words beneath; a general in '
      'a breastplate waits at the tent door. Candle gold, ink black, the town walls blue-grey at dawn.')

story('CH', 'TECH_HZ_POST_QUANTUM_CRYPTOGRAPHY', 'BROKEN_IN_AN_HOUR', 'Broken in an hour',
      'the cryptographers of a standards contest',
      'Wikipedia, Supersingular isogeny key exchange: in July 2022 an efficient key-recovery attack broke SIKE, a '
      'submission to the NIST post-quantum standards process that was still in the contest; SIKEp434 fell in about an '
      'hour on a single-core computer, and the attack needs no quantum computer. NIST published its first quantum-safe '
      'standards, FIPS 203, 204 and 205, in August 2024 (TECH_DRAFT_R8 row). The two living mathematicians who found '
      'the attack are not named.',
      'The %s1_civ_adjective code makers of %s2_city have seen a quantum-safe cipher broken in an hour on an ordinary computer.',
      'For years the code makers of %s2_city have run a contest for ciphers that even a quantum computer could not '
      'break, and a handful of finalists have survived every attack. Now two mathematicians have broken one of them, '
      'not with a quantum machine but on a single core of an ordinary computer, in about an hour. The judges are shaken, '
      'and glad: better now than after the cipher guarded every secret. In 2022 the candidate cipher SIKE fell this '
      'way, and in 2024 the first quantum-safe standards were published.',
      [ev('Give the breakers the prize and a laboratory of their own.', gold=-3000, spec=(SCIENTIST, 1)),
       ev('Publish the attack for every code maker to learn from.', culture=3000),
       ev('Move the city\'s secrets to the surviving ciphers, quietly.')],
      'A modern cryptography laboratory at night: a whiteboard covered in curve diagrams and arrows, one ordinary laptop '
      'on a table showing a finished progress bar and a recovered key, two coffee cups beside it, a framed contest '
      'certificate on the wall. Cool white light, dark room, one green line on the screen.')

# ------------------------------------------------------------------ CR the Wall
story('CR', 'TECH_HZ_FORTIFICATION', 'WALK_THE_WALL', 'Walk the wall',
      'the builders of Uruk in the Epic of Gilgamesh',
      'Epic of Gilgamesh, Standard Babylonian version (Britannica: the twelve tablets begin and end at the walls of '
      'Uruk): tablet I opens, and the story of tablet XI closes, with the invitation to go up on the wall of Uruk, walk '
      'it, examine its foundation and its brickwork of fired brick, whose plan the Seven Sages laid out; at the end '
      'Gilgamesh, back from his failed search for immortality, says this to the boatman Urshanabi (translations differ '
      'in wording: burnt, baked or kiln-fired brick; the popup paraphrases). The wall of Uruk, about 9 km long, is '
      'attributed to Gilgamesh (TECH_DRAFT_R8 row).',
      'The people of the %s1_civ_adjective city of %s2_city have finished a wall of fired brick around the whole town.',
      'The new wall of %s2_city runs all the way round the town, of fired brick on stone foundations, with towers along '
      'it and gates that close at night. The king who began it went far away to seek a life that would never end, and '
      'came home with nothing. Now he takes the old boatman who ferried him up onto the wall, and tells him to walk it '
      'and look at the brickwork: this is what lasts. The Epic of Gilgamesh ends just so, on the wall of Uruk.',
      [ev('Carve the king\'s story on a stone beside the gate.', culture=150),
       ev('Charge a toll at every gate.', gold=80, rgold=40),
       ev('Walk the wall together at every new year.', happyturns=5)],
      'A Sumerian city wall of mud brick and fired brick with square towers at sunset, the Euphrates plain and palm '
      'groves beyond; on top of the wall a bearded king in a fringed robe walks with an old boatman who carries a punt '
      'pole, pointing down at the brickwork. Warm ochre brick, gold light, green palms.')

story('CR', 'TECH_HZ_BASTION_FORTIFICATION', 'EMPTY_STAR', 'The star nobody wanted',
      'the Venetian Republic and the settlers of Palmanova',
      'Wikipedia, Palmanova (quoting Edward Muir): founded by the Venetian Republic on 7 October 1593, designed by '
      'Vincenzo Scamozzi with advice from Giulio Savorgnan, a star of nine bastions with a hexagonal central square; it '
      'was supposed to be inhabited by self-sustaining merchants, craftsmen and farmers, but no one chose to move there, '
      'and by 1622 Venice was forced to pardon criminals and offer them free building lots and materials.',
      'The %s1_civ_adjective star fortress of %s2_city is finished, and nobody wants to live in it.',
      'The new fortress town of %s2_city is a perfect star of nine bastions, laid out with compass and rule, its streets '
      'running straight from the gates to a great six-sided square. No cannon could take it. But the merchants, '
      'craftsmen and farmers it was built for will not come: it is a garrison town in the middle of the fields. The '
      'Republic of Venice built Palmanova so in 1593, and by 1622 it was pardoning criminals and giving them free '
      'building plots to settle there.',
      [ev('Pardon prisoners who will settle, and give them plots.', gold=-400, spec=(ENGINEER, 1)),
       ev('Print the plan. Every prince will want a copy.', culture=600),
       ev('Leave it to the soldiers. It was built for them.')],
      'An aerial view of a late-16th-century Venetian star fortress on a flat green plain: nine pointed bastions, a moat, '
      'straight streets running to a hexagonal central square with only a few houses and many empty plots, soldiers '
      'drilling on the empty square. Green fields, pale stone, a few red roofs.')

story('CR', 'TECH_HZ_DIRECTED_ENERGY_DEFLECTION', 'SHORT_NOTICE', 'A comet at short notice',
      'the planetary guard of a Transhuman city; the Mars orbiter teams of 2014',
      'Wikipedia, C/2013 A1 (Siding Spring): discovered on 3 January 2013 at Siding Spring Observatory; passed Mars on '
      '19 October 2014 at about 140,500 km (about a third of the Earth-Moon distance of 384,400 km); NASA placed its '
      'Mars orbiters on the far side of the planet at the time of greatest risk; nucleus about 0.4-0.7 km. Laser '
      'ablation of an asteroid or comet surface to push it aside: DE-STAR (2013) and NASA NIAC studies (TECH_DRAFT_R8 '
      'row). The laser array in the popup is the round\'s hard-SF framing.',
      'Astronomers of the %s1_civ_adjective city of %s2_city have found a comet that will pass close to us in under two years.',
      'The sky survey of %s2_city has found a comet falling in from the edge of the Solar System. In less than two '
      'years it will pass closer than any comet in memory, too soon for a probe to reach it and ram it aside. Our '
      'orbital lasers can boil its ice so that the jets nudge it away, and every satellite can hide behind the planet '
      'while its dust goes by. In October 2014 the comet Siding Spring, found less than two years before, passed Mars '
      'at a third of the Moon\'s distance from the Earth, and the Mars orbiters hid behind the planet.',
      [ev('Prepared city: the laser crews have drilled for this. Fire.', happy=1, ready=True),
       ev('Pay whatever it takes to fire the lasers in time.', gold=-5000, happy=1),
       ev('Hide the satellites behind the planet, and watch the show.', happyturns=6)],
      'Space above a blue and white Earth: a glowing comet with a long dusty tail coming in from the dark; from a ring of '
      'mirror satellites faint violet beams converge on the comet nucleus, raising bright jets of vapour from it; small '
      'satellites tucked into the planet\'s shadow. Black space, violet beams, white comet glow.',
      alt=ev('Publish the comet\'s path for every observatory.', culture=4000))

# ------------------------------------------------------------------ CU the Bell
story('CU', 'TECH_HZ_QUARANTINE', 'THIRTY_DAYS', 'Thirty days on the island',
      'the Great Council of Ragusa (Dubrovnik) and the ship masters of the Adriatic',
      'Decree of the Great Council of Ragusa of 27 July 1377, Veniens de locis pestiferis non intret Ragusium vel '
      'districtum (Liber viridis, cap. 49; Dubrovnik State Archives inventory HR-DADU-107): those coming from plague '
      'areas may not enter the city or its district unless they first spend a month on the islet of Mrkan or in the '
      'town of Cavtat; the wait was called the trentino; in 1448 the Venetian Senate lengthened it to 40 days, whence '
      'quarantine (Wikipedia, Quarantine; Wikipedia, Lazzarettos of Dubrovnik).',
      'The council of the %s1_civ_adjective port of %s2_city has ordered everyone from a plague port to wait thirty days.',
      'A merchant ship has come into %s2_city from a port where the plague is raging, and its master wants to unload at '
      'once. The council has made a new law: nobody from a plague town may enter the city until he has waited a month '
      'on the little island outside the harbour, or in the town down the coast, to see whether the sickness shows. The '
      'merchants grumble at the delay. The Great Council of Ragusa, today Dubrovnik, made this law on 27 July 1377; '
      'Venice later stretched the wait to forty days, a quarantine.',
      [ev('Prepared city: the island lazaretto is ready. Send them there.', health=1, ready=True),
       ev('Build huts and a well on the island for the waiting crews.', gold=-150, health=1),
       ev('Turn the ship away to some other port.')],
      'A walled medieval Adriatic port of pale stone at the foot of a bare mountain; at the harbour mouth a small rocky '
      'islet with a few stone huts where a merchant ship lies at anchor, and officials in a rowing boat keep their '
      'distance. Turquoise sea, white stone, terracotta roofs.',
      coast=True,
      alt=ev('Make the merchants pay a small fee for every day of waiting.', gold=200, rgold=100))

story('CU', 'TECH_HZ_SEA_RESCUE', 'CALLING_ALL_STATIONS', 'Calling all stations',
      'Jack Binns, wireless operator of the liner Republic, and the passengers of two ships',
      'Wikipedia, RMS Republic (1903): in thick fog off Nantucket early on 23 January 1909 the liner Republic was rammed '
      'by the Florida; the Marconi operator sent the distress call CQD; the White Star liner Baltic found the drifting '
      'ship that evening and took aboard the people of both ships; the rescue saved around 1,500 lives and was the first '
      'major marine rescue made possible by radio; six people died in the collision itself. Wikipedia, Jack Binns '
      '(wireless operator), 1884-1959: the set was damaged in the collision and flooding cut the ship\'s power; he '
      'repaired it, reached the shore station at Siasconset on Nantucket, and was given a ticker-tape parade in New York.',
      'A wireless call from a sinking ship off the %s1_civ_adjective port of %s2_city has brought help through the fog.',
      'In thick fog off %s2_city two passenger ships have collided, and one of them is slowly filling with water. The '
      'crash wrecked its wireless set and the flooding cut the power, but the young operator mended it and sent the '
      'distress call over and over, until a shore station answered and ships far out of sight turned towards him. By '
      'evening a great liner had found them in the fog and taken aboard the people of both ships. So Jack Binns of the '
      'Republic called for help off Nantucket on 23 January 1909, the first great rescue made by wireless.',
      [ev('Prepared city: the lifeboat crews are standing by. Launch them.', happy=1, ready=True),
       ev('Hire every tug and fishing boat in the harbour.', gold=-1000, happy=1),
       ev('Give the wireless operator a parade.', happyturns=6)],
      'A foggy grey sea in 1909: a black-hulled passenger liner listing badly, lifeboats being lowered; in the '
      'foreground a young wireless operator in a uniform jacket at a brass Morse key in a cabin whose wall has been torn '
      'open to the fog, a small spark at the key. Fog grey, black hulls, warm cabin lamp.',
      coast=True,
      alt=ev('Train a wireless operator for every ship in the harbour.', gold=-800, spec=(ENGINEER, 1)))

story('CU', 'TECH_HZ_CIVILIZATIONAL_REFUGES', 'NOT_ONE_PICTURE', 'Not one picture shall leave',
      'the keepers of a national gallery; the National Gallery, London, and its paintings at Manod, 1941-1945',
      'National Gallery, Safeguarding national treasures (nationalgallery.org.uk/exhibitions/past/ng-stories): about '
      '2,000 paintings were evacuated to sites in England and Wales by 3 September 1939; the director Kenneth Clark '
      'considered sending them all to Canada, and Churchill declared "Hide them in caves and cellars, but not one '
      'picture shall leave this island." (dated 1940 on the Gallery\'s page Manod: the nation\'s treasure caves, 2018); '
      'Manod, a disused slate mine in Snowdonia, chosen after a survey of tunnels, caves and mines; the entrance was '
      'widened with explosives so the largest paintings could pass; rooms were built inside to control temperature and '
      'humidity, with a conservation studio and narrow railway tracks between the caves. Museums Association, Museums '
      'Journal, December 2025: the collection was reunited there by summer 1941 in several small brick bungalows built '
      'inside the caverns, and all had left by the end of 1945. Not told anywhere else in the pack (every GameText '
      'searched for Manod, National Gallery, slate quarry, not one picture, caves and cellars).',
      'The %s1_civ_adjective treasures of %s2_city are going underground, into a mountain, for as long as the danger lasts.',
      'With war in the skies, the paintings of %s2_city are going underground. The keepers chose a disused slate mine far '
      'up in the mountains. Engineers blasted the entrance wider so the biggest canvases could pass, and small brick '
      'houses were built inside the caverns to hold the warmth and damp of the air steady. Some wanted to ship '
      'everything across the ocean instead. The answer came back: hide them in caves and cellars, but not one picture '
      'shall leave this island. So Churchill answered in 1940, and the National Gallery\'s paintings spent the rest of '
      'the war in the Manod quarry in Wales.',
      [ev('Bring one picture back to the city each month for all to see.', culture=3000),
       ev('Build a conservation studio beside the caverns.', gold=-3000, spec=(ARTIST, 1)),
       ev('Seal the entrance, and keep the place a secret.')],
      'A vast dark slate cavern inside a mountain lit by electric lamps: a small brick bungalow built inside the cave, a '
      'narrow railway track running to its door, and workers in overalls wheeling a huge crated painting on a trolley; '
      'one uncrated old-master portrait in a gilt frame leans against the slate wall. Slate blue-grey, warm lamplight, '
      'gilt.')

# ------------------------------------------------------------------ CP the Altar
story('CP', 'TECH_HZ_ASCETICISM', 'OUT_OF_MY_SUNLIGHT', 'Out of my sunlight',
      'Diogenes of Sinope and the young Alexander',
      'Plutarch, Life of Alexander 14: at Corinth (in the Craneum) Alexander found Diogenes lying in the sun and asked '
      'whether he wanted anything; Diogenes answered "stand a little out of my sun", and Alexander said that if he were '
      'not Alexander he would be Diogenes; Diogenes Laertius 6.38 ("stand out of my light"), 6.37 (he threw away his cup '
      'when he saw a child drinking from his hands) and 6.23 (he lived in a large jar). The meeting may not be '
      'historical (Wikipedia, Alexander and Diogenes), so the popup says "Plutarch tells".',
      'The young king of the %s1_civ_adjective people has visited a beggar philosopher in %s2_city and been sent away.',
      'A philosopher in %s2_city owns nothing but a cloak, a staff and a bag, and sleeps in a big clay jar. He even '
      'threw away his cup when he saw a boy drink from his hands. Today the young king came to see him, found him lying '
      'in the sun, and asked whether there was anything he wanted. Yes, said the philosopher: stand a little out of my '
      'sunlight. Plutarch tells this of Diogenes and Alexander at Corinth, and that the king said afterwards: if I were '
      'not Alexander, I would be Diogenes.',
      [ev('Stand out of his sunlight, and leave him be.'),
       ev('Ask him to teach the young what a person truly needs.', spec=(PRIEST, 1)),
       ev('Repeat his answer in every market.', culture=150)],
      'A sunny ancient Greek square: an old bearded man in a ragged cloak lying beside a large clay storage jar on its '
      'side, shading his eyes and waving away a young king in a purple cloak and gold diadem whose shadow falls across '
      'him; courtiers stare. Bright sunlight, terracotta jar, royal purple.')

story('CP', 'TECH_HZ_TOLERATION', 'THURSDAY_DEBATES', 'The Thursday debates',
      'the emperor Akbar and the scholars of the Ibadat Khana',
      'Wikipedia, Ibadat Khana: a meeting house built in 1575 by the Mughal emperor Akbar at Fatehpur Sikri for '
      'Thursday-evening discussions between religious leaders; Badauni (Muntakhab-ut-Tawarikh, as cited in the Journal '
      'of Historical Studies, Bahauddin Zakariya University) describes the first debates among Muslim scholars as full '
      'of antagonism and rivalry; from about 1578 the hall was opened to Hindus, Jains, Zoroastrians, Christians '
      '(the Jesuits arrived in 1580) and others; the discussions led many to conclude that all religions lead to the '
      'same goal.',
      'The ruler of the %s1_civ_adjective people has opened a debating hall at %s2_city to scholars of every faith.',
      'Every Thursday evening the ruler sits in a new hall at %s2_city and listens while scholars argue about God. At '
      'first only the learned of one faith were invited, and they quarrelled so bitterly over rank and doctrine that '
      'the ruler grew tired of them. Now he has opened the doors to all: Brahmins, Jain monks, Zoroastrian priests, '
      'visiting Jesuits. They still argue, but they listen too. The Mughal emperor Akbar built such a house of worship '
      'at Fatehpur Sikri in 1575, and in time opened it to every faith.',
      [ev('Let every faith build its house of prayer in the city.', happy=1),
       ev('Have the debates written down and translated.', culture=600),
       ev('Invite scholars from far away, whatever the journey costs.', gold=-400, spec=(PRIEST, 1))],
      'A red sandstone Mughal hall at night lit by many lamps: an emperor in a white robe and turban seated on a low '
      'platform in the centre, around him on carpets scholars of many faiths in their own dress, a mullah, a Brahmin, a '
      'Jain monk in white, two Jesuits in black, arguing with raised hands. Red sandstone, lamp gold, white and saffron.')

story('CP', 'TECH_HZ_ASTROETHICS', 'LIFE_ON_MARS', 'If there is life on Mars',
      'the terraformers and scientists of a Mars settlement',
      'Carl Sagan, Cosmos (1980), chapter 5, Blues for a Red Planet: "If there is life on Mars, I believe we should do '
      'nothing with Mars. Mars then belongs to the Martians, even if the Martians are only microbes." (wording checked '
      'against several printings quoted online: The Marginalian, 2012; Goodreads highlight of the book). The popup '
      'gives the first sentence as reported speech and the second word for word. The terraforming plan and the find '
      'under the south polar cap are the round\'s hard-SF framing.',
      'Drillers of the %s1_civ_adjective city of %s2_city have found what may be living microbes deep under the ice of Mars.',
      'Everything was ready to warm Mars: the mirrors were in orbit and the factories waited to thicken the air. Then '
      'the drillers of %s2_city brought up a core from deep under the southern ice cap, and in its meltwater something '
      'tiny is moving. If it is alive, the plan to remake the planet may kill it. Carl Sagan wrote in 1980 that if there '
      'is life on Mars, we should do nothing with Mars: Mars then belongs to the Martians, even if the Martians are only '
      'microbes.',
      [ev('Halt the warming until we know what it is.', happy=1),
       ev('Set the ice cap aside as a reserve, and warm the rest.', gold=-4000, spec=(SCIENTIST, 1)),
       ev('Send samples to every laboratory in the Solar System.', culture=5000)],
      'A Martian polar drilling station at dusk under a pale butterscotch sky: a drill rig standing on layered white '
      'ice, and inside a lit laboratory module a scientist holds a vial of meltwater up beside a screen showing faint, '
      'tiny moving cells; mirror satellites glint overhead. Rust orange, ice white, butterscotch sky.')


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


def is_prep(s):
    return any(e.get('ready') for e in s['events'])


def choices(s):
    """The three choices as emitted: with USE_PREPAREDNESS off, the gated choice becomes the story's alt."""
    if USE_PREPAREDNESS or not is_prep(s):
        return s['events']
    return [s['alt'] if e.get('ready') else e for e in s['events']]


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
    if e.get('ready'):
        a('\t\t\t<PythonCanDo>%s</PythonCanDo>' % PREP_HOOK)
    a('\t\t\t<Button>%s</Button>' % BUTTON)
    a('\t\t\t<iAIValue>%d</iAIValue>' % e.get('aivalue', 1))
    a('\t\t</EventInfo>')
    return L


def texts():
    out = []
    for s in STORIES:
        out.append((k_news(s), s['news'], 'news', s))
        out.append((k_text(s), s['text'], 'body', s))
        for i, e in enumerate(choices(s), 1):
            out.append((k_desc(s, i), e['desc'], 'button', s))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def build():
    gen = 'Generated by HorizonsDev/staging/ZF/_work/gen_zf.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch ZF (round 8 Crescendo): stories of the threads CD CH CR CU CP, one true episode per trigger, each tied to one round-8 technology. iWeight -1, paced by the PythonCanDo hook %s of batch DA (a story may fire only on its own turn slot within its era, computed over the round-8 story batches ZD ZE ZF ZG): KEEP THE FILE ORDER. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch ZF (round 8 Crescendo): the three choices of each story (city effects on the picked city). Choices marked "Prepared city" are offered only when batch DA\'s %s says the picked city is prepared (PROPERTY_HZ_PREPAREDNESS, batch YP). %s -->' % (PREP_HOOK, gen),
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- %s %s: %s (%s, %s%s) -->' % (s['thread'], THREAD_NAMES[s['thread']], s['title'], s['tech'],
                                                   ERAS[s['era']].title(),
                                                   ', Preparedness' if (is_prep(s) and USE_PREPAREDNESS) else '')
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(choices(s), 1):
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
    """Costs nothing and is always applicable (ROUND5_GUIDE rule 9): no gold cost, no culture, no Python gate."""
    return ((e.get('gold') or 0) >= 0 and (e.get('rgold') or 0) >= 0 and not e.get('culture')
            and not e.get('ready'))


def check_choice_set(nm, era, evlist, prep):
    problems = []
    if len(evlist) != 3:
        problems.append('%s: %d choices (want 3)' % (nm, len(evlist)))
    kinds = [kind_of(e) for e in evlist]
    if prep:
        ready = [e for e in evlist if e.get('ready')]
        rest = [e for e in evlist if not e.get('ready')]
        twin = [e for e in rest if kind_of(e) == kind_of(ready[0])] if len(ready) == 1 else []
        if len(ready) != 1 or len(twin) != 1:
            problems.append('%s: a Preparedness story needs one gated choice and one priced twin of the same kind' % nm)
        else:
            r, t = ready[0], twin[0]
            if (r.get('gold') or 0) < 0 or not ((t.get('gold') or 0) < 0):
                problems.append('%s: the gated choice must be free of gold and its twin must cost gold' % nm)
            for k in ('culture', 'happy', 'health', 'happyturns', 'spec'):
                if r.get(k) != t.get(k):
                    problems.append('%s: the gated choice and its twin differ in %s' % (nm, k))
            if len(set(kinds)) != 2:
                problems.append('%s: the third choice must be of another kind (%s)' % (nm, kinds))
            if not r['desc'].startswith('Prepared city: '):
                problems.append('%s: the gated choice text must start with "Prepared city: "' % nm)
    elif len(set(kinds)) != len(kinds):
        problems.append('%s: choices are not of three different kinds (%s)' % (nm, kinds))
    if not any(is_free(e) for e in evlist):
        problems.append('%s: no choice that costs nothing' % nm)
    for i, e in enumerate(evlist, 1):
        if set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue', 'ready'}:
            problems.append('%s_%d: unknown effect %s' % (nm, i, sorted(set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue', 'ready'})))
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
        if e.get('ready') and (e.get('culture') or (e.get('gold') or 0) < 0):
            problems.append('%s_%d: the gated choice must cost nothing' % (nm, i))
    return problems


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
        problems.append('stories of threads outside ZF: %s' % sorted(set(per_thread) - set(THREADS)))
    preps = [s for s in STORIES if is_prep(s)]
    if len(preps) > PREP_MAX:
        problems.append('%d Preparedness stories (at most %d)' % (len(preps), PREP_MAX))
    for s in STORIES:
        nm = s['name']
        t = TECHS.get(s['tech'])
        if t is None or t['thread'] != s['thread']:
            problems.append('%s: %s is not a round-8 technology of thread %s' % (nm, s['tech'], s['thread']))
        if is_prep(s):
            if s['thread'] not in PREP_THREADS:
                problems.append('%s: Preparedness only for the threads %s' % (nm, PREP_THREADS))
            if not s.get('alt'):
                problems.append('%s: a Preparedness story needs an alt choice for USE_PREPAREDNESS off' % nm)
            else:
                alt_set = [s['alt'] if e.get('ready') else e for e in s['events']]
                problems += ['(switch off) ' + p for p in check_choice_set(nm, s['era'], alt_set, False)]
        elif s.get('alt'):
            problems.append('%s: alt given but no gated choice' % nm)
        problems += check_choice_set(nm, s['era'], s['events'], is_prep(s))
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
    if e.get('ready'):
        parts.append('prepared city only')
    return ', '.join(parts) or 'nothing'


def table():
    rows = ['| Thread | Technology (era) | Story | City | Choices (free one marked *) | People | Source |',
            '|---|---|---|---|---|---|---|']
    for s in STORIES:
        city = 'pop >= %d%s' % (MIN_POP[s['era']], ', coast' if s['coast'] else '')
        ch = ' / '.join('%s%s (%s)' % ('*' if is_free(e) else '', e['desc'], describe(e)) for e in s['events'])
        if s.get('alt'):
            ch += ' [switch off: %s (%s)]' % (s['alt']['desc'], describe(s['alt']))
        rows.append('| %s | %s (%s; until %s) | %s | %s | %s | %s | %s |' % (
            s['thread'], s['tech'][len('TECH_HZ_'):], ERAS[s['era']].title(),
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], city, ch, s['people'], s['source']))
    return '\n'.join(rows)


NOTES_FILE = os.path.join(HERE, 'notes_text_zf.md')


def write_notes():
    head, tail = open(NOTES_FILE, encoding='ascii').read().split('<<TABLE>>')
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(head + table() + '\n' + tail)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('stories %d (Preparedness %d, USE_PREPAREDNESS %s); events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(1 for s in STORIES if is_prep(s)), USE_PREPAREDNESS,
        sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    print('technology source: %s' % ', '.join('%s=%s' % (k, v) for k, v in sorted(collections.Counter(
        TECHS[s['tech']]['src'] for s in STORIES).items())))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
