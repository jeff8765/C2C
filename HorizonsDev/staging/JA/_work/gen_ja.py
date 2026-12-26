# -*- coding: ascii -*-
"""Generator for Horizons batch JA (round 8 "Crescendo"): fourteen projects of all ages.

    python gen_ja.py

ONE table (PROJECTS below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_JA_CIV4ProjectInfo.xml                 14 projects (PROJECT_HZ_<NAME>)
  XML\\GameText\\Modules\\Horizons\\Horizons_JA_CIV4GameText.xml       name, pedia (+ strategy) of each project
  art_JA.tsv                                                        icon + splash per project (id hz_proj_<name>)
  _work\\table_ja.md                                                 the design table pasted into notes_JA.md
Edit here and re-run; never hand-edit the generated files. notes_JA.md is written by hand.

Rules this table follows (ROUND8_GUIDE 12.5, ENGINE_FACTS_R8_ENDGAME 4b / 8d, batch PJ of round 2):
  * iCost = 8 x the house cost base at the technology's FROZEN cost column (content\\r7\\cost_columns.tsv), never the
    live grid column; every live project follows that rule exactly (PJ notes "Cost").
  * effects only from the engine's list (CvTeam::processProjectChange): CommerceModifiers, iGlobalHappiness,
    iGlobalHealth, iWorldHealth, iGlobalMaintenanceModifier, iNumCitiesMaintenanceModifier, BonusProductionModifiers,
    and - review R8 2026-11-15, finding 1, so that the treaties differ from each other and from round 2's Smallpox
    project - iWorldHappiness (live: Longevity) and iWorldTradeRoutes (live: the Internet), which the round-8 validator
    accepts (_ENGINE_OK8) and CvCityAI::AI_projectValue counts. No two projects (of this batch, or this batch and a
    live project) carry the same set of effects (verify_ja R14). The AI ignores maintenance modifiers
    (CvCityAI::AI_projectValue, PJ notes), so every project also carries something the AI counts.
  * no bSpaceship, no VictoryPrereq / thresholds, no PrereqProjects (they would require the TEAM to own a world project).
  * MAPCATEGORY_EARTH on every project (no project of this batch belongs in space).
"""
import csv, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
JA = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(JA))

# Strategy panel of the pedia (PediaProject.py shows getStrategy()). CvInfoBase::read reads <Strategy> for every info
# class; no live project uses it, so the live validator's path rule rejects it, while the round-8 validator
# (content\r8\tools_wip\validate_r8.py, _ENGINE_OK8 ProjectInfo) accepts it. Switch off to ship without the panel.
USE_STRATEGY = True

COST_MULT_PROJECT = 8
EARTH = 'MAPCATEGORY_EARTH'


def cost_tables():
    cc = {}
    with io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            cc[r['type']] = int(r['cost_col'])
    base = {}
    with io.open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8') as f:
        for line in f:
            p = line.rstrip('\n').split('\t')
            if len(p) >= 3 and p[0].strip().isdigit():
                base[int(p[0])] = int(p[2])
    return cc, base


COST_COL, COST_BASE = cost_tables()


def project_cost(tech):
    return COST_MULT_PROJECT * COST_BASE[COST_COL[tech]]


def P(**k):
    k.setdefault('scope', 'world')                  # world = iMaxGlobalInstances 1, team = iMaxTeamInstances 1
    k.setdefault('commerce', (0, 0, 0, 0))          # gold, research, culture, espionage (percent in every city)
    for x in ('happy', 'health', 'world_happy', 'world_health', 'world_trade', 'maint', 'ncities'):
        k.setdefault(x, 0)
    k.setdefault('bonus', [])                       # (BONUS_..., percent faster to build)
    return k


# =====================================================================================================================
# THE TABLE
# =====================================================================================================================
PROJECTS = [
    # ------------------------------------------------------------------------------------------- before the Renaissance
    P(name='ASTRONOMICAL_DIARIES', title='Astronomical Diaries of Babylon', tech='TECH_ASTROLOGY',
      commerce=(0, 5, 5, 0), bonus=[('BONUS_CLAY', 50)],
      pedia=("Night after night for some six centuries, the astronomers of Babylon wrote down what they saw. Their "
             "Astronomical Diaries, pressed in cuneiform into tablets of clay, recorded the positions of the Moon and "
             "the planets, eclipses, solstices and equinoxes, and beside them the weather, the level of the Euphrates, "
             "the market prices of barley, dates, mustard, cress, sesame and wool, and the news of the day, for any of "
             "it might be read as an omen. The oldest diary that can be dated was written in 652 BC and the latest in "
             "61 BC; one of them notes the battle of Gaugamela in 331 BC, another the death of Alexander the Great in "
             "Babylon in 323 BC. Most of the several hundred tablets that survive are kept in the British Museum. "
             "Records like these were the raw material of Babylonian mathematical astronomy, and today they are read "
             "as much by historians of prices and politics as by historians of the sky."),
      strategy=("A cheap world project of the Ancient era: a little more research and culture in every city you own, "
                "for good. Clay speeds its construction."),
      icon=("A small rectangular clay tablet covered in neat rows of wedge-shaped cuneiform marks, with a thin crescent "
            "Moon and one bright star above it. Terracotta and warm brown on a deep night-blue disc; bold and simple."),
      splash=("A flat mud-brick rooftop in Babylon at night, about 400 BC: one scribe in a long fringed robe watches the "
              "low Moon and a bright planet, another presses signs into a damp clay tablet with a reed stylus by the "
              "light of an oil lamp, finished tablets lie stacked on a reed mat. In the distance the dark stepped "
              "silhouette of a temple tower and the ribbon of the Euphrates. Deep indigo sky, warm lamplight, clay "
              "browns; no readable writing.")),

    P(name='JULIAN_CALENDAR', title='Julian Calendar Reform', tech='TECH_CALENDAR',
      happy=1, commerce=(5, 0, 0, 0),
      pedia=("By the time of Julius Caesar the Roman year had slipped far out of step with the seasons, because the "
             "priests who were meant to insert an extra month now and then had done so irregularly. In 46 BC Caesar, "
             "advised by the Alexandrian astronomer Sosigenes, ordered a new calendar of 365 days with a leap day "
             "every fourth year. To bring the seasons back into place, 46 BC itself was stretched to 445 days, the "
             "last year of confusion, and the new calendar began on 1 January 45 BC. At first the priests added the "
             "leap day every third year instead of every fourth, until Augustus let twelve years pass without one to "
             "repair the error. The Julian year of 365 and a quarter days is a little longer than the true solar year "
             "and gains a day in about 128 years; Pope Gregory XIII corrected that in 1582. The Julian calendar still "
             "keeps the feasts of parts of the Eastern Orthodox Church, and its twelve months live on in the Gregorian "
             "calendar, the civil calendar of most of the world."),
      strategy=("A world project that makes every one of your cities a little happier and adds some gold. Race for it "
                "as soon as Calendar arrives: only one civilization can complete it."),
      icon=("A round Roman sundial-like stone disc divided into twelve wedge segments, with a small laurel wreath on top "
            "and a bright sun rising behind it. White marble, gold sun, laurel green on a deep red ground."),
      splash=("Rome, 46 BC: in a colonnaded hall Julius Caesar, in a white toga with a laurel wreath, stands beside a "
              "Greek astronomer in a plain tunic who points at a large painted wall chart of twelve columns of days; "
              "scribes copy it onto wax tablets. Between the columns the evening Sun sets over the roofs of the Forum. "
              "Warm marble whites, terracotta roofs, golden light.")),

    P(name='XIPING_STONE_CLASSICS', title='Xiping Stone Classics', tech='TECH_CALLIGRAPHY',
      commerce=(0, 5, 10, 0), bonus=[('BONUS_STONE', 50)],
      pedia=("In AD 175 the scholar Cai Yong and his colleagues asked Emperor Ling of Han to have the Confucian classics "
             "cut in stone, so that no faction could alter the texts to suit its own arguments. The emperor agreed, "
             "and over eight years, until 183, the classics were written onto the stone in red cinnabar and engraved: "
             "some 200,000 characters on 46 stelae, each about two and a half metres high, set up at the Imperial "
             "Academy outside Luoyang. Seven works were carved, among them the Book of Changes, the Book of Songs, the "
             "Spring and Autumn Annals and the Analects. The stones gave every scholar one authorised text to copy, "
             "and they set the canon for generations. They were broken in the wars that followed the fall "
             "of the Han and only fragments survive, but the idea outlived them: under the Tang, twelve classics were "
             "carved again between 833 and 837, and these Kaicheng Stone Classics still stand in the Forest of Steles "
             "at Xi'an."),
      strategy=("A world project that raises culture, and a little research, in all your cities. Stone speeds its "
                "construction; a fine prize for a scholarly civilization of the Classical age."),
      icon=("A tall grey stone stele with neat vertical columns of carved Chinese characters and a small tiled cap, a "
            "calligraphy brush leaning against its foot. Stone grey, cinnabar red accents, ink black on pale jade."),
      splash=("Luoyang, AD 183: a long courtyard outside the Imperial Academy lined with tall grey stone stelae under "
              "tiled roofs, each carved with columns of characters. Scholars in Han robes and black caps compare "
              "bamboo and silk copies against the stones; a carver chips the last characters of a fresh stele while a "
              "calligrapher writes on another in red. Soft morning light, greys and reds, a willow by the gate.")),

    P(name='CORPUS_JURIS_CIVILIS', title='Corpus Juris Civilis', tech='TECH_CIVIL_SERVICE',
      maint=-5, commerce=(5, 0, 5, 0),
      pedia=("Within months of taking the throne in 527, the East Roman emperor Justinian set out to bring order to "
             "nearly a thousand years of Roman law. Commissions in which the jurist Tribonian took the leading part "
             "produced a Code of imperial laws in 529, revised in 534; the Digest, which by 533 had condensed the "
             "writings of 38 classical jurists, more than 1,500 books in all, into fifty; and the Institutes, a textbook "
             "for students that was given the force of law in the same year. Justinian's later laws, most of them "
             "issued in Greek, were gathered as the Novels. The Code, the Digest and the Institutes were written in "
             "Latin for an empire that spoke Greek, and in the West they were all but forgotten until the Digest came "
             "to light again in northern Italy around 1070. Taught at Bologna by Irnerius and his successors, the "
             "collection became the foundation of the civil law of continental Europe and, through codes such as "
             "Napoleon's, of much of the world. The name Corpus Juris Civilis, the body of civil law, was first printed "
             "in 1583."),
      strategy=("A world project that lowers maintenance in all your cities and adds a little gold and culture. It pays "
                "most to a wide empire."),
      icon=("A thick bound codex with a gold-and-jewel cover and heavy clasps, a small pair of balance scales embossed "
            "on it. Imperial purple, gold and deep red; strong silhouette."),
      splash=("Constantinople, AD 533: a high palace hall with marble columns and gold mosaics, long tables piled with "
              "scrolls and codices where jurists in long robes read, cut and copy. At the head of the hall the jurist "
              "Tribonian presents a finished bound volume to the emperor Justinian, who wears a jewelled diadem and a "
              "purple cloak as in the mosaics of Ravenna. Gold, purple and ivory tones.")),

    P(name='MEASURE_OF_THE_EARTH', title="Al-Ma'mun's Measure of the Earth", tech='TECH_SURVEYING',
      commerce=(5, 10, 0, 0), bonus=[('BONUS_BRASS_INGOTS', 50)],      # +5 gold: research 10 alone = Transit of Venus
      pedia=("Around 830 the Abbasid caliph al-Ma'mun, who reigned in Baghdad from 813 to 833, set his astronomers to "
             "measure the size of the Earth. In the account that al-Biruni preserved, the surveyors went out into the "
             "flat desert of Sinjar, west of Mosul. From one starting point two parties set off, one due north and one "
             "due south, measuring the ground as they went, until the height of the noon Sun had changed by one "
             "degree; then they repeated the work. They found a degree of latitude to be between 56 and 57 Arabic "
             "miles, and from it the circumference of the whole Earth. How close they came depends on the length of "
             "their mile, which is no longer certain; their figure lies within about 15 percent of the true one and "
             "perhaps much closer. Other accounts tell of a "
             "second survey in the Syrian desert near Palmyra, and among the astronomers they name Khalid ibn Abd "
             "al-Malik al-Marwarrudhi and Ali ibn Isa, called the astrolabe maker. Nearly two centuries later "
             "al-Biruni still relied on their figure."),
      strategy=("A world project that raises research, and a little gold, in all your cities. Brass Ingots speed its "
                "construction."),
      icon=("A brass astrolabe with a pierced star-map plate, laid over a measuring rope stretched straight between two "
            "wooden pegs in sand. Brass gold, sand ochre, sky blue."),
      splash=("The flat desert plain of Sinjar in northern Mesopotamia, about AD 830, at noon: surveyors in turbans and "
              "long robes stretch a measuring rope between wooden pegs along a straight line to the horizon; one holds "
              "a large brass astrolabe up to the Sun, another writes in a notebook, camels with water skins wait. Far "
              "behind, a second party walks away in the opposite direction. Bright light, ochre and sand tones.")),

    P(name='FISH_SCALE_REGISTERS', title='Fish-Scale Registers', tech='TECH_CARTOGRAPHY', scope='team',
      ncities=-5, commerce=(5, 0, 0, 0), bonus=[('BONUS_PAPER', 50)],
      pedia=("Chinese officials had drawn registers of land since at least the twelfth century, but the founder of the "
             "Ming dynasty, the Hongwu Emperor, made them a pillar of the state. In 1368, the first year of his reign, "
             "students of the Imperial University were sent to western Zhejiang to survey the fields, and in 1387 the "
             "land records of the whole empire were brought up to date. Every plot was drawn and numbered with its "
             "owner, its measurements and its area, and its kind of land: irrigated field, dry field, hill and "
             "mountain, or marsh. Bound together, the little squares of land looked like the scales of a fish, and the "
             "books took their name from them. With the Yellow Registers, first compiled in 1381, which counted every "
             "household and from which taxes were assessed, they were the two great records of property in the realm. "
             "In 1581 the Grand Secretary Zhang Juzheng began a new survey of the land, which became the basis of the "
             "records of the late Ming and of the Qing."),
      strategy=("A team project: every civilization may survey its own realm. It adds gold in all your cities and makes "
                "running many cities cheaper. Paper speeds its construction."),
      icon=("An open paper register page covered with a patchwork of small irregular field plots outlined in black ink, "
            "packed together like the scales of a fish. Cream paper, black ink, a touch of rice-green."),
      splash=("Ming China, 1387: green rice fields in a river valley with tiled farmhouses; officials in black gauze caps "
              "and long robes measure a paddy with a knotted cord and a counting board while villagers watch. In the "
              "foreground an open register on a low table shows the fields drawn as a mosaic of scale-like plots, with "
              "an inkstone and brush. Fresh greens, earth browns, soft light.")),

    # ----------------------------------------------------------------------------- treaties for the planet (theme G69)
    P(name='LAW_OF_THE_SEA', title='Law of the Sea Convention', tech='TECH_DEEP_SEA_EXPLORATION',
      world_trade=1, maint=-5, commerce=(5, 0, 0, 0),
      pedia=("For centuries the sea was ruled by custom: a narrow strip off each coast belonged to its state, and beyond "
             "it the ocean was free to all. After the Second World War, as states claimed the oil of their continental "
             "shelves and fish far offshore, the custom broke down. In 1967 Arvid Pardo of Malta asked the United "
             "Nations to settle the clashing claims and to treat the deep seabed as the common heritage of mankind. "
             "The Third United Nations Conference on the Law of the Sea sat from 1973 to 1982 and opened its "
             "convention for signature at Montego Bay, Jamaica, on 10 December 1982. It fixed a territorial sea of 12 "
             "nautical miles and an exclusive economic zone of 200, kept the straits open to the ships of all nations, "
             "and placed the seabed beyond national waters under an International Seabed Authority in Kingston. It "
             "entered into force on 16 November 1994, with a tribunal at Hamburg to settle disputes; an agreement on "
             "the life of the high seas, adopted under it in 2023, came into force in January 2026."),
      strategy=("A world project that gives every civilization one more trade route in each city, and adds gold and "
                "lowers maintenance in all your own cities."),
      icon=("A blue ocean globe with three dashed boundary lines running parallel to a curved coastline, and a small "
            "brass anchor. Ocean blues, sand yellow, brass."),
      splash=("A split view of the open ocean: above the waterline a research ship and a fishing boat on a bright blue "
              "sea, a faint dashed line drawn across the water marking a boundary; below, the dark abyssal plain "
              "scattered with black mineral nodules, a deep-sea fish and a small survey robot. Bright blue above, deep "
              "teal and black below.")),

    P(name='MONTREAL_PROTOCOL', title='Montreal Protocol', tech='TECH_ECOLOGY',
      world_health=1, commerce=(0, 5, 0, 0),
      pedia=("In 1974 the chemists Mario Molina and Sherwood Rowland showed that chlorofluorocarbons, the harmless-seeming "
             "gases of spray cans and refrigerators, could rise into the stratosphere and release chlorine that "
             "destroys ozone, the layer that shields life from ultraviolet light. In 1985, the year twenty nations "
             "signed the Vienna Convention to protect the ozone layer, Joseph Farman, Brian Gardiner and Jonathan "
             "Shanklin of the British Antarctic Survey reported a deep loss of ozone every spring over Halley Bay: the "
             "ozone hole. The Montreal Protocol, agreed on 16 September 1987 and in force from 1 January 1989, set dates "
             "to end the making of CFCs, halons and related chemicals, and was tightened again as the science grew "
             "clearer. On 16 September 2009 the Protocol and the Vienna Convention became the first treaties in the "
             "history of the United Nations to be ratified by every member state. The Kigali Amendment of 2016 added "
             "the HFCs that had replaced them, which warm the climate. The ozone layer over Antarctica is expected to "
             "heal around 2066."),
      strategy=("A world project that makes every city in the world healthier, yours exactly as much as your rivals', "
                "and adds some research in all your own cities."),
      icon=("The Earth seen from above the South Pole, wrapped in a glowing blue ring of ozone with a dark violet hole "
            "over the pole that is closing. Blues and violet on black space."),
      splash=("An Antarctic research station on a white ice shelf under a pale spring sky: a scientist in a red parka "
              "takes readings at a boxy wooden-cased instrument pointed at the Sun, low huts and a radio mast behind. "
              "Across the sky arches a translucent false-colour band, deep violet over the pole fading to blue and "
              "green, like a map of the ozone layer. Cold whites, red parka, violet and blue.")),

    P(name='POLIO_ERADICATION', title='Polio Eradication Initiative', tech='TECH_MOLECULAR_BIOLOGY',
      happy=1, world_health=1,
      pedia=("In 1988, when the World Health Assembly resolved to rid the world of polio, the disease still paralysed an "
             "estimated 350,000 children a year in 125 countries, although the vaccines of Jonas Salk and Albert Sabin "
             "had long made it preventable. The Global Polio Eradication Initiative joined the World Health "
             "Organization, Rotary International, the Centers for Disease Control and Prevention of the United States "
             "and UNICEF, and later the Gates Foundation. Its method was to give every child at risk drops of oral "
             "vaccine, again and again, in campaigns that went from door to door, and to test every case of sudden "
             "paralysis in a child for the virus, so that each new outbreak could be found and closed in. In 2011 there "
             "were 650 confirmed cases, and 223 the year after. Wild poliovirus type 2 was declared eradicated in 2015 and type 3 in "
             "2019; by 2021 the wild virus survived only in Afghanistan and Pakistan, where the last chains of "
             "infection are the hardest to break."),
      strategy=("A world project that makes every city in the world healthier and your own people happier."),
      icon=("A small dropper vial letting fall two bright pink drops, beside the open palm of a child's hand. Pink, "
            "white and sky blue; clean and hopeful."),
      splash=("A village lane in South Asia or West Africa in bright morning light: a vaccinator in a light vest kneels "
              "to give two drops of oral vaccine to a small child held by its mother, while a second worker marks the "
              "child's little finger with purple ink; a chalk tally on the house door behind, other children playing. "
              "Warm earth colours, white vests, no logos or readable text.")),

    P(name='PARIS_AGREEMENT', title='Paris Agreement', tech='TECH_RENEWABLE_ENERGY',
      world_health=1, world_happy=1,
      pedia=("Twenty-three years after the climate convention was signed at the Earth Summit in Rio, its parties met "
             "at Le Bourget near Paris and on 12 December 2015 adopted an agreement by consensus. Its aim is to hold the rise "
             "in the world's average temperature well below 2 degrees Celsius above pre-industrial levels and to "
             "pursue efforts to limit it to 1.5 degrees. Where the Kyoto Protocol of 1997 had set binding targets for "
             "the industrial nations alone, the Paris Agreement asks every party to set its own, a nationally "
             "determined contribution, and to come back every five years with a stronger one. On 22 April 2016, 175 "
             "parties signed it on a single day, and it entered into force on 4 November 2016. A global stocktake "
             "measures the progress of all of them together; the first, in 2023, found the world off track to meet the "
             "goal. The agreement has no penalties: its force lies in the duty to report, to be reviewed, and to try "
             "again."),
      strategy=("A world project that makes every city in the world healthier and happier. Its whole effect is shared "
                "by all: build it for the common good, or before a rival can claim it."),
      icon=("A green leaf whose central vein is a thermometer with a low mercury line, against a pale blue globe. "
            "Leaf green, sky blue, a touch of red."),
      splash=("A vast modern conference hall at night in December 2015: hundreds of delegates rise from long rows of "
              "desks and applaud as a gavel comes down on a stage under a huge screen showing the blue Earth from "
              "space. Generic people, no recognisable faces, no logos or readable text. Deep blue hall, bright stage "
              "light, warm faces.")),

    # ----------------------------------------------------------------------------- great science collaborations (G68)
    P(name='CENSUS_OF_MARINE_LIFE', title='Census of Marine Life', tech='TECH_HZ_CONSERVATION_BIOLOGY',
      commerce=(0, 10, 5, 0),
      pedia=("What lives in the sea? In 2000 a network of scientists set out to answer that question as fully as they "
             "could within ten years. The Census of Marine Life grew to some 2,700 researchers from more than 80 "
             "countries, who went on more than 540 expeditions, some 9,000 days at sea, from sunlit reefs to the "
             "abyssal plains and the ice of both poles. They tagged tuna, sharks and seabirds to follow their journeys, "
             "read the DNA of specimens to tell species apart, and brought up creatures no one had seen before. When "
             "the first census was presented in London in 2010, more than 6,000 marine species potentially new to "
             "science had been found, about 1,200 of them already described. The Alfred P. Sloan Foundation gave 75 "
             "million dollars of the roughly 650 million it cost. The open database the Census built, the Ocean "
             "Biodiversity Information System, holds tens of millions of records free to anyone, a baseline against "
             "which changes in the life of the ocean can be measured."),
      strategy=("A world project that raises research and culture in all your cities."),
      icon=("A translucent deep-sea jellyfish glowing above a small numbered specimen tag on a string. Deep blue, "
            "glowing cyan and pink, white tag."),
      splash=("The laboratory deck of a research ship at sea: scientists in orange life vests sort a net catch of strange "
              "deep-sea creatures, a glowing jellyfish, a red shrimp, a small anglerfish, into labelled jars on a wet "
              "steel table. Through the open stern a yellow underwater robot is lowered on a cable into deep blue "
              "water. Daylight, sea blues, orange vests.")),

    P(name='GAIA_STAR_SURVEY', title='Gaia Star Survey', tech='TECH_EXOPLANET_DISCOVERY',
      commerce=(0, 15, 0, 0),
      pedia=("Where is each star, how far away is it, and where is it going? The European Space Agency's Gaia "
             "spacecraft, launched from Kourou on 19 December 2013 as the successor of the Hipparcos satellite, spent "
             "more than a decade answering for nearly two billion of them. From a point 1.5 million kilometres beyond "
             "the Earth it swept the whole sky again and again, measuring positions, motions and brightness so "
             "precisely that it saw the nearer stars shift as the Earth went round the Sun. A consortium of scientists "
             "across Europe turned its stream of data into catalogues; the third, released on 13 June 2022, listed "
             "1,811,709,771 sources. Gaia found the nearest known black hole, some 1,600 light-years away, and traced "
             "the remains of a smaller galaxy that the Milky Way swallowed about ten billion years ago. It stopped "
             "observing on 15 January 2025 and was switched off on 27 March 2025; its last catalogues are still to "
             "come."),
      strategy=("A world project that raises research in all your cities by a large share: a strong prize for the "
                "first civilization to reach Exoplanet Discovery."),
      icon=("A spacecraft seen from above as a wide flat disc of dark blue solar panels with a small golden cylinder at "
            "its centre, against a field of stars. Gold, deep blue, white star points."),
      splash=("The Gaia spacecraft in deep space: a broad round skirt of dark blue solar panels with a golden foil body "
              "on top, turning slowly with the Sun behind it. Beyond it the band of the Milky Way, with thousands of "
              "stars marked by tiny circles and short arrows showing their motions. Black, gold, blue and white.")),

    P(name='EVENT_HORIZON_TELESCOPE', title='Event Horizon Telescope', tech='TECH_IMAGINARY_PHYSICS',
      commerce=(0, 10, 10, 0),
      pedia=("No single dish could see the shadow of a black hole, so astronomers made one the size of the Earth. In "
             "2017 eight radio telescopes, on volcanoes in Hawaii and Mexico, mountains in Arizona and the Sierra "
             "Nevada of Spain, the Atacama Desert of Chile and at the South Pole, watched the same targets at a "
             "wavelength of 1.3 millimetres, each timing its signals by an atomic clock. The recordings were too large "
             "to send over any network, so hard drives were flown to MIT's Haystack Observatory and the Max Planck "
             "Institute for Radio Astronomy in Bonn, where computers combined them into one virtual telescope. On 10 "
             "April 2019 a team of more than 200 researchers showed the first image of a black hole: a ring of light "
             "around a dark shadow, as Einstein's general relativity had predicted, cast by a giant of 6.5 billion "
             "suns at the heart of the galaxy M87, some 55 million light-years away. On 12 May 2022 the collaboration "
             "showed the black hole at the centre of our own galaxy, 27,000 light-years away."),
      strategy=("A world project that raises research and culture in all your cities."),
      icon=("A glowing orange ring of light around a black disc, brighter on its lower side. Fiery orange and gold on "
            "black; one bold shape."),
      splash=("Night on a high desert mountain: a large white radio dish points at the sky, and thin threads of light "
              "run from it over the curve of the Earth to other dishes on a snowy volcano, a desert plateau and a polar "
              "station. High above them glows the orange ring of the black hole image. Deep blue night, white dishes, "
              "orange glow.")),

    P(name='SQUARE_KILOMETRE_ARRAY', title='Square Kilometre Array', tech='TECH_AMPLIFIED_WAVELENGTHS',
      commerce=(0, 15, 5, 0), bonus=[('BONUS_FIBER_OPTIC_CABLES', 50)],    # +5 culture: research 15 alone = Gaia
      pedia=("Radio telescopes catch the faintest signals in the sky; the Square Kilometre Array is built to catch "
             "fainter ones still by spreading its collecting area across two continents. Its observatory, founded in "
             "Rome in March 2019 by seven countries and run from Jodrell Bank in England, began building two "
             "instruments on 5 December 2022. In the Karoo of South Africa, SKA-Mid will join 197 dishes, among them "
             "the 64 of the MeerKAT telescope. In Western Australia, on the traditional lands of the Wajarri Yamaji at "
             "Inyarrimanha Ilgari Bundara, SKA-Low will spread 131,072 antennas shaped like small metal trees across "
             "the scrub, far from the radio noise of towns; it made its first image in March 2025 with about a "
             "thousand of them. Together they are to look back to the cosmic dawn when the first stars lit, test "
             "Einstein's gravity, map the magnetism of the universe and join the search for life beyond the Earth, "
             "and the flood of data they gather will take supercomputers to sift."),
      strategy=("A world project of the Nanotech era that raises research by a large share, and culture a little, in "
                "all your cities. Fiber Optic Cables speed its construction."),
      icon=("A small metal antenna shaped like a stylised tree with stacked triangular branches, beside a white radio "
            "dish. Steel grey, white, red-earth orange ground."),
      splash=("A split landscape at dawn: on the left the red earth and low scrub of the Western Australian outback "
              "covered to the horizon with clusters of small metal tree-shaped antennas; on the right the dry Karoo of "
              "South Africa with rows of large white dish antennas tilted to the sky. The Milky Way fades overhead. "
              "Red ochre, sage green, white and dawn pink.")),
]


# =====================================================================================================================
# writers
# =====================================================================================================================
def ptype(p):
    return 'PROJECT_HZ_' + p['name']


def art_id(p):
    return 'hz_proj_' + p['name'].lower()


def button(p):
    return 'Art/Interface/Buttons/Horizons/%s.dds' % art_id(p)


def movie(p):
    # house convention (batch PJ, build_art.movie_suffix, the validator's wonder rule): ART_DEF_MOVIE_ + Type without
    # PROJECT_; the art build writes its MovieArtInfo with <Path>Art/Movies/Horizons/<art id>.dds
    return 'ART_DEF_MOVIE_' + ptype(p)[len('PROJECT_'):]


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def project_xml(p):
    t = ptype(p)
    o = []
    a = o.append
    a('\t\t<ProjectInfo>')
    a('\t\t\t<Type>%s</Type>' % t)
    a('\t\t\t<Description>TXT_KEY_%s</Description>' % t)
    a('\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % t)
    if USE_STRATEGY:
        a('\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % t)
    a('\t\t\t<MapCategoryTypes>')
    a('\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % EARTH)
    a('\t\t\t</MapCategoryTypes>')
    a('\t\t\t<TechPrereq>%s</TechPrereq>' % p['tech'])
    if p['scope'] == 'world':
        a('\t\t\t<iMaxGlobalInstances>1</iMaxGlobalInstances>')
    elif p['scope'] == 'team':
        a('\t\t\t<iMaxTeamInstances>1</iMaxTeamInstances>')
    else:
        raise SystemExit('%s: scope must be world or team' % t)
    a('\t\t\t<iCost>%d</iCost>' % project_cost(p['tech']))
    if p['maint']:
        a('\t\t\t<iGlobalMaintenanceModifier>%d</iGlobalMaintenanceModifier>' % p['maint'])
    if p['ncities']:
        a('\t\t\t<iNumCitiesMaintenanceModifier>%d</iNumCitiesMaintenanceModifier>' % p['ncities'])
    if p['health']:
        a('\t\t\t<iGlobalHealth>%d</iGlobalHealth>' % p['health'])
    if p['happy']:
        a('\t\t\t<iGlobalHappiness>%d</iGlobalHappiness>' % p['happy'])
    if p['world_happy']:
        a('\t\t\t<iWorldHappiness>%d</iWorldHappiness>' % p['world_happy'])
    if p['world_health']:
        a('\t\t\t<iWorldHealth>%d</iWorldHealth>' % p['world_health'])
    if p['world_trade']:
        a('\t\t\t<iWorldTradeRoutes>%d</iWorldTradeRoutes>' % p['world_trade'])
    if p['bonus']:
        a('\t\t\t<BonusProductionModifiers>')
        for b, v in p['bonus']:
            a('\t\t\t\t<BonusProductionModifier>')
            a('\t\t\t\t\t<BonusType>%s</BonusType>' % b)
            a('\t\t\t\t\t<iProductonModifier>%d</iProductonModifier>' % v)      # sic: the engine's spelling
            a('\t\t\t\t</BonusProductionModifier>')
        a('\t\t\t</BonusProductionModifiers>')
    cm = trim(p['commerce'])
    if cm:
        a('\t\t\t<CommerceModifiers>')
        for v in cm:
            a('\t\t\t\t<iCommerce>%d</iCommerce>' % v)
        a('\t\t\t</CommerceModifiers>')
    a('\t\t\t<MovieDefineTag>%s</MovieDefineTag>' % movie(p))
    a('\t\t\t<Button>%s</Button>' % button(p))
    a('\t\t</ProjectInfo>')
    return '\n'.join(o)


def projects_file():
    head = ("<?xml version='1.0' encoding='UTF-8'?>\n"
            "<!-- Horizons module, batch JA (round 8 \"Crescendo\"): fourteen projects of all ages. Generated by "
            "_work/gen_ja.py - do not edit by hand. -->\n"
            '<Civ4ProjectInfo xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">\n'
            '\t<ProjectInfos>\n')
    body = '\n'.join(project_xml(p) for p in PROJECTS)
    return head + body + '\n\t</ProjectInfos>\n</Civ4ProjectInfo>\n'


def text_entries():
    out = []
    for p in PROJECTS:
        t = ptype(p)
        out.append(('TXT_KEY_' + t, p['title']))
        out.append(('TXT_KEY_%s_PEDIA' % t, p['pedia']))
        if USE_STRATEGY:
            out.append(('TXT_KEY_%s_STRATEGY' % t, p['strategy']))
    return out


def text_file():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch JA (round 8 "Crescendo"): texts of fourteen projects. Generated by _work/gen_ja.py '
         '- do not edit by hand. -->',
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        o.append('\t<TEXT>')
        o.append('\t\t<Tag>%s</Tag>' % k)
        o.append('\t\t<English>%s</English>' % esc(v))
        o.append('\t</TEXT>')
    o.append('</Civ4GameText>')
    return '\n'.join(o) + '\n'


def art_file():
    o = ['id\tkind\tsubject\tbrief']
    for p in PROJECTS:
        o.append('%s\ticon\t%s (project)\t%s' % (art_id(p), p['title'], p['icon']))
        o.append('%s\tsplash\t%s (project)\t%s' % (art_id(p), p['title'], p['splash']))
    return '\n'.join(o) + '\n'


ERA_OF = {}


def tech_era(tech):
    if not ERA_OF:
        with io.open(os.path.join(HZ, 'content', 'r8', 'tech_tree_r8.tsv'), encoding='utf-8') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                ERA_OF[r['type']] = (r['era'], r['name'], r['iGridX'])
    return ERA_OF.get(tech, ('?', tech, '?'))


def effect_words(p):
    w = []
    for v, n in zip(p['commerce'], ('gold', 'research', 'culture', 'espionage')):
        if v:
            w.append('%+d percent %s' % (v, n))
    if p['happy']:
        w.append('%+d happiness' % p['happy'])
    if p['health']:
        w.append('%+d health' % p['health'])
    if p['maint']:
        w.append('%+d percent maintenance' % p['maint'])
    if p['ncities']:
        w.append('%+d percent number-of-cities maintenance' % p['ncities'])
    s = ', '.join(w) + ' in all own cities' if w else ''
    if p['world_health']:
        s += ('; ' if s else '') + '%+d health in every city in the world' % p['world_health']
    if p['world_happy']:
        s += ('; ' if s else '') + '%+d happiness in every city in the world' % p['world_happy']
    if p['world_trade']:
        s += ('; ' if s else '') + '%+d trade route in every city in the world' % p['world_trade']
    for b, v in p['bonus']:
        s += '; %s +%d percent build speed' % (b[len('BONUS_'):].replace('_', ' ').title(), v)
    return s


def table_md():
    o = ['| Type | name | technology (era, live column, cost column) | iCost | scope | effect |',
         '|---|---|---|---|---|---|']
    for p in PROJECTS:
        era, tname, gx = tech_era(p['tech'])
        o.append('| %s | %s | %s (%s, x%s, cost col %d) | %d | %s | %s |'
                 % (ptype(p), p['title'], tname, era, gx, COST_COL[p['tech']], project_cost(p['tech']), p['scope'],
                    effect_words(p)))
    return '\n'.join(o) + '\n'


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')            # raises on any non-ASCII character
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    write(os.path.join(JA, 'Modules', 'Horizons', 'Horizons_JA_CIV4ProjectInfo.xml'), projects_file())
    write(os.path.join(JA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_JA_CIV4GameText.xml'), text_file())
    write(os.path.join(JA, 'art_JA.tsv'), art_file())
    write(os.path.join(HERE, 'table_ja.md'), table_md())
    print('gen_ja: %d projects, %d text keys, %d art rows (USE_STRATEGY %s)'
          % (len(PROJECTS), len(text_entries()), 2 * len(PROJECTS), USE_STRATEGY))


if __name__ == '__main__':
    main()
