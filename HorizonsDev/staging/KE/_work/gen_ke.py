# -*- coding: utf-8 -*-
"""gen_ke.py - single source of truth for Horizons batch KE (round 12 "Worldwright", Act I Earthworks: 30 true stories
of earth and water, as random events).

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_KE_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_KE_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_KE_CIV4GameText.xml
    stories_KE.tsv          pacer rows in round 11's format (trigger era rank thread tech) for batch KP
    art_KE.tsv              30 event pictures (round 11's request format: id kind subject brief), 256 x 256
    _work/stories_KE.tsv    the final story table (every field, the status against the plan, the sources)
    _work/art_KE.tsv        the same rows as art_KE.tsv (the brief asks for it in _work)

Pattern: round 11's story batches (staging/EA, EB, EC: gen_e?.py) and round 8's ZD (two or more choices), with the
round-12 rules (CONTENT_PLAN_R12 F, DECISIONS_R12 6 and 11, the KE brief):
  * Type EVENTTRIGGER_HZ_KE_E<nn>_<NAME>, choices EVENT_HZ_KE_E<nn>_<NAME>_1 and _2; <nn> = era number of the trigger
    technology, read at run time (round-12 thread technologies: content/r12/plan/tech_types_KT.tsv of batch KT, else
    the plan's techs.tsv; live technologies: the plan's grid of the live game) - never typed by hand;
  * iWeight -1, PythonCanDo hzWorldwrightStoryTurn (the CvRandomEventInterface wrapper of HzWorldwright.storyTurn,
    batch KP; same contract as round 11's hzGrandeurStoryTurn), not recurring, iPercentGamesActive 100;
  * AndPreReqs = exactly one technology, at live column 27 or later (decision 6); ObsoleteTechs = the era gateway two
    eras later; bPickCity 1 + iMinPopulation by era; stories of the sea also need a coast plot;
  * TWO choices, both city events on the picked city, of two different kinds: gold (game-speed scaled), culture (city),
    a free Engineer (= production) or another free live specialist (= great-people points).  At least one choice costs
    nothing and can always be applied (no culture: a culture choice is refused in a city near the int32 culture
    ceiling, and a popup without an available choice would re-fire every turn).  Never food, a property, tech,
    iTechPercent, BuildingExtra*, pillage, AdditionalEvents.
Everything is declared in the DATA table; do not hand-edit the XML.
Run:  python gen_ke.py [--table]
"""
import os, re, sys, csv, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
STAGING = os.path.dirname(OUT)
HZ = os.path.dirname(STAGING)
R12 = os.path.join(HZ, 'content', 'r12')
KT_TYPES = os.path.join(R12, 'plan', 'tech_types_KT.tsv')
PLAN_TECHS = os.path.join(R12, 'plan', 'techs.tsv')
GRID = os.path.join(R12, 'plan', '_work', 'tech_grid.tsv')
BATCH = 'KE'
THREAD = 'KE'           # round 11's pacer file has a thread column; KE's stories belong to no thread
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
WEIGHT = -1
HOOK = 'hzWorldwrightStoryTurn'     # CvRandomEventInterface wrapper -> HzWorldwright.storyTurn (batch KP)
COAST = 'TERRAIN_COAST'
CUTOFF_COL = 26         # DECISIONS_R12 6: nothing at column 26 or earlier
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION',
        'NANOTECH', 'TRANSHUMAN', 'STELLAR']
ERA_ALIAS = {'GALACTIC': 'STELLAR', 'FUTURE': 'NANOTECH'}
GATEWAYS = [None, 'TECH_SEDENTARY_LIFESTYLE', 'TECH_CLASSICAL_LIFESTYLE', 'TECH_MEDIEVAL_LIFESTYLE',
            'TECH_RENAISSANCE_LIFESTYLE', 'TECH_INDUSTRIAL_LIFESTYLE', 'TECH_ATOMIC_LIFESTYLE',
            'TECH_INFORMATION_LIFESTYLE', 'TECH_NANOTECH_LIFESTYLE', 'TECH_TRANSHUMAN_LIFESTYLE',
            'TECH_GALACTIC_LIFESTYLE']
# CONTENT_PLAN_R12 F: Ancient 4, Classical 4, Medieval 4, Renaissance 5, Industrial 5, Atomic 6, Information 2.
PLAN_PER_ERA = {1: 4, 2: 4, 3: 4, 4: 5, 5: 5, 6: 6, 7: 2}
MAX_RANKS = 6           # round 11's contract: period 48 = 8 turns x 6 ranks
MIN_POP = {0: 2, 1: 3, 2: 4, 3: 5, 4: 6, 5: 8, 6: 10, 7: 12, 8: 14, 9: 14, 10: 14}
# Round 11's era table (round 8's ZD envelope): the maximum gold gain and city culture per choice.
GOLD_GAIN_MAX = {0: 60, 1: 120, 2: 250, 3: 350, 4: 1000, 5: 1800, 6: 2500, 7: 5000, 8: 8000, 9: 12000, 10: 12000}
CULTURE_MAX = {0: 120, 1: 200, 2: 300, 3: 300, 4: 800, 5: 1000, 6: 1500, 7: 3000, 8: 4000, 9: 6000, 10: 6000}
# What KE gives per era: about 70 percent of the envelope (two choices, the player picks).
GOLD = {1: (70, 40), 2: (150, 80), 3: (200, 100), 4: (500, 250), 5: (900, 400), 6: (1200, 600), 7: (2400, 1100)}
CULT = {1: 120, 2: 180, 3: 200, 4: 500, 5: 650, 6: 1000, 7: 2000}
PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER = (
    'SPECIALIST_PRIEST', 'SPECIALIST_ARTIST', 'SPECIALIST_SCIENTIST', 'SPECIALIST_MERCHANT', 'SPECIALIST_ENGINEER')
LIVE_SPECS = (PRIEST, ARTIST, SCIENTIST, MERCHANT, ENGINEER)


def _tsv(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def era_index(name):
    e = (name or '').strip().upper().replace('C2C_ERA_', '')
    e = ERA_ALIAS.get(e, e)
    return ERAS.index(e)


def read_techs():
    """Technology -> (era number, column, source).  Live: the plan's grid (live game).  Round 12: the plan's techs.tsv,
    overlaid by batch KT's tech_types_KT.tsv once it exists (KT places the technologies; its file wins)."""
    out = {}
    for r in _tsv(GRID):
        if (r.get('disabled') or '0').strip() == '0' and (r.get('col') or '').strip().isdigit():
            try:
                out[r['type'].strip()] = (era_index(r['era']), int(r['col']), 'live')
            except ValueError:
                pass
    for r in _tsv(PLAN_TECHS):
        out[r['type'].strip()] = (era_index(r['era']), int(r['col']), 'plan r12')
    if os.path.isfile(KT_TYPES):
        try:
            for r in _tsv(KT_TYPES):
                t = (r.get('type') or '').strip()
                if t and (r.get('column') or '').strip().isdigit():
                    out[t] = (era_index(r['era']), int(r['column']), 'KT')
        except Exception:       # a half-written file: keep the plan
            pass
    return out


TECHS = read_techs()
STORIES = []


def gold(era):
    g, r = GOLD[era]
    return dict(gold=g, rgold=r)


def ev(desc, **fx):
    """One choice.  Effects: gold + rgold (iGold / iRandomGold, game-speed scaled), culture (city iCulture),
    spec=(specialist, 1) (permanent free specialist in the picked city: Engineer = production, the others = great
    people points)."""
    d = dict(fx)
    d['desc'] = desc
    return d


def story(n, era, techs, name, title, status, date_place, people, source, news, text, events, art, coast=False):
    """era: the era the plan gives the story (CONTENT_PLAN_R12 F); techs: the trigger technology, or a list of them in
    order of preference - the first that is in that era is used (batch KT is still placing its technologies)."""
    cands = techs if isinstance(techs, (list, tuple)) else [techs]
    tech = None
    for t in cands:
        if t in TECHS and TECHS[t][0] == era:
            tech = t
            break
    if tech is None:
        tech = cands[0]
    STORIES.append(dict(n=n, want_era=era, cands=cands, tech=tech, era=TECHS.get(tech, (era, 0, '?'))[0],
                        col=TECHS.get(tech, (0, 0, '?'))[1], name=name, title=title, status=status,
                        date_place=date_place, people=people, source=source, news=news, text=text, events=events,
                        art=art, coast=coast))


# ====================================================================================== DATA (the one table)
# n = the plan's row (stories.tsv); status = kept / corrected (what changed) / REPLACED (what and why).

# ------------------------------------------------------------------ E01 Ancient (4)
story(1, 1, 'TECH_IRRIGATION', 'DAM_THAT_DID_NOT_HOLD', 'The dam that did not hold',
      'corrected: date given as the first half of the third millennium BC (the plan had c. 2650 BC); Egypt built no '
      'other great dam for nearly eight centuries (the plan: many centuries)',
      'first half of the 3rd millennium BC, Wadi Garawi near Helwan, Egypt',
      'the builders of Sadd el-Kafara',
      'Wikipedia "Sadd el-Kafara" (fetched): masonry embankment dam on Wadi al-Garawi 10 km south-east of Helwan, '
      'built in the first half of the third millennium BC for flood control, oldest major dam known; never completed, '
      'under construction for 10-12 years before a flood destroyed it; about 111 m long and 14 m tall; no spillway and '
      'no diversion of the wadi round the site; its failure likely made Egyptian engineers reluctant to build another '
      'for nearly eight centuries.',
      'The builders of the %s1_civ_adjective city of %s2_city study the ruin of an ancient dam before they raise '
      'their own.',
      'In the first half of the third millennium BC, Egyptian builders set a wall of rubble faced with stone across '
      'Wadi Garawi, near Helwan, to hold back the floods that rush down from the desert. It was to be more than a '
      'hundred metres long and fourteen high. After ten years or more of work, with no spillway and no channel to lead '
      'the water round the site, a flood came over the unfinished wall and carried its middle away. It seems that '
      'Egypt built no other great dam for nearly eight centuries. Now %s2_city plans its own first dam.',
      [ev('Build again, and give the water a spillway.', spec=(ENGINEER, 1)),
       ev('Leave the wadi its floods, and dig basins below it.', **gold(1))],
      'A dry desert valley between low limestone cliffs under a pale sky: a broken stone-faced dam with a wide gap torn '
      'through its middle, rubble fanned out downstream along a muddy flood channel, small figures in white kilts with '
      'baskets standing on the remaining wall. Ochre sand, grey stone, pale blue.')

story(2, 1, 'TECH_WRITING', 'LAW_OF_THE_DIKE', 'The law of the dike',
      'corrected: the penalty is that the man is sold and the money replaces the corn (L. W. King\'s translation; the '
      'plan had "shall make good the grain"); date given as around 1750 BC',
      'about 1750 BC, Babylon',
      'Hammurabi of Babylon and the farmers of his canals',
      'Avalon Project, Yale Law School, "The Code of Hammurabi", translated by L. W. King (fetched): law 53 "If any one '
      'be too lazy to keep his dam in proper condition, and does not so keep it; if then the dam break and all the '
      'fields be flooded, then shall he in whose dam the break occurred be sold for money, and the money shall replace '
      'the corn which he has caused to be ruined"; law 54: if he cannot, he and his possessions are divided among the '
      'farmers whose corn he flooded. Wikipedia "Code of Hammurabi" (fetched): composed around 1755-1750 BC by '
      'Hammurabi, sixth king of the First Dynasty of Babylon (reigned about 1792-1750 BC); inscribed on a basalt '
      'stele 2.25 m tall.',
      'The farmers of the %s1_civ_adjective city of %s2_city ask what the law should say about a broken canal bank.',
      'Among the laws that Hammurabi of Babylon had carved on a basalt stele around 1750 BC are several for the canals '
      'that watered the fields. Law 53 says that if a man is too lazy to keep his dam in proper condition, and it '
      'breaks and floods the fields, he shall be sold, and the money shall replace the corn he has caused to be '
      'ruined. If that is not enough, says the next law, he and all he owns shall be divided among the farmers whose '
      'corn he flooded. The farmers of %s2_city ask what their own law will say.',
      [ev('Carve the law in stone at the head of the canal.', culture=CULT[1]),
       ev('Fine the careless, and keep the canals full.', **gold(1))],
      'A Babylonian irrigation canal through flat green barley fields under a hot sky: a tall black basalt stele seen '
      'from the side at the canal head, a broken earthen bank with water pouring through onto a flooded field, farmers '
      'with hoes and a scribe holding a clay tablet. Mud brick brown, barley green, black stone.')

story(3, 1, 'TECH_IRRIGATION', 'HEIGHT_OF_THE_FLOOD', 'The height of the flood',
      'kept (sources added); the Palermo Stone wonder (round 7, CD) names the flood heights in one clause, the story '
      'is about measuring and taxing them',
      'from the Old Kingdom on, Egypt',
      'the scribes and priests who measured the Nile',
      'Wikipedia "Palermo Stone" (fetched): fragment of the Royal Annals of the Old Kingdom, probably made in the Fifth '
      'Dynasty, listing the kings from the First Dynasty to the early Fifth and noting the events of each year of '
      'their reigns, including measurements of the height of the annual Nile flood. Wikipedia "Nilometer" (fetched): '
      'measurements in cubits, palms and fingers; priests monitored the level day by day; the quality of the year\'s '
      'flood determined the levels of tax; at Elephantine in Aswan a stairway of 52 steps leads down to the Nile, '
      'Elephantine marking Egypt\'s southern border for much of its history.',
      'The scribes of the %s1_civ_adjective city of %s2_city have begun to measure the river every day of the flood.',
      'The royal annals of the Old Kingdom of Egypt, of which the Palermo Stone is the largest surviving piece, set '
      'down year by year, under each king, the height the Nile flood had reached, in cubits, palms and fingers. '
      'Later, stairways cut down to the river, the nilometers, let priests read the rising water day by day, and the '
      'height of the flood decided how much tax the fields could bear. At Elephantine, on the old southern border, 52 '
      'steps lead down to the water. The scribes of %s2_city now keep a measure of their own.',
      [ev('Set the tax by the mark the water reached.', **gold(1)),
       ev('Open the granaries in a year of a low flood.', culture=CULT[1])],
      'A stone stairway descending between high sandstone walls into the brown Nile at Elephantine, plain notches cut '
      'on the wall as depth marks, a priest in white linen holding a measuring rod at the water\'s edge, palm trees and '
      'a sailing boat beyond. Golden sandstone, brown water, blue sky.')

story(8, 1, 'TECH_HZ_EARTHEN_DAMS', 'WHEN_THE_GREAT_DAM_BROKE', 'When the great dam broke',
      'corrected and refocused: the repairs and the last breach of 570 or 575 (the plan: c. 570) and the migration of '
      'up to 50,000 people; the Quran line is left to the round-12 wonder Marib Dam, whose plan row already gives it',
      'from the 8th century BC to 570 or 575, Marib, Yemen',
      'the Sabaeans and their heirs, keepers of the dam',
      'Wikipedia "Marib Dam" (fetched): the Great Dam of Marib dates to about the 8th century BC; repaired by '
      'Sharahbil Yafur in 450 and by Abraha in 543, inscriptions on the dam explain the costs of repair and the large '
      'number of workers; siltation; breaches in 449, 450, 542 and 548; the last recorded repairs in 557; in 570 or '
      '575 the dam was overtopped and left unrepaired; the failure of the irrigation system provoked the migration of '
      'up to 50,000 people to other parts of Arabia and the Levant.',
      'The keepers of the great dam of the %s1_civ_adjective city of %s2_city find a breach after the floods.',
      'For more than a thousand years the Sabaeans and the kingdoms after them kept the great dam of Marib, in Yemen, '
      'which caught the seasonal floods and watered the fields around the city. As the reservoir silted up, the wall '
      'was raised, and it broke again and again; inscriptions on the dam record the costs and the crowds of workers of '
      'the repairs of 450 and 543. The last recorded repair was in 557. In 570 or 575 the water went over it once '
      'more, and no one mended it. Up to fifty thousand people left. The dam of %s2_city needs mending now.',
      [ev('Pay the masons, whatever the repair costs.', spec=(ENGINEER, 1)),
       ev('Take in the families who leave the dry fields.', culture=CULT[1])],
      'Two massive cut-stone sluice towers at either end of a breached earthen dam across a dry wadi under a white '
      'sky, the gap between them full of boulders and dry riverbed, a line of people with camels and bundles walking '
      'away down the valley. Pale limestone, dust, ochre.')

# ------------------------------------------------------------------ E02 Classical (4)
story(4, 2, 'TECH_GEOMETRY', 'TUNNEL_FROM_BOTH_ENDS', 'The tunnel from both ends',
      'corrected: the headings met with an error in height of a few tens of centimetres (the plan: a few feet); the '
      'dog-leg and the heightened meeting zone added',
      '6th century BC, Samos',
      'Eupalinos of Megara and his two teams of diggers',
      'Wikipedia "Tunnel of Eupalinos" (fetched): 1,036 m long through Mount Kastro, Samos, built in the 6th century BC '
      'as an aqueduct, dug from both ends under Eupalinos of Megara; underground so that an enemy could not easily '
      'find and cut it; Herodotus 3.60 counts it among the three greatest works of the Greeks; Eupalinos turned both '
      'headings near the meeting point so that they would cross, raised the roof of the north tunnel by 2.5 m and '
      'lowered the floor of the south one by 0.6 m; at the meeting the closing error in height was a few decimetres.',
      'The engineers of the %s1_civ_adjective city of %s2_city will drive a water tunnel through a mountain from both '
      'sides.',
      'In the sixth century BC the city of Samos needed water that an enemy could not cut off. Eupalinos of Megara '
      'drove a tunnel 1,036 metres long through the mountain above the town, with two teams digging towards each other '
      'from opposite sides; Herodotus counted it among the three greatest works of the Greeks. Near the meeting point '
      'Eupalinos bent both headings, so that they could not pass each other unseen, and made the tunnel higher there. '
      'The two halves met, a few tens of centimetres apart in height. The engineers of %s2_city have measured their '
      'own mountain.',
      [ev('Honour the engineer, and let him teach the surveyors.', spec=(SCIENTIST, 1)),
       ev('Hide the spring, so that no besieger finds the water.', culture=CULT[2])],
      'A narrow rock-cut tunnel inside a mountain lit by small oil lamps: Greek workmen with picks breaking through the '
      'last thin wall of rock, lamplight from the other team shining through the hole, a water channel cut in the '
      'floor. Grey limestone, warm orange lamp glow.')

story(5, 2, 'TECH_CANAL_SYSTEMS', 'KING_WHO_CUT_THE_ISTHMUS', 'The king who cut the isthmus',
      'kept; the storm of 492 BC that wrecked Mardonius\' fleet added',
      '483-480 BC, Mount Athos, Greece',
      'Xerxes of Persia and the diggers of many nations',
      'Wikipedia "Xerxes Canal" (fetched): in 492 BC Mardonius lost much of his fleet in a storm off Athos; in 483 BC '
      'Xerxes ordered a canal through the Athos isthmus; Herodotus thought pride a motive, and that the ships could '
      'have been drawn across, but the canal was dug "wide enough to float two triremes rowed abreast"; about 2 km '
      'long; finished in 480 BC. Herodotus 7.23 (Godley translation, Perseus, fetched): the work was divided by '
      'nations; the steep sides caved in on all except the Phoenicians, who made the top of their span twice as wide '
      'as the canal was to be and narrowed it as they dug down.',
      'Diggers of many peoples start a canal across the neck of a peninsula near the %s1_civ_adjective city of '
      '%s2_city.',
      'In 492 BC a storm off the cliffs of Mount Athos wrecked a Persian fleet. So in 483 BC King Xerxes had a canal '
      'dug across the neck of the peninsula, about two kilometres from sea to sea and wide enough for two warships '
      'rowed abreast. Herodotus, who thought it was done from pride, tells how the work was shared out by nations, and '
      'how the steep banks caved in on every team except the Phoenicians, who made the top of their cut twice as wide '
      'as the bottom. The diggers of %s2_city are about to begin a cut of their own.',
      [ev('Dig the way the Phoenicians dug.', spec=(ENGINEER, 1)),
       ev('Haul the ships across on rollers, and keep the silver.', **gold(2))],
      'A deep straight canal cut across a narrow green isthmus between two blue seas, a steep forested mountain rising '
      'behind; lines of labourers passing baskets of earth up wooden stages on the sloping banks, a trireme waiting at '
      'one end. Bright Aegean light, brown earth, blue water.')

story(6, 2, 'TECH_HZ_DIVERSION_WEIRS', 'SPY_WHO_BUILT_A_CANAL', 'The spy who built a canal',
      'corrected: the year 246 BC is not on the fetched page, so the text says the third century BC; Zheng Guo\'s '
      'answer follows the translation of Sima Qian quoted there',
      '3rd century BC, the state of Qin, China',
      'Zheng Guo, a water engineer of Han, and the state of Qin',
      'Wikipedia "Zhengguo Canal" (fetched), quoting Sima Qian, Records of the Grand Historian: Han, wishing to '
      'exhaust Qin, sent the water engineer Zheng Guo to persuade it to dig a canal from the Jing River to the Luo, '
      'more than 300 li long; half way through, the purpose was discovered and Qin meant to kill him; he said that he '
      'had acted to cause dissension but that the finished canal would surely benefit Qin; Qin let the work go on; '
      'it irrigated the salty land, Qin became rich and strong and unified the states, and the canal was named after '
      'him. Date: Qin before the unification of 221 BC (the plan\'s 246 BC is the usual date, not confirmed here).',
      'A foreign engineer offers to dig a great canal for the %s1_civ_adjective city of %s2_city.',
      'In the third century BC the state of Han, fearing its strong neighbour Qin, sent Qin a water engineer named '
      'Zheng Guo with advice to dig a great canal from the Jing River to the Luo; the labour, Han hoped, would exhaust '
      'Qin. Half way through, the plot was found out, and Qin meant to kill him. Zheng Guo answered, Sima Qian '
      'records, that he had come to make trouble, but that the finished canal would surely benefit Qin. Qin let him '
      'finish; the salty fields grew rich, and the canal bears his name. A stranger now offers the same work to '
      '%s2_city.',
      [ev('Let the stranger finish the canal.', spec=(ENGINEER, 1)),
       ev('Send him home, and finish it ourselves.', **gold(2))],
      'A wide irrigation canal running along the foot of yellow loess hills in northern China, workers in brown hemp '
      'tunics carrying earth on shoulder poles, a lone engineer in a scholar\'s robe standing before an armoured '
      'official and guards, green fields beyond. Ochre loess, muddy water, dark lacquer armour.')

story(7, 2, 'TECH_CANAL_SYSTEMS', 'EMPEROR_DRAINS_A_LAKE', 'The emperor drains a lake',
      'kept; the wave struck the stand where the imperial family sat at table (as the fetched page tells it)',
      'AD 41-52, the Fucine Lake, Italy',
      'the emperor Claudius and thirty thousand workers',
      'Wikipedia "Fucine Lake" (fetched): no outlet, floods of the arable land; Claudius had a 5.6 km drainage tunnel '
      'dug through Monte Salviano to the Liri; according to Suetonius 30,000 workers in shifts for eleven years, AD '
      '41-52; at the opening, after a naval battle staged on the lake, the water did not drain because of a small '
      'landslide; when the channel was cleared, a further landslide caused a large wave that hit the stage where the '
      'imperial family was banqueting; the lake shrank but was not dried up; it was drained only by 1878. Ancient '
      'sources named there: Suetonius, Tacitus.',
      'The engineers of the %s1_civ_adjective city of %s2_city propose to drain a lake through a tunnel.',
      'The Fucine Lake in central Italy had no outlet, and its floods drowned the fields along its shores. For eleven '
      'years, from AD 41 to 52, some thirty thousand men worked for the emperor Claudius on a tunnel 5.6 kilometres '
      'long through Monte Salviano to drain it into the river Liri. At the opening, after a sea battle staged on the '
      'lake, the water barely moved; when the channel was cleared, a sudden wave struck the stand where the imperial '
      'family sat at table. The lake shrank but survived; it was drained for good only in 1878. The engineers of '
      '%s2_city are surveying a lake.',
      [ev('Deepen the tunnel, and open it again.', spec=(ENGINEER, 1)),
       ev('Farm the shore the water has already left.', **gold(2))],
      'A mountain lake in the Apennines ringed by brown hills: a Roman tunnel mouth of cut stone at the water\'s edge '
      'with a surge of muddy water bursting out, a wooden grandstand with purple awnings on the bank, oared warships '
      'on the lake. Grey stone, blue-green water, imperial purple.')

# ------------------------------------------------------------------ E03 Medieval (4)
story(9, 3, 'TECH_ENGINEERING', 'KINGS_DITCH', 'The king\'s ditch',
      'corrected: Charlemagne was king, not yet emperor, in 793 (name and title changed from "The Emperor\'s Ditch"); '
      'the earth slid back (the plan: "by night"); 1992 is the Rhine-Main-Danube Canal, not the old ditch completed',
      'autumn 793, between the Swabian Rezat and the Altmuehl, Bavaria',
      'Charlemagne and his workers',
      'Wikipedia "Fossa Carolina" (fetched): Carolingian sources report that the Frankish king Charlemagne ordered a '
      'canal about 2 km long between the Swabian Rezat and the Altmuehl (the Rhine and Danube basins) in 793; '
      'according to Einhard he assembled many workers and supervised the work in person in the autumn of 793; the '
      'project failed through marshy ground and continuous rain, which made the dug earth slide back; other sources '
      'say it was completed; it is still argued. Wikipedia "Rhine-Main-Danube Canal" (fetched): completed on 25 '
      'September 1992, 171 km.',
      'The surveyors of the %s1_civ_adjective city of %s2_city have found a low pass between two river systems.',
      'In the autumn of 793 Charlemagne set a great crowd of workers to dig a canal about two kilometres long between '
      'two small rivers, the Swabian Rezat and the Altmuehl, to join the waters of the Rhine to those of the Danube '
      'across the watershed, and watched the work himself. It rained without end, and in the marshy ground the earth '
      'they dug slid back into the trench. Whether a boat ever went through is still argued. A canal for large ships '
      'across the same divide was finished in 1992. The surveyors of %s2_city have found a low pass between two '
      'rivers.',
      [ev('Give it up, and march on.', **gold(3)),
       ev('Keep the survey for those who come after.', spec=(SCIENTIST, 1))],
      'A long muddy trench cut through a wet autumn meadow between two small rivers, rain falling, the banks slumping '
      'back into brown water, hundreds of labourers with wooden spades, a king on horseback in a red cloak watching '
      'from a rise. Grey sky, green and brown.')

story(10, 3, 'TECH_CROP_ROTATION', 'WATER_TEMPLES', 'The water temples',
      'corrected: the programme of the 1970s pressed farmers to plant continuously (the plan: all at once); the losses '
      'and the return of the subaks in 1988 from the fetched page',
      'from the 9th century, Bali',
      'the subak associations of Balinese rice farmers and their water temples',
      'Wikipedia "Subak (irrigation)" (fetched): developed in the 9th century; terraces and water temples, the '
      'temples the focus of cooperative water management; canals, tunnels and weirs; fallow periods synchronised over '
      'whole areas starve the pests; the Green Revolution programme reached Bali in 1971 with seeds, fertiliser, '
      'pesticides and three crops a year; from 1974 reports of chaos in water scheduling and explosions of rice pests; '
      'up to 50 percent crop losses in the late 1970s; in 1988 the government revoked its directives and the subaks '
      'regained their power of decision; UNESCO World Heritage Site on 6 July 2012.',
      'The rice farmers of the %s1_civ_adjective city of %s2_city ask who should decide when each valley plants.',
      'Since about the ninth century the rice terraces of Bali have been watered by subaks, associations of farmers '
      'who share each stream through canals, tunnels, weirs and a chain of water temples. The temples set when each '
      'group plants and when its fields lie fallow, so that whole valleys rest together and the pests find nothing '
      'to eat. In the 1970s a government programme pressed the farmers to plant new rice continuously; the water '
      'schedules fell into chaos, and pests took up to half of some harvests, until in 1988 the subaks got back their '
      'say. The farmers of %s2_city ask who should set the calendar.',
      [ev('Let the temples set the calendar.', spec=(PRIEST, 1)),
       ev('Send our own inspectors to every valley.', **gold(3))],
      'Green rice terraces stepping down a Balinese valley, a small stone water temple with tiered thatched roofs where '
      'a canal splits into channels, farmers in conical hats; one block of terraces flooded and bare, the next green '
      'with young rice. Emerald green, black volcanic stone, white sky.')

story(11, 3, 'TECH_HZ_FLASH_LOCKS', 'SALT_CANAL', 'The salt canal',
      'corrected: a journey of two weeks or longer (the plan: two to three weeks); the first salt barges arrived on 22 '
      'July 1398',
      '1390-1398, Lauenburg to Luebeck',
      'the city of Luebeck and Duke Eric IV of Saxe-Lauenburg',
      'Wikipedia "Stecknitz Canal" (fetched): linked the rivers Stecknitz and Delvenau across the divide between the '
      'North Sea and the Baltic; built 1391-1398, the first European summit-level canal; agreed in 1390 between '
      'Luebeck and Eric IV of Saxe-Lauenburg because the sea journey through the Oresund was time-consuming and '
      'dangerous; thirty barges with the first load of Lueneburg salt reached Luebeck on 22 July 1398; 97 km in all; '
      'mostly one-gate flash locks built into weirs, where water was dammed until a barge was ready; the journey often '
      'lasted two weeks or longer.',
      'Merchants of the %s1_civ_adjective city of %s2_city want a waterway over the hills to the other sea.',
      'To bring salt from Lueneburg to the Baltic without the long and dangerous sea passage through the Sound, the '
      'city of Luebeck and the duke of Saxe-Lauenburg agreed in 1390 to join two small rivers, the Stecknitz and the '
      'Delvenau, across the height of land between the North Sea and the Baltic. On 22 July 1398 thirty barges with '
      'the first salt reached Luebeck: it was the first summit-level canal in Europe. Its flash locks held back the '
      'water until a barge was ready, and the 97 kilometres often took two weeks or more. The merchants of %s2_city '
      'want a way of their own over the hills.',
      [ev('Take a toll on every barge.', **gold(3)),
       ev('Lower the toll, and let the trade grow.', spec=(MERCHANT, 1))],
      'A narrow canal winding through flat green meadows, a wooden flash lock built into a weir with water held back '
      'behind boards, a line of flat barges heaped with white salt sacks hauled by men on a towpath, a brick church '
      'tower on the horizon. Green, white, brick red.')

story(12, 3, 'TECH_HZ_DIKES_AND_SLUICES', 'ST_ELIZABETHS_FLOOD', 'St. Elizabeth\'s flood',
      'corrected: the cause is the storm surge on old, badly kept dikes (hard times, the Hook and Cod wars) and an '
      'unstable new dike; "peat digging" is not in the fetched sources and is left out; the toll is the record\'s range',
      'night of 18-19 November 1421, the Grote Waard, Holland',
      'the people of the Grote Hollandse Waard',
      'Wikipedia "St. Elizabeth\'s flood (1421)" (fetched): in the night of 18-19 November 1421 a storm near the North '
      'Sea coast broke the dikes in a number of places; villages were lost; between 2,000 and 10,000 casualties; most '
      'of the area stayed flooded for decades; the Biesbosch has been flooded since. Wikipedia "Biesbosch" (fetched): '
      '300 square km of polder submerged; the century-old dikes collapsed for lack of maintenance due to the difficult '
      'economic situation and the Hook and Cod wars; a new dike in the south-west stood on ground known to be unstable.',
      'A storm tide breaks the old dikes near the %s1_civ_adjective city of %s2_city, and the dike reeves count the '
      'cost.',
      'On the night of 18 to 19 November 1421 a storm drove the North Sea up the rivers of Holland and broke the dikes '
      'of the Grote Waard in many places. The dikes were old and badly kept, for the land was poor and torn by the '
      'Hook and Cod wars, and a new dike in the south-west stood on ground known to be unstable. Villages were lost, '
      'and between two and ten thousand people died. Much of the land stayed under water for decades; part of it is '
      'the tidal marsh of the Biesbosch today. The dike reeves of %s2_city ask who will keep their dikes.',
      [ev('Rebuild the broken dikes before the next storm.', spec=(ENGINEER, 1)),
       ev('Let every landholder pay his share to a dike board.', **gold(3))],
      'A flat Dutch polder landscape at a grey dawn after a storm: a broken earthen dike with the sea pouring through '
      'the gap, church towers and roofs standing out of brown floodwater, broken willows and reeds. Steel grey sky, '
      'brown water, green dike.',
      coast=True)

# ------------------------------------------------------------------ E04 Renaissance (5)
story(13, 4, 'TECH_HZ_CANAL_LOCKS', 'MITRE_GATE', 'The mitre gate',
      'corrected: 1497 is the year the San Marco lock was completed; the claim that the water presses the gates shut '
      'is not in the fetched sources and is left out; the small hatch in the gate added; the live Canal Locks text '
      'names the mitre gate around Milan in one clause',
      '1490s, Milan',
      'Leonardo da Vinci at the court of the Sforza',
      'Linda Hall Library, "Centuries of Civil Engineering: Canals" (fetched): Leonardo\'s drawing in the Codex '
      'Atlanticus (f. 240 r) is the design for the lock at San Marco in Milan, completed in 1497; the first to show '
      'the best form for a water gate, and how a smaller gate within it can control the water; the mitre gate '
      'superseded the portcullis type; nearly all modern gates follow it, including those at Panama. Wikipedia "Lock '
      '(water navigation)" (fetched): the mitre gate arrangement was invented by Leonardo around the late 15th '
      'century. Google Arts and Culture, National Museum of Science and Technology Leonardo da Vinci, Milan (fetched): '
      'wooden gates from the San Marco lock are kept in the museum. Wikipedia "Naviglio Martesana" (fetched): '
      'Leonardo at the Sforza court 1484-1500, his drawings and notes of the San Marco basin.',
      'The lock builders of the %s1_civ_adjective city of %s2_city study a drawing of a new kind of gate.',
      'Older locks closed with a gate that was lifted straight up, like a portcullis. Among the papers Leonardo da '
      'Vinci left from his years at the court of Milan is a drawing for the lock of San Marco, completed in 1497: a '
      'gate of two leaves that meet at an angle in the middle of the channel, with a small hatch in it to let water in '
      'from the upper level before the gate is opened. Nearly every lock gate built since, the great gates at Panama '
      'among them, follows this form. The lock builders of %s2_city have the drawing before them.',
      [ev('Build our gates as the drawing shows.', spec=(ENGINEER, 1)),
       ev('Have the drawing copied for every lock in the land.', culture=CULT[4])],
      'A brick canal lock in Renaissance Milan: two heavy wooden gate leaves meeting at an angle across the channel, a '
      'small square hatch in one leaf letting water spill through, a barge loaded with marble blocks waiting, a man in '
      'a red cap holding a sheet of drawings on the lock side. Warm brick, dark oak, green water.')

story(14, 4, 'TECH_HZ_RIVER_HYDRAULICS', 'CONFINE_THE_CURRENT', 'Confine the current',
      'corrected: "four times its commissioner" is not in the fetched source and is left out; his recall of 1578 and '
      'the flooding of Sizhou added; name changed from SCOUR_THE_SAND',
      '1578 and after, the Yellow River, China',
      'Pan Jixun, director-general of the Grand Canal under the Ming',
      'Wikipedia "Pan Jixun" (fetched): 1521-1595, Ming hydrologist, author of Overview of River Management; '
      'reinstated by Zhang Juzheng in 1578 as director-general of the Grand Canal and the grain tribute; generalised '
      'the method of confining the river with dikes so that the faster current carries the silt to the sea, summed up '
      'as clearing silt with a current confined by dikes; his works held back the Huai, Hongze Lake spread, the '
      'prefectural seat of Sizhou was flooded and the Ming ancestral tombs threatened. Wikipedia "Yellow River" '
      '(fetched): the most sediment-laden river in the world; the silt deposits in the lower reaches raise the bed, '
      'the river above the ground.',
      'The river engineers of the %s1_civ_adjective city of %s2_city argue over how to hold a river heavy with silt.',
      'The Yellow River carries more silt than any other river on Earth, and in its lower course it lays it down, '
      'raising its own bed above the plain around it. Pan Jixun, made director-general of the Grand Canal and of the '
      'river once more in 1578 under the Ming, built dikes close to the stream, so that the narrowed, faster current '
      'would carry the silt out to sea. Clear the silt with a confined current, he summed it up. Behind other dikes '
      'he held back the Huai, and the lake there spread until it flooded the town of Sizhou. The river engineers of '
      '%s2_city must choose.',
      [ev('Narrow the dikes, and let the current dig.', spec=(ENGINEER, 1)),
       ev('Give the river a wide bed, and move the villages back.', culture=CULT[4])],
      'A broad yellow-brown river flowing between two close parallel earthen dikes higher than the fields around, '
      'workers in straw hats ramming bundles of reeds and rods into a dike, an official in a blue robe with a rolled '
      'map, a village lying below the water level. Ochre water, green fields, blue robe.')

story(15, 4, 'TECH_HZ_RIVER_HYDRAULICS', 'FEN_TIGERS', 'The Adventurers and the Fen Tigers',
      'corrected: the fetched sources speak of riots and of Fen Tigers trying to sabotage the drainage, not of '
      'sluices broken by night; the fen livelihoods from the fetched page. Accepted overlap: the round-12 wonder '
      'Bedford Level names the fenmen in one clause',
      '1630s-1650s, the Great Level of the Fens, England',
      'the Earl of Bedford\'s Adventurers and the fen commoners',
      'Wikipedia "The Fens" (fetched): drainage begun in earnest in the 1630s by investors under contracts with Charles '
      'I, one syndicate led by the Earl of Bedford (the adventurers); the fens were used for pasture, fishing, fowling '
      'and reed and sedge; the scheme was imposed despite huge opposition from locals losing their livelihoods of '
      'fishing and wildfowling; fenmen known as the Fen Tigers tried to sabotage the drainage. Wikipedia "Cornelius '
      'Vermuyden" (fetched): the Adventurers had been offered 95,000 acres by the Crown as their reward; riots against '
      'the enclosures occurred periodically into the 1650s.',
      'The fen people near the %s1_civ_adjective city of %s2_city learn that investors will drain their commons.',
      'In the 1630s the Earl of Bedford and his partners, the Adventurers, contracted with the Crown to drain the '
      'Great Level of the Fens in eastern England, and were promised 95,000 acres of the land they won as their '
      'reward. The fen people lived by grazing, fishing, fowling and cutting reed and sedge on the commons that '
      'drainage would enclose. Riots against the works and the enclosures broke out again and again into the 1650s, '
      'and fenmen who tried to wreck the drains were called Fen Tigers. The commoners of %s2_city have heard what '
      'drainage will cost them.',
      [ev('Pay the commoners for what they lose.', culture=CULT[4]),
       ev('Guard the drains, and let the Adventurers sell the land.', **gold(4))],
      'A flat fen landscape under a huge sky: a new straight drainage cut with a wooden sluice, fenmen in rough coats '
      'with eel spears beside a punt among tall reeds, watching gentlemen in hats and lace collars unroll a survey '
      'map. Grey-green reeds, black water, wide pale sky.')

story(16, 4, 'TECH_HZ_CANAL_LOCKS', 'SEVEN_LOCKS_OF_ROGNY', 'The seven locks of Rogny',
      'REPLACED: the plan\'s "The Reservoir on the Black Mountain" (Riquet and Saint-Ferreol) is already told in full by '
      'the live wonder Canal du Midi (round 7, TA: Riquet the salt-tax collector, the Bassin de Saint-Ferreol, his '
      'fortune, his death months before the opening). New: the Briare Canal, the first summit canal built with pound '
      'locks, same era and technology',
      '1604-1642, the Briare Canal, France',
      'Henri IV, the duke of Sully and the contractor Hugues Cosnier',
      'Wikipedia "Briare Canal" (fetched): begun in 1604 by Sully with the support of Henri IV to develop the grain '
      'trade; completed in 1642; the first summit-level canal in Europe built with pound locks, joining the Loire and '
      'Seine basins; 6,000-12,000 labourers; Hugues Cosnier held the contract; a staircase of seven locks at Rogny; '
      'after Henri IV\'s assassination Cosnier had to give up the work in 1611; in 1638 Guillaume Boutheroue and '
      'Jacques Guyon received letters patent to resume it, and it was completed by 1642. Wikipedia '
      '"Rogny-les-Sept-Ecluses" (fetched): Cosnier\'s idea of six locks, a seventh built later; 27 m each; open for '
      'navigation in 1642; bypassed in 1887 and kept as a monument. Searched in every game text: Briare, Rogny and '
      'Cosnier are told nowhere.',
      'The canal builders of the %s1_civ_adjective city of %s2_city have reached a hill they must climb.',
      'In 1604 King Henri IV and his minister Sully set out to join the Loire to the Seine for the grain trade. The '
      'contractor Hugues Cosnier carried the canal over the height of land with pound locks, and at Rogny he climbed '
      'the valley side with a staircase of locks, seven in the end, each opening into the next. When the king '
      'was assassinated the money stopped, and in 1611 Cosnier gave up the work. Only in 1638 did a new company take '
      'it up; the Briare Canal opened in 1642, the first summit canal in Europe built with pound locks. The canal '
      'builders of %s2_city have reached a hill.',
      [ev('Pay the company, and finish the climb.', spec=(ENGINEER, 1)),
       ev('Charge the grain barges a toll for the locks.', **gold(4))],
      'A staircase of seven stone canal locks climbing a green hillside in central France, each chamber opening '
      'directly into the next through heavy wooden gates, a barge being hauled up by men with ropes, a village and '
      'church on the hill. Pale stone, green water, summer light.')

story(17, 4, 'TECH_HZ_RIVER_REGULATION', 'ODER_MOVED_EAST', 'The Oder moved east',
      'REPLACED: the plan\'s "The Duke\'s Canal" (Bridgewater, Brindley, coal price halved) is already told by live '
      'texts (round 7 TA Canal Basin: the coal price in Manchester fell by about half; round 7 UC Millwrights and XB '
      'great person: Brindley). New: the regulation of the Oder in the Oderbruch, same era and technology',
      '1747-1753, the Oderbruch, Brandenburg',
      'Frederick II of Prussia, the dike inspector Simon Leonhard von Haerlem and the mathematician Leonhard Euler',
      'Wikipedia "Oderbruch" (fetched): about 60 km long and 12-20 km wide; until the 18th century the Oder meandered '
      'in several arms through it and flooded much of it several times a year; fishing was the most important '
      'occupation of its few towns; embankment and drainage under Frederick II, mainly 1747-1762; some 130,000 morgen '
      '(32,500 ha) of farmland won and settled. German Wikipedia "Oderbruch" (fetched, raw text): von Haerlem\'s '
      'report of 12 January 1747 proposed to shorten the river and raise its fall; the mathematician Leonhard Euler '
      'confirmed the idea by calculation; an 18.83 km diked, largely straight canal shortened the river by about 25 '
      'km; on 2 July 1753 the cofferdam at Guestebiese was cut and the new bed flooded; planned settlement from 1753. '
      'Searched in every game text: the Oderbruch is told nowhere. Frederick\'s often quoted words about a province '
      'won in peace were not confirmed and are not used.',
      'The river men of the %s1_civ_adjective city of %s2_city propose to move a wandering river into one straight bed.',
      'Until the eighteenth century the Oder wandered in many arms through the Oderbruch, a marsh some sixty '
      'kilometres long in Brandenburg, and flooded it several times a year; its few villages lived by fishing. In 1747 '
      'the dike inspector Simon Leonhard von Haerlem proposed to Frederick II of Prussia a straight, diked cut along '
      'the eastern edge of the valley, and the mathematician Leonhard Euler checked his figures. On 2 July 1753 the '
      'dam at Guestebiese was opened and the Oder ran into its new bed. Some 32,500 hectares of farmland were won. The '
      'river men of %s2_city are surveying a marsh.',
      [ev('Cut the new channel, and bring in settlers.', spec=(ENGINEER, 1)),
       ev('Leave the fishermen a share of the old river arms.', culture=CULT[4])],
      'A long straight new river channel between fresh earthen dikes cutting across green marshland, the old winding '
      'river arm with fishing boats and reed huts on one side, workmen breaking a last earth dam so that water rushes '
      'into the new bed, an officer in a blue coat watching. Green, brown, blue.')

# ------------------------------------------------------------------ E05 Industrial (5)
story(18, 5, 'TECH_HZ_STEAM_DREDGING', 'LAKE_PUMPED_DRY', 'The lake that was pumped dry',
      'corrected: about 170 square km (the plan: 180); pumping 1848-1852 (the plan: 1849); the storms of 1836 and the '
      'engines named after the old planners added; "four metres below the sea" not confirmed and left out. Accepted '
      'overlap: the live Polder text (round 10, WN) gives the dates in one sentence',
      '1836-1852, the Haarlemmermeer, Holland',
      'the engineers of the Haarlemmermeer works',
      'Wikipedia "Haarlemmermeer" (fetched): the lake grew to over 170 square km; Leeghwater proposed draining it in '
      '1643, Cruquius in 1742, van Lijnden van Hemmen in 1820; in November 1836 a hurricane drove the waters to the '
      'gates of Amsterdam and another on Christmas Day into the streets of Leiden; work began in May 1840 after the '
      'law of 1839 (ring canal first); three Cornish beam engines from Hayle, the Leeghwater, the Cruquius and the '
      'Lijnden; pumping began in 1848 and the lake was dry by 1 July 1852; 800 million tons of water; Schiphol airport '
      'lies in Haarlemmermeer. Wikipedia "Museum De Cruquius" (fetched): the stations named after former planners; '
      'Cruquius thought the largest steam engine ever built, a museum since 1933.',
      'Steam engines begin to pump a whole lake dry beside the %s1_civ_adjective city of %s2_city.',
      'The Haarlemmermeer grew with every storm, eating its soft shores, until it covered some 170 square kilometres. '
      'Plans to drain it had been drawn since 1643. In November 1836 a storm drove its water to the gates of '
      'Amsterdam, and on Christmas Day another sent it into the streets of Leiden. From 1848 three steam engines built '
      'in Cornwall, named after old planners of the work, Leeghwater, Cruquius and Lijnden, pumped out some 800 '
      'million tons of water, and on 1 July 1852 the lake was dry. Today an airport stands on its bed. The engineers '
      'of %s2_city have steam to spare.',
      [ev('Sell the new land in lots.', **gold(5)),
       ev('Keep one engine house as a monument.', culture=CULT[5])],
      'A flat Dutch landscape: a tall brick steam pumping station shaped like a small castle beside a ring canal, '
      'smoke from its chimney, great iron beams moving, a lake shrinking to mud flats on one side, sailing boats on '
      'the higher canal on the other. Red brick, grey sky, silver water.')

story(19, 5, 'TECH_STEAM_POWER', 'POST_AT_HOLME_FEN', 'The post at Holme Fen',
      'corrected: an oak post first, then an iron column from the Great Exhibition; Whittlesey Mere drained in '
      '1850-1851; the fall of over four metres and the lowest land of the United Kingdom from the fetched page',
      '1851 to today, Holme Fen, Huntingdonshire',
      'the landowners who drained Whittlesey Mere and the engineer who drove the post',
      'Wikipedia "Holme Fen" (fetched): part of Whittlesey Mere, the largest body of fresh water in lowland England, '
      'drained 1850-1851 with steam-driven pumps; in 1851, to measure the subsidence, an oak pile was driven through '
      'the peat into the clay with its top flush with the ground; shortly after, a cast-iron column salvaged from the '
      'Great Exhibition of 1851 at the Crystal Palace replaced it (the Holme Post); the posts record a drop of over 4 '
      'm; the site is the lowest land point in the United Kingdom, 2.75 m below sea level, from peat shrinkage by '
      'drainage.',
      'The farmers of the %s1_civ_adjective city of %s2_city notice that their drained fields are sinking.',
      'Whittlesey Mere, the largest lake in lowland England, was pumped dry by steam in 1850 and 1851. To see how far '
      'the ground would sink, an oak post was driven through the peat into the clay beneath, its top level with the '
      'surface; soon an iron column from the Great Exhibition at the Crystal Palace took its place. Drained peat '
      'dries, shrinks and wastes away. The ground around the post has fallen more than four metres, and it is now the '
      'lowest land in the United Kingdom, 2.75 metres below the sea. The farmers of %s2_city have drained a fen too.',
      [ev('Keep draining; the land is good while it lasts.', **gold(5)),
       ev('Leave one fen wet, to remember what was there.', culture=CULT[5])],
      'A tall slender cast-iron post standing alone in a clearing of a birch wood on black peat, its base far above '
      'the ground, the bare earth sunk away around it, a farmer in a flat cap measuring with a staff, flat drained '
      'fields stretching beyond. Black peat, silver birch, grey sky.')

story(20, 5, 'TECH_HZ_STEAM_DREDGING', 'FILLING_THE_BACK_BAY', 'Filling the Back Bay',
      'corrected: steam shovels are not in the fetched source and are left out; the trains of 35 cars every 45 '
      'minutes and the dates 1857, 1882 and 1900 from the fetched page. A live improvement text (WI fish weir) '
      'mentions the bay only for the ancient weirs under it',
      '1857-1900, the Back Bay, Boston',
      'the city of Boston and the contractors Goss and Munson',
      'Wikipedia "Back Bay, Boston" (fetched): a tidal bay; in 1814 a corporation was chartered to build a mill dam '
      'across it, which kept the tides from flushing out the sewage, with severe sanitary and odour problems; in 1857 '
      'a massive project to make land began; Goss and Munson laid railway lines to gravel pits at Needham, 9 miles '
      'away; a 35-car train of gravel arrived every 45 minutes, day and night; the present Back Bay was filled by '
      '1882, the project reached Kenmore Square in 1890 and was completed in 1900 in the Back Bay Fens; streets laid '
      'out on the made land.',
      'Gravel trains begin to fill the tidal flats beside the %s1_civ_adjective city of %s2_city.',
      'West of old Boston lay the Back Bay, a tidal flat that a mill dam had closed off early in the nineteenth '
      'century. With the tide shut out, the city\'s sewage stayed and stank. In 1857 a great project began to make '
      'land there. The contractors laid a railway to gravel pits at Needham, nine miles away, and a train of '
      'thirty-five cars of fill arrived every forty-five minutes, day and night. The present Back Bay was filled by '
      '1882 and laid out in broad streets and rows of houses; the work went on until 1900. The planners of %s2_city '
      'have a tidal flat.',
      [ev('Lay out broad streets on the new land.', culture=CULT[5]),
       ev('Sell the lots as fast as they are made.', **gold(5))],
      'A nineteenth-century city edge on a grey tidal bay: a steam locomotive pulling a long line of open cars heaped '
      'with gravel onto a raw embankment, workers with shovels tipping fill into the water, new brownstone row houses '
      'rising on the made land behind. Grey water, tan gravel, brown stone, coal smoke.',
      coast=True)

story(21, 5, 'TECH_HYDROELECTRICITY', 'SOUTH_FORK', 'South Fork',
      'corrected: the survivors lost their suits against the dam\'s owners (the plan: no one was held to account in '
      'court); 57 minutes from the breach to Johnstown; the Red Cross under Clara Barton added',
      '31 May 1889, the South Fork Dam above Johnstown, Pennsylvania',
      'the people of Johnstown; the South Fork Fishing and Hunting Club',
      'Wikipedia "Johnstown Flood" (fetched): the South Fork Dam failed on 31 May 1889 after days of heavy rain; the '
      'club had lowered the dam by 3 feet to widen its top for a carriageway; the relief pipes and valves of the '
      'original dam had been sold for scrap and not replaced, so the lake could not be lowered in an emergency; '
      'fifty-seven minutes after the collapse the flood reached Johnstown; 2,208 people died; the American Red Cross, '
      'led by Clara Barton, undertook the relief; survivors suffered a series of legal defeats in their attempts to '
      'recover damages from the dam\'s owners.',
      'The engineers of the %s1_civ_adjective city of %s2_city are asked to look again at the old earth dams.',
      'Above Johnstown, Pennsylvania, an old earth dam held a lake for a private fishing club. The club had lowered '
      'its crest to widen the road on top, and the pipes and valves that could have emptied the lake in an emergency '
      'were gone, sold long before for scrap. On 31 May 1889, after a night of heavy rain, the dam gave way. '
      'Fifty-seven minutes later the water reached Johnstown, and 2,208 people died. The Red Cross, led by Clara '
      'Barton, came to the valley; the survivors who sued the dam\'s owners lost. The engineers of %s2_city keep earth '
      'dams too.',
      [ev('Send relief to the valley at once.', culture=CULT[5]),
       ev('Have every dam in the land inspected.', spec=(ENGINEER, 1))],
      'A green Pennsylvania valley in heavy rain: a high earthen dam with a gap torn through its middle and a torrent '
      'pouring out, uprooted trees in the flood below, church steeples and mill chimneys of a town far down the '
      'valley. Dark green, brown water, grey rain.')

story(22, 5, 'TECH_MODERN_SANITATION', 'RIVER_THAT_RUNS_BACKWARD', 'The river that runs backward',
      'corrected: the canal\'s length (45 km) is left out; downstream Missouri asked for an injunction, and the canal '
      'was opened on 2 January 1900 before it could be heard (the plan: the cities downstream went to court)',
      '2 January 1900, Chicago',
      'the Sanitary District of Chicago; the state of Missouri downstream',
      'Wikipedia "Chicago Sanitary and Ship Canal" (fetched): sewage was discharged into the Chicago River, which '
      'flowed into Lake Michigan, where the drinking water intakes are; in 1885 a storm washed refuse far out into the '
      'lake; the decision to reverse the river by cutting through the ridge about 12 miles from the shore that '
      'divides the Mississippi basin from the Great Lakes; opened on 2 January 1900, in advance of an application by '
      'the Missouri Attorney General for an injunction; litigation followed from 1907.',
      'The engineers of the %s1_civ_adjective city of %s2_city propose to turn a river round to carry the sewage away.',
      'Chicago drank from Lake Michigan and poured its sewage into the Chicago River, which ran into the same lake. In '
      '1885 a great storm washed the river\'s filth far out towards the water intakes. So the city resolved to turn '
      'the river round: a canal was cut through the low ridge between the Great Lakes and the Mississippi basin, so '
      'that the river would flow out of the lake and carry the waste inland. It was opened on 2 January 1900, before '
      'the state of Missouri, downstream, could get a court to stop it. The engineers of %s2_city have a river and a '
      'sewer.',
      [ev('Open the canal.', spec=(ENGINEER, 1)),
       ev('Build works to clean the water as well.', culture=CULT[5])],
      'A wide straight canal with stone walls cut through flat prairie in winter, a gate being opened and muddy water '
      'flowing away from a great blue lake toward the horizon, a city of brick chimneys and grain elevators on the '
      'lake shore. Blue lake, brown water, pale winter light.')

# ------------------------------------------------------------------ E06 Atomic (6)
story(23, 6, 'TECH_HZ_RIVER_BASIN_PLANNING', 'LAW_OF_THE_RIVER', 'The law of the river',
      'corrected: the measured years 1905-1922 included abnormally wet periods and the long-term flow is nearer 13-14 '
      'million acre-feet (the plan: the wettest years in centuries); the signing date from the compact\'s own text',
      '24 November 1922, Santa Fe, New Mexico',
      'the delegates of seven states of the Colorado basin',
      'Colorado River Compact, text as published by the Wyoming State Water Plan (fetched): "Signed at Santa Fe, New '
      'Mexico, November 24, 1922", seven states, done at Santa Fe the twenty-fourth day of November 1922. Wikipedia '
      '"Colorado River Compact" (fetched): water shared equally between the upper and lower basins; the allocation '
      'assumed an average flow of 16,400,000 acre-feet a year; tree-ring studies give much less (13.2, 13.5, 14.3 '
      'million); the base period 1905-1922 included periods of abnormally high precipitation; the compact is part of '
      'what is collectively known as the Law of the River.',
      'The water clerks of the %s1_civ_adjective city of %s2_city are asked to divide a river among its neighbours.',
      'On 24 November 1922, at Santa Fe, delegates of seven states signed the Colorado River Compact, which shared '
      'the river\'s water equally between an upper and a lower basin. The shares rested on the belief that the river '
      'carried about 16.4 million acre-feet a year, an average taken over the years 1905 to 1922. Tree rings later '
      'showed that those years had been unusually wet, and that the long-term flow is much smaller, nearer 13 or 14 '
      'million. The compact is still at the heart of the Law of the River. The water clerks of %s2_city have a few '
      'good years of measurements.',
      [ev('Sign on the figures we have.', **gold(6)),
       ev('Measure for ten more years first.', spec=(SCIENTIST, 1))],
      'A long wooden table in an adobe room with seven empty chairs and seven pens laid on blank papers, a large map '
      'of a branching river basin pinned on the wall; through the window a dry red canyon with a thin river at its '
      'bottom. Adobe ochre, dark wood, red rock.')

story(24, 6, 'TECH_HZ_RIVER_BASIN_PLANNING', 'LEVEES_ONLY', 'Levees only',
      'corrected: the levees-only policy dates from 1885 (the plan: fifty years); more than 600,000 driven from their '
      'homes (637,000 relocated, over 700,000 homeless); the toll of about 500 and the Greenville levee added',
      'spring 1927, the lower Mississippi',
      'the people of the Mississippi Delta, most of them Black farm families',
      'PBS American Experience, "Fatal Flood: The Mississippi River Commission and the Army Corps of Engineers" '
      '(fetched): in 1885 the Mississippi River Commission adopted a levees-only policy, on the theory that a river '
      'held by levees would scour its own bed deep enough to carry any flood to the sea. Wikipedia "Great Mississippi '
      'Flood of 1927" (fetched): levees broken in at least 145 places; 27,000 square miles (70,000 km2) flooded; about '
      '500 died; 637,000 forced to relocate, more than 700,000 homeless; 69 percent of the 325,146 in the relief camps '
      'were African American; over 13,000 evacuees near Greenville were stranded for days on the levee crest without '
      'food or clean water; under the Flood Control Act of 1928 floodways were built to divert excess flow.',
      'The river board of the %s1_civ_adjective city of %s2_city must decide how to hold the great river in flood.',
      'From 1885 the Mississippi River Commission held to a policy of levees only: walled in, the river would scour its '
      'own bed deep enough to carry any flood to the sea. In the spring of 1927 it broke the levees in at least 145 '
      'places, covered some 70,000 square kilometres and drove more than 600,000 people from their homes; about 500 '
      'died. Most of those in the relief camps were Black, and near Greenville thousands were stranded on the levee '
      'crest for days without food or clean water. The law of 1928 gave the river floodways. The river board of '
      '%s2_city must decide.',
      [ev('Give the river room: floodways and spillways.', spec=(ENGINEER, 1)),
       ev('Raise the levees once more, and save the rest.', **gold(6))],
      'A vast brown flood covering a flat landscape to the horizon, roofs and treetops just above the water, a long '
      'grassy levee crest crowded with families, mules and tents, a paddle steamer approaching. Muddy brown, overcast '
      'sky, green levee.')

story(25, 6, 'TECH_HZ_SOIL_MECHANICS', 'DAM_AT_SAN_FRANCISQUITO', 'The dam at San Francisquito',
      'corrected: at least 431 dead (the plan: more than 430); the claim that no geologist was asked is not in the '
      'fetched source and is left out; the defective foundation and the old landslide under the east abutment from '
      'the investigations',
      '12-13 March 1928, San Francisquito Canyon, California',
      'William Mulholland, chief engineer of the Los Angeles water bureau, and the people of the Santa Clara valley',
      'Wikipedia "St. Francis Dam" (fetched): built 1924-1926 in San Francisquito Canyon; on 12 March 1928 Mulholland, '
      'Van Norman and Harnischfeger inspected the dam and a new leak and judged it safe; two and a half minutes before '
      'midnight that day the dam failed; at least 431 people died; a defective foundation and design flaws; the '
      'geologist Bailey Willis found an old landslide in the mountain forming the eastern abutment; at the coroner\'s '
      'inquest Mulholland said: "If there was an error in human judgment, I was the human, I won\'t try to fasten it '
      'on anyone else." The failure ended his career.',
      'The engineers of the %s1_civ_adjective city of %s2_city have chosen the site of a new dam.',
      'On 12 March 1928 William Mulholland, the engineer who had brought water to Los Angeles, went up to his St. '
      'Francis Dam with his assistant to look at a new leak, and judged it harmless. Two and a half minutes before '
      'midnight the dam failed, and the flood killed at least 431 people in the valley below. The investigators found '
      'its rock foundation defective; on one side it stood against an old landslide. At the inquest Mulholland said '
      'that if there had been an error in human judgment, he was the human. The engineers of %s2_city have chosen a '
      'site for a dam.',
      [ev('Let geologists judge every dam site first.', spec=(SCIENTIST, 1)),
       ev('Build the water supply quickly, somewhere else.', **gold(6))],
      'A narrow dry canyon in southern California at dawn: a tall concrete dam shattered into great tilted blocks, '
      'one central section still standing alone, the valley below scoured to bare rock and mud. Grey concrete, brown '
      'hills, pale sky.')

story(26, 6, ['TECH_HZ_COASTAL_ENGINEERING'], 'SHIP_IN_THE_DIKE', 'The ship in the dike',
      'corrected and refocused: the flood itself is already told by the live Delta Works and Coastal Engineering texts '
      '(round 8 CU, RO: date, 1,836 dead, the Delta plan), so the story tells the river ship that plugged the '
      'Groenendijk; "within three weeks a commission" is left out; Sunday morning corrected to the night of Saturday',
      'night of 31 January - 1 February 1953, Nieuwerkerk aan den IJssel, the Netherlands',
      'the mayor of Nieuwerkerk and the crew of the river ship De Twee Gebroeders',
      'Wikipedia "North Sea flood of 1953" (fetched): the night of Saturday 31 January to the morning of 1 February '
      '1953; a high spring tide and a severe windstorm; 1,836 deaths in the Netherlands, 307 in England, 19 in '
      'Scotland, 28 in Belgium, more than 230 at sea; the Schielands Hoge Zeedijk was all that protected three million '
      'people in North and South Holland; its Groenendijk stretch began to collapse around 5:30 am on 1 February; the '
      'mayor of Nieuwerkerk commandeered the river ship De Twee Gebroeders and ordered the owner to plug the hole by '
      'sailing it into the breach; the ship lodged firmly in the dike and saved many lives.',
      'The dike watch of the %s1_civ_adjective city of %s2_city is out in a storm tide.',
      'In the night of 31 January 1953 a spring tide and a north-westerly storm drove the North Sea over the dikes of '
      'the south-western Netherlands. Near Rotterdam a single river dike, the Schielands High Seadyke, stood between '
      'the sea and three million people, and towards dawn its Groenendijk stretch began to give way. The mayor of '
      'Nieuwerkerk commandeered a river ship, De Twee Gebroeders, and had her owner sail her into the breach. She '
      'lodged fast and the dike held. In the Netherlands 1,836 people drowned that night. The dike watch of %s2_city '
      'is out tonight.',
      [ev('Close the sea arms, and shorten the coast.', spec=(ENGINEER, 1)),
       ev('Honour the crew of the ship and the volunteers on the dike.', culture=CULT[6])],
      'A storm at dawn on a grassy river dike: a black river barge wedged sideways into a gap in the dike, spray '
      'bursting around its hull, men with sandbags on the crest, low flooded fields and farmhouse roofs behind. Storm '
      'grey, black hull, white spray.',
      coast=True)

story(27, 6, 'TECH_HZ_RIVER_BASIN_PLANNING', 'OPERATION_NOAH', 'Operation Noah',
      'corrected: the plan\'s "given far less" is replaced by what the sources say: views differ on the aid, and an '
      'anthropologist who has followed the Tonga since the 1950s calls most of them development refugees still; '
      'the leader of the rescue named',
      '1958-1964, Lake Kariba, the Zambezi',
      'the game rangers of Operation Noah under Rupert Fothergill; the Tonga people of the Zambezi valley',
      'Wikipedia "Operation Noah (Kariba)" (fetched): a wildlife rescue on the Zambezi from 1958 to 1964 as Lake '
      'Kariba filled behind the Kariba Dam; led by Rupert Fothergill; over 6,000 animals (elephants, antelopes, '
      'rhinos, lions, leopards, zebras, warthogs, birds and snakes) rescued and moved, largely to Matusadona. '
      'Wikipedia "Kariba Dam" (fetched): the reservoir forced the resettlement of about 57,000 Tonga people on both '
      'sides of the Zambezi; many different perspectives on how much aid they were given; the anthropologist Thayer '
      'Scudder (1930 - October 2026, per Wikipedia), who studied them from the late 1950s: most are still development refugees, many on less '
      'productive land (not named in the popup).',
      'The water is rising behind the new dam of the %s1_civ_adjective city of %s2_city.',
      'When the Kariba Dam closed the gorge of the Zambezi in the late 1950s, the rising lake turned hills into '
      'shrinking islands. From 1958 to 1964 game rangers in small boats, led by Rupert Fothergill, caught more than '
      'six thousand animals, from snakes and antelopes to elephants and rhinos, and carried them to the mainland. '
      'Before the water came, about 57,000 Tonga people of the valley had been moved from their homes. Views differ on '
      'how much help they were given; an anthropologist who followed them from the late 1950s wrote that most were '
      'still refugees of development. The water is rising behind the dam of %s2_city.',
      [ev('Send boats for the animals on the islands.', culture=CULT[6]),
       ev('Build the new villages first, for the people who must move.', spec=(ENGINEER, 1))],
      'A wide lake rising among drowned grey treetops in a hot African valley, a small motorboat with rangers lifting '
      'a tied antelope aboard, a shrinking island with a few animals on it, and on the far shore families with '
      'bundles leaving thatched villages. Blue water, grey trees, red earth.')

story(28, 6, 'TECH_MODERN_SEISMOLOGY', 'MOUNTAIN_ABOVE_THE_LAKE', 'The mountain above the lake',
      'corrected: the slope moved from 1960, with a slide of about 800,000 cubic metres on 4 November 1960 (the plan: '
      'creeping for three years); the toll as the record gives it (about 2,000); the plan\'s choice "Trust the wall" '
      'is changed so that no choice makes light of the dead',
      '9 October 1963, the Vajont valley, Italy',
      'the people of Longarone and the villages of the Piave valley',
      'Wikipedia "Vajont Dam" (fetched): 262 m high, one of the tallest dams in the world, built 1957-1960 (completed '
      'October 1959, filling from February 1960); minor landslides through the summer of 1960; on 4 November 1960 a '
      'landslide of about 800,000 cubic metres fell into the lake; reports of the instability of Monte Toc were '
      'dismissed and warnings disregarded; on 9 October 1963 the slope slid into the reservoir; a wave went over the '
      'dam, which remained almost intact; Longarone, Pirago, Rivalta, Villanova and Fae were destroyed; about 2,000 '
      'died (estimates 1,900-2,500; official 1,917).',
      'The engineers of the %s1_civ_adjective city of %s2_city are filling the lake behind a new high dam.',
      'The Vajont Dam in the Italian Alps, 262 metres high and among the tallest in the world, was finished in 1959. As '
      'its lake was filled, the slope of Monte Toc above it began to move; in November 1960 a slide of some 800,000 '
      'cubic metres fell into the water, and the warnings that the mountain was unstable were set aside. On 9 October '
      '1963 the slope slid into the lake all at once. A wave went over the dam, which stood almost undamaged, and '
      'destroyed Longarone and the villages below; about two thousand people died. The engineers of %s2_city are '
      'filling a new lake.',
      [ev('Listen to the geologists, and lower the lake.', spec=(SCIENTIST, 1)),
       ev('Fill it slowly, and watch the slopes day and night.', **gold(6))],
      'A deep narrow Alpine gorge closed by a tall thin concrete arch dam, the reservoir behind it filled by a vast '
      'fresh scar of rock and earth where a mountainside has slid in, mist and spray above the crest, the valley floor '
      'below covered in grey mud. Grey concrete, raw brown rock, white mist.')

# ------------------------------------------------------------------ E07 Information (2)
story(29, 7, 'TECH_ECOLOGICAL_ENGINEERING', 'SEA_THAT_LEFT', 'The sea that left',
      'corrected: the leaking, poorly built canals named as part of the cause; "salt from the dry bed" not checked and '
      'left out; the Kokaral dike of 2005 and the return of the fish from the fetched page',
      'from the early 1960s, the Aral Sea, Central Asia',
      'the people of the Aral shore',
      'Wikipedia "Aral Sea" (fetched): formerly the fourth-largest lake in the world (68,000 km2); in the early 1960s '
      'the Amu Darya and the Syr Darya were diverted by Soviet irrigation projects to grow cotton and other crops in '
      'the desert; many canals poorly built, allowing leakage and evaporation; by 2007 it had shrunk to 10 percent of '
      'its original size; the Kokaral dam was completed in 2005 to save the North Aral Sea; by 2008 its level had '
      'risen 12 m, and by 2013 fish were again present in numbers for some fishing; fishing ports such as Muynak left '
      'far from the water.',
      'The canal builders of the %s1_civ_adjective city of %s2_city propose to turn a river onto the desert.',
      'In the early 1960s the Amu Darya and the Syr Darya, the two rivers that fed the Aral Sea, were turned onto the '
      'desert to grow cotton for export. Many of the new canals were poorly built and lost much of their water to '
      'leaks and evaporation. The Aral Sea, once the fourth largest lake in the world, shrank to a tenth of its size by '
      '2007, and its fishing ports were left far inland. In 2005 Kazakhstan finished the Kokaral dike to keep the Syr '
      'Darya\'s water in the northern part; the water rose there, and the fish came back. The canal builders of '
      '%s2_city have desert to water.',
      [ev('Line the canals, and send the river some of its water.', culture=CULT[7]),
       ev('Grow the cotton.', **gold(7))],
      'A rusting fishing boat stranded on a cracked white salt flat that stretches to the horizon, camels walking past, '
      'a thin distant line of blue water, a dust storm rising on the far side. Bleached white, rust red, pale blue '
      'sky.')

story(30, 7, ['TECH_HZ_BUILDING_WITH_NATURE', 'TECH_HZ_REWILDING'], 'ROOM_FOR_THE_RIVER', 'Room for the river',
      'corrected: more than 200,000 evacuated in 1993 and 1995, and no dike broke (the plan: 250,000 in 1995); the '
      'programme ran 2006-2015. Technology: Building with Nature is the plan\'s choice, but batch KT now places it in '
      'the Atomic era (column 117); the generator then takes the live Information-era Rewilding (column 123) so that '
      'the era layout of the plan holds',
      '1993-2015, the Rhine and Meuse, the Netherlands',
      'the river boards and people of the Dutch river land',
      'Wikipedia "Room for the River" (fetched): in 1993 and 1995 floods threatened the Rhine delta and over 200,000 '
      'people were evacuated, though no dikes broke; the programme ran from 2006 to 2015, about forty projects, a '
      'budget of 2.2 billion euros; measures: moving dikes away from the river, depoldering, lowering floodplains, '
      'deepening side channels, lowering groynes, removing obstacles, a green flood bypass.',
      'The river board of the %s1_civ_adjective city of %s2_city is planning the next height of its dikes.',
      'In 1993 and again in 1995 the Rhine and the Meuse rose so high in the Netherlands that more than 200,000 people '
      'were evacuated, though no dike broke. A country that had answered every flood for centuries with a higher dike '
      'now chose to give its rivers more room instead. From 2006 to 2015 the Room for the River programme moved dikes '
      'back from the banks, lowered floodplains, deepened side channels, removed obstacles and dug a green bypass for '
      'floods: some forty projects for about 2.2 billion euros. The river board of %s2_city is planning its next '
      'dike.',
      [ev('Move the dike back, and give the river its floodplain.', culture=CULT[7]),
       ev('Raise the dike once more.', spec=(ENGINEER, 1))],
      'A wide river in flood spreading across a green floodplain between a new dike set far back from the bank and the '
      'old dike, a new reed-lined side channel, cows on a raised mound, a church spire and houses safe behind. Green '
      'grass, silver water, big white clouds.')


# ====================================================================================== ORDER and RANKS
STORIES.sort(key=lambda s: (s['era'], s['n']))
_by_era = collections.defaultdict(list)
for _s in STORIES:
    _by_era[_s['era']].append(_s)
for _e, _lst in _by_era.items():
    for _i, _s in enumerate(_lst):
        _s['rank'] = _i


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
    if e.get('culture'):
        a('\t\t\t<iCulture>%d</iCulture>' % e['culture'])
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


def describe(e):
    parts = []
    if e.get('gold'):
        parts.append('gold %d-%d' % (e['gold'], e['gold'] + (e.get('rgold') or 0)))
    if e.get('culture'):
        parts.append('%d culture' % e['culture'])
    if e.get('spec'):
        sp = e['spec'][0].replace('SPECIALIST_', '').title()
        parts.append('free %s (%s)' % (sp, 'production' if e['spec'][0] == ENGINEER else 'great people points'))
    return ', '.join(parts) or 'nothing'


def tsv_clean(x):
    return x.replace('\t', ' ').replace('\n', ' ')


def build():
    gen = 'Generated by HorizonsDev/staging/KE/_work/gen_ke.py'
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch KE (round 12 Worldwright, Act I Earthworks): thirty true stories of earth and '
            'water, two choices each. iWeight -1, paced by the PythonCanDo hook %s (CvRandomEventInterface wrapper of '
            'HzWorldwright.storyTurn, batch KP; ranks in stories_KE.tsv). %s -->' % (HOOK, gen),
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
            '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch KE (round 12 Worldwright): the two choices of each story (city effects on the '
           'picked city; the first or second always costs nothing). Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">',
           '\t<EventInfos>']
    for s in STORIES:
        c = '\t\t<!-- KE %d: %s (%s, %s, rank %d) -->' % (s['n'], s['title'], s['tech'], ERAS[s['era']].title(),
                                                        s['rank'])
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
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for s in STORIES:
        art.append('%s\tevent\t%s (story %s; 256x256)\t%s' % (art_id(s), s['title'], ttype(s), s['art']))
    pace = ['trigger\tera\trank\tthread\ttech']
    for s in STORIES:
        pace.append('%s\t%d\t%d\t%s\t%s' % (ttype(s), s['era'], s['rank'], THREAD, s['tech']))
    final = ['n\ttrigger\tera\trank\ttech\tcol\ttech_source\tcoast\ttitle\tdate_and_place\tpeople\tchoice_1\teffect_1'
             '\tchoice_2\teffect_2\tbody_words\tstatus\tsource']
    for s in sorted(STORIES, key=lambda x: x['n']):
        e1, e2 = s['events']
        final.append('\t'.join(tsv_clean(str(x)) for x in (
            s['n'], ttype(s), '%02d %s' % (s['era'], ERAS[s['era']].title()), s['rank'], s['tech'], s['col'],
            TECHS.get(s['tech'], (0, 0, '?'))[2], 'yes' if s['coast'] else 'no', s['title'], s['date_place'],
            s['people'], e1['desc'], describe(e1), e2['desc'], describe(e2), words(s['text']), s['status'],
            s['source'])))
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % BATCH), trig)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventInfos.xml' % BATCH), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), txt)
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art)
    write(os.path.join(HERE, 'art_%s.tsv' % BATCH), art)
    write(os.path.join(OUT, 'stories_%s.tsv' % BATCH), pace)
    write(os.path.join(HERE, 'stories_%s.tsv' % BATCH), final)


# ====================================================================================== SELF-CHECKS
PLACEHOLDER = re.compile(r'%[sdD]\d+(?::\d+)?(?:_[a-z_]+)?')
ALLOWED = {'body': {'%s2_city'}, 'news': {'%s1_civ_adjective', '%s2_city'}, 'button': set()}
BODY_WORDS = (60, 110)
EFFECT_KEYS = ('gold', 'rgold', 'culture', 'spec')


def words(x):
    return len(x.split())


def kind_of(e):
    if e.get('culture'):
        return 'culture'
    if e.get('spec'):
        return 'production' if e['spec'][0] == ENGINEER else 'great people'
    if e.get('gold'):
        return 'gold'
    return 'nothing'


def is_free(e):
    """Costs nothing and can always be applied: no culture (refused near the culture ceiling), no negative value."""
    return not e.get('culture') and all((e.get(k) or 0) >= 0 for k in ('gold', 'rgold'))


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
        if kind == 'body' and eng.count('%s2_city') != 1:
            problems.append('%s: body should name the city exactly once' % k)
        if kind == 'body' and '%s2_city' not in eng.split('. ')[-1]:
            problems.append('%s: the realm (the city) should come in at the end' % k)
        if kind == 'button' and (n > 14 or not eng.endswith('.')):
            problems.append('%s: button text has %d words or no full stop' % (k, n))
        if kind == 'news' and ('%s2_city' not in eng or '%s1_civ_adjective' not in eng or not (8 <= n <= 30)):
            problems.append('%s: world news should name the civilization and the city in 8-30 words' % k)
    if WEIGHT != -1 or HOOK != 'hzWorldwrightStoryTurn':
        problems.append('iWeight -1 and the pacer hook hzWorldwrightStoryTurn are required')
    if len(STORIES) != 30:
        problems.append('%d stories (want 30)' % len(STORIES))
    for x in ('n', 'name', 'title'):
        vals = [str(s[x]).lower() for s in STORIES]
        if len(set(vals)) != len(vals):
            problems.append('duplicate story %s' % x)
    per_era = collections.Counter(s['era'] for s in STORIES)
    if dict(per_era) != PLAN_PER_ERA:
        problems.append('stories per era %s (the plan: %s)' % (dict(sorted(per_era.items())), PLAN_PER_ERA))
    for e, lst in _by_era.items():
        if len(lst) > MAX_RANKS:
            problems.append('era %02d has %d stories: more than the %d ranks of the pacer' % (e, len(lst), MAX_RANKS))
    for s in STORIES:
        nm = s['name']
        if not re.match(r'^[A-Z0-9]+(_[A-Z0-9]+)*$', nm):
            problems.append('%s: name is not upper-case ASCII with underscores' % nm)
        if s['tech'] not in TECHS:
            problems.append('%s: technology %s unknown (not live, not planned)' % (nm, s['tech']))
            continue
        if s['era'] != s['want_era']:
            problems.append('%s: %s is in era %d, the plan puts the story in era %d (candidates %s)' % (
                nm, s['tech'], s['era'], s['want_era'], s['cands']))
        if s['col'] <= CUTOFF_COL:
            problems.append('%s: %s is at column %d (cut-off: column %d and earlier)' % (nm, s['tech'], s['col'],
                                                                                         CUTOFF_COL))
        if len(s['events']) != 2:
            problems.append('%s: %d choices (want 2)' % (nm, len(s['events'])))
        kinds = [kind_of(e) for e in s['events']]
        if len(set(kinds)) != len(kinds):
            problems.append('%s: the two choices are of the same kind (%s)' % (nm, kinds))
        if not any(is_free(e) for e in s['events']):
            problems.append('%s: no choice that costs nothing and can always be applied' % nm)
        for i, e in enumerate(s['events'], 1):
            extra = set(e) - set(EFFECT_KEYS) - {'desc', 'aivalue'}
            if extra:
                problems.append('%s_%d: unknown or forbidden effect %s' % (nm, i, sorted(extra)))
            if not any(e.get(k) for k in EFFECT_KEYS):
                problems.append('%s_%d: no effect at all' % (nm, i))
            if any((e.get(k) or 0) < 0 for k in ('gold', 'rgold', 'culture')):
                problems.append('%s_%d: a negative value (a cost)' % (nm, i))
            if e.get('rgold') and not e.get('gold'):
                problems.append('%s_%d: iRandomGold without iGold' % (nm, i))
            if (e.get('gold') or 0) + (e.get('rgold') or 0) > GOLD_GAIN_MAX[s['era']]:
                problems.append('%s_%d: gold above the era envelope %d' % (nm, i, GOLD_GAIN_MAX[s['era']]))
            if (e.get('culture') or 0) > CULTURE_MAX[s['era']]:
                problems.append('%s_%d: culture above the era envelope %d' % (nm, i, CULTURE_MAX[s['era']]))
            if e.get('spec') and (e['spec'][1] != 1 or e['spec'][0] not in LIVE_SPECS):
                problems.append('%s_%d: one free LIVE specialist only' % (nm, i))
        for x in (s['title'], s['people'], s['source'], s['art'], s['status'], s['date_place']):
            if '\t' in x or '\n' in x or '|' in x:
                problems.append('%s: tab, newline or pipe in a table field' % nm)
        try:
            (s['title'] + s['art'] + s['source'] + s['status']).encode('ascii')
        except UnicodeEncodeError:
            problems.append('%s: non-ASCII in a table field' % nm)
        if not (20 <= words(s['art']) <= 90):
            problems.append('%s: art brief has %d words (want 20-90)' % (nm, words(s['art'])))
        if re.search(r'\b(text|letters|inscription|flag|logo|portrait)\b', s['art'], re.I):
            problems.append('%s: the art brief asks for text, a flag, a logo or a portrait' % nm)
    return problems


def table():
    rows = ['| n | E / rank | Technology (col; source; until) | Story | City | Choices | Status |',
            '|---|---|---|---|---|---|---|']
    for s in sorted(STORIES, key=lambda x: x['n']):
        city = 'pop >= %d%s' % (MIN_POP[s['era']], ', coast' if s['coast'] else '')
        ch = ' / '.join('%s%s (%s)' % ('*' if is_free(e) else '', e['desc'], describe(e)) for e in s['events'])
        rows.append('| %d | %02d / %d | %s (%d; %s; until %s) | %s | %s | %s | %s |' % (
            s['n'], s['era'], s['rank'], s['tech'], s['col'], TECHS.get(s['tech'], (0, 0, '?'))[2],
            ', '.join(t[5:] for t in obsolete(s)) or 'never', s['title'], city, ch, s['status']))
    return '\n'.join(rows)


if __name__ == '__main__':
    probs = check()
    build()
    print('technologies: %s' % ', '.join(sorted(set('%s=%s' % (s['tech'], TECHS.get(s['tech'], (0, 0, '?'))[2])
                                                    for s in STORIES))))
    print('stories %d; events %d; text keys %d' % (len(STORIES), sum(len(s['events']) for s in STORIES), len(texts())))
    bw = [words(s['text']) for s in STORIES]
    print('popup body words: min %d max %d mean %.0f' % (min(bw), max(bw), sum(bw) / float(len(bw))))
    for s in STORIES:
        print('  %-44s rank %d col %3d body %3d, news %2d' % (tname(s), s['rank'], s['col'], words(s['text']),
                                                             words(s['news'])))
    print('per era: %s' % ', '.join('E%02d %d' % (e, n) for e, n in sorted(collections.Counter(
        s['era'] for s in STORIES).items())))
    if '--table' in sys.argv:
        print(table())
    if probs:
        print('SELF-CHECK PROBLEMS: %d' % len(probs))
        for p in probs:
            print('  - ' + p)
        sys.exit(1)
    print('self-check OK')
