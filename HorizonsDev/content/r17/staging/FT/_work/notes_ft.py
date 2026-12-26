"""Writes _work/notes_FT.md from the generator's table, the anchors/sources below and neigh_FT.txt (python -B notes_ft.py)."""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_ft as G  # noqa: E402
import cost_r17  # noqa: E402  (already on the path through wlib_r17)

W = 'https://en.wikipedia.org/wiki/'
# key: (real anchor, sources fetched into _work/src)
A = {
    'HZ_UNITE_D_HABITATION': ("Le Corbusier's Unite d'habitation, Marseille, built 1947-1952", ["Unit%C3%A9_d'habitation"]),
    'HZ_HOLIDAY_CAMP': ('British seaside holiday camps: Cunningham 1894, Caister 1906, Potters 1920, Warner 1931, '
                        'Butlin Skegness 1936', ['Holiday_camp']),
    'HZ_MINISTRY_OF_INFORMATION': ('UK Ministry of Information 1918-1919 and 4 Sept 1939 - March 1946, Senate House; NW '
                                   '= an institution every nation founds once', ['Ministry_of_Information_(United_Kingdom)']),
    'HZ_SHORTWAVE_BROADCASTING_STATION': ('international shortwave broadcasting: Nauen 1926, PCJJ 1927, Vatican Radio '
                                          '1931, BBC Empire Service 1932', ['International_broadcasting']),
    'HZ_CASUALTY_CLEARING_STATION': ('British/Commonwealth casualty clearing stations (WWI; renamed field hospitals '
                                     '1970)', ['Casualty_Clearing_Station']),
    'HZ_MACHINE_GUN_TRAINING_CENTRE': ('Machine Gun Corps depot and training centre, Belton Park, Grantham (1915-1922)',
                                       ['Machine_Gun_Corps']),
    'HZ_EINSTEIN_TOWER': ('Einstein Tower, Potsdam, Mendelsohn, built 1919-1921, in service 1924', ['Einstein_Tower']),
    'HZ_TANK_PROVING_GROUND': ('Aberdeen Proving Ground 1917; Bovington/Lulworth trials; the word tank 1915',
                               ['Proving_ground', 'Tank', 'Bovington_Camp']),
    'HZ_INTERNATIONAL_ICE_PATROL': ('International Ice Patrol, SOLAS 1914, US Coast Guard', ['International_Ice_Patrol']),
    'HZ_CU_CHI_TUNNELS': ('Cu Chi tunnels, Ho Chi Minh City; Operation Crimp 1966; memorial park (Ben Dinh, Ben Duoc)',
                          ['C%E1%BB%A7_Chi_tunnels']),
    'HZ_UNDERGROUND_PRINTING_PRESS': ('clandestine presses of the French Resistance (Combat, Liberation ...), samizdat, '
                                      'bibula', ['Underground_press']),
    'HZ_CROP_DUSTING_AIRSTRIP': ('first crop dusting 3 Aug 1921 (McCook Field, Troy Ohio); commercial 1924 Macon',
                                 ['Aerial_application']),
    'HZ_LANDING_CRAFT_YARD': ('Higgins boat (LCVP), Higgins Industries, more than 23,358 built',
                              ['LCVP_(United_States)']),
    'HZ_PIONEER_ZEPHYR': ('Pioneer Zephyr, Budd/CB&Q 1934, Dawn-to-Dusk run 26 May 1934; Museum of Science and '
                          'Industry', ['Pioneer_Zephyr']),
    'HZ_DIESEL_ENGINE_WORKS': ('Rudolf Diesel, Maschinenfabrik Augsburg prototypes 1893-1897', ['Diesel_engine']),
    'HZ_ARMOURED_CORPS_TRAINING_SCHOOL': ('Bovington: Tank Corps schools 1917, AFV School 1937, RAC Centre 1947',
                                          ['Bovington_Camp']),
    'HZ_ROCKET_TRACKING_STATION': ('cinetheodolite tracking stations of missile ranges (WWII onward)', ['Cinetheodolite']),
    'HZ_PHOTOMONTAGE_STUDIO': ('Berlin Dada photomontage (Heartfield, Grosz 1916, Hoch 1918), Soviet constructivists',
                               ['Photomontage']),
    'HZ_SOLVAY_CONFERENCE': ('Solvay Conferences, Brussels 1911 and 1927', ['Solvay_Conference']),
    'HZ_CATALYST_WORKS': ('industrial catalysts: Haber process (iron), contact process (vanadium oxide), fat hardening '
                          '(nickel); Berzelius 1835, Ostwald Nobel 1909', ['Catalysis']),
    'HZ_ISOTOPE_SEPARATION_PLANT': ('calutrons, Y-12 Oak Ridge; Nier 1940', ['Calutron']),
    'HZ_BIOLOGICAL_WEAPONS_CONVENTION': ('Biological Weapons Convention, signed 10 April 1972, in force 26 March 1975',
                                         ['Biological_Weapons_Convention']),
    'HZ_DECONTAMINATION_STATION': ('civil-defence decontamination; UK ARP Department 1935, wardens 1937',
                                   ['Decontamination', 'Air_Raid_Precautions']),
    'HZ_CINE_CLUB': ('cine-clubs / film societies: Delluc, Canudo, Paris 1924, London 1925, FICC Cannes 1947, '
                     'Objectif 49', ['Film_society']),
    'HZ_AIRCRAFT_OVERHAUL_DEPOT': ('Civilian Repair Organisation 1939 (Lord Nuffield, Cowley)',
                                   ['Civilian_Repair_Organisation']),
    'HZ_MICROWAVE_RELAY_STATION': ('microwave radio relay: Channel link 1931, TDX New York-Boston 1947',
                                   ['Microwave_transmission']),
    'HZ_TURBINE_BLADE_FOUNDRY': ('Nimonic 80 (1941, Wiggin works) for Whittle jet engines; superalloy turbine blades',
                                 ['Nimonic', 'Turbine_blade']),
    'HZ_SILICON_REFINERY': ('zone refining (Bernal, Pfann at Bell Labs); float-zone silicon', ['Zone_melting']),
}

NEIGH = {}
for line in io.open(os.path.join(HERE, 'neigh_FT.txt'), encoding='utf-8'):
    if line.startswith('BUILDING_HZ_'):
        NEIGH[line.split()[0]] = line.split('| live neighbour ')[1].strip()

KIND = {'REG': 'ordinary', 'NW': 'NW', 'WW': 'WW'}
import csv  # noqa: E402
HAS = {}
with io.open(os.path.join(HERE, '..', '..', '..', 'research', 'thin_techs_r17.tsv'), encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        HAS[r['tech']] = r['has'] or 'nothing yet'
out = ['# Batch FT (round 17 "Mosaic", Atomic I) - notes', '',
       'Generator `_work/gen_ft.py` (writer `_work/wlib_r17.py`). 22 plan rows, need 28, staged 28: 20 ordinary, '
       '1 National Wonder, 7 World Wonders (8 wonders of 28). All 28 names claimed (`names_r17.py --mine FT`).', '',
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
        b['tech'], col[0], b['key'], b['name'],
        KIND[b['kind']], ', '.join(gates), b['effect'], anc, NEIGH.get('BUILDING_' + b['key'], '-'), HAS[b['tech']],
        ' '.join(W + s for s in srcs)))
out += ['', '## Decisions and doubts', '',
        '- Decision 4.2 (military): the military rows carry what stands behind the units - training centres (Machine '
        'Gun Training Centre, Armoured Corps Training School), test and repair (Tank Proving Ground, Aircraft Overhaul '
        'Depot, Rocket Tracking Station), medical (Casualty Clearing Station, Decontamination Station), yards (Landing '
        'Craft Yard). Biological Warfare gets the treaty that banned the weapons, not a weapons plant.',
        '- Cu Chi Tunnels (WW, Guerrilla Warfare): a real monument (war memorial park); the text is museum-label, no '
        'origin date is given because none was confirmed in the source.',
        '- Unite d\'Habitation is a World Wonder at Atomic Lifestyle (col 100): built 1947-1952, in the era. The UNESCO '
        'listing (2016) is shared with 16 other works; as an in-game wonder it stands for the Marseille block alone.',
        '- Texts: every date, place, name and number was checked against the fetched page (src/, checker chk.py). '
        'Claims not found there were rewritten (Titanic date: struck on the night before 15 April - text now says April; '
        'Nimonic place given as England because the page names both Hereford and Birmingham).',
        '- Pedia texts are cut into two or three paragraphs with [PARAGRAPH:1] (writer constant PARA); the validator '
        'is clean with them.',
        '- Ministry of Information is a National Wonder (an institution every nation could found once) with a splash '
        'and a movie tag since the review (r17-rev3: as 221 of 223 live pack National Wonders and PRIMER 4.2). Machine Gun '
        'Training Centre: its +10 percent Great General points are player-wide; live precedent of the age = the ordinary '
        'Kriegsspiel Room (+15). See review_FT.md for the review changes.',
        '- Checks (2026-12-19): validator ERRORS 0 WARNINGS 0; value tool 28 buildings, 0 flagged, production share '
        '0.60; cost check 0 PRICE / WEAK; names --batch FT 0 clashes; verify_ft.py OK.',
        '']
io.open(os.path.join(HERE, 'notes_FT.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('wrote notes_FT.md, %d items' % len(G.ITEMS))
