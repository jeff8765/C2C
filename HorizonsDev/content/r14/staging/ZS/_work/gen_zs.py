# -*- coding: ascii -*-
"""Generator for Horizons batch ZS (round 14 "Cavalcade", Part III World Wonders, plan rows W4 = Atomic era).

    python gen_zs.py

ONE table (ITEMS, T, A, PLACE below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_ZS_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_ZS_CIV4GameText.xml
  art_ZS.tsv                      (icon + splash per wonder)
  _work\\table_zs.md               (the table of what was made, for notes_ZS.md)
Edit here and re-run; never hand-edit the generated files. notes_ZS.md is written by hand.

Shape: the round-11 wonder batches HZ\\staging\\PA (Earth) and PH (space), _work\\gen_pa.py / gen_ph.py.
Price: content\\r14\\tools\\cost_r14.py (house rule at the technology's cost_col, x6 for a World Wonder).
Strength: tools\\wonder_rebalance.py value() against the era's core median (content\\balance\\era_targets.tsv); the
run prints the ratio; AUTHOR_BRIEF_R14 caps a World Wonder at about 1.6 x the median.
"""
import io
import os
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402  (read-only: prices, tech facts, era targets)
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order; on cost_r14's path)

BATCH = 'ZS'
EARTH = ['MAPCATEGORY_EARTH']
POLAR = ['TERRAIN_TUNDRA', 'TERRAIN_PERMAFROST', 'TERRAIN_ICE']

# ------------------------------------------------------------------ THE TABLE
# key (Type without BUILDING_), name, tech (LIVE), adv, flav,
# effects: commerce (gold, research, culture, espionage)  yields (food, production, commerce)  ymod / cmod: percent
#          ints: plain integer tags (schema order is restored by the writer)  specs: specialist slots
#          gp: (unit, points)  props: PropertySource per turn  ucxp: UnitCombatFreeExperiences
#          river / water: gates  terrain: PrereqOrTerrain list  power: bPower  cats: MapCategoryTypes (default Earth)
#          effect: the one-line effect for the notes
ITEMS = [
    dict(key='HZ_SYDNEY_HARBOUR_BRIDGE', name='Sydney Harbour Bridge',
         tech='TECH_ADVANCED_METALLURGY', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_PRODUCTION', 3)], water=True,
         commerce=(10, 0, 6, 0), ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 25), ('iHappiness', 2)],
         gp=('UNIT_GREAT_ENGINEER', 2),
         effect='the Coathanger joins a harbour city: +1 trade route, +25 percent trade yield, toll gold 10, '
                'culture 6, +2 happy, Great Engineer 2; coast'),
    dict(key='HZ_CHICAGO_PILE_1', name='Chicago Pile-1',
         tech='TECH_FISSION', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 9)],
         commerce=(0, 18, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 10)],
         effect='first controlled chain reaction: research 18 +10 percent, 2 Scientists, Great Scientist 3, education'),
    dict(key='HZ_ENIAC', name='ENIAC',
         tech='TECH_EARLY_COMPUTING', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_MILITARY', 2)],
         commerce=(0, 12, 0, 0), cmod=(0, 15, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 10)], ucxp=[('UNITCOMBAT_SIEGE', 4)],
         effect='first electronic computer: research 12 +15 percent, 2 Scientists, Great Scientist 3, education; '
                'siege units built here +4 experience (firing tables)'),
    dict(key='HZ_KARIBA_DAM', name='Kariba Dam',
         tech='TECH_HZ_SOIL_MECHANICS', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_PRODUCTION', 9)], river=True, power=True,
         yields=(0, 14, 0), ymod=(0, 15, 0), specs=[('SPECIALIST_ENGINEER', 2)],
         gp=('UNIT_GREAT_ENGINEER', 2), props=[('PROPERTY_AIR_POLLUTION', -10)],
         effect='arch dam on the Zambezi: the city has power, production 14 +15 percent, 2 Engineers, cleaner air, '
                'Great Engineer 2; river'),
    dict(key='HZ_NUREMBERG_TRIALS', name='Nuremberg Trials',
         tech='TECH_HZ_HUMAN_RIGHTS', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_MILITARY', 2)],
         commerce=(0, 0, 10, 0),
         ints=[('iWarWearinessModifier', -50), ('iEnemyWarWearinessModifier', 25), ('iHappiness', 2)],
         specs=[('SPECIALIST_LAWYER', 2)], gp=('UNIT_GREAT_STATESMAN', 3), props=[('PROPERTY_CRIME', -15)],
         effect='the first international tribunal: -50 percent war weariness here, +25 percent war weariness for '
                'enemies, +2 happy, culture 10, 2 Lawyers, less crime, Great Statesman 3'),
    dict(key='HZ_MARACANA_STADIUM', name='Maracana Stadium',
         tech='TECH_MODERN_SPORTS', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 7), ('FLAVOR_GOLD', 4)],
         commerce=(10, 0, 15, 0), ints=[('iHappiness', 3)], specs=[('SPECIALIST_HZ_ATHLETE', 2)],
         props=[('PROPERTY_TOURISM', 15)],
         effect='the World Cup stadium of 1950: +3 happy, culture 15, gold 10, 2 Athletes, tourism'),
    dict(key='HZ_PARKES_RADIO_TELESCOPE', name='Parkes Radio Telescope',
         tech='TECH_RADIO_ASTRONOMY', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_PRODUCTION', 2)],
         commerce=(0, 15, 0, 0), cmod=(0, 10, 0, 0), ints=[('iSpaceProductionModifier', 15), ('iHappiness', 1)],
         specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3),
         effect='the Dish: research 15 +10 percent, 2 Scientists, Great Scientist 3, +15 percent space production, '
                '+1 happy (the moonwalk broadcast)'),
    dict(key='HZ_VOSTOK_1', name='Vostok 1',
         tech='TECH_ASTRONAUTICS', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 6), ('FLAVOR_CULTURE', 5)],
         commerce=(0, 0, 20, 0), ints=[('iSpaceProductionModifier', 25), ('iHappiness', 2),
                                       ('iGreatPeopleRateModifier', 25)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_TOURISM', 10)],
         effect='first human in orbit: culture 20, +2 happy, +25 percent Great People, Great Scientist 3, +25 percent '
                'space production, tourism'),
    dict(key='HZ_HIROSHIMA_PEACE_MEMORIAL', name='Hiroshima Peace Memorial',
         tech='TECH_HZ_WORLD_HERITAGE', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_MILITARY', 1)],
         commerce=(0, 0, 25, 0), ints=[('iGlobalWarWearinessModifier', -10), ('iHappiness', 3)],
         gp=('UNIT_ARTIST', 3), props=[('PROPERTY_TOURISM', 20)],
         effect='the Genbaku Dome and the Peace Park: culture 25, +3 happy, -10 percent war weariness in every '
                'city, Great Artist 3, tourism'),
    dict(key='HZ_ANTARCTIC_TREATY', name='Antarctic Treaty',
         tech='TECH_HZ_UPPER_AIR_SOUNDINGS', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 2)], terrain=POLAR,
         commerce=(0, 30, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 3)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 15)],
         effect='a continent kept for science: research 30 +10 percent, 3 Scientists, Great Scientist 3, education; '
                'tundra, permafrost or ice in the vicinity'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy)
T = {}
T['HZ_SYDNEY_HARBOUR_BRIDGE'] = (
    "Sydney Harbour divided the centre of the city from its North Shore. John "
    "Bradfield, chief engineer of the bridge for the government of New South Wales, pressed for a crossing for "
    "years; in March 1924 the contract for a single steel arch went to the British firm Dorman Long of "
    "Middlesbrough. The two halves of the arch, built out from each "
    "shore, met on 19 August 1930. The arch spans 504 metres, its top stands 134 metres above the water, and about "
    "six million rivets hold its 52,800 tonnes of steel together. Sixteen workers died building it. At the opening "
    "on 19 March 1932 Francis de Groot of the New Guard rode up and slashed the ribbon before the Premier, Jack "
    "Lang, could cut it. Sydneysiders call it the Coathanger; it carries road, rail, cyclists and walkers, and until "
    "2012 it was the widest long-span bridge in the world.",
    "A bridge that joins a harbour city: an extra and richer trade route, toll gold, culture, happiness and Great "
    "Engineer points. The city must be on the coast.")
T['HZ_CHICAGO_PILE_1'] = (
    "Under the west stands of Stagg Field, the disused football ground of the University of Chicago, a team of "
    "about thirty led by Enrico Fermi stacked 45,000 blocks of very pure graphite around lumps of uranium metal and "
    "uranium oxide, with rods of cadmium to hold it in check. It had no shielding and no cooling. In the afternoon "
    "of 2 December 1942, before 49 witnesses, the last control rod was drawn out step by step; at 15:25 Fermi "
    "announced that the pile had gone critical: for the first time a nuclear chain reaction sustained itself under "
    "human control. It ran for four and a half minutes at about half a watt. Arthur Compton telephoned James B. "
    "Conant in code, The Italian navigator has landed in the New World. In 1943 the pile was moved to "
    "the Argonne Forest and rebuilt as Chicago Pile-2. The site at Stagg Field is now a National Historic Landmark.",
    "The first controlled chain reaction: much research, a research bonus, Scientist slots, Great Scientist points "
    "and education.")
T['HZ_ENIAC'] = (
    "In 1942 the physicist John Mauchly proposed a fully electronic calculating machine to compute artillery firing "
    "tables for the United States Army, whose Ballistic Research Laboratory needed them faster than people with desk "
    "calculators could make them. With J. Presper Eckert he built it in secret from 1943 at the Moore School of Electrical Engineering "
    "of the University of Pennsylvania, under the code name Project PX. ENIAC, the Electronic Numerical Integrator "
    "and Computer, was the first programmable, electronic, general-purpose digital computer. It was about 30 metres "
    "long, weighed some 27 tonnes, drew 150 kilowatts and by the end held about 18,000 vacuum tubes. Its first "
    "programmers were six women, Kay McNulty, Betty Jennings, Betty Snyder, Marlyn Wescoff, Fran Bilas and Ruth "
    "Lichterman, who worked out how to set it to its tasks. Dedicated on 15 February 1946 and hailed by the press as "
    "a Giant Brain, it was moved to Aberdeen Proving Ground and worked until October 1955.",
    "The first electronic computer: research, a research bonus, Scientist slots, Great Scientist points and "
    "education, and siege weapons built here start with experience.")
T['HZ_KARIBA_DAM'] = (
    "On the border of what are now Zambia and Zimbabwe the Zambezi runs through the narrow Kariba Gorge. There the "
    "Federation of Rhodesia and Nyasaland built a double-curvature concrete arch dam from 1955 to 1959, 128 metres "
    "high and 579 metres long; 86 workers lost their lives. Queen Elizabeth the Queen Mother opened it on 17 May "
    "1960. Behind it rose Lake Kariba, about 280 kilometres long and holding some 185 cubic kilometres of water. "
    "Its two power stations, one on each bank, supply both countries and the copper mines of the Zambian "
    "Copperbelt. The lake drowned the homes of about 57,000 Tonga people, who had to move away from the river, and "
    "between 1958 and 1961 Operation Noah carried some 6,000 large animals to safety from the rising water.",
    "Power from a great river: the city has power, with production, a production bonus, Engineer slots, cleaner "
    "air and Great Engineer points. The city must stand on a river.")
T['HZ_NUREMBERG_TRIALS'] = (
    "In 1945 France, the Soviet Union, the United Kingdom and the United States agreed on a charter for an "
    "International Military Tribunal and held its trial in the Palace of Justice in Nuremberg, which still stood "
    "amid the ruins and had a prison attached. From 20 November 1945 to 1 October 1946 the tribunal tried 22 of the "
    "leading surviving figures of Nazi Germany, and six of its organisations, for crimes against peace, war crimes "
    "and crimes against humanity; twelve defendants were sentenced to death. The trial was the first to use "
    "simultaneous interpretation, and the evidence it gathered laid the Holocaust before the world. Critics objected "
    "that it made aggressive war a crime after the fact, yet its principle, that individuals answer for "
    "breaking international law, was drafted by the International Law Commission in 1950 and is counted the true "
    "beginning of international criminal law.",
    "Justice after war: less war weariness here and more for those who make war on you, happiness, less crime, "
    "culture, Lawyer slots and Great Statesman points.")
T['HZ_MARACANA_STADIUM'] = (
    "Brazil won the right to hold the 1950 World Cup and built a new stadium for it in the Maracana district of Rio "
    "de Janeiro. The first stone was laid on 2 August 1948; the first World Cup match was played there on 24 June "
    "1950 while it was still unfinished, and it overtook Hampden Park as the largest stadium in the world. On 16 "
    "July 1950 Brazil needed only a draw against Uruguay to become champions; Uruguay won 2-1 before an official "
    "crowd of 199,854, and the defeat is remembered as the Maracanazo. Named in 1966 after the "
    "journalist Mario Filho, who had campaigned for it, the stadium held the World Cup final again in 2014 and the "
    "opening and closing ceremonies of the 2016 Olympic Games. Rebuilt with seats, it now holds about 73,000 people.",
    "The great stadium of a football nation: much happiness, culture, gold from visitors, Athlete slots and "
    "tourism.")
T['HZ_PARKES_RADIO_TELESCOPE'] = (
    "Twenty kilometres north of the town of Parkes in New South Wales stands a movable dish 64 metres across, "
    "completed in 1961. It was the idea of Edward Bowen, called Taffy, chief of the Radiophysics Laboratory of the "
    "Commonwealth Scientific and Industrial Research Organisation, who had worked on radar during the war and "
    "persuaded the Carnegie Corporation and the Rockefeller Foundation to pay half its cost. In 1962 Parkes watched "
    "the Moon pass in front of the radio source 3C 273, which fixed its position and let astronomers find the first "
    "quasar. It was one of the antennas that received the live television of the Apollo 11 Moon landing. More than "
    "half of all known pulsars were found with it, and the first fast radio burst was noticed in its records. NASA "
    "copied its design for the great dishes of the Deep Space Network. Its name today is Murriyang, the home in the "
    "stars of the creator spirit Biyaami.",
    "A great radio dish: research, a research bonus, Scientist slots, Great Scientist points, faster space "
    "production and a little happiness from the broadcast of the Moon landing.")
T['HZ_VOSTOK_1'] = (
    "On 12 April 1961 a rocket lifted off from the Baikonur Cosmodrome carrying Yuri Gagarin in the Vostok 1 "
    "capsule. As it rose he called out Poyekhali, Let's go. He made one orbit of the Earth, reaching a height of "
    "327 kilometres, and the flight lasted less than two hours from launch to landing. At about 7 kilometres above the "
    "ground Gagarin ejected from the capsule and came down by his own parachute south-west of Engels, in the Saratov "
    "region, while the capsule landed separately. The flight was prepared in secret under the Chief Designer Sergei "
    "Korolev, at a time when half of all Soviet space launches had failed. Gagarin was the first human to reach "
    "orbit, his cry became a byword for the start of the space age, and 12 April is kept in Russia as Cosmonautics "
    "Day.",
    "The first human in orbit: culture, happiness, more Great People, Great Scientist points, visitors and faster "
    "space production.")
T['HZ_HIROSHIMA_PEACE_MEMORIAL'] = (
    "At 8:15 in the morning of 6 August 1945 the first atomic bomb used in war exploded over Hiroshima. Some 600 "
    "metres up and 150 metres to one side stood the Industrial Promotion Hall, a domed exhibition building by the "
    "Czech architect Jan Letzel, completed in 1915. Everyone inside was killed, but its walls and the frame of its "
    "dome stayed standing, and they have been kept as a ruin ever since, in memory of the people killed by the "
    "bomb, perhaps as many as 140,000. Around it, on ground the explosion had cleared, the city built the Peace "
    "Memorial Park to the design of Kenzo Tange: a cenotaph that frames the ruin, a museum, and a Peace Flame lit in "
    "1964 that is to burn until the last nuclear bomb is gone. Children send paper cranes to the memorial of Sadako "
    "Sasaki. The Genbaku Dome became a World Heritage Site in 1996.",
    "A memorial that pleads for peace: much culture, happiness, less war weariness in every city, many visitors "
    "and Great Artist points.")
T['HZ_ANTARCTIC_TREATY'] = (
    "During the International Geophysical Year of 1957 and 1958 twelve nations ran more than fifty research "
    "stations in Antarctica. To keep the Cold War from spreading there, the United States invited "
    "the twelve to a conference, and after long talks in Washington the Antarctic Treaty was signed on 1 December "
    "1959; it came into force on 23 June 1961. It keeps all land and ice shelves south of 60 degrees south for "
    "peaceful purposes: it forbids military operations, nuclear tests and new territorial claims, guarantees "
    "freedom of scientific research, and is enforced by inspections on the spot. "
    "It was the first arms control agreement of the Cold War, and in 2024 it had 58 parties.",
    "A continent kept for science: much research, a research bonus, Scientist slots, Great Scientist points and "
    "education. The city must have tundra, permafrost or ice nearby.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_SYDNEY_HARBOUR_BRIDGE'] = (
    "A single huge steel through-arch, a coathanger shape, with granite pylons at each end over blue water.",
    "A great grey steel arch bridge spanning a sunny harbour, the road and railway deck hung beneath the arch, "
    "four granite pylons at the ends; ferries and sailing boats below; a city of 1930s buildings on one shore and "
    "wooded headlands on the other.",
    "Steel grey, harbour blue and sandstone; bold, cheerful.")
A['HZ_CHICAGO_PILE_1'] = (
    "A squat flattened sphere of stacked black graphite bricks inside a wooden frame.",
    "A dim squash court under stadium stands: a great flattened ball of black graphite bricks in a timber frame, a "
    "few scientists in suits and lab coats on a balcony watching a pen recorder, one man by a long rod at the side; "
    "a single bare lamp.",
    "Graphite black, timber brown and lamp yellow; tense, hushed.")
A['HZ_ENIAC'] = (
    "A long wall of grey cabinets covered in dials, switches and patch cables, glowing tubes behind.",
    "A long room lined with tall grey cabinets on three sides, panels of dials, switches and plugged cables, rows "
    "of glowing vacuum tubes; two women programmers move a cable and set switches while a man reads a punched-card "
    "printout.",
    "Steel grey, warm tube orange and black cables; methodical.")
A['HZ_KARIBA_DAM'] = (
    "A tall curved concrete arch wall in a rocky gorge, white water pouring from its sluices.",
    "A curved concrete arch dam closing a steep rocky gorge, white plumes jetting from open floodgates; a vast lake "
    "with drowned treetops behind it; transmission lines on the bank; an elephant swimming in the distance.",
    "Concrete white, gorge brown and lake blue; mighty.")
A['HZ_NUREMBERG_TRIALS'] = (
    "A wood-panelled courtroom bench under tall draped curtains, with headphones on the desk.",
    "A wood-panelled courtroom: judges in robes on a raised bench before plain draped curtains (no flags), rows of "
    "anonymous figures in the dock "
    "behind guards in white helmets, interpreters in a glass booth, everyone wearing headphones; bright film lights.",
    "Dark oak, white light and muted flag colours; solemn.")
A['HZ_MARACANA_STADIUM'] = (
    "A huge oval bowl stadium seen from above, packed stands around a green pitch.",
    "A colossal oval football stadium overflowing with a crowd in yellow and green, a green pitch with tiny players, "
    "a mountain with a statue on its summit far behind the open rim; confetti in the air.",
    "Pitch green, crowd yellow and tropical blue; joyous, vast.")
A['HZ_PARKES_RADIO_TELESCOPE'] = (
    "A large white radio dish on a tall concrete tower, tilted to the sky, a small tripod receiver on top.",
    "A great white radio dish on a squat concrete tower in a flat grassy plain, tilted toward a starry evening sky "
    "with the Moon low; a few sheep and a farm fence in the foreground; the control room windows lit.",
    "Dish white, dusk violet and dry grass gold; calm, attentive.")
A['HZ_VOSTOK_1'] = (
    "A small round capsule with antennas on top of a slender rocket with four flared boosters.",
    "A slender white rocket with four flared strap-on boosters lifting off in flame and smoke from a steppe launch "
    "pad at dawn; inset above, a small ball-shaped capsule with antennas orbiting a blue curved Earth.",
    "Rocket white, fire orange and dawn blue; daring.")
A['HZ_HIROSHIMA_PEACE_MEMORIAL'] = (
    "The skeletal steel frame of a dome on top of a ruined brick building.",
    "A ruined brick building crowned by the bare steel ribs of a dome beside a river at dusk; in the foreground a "
    "saddle-shaped stone cenotaph and a small flame in a pool; strings of colourful paper cranes; green trees.",
    "Brick brown, river grey, cranes in many colours and evening blue; grave, hopeful.")
A['HZ_ANTARCTIC_TREATY'] = (
    "A small red research hut on white ice with a ring of bare flagpoles around a striped polar pole.",
    "A cluster of red and orange research huts and a radio mast on a white ice plain under a low sun, scientists "
    "in parkas launching a weather balloon; a ring of bare flagpoles (no national flags) around a striped ceremonial "
    "pole; "
    "penguins nearby.",
    "Ice white, hut red and polar blue; clear, cooperative.")

PLACE = {
    'HZ_SYDNEY_HARBOUR_BRIDGE': 'Sydney, Australia', 'HZ_CHICAGO_PILE_1': 'Chicago, USA',
    'HZ_ENIAC': 'Philadelphia, USA', 'HZ_KARIBA_DAM': 'Kariba Gorge, Zambia / Zimbabwe',
    'HZ_NUREMBERG_TRIALS': 'Nuremberg, Germany', 'HZ_MARACANA_STADIUM': 'Rio de Janeiro, Brazil',
    'HZ_PARKES_RADIO_TELESCOPE': 'Parkes, Australia', 'HZ_VOSTOK_1': 'Baikonur, Kazakhstan',
    'HZ_HIROSHIMA_PEACE_MEMORIAL': 'Hiroshima, Japan', 'HZ_ANTARCTIC_TREATY': 'Antarctica',
}

# plan rows of the batch (wonders_r14.tsv, W4) and what became of each: key or reason
PLAN_ROWS = [
    ('Sydney Harbour Bridge', 'HZ_SYDNEY_HARBOUR_BRIDGE'), ('Chicago Pile-1', 'HZ_CHICAGO_PILE_1'),
    ('ENIAC', 'HZ_ENIAC'), ('Kariba Dam', 'HZ_KARIBA_DAM'), ('Nuremberg Trials', 'HZ_NUREMBERG_TRIALS'),
    ('Maracana Stadium', 'HZ_MARACANA_STADIUM'), ('Parkes Radio Telescope', 'HZ_PARKES_RADIO_TELESCOPE'),
    ('Vostok 1', 'HZ_VOSTOK_1'), ('Hiroshima Peace Memorial', 'HZ_HIROSHIMA_PEACE_MEMORIAL'),
    ('Antarctic Treaty', 'HZ_ANTARCTIC_TREATY'),
    ('Ostankino Tower', 'reserve: not written (no main row fell away)'),
]

# ================================================================== writer (shape of gen_pa.py / gen_ph.py)
ORDER = WR.schema_order()
SPACE = False   # set per item by its MapCategoryTypes


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    return ['\t\t\t<%s>' % tag] + [tagline(4, child, v) for v in trim(vals)] + ['\t\t\t</%s>' % tag]


def pairs(tag, child, a, b, rows):
    L = ['\t\t\t<%s>' % tag]
    for x, n in rows:
        L += ['\t\t\t\t<%s>' % child, tagline(5, a, x), tagline(5, b, n), '\t\t\t\t</%s>' % child]
    return L + ['\t\t\t</%s>' % tag]


def resolve(b):
    info = C.tech_info(b['tech'])
    assert info is not None, b['tech']
    col, cc, era, src = info
    return b['tech'], col, era, cc


def building_xml(b):
    t = 'BUILDING_' + b['key']
    tech, x, era, cc = resolve(b)
    b['_tech'], b['_x'], b['_era'], b['_cc'] = tech, x, era, cc
    b['cost'] = C.price('WW', tech)
    cats = b.get('cats', EARTH)
    space = 'MAPCATEGORY_EARTH' not in cats
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    one('iMaxGlobalInstances', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>'] + [tagline(4, 'MapCategoryType', c) for c in cats]
              + ['\t\t\t</MapCategoryTypes>']))
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', tech)
    if b.get('river'):
        one('bRiver', 1)
    if b.get('water'):
        one('bWater', 1)
        one('iMinAreaSize', 10)
    if b.get('terrain'):
        L = ['\t\t\t<PrereqOrTerrain>']
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        S.append(('PrereqOrTerrain', L + ['\t\t\t</PrereqOrTerrain>']))
    one('iCost', b['cost'])
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), (2, 0, 1, 3) if space else (2, 0, 1, 2)):
        one(nm, v)
    one('iHurryCostModifier', 10000 if space else 100)
    if b.get('power'):
        one('bPower', 1)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('specs'):
        S.append(('SpecialistCounts', pairs('SpecialistCounts', 'SpecialistCount', 'SpecialistType',
                                            'iSpecialistCount', b['specs'])))
    if b.get('ucxp'):
        S.append(('UnitCombatFreeExperiences', pairs('UnitCombatFreeExperiences', 'UnitCombatFreeExperience',
                                                     'UnitCombatType', 'iExperience', b['ucxp'])))
    if b.get('gp'):
        one('GreatPeopleUnitType', b['gp'][0])
        one('iGreatPeopleRateChange', b['gp'][1])
    one('iAsset', 20 if space else 10)
    L = ['\t\t\t<Flavors>']
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    one('iConquestProb', 100)
    one('bNukeImmune', 1)
    if b.get('props'):
        L = ['\t\t\t<PropertyManipulators>']
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        S.append(('PropertyManipulators', L + ['\t\t\t</PropertyManipulators>']))
    tags = [s[0] for s in S]
    missing = [g for g in tags if g not in ORDER and g != 'PrereqOrTerrain']
    assert not missing, (b['key'], missing)
    assert len(tags) == len(set(tags)), (b['key'], tags)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORDER.index(g)) if g in ORDER else last + 0.1
        keys[g] = last
    S.sort(key=lambda s: keys[s[0]])
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(b, lines):
    el = ET.fromstring('\n'.join(lines))
    v = WR.value(WR.kids(el), WR.era_index(b['_era']))[0]
    tgt = C.targets().get(b['_era'], 0.0)
    return v, tgt, 1000.0 * v / b['cost']


def check_text(key, s):
    assert all(ord(ch) < 128 for ch in s), (key, s)
    for bad in ('%', '<', '>', '&', '--'):
        assert bad not in s, (key, bad, s)


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    keys = [b['key'] for b in ITEMS]
    assert len(keys) == len(set(keys))
    assert len(set(b['tech'] for b in ITEMS)) == len(ITEMS), 'one wonder per technology'
    for b in ITEMS:
        assert b['key'] in T and b['key'] in A and b['key'] in PLACE, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)
        assert ':' not in b['name'], b['key']
    head = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch %s (round 14 "Cavalcade", Part III): %d World Wonders. Generated by '
            '_work/gen_%s.py - do not edit by hand. -->' % (BATCH, len(ITEMS), BATCH.lower()),
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    body = []
    for b in ITEMS:
        lines = building_xml(b)
        body += lines
        b['_value'], b['_target'], b['_per'] = value_of(b, lines)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH),
          head + body + ['\t</BuildingInfos>', '</Civ4BuildingInfos>', ''])

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in ITEMS:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), tx)

    art = ['id\tkind\tsubject\tbrief']
    for b in ITEMS:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        pre = '%s; %s; ' % (b['_era'].replace('C2C_ERA_', '').title(), PLACE[b['key']])
        art.append('\t'.join((i, 'icon', b['name'], pre + icon + ' ' + pal +
                              ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        art.append('\t'.join((i, 'splash', b['name'], pre + splash + ' ' + pal +
                              ' World Wonder splash; no readable text.')))
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art + [''])

    md = ['| name | Type | technology (live col / cost col) | era | cost | value / 1000 (target) | ratio | effect |',
          '|---|---|---|---|---|---|---|---|']
    for b in ITEMS:
        md.append('| %s | BUILDING_%s | %s (%s / %s) | %s | %d | %.2f (%.2f) | %.2f | %s |' % (
            b['name'], b['key'], b['_tech'], b['_x'], b['_cc'], b['_era'].replace('C2C_ERA_', '').title(),
            b['cost'], b['_per'], b['_target'], b['_per'] / b['_target'], b['effect']))
    md += ['', '| plan row | written as |', '|---|---|'] + ['| %s | %s |' % r for r in PLAN_ROWS]
    write(os.path.join(HERE, 'table_%s.md' % BATCH.lower()), md + [''])

    print('%s: %d World Wonders written' % (BATCH, len(ITEMS)))
    for b in ITEMS:
        r = b['_per'] / b['_target']
        flag = '  BELOW' if r < 1.0 else ('  OVER 1.6' if r > 1.6 else '')
        print('%-32s %-32s x%-4s cc%-3s cost %6d  v/1000 %5.2f (t %4.2f) ratio %4.2f%s  pedia %3d strat %2d' % (
            b['key'], b['_tech'], b['_x'], b['_cc'], b['cost'], b['_per'], b['_target'], r, flag,
            len(T[b['key']][0].split()), len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
