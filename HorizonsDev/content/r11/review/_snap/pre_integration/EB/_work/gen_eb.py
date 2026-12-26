# -*- coding: utf-8 -*-
"""gen_eb.py - single source of truth for Horizons batch EB (round 11 "Grandeur": stories, part 2, of the threads
RK the Kiln, RO the Harbor, RD the Cradle, RA the Alms, RT the Tomb, RE the Feast, RL the Tongue, RY the Street,
RN the Net, RZ the Dome).

20 true stories (random event triggers with ONE choice each), two per thread and two per era for the ten eras
Ancient (01) to Stellar (10), ranks 2 and 3 within every era (DECISIONS_R11 11).  Each story is tied to ONE
technology: a technology of its thread in the story's era (content/r11/TECH_PLAN_R11.tsv rows of round 11; while
the plan has none, content/r11/TECH_DRAFT_R11.tsv), else a fitting LIVE technology of that era at new-grid column
25 or later (one story: TECH_COLONY_ARCOLOGY).  Writes, relative to the batch folder (the parent of this _work):
    Modules/Horizons/Horizons_EB_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_EB_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_EB_CIV4GameText.xml
    art_EB.tsv, stories_EB.tsv, notes_EB.md

Pattern: staging/ZD/_work/gen_zd.py (round 8), with round 11's rules (PRIMER_R11 4.12, DECISIONS_R11 11):
  * Type EVENTTRIGGER_HZ_EB_E<nn>_<NAME>, the one choice EVENT_HZ_EB_E<nn>_<NAME>_1, <nn> = era number of the
    technology (read from the plan / draft / live registry, never typed by hand);
  * iWeight -1, PythonCanDo hzGrandeurStoryTurn (batch LG's pacer: slot open when game turn % 48 == 8 x rank for a
    player in the story's era window), not recurring (once per civilization), iPercentGamesActive 100;
  * AndPreReqs = exactly the one technology; ObsoleteTechs = the gateway two eras later (none for the last two
    eras);
  * bPickCity 1 + iMinPopulation by era; stories of the sea need a coast plot among the picked city's plots;
    no building of any kind is required;
  * ONE choice, costless (no gold cost, no culture - a culture choice can be unavailable near the int32 ceiling
    and an iWeight -1 trigger whose only choice is unavailable re-fires every turn): gold, permanent +1 happy or
    health, festival turns or one free live specialist in the picked city; never iTechPercent, iFood, Properties,
    BuildingExtraHappies/Healths, iMaxPillage, plot changes.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_eb.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
PLAN_FINAL = os.path.join(R11, 'TECH_PLAN_R11.final')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
REGISTRY = os.path.join(R11, 'names_existing_r11.tsv')
GRID = os.path.join(R11, 'weave', 'grid_after.tsv')
BATCH = 'EB'
THREADS = ['RK', 'RO', 'RD', 'RA', 'RT', 'RE', 'RL', 'RY', 'RN', 'RZ']      # decision 11's order = rank order
THREAD_NAMES = {'RK': 'the Kiln', 'RO': 'the Harbor', 'RD': 'the Cradle', 'RA': 'the Alms', 'RT': 'the Tomb',
                'RE': 'the Feast', 'RL': 'the Tongue', 'RY': 'the Street', 'RN': 'the Net', 'RZ': 'the Dome'}
RANKS = (2, 3)                                                              # EB's ranks in every era (decision 11)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzGrandeurStoryTurn'
COAST = 'TERRAIN_COAST'
CUTOFF = 24
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
# The picked city: drawn among the player's cities with at least this many citizens (by era number) - as rounds 7-8.
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Gold envelope per era number: round 8's ZD (gen_zd.py GOLD_GAIN_MAX = round-4 QA envelope as used by round 7's ZA).
# A one-choice story stays at or below HALF of it (a modest local reward).
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER')


def read_techs():
    """Round-11 technologies: the coordinator's draft (Types, names, eras final until placed) overlaid by the plan's
    rows of round 11 (authoritative once the architect has written them), plus LIVE technologies from the names
    registry (era) and the new grid (column).  Returns {type: (era name, column or None, source, thread)}."""
    rows = {}
    with open(DRAFT, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            t = (r.get('type') or '').strip()
            # a SPARE row exists only once the plan places it, and after TECH_PLAN_R11.final no draft-only row exists
            # (DECISIONS_R11 9; reviewer r11-rev-m2)
            if t and (r.get('priority') or '').strip() != 'spare' and not os.path.isfile(PLAN_FINAL):
                rows[t] = (r['era'].strip().upper(), None, 'draft', (r.get('batch') or '').strip())
    if os.path.isfile(PLAN):
        with open(PLAN, encoding='utf-8-sig', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                t = (r.get('type') or '').strip()
                if (r.get('round') or '').strip() == '11' and t:
                    rows[t] = (r['era'].strip().upper(), int(r['x_new']), 'plan', r['thread'].strip())
    grid = {}
    with open(GRID, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            grid[r['type']] = int(r['x_new'])
    with open(REGISTRY, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['kind'] == 'tech' and r['type'] not in rows and r['type'] in LIVE_TECHS:
                rows[r['type']] = (r['tech_era'].strip().upper(), grid.get(r['type']), 'live' +
                                   (' DEAD' if (r.get('dead') or r.get('state')) else ''), 'live')
    return rows


# live technologies a story may use where its thread has none in the era (reviewer r11-rev-m2 added the two Nanotech
# ones when the plan moved Regolith Glass and Spaceborn Childhood into the Transhuman era)
LIVE_TECHS = {'TECH_COLONY_ARCOLOGY', 'TECH_LUNAR_MANUFACTURING', 'TECH_HZ_SPIN_GRAVITY', 'TECH_HZ_HUMANITARIAN_LAW',
              'TECH_FORENSICS'}
PLANROWS = read_techs()
STORIES = []


def ev(desc, **fx):
    """The one choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled), happy, health (permanent +1,
    city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the city)."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, choice, art, coast=False, future=False):
    era = ERAS.index(PLANROWS[tech][0])
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=era, title=title, people=people, source=source,
                        news=news, text=text, events=[choice], art=art, coast=coast, future=future))


# ====================================================================================== DATA (the one table)
# ------------------------------------------------------------------ E01 Ancient
story('RE', 'TECH_HZ_NEW_YEAR_FESTIVALS', 'CANOPUS_LEAP_DAY', 'A sixth added day',
      'the priests of Egypt in synod at Canopus under Ptolemy III',
      'Wikipedia "Decree of Canopus" (read 2026-11-28): dated year 9 of Ptolemy III = 7 March 238 BC; adds a sixth '
      'day every fourth year so that the calendar stays synchronized with the seasons; honoured Ptolemy III and '
      'Berenice; the reform failed and was only put in force by Augustus in 26 or 25 BC. Second check (same page): '
      'the sixth day is added every fourth year to the five days of the "Opening of the Year" ceremonies, because '
      '"the rise of Sothis advances to another day in every 4 years". The page has no wording about winter feasts '
      'falling in summer, so the text does not claim it.',
      'The priests in synod at the %s1_civ_adjective city of %s2_city add a sixth day to the year, every fourth year.',
      'The priests of every temple, met in synod at %s2_city, find the calendar slipping. Their year has 365 days, so the rising of the star Sothis, which opens the year, comes a day later every four '
      'years, and the new year drifts through the seasons. They decree that every fourth year a sixth day shall be '
      'added to the five feast days at the opening of the year. The priests of Egypt made this decree at Canopus in '
      '238 BC; it was not kept, and only Augustus fixed the leap day for good.',
      ev('Keep the new feast at the turn of the year.', happyturns=5),
      'A Ptolemaic temple court in the Nile delta at dawn: priests in white linen gathered before a tall granite '
      'stela carved in three scripts, hieroglyphs above, demotic and Greek below; a bright star low on the eastern '
      'horizon. Limestone white and sand gold under a deep blue sky.')

story('RN', 'TECH_HZ_FISH_SALTING', 'TUNNY_AND_THE_HORN', 'The tunny and the white rock',
      'the fishers of Byzantium, as Strabo describes them',
      'Strabo, Geography 7.6.2 (Loeb translation on LacusCurtius, read 2026-11-28): the pelamydes are hatched in the '
      'marshes of Lake Maeotis, move along the Asian shore as far as Trapezus and Pharnacia, then pass Chalcedon but '
      '"take such fright at a certain white rock which projects from the Chalcedonian shore" that they cross to the '
      'other side and are carried into "the Horn of the Byzantines", which "affords the Byzantines and the Roman '
      'people considerable revenue". "Golden Horn" is only the editor\'s note, so the text says "the Horn".',
      'The tunny shoals have turned into the bay of the %s1_civ_adjective city of %s2_city, and the salt vats are full.',
      'Every year the young tunny swim down the coast from a great marshy lake in the north, and the fishers of '
      '%s2_city wait for them with nets and salt. Across the strait a white rock juts from the far shore; the shoals '
      'take fright at it, swerve across and pour into the curving bay below the city, where they are caught by the '
      'boatload and salted. Strabo told this of Byzantium, whose bay he called the Horn '
      'of the Byzantines, a rich revenue for the city and for Rome.',
      ev('Salt the catch and ship it to every market of the coast.', gold=40, rgold=20),
      'A Greek walled town above a curving harbour in morning light: small boats with nets around a silver mass of '
      'leaping tunny, men salting split fish in rows of stone vats on the shore, and across the blue strait a single '
      'white rock jutting from the opposite coast.', coast=True)

# ------------------------------------------------------------------ E02 Classical
# Reviewer r11-rev-m2 (2026-11-28): the obelisk-ship story (OBELISK_SHIP) was REPLACED - batch WN's Breakwater
# text already tells that the lighthouse of Portus stood on the obelisk ship of Caligula. New Classical episode of
# the Harbor on the same technology: Sostratus' name under the plaster of the lighthouse of Alexandria (Lucian).
story('RO', 'TECH_HZ_ARTIFICIAL_HARBORS', 'NAME_UNDER_THE_PLASTER', 'The name under the plaster',
      'Sostratus of Cnidus and the lighthouse of Alexandria, as Lucian tells it',
      'Wikipedia "Lighthouse of Alexandria" (read by the reviewer 2026-11-28): Strabo reported that Sostratus of '
      'Cnidus had a dedication to the "Saviour Gods" inscribed in metal letters on the lighthouse; Pliny the Elder '
      'stated that Sostratus was the architect (disputed, so the text calls him only the builder); "In his second '
      'century AD educational treatise How to Write History, Lucian claimed that Sostratus hid his name under plaster '
      'which bore the name of Ptolemy, so that when the plaster eventually fell off, Sostratus\'s name would" appear. '
      'Searched in every GameText of the game and of staging: the anecdote is told nowhere (round 7\'s NV promotion '
      'names Sostratus only as the architect).',
      'The builder of the new lighthouse of the %s1_civ_adjective city of %s2_city has signed it in secret.',
      'The new lighthouse at the mouth of the harbour of %s2_city stands finished, and the dedication on its face '
      'bears the name of the king. But the builder has played a long game. Under the king\'s name, which is written '
      'on plaster, he has cut his own name into the stone itself, with a dedication to the Saviour Gods. The plaster '
      'will crumble in time; the stone will speak for centuries. Lucian tells this of Sostratus of Cnidus and the '
      'lighthouse on Pharos at Alexandria, built for King Ptolemy.',
      ev('Let the builder\'s name stand, and charge every ship a light due.', gold=80, rgold=40),
      'A tall white stone lighthouse tower at a harbour mouth in Hellenistic Alexandria: a mason on a scaffold cutting '
      'a band of marks into the stone base while a plasterer beside him smooths fresh white plaster over another band; '
      'ships with square sails entering the harbour. White stone, sea blue, bright sun.', coast=True)

story('RZ', 'TECH_HZ_STAR_CATALOGUES', 'GUEST_STAR', 'A guest star in the Southern Gate',
      'the astronomers of the Han court',
      'Wikipedia "SN 185" (read 2026-11-28): Book of the Later Han, "the 10th month, on the day Guihai [December 7, '
      'Year 185]", a guest star "in the middle of the Southern Gate"; "The size was half a bamboo mat. It displayed '
      'various colors"; it "remained visible in the night sky for eight months" and disappeared in the 6th month of '
      'the next year; SN 185 is also known as RCW 86 (its remnant).',
      'The astronomers of the %s1_civ_adjective city of %s2_city have seen a guest star blaze among the fixed stars.',
      'Tonight the watchers on the observatory of %s2_city have seen a guest star: a light where no star stood, in '
      'the middle of the Southern Gate, the size of half a bamboo mat and flashing many colours. They know every fixed '
      'star of the gate, so they are certain it is new. They record it, and for eight months they '
      'watch it fade. Chinese court astronomers recorded such a guest star on 7 December 185; it is one of the '
      'oldest supernovae in the written record, and its remnant still glows where they placed it.',
      ev('Give the star watchers a seat at court.', spec=(SCIENTIST, 1)),
      'A Han dynasty observation terrace at night: two astronomers in dark robes and caps beside a bronze armillary '
      'sphere, one pointing low to the southern sky where a single new star blazes with a coloured halo among two '
      'bright stars; a scroll star chart spread on a low table.')

# ------------------------------------------------------------------ E03 Medieval
story('RD', 'TECH_HZ_FOUNDLING_HOSPITALS', 'FOUNDLING_TOKENS', 'The tokens of the foundlings',
      'the mothers and children of the Foundling Hospital, London',
      'Wikipedia "Foundling Hospital" and "Foundling Museum" (read 2026-11-28): first children admitted 25 March 1741 '
      'into a temporary house in Hatton Garden; mothers left "marked coins, trinkets, pieces of fabric or ribbon, '
      'playing cards, as well as verses and notes" as identification; "a system of balloting with red, white and black '
      'balls was adopted"; "the tokens are in the care of the museum". RD\'s tech text names Coram and 1739, not the '
      'tokens.',
      'The new foundling hospital of the %s1_civ_adjective city of %s2_city keeps a token with every child it takes in.',
      'The foundling hospital of %s2_city has opened its doors, and mothers who cannot feed their babies come to '
      'leave them. With each child the mother leaves a small token: a marked coin, a ribbon, a trinket, a scrap of '
      'verse. The clerks note it and keep it with the child\'s papers, so that a mother who comes back can prove which '
      'child is hers. Such tokens were left at the Foundling Hospital in London from 1741; many were never claimed, '
      'and they are kept to this day in the Foundling Museum.',
      ev('Keep every token safe in the hospital ledger.', happy=1),
      'A Georgian hospital office by candlelight: a clerk at a tall desk folding a paper packet, on the desk a small '
      'heap of tokens - a pierced coin, a red ribbon, a brass thimble, half a playing card - and a cradle in the '
      'doorway. Warm candle yellow on dark wood.')

story('RY', 'TECH_HZ_PLANNED_TOWNS', 'NEW_SARUM', 'A new town in the meadows',
      'Bishop Richard Poore and the people of Old and New Sarum',
      'Wikipedia "Salisbury Cathedral" (read 2026-11-28): the move was sought "possibly due to deteriorating relations '
      'between the clergy and the military at Old Sarum"; "The foundation stones were laid on 28 April 1220 by William '
      'Longespee, 3rd Earl of Salisbury, and by Ela of Salisbury"; Richard Poore oversaw the early years of '
      'construction from 1220; "A legend tells that Bishop Poore shot an arrow in the direction he would build the '
      'cathedral". Wikipedia "Salisbury": the clergy "were refused permission to reenter the city walls following their '
      'rogations and processions"; "The town was laid out on a grid"; the arrow "is certainly a legend". Not used: '
      'wind and water as reasons (not found), "chequers" (not found), who laid the stones (the text says only "were laid").',
      'The clergy of the %s1_civ_adjective city of %s2_city are leaving their fortress hill for a new town in the meadows.',
      'The old town of %s2_city sits on a hilltop inside the walls of a fortress, and its clergy and the garrison '
      'quarrel without end; once the soldiers even shut the gates on the clergy coming back from a procession. So the '
      'bishop moves his cathedral down to the meadows by the river and lays out a new town beside it on a grid. Legend '
      'says he shot an arrow from the hill to choose the spot. So Old Sarum slowly emptied after 1220, when the foundation '
      'stones of Salisbury Cathedral were laid below.',
      ev('Measure out the new streets and sell the plots.', spec=(ENGINEER, 1)),
      'A medieval English river meadow: surveyors with cords and stakes marking out square blocks of a new town, the '
      'foundations of a great cathedral beside them, and on a bare chalk hill in the distance an old fortress town '
      'with its walls. Green meadow, white chalk, grey stone.')

# ------------------------------------------------------------------ E04 Renaissance
story('RA', 'TECH_HZ_POOR_RELIEF', 'RUMFORD_NEW_YEAR', 'The beggars\' New Year',
      'Benjamin Thompson, later Count Rumford, and the poor of Munich',
      'Wikipedia "Rumford\'s Soup" (read 2026-11-28): "equal parts of pearl barley or barley meal and dried peas", '
      'potatoes in later versions, "for Bavarian workhouses and military workhouses"; Wikipedia "Benjamin Thompson" '
      '(en, de): eleven years in Bavaria, "establishing workhouses for the poor", workhouses built "to remove the '
      'beggars from the streets". VERIFY RESOLVED by the reviewer (2026-11-28): Popular Science Monthly 73 (July '
      '1908), "Count Rumford" (Wikisource): "On New Year\'s Day, 1790, 2,600 beggars in Munich and vicinity were '
      'arrested. Thompson made the first arrest with his own hands; all were treated gently"; rooms "clean, warm and '
      'well lighted", "generous compensation for all labor performed", "no ill usage or harsh language was '
      'permitted"; a House of Industry "equipped for spinning and weaving", halls for knitters. Popular Science Monthly '
      '25 (1884) gives the same date. The soldiers and the soup at noon on that day were taken out: Wikipedia '
      '"Rumford\'s Soup" dates the soup to about 1800 (de: 1795), so the text now says it came later; "well known '
      'throughout Germany", "set up his soup kitchens in many German cities".',
      'The beggars of the %s1_civ_adjective city of %s2_city have been given work, wages and warm rooms.',
      'On New Year\'s morning the minister of %s2_city goes into the streets himself, and every beggar is gathered '
      'up, gently and without harsh words, and led to a new house of industry. There each finds a warm, clean room, '
      'work at spinning and knitting, and fair wages for it. Benjamin Thompson, later Count Rumford, cleared the '
      'streets of Munich in this way on 1 January 1790, making the first arrest with his own hands; his cheap soup of '
      'barley and peas, made later for such houses, came to feed the poor across Germany.',
      ev('Serve the soup to every poor family of the city.', health=1),
      'An 18th-century Bavarian workhouse hall in winter: rows of men, women and children at spinning wheels and '
      'knitting, steam rising from a great copper soup kettle where a cook ladles soup into wooden bowls; snow '
      'visible through tall windows.')

story('RL', 'TECH_HZ_SIGN_LANGUAGES', 'SILENT_COURT', 'The silent court',
      'the deaf attendants (dilsiz) of the Ottoman palace and the sultans who learned their signs',
      'Wikipedia "Ottoman Sign Language" (read 2026-11-28): used from the 15th to the early 20th century; deaf pages, '
      'doormen and companions were "valued for their ability to communicate silently"; "several sultans preferred '
      'that sign language be used in their presence"; Osman II (r. 1618-1622) "was perhaps the first sultan to learn '
      'to sign"; the Ralamb Costume Book (1658) "contains drawings of signing dilsiz".',
      'At the palace of the %s1_civ_adjective city of %s2_city the courtiers have learned to speak with their hands.',
      'In the palace of %s2_city deaf attendants keep the inner doors and wait on the ruler, who prefers that no idle '
      'word be spoken in his presence. They speak among themselves in signs, and now the pages, the courtiers and the '
      'ruler himself learn the signs too, until whole conversations pass in the throne room without a sound. So it was '
      'at the Ottoman palace for four centuries: deaf attendants served the sultans, and several sultans, Osman II '
      'perhaps the first, learned their sign language.',
      ev('Teach the signs to every page of the palace.', gold=300, rgold=150),
      'An Ottoman palace courtyard with tiled arcades and cypresses: two deaf attendants in tall felt hats and long '
      'robes stand by a carved door, one signing with raised hands while a young sultan on a low throne answers with '
      'a gesture; courtiers silent in the background. Turquoise tiles, crimson and gold.')

# ------------------------------------------------------------------ E05 Industrial
story('RK', 'TECH_HZ_OPTICAL_GLASS', 'HEAVY_GLASS', 'The glass that made no lens',
      'Michael Faraday',
      'Wikipedia "Faraday effect" (read 2026-11-28): the heavy glass, "containing equal proportions of silica, '
      'boracic acid and lead oxide, that he had made during his earlier work on glass manufacturing"; "On 13 Sept. '
      '1845, in paragraph #7504, under the rubric Heavy Glass". Wikipedia "Michael Faraday" (summary): in the seven '
      'years after 1824 he worked on optical-quality heavy glass, borosilicate of lead. The text gives no committee '
      'names (not confirmed).',
      'A bar of failed telescope glass in the %s1_civ_adjective city of %s2_city has shown that magnetism can turn light.',
      'For years a chemist of %s2_city melted silica, boracic acid and lead in his furnace, trying to make a better '
      'glass for telescopes. His heavy glass came out dense and clear, but never good enough for a lens, and the bars '
      'went into a drawer. Today he has taken one out again and laid it between the poles of a great magnet, and the '
      'light passing through it has turned. Michael Faraday made this discovery with his old heavy glass on 13 '
      'September 1845.',
      ev('Keep the failed glass for the laboratory.', spec=(SCIENTIST, 1)),
      'A Victorian laboratory: a bearded chemist in a dark coat bending over a long bar of pale yellow glass laid '
      'between the iron poles of a large horseshoe electromagnet, a lamp shining through it and a polarizing eyepiece '
      'at the far end; glass furnace crucibles on a shelf.')

# Reviewer r11-rev-m2 (2026-11-28): the final plan dropped TECH_HZ_REMEMBRANCE and the Tomb has no other Industrial
# technology, so the story keeps its era on the fitting LIVE Industrial technology TECH_HZ_HUMANITARIAN_LAW (round 7,
# new-grid column 86; the laws of war that also protect the war dead and their graves).
story('RT', 'TECH_HZ_HUMANITARIAN_LAW', 'EMPTY_TOMB', 'An empty tomb of wood and plaster',
      'Edwin Lutyens and the crowds at the Cenotaph, Whitehall',
      'Wikipedia "The Cenotaph" (read 2026-11-28): built "in wood and plaster by the Office of Works" for the Peace '
      'Day parade of 19 July 1919 (unveiled quietly the day before); "Lutyens apparently produced the design very '
      'quickly"; "members of the public began laying flowers and wreaths"; rebuilt in Portland stone and unveiled by '
      'George V on 11 November 1920; inscription "THE GLORIOUS DEAD". No other text of the pack tells the Cenotaph '
      '(RT\'s capstone names Lutyens only for the war cemeteries).',
      'The people of the %s1_civ_adjective city of %s2_city have covered a temporary memorial with flowers and asked for it in stone.',
      'For the peace parade the government of %s2_city ordered a memorial in the main street, and the architect drew '
      'it very quickly: a tall, plain, empty tomb of wood and plaster, carved with three words for the dead. After '
      'the parade the people kept coming, and the pavement disappeared under flowers and wreaths, so the city has '
      'resolved to build it again in stone. Edwin Lutyens designed the Cenotaph in Whitehall for the London parade of '
      '19 July 1919; the stone Cenotaph was unveiled on 11 November 1920.',
      ev('Raise the empty tomb again in stone.', happy=1),
      'A tall plain pale-stone pylon memorial with a carved empty tomb on top standing in a wide city street, its base '
      'buried in poppy wreaths and flowers, people in dark 1919 coats and hats standing silent around it. Muted greys '
      'with the red of the wreaths.')

# ------------------------------------------------------------------ E06 Atomic
story('RO', 'TECH_HZ_COASTAL_ENGINEERING', 'MULBERRY', 'A harbour towed across the sea',
      'the builders of the Mulberry harbours',
      'Wikipedia "Mulberry harbour" (read 2026-11-28): two harbours, A off Omaha and B at Gold / Arromanches; A was '
      '"damaged on 19 June by a violent storm" (three days); B was used for months after D-Day (the page gives both '
      '"ten months" and "eight months" and two sets of totals, so the text gives no figures); components Phoenix '
      'caissons, Whales (floating roadways), Beetles, Bombardons.',
      'The yards of the %s1_civ_adjective city of %s2_city have built a whole harbour in pieces and towed it across the sea.',
      'The armies must land on open beaches where there is no port, so the yards of %s2_city have built a harbour in '
      'pieces: concrete caissons as big as apartment blocks, steel pierheads that rise and fall with the tide, '
      'floating roadways to carry trucks ashore. Tugs tow it all across the sea, and the caissons are sunk in a line '
      'off the beach. In June 1944 two such Mulberry harbours were towed to Normandy; a storm wrecked one within two '
      'weeks, while the other, at Arromanches, served for months.',
      ev('Hire out the harbour engineers to rebuild ports after the war.', gold=800, rgold=400),
      'A 1944 beach harbour off a French coast under grey clouds: a long line of sunken concrete caissons forming a '
      'breakwater, floating steel roadways snaking to the shore on pontoons, lorries driving along them, cargo ships '
      'unloading at square pierheads; old concrete remains in the surf.', coast=True)

# Reviewer r11-rev-m2 (2026-11-28): the North Sea herring story (HERRING_CLOSED) was REPLACED - batch RN's own
# Fisheries Quota Board text already tells that the North Sea herring fishery "was closed for several years from
# 1977, recovered and was fished again in the following decade". New episode of the Net on the same technology:
# the Halibut Treaty of 1923 (EB's own notes had kept it as an idea).
story('RN', 'TECH_HZ_FISHERIES_MANAGEMENT', 'HALIBUT_TREATY', 'A closed season for the halibut',
      'the halibut fishers of the North Pacific and the signers of the Halibut Treaty of 1923',
      'Wikipedia "Halibut Treaty" (read by the reviewer 2026-11-28): a 1923 Canadian-American agreement on fishing in '
      'the northern Pacific; the halibut "at that time, was in severe decline"; it created a commission for the '
      'study of the fishery (the International Fisheries Commission, "initially intended just as a study '
      'institute"; "originally had four members", half Canadian, half American; later the International Pacific '
      'Halibut Commission); "a provision for a closed season, so halibut could not be fished during the more '
      'dangerous winter months" (16 November to 15 February); signed in March 1923 by Ernest Lapointe and Charles '
      'Evans Hughes (the day is left out); "the first treaty negotiated by and signed only by Canada, independent of '
      'Britain". Searched in every GameText of the game and of staging: not told anywhere.',
      'The %s1_civ_adjective city of %s2_city has signed a treaty with its neighbour to close the halibut grounds '
      'every winter.',
      'The halibut grounds off %s2_city are failing: the catch shrinks every year, and the boats of two nations fish '
      'the same banks. So the two governments sign a treaty to save them together. In winter, the most '
      'dangerous season at sea, the grounds will be closed, and a joint commission of four will study the stock. For '
      'one of the two the signature itself is news: it signs alone, in its own name. In March 1923 Canada and the '
      'United States signed such a Halibut Treaty, the first treaty Canada signed without Britain.',
      ev('Close the grounds in winter, and let the stock grow back.', health=1),
      'A cold North Pacific harbour in the 1920s: wooden halibut schooners moored in a row with small dories stacked '
      'on deck, snow on the wharf, two officials in overcoats walking the pier with a folder of papers; dark forested '
      'hills behind. Grey water, dark green, white snow.', coast=True)

# ------------------------------------------------------------------ E07 Information
# Reviewer r11-rev-m2 (2026-11-28): the final plan moved TECH_HZ_ANCIENT_DNA to the Nanotech era (column 151); the
# Tomb has no Information technology, so the story keeps its era on the fitting LIVE Information technology
# TECH_FORENSICS (new-grid column 121): the identification was "forensic and DNA analysis".
story('RT', 'TECH_FORENSICS', 'NAMES_FOR_THE_BONES', 'Names for the bones',
      'the last Russian imperial family and those killed with them',
      'Wikipedia "Execution of the Romanov family" (read 2026-11-28): burial site discovered in 1979 by Alexander '
      'Avdonin; disinterred in 1991; identity "confirmed by forensic and DNA analysis and investigation in 1994"; '
      'state funeral in 1998 in the Peter and Paul Cathedral; a second grave found in 2007 with "Alexei and a '
      'sister - either Anastasia or Maria" (so the text says "a son and a daughter"). The helper report of the first '
      'check: Wikipedia "Romanov family remains" is a 404.',
      'The laboratories of the %s1_civ_adjective city of %s2_city have given names back to the bones of a murdered family.',
      'For seventy years the bones of a family shot in a revolution lay hidden in a forest near %s2_city. '
      'Now the laboratories read the DNA in them, compare it with the blood of living relatives, and the names come '
      'back one by one: the father, the mother, their daughters, and the doctor and servants who died with them. The '
      'remains of the last Russian imperial family were found in this way and buried in 1998; the grave of a son and '
      'a daughter, the last two, was found in 2007.',
      ev('Lend the laboratory to families still searching for their dead.', gold=1500, rgold=500),
      'A quiet forensic laboratory: a scientist in a white coat and mask lays a small bone fragment beside a test tube '
      'rack, a DNA sequence glowing on a screen behind, and on a side table an old sepia family photograph of parents '
      'and five children. Cool white light, one warm photograph.')

story('RZ', 'TECH_HZ_MULTI_MESSENGER_ASTRONOMY', 'NEUTRINO_ALERT', 'One neutrino from a blazar',
      'the IceCube Neutrino Observatory and the telescopes that answered it',
      'Wikipedia "TXS 0506+056" (read 2026-11-28): "On September 22, 2017" IceCube detected a neutrino of "~290 '
      'tera-electronvolts"; the blazar was "found to be in a flaring state of high gamma ray emission"; distance "5.7 '
      'billion light-years"; papers in Science, 12 July 2018. RZ\'s tech text tells SN 1987A and GW170817, not this '
      'event.',
      'A single neutrino caught in the ice by the %s1_civ_adjective observatory of %s2_city has led telescopes to a distant blazar.',
      'Deep in the ice under the observatory of %s2_city, a single neutrino has left a trail of faint blue light, and '
      'within a minute its direction has gone out to telescopes around the world. A gamma-ray telescope finds a galaxy '
      'flaring at that spot, its black hole firing a jet of matter almost straight at us from 5.7 billion light years '
      'away. On 22 September 2017 the IceCube detector at the South Pole caught such a neutrino, and it led to the '
      'blazar TXS 0506+056.',
      ev('Train our astronomers to answer every alert.', spec=(SCIENTIST, 1)),
      'A polar research station on white ice under a dark blue twilight sky, a lit laboratory building on stilts; '
      'beneath the ice, shown as a cutaway, long strings of glowing spherical sensors and one thin streak of blue '
      'light; above, a far galaxy with a bright jet pointing down toward the viewer.')

# ------------------------------------------------------------------ E08 Nanotech (future vignettes on real proposals)
# Reviewer r11-rev-m2 (2026-11-28): the plan moved TECH_HZ_REGOLITH_GLASS to the Transhuman era (column 157); the
# Kiln has no Nanotech technology, so the story keeps its era on the fitting LIVE Nanotech technology
# TECH_LUNAR_MANUFACTURING (new-grid column 141).
story('RK', 'TECH_LUNAR_MANUFACTURING', 'DRY_GLASS', 'Glass made without water',
      'the glassmakers of a lunar base, after James D. Blacic\'s 1985 proposal',
      'VERIFY RESOLVED by the reviewer (2026-11-28): Wikipedia "Lunar resources" cites Blacic, James D. (1985), '
      '"Mechanical Properties of Lunar Materials Under Anhydrous, Hard Vacuum Conditions: Applications of Lunar Glass '
      'Structural Components"; Wikipedia "Lunar habitation": "Blacic has studied the mechanical properties of lunar '
      'glass and has shown that it is a promising material for making rigid structures, if coated with metal to keep '
      'moisture out". Taken out: "the geophysicist" (not on the pages) and "its beams bend before they break" (no '
      'source). RK\'s Regolith Glass text says only "studies of the 1980s"; the story names the proposal.',
      'The lunar furnaces of the %s1_civ_adjective city of %s2_city draw glass from moon dust, stronger than the '
      'glass of Earth.',
      'The furnaces that %s2_city keeps on the Moon melt the grey lunar soil and draw it into panes, beams and '
      'fibres. Made where there has never been any water, the glass holds none of the moisture that weakens every '
      'glass on Earth, and each beam leaves the works sheathed in metal so that no moisture can ever reach it. In 1985 '
      'James Blacic proposed building lunar bases from such water-free glass, and the glassmakers on the Moon now work '
      'to his plan.',
      ev('Sell the dry glass to every habitat of the Sun.', gold=2500, rgold=1000),
      'A lunar glassworks under a black sky with the Earth low on the horizon: a solar furnace dish focusing light on '
      'a crucible of glowing grey regolith, a long beam of dark green glass being drawn out on rollers, suited workers '
      'testing a glass beam in a frame. Grey dust, black sky, glowing orange.', future=True)

# Reviewer r11-rev-m2 (2026-11-28): the plan moved TECH_HZ_SPACEBORN_CHILDHOOD to the Transhuman era (column 166);
# the Cradle has no Nanotech technology in the plan (Artificial Wombs is an unplaced spare), so the story keeps its
# era on the fitting LIVE Nanotech technology TECH_HZ_SPIN_GRAVITY (round 8, new-grid column 144): the wheel that
# turns once a minute is a spin-gravity habitat.
story('RD', 'TECH_HZ_SPIN_GRAVITY', 'CLASS_BORN_ABOARD', 'A class born aboard',
      'the children of an orbital habitat, after NASA\'s 1975 summer study',
      'Wikipedia "Stanford torus" (read 2026-11-28): 1975 NASA summer study, published 1977 as Space Settlements: A '
      'Design Study (SP-413); "10,000 permanent residents"; "1.8 km in diameter and rotates once per minute"; '
      'mirrors; "Schools ... student population of 10 percent of total population" (written "a tenth" in the text). '
      'The live technology is TECH_HZ_SPIN_GRAVITY (decision 11; reviewer).',
      'The orbital school of the %s1_civ_adjective city of %s2_city has opened its first class of children all born aboard.',
      'This year the habitat school of %s2_city opens its first class in which every child was born aboard. They '
      'have never seen a horizon that does not curve upward, they know rain only from films, and they think a year is '
      'a thing the engineers decide. Their school follows the plan of NASA\'s summer study of 1975 for a wheel-shaped '
      'habitat of ten thousand people, turning once a minute, in which a tenth of the people would be pupils.',
      ev('Make the first day of school a holiday in the habitat.', happy=1),
      'A bright classroom inside a rotating space habitat: a row of young children at low desks, a teacher pointing '
      'to a picture of Earth with clouds and rain, and through a long window the floor of the habitat curving upward '
      'into the sky with parks and houses. Soft white and green.', future=True)

# ------------------------------------------------------------------ E09 Transhuman (future vignettes)
# Reviewer r11-rev-m2 (2026-11-28): the first vignette (EVERY_BREATH: an independent air board, oxygen readings in
# every corridor, no cut-off as a punishment, Cockell) retold RA's own Life-Support Rights and Life Support Audit
# Office texts point by point. REPLACED by a scene of charity on the same technology, built on a named real custom.
story('RA', 'TECH_HZ_LIFE_SUPPORT_RIGHTS', 'MEAL_PAID_FORWARD', 'A meal paid forward',
      'the residents of a space habitat, keeping the custom of the caffe sospeso of Naples',
      'Wikipedia "Suspended coffee" (read by the reviewer 2026-11-28): a caffe sospeso is "a cup of coffee paid for in '
      'advance as an anonymous act of charity"; the tradition began in the working-class cafes of Naples, where '
      'someone who had experienced good luck paid the price of two coffees and drank one, and a poor person '
      'enquiring later whether a sospeso was available was served a coffee for free; Naples declared an annual '
      'Suspended Coffee Day in December 2011. Searched in every GameText of the game and of staging: not told anywhere. '
      'The guarantee of air, water and warmth is the technology itself (RA\'s text); the story adds charity beyond it.',
      'In the habitats of the %s1_civ_adjective city of %s2_city, residents pay forward meals for strangers in need.',
      'The charter of the habitats of %s2_city guarantees every resident air, water and warmth, but not a hot meal '
      'from the farm decks. So the residents keep a custom of their own: whoever has had a good month pays for two '
      'meals at the canteen and eats one, and anyone in need may ask quietly whether a meal is waiting. Nobody asks '
      'who gave it, or who took it. The custom comes from the cafes of Naples, where a lucky customer pays for a second '
      'coffee, a caffe sospeso, for a stranger.',
      ev('Let every canteen keep a board of meals paid forward.', health=1),
      'A bright canteen on the farm deck of a space habitat: residents at long tables, a wall board with rows of small '
      'paper tickets pinned to it, a cook handing a steaming bowl to a tired young worker in overalls; through a long '
      'window, rows of green crops under lamps. Warm light, green leaves, brushed steel.', future=True)

story('RE', 'TECH_HZ_STATION_FESTIVALS', 'MIDWINTER_GREETINGS', 'Midwinter greetings',
      'the crews of the far habitats, keeping the Antarctic custom of Midwinter Day',
      'Wikipedia "Midwinter Day" (read 2026-11-28): Antarctic Midwinter Day on June 20 or 21; "exchange of greetings '
      'from among the overwintering crews"; card exchanges; "National leaders, such as the President of the US and '
      'the Prime Minister of the UK, also send greetings". RE\'s tech text names the custom (Scott\'s Discovery); '
      'this story is a future vignette, not a retelling.',
      'The crews of the far habitats of the %s1_civ_adjective city of %s2_city exchange their midwinter greetings across the Solar System.',
      'The calendar of the far habitats of %s2_city has reached midwinter, the longest night of the year at home. '
      'Each crew dresses for a great dinner, opens the stores saved for the day, and sends its greetings to every '
      'other outpost of the Sun: a card drawn by the children, a photograph of the whole crew, a toast recorded for '
      'friends hours away at the speed of light. Antarctic stations still keep Midwinter Day like this, sending '
      'greetings across the ice to one another.',
      ev('Send the greetings and hold the midwinter feast.', happyturns=8),
      'A festive dinner in a small space habitat module: a long table with a white cloth, candles in sealed lanterns, '
      'a crew of a dozen people in their best clothes raising cups, a hand-drawn greeting card pinned to a screen '
      'showing other habitats as small bright dots; the Sun small and far through a port.', future=True)

# ------------------------------------------------------------------ E10 Stellar (future vignettes)
story('RL', 'TECH_HZ_COLONY_DIALECTS', 'NEW_ACCENT', 'A new accent',
      'the children of the far habitats, after the first study of an Antarctic accent (2019)',
      'Wikipedia "Antarctic English" (read 2026-11-28, twice): an accent "was first reported in 2019" (Harrington, '
      'Gubian, Stevens and Schiel, "Phonetic change in an Antarctic winter", Journal of the Acoustical Society of '
      'America 146 (5): 3327-3332); researchers tracked the speech of scientists "over the course of a winter period '
      'in Antarctica"; the vowel of "food" and the second vowel of "window" became more fronted; the changes were very '
      'slight. Not used (not found): the station (Rothera), the crew size, the nationalities. The text says "a crew '
      'wintering in Antarctica", "within one winter", "begun to drift". RL\'s tech text tells Pitcairn and the light '
      'delay, not this study.',
      'Visitors find that the children of the far habitats of the %s1_civ_adjective city of %s2_city speak with an accent all their own.',
      'Linguists visiting the far habitats of %s2_city find that the children no longer sound like anyone on Earth. '
      'Their vowels have drifted together, the words of hull, valve and greenhouse have become a slang no visitor can '
      'follow, and the grandparents laugh at their own grandchildren. A new dialect is being born. Its first trace '
      'was measured in 2019, when phoneticians recorded a crew wintering in Antarctica and found that within one '
      'winter their vowels had begun to drift toward a shared accent.',
      ev('Print the first dictionary of habitat speech.', spec=(ARTIST, 1)),
      'Children in simple habitat clothes laughing together in a garden module under grow lights, speech shown as '
      'drifting coloured ribbons between them, an older linguist with a recorder and notebook listening, puzzled; '
      'through a window, a distant small Sun. Warm green, violet ribbons.', future=True)

story('RY', 'TECH_COLONY_ARCOLOGY', 'STREET_OVERHEAD', 'The street overhead',
      'the citizens of a space cylinder, after Gerard O\'Neill\'s Island Three',
      'Wikipedia "O\'Neill cylinder" (read 2026-11-28): Physics Today 1974 and The High Frontier 1976; two '
      'counter-rotating cylinders "6.4 kilometers (4 mi) or 8.0 kilometers (5 mi) in diameter and 32 kilometers (20 '
      'mi) long"; "three are transparent windows, three are habitable land surfaces"; "Large mirrors are hinged at '
      'the back of each stripe of window"; rotation "about twenty-eight times an hour". The thread RY has no Stellar '
      'technology: the story uses the live TECH_COLONY_ARCOLOGY (decision 11).',
      'In the great cylinder built by the %s1_civ_adjective city of %s2_city, the people look up and see their neighbours\' streets overhead.',
      'In the great cylinder that %s2_city has built in space, a resident can stand in a park, look up through the '
      'haze and see streets, roofs and orchards on the far side of the world, hanging overhead. Sunlight pours in '
      'through three long windows, thrown down by mirrors outside, and the whole land turns about twenty-eight times an '
      'hour to give it weight. This is the Island Three that the physicist Gerard O\'Neill proposed in 1974: cylinders '
      'thirty-two kilometres long.',
      ev('Plant the valley floors with orchards and parks.', health=1),
      'Inside an enormous space cylinder: a green valley with houses, a winding street and orchards, the land curving '
      'up on both sides and continuing overhead, where roofs and fields hang upside down in blue haze; a long bright '
      'window strip runs along the cylinder; tiny people in the park look up.', future=True)


# ====================================================================================== ORDER
# File order = era, then decision 11's thread order (the same order gives the ranks 2 and 3).
STORIES.sort(key=lambda s: (s['era'], THREADS.index(s['thread'])))
_seen = collections.Counter()
for _s in STORIES:
    _s['rank'] = RANKS[_seen[_s['era']]] if _seen[_s['era']] < len(RANKS) else 99
    _seen[_s['era']] += 1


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
    gen = 'Generated by HorizonsDev/staging/EB/_work/gen_eb.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch EB (round 11 Grandeur): stories of the threads %s, one true episode (or, in the '
            'Nanotech to Stellar eras, a sober vignette built on a real proposal) per trigger, two per era, ranks 2 and 3. '
            'iWeight -1, paced by the PythonCanDo hook %s of batch LG (stories_EB.tsv gives each trigger its era and '
            'rank). One costless choice each. %s -->' % (' '.join(THREADS), HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch EB (round 11 Grandeur): the one choice of each story (a city effect on the picked '
           'city). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- %s %s: %s (%s, %s, rank %d) -->' % (s['thread'], THREAD_NAMES[s['thread']], s['title'], s['tech'],
                                                         ERAS[s['era']].title(), s['rank'])
        trig.append(c)
        evs.append(c)
        trig.extend(emit_trigger(s))
        for i, e in enumerate(s['events'], 1):
            evs.extend(emit_event(s, i, e))
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % xml_escape(eng), '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s)\t%s' % (art_id(s), s['title'], ttype(s), s['art']))
    tsv = ['trigger\tera\trank\tthread\ttech']
    for s in STORIES:
        tsv.append('%s\t%d\t%d\t%s\t%s' % (ttype(s), s['era'], s['rank'], s['thread'], s['tech']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % BATCH), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % BATCH), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art)
    write(os.path.join(OUT, 'stories_%s.tsv' % BATCH), tsv)


def xml_escape(x):
    return x        # texts hold no markup characters (self-check refuses < > &)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (60, 95)
EFFECT_KEYS = ('gold', 'rgold', 'happy', 'health', 'happyturns', 'spec')
LIVE_SPECS = (PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER)


def words(x):
    return len(x.split())


def is_free(e):
    """Costs nothing at all and is always applicable: no gold cost, no culture, no tech, no population."""
    return (e.get('gold') or 0) >= 0 and (e.get('rgold') or 0) >= 0 and not (set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'})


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
        if kind == 'body' and eng.count('%s2_city') < 1:
            problems.append('%s: body should name the city' % k)
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or not (8 <= n <= 30)):
            problems.append('%s: world news should name the civilization and the city in 8-30 words' % k)
    if WEIGHT != -1 or HOOK != 'hzGrandeurStoryTurn':
        problems.append('iWeight -1 and the pacer hzGrandeurStoryTurn are required')
    names = [s['name'] for s in STORIES]
    if len(set(names)) != len(names):
        problems.append('duplicate story name')
    titles = [s['title'].lower() for s in STORIES]
    if len(set(titles)) != len(titles):
        problems.append('duplicate story title')
    per_thread = collections.Counter(s['thread'] for s in STORIES)
    for th in THREADS:
        if per_thread.get(th, 0) != 2:
            problems.append('thread %s has %d stories (want 2)' % (th, per_thread.get(th, 0)))
    per_era = collections.Counter(s['era'] for s in STORIES)
    for era in range(1, 11):
        if per_era.get(era, 0) != 2:
            problems.append('era %02d has %d stories (want 2)' % (era, per_era.get(era, 0)))
    for s in STORIES:
        nm = s['name']
        if not re.match(r'^[A-Z0-9]+(_[A-Z0-9]+)*$', nm):
            problems.append('%s: name is not upper-case ASCII with underscores' % nm)
        p = PLANROWS.get(s['tech'])
        if p is None:
            problems.append('%s: %s unknown' % (nm, s['tech']))
        elif p[3] == 'live':
            if p[1] is None or p[1] <= CUTOFF or 'DEAD' in p[2]:
                problems.append('%s: live technology %s at column %s / %s' % (nm, s['tech'], p[1], p[2]))
            if any(q[3] == s['thread'] and ERAS.index(q[0]) == s['era'] for q in PLANROWS.values()):
                problems.append('%s: thread %s has its own technology in this era - use it' % (nm, s['thread']))
        elif p[3] != s['thread']:
            problems.append('%s: %s is not a technology of thread %s' % (nm, s['tech'], s['thread']))
        if len(s['events']) != 1:
            problems.append('%s: %d choices (want 1)' % (nm, len(s['events'])))
        era = s['era']
        for i, e in enumerate(s['events'], 1):
            if not is_free(e):
                problems.append('%s_%d: the one choice must cost nothing' % (nm, i))
            if not any(e.get(k) for k in EFFECT_KEYS):
                problems.append('%s_%d: the one choice gives nothing' % (nm, i))
            if set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'}:
                problems.append('%s_%d: unknown effect %s' % (nm, i, sorted(set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'})))
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            gain = max(0, (e.get('gold') or 0)) + max(0, e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[era] // 2:
                problems.append('%s_%d: gold gain %d above half the era envelope' % (nm, i, gain))
            if (e.get('happy') or 0) > 1 or (e.get('health') or 0) > 1:
                problems.append('%s_%d: permanent happy / health above 1' % (nm, i))
            if e.get('spec') and (e['spec'][1] != 1 or e['spec'][0] not in LIVE_SPECS):
                problems.append('%s_%d: one free LIVE specialist only' % (nm, i))
            if (e.get('happyturns') or 0) > 10:
                problems.append('%s_%d: more than 10 festival turns' % (nm, i))
        if s['future'] != (era >= 8):
            problems.append('%s: future flag does not match the era (Nanotech and later are vignettes)' % nm)
        for x in (s['title'], s['people'], s['source'], s['art']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
        if 'PENDING' in s['source']:
            problems.append('%s: source still marked PENDING' % nm)
        if not (20 <= words(s['art']) <= 90):
            problems.append('%s: art brief has %d words (want 20-90)' % (nm, words(s['art'])))
    return problems


def describe(e):
    parts = []
    if e.get('gold'):
        parts.append('gold %d-%d' % (e['gold'], e['gold'] + (e.get('rgold') or 0)))
    if e.get('happy'):
        parts.append('+1 happy')
    if e.get('health'):
        parts.append('+1 health')
    if e.get('happyturns'):
        parts.append('%d festival turns' % e['happyturns'])
    if e.get('spec'):
        parts.append('free %s' % e['spec'][0].replace('SPECIALIST_', '').title())
    return ', '.join(parts) or 'nothing'


def grid_table():
    rows = ['| thread | ' + ' | '.join('%02d %s' % (n, ERAS[n][:3].title()) for n in range(1, 11)) + ' |',
            '|---|' + '---|' * 10]
    for th in THREADS:
        cells = []
        for n in range(1, 11):
            hit = [s for s in STORIES if s['thread'] == th and s['era'] == n]
            cells.append(' / '.join('%s (r%d)' % (s['title'], s['rank']) for s in hit))
        rows.append('| %s %s | %s |' % (th, THREAD_NAMES[th][4:].title(), ' | '.join(cells)))
    return '\n'.join(rows)


def table():
    rows = ['| Era / rank | Thread | Technology (source, column; until) | Story | City | Choice | People | Source |',
            '|---|---|---|---|---|---|---|---|']
    for s in STORIES:
        p = PLANROWS[s['tech']]
        city = 'pop >= %d%s' % (MIN_POP[s['era']], ', coast' if s['coast'] else '')
        ch = ' / '.join('%s (%s)' % (e['desc'], describe(e)) for e in s['events'])
        rows.append('| E%02d r%d | %s | %s (%s%s; until %s) | %s | %s | %s | %s | %s |' % (
            s['era'], s['rank'], s['thread'], s['tech'], p[2], (', col %d' % p[1]) if p[1] else '',
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], city, ch, s['people'], s['source']))
    return '\n'.join(rows)


NOTES_PATH_HEAD = os.path.join(HERE, 'notes_head_eb.md')
NOTES_PATH_TAIL = os.path.join(HERE, 'notes_tail_eb.md')


def write_notes():
    head = open(NOTES_PATH_HEAD, encoding='ascii').read() if os.path.isfile(NOTES_PATH_HEAD) else '# Batch EB\n\n'
    tail = open(NOTES_PATH_TAIL, encoding='ascii').read() if os.path.isfile(NOTES_PATH_TAIL) else ''
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(head.rstrip('\n') + '\n\n## The 10 x 10 table (thread x era; rN = rank in the era)\n\n' + grid_table() +
                '\n\n## The twenty stories (generated)\n\n' + table() + '\n\n' + tail)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('technologies: %s' % ', '.join('%s=%s' % (s['tech'], PLANROWS[s['tech']][2]) for s in STORIES))
    print('stories %d; events %d; text keys %d; art rows %d' % (
        len(STORIES), sum(len(s['events']) for s in STORIES), len(texts()), len(STORIES)))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    for s in STORIES:
        print('  %-36s r%d %s body %3d words, news %2d words' % (tname(s), s['rank'], s['thread'], words(s['text']),
                                                                words(s['news'])))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(grid_table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
    else:
        print('SELF-CHECK: 0 problems')
