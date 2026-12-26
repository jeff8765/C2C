# -*- coding: ascii -*-
"""Generator for Horizons batch RQ (round 11 "Grandeur"): the thread "the Quest" - the exploration of extremes.

    python gen_rq.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_RQ_CIV4BuildingInfos.xml        8 ordinary buildings (2 Jovian), 3 World Wonders, capstone
  Modules\\Horizons\\Horizons_RQ_CIV4UnitInfos.xml            2 units (an air recon balloon, a sea explorer submersible)
  Modules\\Horizons\\Horizons_RQ_CIV4ArtDefines_Unit.xml      their art defines (live model, own button)
  XML\\GameText\\Modules\\Horizons\\Horizons_RQ_CIV4GameText.xml   buildings, units, the four texts of the 6 technologies
  techs_RQ.tsv, art_RQ.tsv, rehome_RQ.tsv, gp_names_RQ.tsv, hints_RQ.json
Prices come from content\\r11\\TECH_PLAN_R11.tsv (cost_col) at every run (ROUND11_GUIDE 4.2); a technology that is not
in the plan yet gets a PROVISIONAL cost_col = the median cost_col of the live technologies of its draft era, and a line
"PROVISIONAL: <type>" is printed. Edit here and re-run; never hand-edit the generated files. notes_RQ.md is by hand.
Pattern: batch RZ (gen_rz.py) for buildings; units are deep copies of live units with an explicit edit list.
"""
import copy, io, json, os, re, statistics, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
RQ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(RQ))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
PLAN = os.path.join(R11, 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(R11, 'TECH_DRAFT_R11.tsv')
COLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
LEVELS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
EARTH = ['MAPCATEGORY_EARTH']
JOVIAN = ['MAPCATEGORY_JOVIAN']       # named-world category: the giant planets and their moons (DECISIONS_R11 10, PH)
RULE = {'REG': 'rule_REG', 'NW': 'rule_NW', 'WW': 'rule_WW'}
THREAD = 'RQ'

USE_TRADITION = True          # the capstone's free promotion (batch NA writes PROMOTION_HZ_TRADITION_QUEST)
TRADITION = 'PROMOTION_HZ_TRADITION_QUEST'


def tradition_known():
    """the block is written only once the promotion exists (live, or staged by batch NA)"""
    if TRADITION in set(R['types']):
        return True
    na = os.path.join(HZ, 'staging', 'NA', 'Modules', 'Horizons')
    if os.path.isdir(na):
        for f in os.listdir(na):
            if f.endswith('PromotionInfos.xml') and ('<Type>%s</Type>' % TRADITION) in io.open(
                    os.path.join(na, f), encoding='utf-8', errors='replace').read():
                return True
    return False


TRADITION_ON = USE_TRADITION and tradition_known()


def read_tsv(path):
    lines = io.open(path, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    return [dict(zip(head, ln.split('\t'))) for ln in lines[1:] if ln.strip()]


PLAN_ROWS = read_tsv(PLAN)
PLAN_RQ = dict((d['type'], d) for d in PLAN_ROWS if d.get('round') == '11' and d.get('thread') == THREAD)
PLAN_ALL = dict((d['type'], d) for d in PLAN_ROWS)
DRAFT_RQ = dict((d['type'], d) for d in read_tsv(DRAFT) if d.get('batch') == THREAD and d.get('priority') == 'must')
DRAFT_ALL = dict((d['type'], d) for d in read_tsv(DRAFT))

LIVE_COLS = {}
for _d in read_tsv(COLS):
    if _d.get('cost_col', '').strip():
        LIVE_COLS[_d['type']] = float(_d['cost_col'])

LEVEL = {}
for _d in read_tsv(LEVELS):
    if not _d.get('cost_col', '').strip() or not _d.get('rule_REG', '').strip():
        continue
    c = int(float(_d['cost_col']))
    cur = LEVEL.setdefault(c, dict(_d))
    if not cur.get('median_unit') and _d.get('median_unit'):
        cur['median_unit'] = _d['median_unit']

ERA_MAP = {'STELLAR': 'C2C_ERA_GALACTIC'}


def era_type(name):
    name = name.strip().upper()
    if name.startswith('C2C_ERA_'):
        return name
    return ERA_MAP.get(name, 'C2C_ERA_' + name)


def era_median_cost_col(era):
    vals = []
    for t, i in R['techs'].items():
        if not i.get('enabled') or i.get('era') != era:
            continue
        if t in PLAN_ALL and PLAN_ALL[t].get('cost_col', '').strip():
            vals.append(float(PLAN_ALL[t]['cost_col']))
        elif t in LIVE_COLS:
            vals.append(LIVE_COLS[t])
    return int(round(statistics.median(vals)))


PROVISIONAL = []


def cost_col(tech):
    if tech in PLAN_ALL and PLAN_ALL[tech].get('cost_col', '').strip():
        return int(float(PLAN_ALL[tech]['cost_col']))
    if tech in LIVE_COLS:
        return int(LIVE_COLS[tech])
    if tech in DRAFT_ALL:
        if tech not in PROVISIONAL:
            PROVISIONAL.append(tech)
        return era_median_cost_col(era_type(DRAFT_ALL[tech]['era']))
    raise KeyError('no cost column for %s' % tech)


def cost(e):
    """House rule at the most advanced cost column of PrereqTech + and_techs: rule_REG / rule_NW / rule_WW."""
    c = max([cost_col(e['tech'])] + [cost_col(t) for t in e.get('and_techs', [])])
    return int(float(LEVEL[c][RULE[e['kind']]]))


def unit_cost(tech, override=None):
    """the column's median unit cost; an override is used where that median is skewed (notes section 3)"""
    if override:
        return override
    return int(float(LEVEL[cost_col(tech)]['median_unit']))


def tech_era(tech):
    if tech in PLAN_RQ:
        return era_type(PLAN_RQ[tech]['era'])
    return era_type(DRAFT_RQ[tech]['era'])


def tech_name(t):
    if t in PLAN_ALL and PLAN_ALL[t].get('name'):
        return PLAN_ALL[t]['name']
    if t in DRAFT_ALL:
        return DRAFT_ALL[t]['name']
    return R['techs'].get(t, {}).get('desc') or t


# ------------------------------------------------------------------ XML value helpers (CL / RZ pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


SCI, ENG, DOC = 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER', 'SPECIALIST_DOCTOR'
# review 2026-11-28 (r11-rev-t5): the final plan DROPPED TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS (DECISIONS_R11 18).
# Its four texts are gone; its two Jovian space buildings moved to the thread's latest remaining technology, Analog
# Missions (Information, x 137), as buildings that WAIT: they also need TECH_DEEP_SPACE_COLONIES (x 153, Transhuman),
# the technology from which deep-space (outer-system) colonies exist (ROUND9_GUIDE 2), through TechTypes. Price
# (cost column of the later technology) and the round-9 caps are those of the Transhuman era, as before.
PPH, POL, STR, BAT, ANA = (
    'TECH_HZ_PRESSURE_PHYSIOLOGY', 'TECH_HZ_POLAR_EXPLORATION', 'TECH_HZ_STRATOSPHERIC_BALLOONING',
    'TECH_HZ_BATHYSCAPHES', 'TECH_HZ_ANALOG_MISSIONS')
DSC = 'TECH_DEEP_SPACE_COLONIES'      # live, new grid x 153, cost column 111
ORDER = [PPH, POL, STR, BAT, ANA]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[PPH] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:2', 'iHealth:1',
    'Honest epigraph: the title of Paul Bert, La Pression barometrique: recherches de physiologie experimentale '
    '(Paris: G. Masson, 1878), title page; no verified quotation found (notes section 5)',
    "Air presses on the body with the weight of the whole atmosphere, and the body is made for that weight alone. "
    "Climbers and balloonists who rose too high grew faint, blind and confused: on 15 April 1875 the balloon Zenith "
    "climbed above 8,000 metres over France, and two of its three aeronauts, Joseph Croce-Spinelli and Theodore "
    "Sivel, died of the thin air while Gaston Tissandier survived. Below the surface the danger ran the other way. "
    "Men who dug the foundations of the Eads Bridge at St Louis and the Brooklyn Bridge in caissons of compressed air "
    "came up with crippling pains, the bends. In La Pression barometrique (1878) Paul Bert showed that thin air harms "
    "by its want of oxygen, that oxygen under high pressure is itself a poison, and that the bends come from nitrogen "
    "bubbling out of the blood when the pressure falls too fast. John Scott Haldane's staged decompression tables of "
    "1908 made deep diving safer, and bottled oxygen carried climbers and pilots ever higher.",
    '"La pression barometrique: recherches de physiologie experimentale." - Paul Bert, title page, 1878',
    "Pressure Physiology brings the Hyperbaric Chamber, the Altitude Research Station and the Capanna Regina "
    "Margherita: health and research from the study of the body under too little and too much air.",
    'A human head in profile inside a round brass diving-helmet window, small air bubbles rising beside it and a '
    'pressure gauge needle above. Brass, steel grey and sea blue.')
TECHS[POL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_CULTURE:2;FLAVOR_GROWTH:1', '',
    'Apsley Cherry-Garrard, The Worst Journey in the World (London: Constable, 1922), first line of the Introduction',
    "For three centuries sailors sought passages round the north of America and Asia, and the poles themselves lay "
    "beyond reach. Sir John Franklin's expedition of 1845 vanished in the Canadian Arctic with both its ships and all "
    "of its men, and the long search for them charted much of the northern archipelago. Explorers learned from the "
    "peoples of the Arctic to dress in furs, to build snow houses and to drive dogs. Fridtjof Nansen let his ship "
    "Fram freeze into the pack ice and drift across the Arctic Ocean from 1893 to 1896; Roald Amundsen reached the "
    "South Pole on 14 December 1911, and Robert Falcon Scott's party a month later, all five dying on the way back. "
    "Science travelled with the explorers. In the First International Polar Year of 1882 and 1883 eleven nations "
    "manned twelve stations around the Arctic and two in the far south, recording weather, magnetism and the aurora "
    "by one common plan, the first international programme of research of its kind.",
    '"Polar exploration is at once the cleanest and most isolated way of having a bad time which has been devised." '
    '- Apsley Cherry-Garrard',
    "Polar Exploration brings the Polar Institute, the polar ship Fram and the International Polar Commission, the "
    "capstone of the Quest: research and culture from the coldest ends of the Earth.",
    'A wooden three-masted polar ship locked in white pack ice under a pale green aurora, a sledge and dogs on the ice '
    'beside it. White, dark wood brown and aurora green.')
TECHS[STR] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_PRODUCTION:2;FLAVOR_MILITARY:1', '',
    'Honest epigraph: the plaque below the open door of the Excelsior III gondola, 16 August 1960 (Wikipedia '
    '"Project Excelsior"; Stratocat, "Joseph W. Kittinger and the Highest Step in the World", 2010)',
    "Above ten kilometres the air is too thin and cold to breathe, and no open basket could carry a person much "
    "higher. The Swiss physicist Auguste Piccard solved the problem with a sealed, pressurised aluminium sphere hung "
    "beneath a huge hydrogen balloon: on 27 May 1931 he and his assistant Paul Kipfer rose from Augsburg in the FNRS "
    "to 15,781 metres, the first people to enter the stratosphere and come back. Soviet and American flights "
    "followed. Explorer II carried Albert Stevens and Orvil Anderson to 22,066 metres over South Dakota on 11 "
    "November 1935 and brought back useful measurements of the stratosphere. After the war thin plastic balloons "
    "lifted instruments for science and for reconnaissance, and the United States Air Force's Manhigh and Excelsior "
    "flights tested sealed capsules, pressure suits and parachutes for spaceflight. On 16 August 1960 Joseph "
    "Kittinger stepped from an open gondola at about 31,300 metres and fell for four and a half minutes before his "
    "main parachute opened.",
    '"This is the highest step in the world." - Plaque on the gondola of Excelsior III, 1960',
    "Stratospheric Ballooning brings the Pressure Gondola Works and the Stratospheric Balloon, a reconnaissance craft "
    "that drifts high above any enemy fighter of its day.",
    'A tall, thin, teardrop-shaped silver balloon high in a dark blue sky, a small round metal gondola hanging below '
    'it, the curve of the Earth beneath. Silver, deep blue and white.')
TECHS[BAT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_GROWTH:1', '',
    'William Beebe, Half Mile Down (1934; new edition New York: Duell, Sloan and Pearce, 1951), p. 148, as quoted on '
    'Wikiquote "William Beebe"',
    "The deep sea crushes: every ten metres of water adds the weight of another atmosphere. In 1930 the naturalist "
    "William Beebe and the engineer Otis Barton were lowered off Bermuda in the Bathysphere, a steel ball hung on a "
    "cable, and in 1934 they reached 923 metres. A cable limits depth, so Auguste Piccard designed a craft that "
    "could dive free, the bathyscaphe: a small steel sphere for the crew slung beneath a large float filled with "
    "petrol, which is lighter than water and hardly compressible, with iron shot as ballast to be dropped for the "
    "ascent. His Trieste, later bought by the United States Navy, carried his son Jacques Piccard and Don Walsh to "
    "the floor of the Challenger Deep, nearly eleven kilometres down, on 23 January 1960. Smaller and nimbler "
    "research submersibles followed. Among them was Alvin, commissioned in 1964, whose dives in 1977 found the "
    "warm springs of the Galapagos Rift and the animals that live around them on chemical energy, without sunlight.",
    '"It was a loneliness more akin to a first venture upon the moon or Venus than that from a plane in mid-ocean or '
    'a stance on Mount Everest." - William Beebe',
    "Bathyscaphes brings the Deep Submergence Laboratory, the Bathysphere and the Research Submersible, a sea "
    "explorer that slips beneath the surface unseen.",
    'A small white submersible with a round viewport and a mechanical arm, lit by its own lamps in the black deep '
    'beside a smoking chimney of a hot spring. Black, white and orange.')
TECHS[ANA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:2;FLAVOR_CULTURE:1', '',
    'Richard E. Byrd, Alone (New York: G. P. Putnam\'s Sons, 1938), chapter 2, as quoted on Wikiquote "Richard E. Byrd"',
    "Before anyone lives on another world, crews can rehearse the voyage on this one. Antarctic winter-over teams, "
    "cut off for months, became the first studies of small groups in isolation, and scientists began to build such "
    "analogs on purpose. Biosphere 2 in the Arizona desert sealed eight people inside a glass world of its own from "
    "1991 to 1993 and learned how hard a closed ecosystem is to balance. The Mars Desert Research Station was built "
    "in the Utah desert in the early 2000s for rotating crews who explore in mock spacesuits; at Concordia station on the high "
    "Antarctic plateau winter crews have been studied since 2005; in Moscow the six men of Mars-500 spent 520 days in "
    "a sealed mock spacecraft in 2010 and 2011; and HI-SEAS ran simulated Mars missions on the slopes of Mauna Loa in "
    "Hawaii from 2013. Analog missions test crew selection, isolation psychology, work schedules and closed-loop life "
    "support before people stake their lives on them far from Earth.",
    '"Half the confusion in the world comes from not knowing how little we need." - Richard E. Byrd',
    "Analog Missions brings the Analog Habitat, where crews in deserts and on the ice rehearse life on other worlds, "
    "and, once Deep Space Colonies opens the outer system, the Callisto Base Camp and the Telepresence Station for "
    "cities among the giant planets.",
    'A small white two-storey cylindrical habitat with round windows standing on red desert ground, a figure in a '
    'mock spacesuit beside it. Rust red, white and sky blue.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
# space = the ROUND9_GUIDE 5 cap the building sits under (notes section 4)
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    SPEC.append(k)


HYPERBARIC, ALTITUDE, POLAR_INST, GONDOLA, DSL, ANALOG = (
    'BUILDING_HZ_HYPERBARIC_CHAMBER', 'BUILDING_HZ_ALTITUDE_RESEARCH_STATION', 'BUILDING_HZ_POLAR_INSTITUTE',
    'BUILDING_HZ_PRESSURE_GONDOLA_WORKS', 'BUILDING_HZ_DEEP_SUBMERGENCE_LABORATORY', 'BUILDING_HZ_ANALOG_HABITAT')

# ------------------------------------------------------------------ Pressure Physiology (Industrial)
B(key='HZ_HYPERBARIC_CHAMBER', kind='REG', name='Hyperbaric Chamber', tech=PPH, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 2),
  gates=[],
  eff=[('CommerceChanges', commerce(0, 2)), ('iHealth', 2), ('SpecialistCounts', specialists([(DOC, 1)]))],
  props=[], flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+2 health, +2 research, 1 Doctor slot',
  pedia="A hyperbaric chamber is a steel vessel in which air can be pumped up to several times the pressure of the "
        "atmosphere and let down again slowly. The first ones served the men who dug river tunnels and bridge "
        "foundations in compressed air. Around 1890 the British engineer Ernest William Moir, alarmed at how many "
        "workers on the Hudson River tunnel in New York were dying of the bends, built the first medical air lock: "
        "stricken men were put back under pressure and brought out gently, and the method soon spread through the "
        "industry. Navies built recompression chambers for their divers, and later physicians found that air or pure "
        "oxygen under pressure helps against carbon monoxide poisoning, gas gangrene and wounds that will not heal. "
        "Many large hospitals keep a chamber today.",
  strategy="A pressure vessel for divers, tunnel workers and the sick adds health, research and a place for a "
           "doctor. Two of them are needed for the International Polar Commission.",
  icon='A thick round steel cylinder lying on its side with a heavy round door, a small porthole and a pressure '
       'gauge. Steel grey, white and brass.',
  splash=None)

B(key='HZ_ALTITUDE_RESEARCH_STATION', kind='REG', name='Altitude Research Station', tech=PPH, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_PEAK']))],
  eff=[('CommerceChanges', commerce(0, 4, 1))],
  props=[('EDUCATION', 3), ('TOURISM', 2)], flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+4 research, +1 culture, education 3, tourism 2; needs a mountain peak near the city',
  pedia="High mountains are a laboratory that no one has to build: the air thins with every step up, the cold "
        "deepens and the sky is clear. In the late nineteenth century scientists began to put observatories and "
        "laboratories on summits. Work on an observatory at 2,877 metres on the Pic du Midi in the Pyrenees began in "
        "1878; the railway that reached the Jungfraujoch in Switzerland in 1912 later carried researchers to the "
        "laboratories of the Sphinx observatory above it, where cosmic-ray plates gave the first clear evidence of a "
        "new particle in 1949; and in 1911 John Scott Haldane led an expedition to the summit of Pikes Peak in "
        "Colorado to measure how breathing adapts to thin air. Such stations study weather, cosmic rays, glaciers and "
        "the bodies of climbers and mountain peoples.",
  strategy="A laboratory high on a mountain adds research, a little culture and visitors. It needs a mountain peak "
           "near the city.",
  icon='A small stone and timber hut with an instrument mast and a round dome, clinging to a snowy rock ridge under '
       'a dark blue sky. White snow, grey rock and wood brown.',
  splash=None)

B(key='HZ_CAPANNA_REGINA_MARGHERITA', kind='WW', name='Capanna Regina Margherita', tech=PPH, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('PrereqInCityBuildings', blist([ALTITUDE]))],
  eff=[('CommerceChanges', commerce(0, 8, 4))] + culture_doubling(1) +
      [('iHealth', 2),
       ('GlobalBuildingExtraCommerces', gbec([(ALTITUDE, (0, 2)), (HYPERBARIC, (0, 1))]))],
  gp=('UNIT_DOCTOR', 3), props=[('EDUCATION', 8), ('TOURISM', 5)], flav=[('SCIENCE', 6), ('CULTURE', 3), ('GROWTH', 2)],
  nuke=True,
  summary='+8 research, +4 culture (doubles), +2 health, every Altitude Research Station +2 research, every '
          'Hyperbaric Chamber +1 research, Great Doctor points, education 8, tourism 5; needs an Altitude Research '
          'Station',
  pedia="The Capanna Regina Margherita stands on the Signalkuppe, or Punta Gnifetti, a summit of Monte Rosa on the "
        "border between Italy and Switzerland, at 4,554 metres: the highest building in Europe. The Italian Alpine "
        "Club had the hut prefabricated in the valley and carried up piece by piece, by mules and then on men's "
        "backs. It was opened on 18 August 1893 in the presence of Queen Margherita of Italy, to whom it is "
        "dedicated, as a research station for high-altitude medicine. Under the physiologist Angelo Mosso of Turin it "
        "soon became a centre for the study of how breathing and blood change in thin air, so much that in 1907 a "
        "larger institute bearing his name was built lower down; a weather station was added in 1899. The old hut "
        "was replaced by the present building in 1980, which still keeps a laboratory beside the beds of climbers.",
  strategy="Europe's highest laboratory adds research, lasting culture, health and Great Doctors, and every Altitude "
           "Research Station and Hyperbaric Chamber you own learns from it. It needs an Altitude Research Station in "
           "the city.",
  icon='A small wooden hut with a dark roof perched on the very top of a snowy rock summit, a flag beside it. White, '
       'grey rock and dark red wood.',
  splash='Dawn on the summit of Monte Rosa in 1893: a small wooden mountain hut with a pitched roof and shuttered '
         'windows sits on the bare rock tip of a snowy peak above a sea of clouds; roped climbers in long coats and '
         'hats arrive on the ridge, and a man in a dark coat reads a thermometer at the door. Pink dawn light, white '
         'snow, dark wood.')

# ------------------------------------------------------------------ Polar Exploration (Industrial)
B(key='HZ_POLAR_INSTITUTE', kind='REG', name='Polar Institute', tech=POL, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 4, 2)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 5), ('CULTURE', 2)],
  summary='+4 research, +2 culture, 1 Scientist slot, education 4; needs a University',
  pedia="Expeditions came home with notebooks, specimens and survivors' stories, and in the twentieth century "
        "nations built institutes to keep them and to plan the next. The Scott Polar Research Institute was founded "
        "at the University of Cambridge in 1920 by Frank Debenham, a geologist of Scott's last expedition, as a "
        "memorial to the men who died; in the same year Soviet Russia set up a Northern Research and Trade "
        "Expedition that grew into the Arctic and Antarctic Research Institute, which later carried crewed drifting "
        "stations onto the ice of the central Arctic. Other polar nations followed. A polar institute keeps archives, libraries and maps, trains the "
        "scientists who winter on the ice and plans the supply of distant stations.",
  strategy="An institute for the study of the polar regions adds research, culture and a place for a scientist to a "
           "city with a University. Two of them are needed for the International Polar Commission.",
  icon='A dignified brick institute building with a globe on its roof showing the white cap of a pole. Red brick, '
       'white and pale blue.',
  splash=None)

B(key='HZ_FRAM', kind='WW', name='Fram', tech=POL, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('bWater', 1), ('PrereqInCityBuildings', blist([POLAR_INST]))],
  eff=[('CommerceChanges', commerce(0, 8, 5))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([(POLAR_INST, (0, 2, 1))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 6), ('TOURISM', 5)], flav=[('SCIENCE', 6), ('CULTURE', 4)], nuke=True,
  summary='+8 research, +5 culture (doubles), every Polar Institute +2 research +1 culture, Great Scientist points, '
          'education 6, tourism 5; needs a coastal city with a Polar Institute',
  pedia="Wreckage of the American ship Jeannette, crushed by the ice off Siberia in 1881, turned up on the coast of "
        "Greenland, and Fridtjof Nansen concluded that the ice of the Arctic Ocean drifts across the polar sea. He "
        "asked the Scottish-Norwegian shipwright Colin Archer of Larvik for a ship that could ride with it. Fram, "
        "launched on 26 October 1892, was wide and shallow, sheathed in tough greenheart, and shaped so that the "
        "squeezing ice would lift it instead of crushing it. Frozen in north of Siberia in 1893, it drifted for "
        "nearly three years and reached 85 degrees 57 minutes north, while Nansen and Hjalmar Johansen left it on skis "
        "and reached 86 degrees 14 minutes. Otto Sverdrup then took it to the Canadian Arctic, and Roald Amundsen "
        "south for his race to the Pole. Since the 1930s it has stood in its own museum in Oslo.",
  strategy="The ship that drifted with the polar ice brings research, lasting culture and Great Scientists, and every "
           "Polar Institute you own works better. It needs a coastal city with a Polar Institute.",
  icon='A stout three-masted wooden schooner with a rounded hull, frozen into white pack ice. Dark brown wood, white '
       'ice and grey sky.',
  splash='The Arctic Ocean in winter, 1894: a stout three-masted wooden ship with a rounded black hull sits locked in '
         'a field of jumbled white pack ice under a green aurora; men in furs walk beside it with lanterns, a team of '
         'dogs rests by a sledge, and a lit window glows in the deckhouse. Deep blue night, aurora green, warm lamp '
         'light.')

B(key='HZ_CAPSTONE_QUEST', kind='NW', name='International Polar Commission', tech=POL, adv='ADVISOR_SCIENCE',
  capstone='QUEST', sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(POLAR_INST, 2), (HYPERBARIC, 2)])),
         ('bForceNoPrereqScaling', 1)],     # review: the stated 2 + 2 also on the player's Giant map (DECISIONS_R11 13)
  # review: trimmed to the capstone rule EXACTLY - tools/capstone_plan.py's model: 1.5 x (own iCost + the iCost
  # of prerequisite WONDERS; this capstone's prerequisites are ordinary buildings) x Industrial 5.63 / 1000
  # = 1.5 x 1740 x 5.63 / 1000 = 14.69
  #   (was 45.04)
  # integration r11 (DECISIONS_R11 23): investment = own 1740 + 2 x 870 + 2 x 870 = 5220; target 1.5 x 5220 x 5.63 /
  # 1000 = 44.1; Polar Institute +1 -> +3 research, Hyperbaric Chamber +1 -> +4 research: value 45.0
  eff=[('GlobalBuildingExtraCommerces', gbec([(POLAR_INST, (0, 3)), (HYPERBARIC, (0, 4))]))],
  gp=('UNIT_SCIENTIST', 1), props=[], flav=[('SCIENCE', 6), ('CULTURE', 2)],
  summary='capstone: every Polar Institute +3 and Hyperbaric Chamber +4 research; Great Scientist points, Tradition of the Quest for units trained here; needs 2 Polar Institutes and 2 '
          'Hyperbaric Chambers',
  pedia="On 18 September 1875 the Austro-Hungarian naval officer Karl Weyprecht, back from the expedition that found "
        "Franz Josef Land, told a congress of German scientists and physicians at Graz that the Arctic should be "
        "studied from a ring of fixed stations, all measuring weather and ice with the same instruments at the same "
        "hours. In 1879 he and the German hydrographer Georg von Neumayer founded an International Polar Commission "
        "to bring it about. Weyprecht died in 1881, but the commission carried his plan into the First International "
        "Polar Year of 1882 and 1883, when eleven nations manned twelve stations in the Arctic and two in the far "
        "south. The Polar Year of 1932, the International Geophysical Year of 1957 and the Polar Year of 2007 "
        "followed its model.",
  strategy="The body that organised the first Polar Year strengthens every Polar Institute and Hyperbaric Chamber you own and "
           "gives units trained here the Tradition of the Quest. It needs two Polar Institutes and two Hyperbaric "
           "Chambers in your empire.",
  icon='A brass compass rose with a five-pointed star at its centre over a small white polar cap, on a dark blue '
       'disc. Brass gold, white and navy.',
  splash='A meeting room in Hamburg around 1880: bearded scientists and naval officers in dark frock coats sit at a '
         'long green table covered with a large circumpolar map marked with small flags for stations, ink stands and '
         'instrument cases; a gas lamp hangs above and a tall window shows a grey harbour. Dark green, brass, cream '
         'paper.')

# ------------------------------------------------------------------ Stratospheric Ballooning (Atomic)
B(key='HZ_PRESSURE_GONDOLA_WORKS', kind='REG', name='Pressure Gondola Works', tech=STR, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('Bonus', 'BONUS_ALUMINUM_WARES')],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(0, 4)), ('SpecialistCounts', specialists([(ENG, 1)]))],
  props=[('EDUCATION', 2)], flav=[('PRODUCTION', 3), ('SCIENCE', 4)],
  summary='+3 production, +4 research, 1 Engineer slot, education 2; needs Aluminum Wares',
  pedia="A stratospheric gondola is a small airtight cabin that carries its own air into the near-vacuum above the "
        "clouds. Auguste Piccard's first gondola of 1931 was a pressurised sphere of aluminium, light and strong; the "
        "Explorer II gondola of 1935 was welded from a magnesium-aluminium alloy, and the capsules of the 1950s "
        "carried their own oxygen, chemicals to soak up the breath of the crew, and parachutes. The work "
        "was close to that of the first aircraft pressure cabins and of the spacecraft that came after: sealing "
        "hatches and windows against the pressure, keeping the crew neither frozen nor cooked by the sun, and "
        "testing every valve in vacuum chambers before a flight.",
  strategy="Workshops that build airtight cabins add production, research and an engineer. They need Aluminum Wares.",
  icon='A shiny aluminium sphere with round portholes on a workshop stand, a welder\'s spark beside it. Silver, blue '
       'shadow and orange spark.',
  splash=None)

# ------------------------------------------------------------------ Bathyscaphes (Atomic)
B(key='HZ_DEEP_SUBMERGENCE_LABORATORY', kind='REG', name='Deep Submergence Laboratory', tech=BAT,
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('bWater', 1), ('PrereqInCityBuildings', blist(['BUILDING_MARINE_BIOLOGY_LAB']))],
  eff=[('CommerceChanges', commerce(0, 7)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 6)],
  summary='+7 research, 1 Scientist slot, education 5; needs a coastal city with a Marine Biology Lab',
  pedia="A deep submergence laboratory keeps a crewed submersible and the people who dive in it: pilots, engineers "
        "and the scientists who queue for a few hours on the sea floor. Between dives the craft is stripped, its "
        "batteries charged, its syntactic foam and pressure sphere inspected, and its sampling arms and baskets "
        "refitted for the next cruise. Such teams grew up from the 1960s around research submersibles in the United "
        "States, and later in France, the Soviet Union, Japan and China. Their dives charted the volcanic ridges "
        "where new sea floor is made, found the hot springs of the deep and their animals, recovered lost objects "
        "and surveyed famous wrecks.",
  strategy="A base for crewed research submersibles adds research and a place for a scientist. It needs a coastal "
           "city with a Marine Biology Lab.",
  icon='A small white submersible with a red sail hanging from a crane on a ship\'s stern deck above dark water. '
       'White, red and dark blue.',
  splash=None)

B(key='HZ_BATHYSPHERE', kind='WW', name='Bathysphere', tech=BAT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3),
  gates=[('bWater', 1), ('PrereqInCityBuildings', blist([DSL]))],
  eff=[('CommerceChanges', commerce(0, 17, 4))] + culture_doubling(1) +       # review: 12 -> 17 research, DSL +2 -> +3
      [('GlobalBuildingExtraCommerces', gbec([(DSL, (0, 3))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 8), ('TOURISM', 4)], flav=[('SCIENCE', 7), ('CULTURE', 3)], nuke=True,
  summary='+17 research, +4 culture (doubles), every Deep Submergence Laboratory +3 research, Great Scientist points, '
          'education 8, tourism 4; needs a coastal city with a Deep Submergence Laboratory',
  pedia="The Bathysphere was a hollow steel ball, designed by the engineer Otis Barton, with thick windows of fused "
        "quartz, just large enough for two people to crouch inside. It was lowered on a steel cable from a barge off "
        "Nonsuch Island in Bermuda, with a telephone line to the surface. The naturalist William Beebe described by "
        "telephone what he saw through the windows while his assistant Gloria Hollister wrote it down on deck: "
        "glowing fish and other animals that no one had seen alive. On 15 August 1934 Beebe and Barton were lowered "
        "to 923 metres, a record that stood until 1949. Beebe's book Half Mile Down made the deep sea a place that "
        "people could imagine. The sphere itself is displayed at the New York Aquarium on Coney Island.",
  strategy="The steel ball that first took people into the deep sea brings research, lasting culture and Great "
           "Scientists, and every Deep Submergence Laboratory you own learns from it. It needs a coastal city with a "
           "Deep Submergence Laboratory.",
  icon='A round steel ball with three small round windows and a cable on top, hanging in dark blue water with '
       'glowing fish around it. Steel grey, deep blue and glowing green.',
  splash='Open sea off Bermuda in 1934: a heavy round steel ball with small windows hangs from a thick cable and a '
         'rubber hose over the side of a barge with a big winch, sailors steadying it, while two men in shirtsleeves '
         'wait to squeeze through its round hatch; the water below is a deep clear blue. Sea blue, steel grey and '
         'white.')

# ------------------------------------------------------------------ Analog Missions (Information)
B(key='HZ_ANALOG_HABITAT', kind='REG', name='Analog Habitat', tech=ANA, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_ICE', 'TERRAIN_PERMAFROST',
                                       'TERRAIN_TUNDRA']))],
  eff=[('CommerceChanges', commerce(0, 9, 1)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[('EDUCATION', 5)], flav=[('SCIENCE', 6), ('GROWTH', 1)],
  summary='+9 research, +1 culture, 1 Scientist slot, education 5; needs desert, dunes, ice, permafrost or tundra '
          'near the city',
  pedia="An analog habitat is a small sealed station set in a place that looks or feels like another world: a red "
        "desert, a lava field, the polar ice or a cold plateau. Crews of four to eight live inside for weeks or "
        "months on a strict schedule, with delayed messages to the outside, rationed water and food, and every "
        "trip outdoors made in a mock spacesuit. Researchers watch how they sleep, work, quarrel and cope, and "
        "engineers test rovers, greenhouses and recycling systems under real field conditions. One of the first built for "
        "Mars, the Flashline Mars Arctic Research Station, was completed in the summer of 2000 on the rim of a crater on "
        "Devon Island in the Canadian Arctic; a second station followed in the Utah desert, and many crews have "
        "rotated through both since.",
  strategy="A rehearsal station for life on other worlds adds research and a place for a scientist. It needs desert, "
           "dunes, ice, permafrost or tundra near the city.",
  icon='A small white round two-storey habitat with a dome top standing on red rocky desert, a rover beside it. '
       'Rust red, white and pale sky blue.',
  splash=None)

# ------------------------------------------------------------------ was Crewed Outer-Planet Expeditions (dropped) - space
# on Analog Missions + TechTypes Deep Space Colonies (waiting buildings, priced and capped as Transhuman)
B(key='HZ_CALLISTO_BASE_CAMP', kind='REG', name='Callisto Base Camp', tech=ANA, and_techs=[DSC], adv='ADVISOR_SCIENCE',
  cats=JOVIAN,
  sizes=(1, 1, 1, 1), space='R9 Transhuman ordinary: commerce 35 of 60, production 10 of 15, health 2 of 5, 1 of 2 slots',
  gates=[('TechTypes', [('PrereqTech', DSC)]), ('PrereqOrTerrain', terrains(['TERRAIN_CALLISTO']))],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(5, 30)), ('iHealth', 2),
       ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[], flav=[('SCIENCE', 6), ('PRODUCTION', 3)],
  summary='Jovian space, Callisto only: +10 production, +30 research, +5 gold, +2 health, 1 Scientist slot',
  pedia="NASA's Human Outer Planets Exploration study of 2003 placed the first crewed base among the giant planets "
        "on Callisto, because the outermost of Jupiter's large moons lies beyond the planet's main radiation belt; "
        "the dose at its surface is a small fraction of Europa's. A base camp there would be a cluster of landers and "
        "modules banked with ice for shielding, with a plant that makes rocket propellant and water from the ice of "
        "the surface. Its crews would rest, repair and refuel between excursions, and send robots where people "
        "cannot go.",
  strategy="The first crewed outpost among the giant planets adds production, research, gold and health to a city on "
           "Callisto, with a place for a scientist.",
  icon='A cluster of white cylindrical modules half-buried in grey ice on a dark cratered plain, Jupiter huge in the '
       'black sky. Grey, white and banded orange.',
  splash=None)

B(key='HZ_TELEPRESENCE_STATION', kind='REG', name='Telepresence Station', tech=ANA, and_techs=[DSC],
  adv='ADVISOR_SCIENCE', cats=JOVIAN, sizes=(1, 1, 1, 1), space='R9 Transhuman ordinary: commerce 35 of 60, one percent modifier of 3, 1 of 2 slots',
  gates=[('TechTypes', [('PrereqTech', DSC)])],
  eff=[('CommerceChanges', commerce(0, 30, 5)), ('CommerceModifiers', commerce(0, 3)),
       ('SpecialistCounts', specialists([(SCI, 1)]))],
  props=[], flav=[('SCIENCE', 6), ('CULTURE', 1)],
  summary='Jovian space: +30 research, +5 culture, +3 percent research, 1 Scientist slot',
  pedia="Radio from Earth takes more than half an hour to reach Jupiter, too long to steer a robot by hand. A crew "
        "sheltered on a nearby moon can do it almost in real time, and NASA's outer-planet study of 2003 saw a base "
        "on Callisto as the place from which to explore Europa by remote control, without landing on that "
        "radiation-soaked moon. A telepresence station is the control room for such work, with links to relay "
        "satellites, and operators who feel their way across worlds they will never stand on, driving rovers over "
        "ice and lowering probes into cracks.",
  strategy="Operators who steer robots on dangerous neighbouring moons add research, culture and a small research "
           "bonus to a city among the giant planets.",
  icon='An operator in a headset before curved screens showing a robot on a cracked icy surface, a ringed planet '
       'outside the window. Dark blue, ice white and screen cyan.',
  splash=None)

# ---------------------------------------------------------------- units
UNITS = [
    dict(t='UNIT_HZ_STRATOSPHERIC_BALLOON', name='Stratospheric Balloon', src='UNIT_RECON_PLANE', tech=STR,
         art_src='ART_DEF_UNIT_BALLOON',
         edits=[('setx', 'UnitUpgrades', '<UnitUpgrades><UnitType>UNIT_DRONE</UnitType></UnitUpgrades>'),
                ('drop', 'PrereqAndBuildings'), ('drop', 'BonusType'), ('drop', 'TrainCondition'),
                ('set', 'iAirRange', 10), ('set', 'iEvasionProbability', 20),
                # install r11d (decision 31): was SENTRY + SENTRY2; the engine never gives aircraft free SENTRY
                ('drop', 'FreePromotions')],
         pedia="Small balloons carrying instruments had sounded the upper air since the 1890s, and in the 1930s "
               "people rode up after them in sealed gondolas. After the Second World War thin plastic film made "
               "balloons that could lift heavy loads above twenty kilometres and stay there for days, drifting with "
               "the high winds. Scientists flew cosmic-ray detectors, telescopes and cameras on them. Armed forces saw "
               "another use: in Project Genetrix, between January and February 1956, the United States launched 512 "
               "camera balloons from Norway, Scotland, West Germany and Turkey to drift across the Soviet bloc under "
               "cover of weather research. Many were shot down, only 54 were recovered and the protests were loud, "
               "but the photographs that came back covered vast areas closed to outsiders. Spy planes soon took over "
               "the work, but the Soviets later used film recovered from the balloons in their first pictures of the "
               "far side of the Moon.",
         help="A high-altitude reconnaissance balloon: an air unit with a long range that only scouts and "
              "never fights, launched without an airbase. It upgrades to the Recon Drone.",
         brief='A tall, thin, silvery plastic balloon high in a dark blue sky with a small box of instruments and a '
               'camera hanging far below on a long line. Silver, deep blue and white.'),
    dict(t='UNIT_HZ_RESEARCH_SUBMERSIBLE', name='Research Submersible', src='UNIT_HZ_SURVEY_SHIP', tech=BAT,
         art_src='ART_DEF_UNIT_SUBMARINE', fscale=0.4,
         edits=[('set', 'Combat', 'UNITCOMBAT_SUBMARINE'),
                ('after', 'DefaultUnitAI', '<Invisible>INVISIBLE_SUBMARINE</Invisible>'
                                           '<SeeInvisible>INVISIBLE_SUBMARINE</SeeInvisible>'),
                ('drop', 'UnitUpgrades'), ('drop', 'ObsoleteTech'), ('set', 'BonusType', 'BONUS_STEEL_WARES'),
                ('drop', 'PrereqBonuses'), ('set', 'iMoves', 4), ('set', 'iCombat', 18),
                ('set', 'iWithdrawalProb', 60)],
         pedia="A research submersible is a small crewed craft built to carry scientists to the sea floor and back, "
               "not to fight. Its crew of two or three sits in a thick sphere of steel or titanium with small "
               "windows; around it blocks of buoyant foam, batteries, thrusters, lamps, cameras and mechanical arms "
               "fill a streamlined hull. A mother ship carries it to the dive site and lifts it out again. Alvin, "
               "commissioned in the United States in 1964, became the best known: it found a lost hydrogen "
               "bomb on the sea floor off Spain in 1966, found the hot springs of the Galapagos Rift in 1977 and visited the wreck of "
               "the Titanic in 1986. France, the Soviet Union, Japan and China built their own, able to reach depths "
               "of six or seven kilometres.",
         help="A sea explorer that travels submerged and unseen (it is invisible like a submarine and sees "
              "submarines), withdraws from most fights and needs Steel Wares. It has no upgrade.",
         brief='A small white submersible with a round viewport, lamps and a mechanical arm gliding over a dark sea '
               'floor in its own beams of light. White, black and pale yellow light.'),
]

# ---------------------------------------------------------------- re-home proposals: none (notes section 2)
REHOME = []

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_SCIENTIST', 'Paul Bert', 'French physiologist, 1833-1886; La Pression barometrique (1878), oxygen toxicity'),
    ('UNIT_DOCTOR', 'Angelo Mosso', 'Italian physiologist, 1846-1910; high-altitude laboratory at the Capanna Regina Margherita'),
    ('UNIT_DOCTOR', 'John Scott Haldane', 'Scottish physiologist, 1860-1936; staged decompression tables (1908), Pikes Peak (1911)'),
    ('UNIT_SCIENTIST', 'Karl Weyprecht', 'Austro-Hungarian naval officer and explorer, 1838-1881; proposed the International Polar Year'),
    ('UNIT_SCIENTIST', 'Georg von Neumayer', 'German geophysicist, 1826-1909; president of the International Polar Commission'),
    ('UNIT_GREAT_ENGINEER', 'Colin Archer', 'Norwegian naval architect, 1832-1921; designed and built the polar ship Fram'),
    ('UNIT_SCIENTIST', 'Fridtjof Nansen', 'Norwegian scientist and explorer, 1861-1930; the drift of the Fram (1893-1896)'),
    ('UNIT_SCIENTIST', 'Auguste Piccard', 'Swiss physicist, 1884-1962; first stratospheric balloon flight (1931), bathyscaphe'),
    ('UNIT_GREAT_ENGINEER', 'Otis Barton', 'American engineer, 1899-1992; designed the Bathysphere'),
    ('UNIT_SCIENTIST', 'William Beebe', 'American naturalist, 1877-1962; Bathysphere dives off Bermuda (1930-1934)'),
    ('UNIT_GREAT_ENGINEER', 'Jean Piccard', 'Swiss-American chemist and balloonist, 1884-1963; plastic stratospheric balloons'),
]

HINTS = [
    "The International Polar Commission, the capstone of the Quest, needs two Polar Institutes and two Hyperbaric "
    "Chambers in your empire, and it makes every one of them earn more research.",
    "The Capanna Regina Margherita and every Altitude Research Station need a city beside a mountain peak; the "
    "Deep Submergence Laboratory and the Bathysphere need a coastal city.",
]


# ====================================================================================== EMIT: buildings
def esc(s):
    assert not re.search(r'[<>&%]', s), s
    s.encode('ascii')
    return s


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child_, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child_, x, child_))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('capstone') and TRADITION_ON:        # schema order: immediately before MapCategoryTypes
        L.append(('FreePromoTypes', [('FreePromoType', [('PromotionType', 'PROMOTION_HZ_TRADITION_' + e['capstone'])])]))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    if is_space(e) and e['kind'] == 'NW':
        s = (s[0], 0, 0, s[3])
    L += [('iCost', cost(e)), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]),
          ('iHurryCostModifier', 10000 if is_space(e) else 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 20 if (is_space(e) and e['kind'] == 'WW') else {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


# ====================================================================================== EMIT: units (deep copy + edit list)
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load_live(rels, kind):
    out = {}
    for rel in rels:
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if t and t[0].text and t[0].text.strip() not in out:
                    out[t[0].text.strip()] = e
    return out


UNIT_SRCS = [os.path.join('Assets', 'XML', 'Units', 'U_Air_CIV4UnitInfos.xml'),
             os.path.join('Assets', 'Modules', 'Horizons', 'Horizons_MC_CIV4UnitInfos.xml')]
ART_SRCS = [os.path.join('Assets', 'XML', 'Art', 'CIV4ArtDefines_Unit.xml')]


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def X(s):
    return etree.fromstring(s.strip())


def apply_edit(u, op):
    """one edit of a unit's edit list:
         ('set', tag, value)            the tag must exist in the clone
         ('setx', tag, xml)             replace the element by the given XML (the tag must exist)
         ('drop', tag)                  remove the element (must exist)
         ('after', ref_tag, xml)        insert new element(s) right after <ref_tag> (schema order of the live donor)"""
    kind, tag = op[0], op[1]
    old = child(u, tag)
    if kind == 'after':
        if old is None:
            raise KeyError('<%s> not in clone' % tag)
        idx = list(u).index(old)
        for j, new in enumerate(X('<w>%s</w>' % op[2])):
            u.insert(idx + 1 + j, new)
        return
    if old is None:
        raise KeyError('<%s> not in clone' % tag)
    if kind == 'set':
        old.text = str(op[2])
    elif kind == 'setx':
        u.replace(old, X(op[2]))
    elif kind == 'drop':
        u.remove(old)
    else:
        raise ValueError(kind)


def build_unit(r, live):
    u = strip_ns(copy.deepcopy(live[r['src']]))
    t = r['t']
    apply_edit(u, ('set', 'Type', t))
    apply_edit(u, ('set', 'Description', 'TXT_KEY_%s' % t))
    apply_edit(u, ('set', 'Civilopedia', 'TXT_KEY_%s_PEDIA' % t))
    if child(u, 'Help') is None:
        apply_edit(u, ('after', 'Civilopedia', '<Help>TXT_KEY_%s_HELP</Help>' % t))
    else:
        apply_edit(u, ('set', 'Help', 'TXT_KEY_%s_HELP' % t))
    apply_edit(u, ('set', 'PrereqTech', r['tech']))
    apply_edit(u, ('set', 'iCost', unit_cost(r['tech'], r.get('cost'))))
    for op in r['edits']:
        apply_edit(u, op)
    arts = [e for e in u.iter() if ln(e) == 'EarlyArtDefineTag']
    if len(arts) != 1:
        raise KeyError('expected one EarlyArtDefineTag in %s' % r['src'])
    arts[0].text = 'ART_DEF_' + t
    return u


def ser(el, depth, out):
    ind = '\t' * depth
    kids_ = [c for c in el if ln(c)]
    if not kids_:
        out.append('%s<%s>%s</%s>' % (ind, ln(el), (el.text or '').strip(), ln(el)))
        return
    out.append('%s<%s>' % (ind, ln(el)))
    for c in kids_:
        ser(c, depth + 1, out)
    out.append('%s</%s>' % (ind, ln(el)))


# ====================================================================================== WRITE
def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for t in ORDER:
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, tech_name(t)), (base + '_PEDIA', pedia), (base + '_QUOTE', quote),
                (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    for r in UNITS:
        t = 'TXT_KEY_' + r['t']
        out += [(t, r['name']), (t + '_PEDIA', r['pedia']), (t + '_HELP', r['help'])]
    return out


def main():
    # review: once the plan is final only the plan's rows count (a dropped draft row has no texts)
    final = os.path.isfile(os.path.join(R11, 'TECH_PLAN_R11.final'))
    want = set(PLAN_RQ) if final else (set(DRAFT_RQ) | set(PLAN_RQ))
    missing = sorted(want - set(TECHS)) + sorted(set(TECHS) - want)
    if missing:
        sys.exit('techs not matching the draft / plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RQ (round 11 "Grandeur", thread "the Quest"): the exploration of extremes - '
           '%d ordinary buildings, %d World Wonders, %d National Wonder; generated by staging/RQ/_work/gen_rq.py -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(RQ, 'Modules', 'Horizons', 'Horizons_RQ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    live_u = load_live(UNIT_SRCS, 'UnitInfo')
    live_a = load_live(ART_SRCS, 'UnitArtInfo')
    out = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch RQ (round 11, thread "the Quest"): two units, clones of live units with an '
           'explicit list of edits; generated by staging/RQ/_work/gen_rq.py -->',
           '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for r in UNITS:
        out.append('\t\t<!-- %s: clone of %s -->' % (r['name'], r['src']))
        ser(build_unit(r, live_u), 2, out)
    out += ['\t</UnitInfos>', '</Civ4UnitInfos>', '']
    write(os.path.join(RQ, 'Modules', 'Horizons', 'Horizons_RQ_CIV4UnitInfos.xml'), '\n'.join(out))

    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<!-- Horizons module, batch RQ: unit art defines. Model, animation and shadow are live donors\'; only Type, '
           'Button and (where noted) fScale are new -->',
           '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
           '\t<UnitArtInfos>']
    for r in UNITS:
        a = strip_ns(copy.deepcopy(live_a[r['art_src']]))
        apply_edit(a, ('set', 'Type', 'ART_DEF_' + r['t']))
        apply_edit(a, ('set', 'Button', 'Art/Interface/Buttons/Horizons/%s.dds' % r['t'][len('UNIT_'):].lower()))
        if r.get('fscale'):
            apply_edit(a, ('set', 'fScale', r['fscale']))
        out.append('\t\t<!-- %s: clone of %s (model %s) -->' % (r['name'], r['art_src'], (child(a, 'NIF').text or '').strip()))
        ser(a, 2, out)
    out += ['\t</UnitArtInfos>', '</Civ4ArtDefines>', '']
    write(os.path.join(RQ, 'Modules', 'Horizons', 'Horizons_RQ_CIV4ArtDefines_Unit.xml'), '\n'.join(out))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(RQ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_RQ_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in ORDER:
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(RQ, 'techs_RQ.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in ORDER:
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', tech_name(t) + ' (technology)',
                              esc(TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.'))))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], esc(e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.'))))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], esc(e['splash'] + ' %s splash; no readable text.' % label))))
    for r in UNITS:
        art.append('\t'.join((r['t'][len('UNIT_'):].lower(), 'icon', r['name'], esc(r['brief'] + ' Unit button, readable at 64 pixels; no text.'))))
    write(os.path.join(RQ, 'art_RQ.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(RQ, 'rehome_RQ.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(RQ, 'gp_names_RQ.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(RQ, 'hints_RQ.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d units, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(UNITS), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-36s %-40s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e), e['summary']))
    for r in UNITS:
        print('  UNIT %-34s %-40s %6d' % (r['t'], r['tech'], unit_cost(r['tech'], r.get('cost'))))
    if USE_TRADITION and not TRADITION_ON:
        print('TRADITION PENDING: %s is not staged yet (batch NA) - the capstone block is left out; re-run after NA' % TRADITION)
    for t in ORDER:
        if t in PROVISIONAL:
            print('PROVISIONAL: %s (cost_col %d = median of the live %s technologies)' % (t, cost_col(t), tech_era(t)))


if __name__ == '__main__':
    main()
