# -*- coding: utf-8 -*-
"""make_tables_r15.py - writes the round-15 plan tables from the data below and from the dry-run weave copy.
Writes ONLY inside content\\r15:  plan\\ships_r15.tsv, plan\\techs_r15.tsv, plan\\items_r15.tsv, plan\\events_r15.tsv,
BATCHES_R15.tsv.   python make_tables_r15.py      (Python 3.11)
The numbers of the ledger (YEARS_PER_TURN and the stage years) are the ones PYTHON_SPEC_R15.md names; change them here
and there together."""
import csv, math, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.normpath(os.path.join(HERE, '..'))
R15 = os.path.normpath(os.path.join(PLAN, '..'))
WV = os.path.join(HERE, 'wv', 'r14x')

# ------------------------------------------------------------------------------------------------ the ledger's numbers
SPEEDS = [('ULTRAFAST', 25), ('BLITZ', 50), ('NORMAL', 100), ('LONG', 200), ('EPIC', 300), ('MARATHON', 400),
          ('SNAIL', 600), ('EONS', 800), ('ETERNITY', 1000)]
YEARS_PER_TURN = 10            # at Normal speed (speed percent 100)
STAGE_YEARS = [0, 80, 200, 350]   # landfall, foothold, settlement, daughter world: colony years after arrival


def turns(years, pct, least=1):
    return max(least, int(math.ceil(years * pct / (YEARS_PER_TURN * 100.0) - 1e-9)))


def stage_turns(pct):
    out = [0]
    for y in STAGE_YEARS[1:]:
        out.append(max(out[-1] + 2, turns(y, pct)))
    return out


# key, star, kind, ly, years, citizens, tech, live column of the tech, study behind the ship (as the live text names
# it), what is known at the star today (status as in r14\research\INTERSTELLAR_OPTIONS.md section 4), star class
SHIPS = [
    ('ALPHA_CENTAURI', 'Alpha Centauri', 'worldship', 4.37, 250, 20, 'TECH_HZ_GENERATION_SHIPS', 178,
     'Goddard, "The Ultimate Migration" (1918)',
     'A and B: no confirmed planet (JWST candidate at A, August 2024, not seen again in 2025). Proxima: b confirmed (2016), d confirmed (2025), c disputed', 'G2 + K1 pair'),
    ('BARNARDS_STAR', "Barnard's Star", 'worldship', 5.96, 300, 24, 'TECH_HZ_GENERATION_SHIPS', 178,
     'the target star of Project Daedalus (British Interplanetary Society, 1973-78)',
     'four planets smaller than Earth confirmed (2024, March 2025), all hotter than the temperate zone', 'red dwarf'),
    ('EPSILON_ERIDANI', 'Epsilon Eridani', 'worldship', 10.5, 420, 28, 'TECH_COSMIC_PERSPECTIVE', 179,
     'Shepherd, "Interstellar Flight" (JBIS, 1952)',
     'b, a giant of about Jupiter\'s mass, regarded as confirmed; belts of debris', 'young K2 star'),
    ('ROSS_128', 'Ross 128', 'worldship', 11.0, 440, 32, 'TECH_ACNP_PROPULSION', 182,
     'Bernal, "The World, the Flesh and the Devil" (1929)',
     'b confirmed (2017), at least 1.4 Earth masses, 9.9-day year', 'quiet red dwarf'),
    ('TAU_CETI', 'Tau Ceti', 'worldship', 11.9, 400, 36, 'TECH_ANTIMATTER_ROCKETS', 183,
     'Bond and Martin, "World Ships" (JBIS, 1984)',
     'no unambiguous planet: candidate planets only; about ten times the Sun\'s dust', 'G8 star'),
    ('TEEGARDENS_STAR', "Teegarden's Star", 'worldship', 12.5, 420, 40, 'TECH_ASTROENGINEERING', 184,
     'Chrysalis, first prize of the Project Hyperion design competition (2025)',
     'at least three planets (2019, 2024), b and c of about Earth\'s mass in or near the temperate zone', 'red dwarf'),
    ('LALANDE_21185', 'Lalande 21185', 'seedship', 8.3, 200, 10, 'TECH_HZ_EMBRYO_COLONIZATION', 179,
     'Crowl, Hunt and Hein, embryo space colonisation (JBIS, 2012)',
     'two planets confirmed and one candidate', 'red dwarf'),
    ('GLIESE_1061', 'Gliese 1061', 'seedship', 12.0, 280, 12, 'TECH_HZ_INTERSTELLAR_DECELERATION', 179,
     'as Lalande 21185; braking by magnetic sail (Zubrin and Andrews, 1991)',
     'three planets confirmed (2019), d in the temperate zone', 'red dwarf'),
    ('LUYTENS_STAR', "Luyten's Star", 'seedship', 12.3, 290, 12, 'TECH_ECOSYNTHESIS', 183,
     'as Lalande 21185',
     'two planets confirmed (2017), b at the inner edge of the temperate zone; two candidates', 'red dwarf'),
    ('WOLF_1061', 'Wolf 1061', 'seedship', 14.1, 340, 14, 'TECH_PLANET_ENGINEERING', 183,
     'as Lalande 21185',
     'three planets confirmed (2015), c near the inner edge of the temperate zone', 'red dwarf'),
    ('GLIESE_1002', 'Gliese 1002', 'seedship', 15.8, 380, 16, 'TECH_ARTIFICIAL_PLANETS', 184,
     'as Lalande 21185',
     'two planets of about Earth\'s mass confirmed (2022), both in the temperate zone', 'quiet red dwarf'),
    ('TRAPPIST_1', 'TRAPPIST-1', 'seedship', 40.7, 970, 18, 'TECH_STELLAR_COMPUTING', 185,
     'as Lalande 21185',
     'seven planets of about Earth\'s size confirmed (2016-17); the inner two show no thick atmosphere (JWST, 2023)', 'ultracool red dwarf'),
]
HALL = {'ALPHA_CENTAURI': 'BUILDING_HZ_DEPARTURE_ALPHA_CENTAURI', 'BARNARDS_STAR': 'BUILDING_HZ_DEPARTURE_BARNARDS_STAR',
        'EPSILON_ERIDANI': 'BUILDING_HZ_DEPARTURE_EPSILON_ERIDANI', 'ROSS_128': 'BUILDING_HZ_DEPARTURE_ROSS_128',
        'TAU_CETI': 'BUILDING_HZ_DEPARTURE_TAU_CETI', 'TEEGARDENS_STAR': 'BUILDING_HZ_DEPARTURE_TEEGARDENS_STAR',
        'LALANDE_21185': 'BUILDING_HZ_DEPARTURE_LALANDE_21185', 'GLIESE_1061': 'BUILDING_HZ_DEPARTURE_GLIESE_1061',
        'LUYTENS_STAR': 'BUILDING_HZ_DEPARTURE_LUYTENS_STAR', 'WOLF_1061': 'BUILDING_HZ_DEPARTURE_WOLF_1061',
        'GLIESE_1002': 'BUILDING_HZ_DEPARTURE_GLIESE_1002', 'TRAPPIST_1': 'BUILDING_HZ_DEPARTURE_TRAPPIST_1'}


def write(path, header, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(header)
        for r in rows:
            w.writerow(r)
    print('wrote %s (%d rows)' % (os.path.relpath(path, R15), len(rows)))


# ------------------------------------------------------------------------------------------------ ships
def ships():
    hdr = ['key', 'star', 'kind', 'unit', 'departure_hall', 'tech', 'tech_col', 'ly', 'years_published', 'cruise_c',
           'citizens', 'study', 'known_today', 'star_class']
    hdr += ['T_' + n for n, p in SPEEDS]
    hdr += ['delay_' + n for n, p in SPEEDS]
    hdr += ['normal_news_landfall', 'normal_news_foothold', 'normal_news_settlement', 'normal_news_daughter_world',
            'snail_news_landfall', 'snail_news_daughter_world']
    rows = []
    for key, star, kind, ly, years, cit, tech, col, study, known, cls in SHIPS:
        unit = 'UNIT_HZ_%s_%s' % (kind.upper(), key)
        r = [key, star, kind, unit, HALL[key], tech, col, ly, years, '%.4f' % (ly / years), cit, study, known, cls]
        r += [turns(years, p, 2) for n, p in SPEEDS]
        r += [turns(ly, p) for n, p in SPEEDS]
        st = stage_turns(100)
        r += [turns(years, 100, 2) + s + turns(ly, 100) for s in st]
        st6 = stage_turns(600)
        r += [turns(years, 600, 2) + st6[0] + turns(ly, 600), turns(years, 600, 2) + st6[3] + turns(ly, 600)]
        rows.append(r)
    write(os.path.join(PLAN, 'ships_r15.tsv'), hdr, rows)
    rows2 = [['stage offsets in turns after arrival (landfall, foothold, settlement, daughter world)'] +
             [''] * 13 + ['/'.join(str(x) for x in stage_turns(p)) for n, p in SPEEDS]]
    return rows2


# ------------------------------------------------------------------------------------------------ technologies
TECH_EXTRA = {   # name: (unlocks, anchor, why it is not one of the 36 live interstellar technologies)
    'Mission Autonomy': ('Flight Autonomy Testbed; Project Lyra (wonder); AI launch rule reads nothing from it',
                         'Remote Agent Experiment on Deep Space 1 (17-21 May 1999): the first on-board planner to command a spacecraft; terrain-relative landing (Mars 2020, February 2021)',
                         'no live technology is about on-board decision making; Swarm Orchestration (177) is about fleets, Self-Replicating Machines (170) about factories'),
    'Delay-Tolerant Networking': ('Custody Relay Node; Long Watch Receiver (national wonder)',
                                  'Bundle Protocol: RFC 4838 (2007), RFC 5050 (2007), RFC 9171 (2022); first deep-space test on the EPOXI spacecraft (2008); in service on the space station since 2016',
                                  'Interstellar Laser Links (177) is the beam; this is the protocol that keeps a message through years of silence. The live building Bundle Relay Station names the idea but no technology does'),
    'Local Interstellar Medium': ('Heliopause Observatory; Interstellar Mapping and Acceleration Probe (wonder)',
                                  'IBEX ribbon (2009); Voyager 1 beyond the heliopause (25 August 2012), Voyager 2 (5 November 2018); the Local Interstellar Cloud and the G cloud towards Alpha Centauri; IMAP launched 24 September 2025',
                                  'Interstellar Precursors (169) is the probes; this is the science of what lies between the stars - the gas a magnetic sail brakes against and the dust a shield meets'),
    'Interstellar Dust Shielding': ('Hypervelocity Dust Range; Project Hyperion (wonder)',
                                    'the 50-tonne beryllium erosion shield and the dust-cloud "bug" of Project Daedalus (BIS, 1978); dust accelerators (Heidelberg; Boulder, 2011)',
                                    'Advanced Shielding (166, core) is radiation and armour; no live technology treats erosion at interstellar speed'),
    'Atmospheric Biosignatures': ('Earthshine Observatory; Large Interferometer for Exoplanets (wonder); story The Quiet Air',
                                  'Lovelock (Nature, 1965); Sagan and others, "A search for life on Earth from the Galileo spacecraft" (Nature, 1993); the vegetation red edge in earthshine (2002). No biosignature has been confirmed on any world to date',
                                  'Exo-Earth Imaging (156) and Hypertelescopes (182) take the picture; none reads the air for life. The live building Biosignature Laboratory has no technology of its own'),
    'Exocartography': ('Light Curve Works; Exo-Earth Imager (wonder); Atlas of the Daughter Worlds (project)',
                       'the first map of an exoplanet (HD 189733 b, Knutson and others, Nature 2007); Earth mapped from the changing light of one pixel by the EPOXI mission (Cowan and others, 2009); spin-orbit tomography (Kawahara and Fujii, 2010)',
                       'Planet Scouting / Planet Scanning (core, 181 / 183) are game abstractions without a real anchor; no live technology is light-curve mapping'),
    'Wait Calculation': ('Wait Calculation Bureau (national wonder); story The Wait Calculation',
                         'Kennedy, "Interstellar travel: the wait calculation and the incentive trap of progress" (JBIS 59, 2006)',
                         'Millennial Institutions (179) and Deep-Time Engineering (180) are about lasting; none is about when to start'),
    'Deep-Space Parallax': ('Parallax Baseline Station; story The Two Skies',
                            'New Horizons parallax of Proxima Centauri and Wolf 359 from 47 AU (22-23 April 2020; Lauer and others, 2020): the first stellar parallax measured between two places instead of two seasons',
                            'Pulsar Navigation (160) finds the ship; this measures the stars. Gravitational Lensing (180) is a telescope, not a baseline'),
    'Red Dwarf Habitability': ('Terminator Climate Laboratory; story The Flare',
                               'Joshi, Haberle and Reynolds (Icarus, 1997): a thick atmosphere keeps a tidally locked world from freezing out; the Proxima superflare of 18 March 2016 (Howard and others, 2018); the THAI model comparison for TRAPPIST-1 e (2020-22)',
                               'ten of the twelve target stars are red dwarfs and no live technology is about living beside one; Engineered Radioresistance (183) hardens people, not worlds'),
}


def techs():
    plan = list(csv.DictReader(open(os.path.join(WV, 'TECH_PLAN_R14.tsv'), encoding='utf-8'), delimiter='\t'))
    names = {r['type']: r['name'] for r in plan}
    for r in csv.DictReader(open(os.path.join(WV, 'weave', 'changes_existing.tsv'), encoding='utf-8'), delimiter='\t'):
        names.setdefault(r['type'], r['name'])
    for r in csv.DictReader(open(os.path.join(HERE, 'late_techs.tsv'), encoding='utf-8'), delimiter='\t'):
        names.setdefault(r['type'], r['name'])
    try:
        for r in csv.DictReader(open(os.path.join(HERE, 'names_live_r15.tsv'), encoding='utf-8'), delimiter='\t'):
            m = re.match(r'TXT_KEY_(TECH_[A-Z0-9_]+)$', r['tag'])
            if m:
                names.setdefault(m.group(1), r['name'])
    except OSError:
        pass
    pruned = {}
    for r in csv.DictReader(open(os.path.join(WV, 'weave', 'pruned_ands_r14.tsv'), encoding='utf-8'), delimiter='\t'):
        pruned.setdefault(r['type'], []).append('%s (implied by %s)' % (r['pruned_name'], r['implied_by_name']))
    hdr = ['thread', 'type', 'name', 'era', 'x_new', 'y', 'cost', 'cost_col', 'col_live', 'cell', 'or', 'and',
           'required_by', 'or_name', 'and_names', 'and_implied_no_icon', 'weave_edge', 'why', 'unlocks', 'anchor',
           'not_among_the_live_36', 'status']
    rows = []
    nm = lambda ts: '; '.join(names.get(t, t) for t in ts.split()) if ts else ''
    for r in plan:
        if r['thread'] != 'LT':
            continue
        edge = []
        for d in r['required_by'].split():
            t, form = d.rsplit(':', 1)
            if t in names and any(p['type'] == t and p['thread'] == 'LT' for p in plan):
                edge.append('%s (round 15) requires it' % names[t])
            elif t.startswith('TECH_HZ_'):
                edge.append('%s (installed pack technology) gets it as a further AND' % names.get(t, t))
            else:
                edge.append('%s (core) gets it as a further AND' % names.get(t, t))
        ex = TECH_EXTRA[r['name']]
        rows.append(['LT', r['type'], r['name'], r['era'], r['x_new'], r['y'], r['cost'], r['cost_col'], r['x_new'],
                     'free cell, no arrow through it', r['or'], r['and'], r['required_by'], nm(r['or']), nm(r['and']),
                     '; '.join(pruned.get(r['type'], [])), '; '.join(edge), r['note'], ex[0], ex[1], ex[2],
                     'planned; dry-run weave 0 violations'])
    rows.sort(key=lambda r: (int(r[4]), int(r[5])))
    write(os.path.join(PLAN, 'techs_r15.tsv'), hdr, rows)


# ------------------------------------------------------------------------------------------------ items
# batch, type, name, kind, tech, live column, gate, effect in one line, read by Python?, anchor, picture
ITEMS = [
    ('LH', 'BUILDING_HZ_LV_AUTONOMY_TESTBED', 'Flight Autonomy Testbed', 'building', 'TECH_HZ_MISSION_AUTONOMY', 171,
     'any city', 'research in the city; a little espionage defence (software that is proven)', '',
     'Remote Agent Experiment, Deep Space 1 (May 1999)', 'button'),
    ('LH', 'BUILDING_HZ_LV_CUSTODY_RELAY', 'Custody Relay Node', 'building', 'TECH_HZ_DELAY_TOLERANT_NETWORKING', 172,
     'any city', 'culture and a little research in the city', '',
     'custody transfer of the Bundle Protocol (RFC 5050, 2007); relay tests through the space station (2016-)', 'button'),
    ('LH', 'BUILDING_HZ_LV_DUST_RANGE', 'Hypervelocity Dust Range', 'building', 'TECH_HZ_INTERSTELLAR_DUST_SHIELDING', 173,
     'any city', 'research and production in the city', '',
     'dust accelerators: Max Planck Institute for Nuclear Physics, Heidelberg; the IMPACT accelerator, Boulder (2011)', 'button'),
    ('LH', 'BUILDING_HZ_LV_HELIOPAUSE_OBSERVATORY', 'Heliopause Observatory', 'building', 'TECH_HZ_LOCAL_INTERSTELLAR_MEDIUM', 173,
     'space city (cislunar or solar system)', 'research in the city', '',
     'the plasma wave instruments of Voyager 1 and 2 beyond the heliopause (2012, 2018); IBEX (2008-)', 'button'),
    ('LH', 'BUILDING_HZ_LV_EARTHSHINE_OBSERVATORY', 'Earthshine Observatory', 'building', 'TECH_HZ_ATMOSPHERIC_BIOSIGNATURES', 182,
     'any city', 'research in the city', '',
     'Earth\'s own spectrum read from the dark side of the Moon (Woolf and others, 2002; Arnold and others, 2002): the red edge of vegetation', 'button'),
    ('LH', 'BUILDING_HZ_LV_LIGHT_CURVE_WORKS', 'Light Curve Works', 'building', 'TECH_HZ_EXOCARTOGRAPHY', 183,
     'any city', 'research and culture in the city', '',
     'maps from the changing light of one pixel (EPOXI, 2008-09; Cowan and others, 2009)', 'button'),
    ('LH', 'BUILDING_HZ_LV_PARALLAX_BASELINE', 'Parallax Baseline Station', 'building', 'TECH_HZ_DEEP_SPACE_PARALLAX', 184,
     'space city', 'research in the city', '',
     'the New Horizons parallax images of 22-23 April 2020', 'button'),
    ('LH', 'BUILDING_HZ_LV_TERMINATOR_LAB', 'Terminator Climate Laboratory', 'building', 'TECH_HZ_RED_DWARF_HABITABILITY', 184,
     'any city', 'research in the city; a little health (climate models serve home too)', '',
     'Joshi, Haberle and Reynolds (1997); the THAI comparison of four climate models for TRAPPIST-1 e (2020-22)', 'button'),
    ('LH', 'BUILDING_HZ_LV_LONG_WATCH_RECEIVER', 'Long Watch Receiver', 'national wonder', 'TECH_HZ_DELAY_TOLERANT_NETWORKING', 172,
     'one per player; any city', 'research and culture in the city; Python: every message from a daughter world brings half as much again (bursts x 1.5)',
     'read at the moment of a burst (CyPlayer.hasBuilding); nothing is stored',
     'antenna arraying for Voyager 2 at Neptune (August 1989): Goldstone joined to the Very Large Array, Canberra to Parkes', 'button'),
    ('LH', 'BUILDING_HZ_LV_WAIT_BUREAU', 'Wait Calculation Bureau', 'national wonder', 'TECH_HZ_WAIT_CALCULATION', 184,
     'one per player; any city', 'great engineer points, research; Python: nothing', '',
     'Kennedy (JBIS, 2006)', 'button'),
    ('LW', 'BUILDING_HZ_LV_PROJECT_LYRA', 'Project Lyra', 'world wonder', 'TECH_HZ_MISSION_AUTONOMY', 171,
     'any city', 'research in the city and empire-wide; great scientist points', '',
     'the study of missions to the interstellar objects 1I/\'Oumuamua and 2I/Borisov (Initiative for Interstellar Studies, 2017-): a real study, never flown. Same institute as Project Hyperion: rule 7 - name the project, no person', 'button + wonder picture'),
    ('LW', 'BUILDING_HZ_LV_PROJECT_HYPERION', 'Project Hyperion', 'world wonder', 'TECH_HZ_INTERSTELLAR_DUST_SHIELDING', 173,
     'any city', 'culture and great engineer points; +1 happiness in every city (a town designed to be lived in for centuries)', '',
     'the design competition for a generation ship (2024-25; first prize Chrysalis, July 2025): a real design study. Rule 7: the project is named, no person', 'button + wonder picture'),
    ('LW', 'BUILDING_HZ_LV_IMAP', 'Interstellar Mapping and Acceleration Probe', 'world wonder', 'TECH_HZ_LOCAL_INTERSTELLAR_MEDIUM', 173,
     'space city or any city (author decides with the art)', 'research empire-wide (small percent)', '',
     'NASA IMAP, launched 24 September 2025 to the Sun-Earth L1 point: flown', 'button + wonder picture'),
    ('LW', 'BUILDING_HZ_LV_LIFE_INTERFEROMETER', 'Large Interferometer for Exoplanets', 'world wonder', 'TECH_HZ_ATMOSPHERIC_BIOSIGNATURES', 182,
     'space city', 'research empire-wide; great scientist points', '',
     'LIFE, a proposed formation of mid-infrared collector telescopes (ETH Zurich and partners, 2017-): a real proposal, not approved', 'button + wonder picture'),
    ('LW', 'BUILDING_HZ_LV_EXO_EARTH_IMAGER', 'Exo-Earth Imager', 'world wonder', 'TECH_HZ_EXOCARTOGRAPHY', 183,
     'space city', 'research and culture empire-wide (small percent)', '',
     'Labeyrie\'s proposal of 1999: a flotilla of 150 three-metre mirrors spread over 150 km as one hypertelescope: a real proposal', 'button + wonder picture'),
    ('LW', 'PROJECT_HZ_LV_ATLAS', 'Atlas of the Daughter Worlds', 'team project', 'TECH_HZ_EXOCARTOGRAPHY', 183,
     'iMaxTeamInstances 1; no other gate (projects have no Python gate: CvPlayer::canCreate, CvPlayer.cpp 6947-7022)',
     'culture percent empire-wide and +1 happiness in all cities (tags the AI values: CvCityAI::AI_projectValue, CvCityAI.cpp 6485-6490); Python: the Voyages tab draws the known planets of every star with a ship of yours',
     'read when the tab is drawn (CyTeam.getProjectCount)',
     'sober extrapolation from Exocartography; no real project of this name', 'button'),
]
STAGES = [(1, 'Landfall at %s', 'word of landfall'), (2, 'Foothold at %s', 'the foothold, about 80 years on'),
          (3, 'Settlement at %s', 'the settlement, about 200 years on'),
          (4, 'Daughter World of %s', 'a society of its own, about 350 years on')]
# cumulative effects per stage: (flat culture, flat research, empire culture %, empire research %, global happy, GP points)
EFFECT = {'worldship': [(60, 40, 0, 0, 0, 1), (120, 80, 1, 0, 0, 1), (240, 160, 2, 1, 1, 2), (400, 250, 3, 2, 1, 4)],
          'seedship': [(40, 60, 0, 0, 0, 1), (80, 120, 0, 1, 0, 1), (160, 240, 1, 2, 1, 2), (250, 400, 2, 3, 1, 4)]}
BURST = [10, 10, 15, 25]      # percent of the cost of the technology being researched, once, at the news of each stage


def items():
    hdr = ['batch', 'type', 'name', 'kind', 'tech', 'tech_col', 'gate', 'effect', 'python', 'anchor', 'picture', 'status']
    rows = [list(r) + ['planned'] for r in ITEMS]
    for key, star, kind, ly, years, cit, tech, col, study, known, cls in SHIPS:
        for (n, nm_, what), e in zip(STAGES, EFFECT[kind]):
            eff = ('capital: +%d culture, +%d research; empire: +%d%% culture, +%d%% research, +%d happiness in every '
                   'city; +%d great %s points. Once, at the news: research worth %d%% of the technology being researched'
                   % (e[0], e[1], e[2], e[3], e[4], e[5], 'artist' if kind == 'worldship' else 'scientist', BURST[n - 1]))
            rows.append(['LK', 'BUILDING_HZ_LV_%s_S%d' % (key, n), nm_ % star, 'marker (iCost -1)', '', '',
                         'given by HzVoyages to the capital of the player whose ship it was; replaces stage %d' % (n - 1)
                         if n > 1 else 'given by HzVoyages to the capital of the player whose ship it was',
                         eff, 'granted, kept and replaced by HzVoyages (PYTHON_SPEC_R15 section 5)',
                         '%s: %s. %s' % (star, known, what),
                         'one of 8 stage buttons (4 stages x worldship / seedship)', 'planned'])
    write(os.path.join(PLAN, 'items_r15.tsv'), hdr, rows)


# ------------------------------------------------------------------------------------------------ events
# per star: (approach fact, landfall fact, first-voice fact, where the fact was checked)
STAR_FACTS = {
    'ALPHA_CENTAURI': ('A and B circle each other in 79.9 years and never come nearer than about 11 times the Earth-Sun distance: from the ship the one bright star opens into two suns',
                       'no planet of A or B is confirmed today (the JWST candidate at A of August 2024 was not seen again in 2025); Proxima, 13,000 times the Earth-Sun distance away, has two confirmed planets (b 2016, d 2025)',
                       'Goddard sealed "The Ultimate Migration" in an envelope in January 1918; it was printed in 1972', 'live text AX + research file'),
    'BARNARDS_STAR': ('the star with the fastest motion across our sky, 10.4 arcseconds a year (Barnard, 1916): the ship was aimed at where the star would be three centuries on',
                      'four planets smaller than the Earth, confirmed in 2024 and March 2025, all closer to the star than its temperate zone; van de Kamp\'s planets of the 1960s were never confirmed',
                      'Project Daedalus (1973-78) chose this star for a fly-by of fifty years; the worldship took six times as long and stopped', 'live text AX + research file'),
    'EPSILON_ERIDANI': ('a star under a billion years old, ringed by belts of rubble and dust: the shield meets more dust on the way in than on the whole crossing',
                        'one giant planet of about Jupiter\'s mass with a year of about 7.3 Earth years, named AEgir by the IAU in 2015; the star is Ran',
                        'in 1960 Project Ozma listened to this star and to Tau Ceti for two months and heard nothing; now it sends', 'live text AX'),
    'ROSS_128': ('a quiet red dwarf that is itself drifting towards the Sun and will pass within about 6 light years in some 79,000 years (author checks the figure)',
                 'Ross 128 b (HARPS, 2017): at least 1.4 Earth masses, a year of 9.9 days, about 1.4 times the sunlight of Earth',
                 'Bernal described the hollow globe of twenty or thirty thousand people in "The World, the Flesh and the Devil" (1929)', 'live text AX; one figure to fetch'),
    'TAU_CETI': ('the nearest single star like the Sun, wrapped in about ten times the Sun\'s dust and comets (Greaves and others, 2004)',
                 'no planet beyond doubt: the candidates reported in 2017 are disputed, so the ship arrives not knowing what it will find, and the text does not say',
                 'Bond and Martin drew their world ships in the Journal of the British Interplanetary Society in 1984', 'live text AX + research file'),
    'TEEGARDENS_STAR': ('a star so faint that nobody noticed it until 2003, in images taken to find asteroids',
                        'three planets (CARMENES, 2019 and 2024); b, of about Earth\'s mass with a year of 4.9 days, lies in the temperate zone',
                        'Chrysalis, first prize of the Project Hyperion competition in 2025, planned a town for a voyage of four centuries', 'live text AX'),
    'LALANDE_21185': ('number 21185 in Lalande\'s catalogue of 1801; the planets claimed for it in 1951 and 1996 were never confirmed',
                      'two confirmed planets, a hot one with a year of 12.9 days and a cold one far out, and one candidate between',
                      'the first child from a frozen embryo was born in Melbourne in 1984; the first here were raised by the ship', 'live text DV + research file'),
    'GLIESE_1061': ('believed twice as far away until the RECONS survey measured its distance in 1997',
                    'three planets a little heavier than the Earth (Red Dots, August 2019); the outermost, with a year of 13 days, lies in the temperate zone',
                    'the ship stopped by magnetic sail, the brake Zubrin and Andrews described in 1991', 'live text DV'),
    'LUYTENS_STAR': ('only about 1.2 light years from Procyon, which hangs in this sky far brighter than any star in ours',
                     'two confirmed planets (2017): b, of nearly three Earth masses with a year of 18.6 days, at the inner edge of the temperate zone; two more are candidates',
                     'in October 2017 a radio message was beamed at this star from Ramfjordmoen in Norway and arrived in 2030, long before anyone was there to hear it', 'live text DV'),
    'WOLF_1061': ('one of the faint fast stars Max Wolf listed in 1919',
                  'three planets (HARPS, announced December 2015); the middle one, at least 3.4 Earth masses with a year of 17.9 days, near the inner edge of the temperate zone',
                  'the ecosystems the ship carried as cells and seeds (the Ecosynthesis of the live tree)', 'live text DV'),
    'GLIESE_1002': ('a slow-turning, magnetically quiet red dwarf: few flares',
                    'two planets of about the Earth\'s mass (2022) with years of 10.3 and 21.2 days, both in the temperate zone',
                    'two temperate worlds in one sky: the colony\'s first argument is which one to call home', 'live text DV'),
    'TRAPPIST_1': ('seven planets of about the Earth\'s size, all inside a space that would fit within Mercury\'s orbit, their years locked in a chain of resonances',
                   'JWST found in 2023 that the two inner planets, b and c, have no thick atmosphere; the others were still unmeasured in 2026',
                   'a message takes 40.7 years: those who read the answer are the grandchildren of those who asked', 'live text DV + research file'),
}
# programme stories: key, name, XML gate, Python rule, what it gives, anchor
PROGRAMME = [
    ('CARRIER', 'The Carrier Wave', 'any Departure Hall (BuildingsRequired, 1)', 'a ship of yours is under way for 2 turns x speed',
     'culture in the capital / or pay gold for research', 'the faint carrier of Voyager 1, about 20 watts from beyond 160 times the Earth-Sun distance, still tracked every day'),
    ('SILENCE', 'The Long Silence', 'any Departure Hall', 'your first ship is past 55 percent of its way',
     'wait (free: happiness timer when the signal returns) / or rebuild the receivers (gold: research)', 'Voyager 1 sent no readable data from November 2023 to April 2024 and was repaired from 24 billion km away by moving code out of one failed memory chip'),
    ('SHIELD', 'The Shield Report', 'TECH_HZ_INTERSTELLAR_DUST_SHIELDING and any Departure Hall', 'a ship of yours is past 25 percent',
     'research / or production in the yard city', 'dust counted grain by grain: the Student Dust Counter of New Horizons (2006-), the plasma wave instrument of Voyager'),
    ('TWO_SKIES', 'The Two Skies', 'TECH_HZ_DEEP_SPACE_PARALLAX and any Departure Hall', 'a ship of yours is under way or arrived',
     'research / or culture (the pictures are published)', 'New Horizons, 22-23 April 2020: Proxima Centauri and Wolf 359 stand in a different place against the far stars'),
    ('WAIT', 'The Wait Calculation', 'TECH_HZ_WAIT_CALCULATION and any Departure Hall', 'a ship of yours is under way',
     'keep faith with the first ship (culture, happiness) / or fund the faster design (research)', 'Kennedy (2006): a later, faster ship may arrive first, so when should one leave'),
    ('RIVAL_SAIL', 'A Rival Sail', 'TECH_HZ_GENERATION_SHIPS', 'a civilization you have met has a ship in the ledger and you have none of that star',
     'congratulate (relations +1 with that civilization, free) / or answer with your own programme (production in the capital, gold)', 'the Space Race: Sputnik, 4 October 1957, and what it did to the budgets of its rival'),
    ('STAR_TAKEN', 'The Star Is Taken', 'BUILDING_HZ_WORLDSHIP_YARD', 'another team launched to a star whose ship technology your team holds',
     'culture (the plans go to the archive) / or research', 'one ship per star world-wide is the live rule (iMaxGlobalInstances 1); the 1911 race to the South Pole'),
    ('ORPHAN', 'The Orphan Ship', 'TECH_HZ_INTERSTELLAR_LASER_LINKS', 'a civilization you have met is destroyed while its ship is under way',
     'keep its watch (culture; the ship\'s later news reaches you as world news) / or let it go (free, nothing)', 'Pioneer 10: last signal 23 January 2003, still on its way; nobody answers'),
    ('QUIET_AIR', 'The Quiet Air', 'TECH_HZ_ATMOSPHERIC_BIOSIGNATURES and a stage marker', 'word of landfall of one of your ships is in',
     'research / or culture', 'no biosignature has been confirmed on any world to date; the text reports air read and nothing found, and claims no more'),
    ('CONVERSATION', 'The Slow Conversation', 'a stage marker', 'twice the light time of your nearest colony has passed since word of landfall',
     'culture / or great people points', 'the Arecibo message of 16 November 1974, three minutes long, on its way for 25,000 years'),
    ('FLARE', 'The Flare', 'TECH_HZ_RED_DWARF_HABITABILITY and a Foothold or later marker of a red dwarf', 'none (the gate is exact)',
     'research (the colony\'s record of the storm) / or pay gold for happiness (relief of the anxious at home; nothing can be sent)', 'the superflare of Proxima Centauri on 18 March 2016, which made the star visible to the naked eye for minutes (Howard and others, 2018)'),
    ('CALENDAR', 'A Calendar of Two Suns', 'a Settlement or later marker', 'none',
     'culture / or happiness timer', 'Mars time: the sol of 24 h 39 min 35 s on which rover teams have lived since 1997; the Darian calendar proposed in 1985'),
    ('LAST_SHIP', 'The Last Ship', 'any Departure Hall', 'all twelve ships of the world are launched (CyGame.getUnitCreatedCount)',
     'culture in every one of your cities', 'the live rule: twelve stars, twelve ships'),
    ('YEAR', 'Year of the Daughter Worlds', 'three Daughter World markers (BuildingsRequired 12, iNumBuildings 3)', 'none',
     'a golden age', 'sober extrapolation: three societies that write back'),
]
GENERIC = [
    ('FOOTHOLD_W', 'The Second Town', 'a Foothold marker of a worldship (once per player)', 'none', 'culture / or research',
     'the worldship is emptied a district at a time: the plan of every worldship study from Bernal (1929) on'),
    ('FOOTHOLD_S', 'The Children of the Ship', 'a Foothold marker of a seedship (once per player)', 'none', 'research / or culture',
     'children raised without parents of the generation before: the open problem every embryo-ship study names (Crowl, Hunt and Hein, 2012)'),
    ('SETTLEMENT_W', 'The Charter Amended', 'a Settlement marker of a worldship (once per player)', 'none', 'culture / or happiness',
     'founding charters outlived and amended: the Mayflower Compact (1620) and what followed it'),
    ('SETTLEMENT_S', 'The First Elders', 'a Settlement marker of a seedship (once per player)', 'none', 'culture / or great people points',
     'a society with no one older than its founders\' children: founder effects in small populations (live technology Founder Populations)'),
]


def events():
    hdr = ['batch', 'trigger', 'name', 'scope', 'xml_gate', 'python_rule', 'gives', 'anchor', 'fact_checked', 'status']
    rows = []
    for key, star, kind, ly, years, cit, tech, col, study, known, cls in SHIPS:
        a, l, v, src = STAR_FACTS[key]
        rows.append(['LS', 'EVENTTRIGGER_HZ_LS_%s_APPROACH' % key, 'First Light of %s' % star, 'star: ' + star,
                     '%s (owned by the player, BuildingsRequired, 1; bPickCity so the hall\'s city is the event city)' % HALL[key],
                     'hzVoyagesStory: the ship is past 90 percent of its way and the message has crossed the rest (light delay of the distance still to go)',
                     'culture in the hall\'s city (free) / or pay gold: research', a, src, 'planned'])
        rows.append(['LS', 'EVENTTRIGGER_HZ_LS_%s_LANDFALL' % key, 'Word from %s' % star, 'star: ' + star,
                     'BUILDING_HZ_LV_%s_S1 (the marker Python gives when the word arrives)' % key, 'none (the gate is exact)',
                     'a feast (happiness timer, free) / or great people points', l, src, 'planned'])
        rows.append(['LS', 'EVENTTRIGGER_HZ_LS_%s_VOICE' % key, 'A Voice from %s' % star, 'star: ' + star,
                     'BUILDING_HZ_LV_%s_S4' % key, 'none (the gate is exact)',
                     'culture (free) / or research', v, src, 'planned'])
    for k, name, gate, rule, gives, anchor in GENERIC:
        rows.append(['LP', 'EVENTTRIGGER_HZ_LP_' + k, name, 'stage, once per player', gate, rule, gives, anchor, 'author fetches', 'planned'])
    for k, name, gate, rule, gives, anchor in PROGRAMME:
        rows.append(['LP', 'EVENTTRIGGER_HZ_LP_' + k, name, 'programme, once per player', gate,
                     ('hzVoyagesStory: ' + rule) if rule != 'none' else 'none (the gate is exact)', gives, anchor,
                     'author fetches', 'planned'])
    write(os.path.join(PLAN, 'events_r15.tsv'), hdr, rows)
    return len(rows)


# ------------------------------------------------------------------------------------------------ batches
BATCHES = [
    ('LV', 'python', 'the ledger', 'planned', 'HzVoyages.py + HzVoyagesData.py (Contrib): ledger, pulse, seeding, markers, bursts, rivals\' launches, the Landfall rule, story rules, Book facts; one pulse trigger (XML); the fenced blocks for CvRandomEventInterface.py and init.xml',
     'HzGrandeur.py + batch LG (round 11: pulse, record, wrappers); HzCrescendo._keep (give-back)', '2 authors (ledger + rivals; stories\' rules + tests under python24), 1 reviewer', 'none'),
    ('LO', 'python', 'the Voyages tab', 'planned', 'the tab of the History screen (in HzVoyages.py or HzVoyagesScreen.py): sky chart, ship table, colony cards',
     'HzDeepTime.worldPage / worldInput (round 13)', '1 author (may be the second LV author)', '1 screen background (sky chart plate), 12 star dots drawn by code'),
    ('LT', 'thread', 'the nine technologies', 'planned', '9 technologies, their texts and quotes; the weave generation r15 (round 14 frozen)',
     'round 14 threads; R14\\tools\\make_weave_r14.py', '1 tools agent (weave), 1 author, shared reviewer', '9 tech buttons'),
    ('LH', 'xml', 'buildings and national wonders', 'planned', '8 buildings, 2 national wonders (items_r15.tsv)',
     'a round-14 thread building batch (e.g. NF) for the XML shape; house costs', '1 author, shared reviewer', '10 buttons'),
    ('LW', 'xml', 'wonders and the project', 'planned', '5 world wonders, 1 team project',
     'round 14 wonders (wonders_r14.tsv; cost = the era\'s core median, tools\\wonder_rebalance.py); round 8 projects (batch of the Census of the Near Stars)', '1 author (may be the LH author), shared reviewer', '6 buttons, 5 wonder pictures (movie stills as in round 14)'),
    ('LK', 'xml generated', 'the 48 stage markers', 'planned', '12 stars x 4 stages, generated from ships_r15.tsv by one script; texts from a 2 x 4 table of sentences + the star\'s line',
     'the Voyage markers of round 8 (HzCrescendoData.MARKERS) and the Departure Halls (batch AX) for the tags', 'the tools agent', '8 stage buttons'),
    ('LS', 'events', 'star stories', 'planned', '36 events: First Light, Word from, A Voice from x 12 stars',
     'batch AX letters (trigger shape, bPickCity + BuildingsRequired, PythonCanDo)', '2 authors (worldships, seedships), 1 reviewer', '12 event pictures (one per star, shared by its three events) or the 12 live Departure Hall pictures'),
    ('LP', 'events', 'programme stories', 'planned', '18 events: 4 stage stories, 14 programme stories',
     'batch AX letters; round 5 sagas for two-choice events', '1 author, the LS reviewer', '6 event pictures (shared)'),
    ('LI', 'pictures', 'pictures', 'planned', 'every button and picture named above', 'round 14 painters\' brief', '1-2 painters', 'about 33 buttons, 5 wonder pictures, up to 18 event pictures, 1 screen plate'),
]


def batches():
    hdr = ['code', 'group', 'title', 'status', 'holds', 'model', 'agents', 'pictures']
    write(os.path.join(R15, 'BATCHES_R15.tsv'), hdr, BATCHES)


if __name__ == '__main__':
    extra = ships()
    techs()
    items()
    n = events()
    batches()
    print('events:', n, '| stage offsets per speed:', extra[0][14:])
