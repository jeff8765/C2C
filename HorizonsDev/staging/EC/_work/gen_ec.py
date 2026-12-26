# -*- coding: utf-8 -*-
"""gen_ec.py - single source of truth for Horizons batch EC (round 11 "Grandeur": stories, part 3).

Twenty true stories (random event triggers, ONE choice each), two for each of the threads RX the Helix, RR the Gear,
RV the Screen, RQ the Quest, LB the Beacon, LF the Frost, LQ the Quantum, LE the Ledger, LM the Mirror, LA the Fathom,
and exactly two per era for the ten eras Ancient (01) to Stellar (10).  DECISIONS_R11 11: EC's pacing ranks are 4 and 5
in every era; every trigger carries PythonCanDo hzGrandeurStoryTurn (batch LG's pacer) and iWeight -1.

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_EC_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_EC_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_EC_CIV4GameText.xml
    art_EC.tsv, stories_EC.tsv (trigger era rank thread tech), notes_EC.md

Pattern: staging/ZD/_work/gen_zd.py (round 8), with the round-11 rules (PRIMER_R11 4.12, DECISIONS_R11 11):
  * Type EVENTTRIGGER_HZ_EC_E<nn>_<NAME>, the one choice EVENT_HZ_EC_E<nn>_<NAME>_1; <nn> = era number of the
    technology, read from the round-11 plan (then the draft) for a thread technology, from the names registry for a
    live one - never typed by hand;
  * iWeight -1, PythonCanDo hzGrandeurStoryTurn, not recurring (once per civilization), iPercentGamesActive 100;
  * AndPreReqs = exactly the one technology; ObsoleteTechs = the era gateway two eras later (none for the last two);
  * bPickCity 1 + iMinPopulation by era; sea stories also need a coast plot among the picked city's plots;
  * ONE choice, a city event on the picked city, costing nothing and always applicable: gold (game-speed scaled),
    festival turns, permanent +1 happy or +1 health, or one free live specialist.  No culture (a culture choice is
    unavailable in a city near the int32 culture ceiling, and then the trigger would re-fire every turn), never
    iTechPercent, iFood, iFoodPercent, Properties, BuildingExtraHappies/Healths, iMaxPillage, plot changes,
    AdditionalEvents.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_ec.py [--table]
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
BATCH = 'EC'
THREADS = ['RX', 'RR', 'RV', 'RQ', 'LB', 'LF', 'LQ', 'LE', 'LM', 'LA']
THREAD_NAMES = {'RX': 'the Helix', 'RR': 'the Gear', 'RV': 'the Screen', 'RQ': 'the Quest', 'LB': 'the Beacon',
                'LF': 'the Frost', 'LQ': 'the Quantum', 'LE': 'the Ledger', 'LM': 'the Mirror', 'LA': 'the Fathom'}
RANKS = (4, 5)          # DECISIONS_R11 11: EA 0-1, EB 2-3, EC 4-5
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzGrandeurStoryTurn'
COAST = 'TERRAIN_COAST'
CUTOFF_COL = 24         # DECISIONS_R11 3: nothing at live column 24 or earlier
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
ERA_ALIAS = {'GALACTIC': 'STELLAR', 'FUTURE': 'NANOTECH'}
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
FUTURE_ERAS = (8, 9, 10)
# The picked city: drawn among the player's cities with at least this many citizens (by era number) - round 8's ladder.
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Gold envelope per era number: round 8's ZD (the round-4 QA envelope as used by round 7's ZA).
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, CELEBRITY = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER',
    'SPECIALIST_CELEBRITY')


def _tsv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def era_index(name):
    e = (name or '').strip().upper()
    e = ERA_ALIAS.get(e, e)
    return ERAS.index(e)


def read_techs():
    """Technology -> (era number, source, thread).  Round-11 thread technologies: the plan's rows (authoritative once
    written), else the coordinator's draft (Types, names, eras final).  Live technologies: the names registry."""
    out = {}
    for r in _tsv(REGISTRY):
        if r.get('kind') == 'tech' and (r.get('tech_era') or '').strip():
            try:
                out[r['type'].strip()] = (era_index(r['tech_era']), 'live', '')
            except ValueError:      # eras outside Prehistoric-Stellar (disabled branches): never used here
                pass
    for r in _tsv(DRAFT):
        t = (r.get('type') or '').strip()
        # reviewer r11-rev-m2: an unplaced SPARE row does not exist, and after TECH_PLAN_R11.final no draft-only row
        # exists (DECISIONS_R11 9)
        if t and (r.get('priority') or '').strip() != 'spare' and not os.path.isfile(PLAN_FINAL):
            out[t] = (era_index(r['era']), 'draft', (r.get('batch') or '').strip())
    if os.path.isfile(PLAN):
        try:
            for r in _tsv(PLAN):
                t = (r.get('type') or '').strip()
                if t and (r.get('era') or '').strip() and (r.get('round') or '').strip() == '11':
                    out[t] = (era_index(r['era']), 'plan', (r.get('thread') or '').strip())
        except Exception:      # a half-written plan file: keep the draft
            pass
    return out


def read_grid():
    """Live technology -> old (live) column, from the weave's grid file (blank for pack technologies)."""
    g = {}
    if os.path.isfile(GRID):
        for r in _tsv(GRID):
            g[(r.get('type') or '').strip()] = ((r.get('x_old') or '').strip(), (r.get('x_new') or '').strip())
    return g


TECHS = read_techs()
GRIDCOL = read_grid()
STORIES = []


def ev(desc, **fx):
    """The one choice.  Effects: gold, rgold (iGold / iRandomGold, game-speed scaled), happy, health (permanent +1,
    city), happyturns (festival), spec=(specialist, 1) (permanent free specialist in the city)."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(thread, tech, name, title, people, source, news, text, choice, art, coast=False):
    era = TECHS[tech][0]
    STORIES.append(dict(thread=thread, tech=tech, name=name, era=era, title=title, people=people, source=source,
                        news=news, text=text, events=[choice], art=art, coast=coast))


# ====================================================================================== DATA (the one table)
# Order of the table: era by era.  Ranks are assigned below (4 = the earlier thread of THREADS within the era).

# ------------------------------------------------------------------ E01 Ancient
story('LF', 'TECH_CUISINE', 'ICE_HOUSE_OF_TERQA', 'A house for ice',
      'Zimri-Lim, king of Mari, and the servants of his palace',
      'Wikipedia "Ice house (building)" (fetched, report fetch_055 item 1): a cuneiform tablet from about 1780 BC '
      'records that Zimri-Lim, king of Mari, built an ice house at Terqa "which never before had any king built"; '
      'ice houses of the region kept winter ice for cooling drinks. Terqa lies on the middle Euphrates upstream of '
      'Mari (Wikipedia "Terqa"). NOT stated (not confirmed): the letter about washing the ice, the exact use at Mari.',
      'The king of the %s1_civ_adjective city of %s2_city has built a house to keep ice through the summer.',
      'The king has built at %s2_city something that no king before him ever built: a house for ice. In winter '
      'his servants gather ice and pack it into a deep, shaded store, so that in the burning heat of summer the '
      'palace still has ice, and the king has the deed written down for all time. A clay tablet '
      'of about 1780 BC records that Zimri-Lim, king of Mari on the Euphrates, built such an ice house at Terqa, '
      'which never before had any king built.',
      ev('Serve the court cool drinks all summer.', happyturns=4),
      'A mud-brick palace courtyard on the bank of a broad brown river under a white-hot sky: servants in kilts '
      'carrying blocks of grey ice wrapped in straw down steps into a deep shaded pit roofed with palm beams; a '
      'scribe with a clay tablet; a bearded king holding a cup. Ochre brick, pale ice, deep shadow.')

story('LB', 'TECH_CANDLE_MAKING', 'FEAST_OF_LAMPS', 'The night of the lamps',
      'the people of Sais and of all Egypt, as Herodotus saw them',
      'Herodotus, Histories 2.62 (Macaulay translation, Wikisource; fetched, reports fetch_055 item 2 and fetch_057 '
      'item 3): on the night of the sacrifice at Sais all burn "a multitude of lights in the open air round their '
      'houses"; "the lamps are saucers full of salt and oil mixed, and the wick floats by itself on the surface", '
      'and it burns the whole night; those who do not come to Sais also light lamps that night; the festival is '
      'called the Feast of Lamps (Lychnocaia). Herodotus wrote in the fifth century BC.',
      'On the night of the festival every house of the %s1_civ_adjective city of %s2_city burns lamps until dawn.',
      'Tonight is the great festival of %s2_city, and when the sacrifice is done every household sets out lamps in '
      'the open air around its house: shallow saucers full of salt and oil, with the wick floating on top, that burn '
      'all night long. Those who cannot come to the city keep the night at home and light their own lamps, so that '
      'the whole country glows. Herodotus described this Feast of Lamps at Sais in Egypt in the fifth century BC.',
      ev('Give every household oil for its lamps.', happyturns=4),
      'An Egyptian town of whitewashed mud-brick houses at night beside a temple pylon: rows of small clay saucer '
      'lamps with floating wicks burning on every doorstep, roof and wall, families sitting among them, the Nile a '
      'dark ribbon reflecting a thousand flames. Deep blue night, warm orange points of light.')

# ------------------------------------------------------------------ E02 Classical
story('RR', 'TECH_HZ_AUTOMATA', 'SNAIL_THAT_WALKED_ALONE', 'The snail that walked by itself',
      'Demetrius of Phalerum, governor of Athens, and his critic Demochares',
      'Polybius 12.13.11 (Paton translation, LacusCurtius, fetched, report fetch_055 item 3): Demochares charged '
      'Demetrius of Phalerum with vanity, among other things that "a snail moved by machinery went in front of his '
      'procession, spitting out saliva, and that donkeys were marched through the theatre"; Polybius reports this '
      'while defending Demochares against Timaeus. Wikipedia "Demetrius of Phalerum": governed Athens 317-307 BC. '
      'The festival is not named in the source, so the popup names none.',
      'A snail that crawls by itself led the procession of the %s1_civ_adjective city of %s2_city.',
      'At the festival of %s2_city the governor\'s procession was led by a giant snail that crawled along with no '
      'one pushing it, moved by hidden machinery and spitting slime as it went, and after it donkeys were marched '
      'through the theatre. The crowd gaped; the governor\'s enemies called it vanity. The orator Demochares mocked '
      'Demetrius of Phalerum, who governed Athens from 317 to 307 BC, for just such a snail at the head of his '
      'procession, and the historian Polybius preserved the gibe.',
      ev('Build the snail again for next year\'s festival.', happyturns=4),
      'A Greek festival procession entering a stone theatre: at its head a huge painted wooden snail on hidden '
      'wheels, glistening with a wet trail, behind it garlanded donkeys and a proud governor in a fine cloak; '
      'spectators on the tiers pointing and laughing. Marble white, ivy green, festival red.')

story('LA', 'TECH_SIEGE_WARFARE', 'DIVERS_OF_BYZANTIUM', 'Ships that sailed home by themselves',
      'the divers of Byzantium during the siege by Septimius Severus',
      'Cassius Dio, Roman History 75 (74).12 (Cary translation, LacusCurtius, fetched, report fetch_055 item 4): the '
      'Byzantine divers would "cut their anchors under water and drive in the ships\' sides nails that were '
      'attached by ropes to the friendly shore", so that the ships "appeared to be sailing up all by themselves"; '
      'the siege lasted three years (193-196 AD, the standard dating; Dio gives "three years").',
      'Divers of the besieged %s1_civ_adjective city of %s2_city are stealing the enemy\'s boats from under the water.',
      'An enemy fleet blockades %s2_city, but the city\'s divers have found a way to fight it. They swim out under '
      'the water, cut the anchors of the enemy boats and drive into their hulls nails tied by ropes to the shore; '
      'then the men on shore haul in the ropes, and the besiegers watch their ships sail into the harbour by '
      'themselves, with no wind and no oars. Cassius Dio tells this of the divers of Byzantium, besieged for three '
      'years by Septimius Severus in the 190s AD.',
      ev('Pay the divers a bounty for every boat.', gold=160, rgold=60),
      'A walled harbour city at dusk: a besieging galley drifting toward the city walls without oars or sail, a '
      'rope running from its hull under the dark water; in the foreground a diver\'s head breaking the surface with '
      'a knife in his teeth, soldiers on the wall hauling on the rope. Deep blue water, torchlight, grey stone.',
      coast=True)

# ------------------------------------------------------------------ E03 Medieval
story('RV', 'TECH_HZ_CAMERA_OBSCURA', 'ECLIPSE_ON_THE_WALL', 'The eclipse on the wall',
      'Gemma Frisius, Flemish astronomer and physician',
      'Wikipedia "Camera obscura" (fetched, report fetch_055 item 5): Gemma Frisius observed the solar eclipse of 24 '
      'January 1544 with a camera obscura and published the "first published picture of camera obscura" in De Radio '
      'Astronomico et Geometrico (1545). The place of the observation was not confirmed, so the popup names none.',
      'The scholars of the %s1_civ_adjective city of %s2_city watched an eclipse of the Sun on the wall of a dark room.',
      'An eclipse of the Sun is coming, and the masters of %s2_city know that staring at it would hurt their eyes. '
      'So they shut themselves in a room with the shutters closed and one small hole to the sky. On the '
      'opposite wall the Sun appears upside down, and they watch the Moon bite into it and measure how far. The '
      'Flemish astronomer Gemma Frisius watched the eclipse of 24 January 1544 this way, and the next year printed '
      'the first known picture of such a dark room.',
      ev('Teach every student to watch the sky through a pinhole.', spec=(SCIENTIST, 1)),
      'A dark, bare scholar\'s room in a Flemish town: a beam of light from a small hole in a closed shutter throws '
      'a bright disc of the Sun, with a dark bite out of it, onto the far wall; scholars in black gowns and caps '
      'tracing its edge with a pen and compasses. Black, warm gold light, a thin white beam.')

story('LM', 'TECH_HZ_BARBERING', 'HUNDRED_IN_THE_BATH', 'A hundred in the bath',
      'Charlemagne and his court at Aachen, as Einhard describes them',
      'Einhard, Life of Charlemagne ch. 22 (Turner translation, Fordham Medieval Sourcebook, fetched, report '
      'fetch_055 item 6): he delighted in the warm springs and swam so well that none could surpass him; for this '
      'he built his palace at Aix-la-Chapelle and lived there constantly in his last years; he invited sons, nobles, '
      'friends and at times his bodyguard, "so that a hundred or more persons sometimes bathed with him". Einhard '
      'gives no frequency, so the popup says "often".',
      'The ruler of the %s1_civ_adjective city of %s2_city swims in the hot springs with a hundred guests.',
      'The ruler loves the warm springs of %s2_city and swims there often, so well that nobody can beat '
      'him. He does not bathe alone: he invites his sons, his nobles and his friends, and sometimes even his guards, '
      'so that a hundred or more are in the warm water together. His biographer Einhard wrote this of Charlemagne, '
      'who built his palace at Aachen for the sake of its springs and spent his last years there.',
      ev('Open the springs to the townspeople too.', health=1),
      'A steaming open-air pool fed by hot springs beside a stone palace chapel with an octagonal dome: a crowd of '
      'bearded men swimming and talking in the warm water, a tall king with a white moustache swimming strongly at '
      'the centre, guards\' spears leaning on the wall. Steam, green water, early medieval stone.')

# ------------------------------------------------------------------ E04 Renaissance
story('LE', 'TECH_HZ_POLITICAL_ARITHMETIC', 'TABLEAU_ECONOMIQUE', 'The whole economy on one page',
      'Francois Quesnay, physician at the court of Versailles, and his disciple Mirabeau',
      'Wikipedia "Francois Quesnay" (quoting the 1911 Britannica, fetched, report fetch_055 item 8): the Tableau '
      'was "printed in 1758 in the Palace of Versailles under the king\'s immediate supervision, some of the sheets, '
      'it is said, having been pulled by the royal hand"; Quesnay was physician to Louis XV at Versailles. Mirabeau '
      'named writing, money and the Economical Table the three great inventions: Adam Smith, Wealth of Nations IV.9 '
      '(Wikisource) and the Quesnay page. The zigzag of the annual product between the productive class (farmers), '
      'the proprietors and the sterile class (artisans) is the Tableau\'s well-known form (Wikipedia "Tableau '
      'economique").',
      'The court physician of the %s1_civ_adjective city of %s2_city has drawn the whole economy of the realm on one page.',
      'The old physician of the court of %s2_city has drawn the wealth of the realm as a doctor might draw the '
      'flow of blood: one printed page of zigzag lines showing how the harvest passes each year '
      'from the farmers to the landlords and the craftsmen and back again. His disciples call it the third great '
      'invention of mankind, after writing and money. Francois Quesnay\'s Tableau economique was printed in 1758 in '
      'the palace of Versailles, some sheets, it is said, pulled by the king\'s own hand.',
      ev('Have the table printed for every treasury clerk.', gold=600, rgold=300),
      'An 18th-century study in a French palace: an elderly physician in a powdered wig at a gilded desk, holding up '
      'a printed sheet covered with columns of figures joined by criss-crossing zigzag lines; a young nobleman '
      'leaning over his shoulder in admiration; a small printing press in the corner. Cream, gold, ink black.')

story('LQ', 'TECH_HZ_AIR_PRESSURE', 'POT_THAT_WOULD_NOT_BURST', 'The pot that would not burst',
      'Denis Papin, French physicist in London',
      'Wikipedia "Denis Papin", "Pressure cooking", "Steam digester" (fetched, report fetch_055 item 7): in 1679 Papin '
      'invented the steam digester, the ancestor of the pressure cooker, "a vessel with a safety valve". Papin '
      'worked in London with Robert Boyle and the Royal Society in those years (VERIFY RESOLVED by the reviewer '
      '2026-11-28, Wikipedia "Denis Papin": "he first visited London in 1675, where he worked with Robert Boyle from '
      '1676 to 1679 ... During this period, Papin invented the steam digester, a type of pressure cooker with a '
      'safety valve. He first addressed the Royal Society in 1679 on the subject of his digester, and remained mostly '
      'in London"). REJECTED after two fetches: John Evelyn\'s supper of 12 April 1682 '
      '("bones as soft as cheese") - no fetched page confirmed it, so the story no longer tells it.',
      'An inventor of the %s1_civ_adjective city of %s2_city has built a cooking pot that lets off its own steam.',
      'A French inventor working in %s2_city has built a new kind of cooking pot: an iron vessel whose lid is '
      'clamped down so tight that the steam cannot escape, so that the water inside grows far hotter than in any open '
      'pot. Such a pot might burst, so he has given it a valve that opens by itself and lets out steam before the '
      'pressure grows too great. Denis Papin built this steam digester, the ancestor of the pressure cooker, with its '
      'safety valve, in London in 1679.',
      ev('Cook nourishing broth for the city\'s poor.', health=1),
      'A candle-lit workshop of the 1670s: a squat iron pot on a brazier with a heavy screw clamp on its lid and a '
      'small valve on a lever puffing a jet of steam; a Frenchman in a long wig and gentlemen of science watching '
      'from a safe distance. Dark wood, black iron, white steam, candlelight.')

# ------------------------------------------------------------------ E05 Industrial
story('RX', 'TECH_HZ_NATURAL_SELECTION', 'GRANDFATHER_OR_GRANDMOTHER', 'Grandfather or grandmother?',
      'Samuel Wilberforce and Thomas Henry Huxley at the Oxford meeting of 1860',
      'Wikipedia "1860 Oxford evolution debate" (fetched, report fetch_055 item 9): Saturday 30 June 1860 at the '
      'Oxford University Museum during the British Association meeting (the lead says 7 July; the body and the '
      'standard histories say 30 June); more than a thousand people; Wilberforce asked whether it was through his '
      'grandfather or grandmother that Huxley claimed descent from a monkey; Huxley would not be ashamed to have a '
      'monkey for his ancestor, but would be ashamed to be connected with a man who used his great gifts to obscure '
      'the truth; no verbatim record exists.',
      'A bishop and a biologist of the %s1_civ_adjective city of %s2_city have argued about monkeys before a packed hall.',
      'Over a thousand people packed a hall at %s2_city to hear a new book on the origin of species '
      'debated. The bishop, a famous orator, asked a young biologist if it was through his '
      'grandfather or his grandmother that he claimed descent from a monkey. The biologist answered that he would not '
      'be ashamed of a monkey for an ancestor, but of a man who used great gifts to obscure the truth. So Samuel '
      'Wilberforce and Thomas Huxley clashed at Oxford on 30 June 1860; no exact record was kept.',
      ev('Print both speeches and sell them on the street.', gold=1000, rgold=500),
      'A crowded Victorian lecture room in a Gothic museum with iron and glass: a portly bishop in black gown and '
      'white sleeves on his feet, smiling; a young dark-haired scientist rising to answer; ladies waving '
      'handkerchiefs, students in the gallery. Grey stone, gaslight, black and white clerical dress.')

story('RQ', 'TECH_HZ_POLAR_EXPLORATION', 'NANSEN_AT_CAPE_FLORA', 'You are Nansen, are you not?',
      'Fridtjof Nansen, Hjalmar Johansen and Frederick Jackson',
      'Wikipedia "Nansen\'s Fram expedition" (fetched, report fetch_055 item 10): Nansen and Johansen left the Fram '
      'on 14 March 1895 for the pole with dogs, sledges and kayaks, turned back, wintered on Franz Josef Land in a '
      'hut of stones and walrus skins, and at Cape Flora on 17 June 1896, after hearing a dog bark, met Frederick '
      'Jackson of an English expedition: "You are Nansen, aren\'t you?" - "Yes, I am Nansen."',
      'Two explorers of the %s1_civ_adjective city of %s2_city, long given up for lost on the polar ice, have walked into a camp.',
      'Fifteen months ago two men of %s2_city left their ship, frozen in the drifting ice, for the North Pole with '
      'dogs, sledges and kayaks. They turned back, wintered in a hut of stones and walrus hide, and this '
      'June one of them heard a dog bark. An English expedition was camped there, and its leader stared at the '
      'ragged stranger: you are Nansen, are you not? Yes, I am Nansen. Fridtjof Nansen and Hjalmar Johansen '
      'met Frederick Jackson at Cape Flora in Franz Josef Land on 17 June 1896.',
      ev('Ring the bells for their homecoming.', happyturns=5),
      'An Arctic shore of black basalt cliffs and pack ice under a low sun: a ragged man with a long beard and soot-'
      'blackened face, in torn fur, shaking hands with a neat Englishman in a tweed cap; dogs and a wooden hut '
      'behind. White ice, black rock, a pale gold sky.')

# ------------------------------------------------------------------ E06 Atomic
story('RQ', 'TECH_HZ_BATHYSCAPHES', 'BOLT_ACROSS_THE_DECK', 'The bolt that shot across the deck',
      'William Beebe, Otis Barton and the crew of the Bathysphere',
      'Wikipedia "Bathysphere" (fetched, report fetch_055 item 11): in 1932 an unmanned test dive brought the sphere '
      'up nearly full of water under pressure; as the hatch was opened "the brass bolt hurtled into the steel winch '
      'thirty feet away across the deck and sheared a half-inch notch", followed by "a solid cylinder of water"; '
      'the dives were made off Bermuda (Nonsuch Island) by William Beebe and Otis Barton (same page; RQ notes).',
      'A diving sphere of the %s1_civ_adjective city of %s2_city came back from an empty test dive full of water.',
      'Before anyone rides in it, the steel diving sphere of %s2_city is lowered empty on its cable. It comes back '
      'heavy: it is nearly full of water, held in by the pressure of the deep. The crew begin to loosen the hatch; '
      'the brass bolt shoots thirty feet across the deck into the steel winch and cuts a notch in it, and a solid '
      'column of water follows. William Beebe and Otis Barton saw this happen to their Bathysphere off Bermuda in '
      '1932, and dived in it all the same.',
      ev('Rebuild the hatch, and test it twice.', spec=(ENGINEER, 1)),
      'The deck of a small ship at sea: a round steel diving ball with three thick quartz windows hanging from a '
      'crane, a hatch bolt flying through the air trailing a white jet of water, crewmen ducking; a big steel winch '
      'drum behind. Steel grey, sea blue, a white spray.')

story('LE', 'TECH_HZ_GAME_THEORY', 'MEET_ME_IN_NEW_YORK', 'Meet me in New York',
      'Thomas Schelling and the students he questioned',
      'Wikipedia "Focal point (game theory)" (fetched, report fetch_055 item 12): Schelling asked students where and '
      'when to meet a stranger in New York without communicating; the most common answer was noon at (the '
      'information booth at) Grand Central Terminal; reported in The Strategy of Conflict (1960).',
      'Most students of the %s1_civ_adjective city of %s2_city chose the same place and hour to meet a stranger.',
      'A professor of %s2_city set his students a puzzle: you must meet a stranger in New York tomorrow, but '
      'neither of you knows where or when, and you cannot speak beforehand. Where do you go? Most gave the same '
      'answer: the information booth at Grand Central Terminal, at twelve noon. People can agree without a word when '
      'one answer stands out to both of them. Thomas Schelling reported the experiment in The Strategy of Conflict '
      'in 1960, and such answers are now called focal points.',
      ev('Hold the great market at the same hour every week.', gold=1500, rgold=700),
      'The vast main hall of a great railway terminal at noon, sunbeams slanting through high arched windows onto '
      'a round information booth with a four-faced clock on top; two strangers in 1950s coats approaching it from '
      'opposite sides, recognising each other. Marble cream, gold light, dark crowds.')

# ------------------------------------------------------------------ E07 Information
# Reviewer r11-rev-m2 (2026-11-28): the final plan moved TECH_HZ_DIGITAL_IMAGING into the Atomic era (column 119),
# which broke the two-per-era layout; the story stays in the Information era on the Screen's own Information
# technology TECH_HZ_VOLUMETRIC_CAPTURE (column 137): pictures sent and rebuilt as numbers.
story('RV', 'TECH_HZ_VOLUMETRIC_CAPTURE', 'MARS_BY_NUMBERS', 'Mars by numbers',
      'the engineers who received the first pictures from Mariner 4',
      'Wikipedia "Mariner 4" (fetched, report fetch_055 item 13; re-read by the reviewer 2026-11-28: "the team used a '
      'pastel set from an art supply store to hand-color (paint-by-numbers style) a numerical printout of the raw '
      'pixels"): flyby of Mars on 14 and 15 July 1965, the first close-up pictures of another planet, sent as digital '
      'data. Not stated (not confirmed): the place of the colouring, "strips".',
      'Engineers of the %s1_civ_adjective city of %s2_city coloured the first close picture of Mars by hand.',
      'A probe flying past Mars is sending home the first close pictures of the planet, not as photographs but as '
      'long runs of numbers, each one the brightness of a single dot. The engineers at %s2_city cannot wait for '
      'the computers to turn them into a picture. They print the numbers out, buy a set of pastels at an art supply '
      'shop and colour each number by hand, like a painting by numbers. So the first picture from Mariner 4 was '
      'seen in July 1965.',
      ev('Frame the pastel picture in the city hall.', happyturns=5),
      'A 1960s engineering office at night: long sheets of printout covered with numbers pinned side by side on a '
      'board, three engineers in white shirts and ties colouring them with pastel sticks in browns, oranges and '
      'yellows, a rough image of a planet\'s edge emerging. Fluorescent light, paper white, Mars orange.')

story('LQ', 'TECH_HZ_QUANTUM_ENTANGLEMENT', 'NATURE_ISNT_CLASSICAL', 'Nature is not classical',
      'Richard Feynman and his lecture Simulating Physics with Computers',
      'Wikipedia "Quantum simulator" (reference list, fetched, report fetch_057 item 2): R. P. Feynman, "Simulating '
      'Physics with Computers", International Journal of Theoretical Physics 21 (1982) 467-488; the article is the '
      'origin of the idea that quantum systems should be simulated by a quantum computer (Wikipedia "Quantum '
      'computing": "Feynman\'s 1982 conjecture"). Wikiquote "Richard Feynman" places the closing words "Nature isn\'t '
      'classical, dammit, and if you want to make a simulation of nature, you\'d better make it quantum mechanical" '
      'on p. 486 (VERIFY RESOLVED by the reviewer 2026-11-28: Wikiquote "Richard Feynman", read in full, prints these '
      'words from the paper; the popup\'s paraphrase "nature is not classical, and a simulation of nature had better '
      'be quantum mechanical" is faithful and quotes nothing). The '
      'conference of May 1981 at Endicott House was not confirmed, so the popup names only the printed lecture.',
      'A physicist of the %s1_civ_adjective city of %s2_city says that computers must become quantum to copy nature.',
      'A famous physicist of %s2_city has argued that no ordinary computer can imitate nature for long, because '
      'nature follows quantum rules: particles become entangled, so that one cannot be described without the '
      'others, and the bookkeeping grows too fast for any machine. Build the computer out of quantum things '
      'instead, he says, for nature is not classical, and a simulation of nature had better be quantum mechanical. '
      'Richard Feynman made this case in his lecture Simulating Physics with Computers, printed in 1982.',
      ev('Give the young listeners a laboratory of their own.', spec=(SCIENTIST, 1)),
      'A lecture room with tall windows: a lively grey-haired physicist at a blackboard covered with arrows, boxes '
      'and wavy lines, gesturing; a small audience of scientists in sweaters on folding chairs; green trees '
      'outside. Chalk white, warm wood, spring green.')

# ------------------------------------------------------------------ E08 Nanotech (vignettes)
# Reviewer r11-rev-m2 (2026-11-28): the final plan moved TECH_HZ_GENE_DRIVES into the Transhuman era (column 165);
# the Helix has no Nanotech technology, so the story keeps its era on the fitting LIVE Nanotech technology
# TECH_HZ_DE_EXTINCTION (round 8, column 144: genetics in the service of conservation).
story('RX', 'TECH_HZ_DE_EXTINCTION', 'THE_ISLAND_AND_THE_MICE', 'The island and the mice',
      'a future conservation team, after the gene-drive proposal of 2003',
      'Wikipedia "Gene drive" (fetched, report fetch_055 item 15): gene drives proposed by Austin Burt in 2003; a '
      'model of 2022 found that releasing 256 drive-carrying mice could eliminate an island population of 200,000 '
      'in about 25 years. Wikipedia "Gough Island": introduced house mice prey on the chicks of the Tristan albatross '
      'and the Atlantic petrel. Not stated (not confirmed): "eaten alive", caged-insect trials. The vignette is the '
      'future of the game: an island governed by the city, no real island named.',
      'The %s1_civ_adjective city of %s2_city will release a gene drive to save the seabirds of one island.',
      'On a remote island governed from %s2_city, house mice brought by ships prey on the chicks of albatrosses and '
      'petrels in their nests. Poison would also kill the island\'s own birds, so the biologists will release mice '
      'carrying a gene drive: a piece of DNA that copies itself so that nearly all the young inherit it, and that '
      'leaves the daughters unable to breed. Such drives were proposed in 2003; a study of 2022 found that 256 such '
      'mice could clear an island of 200,000 in about twenty-five years.',
      ev('Let the islanders choose the day of release.', happy=1),
      'A windswept subantarctic island of green tussock and cliffs: a large white albatross sitting on a mud nest, '
      'biologists in red parkas setting a small wire cage on the grass, a research hut and a ship offshore under '
      'grey cloud. Wet green, white feathers, red jackets.')

# Reviewer r11-rev-m2 (2026-11-28): the first vignette (TWO_HOURS_A_DAY) repeated the Mirror's own Microgravity
# Fitness text (bone loss of one to one and a half percent a month, two hours a day on the station's treadmill,
# cycle and resistive device). REPLACED by a scene built on a countermeasure no pack text tells: the Soviet load
# suit ("Penguin Suit") of the late 1960s.
story('LM', 'TECH_HZ_MICROGRAVITY_FITNESS', 'SUIT_THAT_PULLS', 'A suit that pulls',
      'future crews of long flights, after the Soviet Penguin Suit of the late 1960s',
      'Wikipedia "Adeli suit" (read by the reviewer 2026-11-28): "a special elastic suit, invented by the Russian '
      'Center for Aeronautical and Space Medicine in the late 1960s"; "a fully functional prototype ... called the '
      '"Penguin Suit"", which "provided deep compression force on the skin, muscle, and bone even in weightlessness"; '
      'the ADELI suit derived from it "was first tested in 1971" and "is currently used to treat children with '
      'physical disabilities resulting from cerebral palsy". Wikipedia "Weightlessness": a penguin suit "contains '
      'sewn-in elastic bands to maintain a stretch load on antigravity muscles". Searched in every GameText: told '
      'nowhere.',
      'Crews from the %s1_civ_adjective city of %s2_city will wear suits that keep their muscles working all day in '
      'space.',
      'Without weight, the bones and muscles of a crew in space waste away, and nobody can spend all day on the '
      'machines. So the crews that leave %s2_city for the long flights will work in close suits with '
      'elastic bands sewn in from shoulder to foot, so that the muscles which hold a body upright on Earth must keep '
      'pulling against them all day. Soviet space doctors designed such a load suit, the Penguin Suit, in the '
      'late 1960s; its descendant now treats children with cerebral palsy.',
      ev('Build an exercise hall for the crews and the city.', health=1),
      'Inside a white cylindrical space station module: two crew members at work in snug blue-grey suits crossed by '
      'visible elastic bands from shoulders to boots, one adjusting a buckle at the ankle of the other; an exercise '
      'cycle in the background, floating tools. White, slate blue, metal grey.')

# ------------------------------------------------------------------ E09 Transhuman (vignettes)
# Reviewer r11-rev-m2 (2026-11-28): the final plan dropped TECH_HZ_INDUCED_TORPOR and the Frost has no Transhuman
# technology, so the story keeps its era on the fitting LIVE Transhuman technology TECH_CRYONICS (column 155: the
# medicine of cold). Two unconfirmed details (one waking crewmate; no galley and no gym) were taken out.
story('LF', 'TECH_CRYONICS', 'CREW_ASLEEP_TO_MARS', 'A crew that sleeps to Mars',
      'future crews of long voyages, after the torpor-habitat studies for NASA (2013, 2016)',
      'NASA NIAC pages (fetched, report fetch_057 item 5): "Torpor Inducing Transfer Habitat for Human Stasis to '
      'Mars", Phase I 2013 (crew habitat mass "5-7 mt ... compared to 20-50 mt"), Phase II 2016 ("non-cryonic torpor '
      'sleep states", "prolonged hypothermia"). Not stated (not confirmed): intravenous feeding, the medical use of '
      'cooling after cardiac arrest, a waking crewmate, the galley and gym.',
      'The doctors of the %s1_civ_adjective city of %s2_city will send a crew to Mars asleep.',
      'The doctors of %s2_city will send the next crew to Mars asleep. Cooled a few degrees below normal body '
      'temperature, the travellers will lie in a deep, slow sleep for days at a time while machines watch over them. '
      'A sleeping crew needs far less room, and its living quarters can weigh five to seven tonnes instead of twenty '
      'to fifty. Studies for NASA in 2013 and 2016 proposed such a torpor habitat for the voyage to Mars; nobody has '
      'yet slept so long.',
      ev('Give the sleep researchers a ward of their own.', health=1),
      'A dim, quiet spacecraft cabin: four crew members lying in padded bays under thin silver blankets with '
      'monitor wires, faint frost-blue light, one awake crew member in shirt sleeves checking a screen; Mars a small '
      'red disc through a porthole. Ice blue, silver, a red dot.')

story('LA', 'TECH_HZ_EXTRATERRESTRIAL_SUBMERSIBLES', 'SUBMARINE_FOR_KRAKEN_MARE', 'A submarine for a sea of methane',
      'future engineers, after the Titan submarine study for NASA (2014)',
      'NASA, "Titan Submarine: Exploring the Depths of Kraken" (14 June 2014, NIAC, Oleson, Glenn Research Center; '
      'fetched, report fetch_057 item 4): a fully autonomous submarine for Kraken Mare, "sprawling over some 1000 km, '
      'with depths estimated at 300 m"; Wikipedia "Titan Submarine": NIAC Phase I 2014, Kraken or Ligeia Mare. '
      'Kraken Mare is a sea of liquid hydrocarbons, chiefly methane and ethane (live pack text FB5 Kraken Mare Port). '
      'Not stated (not confirmed): mission length, carrier, direct-to-Earth link, sea temperature.',
      'The %s1_civ_adjective city of %s2_city will send a submarine to the methane sea of Titan.',
      'The engineers of %s2_city are building a submarine for a sea no ship has ever sailed: Kraken Mare on Titan, '
      'the largest moon of Saturn, a sea of liquid methane and ethane some thousand kilometres across and perhaps '
      'three hundred metres deep. Far beyond the reach of any order from home, it will steer itself, sound the '
      'depths, taste the liquid and map the shores. Engineers of NASA sketched such a fully autonomous submarine for '
      'Kraken Mare in 2014.',
      ev('Give the sea scientists a share of the honours.', spec=(SCIENTIST, 1)),
      'An orange-hazed sky over a dark, glassy methane sea: a long slim submarine with a dish antenna on its back '
      'surfacing beside low ice hills, faint ripples, Saturn hidden by haze. Burnt orange, black liquid, pale ice.')

# ------------------------------------------------------------------ E10 Stellar (vignettes)
story('LB', 'TECH_HZ_INTERSTELLAR_LASER_LINKS', 'LASER_BEACON', 'A beacon of one colour',
      'future signal engineers, after the proposal of Robert Schwartz and Charles Townes (1961)',
      'Wikipedia "Search for extraterrestrial intelligence" (Optical SETI section, fetched, reports fetch_055 item '
      '19 and fetch_057 item 6): Robert Schwartz and Charles Townes, "Interstellar and Interplanetary Communication by '
      'Optical Masers", Nature, 1961. Townes as a co-inventor of the maser and laser is standard history (Nobel '
      'prize 1964). Not stated (not confirmed or contradicted): that a laser would outshine the Sun; nanosecond '
      'pulses. A laser beam spreads far less than a radio beam from a dish of the same size (shorter wavelength) - '
      'textbook optics.',
      'The beacon of the %s1_civ_adjective city of %s2_city will signal to the nearest stars with laser light.',
      'The beacon of %s2_city will speak to the probes at the nearest stars with light. A great laser behind a '
      'mirror many metres wide will send its messages as flashes of one pure colour, in a beam that spreads far less '
      'than any radio beam and so carries more of its power to the target, years away. The physicists Robert '
      'Schwartz and Charles Townes, a pioneer of the laser, proposed signalling between the stars with such beams '
      'in the journal Nature in 1961.',
      ev('Fire the first flash at a festival of the whole city.', happyturns=6),
      'A vast dish-shaped mirror on a dark airless plain, a thin brilliant green beam rising from it straight into a '
      'star-filled sky toward one bright star; small figures in spacesuits watching from a ridge. Black sky, emerald '
      'line, silver mirror.')

story('RR', 'TECH_FUSION_SPACECRAFT', 'WARDENS_OF_THE_STARSHIP', 'Robots that mend the starship',
      'future engineers, after the Project Daedalus study (1973-1978)',
      'Wikipedia "Project Daedalus" (fetched, report fetch_055 item 20): a study of the British Interplanetary '
      'Society, 1973-1978, for an uncrewed fusion rocket to fly to Barnard\'s Star in about 50 years; it would carry '
      '"a number of robot wardens" for repairs during the flight. Not stated (not confirmed): the number and mass of '
      'the wardens. The live wonder Project Daedalus (AO) describes the engine and the flight, not the wardens.',
      'The starship of the %s1_civ_adjective city of %s2_city will carry robots to repair it on its long flight.',
      'The probe that %s2_city will send to a nearby star must fly for half a century with nobody aboard to mend '
      'what breaks. So it will carry wardens: robots that move about the ship on their own, inspect it, and replace '
      'failed parts from a store of spares, years away from any help. The members of the '
      'British Interplanetary Society who drew Project Daedalus, an uncrewed fusion probe to Barnard\'s Star, gave '
      'their ship such robot wardens in a study of 1973 to 1978.',
      ev('Give the engineers who built the wardens a workshop.', spec=(ENGINEER, 1)),
      'A huge skeletal starship of spherical fuel tanks and a wide engine bell drifting in deep space; two squat '
      'many-armed robots crawling along its truss, one opening an access panel and lifting out a component. '
      'Black space, gold foil, cold starlight.')


# ====================================================================================== ORDER and RANKS
STORIES.sort(key=lambda s: (s['era'], THREADS.index(s['thread'])))
_by_era = collections.defaultdict(list)
for _s in STORIES:
    _by_era[_s['era']].append(_s)
for _e, _lst in _by_era.items():
    for _i, _s in enumerate(_lst):
        _s['rank'] = RANKS[_i] if _i < len(RANKS) else -1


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
    gen = 'Generated by HorizonsDev/staging/EC/_work/gen_ec.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch EC (round 11 Grandeur): stories of the threads RX RR RV RQ LB LF LQ LE LM LA, one true episode (or, from the Nanotech era on, a vignette built on a real proposal) per trigger, two per era, pacing ranks 4 and 5 (stories_EC.tsv). iWeight -1, paced by the PythonCanDo hook %s of batch LG. %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch EC (round 11 Grandeur): the one choice of each story (a city effect on the picked city, no cost). Pure XML. %s -->' % gen,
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
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind, s in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s)\t%s' % (art_id(s), s['title'], ttype(s), s['art']))
    pace = ['trigger\tera\trank\tthread\ttech']
    for s in STORIES:
        pace.append('%s\t%d\t%d\t%s\t%s' % (ttype(s), s['era'], s['rank'], s['thread'], s['tech']))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % BATCH), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % BATCH), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art)
    write(os.path.join(OUT, 'stories_%s.tsv' % BATCH), pace)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (55, 90)
EFFECT_KEYS = ('gold', 'rgold', 'happy', 'health', 'happyturns', 'spec')
LIVE_SPECS = (PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER, CELEBRITY)


def words(x):
    return len(x.split())


def live_col(tech):
    x = GRIDCOL.get(tech, ('', ''))[0]
    return int(x) if x.isdigit() else None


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
    if WEIGHT != -1 or HOOK != 'hzGrandeurStoryTurn':
        problems.append('iWeight -1 and the pacer hzGrandeurStoryTurn are required')
    if len(STORIES) != 20:
        problems.append('%d stories (want 20)' % len(STORIES))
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
    for e in range(1, 11):
        if per_era.get(e, 0) != 2:
            problems.append('era %02d has %d stories (want 2)' % (e, per_era.get(e, 0)))
    for e, lst in _by_era.items():
        if sorted(x['rank'] for x in lst) != list(RANKS):
            problems.append('era %02d: ranks %s (want 4 and 5)' % (e, sorted(x['rank'] for x in lst)))
    for s in STORIES:
        nm = s['name']
        if not re.match(r'^[A-Z0-9]+(_[A-Z0-9]+)*$', nm):
            problems.append('%s: name is not upper-case ASCII with underscores' % nm)
        era, src, owner = TECHS[s['tech']]
        if src in ('plan', 'draft'):
            if owner != s['thread']:
                problems.append('%s: %s is a round-11 technology of %s, not of %s' % (nm, s['tech'], owner, s['thread']))
        else:
            # a live technology: allowed only where the thread has no technology of this era (decision 11)
            own = [t for t, v in TECHS.items() if v[1] in ('plan', 'draft') and v[2] == s['thread'] and v[0] == era]
            if own:
                problems.append('%s: the thread has its own technology in this era (%s) - use it' % (nm, ', '.join(own)))
            c = live_col(s['tech'])
            if c is not None and c <= CUTOFF_COL:
                problems.append('%s: %s is at live column %d (cut-off %d)' % (nm, s['tech'], c, CUTOFF_COL))
            if c is None and not s['tech'].startswith('TECH_HZ_') and s['tech'] not in GRIDCOL:
                problems.append('%s: %s has no column in the grid' % (nm, s['tech']))
        if len(s['events']) != 1:
            problems.append('%s: %d choices (want exactly 1)' % (nm, len(s['events'])))
        for i, e in enumerate(s['events'], 1):
            if set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'}:
                problems.append('%s_%d: unknown or forbidden effect %s' % (nm, i, sorted(set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'})))
            if not any(e.get(k) for k in EFFECT_KEYS):
                problems.append('%s_%d: no effect at all' % (nm, i))
            for k in EFFECT_KEYS:
                v = e.get(k)
                if k == 'spec':
                    continue
                if v is not None and v < 0:
                    problems.append('%s_%d: negative %s (a cost)' % (nm, i, k))
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            gain = (e.get('gold') or 0) + (e.get('rgold') or 0)
            if gain > GOLD_GAIN_MAX[s['era']]:
                problems.append('%s_%d: gold gain %d above the era envelope %d' % (nm, i, gain, GOLD_GAIN_MAX[s['era']]))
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
        if s['source'].startswith('SOURCE-'):
            problems.append('%s: source not written yet' % nm)
        if s['era'] in FUTURE_ERAS and ' will ' not in s['text']:
            problems.append('%s: a future-era vignette should be in the future tense' % nm)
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


def table():
    rows = ['| E | rank | Thread | Technology (source; until) | Story | City | Choice | People | Source |',
            '|---|---|---|---|---|---|---|---|---|']
    for s in STORIES:
        city = 'pop >= %d%s' % (MIN_POP[s['era']], ', coast' if s['coast'] else '')
        ch = ' / '.join('%s (%s)' % (e['desc'], describe(e)) for e in s['events'])
        rows.append('| %02d | %d | %s | %s (%s; until %s) | %s | %s | %s | %s | %s |' % (
            s['era'], s['rank'], s['thread'], s['tech'], TECHS[s['tech']][1],
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], city, ch, s['people'], s['source']))
    return '\n'.join(rows)


NOTES_PATH_HEAD = os.path.join(HERE, 'notes_head_ec.md')
NOTES_PATH_TAIL = os.path.join(HERE, 'notes_tail_ec.md')


def write_notes():
    head = open(NOTES_PATH_HEAD, encoding='ascii').read() if os.path.isfile(NOTES_PATH_HEAD) else '# Batch EC\n\n'
    tail = open(NOTES_PATH_TAIL, encoding='ascii').read() if os.path.isfile(NOTES_PATH_TAIL) else ''
    with open(os.path.join(OUT, 'notes_%s.md' % BATCH), 'w', encoding='ascii', newline='\n') as f:
        f.write(head.rstrip('\n') + '\n\n## 2. The stories (generated table; sources of every claim)\n\n' + table() +
                '\n\n' + tail)


if __name__ == '__main__':
    probs = check()
    build()
    write_notes()
    print('technologies: %s' % ', '.join('%s=%s' % (s['tech'], TECHS[s['tech']][1]) for s in STORIES))
    print('stories %d; events %d; text keys %d' % (len(STORIES), sum(len(s['events']) for s in STORIES), len(texts())))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    for s in STORIES:
        print('  %-48s rank %d body %3d words, news %2d words' % (tname(s), s['rank'], words(s['text']), words(s['news'])))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
