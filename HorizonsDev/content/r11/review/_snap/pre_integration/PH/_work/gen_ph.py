# -*- coding: ascii -*-
"""Generator for Horizons batch PH "Wonders of the Solar System" (round 11 "Grandeur"): 20 World Wonders and
4 National Wonders of the Nanotech, Transhuman and Stellar eras for orbital cities and for the cities of the
named worlds (Moon, Mars, Venus, Titan) - real proposals from the scientific and engineering literature.

    python gen_ph.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_PH_CIV4BuildingInfos.xml           the 24 buildings
  XML\\GameText\\Modules\\Horizons\\Horizons_PH_CIV4GameText.xml   name, Civilopedia and Strategy of each
  art_PH.tsv                                                      an icon and a splash per wonder
  _work\\table_ph.md                                              the table of what was made (for notes_PH.md)

Prices (ROUND11_GUIDE 4.2): the house rule of content\\r8\\cost_levels_r8.tsv (rule_WW, rule_NW) at the
technology's cost_col, read at RUN time: first content\\r11\\TECH_PLAN_R11.tsv, then content\\r7\\cost_columns.tsv
(live core techs), then content\\r9\\TECH_DEPTH_R9.tsv. A technology found in none of them is priced at the middle
cost_col of its draft era and printed as PROVISIONAL. An item may name a round-11 draft technology as `home` with
a live `tech` as fallback: the home is used only once TECH_PLAN_R11.tsv holds it (no PH item does so today).
A megastructure (mega=1.25) costs that factor times rule_WW, rounded DOWN to a number ending in 55.
Edit here and re-run; never hand-edit the generated files. notes_PH.md is written by hand.
"""
import csv, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(PH))
PLAN = os.path.join(HZ, 'content', 'r11', 'TECH_PLAN_R11.tsv')
DRAFT = os.path.join(HZ, 'content', 'r11', 'TECH_DRAFT_R11.tsv')
COSTCOLS = os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv')
DEPTH = os.path.join(HZ, 'content', 'r9', 'TECH_DEPTH_R9.tsv')
COSTS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')

ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
NEAR = ['MAPCATEGORY_CISLUNAR']
LUNAR = ['MAPCATEGORY_LUNAR']
MARTIAN = ['MAPCATEGORY_MARTIAN']
VENUSIAN = ['MAPCATEGORY_VENUSIAN']
TITANIC = ['MAPCATEGORY_TITANIC']


def read_tsv(path):
    if not os.path.isfile(path):
        return []
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


ERA_NAME = {'NANOTECH': 'Nanotech', 'TRANSHUMAN': 'Transhuman', 'STELLAR': 'Stellar', 'GALACTIC': 'Stellar',
            'Nanotech': 'Nanotech', 'Transhuman': 'Transhuman', 'Stellar': 'Stellar'}
PLAN_ROWS = dict((r['type'], r) for r in read_tsv(PLAN) if r.get('type'))
DRAFT_ROWS = dict((r['type'], r) for r in read_tsv(DRAFT) if r.get('type'))
COSTCOL_ROWS = dict((r['type'], r) for r in read_tsv(COSTCOLS) if r.get('type'))
DEPTH_ROWS = dict((r['type'], r) for r in read_tsv(DEPTH))
COST_RULE = {}
for _r in read_tsv(COSTS):
    if (_r.get('cost_col') or '').strip() and (_r.get('rule_WW') or '').strip():
        COST_RULE.setdefault(int(_r['cost_col']), (int(_r['rule_NW']), int(_r['rule_WW'])))
PROVISIONAL = []


def tech_of(e):
    """the technology used now: the round-11 home once the plan has it, else the live tech"""
    if e.get('home') and e['home'] in PLAN_ROWS:
        return e['home']
    return e['tech']


def era_of(t):
    for rows in (DEPTH_ROWS, PLAN_ROWS):
        if t in rows and rows[t].get('era'):
            return ERA_NAME.get(rows[t]['era'], rows[t]['era'])
    return ''


def cost_col_of(t):
    if t in PLAN_ROWS and (PLAN_ROWS[t].get('cost_col') or '').strip():
        return int(PLAN_ROWS[t]['cost_col']), 'plan'
    if t in COSTCOL_ROWS and (COSTCOL_ROWS[t].get('cost_col') or '').strip():
        return int(COSTCOL_ROWS[t]['cost_col']), 'cost_columns'
    if t in DEPTH_ROWS:
        return int(DEPTH_ROWS[t]['cost_col']), 'depth'
    era = ERA_NAME.get((DRAFT_ROWS.get(t) or {}).get('era', ''), 'Nanotech')
    cols = sorted(int(r['cost_col']) for r in DEPTH_ROWS.values() if r['era'] == era)
    PROVISIONAL.append(t)
    return cols[len(cols) // 2], 'provisional'


def building_cost(e):
    nw, ww = COST_RULE[cost_col_of(tech_of(e))[0]]
    if e['cls'] == 'NW':
        return nw
    if not e['mega']:
        return ww
    top = int(ww * e['mega'])
    return top - ((top - 55) % 100)          # largest number ending in 55 not above mega x rule_WW


# ------------------------------------------------------------------ XML value helpers (BQ pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', n)]) for p, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


SCI, ENG, ART = 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER', 'SPECIALIST_ARTIST'
GS, GE, GA, GST = 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST', 'UNIT_GREAT_STATESMAN'
TOUR, DIS = 'PROPERTY_TOURISM', 'PROPERTY_DISEASE'

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; cls 'WW' / 'NW'; tech = a LIVE technology (home = optional round-11 draft tech);
# kind 'build' (a thing that is built) or 'inst' (an institution); cats = MapCategoryTypes; eff = effect tags in
# schema order; gp = (unit, points); mega = cost factor over rule_WW (or None); summary = one line for the table.
SPEC = []


def B(**k):
    k.setdefault('gp', None)
    k.setdefault('mega', None)
    k.setdefault('cats', ORBITAL)
    k.setdefault('cls', 'WW')
    k.setdefault('home', None)
    SPEC.append(k)


# ------------------------------------------------------------------ NANOTECH
B(key='HZ_LUNAR_LIQUID_MIRROR', kind='build', name='The Lunar Liquid-Mirror Telescope', tech='TECH_LIQUID_METALS',
  cats=LUNAR, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
  eff=[('CommerceChanges', commerce(0, 60, 10)), ('CommerceModifiers', commerce(0, 10)),
       ('SpecialistCounts', specialists([(SCI, 2)]))],
  gp=(GS, 3), flav=[('SCIENCE', 8), ('CULTURE', 2)],
  summary='+60 research, +10 percent research, +10 culture, 2 Scientist slots, 3 Great Scientist points',
  pedia="A pool of liquid that spins makes a perfect paraboloid by itself, and since 1982 the astronomer Ermanno "
        "Borra and others built working telescopes from rotating mercury. Mercury would boil away in the vacuum of "
        "the Moon, but in 2007 Borra's group showed in Nature that a film of silver laid on an ionic liquid, a salt "
        "that is liquid at room temperature and does not evaporate, makes a good mirror. A year later Roger Angel "
        "and colleagues set out in The Astrophysical Journal a liquid mirror 20 to 100 metres wide near a lunar "
        "pole, kept below about 100 kelvin in the shade and pointed straight up, staring for years at one patch of "
        "sky to find the first galaxies. The Lunar Liquid-Mirror Telescope is that instrument: a slowly turning "
        "silver lake in a polar crater, larger than any mirror ever ground.",
  strategy="A great infrared eye on the Moon: research, Scientist slots and Great Scientists for a lunar city. "
           "Build it in your best lunar research city.",
  icon='Seen from the side at a low angle, a wide shallow pool of liquid silver on a dark crater floor, its '
       'surface glowing with reflected red galaxies, a tall thin mast with a camera rising from its centre (unlike '
       'the top-down radio dish of the crater telescope). Silver, black and deep red.',
  splash='A shadowed polar crater on the Moon: its floor is a vast, slowly turning mirror of liquid silver that '
         'reflects a sky crowded with faint ancient galaxies; a thin tower above the centre carries the camera, and '
         'a sunlit crater rim glows at the edge of the frame. Silver, charcoal and dim red.')

B(key='HZ_CLOCKWORK_VENUS_ROVER', kind='build', name='The Clockwork Venus Rover', tech='TECH_AUTOMATED_ROBOTICS',
  cats=VENUSIAN, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_FACTORY',
  eff=[('YieldChanges', yields(0, 20)), ('CommerceChanges', commerce(0, 60, 10)), ('iHappiness', 2),
       ('SpecialistCounts', specialists([(ENG, 2)]))],
  gp=(GE, 3), flav=[('SCIENCE', 6), ('PRODUCTION', 4)],
  summary='+20 production, +60 research, +10 culture, +2 happiness, 2 Engineer slots, 3 Great Engineer points',
  pedia="The surface of Venus is hotter than an oven and crushed under more than ninety times the Earth's air "
        "pressure, and the Soviet Venera landers that reached it in the 1970s and 1980s fell silent within about "
        "two hours, their electronics cooked. In 2016 Jonathan Sauder of the Jet Propulsion Laboratory proposed, "
        "with a grant from NASA's Innovative Advanced Concepts programme, the Automaton Rover for Extreme "
        "Environments: a walker with almost no electronics at all. A wind turbine winds its springs, gears and cams "
        "do its thinking and steering, and it reports by turning a radar reflector, a mechanical computer in the "
        "tradition of the clockmakers and the Antikythera mechanism. The Clockwork Venus Rover is its descendant: "
        "a workshop of brass and high-temperature alloy whose patient machines walk for years where no circuit "
        "survives.",
  strategy="Engineering for the hottest world: research, production and Great Engineers for a Venusian city.",
  icon='A sturdy walking machine of brass gears and jointed legs under a small spinning wind turbine, on an orange '
       'rocky plain. Brass, orange and dark brown.',
  splash='A long-legged clockwork rover strides across the cracked orange plains of Venus under a thick yellow sky; '
         'a wind turbine spins on its back, gears glint through its open flanks, and behind it, in the haze, the '
         'domed workshop that built it. Brass, ochre and smoky orange.')

B(key='HZ_DARIAN_CALENDAR', cls='NW', kind='inst', name='The Darian Calendar', tech='TECH_PLANETARY_COLONIZATION',
  cats=MARTIAN, adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COURTHOUSE',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(10, 20, 40)), ('PropertyManipulators', props([(TOUR, 10)]))],
  flav=[('CULTURE', 6), ('SCIENCE', 2)],
  summary='National Wonder: +3 happiness, +10 gold, +20 research, +40 culture, +10 tourism',
  pedia="A day on Mars, a sol, lasts about 24 hours and 40 minutes, and its year about 669 sols, so no Earth calendar "
        "can keep a Martian season in its place. In 1985 the engineer Thomas Gangale devised a calendar "
        "for Mars, published in 1986 and named after his son Darius. It divides the Martian year into 24 "
        "months of 27 or 28 sols and keeps a seven-sol week; Gangale first named the months after the zodiac in "
        "Latin and Sanskrit. The Darian Calendar office is the house of time of a Martian nation: it sets the leap "
        "sols, prints the almanacs and keeps every Martian city in one count.",
  strategy="A Martian nation's own time: happiness and culture in a Martian city. Cheap and worth building early.",
  icon='A round calendar wheel divided into 24 narrow segments around a small rust-red planet, with a seven-mark '
       'ring inside. Rust red, cream and dark blue.',
  splash='A tall hall in a Martian city at dawn of the new year: a great calendar wheel of 24 months turns on the '
         'wall above a crowd, the pink Martian sky shows through high windows, and clerks in long coats hang the '
         'first page of the almanac. Rust red, cream and gold.')

B(key='HZ_LUNAR_CRATER_RADIO_TELESCOPE', kind='build', name='The Lunar Crater Radio Telescope', tech='TECH_DROIDS',
  cats=LUNAR, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
  eff=[('CommerceChanges', commerce(0, 90, 20)), ('SpecialistCounts', specialists([(SCI, 2)]))],
  gp=(GS, 3), flav=[('SCIENCE', 8)],
  summary='+90 research, +20 culture, 2 Scientist slots, 3 Great Scientist points',
  pedia="Radio waves longer than about ten metres never reach the ground on Earth: the ionosphere reflects them, "
        "and human transmitters drown what little gets through. They carry the faint signal of the cosmic dark "
        "ages, before the first stars, when the young Universe was filled with cold hydrogen. The far side of the "
        "Moon is the quietest place in the inner Solar System, shielded from the Earth by the Moon itself. In the "
        "early 2020s Saptarshi Bandyopadhyay and his colleagues at the Jet Propulsion Laboratory, supported by NASA's "
        "Innovative Advanced Concepts programme, worked out a radio dish about a kilometre across, a wire mesh hung "
        "inside a far-side crater more than three kilometres wide by robot rovers. The Lunar Crater Radio Telescope is that dish, the largest filled "
        "aperture ever built, listening to the oldest light that the Universe holds.",
  strategy="The quietest ear in the Solar System: a large research bonus and Great Scientists for a lunar city.",
  icon='A round crater seen from above, its bowl lined with a fine shining wire mesh, a receiver hanging on cables '
       'over its centre. Grey, silver and pale blue.',
  splash='A far-side lunar crater under a black starry sky with no Earth in it: a vast shining wire mesh hangs '
         'across the bowl, a receiver cabin dangles from cables above, and small climbing robots tend the anchor '
         'points on the crater rim. Grey, silver and blue-white.')

B(key='HZ_UMBRELLA_SHIPS', kind='build', name='The Umbrella Ships', tech='TECH_ION_BEAMS',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
  eff=[('iTradeRoutes', 1), ('YieldChanges', yields(0, 30)), ('CommerceChanges', commerce(60, 30)),
       ('iHappiness', 2)],
  gp=(GE, 2), flav=[('PRODUCTION', 5), ('GOLD', 5)],
  summary='+1 trade route, +30 production, +60 gold, +30 research, +2 happiness, 2 Great Engineer points',
  pedia="In 1954, at an international astronautical congress, the German-American physicist Ernst Stuhlinger "
        "proposed to reach Mars by electric propulsion: ions accelerated by electric fields, a feeble push that "
        "never stops. His first ships drew power from the Sun; in 1955 he gave them a nuclear reactor instead, and "
        "the design that Walt Disney's television programme Mars and Beyond showed in December 1957 was a fleet of "
        "ten such craft, each with a great round radiator spread like an umbrella above a long boom. Ion engines "
        "flew for real from the 1990s on. The Umbrella Ships are the yard and the line that finally build "
        "Stuhlinger's fleet: slow, patient freighters that cross the inner Solar System on a whisper of thrust.",
  strategy="Freight that never stops pushing: production, gold and an extra trade route. Routes pay only in a city "
           "joined to others by trajectory routes.",
  icon='A slender spacecraft with a wide round radiator canopy like an open umbrella and a faint blue ion glow '
       'behind it. White, grey and electric blue.',
  splash='A fleet of ten slender ships with broad umbrella-shaped radiators moves in a long line past a red Mars, '
         'each trailing a faint blue ion plume; in the foreground a space yard holds a half-built ship in its '
         'cradle. Silver, black and electric blue.')

B(key='HZ_LUNAR_FLOAT_RAILWAY', kind='build', name='The Lunar Float Railway', tech='TECH_LEVITATION',
  cats=LUNAR, adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
  eff=[('YieldChanges', yields(0, 40)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(50, 10))],
  gp=(GE, 2), flav=[('PRODUCTION', 7), ('GOLD', 3)],
  summary='+40 production, +10 percent production, +50 gold, +10 research, 2 Great Engineer points',
  pedia="Moon dust is fine, sharp and clinging, and it wears out wheels, bearings and seals. In 2021 Ethan Schaler "
        "of the Jet Propulsion Laboratory proposed to NASA's Innovative Advanced Concepts programme a railway with "
        "no wheels at all: Flexible Levitation on a Track, FLOAT. The track is a thin film unrolled on the regolith, "
        "with a graphite layer, printed circuits that push the robots along and, on top, a sheet of solar cells; "
        "the robots carry no motors and float over the film by diamagnetic levitation. A large network could move "
        "hundreds of tonnes of regolith and cargo many kilometres a day. The Lunar Float Railway is that network "
        "grown to a continent: ribbons of film between the mines, the landing fields and the mass drivers, "
        "carrying a moon's industry without a single wheel.",
  strategy="Freight without wheels across the Moon: a strong production city for the lunar industries.",
  icon='A thin shining ribbon laid across grey lunar ground, small flat robots floating just above it carrying '
       'crates. Grey, silver and dark blue.',
  splash='A grey lunar plain at sunrise crossed by long shining ribbons of track film; flat robots glide just above '
         'them in a line, carrying regolith and crates toward a mass driver on the horizon. Grey, silver and '
         'gold.')

B(key='HZ_ELECTRIC_SAIL_FLEET', kind='build', name='The Electric Sail Fleet', tech='TECH_ELECTROMAGNETIC_VOLTAGE',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
  eff=[('iTradeRoutes', 1), ('YieldChanges', yields(0, 20)), ('CommerceChanges', commerce(70, 40)),
       ('iHappiness', 2)],
  flav=[('GOLD', 6), ('SCIENCE', 3)],
  summary='+1 trade route, +20 production, +70 gold, +40 research, +2 happiness',
  pedia="The solar wind, the thin stream of charged particles that the Sun blows out at hundreds of kilometres a "
        "second, can push a ship without any fuel. In the 2000s Pekka Janhunen of the Finnish Meteorological "
        "Institute proposed the electric sail: a spinning spacecraft that reels out "
        "a crown of tethers, each thinner than a hair and up to twenty kilometres long, and keeps them charged to "
        "a high voltage, so that the solar wind's protons are pushed away and push back. Estonia's small satellite "
        "ESTCube-1 carried a first tether test in 2013, though the test failed. The Electric Sail Fleet is the "
        "freight line built on his idea: wheels of invisible wire that carry cargo outward through the Solar "
        "System for no more than the electricity to keep them charged.",
  strategy="Free propulsion for freighters: gold, research and an extra trade route. Routes pay only in a city "
           "joined to others by trajectory routes.",
  icon='A small spacecraft at the hub of many long, fine, faintly glowing wires spread out like the spokes of a '
       'wheel. Black, white and violet.',
  splash='A flotilla of small ships, each at the hub of a huge wheel of fine glowing tethers, sails outward past '
         'the Earth and Moon on the solar wind, drawn as faint streaks of light; a habitat ring in the foreground '
         'launches another. Violet, black and silver.')

B(key='HZ_COMMON_HERITAGE_FUND', kind='inst', name='The Common Heritage Fund', tech='TECH_LUNAR_TRADE',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_BANK',
  eff=[('iHappiness', 2), ('iGlobalHappiness', 1), ('CommerceChanges', commerce(80, 0, 40))],
  gp=(GST, 3), flav=[('GOLD', 6), ('CULTURE', 3)],
  summary='+2 happiness, +1 happiness in every city, +80 gold, +40 culture, 3 Great Statesman points',
  pedia="On 1 November 1967 the Maltese diplomat Arvid Pardo asked the United Nations to declare the deep seabed "
        "the common heritage of mankind. The phrase passed to the Moon: the Moon Agreement, endorsed by the General "
        "Assembly in 1979 and in force from 11 July 1984, declares the Moon and its natural resources the common "
        "heritage of mankind and binds its parties to govern their use by an international regime, with an "
        "equitable sharing of the benefits. Few states ever joined it, "
        "and none of the great space powers. The Common Heritage Fund is the regime the treaty promised, built "
        "once lunar trade made it worth the trouble: a share of every tonne shipped off the Moon goes into a fund "
        "that pays a dividend to every people.",
  strategy="The Moon's wealth shared: gold and culture here and a little happiness in every city. A good wonder for "
           "a trading habitat.",
  icon='A small grey Moon set over an open hand from which gold coins flow outward to many small figures. Grey, '
       'gold and blue.',
  splash='A grand assembly hall in a habitat: a great image of the Moon hangs over the floor, and streams of light '
         'run from it to the flags and emblems of many peoples arranged in a ring; delegates watch a ledger of '
         'shares glowing on the walls. Gold, blue and grey.')

# ------------------------------------------------------------------ TRANSHUMAN
B(key='HZ_TITAN_MONTGOLFIERE', kind='build', name='The Titan Montgolfiere', tech='TECH_WEIGHTLESS_FLIGHT',
  cats=TITANIC, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
  eff=[('iHappiness', 4), ('CommerceChanges', commerce(0, 100, 40)), ('PropertyManipulators', props([(TOUR, 20)]))],
  gp=(GS, 3), flav=[('SCIENCE', 6), ('CULTURE', 3)],
  summary='+4 happiness, +100 research, +40 culture, +20 tourism, 3 Great Scientist points',
  pedia="Titan, the largest moon of Saturn, has an atmosphere thicker than the Earth's and a gravity weaker than "
        "the Moon's, so a balloon flies there more easily than anywhere else in the Solar System. In 2007 John "
        "Elliott, Thomas Spilker and Kim Reh of the Jet Propulsion Laboratory described a montgolfiere for Titan, "
        "a hot-air balloon kept aloft by the waste heat of its own radioisotope power source, able to ride the "
        "winds for months and to sink to the surface to take samples; the joint NASA and European study of a "
        "Titan Saturn System Mission in 2008 and 2009 carried such a balloon. The Titan Montgolfiere is the fleet "
        "of great warm balloons that its city sends over the methane lakes and dunes, named, like the first "
        "balloon of 1783, after the brothers Montgolfier.",
  strategy="Exploring Titan from the air: research, culture and happiness for a Titan city.",
  icon='A large round hot-air balloon with a small instrument gondola drifting over dark lakes in an orange haze. '
       'Orange, amber and dark brown.',
  splash='Great pale balloons drift in a hazy orange sky over the black methane seas and long dunes of Titan; a '
         'gondola hangs from the nearest, and below, the lights of a Titan settlement shine on the shore. Amber, '
         'orange and deep brown.')

B(key='HZ_MARTIAN_MAGNETIC_SHIELD', kind='build', name='The Martian Magnetic Shield',
  tech='TECH_HZ_ARTIFICIAL_MAGNETOSPHERES', cats=MARTIAN, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
  eff=[('iHappiness', 4), ('iHealth', 6), ('iGlobalHealth', 1), ('YieldChanges', yields(0, 30)),
       ('CommerceChanges', commerce(0, 60, 20))],
  flav=[('GROWTH', 7), ('SCIENCE', 3)],
  summary='+6 health, +4 happiness, +1 health in every city, +30 production, +60 research, +20 culture',
  pedia="Mars lost its global magnetic field billions of years ago, and since then the solar wind has stripped its "
        "air away molecule by molecule. In 2017, at NASA's Planetary Science Vision 2050 workshop, a team led by Jim "
        "Green, then the agency's director of planetary science, proposed to put a magnetic dipole at the Lagrange "
        "point between Mars and the Sun, a field of perhaps one or two tesla made by a large inflatable structure, "
        "so that the planet would sit in its sheltering magnetic tail. Their models suggested that the atmosphere "
        "could then thicken slowly, some of the frozen carbon dioxide might return to the air, and the surface "
        "would see less radiation. The Martian Magnetic Shield is that magnet, a quiet ring of superconductor a "
        "million kilometres sunward, under whose shadow Mars begins to keep its breath.",
  strategy="Shelter for a whole planet: health and happiness here, health in every city, and research. Build it in "
           "a Martian city.",
  icon='A glowing ring-shaped magnet in space between a small bright Sun and a red planet, curved field lines '
       'bending the Sun\'s wind around the planet. Red, blue and gold.',
  splash='A great glowing ring hangs in space between the distant Sun and a red Mars; the solar wind, drawn as '
         'golden streaks, bends around a vast invisible bubble so that Mars lies sheltered in its tail, and a thin '
         'blue haze clings to the planet\'s rim. Red, deep blue and gold.')

B(key='HZ_MYCELIUM_HULL', kind='build', name='The Mycelium Hull', tech='TECH_EVOLVED_CONSTRUCTION',
  adv='ADVISOR_GROWTH', sound='AS2D_BUILD_ARBORETUM',
  eff=[('iHappiness', 4), ('iHealth', 4), ('YieldChanges', yields(0, 50)), ('CommerceChanges', commerce(40, 0, 40))],
  flav=[('PRODUCTION', 6), ('GROWTH', 4)],
  summary='+50 production, +4 health, +4 happiness, +40 gold, +40 culture',
  pedia="Mycelium, the root-like threads of a fungus, binds whatever it grows through into a light, tough and "
        "insulating mass, and on Earth it is already pressed into bricks and packing. In 2018 the biologist Lynn "
        "Rothschild of NASA's Ames Research Center proposed, under the agency's Innovative Advanced Concepts "
        "programme, to grow habitats at their destination instead of launching them: a folded shell seeded on "
        "Earth with dormant fungus and dried feed, opened, watered and warmed on arrival, so that the fungus fills "
        "the walls and is then baked to stop it growing. Melanised fungi might even help to stop radiation, and a "
        "living wall can be grown again where it is damaged. The Mycelium Hull is a habitat grown that way at "
        "city scale, its rooms raised from spores in a season.",
  strategy="A hull grown instead of built: production, health and happiness. Good in a young or crowded habitat.",
  icon='A rounded habitat shell made of pale woven fungal threads, a few small mushrooms at its seams, floating in '
       'space. Cream, tan and soft green.',
  splash='Inside a vast new habitat hull whose curved walls are a pale woven mesh of fungal threads, lit from within '
         'by warm lamps; workers in light suits tend growing frames while new rooms swell on the far wall. Cream, '
         'amber and soft green.')

B(key='HZ_FISSION_FRAGMENT_YARD', kind='build', name='The Fission-Fragment Drive Yard',
  tech='TECH_ARTIFICIAL_NUCLEOSYNTHESIS', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_NANOFACTORY',
  eff=[('iHappiness', 2), ('YieldChanges', yields(0, 60)), ('YieldModifiers', yields(0, 10)),
       ('CommerceChanges', commerce(40, 60))],
  gp=(GE, 3), flav=[('PRODUCTION', 7), ('SCIENCE', 3)],
  summary='+60 production, +10 percent production, +60 research, +40 gold, +2 happiness, 3 Great Engineer points',
  pedia="When a heavy nucleus splits, its two fragments fly apart at several percent of the speed of light, and an "
        "ordinary reactor wastes that speed as heat. In 1988 George Chapline of the Lawrence Livermore National "
        "Laboratory published a rocket that uses the fragments themselves as its exhaust: the fuel is spread so "
        "thin, as a coating on fine fibres, that the fragments escape it, and magnetic fields steer them out of "
        "the engine. Later studies proposed fuel as a dusty cloud of tiny grains, and favoured the rare isotope "
        "americium-242m, which can keep a chain reaction going in very small amounts. The Fission-Fragment Drive "
        "Yard breeds that fuel and builds the engines, whose exhaust is thousands of times faster than any "
        "chemical rocket's.",
  strategy="Engines for fast ships: a large production yard with research and Great Engineers.",
  icon='A long open lattice engine with a ring of magnets at one end and a narrow bright violet exhaust beam. Steel '
       'grey, violet and white.',
  splash='A huge orbital yard where a long lattice-framed engine is being assembled; at its rear a ring of '
         'magnets shapes a thin, intense violet beam that streaks out into the dark, and shielded fuel canisters '
         'wait on a gantry. Steel, violet and black.')

B(key='HZ_INTERSTELLAR_INTERCEPTOR', kind='inst', name='The Interstellar Interceptor', tech='TECH_HZ_COMET_HARVESTING',
  adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(0, 130, 40)), ('SpecialistCounts', specialists([(SCI, 2)])),
       ('PropertyManipulators', props([(TOUR, 20)]))],
  gp=(GS, 3), flav=[('SCIENCE', 8)],
  summary='+130 research, +40 culture, +3 happiness, 2 Scientist slots, +20 tourism, 3 Great Scientist points',
  pedia="On 19 October 2017 the Pan-STARRS telescope in Hawaii found 1I/'Oumuamua, the first known object to pass "
        "through the Solar System from another star; in August 2019 the amateur astronomer Gennady Borisov found "
        "the second, the comet 2I/Borisov. Both came and left too fast for any spacecraft to follow. Soon after the "
        "first, the Initiative for Interstellar Studies began Project Lyra, asking what it would take to chase "
        "it, and in 2019 the European Space Agency chose Comet Interceptor, a craft that waits parked in space until "
        "a fresh visitor appears. The Interstellar Interceptor is that watch made permanent: fast craft fuelled "
        "and waiting at several points of the Solar System, and a hall where the samples of other suns' comets are "
        "brought home.",
  strategy="A standing watch for visitors from other stars: a large research bonus, Scientist slots and Great "
           "Scientists.",
  icon='A dark elongated tumbling rock with a dotted path, and a small fast spacecraft curving in to meet it. '
       'Black, rust red and white.',
  splash='A dark, elongated interstellar rock tumbles through the Solar System against the stars, its path drawn as '
         'a straight line across the planets\' curved orbits, while a small bright craft fires its engine to meet '
         'it; far behind, the waiting hangar of a habitat. Black, rust and silver.')

B(key='HZ_PLANETARY_PROTECTION_OFFICE', cls='NW', kind='inst', name='The Office of Planetary Protection',
  tech='TECH_HZ_HABITAT_BIOSECURITY', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
  eff=[('iHealth', 4), ('iGlobalHealth', 1), ('CommerceChanges', commerce(0, 50, 10)),
       ('PropertyManipulators', props([(DIS, -20)]))],
  flav=[('GROWTH', 5), ('SCIENCE', 4)],
  summary='National Wonder: +4 health, +1 health in every city, +50 research, +10 culture, -20 disease',
  pedia="Before the first rocket reached another world, scientists worried that it might carry Earth's microbes "
        "and spoil the search for life there, or bring something back. The Committee on Space Research set "
        "planetary protection rules, and the Outer Space Treaty of 1967 obliges states to "
        "avoid harmful contamination of other worlds. The Viking landers were heat-treated for more than a day "
        "before they left for Mars, and the first astronauts back from the Moon were kept in quarantine. The Office "
        "of Planetary Protection guards those rules in a settled Solar System: it counts the spores on every "
        "outbound hull and decides what may be carried where.",
  strategy="Keeps worlds and habitats clean: health here and in every city, research, and less disease.",
  icon='A sealed glass sphere holding a tiny planet, with a white shield emblem and a small spacecraft being '
       'sprayed clean beside it. White, green and blue.',
  splash='A brilliant white clean-room hall in an orbital city: technicians in sealed suits inspect a lander under '
         'violet sterilising light, and behind a long window a red planet hangs in space. White, pale green and '
         'violet.')

B(key='HZ_GRAVITY_TRACTOR', kind='build', name='The Gravity Tractor', tech='TECH_PLANETARY_DEFENSES',
  adv='ADVISOR_MILITARY', sound='AS2D_BUILD_SPACEWAY',
  eff=[('iHappiness', 3), ('iHealth', 2), ('iGlobalHappiness', 1), ('YieldChanges', yields(0, 30)),
       ('CommerceChanges', commerce(40, 70))],
  flav=[('MILITARY', 3), ('SCIENCE', 5), ('GROWTH', 3)],
  summary='+3 happiness, +2 health, +1 happiness in every city, +30 production, +40 gold, +70 research',
  pedia="To push an asteroid off a collision course, a spacecraft need not touch it. In November 2005 the astronauts "
        "Edward Lu and Stanley Love showed in Nature that a spacecraft of about twenty tonnes, hovering a short "
        "distance from an asteroid with its engines tilted so that their exhaust "
        "misses the rock, pulls the asteroid toward itself by gravity alone. Over a year or more the tiny tug "
        "changes the asteroid's orbit enough to make a threatened impact miss, however the rock is built and "
        "however fast it spins. The Gravity Tractor is the fleet that keeps that watch: heavy, patient craft on "
        "call to stand beside any dangerous rock for as long as it takes, a guard that gives every city one less "
        "fear.",
  strategy="A shield for every world: happiness in every city, with research and production here.",
  icon='A heavy spacecraft hovering beside a large grey asteroid, two angled engine plumes pointing away from the '
       'rock, a thin arrow bending the asteroid\'s path. Grey, orange and blue.',
  splash='A massive spacecraft hangs a short way off a huge cratered asteroid, its engine plumes angled away so '
         'they miss the rock; a faint line shows the asteroid\'s path bending away from a blue Earth in the '
         'distance. Grey, blue and orange.')

B(key='HZ_PROJECT_ORION', kind='build', name='Project Orion', tech='TECH_NUCLEAR_PULSE_PROPULSION',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
  eff=[('iHappiness', 3), ('YieldChanges', yields(0, 60)), ('YieldModifiers', yields(0, 10)),
       ('CommerceChanges', commerce(40, 90, 20))],
  gp=(GE, 3), flav=[('PRODUCTION', 7), ('SCIENCE', 4)],
  summary='+60 production, +10 percent production, +90 research, +40 gold, +20 culture, +3 happiness, 3 Great '
          'Engineer points',
  pedia="In 1958 a small team in San Diego led by the physicist Ted Taylor, with Freeman Dyson among its members, "
        "began to design a spaceship driven by a series of small nuclear explosions behind a massive pusher plate "
        "and shock absorbers, an idea that Stanislaw Ulam and Cornelius Everett had analysed in 1955. Paid for "
        "first by the Advanced Research Projects Agency and later by the Air Force, Project Orion flew "
        "conventional-explosive models at Point Loma in 1959 and planned ships of thousands of tonnes for Mars and "
        "Saturn. The Partial Test Ban Treaty of 1963, which forbade nuclear explosions in space, ended its hopes, and "
        "the work stopped in the middle of the decade. Project Orion is its rebirth far from any world, under treaty and inspection: "
        "the heaviest ships ever built, launched from deep space.",
  strategy="Enormous lift for the outer Solar System: a great production and research wonder with Great "
           "Engineers.",
  icon='A tall ship standing upright on a huge round pusher plate at its base, a bright flash below the plate. White, grey and '
       'orange.',
  splash='A vast ship with a round pusher plate and great shock absorbers rides a brilliant flash far out in deep '
         'space, long after leaving any planet; the ringed Saturn hangs ahead and an inspection craft keeps '
         'station alongside. White, steel grey and fiery orange.')

# ------------------------------------------------------------------ STELLAR
B(key='HZ_SUPER_GREENHOUSE_WORKS', kind='build', name='The Super-Greenhouse Works', tech='TECH_PLANETARY_TERRAFORMING',
  cats=MARTIAN, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_FACTORY',
  eff=[('iHappiness', 4), ('iHealth', 6), ('iGlobalHealth', 1), ('YieldChanges', yields(0, 60)),
       ('CommerceChanges', commerce(0, 100, 40))],
  flav=[('GROWTH', 7), ('PRODUCTION', 4)],
  summary='+6 health, +4 happiness, +1 health in every city, +60 production, +100 research, +40 culture',
  pedia="Mars is cold because its thin air holds little heat, and one way to warm it is to give the air gases that "
        "trap heat thousands of times better than carbon dioxide. In 1984 James Lovelock and Michael Allaby "
        "imagined warming Mars with chlorofluorocarbons. In 2001 a team at the California Institute of Technology "
        "and Purdue University led by M. F. Gerstell proposed in the Proceedings of the National Academy of "
        "Sciences a mix of fluorine compounds that do not harm ozone, and later studies calculated how much of such "
        "a mix would start the warming that frees the carbon dioxide frozen in the Martian ground and poles. The Super-Greenhouse Works are those "
        "factories, fed from Martian rock and air, breathing a slow warmth into a whole planet.",
  strategy="Warming a planet: health and happiness here, health in every city, research and production. Build it "
           "in a Martian city.",
  icon='A tall factory chimney on a red plain releasing a faint shimmering gas that spreads into a slightly bluer '
       'sky. Rust red, white and pale blue.',
  splash='A row of tall factory towers on the red plains of Mars breathes out faint shimmering plumes; the sky '
         'above is turning from pink to a thin blue, frost is melting from the rocks, and a domed city lies in the '
         'valley below. Rust red, pale blue and silver.')

B(key='HZ_MOON_TREE_GROVE', cls='NW', kind='inst', name='The Moon Tree Grove', tech='TECH_HZ_LIVING_HERITAGE',
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_ARBORETUM',
  eff=[('iHappiness', 4), ('iHealth', 3), ('CommerceChanges', commerce(20, 0, 80)),
       ('PropertyManipulators', props([(TOUR, 20)]))],
  flav=[('CULTURE', 6), ('GROWTH', 3)],
  summary='National Wonder: +4 happiness, +3 health, +20 gold, +80 culture, +20 tourism',
  pedia="In January 1971 Stuart Roosa, command module pilot of Apollo 14 and a former smokejumper of the United "
        "States Forest Service, carried between four and five hundred tree seeds to the Moon and back in his "
        "personal kit: loblolly pine, sycamore, sweetgum, redwood and Douglas fir. Forest Service scientists grew "
        "them, and most of the seedlings were planted in 1976 for the bicentennial of the United States, at "
        "schools, parks and capitols; many were later lost track of. The Moon Tree Grove is a nation's living "
        "memorial to that journey: cuttings and seeds of the surviving Moon trees, grown in the parkland of a great "
        "habitat.",
  strategy="A living memorial: culture, happiness and health in one city. Build it where culture is wanted.",
  icon='A young broad-leaved tree growing on a grassy rise inside a curved habitat window, a small crescent Moon '
       'beyond. Green, silver and sky blue.',
  splash='A sunny grove of tall pines, sycamores and redwoods in the parkland of a cylinder habitat, the land '
         'curving up into the sky; a family stands at a small plaque under the oldest tree, and through the long '
         'window the Moon hangs in space. Green, gold and blue.')

B(key='HZ_EARTH_RING', kind='build', name='The Earth Ring', tech='TECH_HZ_PLANETARY_SUNSHADES', mega=1.25,
  cats=NEAR, adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
  eff=[('iHappiness', 4), ('iHealth', 4), ('iGlobalHappiness', 1), ('iGlobalHealth', 1),
       ('YieldChanges', yields(0, 40)), ('CommerceChanges', commerce(80, 100))],
  flav=[('GROWTH', 6), ('GOLD', 4), ('SCIENCE', 3)],
  summary='megastructure (1.25 x rule_WW): +4 happiness, +4 health, +1 happiness and +1 health in every city, '
          '+40 production, +80 gold, +100 research',
  pedia="Saturn wears rings; the Earth could too. In a paper in Acta Astronautica in 2006 the engineer Jerome "
        "Pearson and his colleagues proposed an artificial ring around the Earth's equator, either of fine "
        "particles or of controlled spacecraft, that would shade mainly the tropics. By their reckoning, cutting "
        "the sunlight that reaches the Earth by about 1.6 parts in a hundred would undo a warming of 1.75 "
        "degrees, and a ring of steered spacecraft, at hundreds of billions of dollars, would cost a small part of "
        "a ring of dust; the dust version would also have lit the nights and threatened satellites. The Earth Ring "
        "is the steered kind, built in the Stellar era from lunar and asteroid metal: a thin bright band across "
        "the sky of the old home world, tuned season by season.",
  strategy="A shade for the home world: happiness and health in every city, with research and gold here. Build it "
           "in a near-Earth habitat.",
  icon='The blue Earth seen at an angle, circled by a thin bright ring that casts a narrow shadow band across the '
       'tropics. Blue, white and gold.',
  splash='The Earth from high orbit, encircled by a thin shining ring of countless small mirrored craft; its shadow '
         'falls as a soft band across the tropics, and a cylinder habitat in the foreground holds the ring\'s '
         'control halls. Blue, white and gold.')

B(key='HZ_MOON_MUSEUM', kind='inst', name='The Moon Museum', tech='TECH_CULTURAL_EVOLUTION',
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM',
  eff=[('iHappiness', 5), ('CommerceChanges', commerce(40, 0, 160)), ('CommercePerPopChanges', commerce(0, 0, 50)),
       ('PropertyManipulators', props([(TOUR, 40)]))],
  gp=(GA, 4), flav=[('CULTURE', 8), ('GOLD', 2)],
  summary='+5 happiness, +40 gold, +160 culture, +0.5 culture per citizen (per-citizen commerce 1 of 2), +40 '
          'tourism, 4 Great Artist points',
  pedia="In 1969 the sculptor Forrest Myers asked six artists, among them Andy Warhol, Robert Rauschenberg, Claes "
        "Oldenburg and John Chamberlain, for one small drawing each, and engineers at Bell Telephone Laboratories "
        "etched the six onto a ceramic wafer about the size of a thumbnail. NASA never approved it; Myers said that "
        "an engineer fixed a copy to a leg of the Apollo 12 lunar module Intrepid, and he made it public in The New "
        "York Times on 22 November 1969, while the crew was flying home. Whether the wafer is really on the Moon "
        "has never been confirmed. The Moon Museum of the Stellar era keeps the copies, and the art made since "
        "for space and in it: sculpture shaped in free fall, paintings of seven worlds, music written for the "
        "light-lag between them.",
  strategy="The great gallery of the spacefaring age: a large culture wonder whose culture grows with the city. "
           "Build it in a big habitat.",
  icon='A tiny square ceramic chip with six small doodles on it, held between two gloved fingers against a grey '
       'Moon. White, grey and black.',
  splash='A great museum hall in a habitat, its galleries rising in rings around a central void: sculptures float '
         'in free fall, paintings of many worlds line the walls, and in a lit case at the centre lies a tiny '
         'ceramic chip with six drawings. Ivory, black and gold.')

B(key='HZ_PANSPERMIA_SAILS', kind='build', name='The Panspermia Sails', tech='TECH_HZ_EMBRYO_COLONIZATION',
  adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
  eff=[('iHappiness', 4), ('iHealth', 4), ('YieldChanges', yields(0, 40)),
       ('CommerceChanges', commerce(0, 140, 60)), ('CommerceModifiers', commerce(0, 10))],
  gp=(GS, 3), flav=[('SCIENCE', 7), ('CULTURE', 3)],
  summary='+140 research, +10 percent research, +60 culture, +40 production, +4 happiness, +4 health, 3 Great '
          'Scientist points',
  pedia="In 1979 the chemist Michael Mautner and the physicist Gregory Matloff published in the Journal of the "
        "British Interplanetary Society a technical and ethical study of seeding other planetary systems with "
        "life: hardy microbes packed in capsules, sent by thin solar sails, slowed at the far end by starlight and "
        "by drag in dusty young systems, and captured by planets that might one day carry life of their own. "
        "Mautner later argued for aiming at young systems and star-forming clouds, where no native life could yet "
        "be harmed; the plan is still disputed. The Panspermia Sails are the laboratories and the launching "
        "ground of that mission, which no one living will see arrive: a gift of Earth's oldest inheritance, cast "
        "outward to stars that may never answer.",
  strategy="Seeding the Galaxy with life: a large research wonder with culture, health and happiness.",
  icon='A cluster of tiny capsules on gossamer sails drifting away from a bright Sun toward a faint glowing nebula. '
       'Gold, teal and deep violet.',
  splash='A cloud of countless tiny sails, each carrying a glinting capsule, streams away from the Sun on beams of '
         'light toward a distant glowing star-forming cloud; a laboratory ring in the foreground releases another '
         'swarm. Gold, teal and deep violet.')

B(key='HZ_PHOTON_ROCKET', kind='build', name='S&#228;nger\'s Photon Rocket', tech='TECH_ANTIMATTER_ROCKETS',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
  eff=[('iHappiness', 4), ('YieldChanges', yields(0, 80)), ('YieldModifiers', yields(0, 10)),
       ('CommerceChanges', commerce(60, 140))],
  gp=(GE, 4), flav=[('PRODUCTION', 6), ('SCIENCE', 5)],
  summary='+80 production, +10 percent production, +140 research, +60 gold, +4 happiness, 4 Great Engineer points',
  pedia="In the 1950s the Austrian engineer Eugen S&#228;nger, who had designed rocket planes in the 1930s, "
        "published his theory of the photon rocket: a ship that annihilates matter with antimatter and throws the "
        "light out of a great mirror behind it, the fastest exhaust that physics allows. The idea had a flaw: the "
        "gamma rays of annihilation pass through any known mirror. Later designs let the charged particles of "
        "proton-antiproton annihilation carry the thrust instead, steered out of a magnetic nozzle. The yard of "
        "the Stellar era builds engines of that later kind, but it kept S&#228;nger's name and his picture of a "
        "ship riding its own light; its antimatter comes from the swarm's great collectors near the Sun, and its "
        "ships cross the Solar System in weeks.",
  strategy="The fastest engines of the age: a great production and research wonder with Great Engineers.",
  icon='A slender needle-like ship lying horizontally, seen side-on, a wide bowl-shaped mirror at its stern from '
       'which a brilliant white beam pours out sideways. '
       'White, silver and pale violet.',
  splash='A slender, needle-like ship with a vast concave mirror at its stern accelerates away from a habitat yard, '
         'a pure white beam of light pouring from the mirror into the dark; the Sun blazes far behind. White, '
         'silver and deep blue.')

B(key='HZ_CIRCUMLUNAR_COLLIDER', kind='build', name='The Circumlunar Collider', tech='TECH_PICOTECHNOLOGY',
  cats=LUNAR, adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
  eff=[('iHappiness', 5), ('YieldChanges', yields(0, 40)), ('CommerceChanges', commerce(0, 220, 40)),
       ('CommerceModifiers', commerce(0, 10)), ('SpecialistCounts', specialists([(SCI, 3)]))],
  gp=(GS, 4), flav=[('SCIENCE', 9)],
  summary='+220 research, +10 percent research, +40 culture, +40 production, +5 happiness, 3 Scientist slots, 4 '
          'Great Scientist points',
  pedia="A particle collider is limited by its size and by the strength of its magnets, and the largest planned on "
        "Earth are about a hundred kilometres around. In 2021 the physicists James Beacham and Frank Zimmermann "
        "proposed, in a paper printed in the New Journal of Physics in 2022, a collider that rings the whole Moon, about 11,000 kilometres "
        "around, where vacuum is free, there are no earthquakes, and the lunar night is cold enough for "
        "high-temperature superconducting magnets. With magnets of twenty tesla its protons would collide at "
        "about fourteen peta-electronvolts, a thousand times the energy of the Large Hadron Collider, and they saw "
        "it as a step toward a still larger machine somewhere in the Solar System. The Circumlunar Collider is "
        "that ring, a thin line drawn once around a world.",
  strategy="The greatest experiment of the age: a very large research wonder for a lunar city.",
  icon='The grey Moon circled by a single thin glowing line around its middle, two small bright points meeting on '
       'it. Grey, white and electric blue.',
  splash='The Moon seen from orbit at lunar night, a single thin luminous line running all the way around it over '
         'plains and crater rims; at one point the line flares where two beams meet, and a domed laboratory '
         'stands beside it. Charcoal, silver and electric blue.')

B(key='HZ_PLANETARY_GAZETTEER', cls='NW', kind='inst', name='The Planetary Gazetteer', tech='TECH_ASTROANTHROPOLOGY',
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_LIBRARY',
  eff=[('iHappiness', 3), ('CommerceChanges', commerce(20, 50, 90))],
  gp=(GA, 3), flav=[('CULTURE', 7), ('SCIENCE', 2)],
  summary='National Wonder: +3 happiness, +20 gold, +50 research, +90 culture, 3 Great Artist points',
  pedia="Every crater, mountain and plain on another world needs a name. A working group of the International "
        "Astronomical Union gives them, and the United States Geological Survey keeps the Gazetteer of "
        "Planetary Nomenclature. Each world has its theme: on Venus nearly every feature honours a woman or a "
        "goddess, the craters of Mercury are named for artists, musicians and writers, the volcanoes of Io for gods "
        "of fire and thunder, the large craters of Mars for scientists and the small ones for towns of the Earth. "
        "The Planetary Gazetteer is a spacefaring nation's office of names, keeping the atlas in which a "
        "people's memory is written onto seven worlds.",
  strategy="Names for every place a people settles: culture, research and Great Artists in one city.",
  icon='An open atlas showing a cratered planet with small labels and a quill pen resting on it. Parchment, brown '
       'and blue.',
  splash='A great domed reading room in a habitat: globes of the Moon, Mars, Venus and the icy moons stand in a '
         'ring, scholars at long tables write names onto large maps, and a projected planet turns overhead with '
         'its features glowing as they are named. Parchment, walnut and deep blue.')


# ====================================================================================== EMIT
def esc(s):
    """keep numeric entities (&#228;), turn any other ampersand into 'and'"""
    return re.sub(r'&(?!#\d+;)', 'and', s)


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    ww = e['cls'] == 'WW'
    L_ = [('Type', t), ('iMaxGlobalInstances', 1) if ww else ('iMaxPlayerInstances', 1),
          ('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]),
          ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t),
          ('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('fVisibilityPriority', 1), ('PrereqTech', tech_of(e))]
    if ww:
        L_ += [('iCost', building_cost(e)), ('iCostSizeModifier', 2), ('iCostCountModifier', 0),
               ('iCostMaterialsModifier', 1), ('iCostComplexityModifier', 3), ('iHurryCostModifier', 10000)]
    else:
        L_ += [('iCost', building_cost(e)), ('iCostSizeModifier', 1), ('iCostCountModifier', 0),
               ('iCostMaterialsModifier', 0), ('iCostComplexityModifier', 1), ('iHurryCostModifier', 10000)]
    L_ += e['eff']
    if e['gp']:
        L_ += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if ww:
        L_ += [('iAsset', 20), ('ConstructSound', e['sound']), ('Flavors', flavors(e['flav'])),
               ('iConquestProb', 100), ('bNukeImmune', 1)]
    else:
        L_ += [('iAsset', 10), ('ConstructSound', e['sound']), ('Flavors', flavors(e['flav'])),
               ('bNeverCapture', 1)]
    out = ['\t\t<BuildingInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    return out


def plain(s):
    return re.sub(r'&#\d+;', 'a', s)


def main():
    seen = set()
    for e in SPEC:
        t = tech_of(e)
        if era_of(t) not in ('Nanotech', 'Transhuman', 'Stellar'):
            sys.exit('not a late technology: %s (%s)' % (t, e['key']))
        if t in seen:
            sys.exit('two wonders on %s' % t)
        seen.add(t)
        for s in (e['name'], e['pedia'], e['strategy'], e['icon'], e['splash'], e['summary']):
            bad = [ch for ch in plain(s) if ord(ch) > 126 or ch in '%<>&']
            if bad:
                sys.exit('bad characters %r in %s' % (bad, e['key']))
    gen = 'Generated by HorizonsDev/staging/PH/_work/gen_ph.py - do not edit by hand.'
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch PH (round 11 "Grandeur", wonders of the Solar System): %d World Wonders and '
           '%d National Wonders. %s -->' % (sum(1 for e in SPEC if e['cls'] == 'WW'),
                                             sum(1 for e in SPEC if e['cls'] == 'NW'), gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(PH, 'Modules', 'Horizons', 'Horizons_PH_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(PH, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PH_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        nm = plain(e['name']).replace("Sanger", "Saenger")
        art.append('\t'.join((i, 'icon', nm, e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; '
                                                          'no text.')))
        art.append('\t'.join((i, 'splash', nm, e['splash'] + (' World Wonder' if e['cls'] == 'WW' else
                                                               ' National Wonder') + ' splash; no readable text.')))
    write(os.path.join(PH, 'art_PH.tsv'), '\n'.join(art) + '\n')

    tab = ['# Batch PH - what the generator wrote (table)', '',
           '| Type | name | class | kind | technology | era | cost col (source) | cost | categories | effect |',
           '|---|---|---|---|---|---|---|---|---|---|']
    order = sorted(SPEC, key=lambda e: cost_col_of(tech_of(e))[0])
    for e in order:
        cc, src = cost_col_of(tech_of(e))
        tab.append('| BUILDING_%s | %s | %s | %s | %s | %s | %d (%s) | %d | %s | %s |' % (
            e['key'], plain(e['name']), e['cls'], e['kind'], tech_of(e), era_of(tech_of(e)), cc, src,
            building_cost(e), '+'.join(c.replace('MAPCATEGORY_', '') for c in e['cats']), e['summary']))
    write(os.path.join(HERE, 'table_ph.md'), '\n'.join(tab) + '\n')

    nww = sum(1 for e in SPEC if e['cls'] == 'WW')
    print('written: %d buildings (%d World Wonders, %d National Wonders), %d text entries, %d art rows'
          % (len(SPEC), nww, len(SPEC) - nww, len(text_entries()), len(art) - 1))
    for e in order:
        cc, src = cost_col_of(tech_of(e))
        print('  %3d %-12s %-2s %-34s %-36s %6d %3d words' % (cc, src, e['cls'], e['key'], tech_of(e),
                                                            building_cost(e), len(e['pedia'].split())))
    for t in sorted(set(PROVISIONAL)):
        print('PROVISIONAL: %s' % t)


if __name__ == '__main__':
    main()
