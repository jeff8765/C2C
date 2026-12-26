"""Writes _work/notes_FU.md from the generator's table, the anchors/sources below and neigh_FU.txt (python -B notes_fu.py)."""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_fu as G  # noqa: E402
import cost_r17  # noqa: E402  (already on the path through wlib_r17)

W = 'https://en.wikipedia.org/wiki/'
# key: (real anchor, sources fetched into _work/src)
A = {
    'HZ_THEME_BUILDING': ('Theme Building, Los Angeles International Airport, dedicated 25 June 1961', ['Theme_Building']),
    'HZ_GOOGIE_COFFEE_SHOP': ("Googie's coffee shop (Lautner, 1949) and the Googie style", ['Googie_architecture']),
    'HZ_UNDERWATER_HABITAT': ('Conshelf I-III (1962-1965), Sealab, Aquarius', ['Underwater_habitat']),
    'HZ_GAMING_CONTROL_BOARD': ('Nevada Gaming Control Board (1955); Gaming Board for Great Britain / Gambling Commission; '
                                'NW = a national regulator every nation founds once',
                                ['Nevada_Gaming_Control_Board', 'Gambling_in_the_United_States', 'Gambling_Commission']),
    'HZ_FLIGHT_TEST_CENTRE': ('Air Force Flight Test Center, Edwards AFB (Muroc 1942, X-1 1947, AFFTC 1951)',
                              ['Air_Force_Test_Center']),
    'HZ_TREE_RING_LABORATORY': ('Laboratory of Tree-Ring Research, Tucson, 1937 (A. E. Douglass)',
                                ['Laboratory_of_Tree-Ring_Research', 'Dendrochronology']),
    'HZ_LIDAR_STATION': ('lidar: Colidar 1961-1963, NCAR meteorology, Apollo 15 altimeter 1971', ['Lidar']),
    'HZ_SEISMIC_MONITORING_ARRAY': ('Vela Uniform, WWSSN (1961-1967), NORSAR (1968)',
                                    ['Vela_Uniform', 'World-Wide_Standardized_Seismograph_Network', 'NORSAR']),
    'HZ_WATER_QUALITY_LABORATORY': ('gas chromatography (Cremer 1947, James and Martin 1951) in environmental analysis',
                                    ['Gas_chromatography']),
    'HZ_MISSION_CONTROL_CENTRE': ('Mission Control Center, Houston (from Gemini 4, June 1965)',
                                  ['Christopher_C._Kraft_Jr._Mission_Control_Center']),
    'HZ_FIBREGLASS_BOATYARD': ('fibreglass (1932 strands, 1936 resin, 1942 polyester); boats from the 1950s', ['Fiberglass']),
    'HZ_COMBAT_TRAINING_CENTRE': ('Fort Irwin National Training Center (chosen 1979, activated 1980)',
                                  ['Fort_Irwin_National_Training_Center']),
    'HZ_SMOKEJUMPER_BASE': ('smokejumpers: Methow Valley 1939, first fire jump 12 July 1940, bases 1942', ['Smokejumper']),
    'HZ_SMART_CARD_WORKS': ('smart cards: Groettrup 1967/68, Moreno 1974, French payphone cards 1983', ['Smart_card']),
    'HZ_EMBEDDED_SYSTEMS_WORKSHOP': ('embedded systems: Apollo Guidance Computer, D-17, the 1971 microprocessor',
                                     ['Embedded_system']),
    'HZ_ASILOMAR_CONFERENCE': ('Asilomar Conference on Recombinant DNA, February 1975 (WW as a dated feat, like the '
                               'Solvay Conference of FT)', ['Asilomar_Conference_on_Recombinant_DNA']),
    'HZ_MISSILE_TEST_RANGE': ('White Sands Proving Ground / Missile Range (9 July 1945; V-2 launches 1946-1951); NW = '
                              'a national range', ['White_Sands_Missile_Range']),
    'HZ_MILLER_UREY_EXPERIMENT': ('Miller-Urey experiment, University of Chicago 1952, Science May 1953 (WW as a feat)',
                                  ['Miller%E2%80%93Urey_experiment']),
    'HZ_ASTROGEOLOGY_CENTRE': ('USGS Astrogeology Research Program / Science Center, Flagstaff (1960/1963); NW',
                               ['Astrogeology_Research_Program']),
    'HZ_PLANETARY_MAPPING_OFFICE': ('Lunar Orbiter mapping 1966-1967; lunar geologic mapping at Flagstaff',
                                    ['Lunar_Orbiter_program', 'Astrogeology_Research_Program']),
    'HZ_MURAL_ARTS_CENTRE': ('Mural Arts Philadelphia (Anti-Graffiti Network 1984, Mural Arts Project 1986)',
                             ['Mural_Arts_Philadelphia']),
    'HZ_MATERIALS_RESEARCH_LABORATORY': ('ARPA Interdisciplinary Laboratories 1960 -> NSF MRLs 1972 -> MRSECs 1994',
                                         ['Materials_Research_Science_and_Engineering_Centers']),
    'HZ_MACHINERY_RING': ('Maschinenring, Buchhofen (Lower Bavaria) 1958, Erich Geiersberger',
                          ['https://de.wikipedia.org/wiki/Maschinenring']),
    'HZ_LASER_WELDING_LINE': ('laser 1960, CO2 laser 1964, laser cutting 1965/1967; laser beam welding in car making',
                              ['Laser', 'Laser_cutting', 'Laser_beam_welding']),
    'HZ_ELECTORAL_REFORM_SOCIETY': ('Proportional Representation Society (founded 1884 by John Lubbock; since 1958 the Electoral '
                                    'Reform Society, a living lobby group); NW', ['Electoral_Reform_Society', 'Enid_Lakeman']),
    'HZ_DESKTOP_PUBLISHING_BUREAU': ('desktop publishing, 1985 (laser printer in January, page-layout software in July)',
                                     ['Desktop_publishing']),
    'HZ_CANADA_GIS': ('Canada Geographic Information System, from 1962-1963 (WW as a feat of the era)',
                      ['Canada_Geographic_Information_System']),
    'HZ_VIDEOCONFERENCE_STUDIO': ('Confravision studios (Post Office, 1971); German videotelephone network 1936-1940; '
                                  'Picturephone 1964/1970', ['Confravision', 'Videotelephony']),
    'HZ_AIR_AMBULANCE_BASE': ('Christoph 1, Munich-Harlaching, 1 November 1970; air ambulances since 1917',
                              ['Air_medical_services']),
    'HZ_QUICK_COUNT_CENTRE': ('NAMFREL quick count, Philippines 1986; parallel vote tabulation', ['Quick_count']),
}

NEIGH = {}
for line in io.open(os.path.join(HERE, 'neigh_FU.txt'), encoding='utf-8'):
    if line.startswith('BUILDING_HZ_'):
        NEIGH[line.split()[0]] = line.split('| live neighbour ')[1].strip()

KIND = {'REG': 'ordinary', 'NW': 'NW', 'WW': 'WW'}
import csv  # noqa: E402
HAS = {}
with io.open(os.path.join(HERE, '..', '..', '..', 'research', 'thin_techs_r17.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        HAS[r['tech']] = r['has'] or 'nothing yet'
nk = dict((k, sum(1 for b in G.ITEMS if b['kind'] == k)) for k in KIND)
out = ['# Batch FU (round 17 "Mosaic", Atomic II) - notes', '',
       'Generator `_work/gen_fu.py` (writer `_work/wlib_r17.py`, the same file as FT). 28 plan rows, need 30, staged %d: '
       '%d ordinary, %d National Wonders, %d World Wonders (%d wonders of %d). All names claimed (`names_r17.py --mine '
       'FU`).' % (len(G.ITEMS), nk['REG'], nk['NW'], nk['WW'], nk['NW'] + nk['WW'], len(G.ITEMS)), '',
       '## The list', '',
       'One line per item: plan technology (column) | Type | name | kind | gates | effect | real anchor | live neighbour '
       '(same class, same or nearest column, value per 1,000 hammers) | what it stands beside (decision 4.7) | sources.', '']
for b in G.ITEMS:
    col = cost_r17.tech_info(b['tech'])
    gates = ['PrereqTech only']
    if b.get('water'):
        gates.append('coastal')
    if b.get('prereq_power'):
        gates.append('needs power')
    anc, srcs = A[b['key']]
    out.append('- %s (%s) | BUILDING_%s | %s | %s | %s | %s | %s | live neighbour %s | beside %s; no ObsoleteTech, replaces nothing | %s' % (
        b['tech'], col[0], b['key'], b['name'], KIND[b['kind']], ', '.join(gates), b['effect'], anc,
        NEIGH.get('BUILDING_' + b['key'], '-'), HAS[b['tech']], ' '.join(s if s.startswith('http') else W + s for s in srcs)))
out += ['', '## Decisions and doubts', '',
        '- Need-2 rows with no wonder (decision 4.3): Atompunk gets Theme Building (WW) + Googie Coffee Shop; '
        'Astrogeology gets Astrogeology Centre (NW) + Planetary Mapping Office.',
        '- World Wonders as dated feats rather than buildings: Asilomar Conference (1975), Miller-Urey Experiment (1952), '
        'Canada Geographic Information System (1960s). The same reading as Solvay Conference in FT; the coordinator may '
        'prefer standing monuments (Asilomar has a real conference ground; the other two do not).',
        '- Proportional Representation: the NW is shown as Proportional Representation Society (review r17-rev3): the '
        'Electoral Reform Society is a LIVING lobby group (PRIMER 5: use the historical founding body); the old name was '
        'in use until 1958, inside the technology\'s age, so decision 14 holds. Type and art id unchanged '
        '(BUILDING_HZ_ELECTORAL_REFORM_SOCIETY); claim moved to the new display name.',
        '- Review r17-rev3: National Wonders now carry a MovieDefineTag and a splash row (as 221 of 223 live pack NWs, '
        'PRIMER 4.2); Theme Building tourism 15 -> 10, Miller-Urey research 24 -> 16 with +15 percent and Great '
        'Scientist 6 (decision 8), Mission Control space production 15 -> 10 (ordinary precedents 5-10). '
        'Combat Training Centre: +10 percent Great General points is player-wide; live ordinary precedent of the age '
        'Kriegsspiel Room (+15). See review_FU.md.',
        '- Telework: Telecottage was planned and claimed, then replaced by Videoconference Studio because it read too '
        'close to the live Telework Hub on the same technology (claim released). Smokejumper Base: its FLAMMABILITY -20 is '
        'not seen by the value model; its counted worth comes from happiness and health.',
        '- Military rows (4.2): Flight Test Centre, Combat Training Centre, Missile Test Range carry what stands behind '
        'units (testing, training ranges), not weapons.',
        '- Texts: every date, place, name and number was checked against the fetched page (src/, checker chk.py); claims '
        'not found were rewritten (for example Googie: only the businesses the page names; Underwater habitat: dive '
        'intervals, not working hours). Living people are not named except where the source ties a public role to the '
        'event (none of the item names is a person, brand or living company).',
        '- Pedia texts are cut into two or three paragraphs with [PARAGRAPH:1] (writer constant PARA).',
        '- Checks (2026-12-19): validator ERRORS 0 WARNINGS 0; value tool 30 buildings, 0 flagged, production share '
        '0.43; cost check 0 PRICE / WEAK; names --batch FU 0 clashes; verify_fu.py OK.',
        '']
io.open(os.path.join(HERE, 'notes_FU.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('wrote notes_FU.md, %d items' % len(G.ITEMS))
