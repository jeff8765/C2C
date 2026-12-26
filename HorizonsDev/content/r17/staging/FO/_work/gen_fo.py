# -*- coding: ascii -*-
"""Generator of batch FO (round 17 "Mosaic", infill O, Information era): buildings and wonders for the 22 thin
technologies of the plan rows `batch` = FO in content\\r17\\research\\thin_techs_r17.tsv (columns 129-144).

    python -B gen_fo.py

ONE table (SPEC, below) holds every name, number and text. It writes (writer emit_r17.py, same folder)
  Modules\\Horizons\\Horizons_FO_CIV4BuildingInfos.xml, Modules\\Horizons\\Horizons_FO_CIV4ArtDefines_Building.xml,
  XML\\GameText\\Modules\\Horizons\\Horizons_FO_CIV4GameText.xml, _work\\art_FO.tsv
Prices from content\\r17\\tools\\cost_r17.py at every run. Edit here and re-run; never hand-edit the generated files.
notes_FO.md is by hand (the list, neighbours, values, sources, doubts). Texts name no living person.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r17 import *  # noqa: F401,F403  (helpers only)
import emit_r17 as X

BATCH, TITLE = 'FO', 'Information'
WP = 'https://en.wikipedia.org/wiki/'
SPEC = []


def B(**k):
    k.setdefault('kind', 'ORD')
    k.setdefault('gates', [])
    k.setdefault('props', [])
    SPEC.append(k)


# ------------------------------------------------------------------ Scanning Probe Microscopy (129)
B(key='HZ_NANOFABRICATION_CLEANROOM', name='Nanofabrication Cleanroom', tech='TECH_HZ_SCANNING_PROBE_MICROSCOPY',
  adv='ADVISOR_SCIENCE',
  eff=[('YieldChanges', yields(0, 5)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(0, 4))],
  flav=[('PRODUCTION', 3), ('SCIENCE', 3)],
  summary='+5 production, +10 percent production, +4 research',
  anchor="Willis Whitfield's laminar-flow cleanroom (Sandia, 1960); the scanning tunnelling microscope (1981)",
  sources=[WP + 'Cleanroom', WP + 'Scanning_tunneling_microscope'],
  pedia="A speck of dust is a boulder to a circuit a few atoms wide. The modern cleanroom was invented by the "
        "American physicist Willis Whitfield at Sandia National Laboratories, who drew up its plans in 1960: "
        "outside air is filtered through ever finer filters and made to flow evenly through the room, sweeping "
        "particles away instead of letting them swirl. Within a few years his design had earned more than fifty "
        "billion dollars in sales. In 1981 two physicists at a research laboratory in Zurich built the scanning "
        "tunnelling microscope, whose sharp conducting tip can tell apart features smaller than a tenth of a "
        "nanometre, so that single atoms can be imaged and even moved; it earned them the Nobel Prize in Physics "
        "in 1986. Most such microscopes work in ultra-high vacuum near absolute zero. Together the clean air and "
        "the atomic probe made nanofabrication possible.",
  strategy="A cleanroom for building at the scale of atoms adds production, a production bonus and research.",
  icon='A worker in a white bunny suit and mask at a glowing yellow-lit bench with a wafer under a probe. White, '
       'amber light and steel.')

# ------------------------------------------------------------------ Proof Assistants (130)
B(key='HZ_FLYSPECK_PROJECT', name='Flyspeck Project', tech='TECH_HZ_PROOF_ASSISTANTS', kind='WW',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 25)), ('CommerceModifiers', commerce(0, 15)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 1)]))],
  gp=('UNIT_SCIENTIST', 4), props=[('EDUCATION', 30)], flav=[('SCIENCE', 8)],
  summary='the computer-checked proof of the Kepler conjecture: research 25 +15 percent, 1 Scientist slot, Great '
          'Scientist 4, education',
  anchor='Flyspeck, the formal proof of the Kepler conjecture (completed 2014, published 2017)', place='worldwide',
  sources=[WP + 'Kepler_conjecture'],
  pedia="In 1611 Johannes Kepler stated, in a paper on the six-cornered snowflake, that no way of packing equal "
        "spheres is denser than the familiar pyramid of cannonballs or oranges. David Hilbert put the question "
        "on his list of unsolved problems in 1900. In 1953 the Hungarian mathematician Laszlo Fejes Toth showed "
        "that it could be reduced to a finite but enormous number of calculations, and in 1998 an American "
        "mathematician announced a proof along those lines, relying on long computer searches that referees "
        "could not fully check. His answer was Flyspeck: to rewrite the whole proof so that proof assistants, "
        "programs that check every logical step, could verify it. In 2014 the Flyspeck team announced the "
        "completed formal proof, made with the Isabelle and HOL Light systems, and in 2017 it was accepted by the "
        "journal Forum of Mathematics, Pi. A four-century-old problem was settled beyond reasonable doubt.",
  strategy="The first complete machine-checked proof of a famous problem brings much research, a research bonus, "
           "a Scientist, Great Scientist points and education.",
  icon='A neat pyramid of shining spheres stacked like cannonballs, beside a glowing tick mark on a screen.',
  splash='A quiet modern seminar room at night: on a wall of screens, lines of formal proof scroll past in green '
         'and white beside a rendered pyramid of perfectly packed silver spheres; a stack of printed proof volumes '
         'and a bowl of oranges on the table, a whiteboard of hexagonal diagrams behind.',
  palette='Night blue, screen green, sphere silver and orange; calm, exact.')

# ------------------------------------------------------------------ Rewilding (130)
B(key='HZ_EUROPEAN_GREEN_BELT', name='European Green Belt', tech='TECH_HZ_REWILDING', kind='WW',
  adv='ADVISOR_GROWTH',
  eff=[('iHealth', 3), ('iHappiness', 2), ('CommerceChanges', commerce(1, 0, 8))],
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 8), ('AIR_POLLUTION', -4)],
  flav=[('GROWTH', 5), ('CULTURE', 4)],
  summary='the wild corridor of the former Iron Curtain: +3 health, +2 happiness, culture 8, gold 1, Great '
          'Statesman 2, visitors, air pollution -4',
  anchor='the European Green Belt along the former Iron Curtain (initiative from 1989; IUCN conference 2003)',
  place='from the Barents Sea to the Black Sea',
  sources=[WP + 'European_Green_Belt'],
  pedia="For forty years the Iron Curtain cut Europe in two. Its mined strips, fences and closed zones kept people "
        "out, and nature moved in: in 1970 satellite pictures showed a dark green belt of old-growth forest along "
        "the Finnish-Russian border, and in the early 1980s biologists found that the inner German border between "
        "Bavaria and Thuringia was a refuge for rare birds that had vanished from the farmland around. When the "
        "border opened, more than 300 environmentalists from East and West Germany signed a call to protect the "
        "strip, starting the first projects. After a first European conference in 2003 the World Conservation "
        "Union took on the coordination, with Mikhail Gorbachev as a patron. The Green Belt sets out to link national "
        "parks, biosphere reserves and unprotected wild places from the Barents Sea to the Black and Adriatic "
        "Seas, a former death strip turned into a lifeline.",
  strategy="A wild corridor along the old Iron Curtain brings health, happiness, culture, cleaner air, Great "
           "Statesman points and many visitors.",
  icon='A ribbon of green forest running across a map of Europe, an old border watchtower overgrown with trees.',
  splash='A rusting border watchtower and a broken line of fence posts swallowed by birch and heather, a patrol '
         'track turned into a grassy path where hikers and a pair of storks pass; the green corridor winds away '
         'over hills to a distant lake under a wide sky.',
  palette='Forest green, heather purple, rust and sky blue; hopeful, quiet.')

# ------------------------------------------------------------------ Unmanned Air Vehicles (130)
B(key='HZ_REMOTE_PILOT_SCHOOL', name='Remote Pilot School', tech='TECH_UNMANNED_AIR_VEHICLES',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 4)), ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 5)])),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_AIR', 20)])),
       ('SpecialistCounts', specialists([('SPECIALIST_MILITARY_INSTRUCTOR', 1)]))],
  flav=[('MILITARY', 4), ('PRODUCTION', 2)],
  summary='+4 production (maintenance hangar), +5 experience and +20 percent production for air units, 1 Military '
          'Instructor slot',
  anchor='training of remotely piloted aircraft crews (RPAS term adopted by ICAO; drones from the 1920s targets)',
  sources=[WP + 'Unmanned_aerial_vehicle'],
  pedia="Aircraft without a pilot aboard are older than most people think. In July 1849 Austrian forces besieging "
        "Venice tried to launch some 200 incendiary balloons at the city, and in 1903 the Spanish engineer Leonardo Torres Quevedo showed "
        "the Paris Academy of Science his Telekino, a radio control for testing airships without risking lives. "
        "In the 1920s and 1930s remotely flown target aircraft gave the word drone to the trade. Through the "
        "twentieth century such machines took over missions too dull, dirty or dangerous for crews, and by the "
        "twenty-first they had become essential to most armed forces. Aviation authorities came to speak of "
        "remotely piloted aircraft systems: the aircraft, its control station and the command link between them. "
        "Flying one well, from a seat far from the aircraft, is a craft that must be taught.",
  strategy="A school for the crews who fly aircraft from the ground trains better air units, builds them faster and "
           "adds production.",
  icon='A ground control station with two screens and a joystick, a small grey drone on a stand behind it. '
       'Console grey, screen blue and sand.')

# ------------------------------------------------------------------ Flash Memory (132)
B(key='HZ_FLIGHT_RECORDER_LABORATORY', name='Flight Recorder Laboratory', tech='TECH_FLASH_MEMORY',
  adv='ADVISOR_SCIENCE',
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 8)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_AIR', 10)]))],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 3), ('PRODUCTION', 1)],
  summary='+8 research, +2 production, +10 percent air unit production, education 6',
  anchor='flight recorders and the laboratories that read them (Warren, ARL Melbourne 1953-58; mandatory in US 1967)',
  sources=[WP + 'Flight_recorder'],
  pedia="A flight recorder keeps the last hours of a flight: the flight data recorder stores dozens of readings "
        "taken several times a second, and the cockpit voice recorder keeps the sounds of the flight deck. In 1953 "
        "David Warren of the Aeronautical Research Laboratories in Melbourne began work on such a device; he built "
        "his ARL Flight Memory Unit in 1956 and the first combined data and voice recorder in 1958. Aviation "
        "authorities were uninterested until a British official saw it that year. Recorders have been required "
        "in American commercial aircraft since 1967; later ones keep their data not on film or tape but in "
        "flash memory, which can be erased and reused. They must survive an impact of 3,400 g and a severe fire, "
        "and though still called black boxes they are painted bright orange to be found in the wreckage. A "
        "laboratory that recovers and reads their memories after an accident tells every airline what to change.",
  strategy="A laboratory that reads and tests flight recorders adds research, education and some production for the "
           "aircraft industry.",
  icon='A battered bright orange flight recorder with a cylindrical beacon on a lab bench under a lamp. Safety '
       'orange, steel and bench white.')

# ------------------------------------------------------------------ Genetic Biochemistry (132)
B(key='HZ_PROTEIN_ENGINEERING_LABORATORY', name='Protein Engineering Laboratory', tech='TECH_GENETIC_BIOCHEMISTRY',
  adv='ADVISOR_SCIENCE',
  eff=[('YieldChanges', yields(0, 2)), ('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(0, 5)),
       ('iHealth', 1)],
  flav=[('SCIENCE', 3), ('PRODUCTION', 2)],
  summary='+5 research, +2 production, +5 percent production (industrial enzymes), +1 health',
  anchor='protein engineering by rational design and directed evolution',
  sources=[WP + 'Protein_engineering'],
  pedia="Proteins are the working machinery of every cell, and protein engineering sets out to build new ones or "
        "improve old ones. There are two broad ways to do it. In rational design a scientist uses detailed "
        "knowledge of a protein's structure and function to make chosen changes, for instance by altering single "
        "building blocks through site-directed mutagenesis. In directed evolution the scientist instead copies "
        "the gene with random errors, makes many variants, and screens or selects the few that work better, "
        "repeating the cycle as breeders do with plants. Both approaches have improved many enzymes for "
        "industrial catalysis, and by 2017 the field had become a "
        "market of products and services worth an estimated 168 billion dollars.",
  strategy="A laboratory designing new enzymes adds research, health and production for industry.",
  icon='A glowing ribbon model of a folded protein above a rack of small sample tubes. Ribbon teal, magenta and '
       'lab white.')

# ------------------------------------------------------------------ Neural Networks (134)
B(key='HZ_HUMAN_BRAIN_PROJECT', name='Human Brain Project', tech='TECH_NEURAL_NETWORKS', kind='WW',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 26)), ('CommerceModifiers', commerce(0, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_SCIENTIST', 2), ('SPECIALIST_DOCTOR', 1)])),
       ('iHealth', 2)],
  gp=('UNIT_SCIENTIST', 4), props=[('EDUCATION', 25)], flav=[('SCIENCE', 8), ('GROWTH', 2)],
  summary='ten years of European brain research: research 26 +10 percent, 2 Scientist and 1 Doctor slots, +2 '
          'health, Great Scientist 4, education',
  anchor='Human Brain Project (EU flagship, 2013-2023)', place='Geneva and Lausanne, Switzerland',
  sources=[WP + 'Human_Brain_Project'],
  pedia="The Human Brain Project was a European scientific research project that ran for ten years, from 1 October "
        "2013 to 2023, with a total budget of about one billion euros. Chosen as a Future and Emerging "
        "Technologies Flagship of the European Commission, it was coordinated by the Swiss Federal Institute of "
        "Technology in Lausanne, with its coordination office in Geneva. It brought together neuroscientists, "
        "computer scientists and philosophers to work in a loop: experimental data fed theories, theories fed "
        "models and simulations, and simulations made predictions to be tested by new experiments. Much of its "
        "work built shared platforms of hardware, software and databases for brain research. In July 2015 an "
        "open letter from 154 European researchers to the European Commission attacked its narrow approach. "
        "Its successor, the EBRAINS research infrastructure, carries its tools on.",
  strategy="A ten-year flagship of brain research brings much research, a research bonus, Scientists, a Doctor, "
           "health, Great Scientist points and education.",
  icon='A glowing blue wireframe brain made of points and connecting lines.',
  splash='A wide modern laboratory hall by a lake: researchers before a wall-sized screen where a luminous '
         'simulated brain glows in blue and gold networks, racks of computers humming behind glass, a brain '
         'atlas slice under a microscope on a bench; mountains beyond the windows.',
  palette='Neural blue, gold sparks, white and lake grey; vast, intricate.')

# ------------------------------------------------------------------ Livestock Genomics (135)
B(key='HZ_NATIONAL_ANIMAL_GENE_BANK', name='National Animal Gene Bank', tech='TECH_HZ_LIVESTOCK_GENOMICS', kind='NW',
  adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(8, 2)), ('CommerceChanges', commerce(0, 14)), ('iHealth', 2)],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 8)], flav=[('GROWTH', 5), ('SCIENCE', 2)],
  summary='frozen semen, embryos and cells of the nation\'s livestock breeds: +8 food, +2 production, research 14, +2 '
          'health, Great Scientist 2, education',
  anchor='national cryobanks of livestock genetic resources (Hungarian Grey cattle example)', place='a national capital',
  sources=[WP + 'Cryoconservation_of_animal_genetic_resources', WP + 'Gene_bank'],
  pedia="Breeds of livestock can die out as surely as wild species. Cryoconservation freezes cells and tissues in "
        "liquid nitrogen so that the genes of a breed can be kept for decades: semen, embryos, egg cells, body "
        "cells, DNA, blood and serum can all be stored. National governments and private bodies keep such gene "
        "banks, as seed banks such as the Svalbard Global Seed Vault do for plants. The Hungarian Grey cattle show "
        "why. Once the dominant breed of southeastern Europe, with 4.9 million head in 1884, they had fallen to "
        "280,000 by the end of the Second World War and to just 187 cows and 6 bulls between 1965 and 1970. A "
        "national effort, using cryoconservation, brought the herd back to 10,310 head by 2012. A national gene "
        "bank keeps the whole living inheritance of a country's farms in its frozen tanks.",
  strategy="A national bank of frozen livestock genes adds food, research, health, Great Scientist points and "
           "education.",
  icon='A steel liquid-nitrogen tank with white vapour rising, a long-horned grey ox silhouetted behind it.',
  splash='A clean white storage hall lined with squat steel liquid-nitrogen tanks, a technician in a face shield '
         'lifting a rack of frosted straws in a cloud of vapour; through the window, long-horned grey cattle graze '
         'on a wide green plain.',
  palette='Steel, frost white, pasture green and cattle grey; careful, enduring.')

# ------------------------------------------------------------------ Colour Management (136)
B(key='HZ_DIGITAL_PRINT_WORKS', name='Digital Print Works', tech='TECH_HZ_COLOUR_MANAGEMENT', adv='ADVISOR_CULTURE',
  eff=[('YieldChanges', yields(0, 4)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(4, 0, 3))],
  props=[('WATER_POLLUTION', 1)], flav=[('PRODUCTION', 2), ('GOLD', 2), ('CULTURE', 2)],
  summary='+4 production, +10 percent production, +4 gold, +3 culture, water pollution 1',
  anchor='digital and inkjet printing (piezo drop-on-demand patent 1950; computer inkjets late 1970s)',
  sources=[WP + 'Digital_printing', WP + 'Inkjet_printing'],
  pedia="Digital printing prints straight from a computer file, with no plates to make, unlike lithography, "
        "flexography, gravure and letterpress, so that every sheet can differ and short runs avoid the cost of plates. Inkjet "
        "printing was first extensively developed in the early 1950s; the first drop-on-demand inkjet device "
        "driven by a piezoelectric crystal was patented in 1950. In the late 1970s printers that could reproduce "
        "images generated by computers appeared, and in the 1980s engineers refined piezoelectric jets that spit "
        "tiny drops of ink on demand. Large-format machines such as the IRIS printer were adopted "
        "for fine-art prints. Keeping colours true from screen to paper became a discipline of its own, colour "
        "management, and a modern print works runs on it, turning out posters, packaging, books and art prints "
        "by the thousand.",
  strategy="A works printing straight from digital files adds production, gold and a little culture.",
  icon='A wide-format printer feeding out a bright poster in cyan, magenta, yellow and black stripes. CMYK '
       'colours on grey.')

# ------------------------------------------------------------------ Direct Merchandising (137)
B(key='HZ_PARCEL_SORTING_HUB', name='Parcel Sorting Hub', tech='TECH_DIRECT_MERCHANDISING', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(8)), ('iTradeRouteModifier', 15),
       ('iTradeRoutes', 1)],
  props=[('AIR_POLLUTION', 1)], flav=[('GOLD', 4), ('PRODUCTION', 1)],
  summary='+8 gold, +1 trade route, +15 percent trade route yield, +4 production, air pollution 1',
  anchor='express parcel hubs of the online shopping age',
  sources=[WP + 'Package_delivery'],
  pedia="Shopping by catalogue, and then online, turned the parcel into the everyday freight of the information "
        "age. Every order has to be picked, packed, sorted and carried to a door, and the work runs through "
        "sorting hubs where conveyors, scanners and chutes route thousands of parcels an hour to the right lorry "
        "or aircraft. The volumes became enormous. By the end of 2011 China had about 7,500 companies licensed to "
        "deliver parcels, and in 2017 the country's largest private carrier handled 3.05 billion shipments, an "
        "eighteen percent rise on the year before; in the first half of 2024 Chinese carriers handled more than "
        "80 billion parcels. A logistics network reported 812 million "
        "orders from the online shopping festival of 11 November 2017 alone, and the hubs were built to meet such "
        "peaks.",
  strategy="A hub sorting parcels for shops that sell direct adds much gold, trade and some production.",
  icon='Brown cardboard parcels riding a curving conveyor past a red scanner arch. Cardboard brown, conveyor '
       'grey and red.')

# ------------------------------------------------------------------ Microwave Weaponry (137)
B(key='HZ_DIRECTED_ENERGY_TEST_RANGE', name='Directed Energy Test Range', tech='TECH_MICROWAVE_WEAPONRY',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 5)), ('iMilitaryProductionModifier', 10),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_LAND', 2), ('DOMAIN_AIR', 2)]))],
  flav=[('MILITARY', 4), ('PRODUCTION', 2)],
  summary='+6 production, +5 research, +10 percent military production, +2 experience for land and air units',
  anchor='test ranges for microwave and laser directed-energy weapons',
  sources=[WP + 'Directed-energy_weapon'],
  pedia="A directed-energy weapon strikes with focused energy instead of a projectile: lasers, high-powered "
        "microwaves, particle beams or sound. High-powered microwave weapons are made chiefly to damage or "
        "disable electronics, such as the circuits of drones, and their use can be hard to trace to whoever fired "
        "them. The Active Denial System uses a millimetre-wave beam that heats the water in a person's skin and "
        "causes intense pain, though its long-term effects have not been tested. The first "
        "use of such weapons in combat between armed forces was claimed in Libya in August 2019. Because beams "
        "are invisible and travel at the speed of light, they must be proved on closed ranges, with instruments "
        "measuring every pulse, before any army will trust them.",
  strategy="A closed range for proving microwave and laser weapons adds production, research and speeds the "
           "building of military units.",
  icon='A flat-panel microwave emitter on a truck aimed at a target drone on a mast across a desert range. Khaki, '
       'steel and wave blue.')

# ------------------------------------------------------------------ Lunar Bases (138)
B(key='HZ_LUNAR_SIMULANT_LABORATORY', name='Lunar Simulant Laboratory', tech='TECH_LUNAR_BASES', adv='ADVISOR_SCIENCE',
  eff=[('YieldChanges', yields(0, 4)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(0, 6))],
  props=[('EDUCATION', 4)], flav=[('SCIENCE', 3), ('PRODUCTION', 2)],
  summary='+6 research, +4 production, +10 percent production, education 4',
  anchor='lunar regolith simulants (JSC-1, NASA 1994)',
  sources=[WP + 'Lunar_regolith_simulant'],
  pedia="Moon dust is scarce on Earth, since only the samples brought back by the Apollo and Luna missions exist, "
        "so engineers who must build rovers, drills and habitats for the Moon use simulants: terrestrial rock "
        "crushed and blended to behave like lunar soil. In the run-up to the Apollo programme, crushed rocks were "
        "first used to imitate the soils the astronauts would meet. In 1994 NASA's Johnson Space Center produced "
        "JSC-1, and in 2005 a second batch was ordered in fine, standard and coarse "
        "grades. With new plans for lunar bases came a crowd of new simulants, each named by a short acronym, "
        "their chemistry and grain sizes matched against the real returned samples. A simulant laboratory makes "
        "them, tests machines in them and learns how to build with them.",
  strategy="A laboratory making and testing artificial moon soil adds research and production for the "
           "engineers of lunar machines.",
  icon='A glass box of grey powdery soil with a small wheeled rover test model leaving tracks in it. Dust grey, '
       'steel and white.')

# ------------------------------------------------------------------ Personalized Health (139)
B(key='HZ_PRECISION_MEDICINE_CLINIC', name='Precision Medicine Clinic', tech='TECH_PERSONALIZED_HEALTH',
  adv='ADVISOR_GROWTH',
  eff=[('iHealth', 3), ('CommerceChanges', commerce(0, 4)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+3 health, +4 research, 1 Doctor slot',
  anchor='personalised medicine and pharmacogenomics (Human Genome Project; FDA table of 2020)',
  sources=[WP + 'Personalized_medicine', WP + 'Pharmacogenomics'],
  pedia="Every person carries a unique variation of the human genome, and personalised medicine, built on the "
        "discoveries of the Human Genome Project, sets out to treat each patient according to it. Sequencing can "
        "reveal mutations that bear on diseases from cystic fibrosis to cancer. Pharmacogenomics studies how genes "
        "change the way drugs work: several enzymes that break down drugs vary greatly from person to person, so "
        "the same medicine is cleared at different speeds, and the blood thinner warfarin acts on an enzyme whose gene varies, so the "
        "right dose differs from patient to patient. In February 2020 the American Food and Drug Administration "
        "published a table of gene and drug pairs for which a genetic test can guide treatment. A clinic of "
        "precision medicine combines such tests with close tracking of each patient's response.",
  strategy="A clinic that fits treatment to each patient's genes adds health, research and a Doctor.",
  icon='A doctor\'s tablet showing a DNA double helix beside a pill box with a few chosen pills. Clinic white, '
       'teal and pill orange.')

# ------------------------------------------------------------------ Railgun (139)
B(key='HZ_PULSED_POWER_WORKS', name='Pulsed Power Works', tech='TECH_RAILGUN', adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 5)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(0, 3)),
       ('iMilitaryProductionModifier', 10)],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 4), ('MILITARY', 2)],
  summary='+5 production, +10 percent production, +3 research, +10 percent military production, air pollution 1',
  anchor='pulsed power (Marx generators; the Z machine at Sandia, 1996)',
  sources=[WP + 'Pulsed_power', WP + 'Z_Pulsed_Power_Facility'],
  pedia="Pulsed power stores energy slowly and releases it all at once, for a tiny fraction of a second, at "
        "enormous power. The energy is usually held as electric charge in banks of capacitors, or in explosive "
        "pulsed power as chemical energy; Marx generators and pulse-forming lines compress the current before it "
        "reaches its load. Railguns use pulsed power to fling a projectile at great speed, and so do machines for "
        "fusion research. At Sandia National Laboratories, where particle-beam fusion research began in 1971, the "
        "PBFA-II accelerator was upgraded in 1996 into the Z machine; when it fires, flashes of lightning play "
        "around the metal objects in its hall. Works that build capacitor banks, switches and pulse-forming lines "
        "serve weapons, physics and industry alike.",
  strategy="A works building capacitor banks and pulse switches adds production, research and faster military "
           "production.",
  icon='A ring of tall capacitor tanks around a central hub crackling with thin lightning arcs. Steel, electric '
       'violet and black.')

# ------------------------------------------------------------------ Micromechanics (140)
B(key='HZ_COMPOSITE_TESTING_LABORATORY', name='Composite Testing Laboratory', tech='TECH_MICROMECHANICS',
  adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 5)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(0, 4)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_AIR', 10)]))],
  flav=[('PRODUCTION', 3), ('SCIENCE', 2)],
  summary='+5 production, +10 percent production, +4 research, +10 percent air unit production',
  anchor='nanoindentation (from the mid-1970s) and testing of fibre composites (Boeing 787, Airbus A350)',
  sources=[WP + 'Nanoindentation', WP + 'Composite_material'],
  pedia="Composite materials join a binding matrix to a filler of particles or fibres; the first artificial "
        "fibre-reinforced plastic, glass fibre in Bakelite, was made in 1935. Today aramid and carbon fibres in "
        "epoxy resin make most of the wings and fuselages of airliners such as the Boeing 787 and Airbus A350, "
        "and carbon-carbon brakes stop aircraft and racing cars. Such materials must be tested down to their "
        "smallest parts. Nanoindentation, developed in the mid-1970s, presses a tip of known shape and hardness, "
        "often diamond, into a tiny volume of material while instruments record load and depth, giving hardness "
        "and stiffness from areas too small to see. A testing laboratory loads, bends, heats and indents samples "
        "until they fail, so that the parts flying overhead never do.",
  strategy="A laboratory testing composites and micro-parts adds production, a production bonus, research and "
           "faster aircraft building.",
  icon='A black carbon-fibre test coupon clamped in a testing machine, a diamond-tipped indenter above it. Carbon '
       'black, steel and gauge red.')

# ------------------------------------------------------------------ Coilgun (141)
B(key='HZ_ELECTROMAGNETIC_CATAPULT_WORKS', name='Electromagnetic Catapult Works', tech='TECH_COILGUN',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 6)), ('YieldModifiers', yields(0, 10)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 15), ('DOMAIN_AIR', 10)])),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 3)]))],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 4), ('MILITARY', 3)],
  summary='+6 production, +10 percent production, +15 percent sea and +10 percent air unit production, +3 '
          'experience for air units, air pollution 1',
  anchor='the Electromagnetic Aircraft Launch System (EMALS), first fitted to USS Gerald R. Ford',
  sources=[WP + 'Electromagnetic_Aircraft_Launch_System'],
  pedia="Since the 1950s aircraft carriers had launched their aircraft with steam catapults, which proved "
        "exceptionally reliable but needed bulky boilers and a great deal of fresh water. The Electromagnetic "
        "Aircraft Launch System replaces the steam piston with a linear induction motor. Its energy is stored in "
        "spinning rotors: each delivers up to 121 megajoules for a launch, slowing from 6,400 to 5,205 "
        "revolutions a minute, and is recharged within 45 seconds. The electric catapult accelerates aircraft "
        "more smoothly, putting less stress on their airframes, recharges faster and weighs less than steam. "
        "Ground testing ended its first phase in late 2011 after 134 launches of several types of aircraft, and "
        "the system was first installed on the USS Gerald R. Ford, lead ship of a new class of carriers.",
  strategy="A works building electromagnetic launchers and linear motors adds production and speeds the building "
           "of ships and aircraft.",
  icon='A long flat catapult track on a carrier deck with a glowing shuttle, a jet poised at its end. Deck grey, '
       'electric blue and jet white.')

# ------------------------------------------------------------------ Brain-Machine Interface (142)
B(key='HZ_NEUROPROSTHETICS_CLINIC', name='Neuroprosthetics Clinic', tech='TECH_BRAIN_MACHINE_INTERFACE',
  adv='ADVISOR_GROWTH',
  eff=[('iHealth', 3), ('iHappiness', 2), ('CommerceChanges', commerce(0, 5)),
       ('SpecialistCounts', specialists([('SPECIALIST_DOCTOR', 1)]))],
  flav=[('GROWTH', 4), ('SCIENCE', 2)],
  summary='+3 health, +2 happiness, +5 research, 1 Doctor slot',
  anchor='neural prostheses: the cochlear implant (1957), motor and brainstem implants',
  sources=[WP + 'Neuroprosthetics', WP + 'Cochlear_implant'],
  pedia="A neural prosthesis stands in for a motor, sensory or cognitive function lost to injury or disease, by "
        "speaking to the nervous system in its own electrical language. The first known cochlear implant was "
        "made in 1957 by Andre Djourno and Charles Eyries in France; the first motor prosthesis, for foot drop "
        "in people paralysed on one side, followed in 1961 and the first auditory brainstem implant in 1977. Multi-channel "
        "cochlear implants were developed by two teams, one in Australia, and the first received approval in the "
        "United States in 1985. The cochlear implant remains the most widely used neuroprosthesis, with more than "
        "736,900 in use worldwide. Probes for deep brain stimulation now ease the symptoms of Parkinson's "
        "disease, and research continues on interfaces that link the brain directly to machines.",
  strategy="A clinic fitting implants that restore hearing, movement and speech adds health, happiness, research "
           "and a Doctor.",
  icon='A small round cochlear implant with a coiled electrode lead, beside the outline of a human ear. Titanium '
       'grey, soft pink and white.')

# ------------------------------------------------------------------ Genesis Biology (142)
B(key='HZ_DNA_BARCODING_LABORATORY', name='DNA Barcoding Laboratory', tech='TECH_GENESIS_BIOLOGY',
  adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(1, 10)), ('CommerceModifiers', commerce(0, 5)), ('YieldChanges', yields(1, 1)),
       ('iHealth', 1)],
  props=[('EDUCATION', 6)], flav=[('SCIENCE', 4)],
  summary='+10 research, +5 percent research, +1 health (food fraud and disease carriers named), +1 gold, +1 food, '
          '+1 production, education 6',
  anchor='DNA barcoding (standard method proposed 2003; COI gene for animals)',
  sources=[WP + 'DNA_barcoding'],
  pedia="DNA barcoding names a species from a short stretch of its DNA, much as a supermarket scanner reads a "
        "barcode. It compares the sequence of a sample with a reference library of known species. For animals "
        "the usual barcode is part of the mitochondrial gene for cytochrome c oxidase I; for fungi a spacer "
        "between ribosomal genes, and for plants genes such as that of RuBisCO. These regions are chosen because "
        "they vary less within a species than between species, the barcoding gap. Standard methods were proposed "
        "in 2003, and the technique spread quickly: it identifies plant leaves without flowers or fruit, pollen "
        "carried by insects, insect larvae that lack the marks of adults and the diet of an animal from its "
        "stomach contents, and it can flag specimens that may belong to species not yet described.",
  strategy="A laboratory that identifies species from their DNA adds research, education, health and a little "
           "food, gold and production.",
  icon='A strip of coloured DNA bands like a barcode over a beetle and a leaf on a lab tray. Barcode colours, '
       'leaf green and white.')

B(key='HZ_OPEN_TREE_OF_LIFE', name='Open Tree of Life', tech='TECH_GENESIS_BIOLOGY', kind='WW', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 35, 8)), ('CommerceModifiers', commerce(0, 10))],
  gp=('UNIT_SCIENTIST', 4), props=[('EDUCATION', 30), ('TOURISM', 6)], flav=[('SCIENCE', 7), ('CULTURE', 2)],
  summary='one tree of all known life: research 35 +10 percent, culture 8, Great Scientist 4, education, visitors',
  anchor='Open Tree of Life (draft of 2.3 million species, September 2015)', place='United States',
  sources=[WP + 'Open_Tree_of_Life', WP + 'Tree_of_Life_Web_Project'],
  pedia="Phylogenetics studies how living things are related through descent, and its great dream is a single "
        "tree of all life. In 1995 biologists put the Tree of Life Web Project online; by 2011 more than 300 "
        "biologists around the world had written pages for it. The Open "
        "Tree of Life went further. Begun in June 2012 with a three-year award from the National Science "
        "Foundation to researchers at ten universities, it combined several large classifications into one "
        "reference taxonomy and grafted onto it a curated set of published phylogenetic trees, a supertree "
        "approach. Its first draft, released in September 2015, included 2.3 million species. Anyone can zoom "
        "through it online, from the great branches of life down to a single species and the studies that "
        "placed it there.",
  strategy="The first draft tree of all known life brings much research, a research bonus, culture, Great "
           "Scientist points, education and visitors.",
  icon='A great branching tree whose twigs end in tiny silhouettes of animals, plants and fungi.',
  splash='An immense luminous tree of life projected across the dome of a dark hall, its trunk splitting into '
         'thousands of glowing branches that end in tiny silhouettes of birds, fish, ferns, mushrooms and '
         'microbes; visitors on a balcony zoom into one twig on a touch table.',
  palette='Deep night blue, branch gold, leaf green and coral; wondrous, vast.')

# ------------------------------------------------------------------ Genome Editing (142)
B(key='HZ_CROP_EDITING_STATION', name='Crop Editing Station', tech='TECH_HZ_GENOME_EDITING', adv='ADVISOR_GROWTH',
  eff=[('YieldChanges', yields(5, 2)), ('YieldModifiers', yields(10)), ('CommerceChanges', commerce(0, 4)), ('iHealth', 1)],
  flav=[('GROWTH', 5), ('SCIENCE', 2)],
  summary='+5 food, +10 percent food, +2 production, +4 research, +1 health',
  anchor='gene-edited crops (CRISPR from 2012; first gene-edited tomato approved in Japan, 2020)',
  sources=[WP + 'CRISPR_gene_editing', WP + 'Genome_editing'],
  pedia="Genome editing changes DNA at a chosen place in a living genome. Early methods used engineered nucleases "
        "built from proteins that bind DNA, some borrowed from a bacterium that attacks plants. The CRISPR method, "
        "first identified and disclosed as a tool by a team in 2012, made it far simpler, and its discovery "
        "earned the Nobel Prize in Chemistry in 2020. It can be used to make new medicines, crops and livestock, "
        "or to control pests. Rules differ from country to country: in July 2018 the European Court of Justice "
        "ruled that gene-edited plants fall under the law for genetically modified food, while in 2020 Japan "
        "approved for sale a gene-edited tomato that makes more of an amino acid called GABA. A crop editing "
        "station breeds and trials such plants in fields and greenhouses.",
  strategy="A station breeding gene-edited crops adds much food, research and some production and health.",
  icon='Rows of tomato plants in a greenhouse, one ripe red tomato in front of a glowing DNA strand. Leaf green, '
       'tomato red and glass.')

# ------------------------------------------------------------------ Network-Centric Warfare (142)
B(key='HZ_LIVE_VIRTUAL_TRAINING_RANGE', name='Live Virtual Training Range', tech='TECH_HZ_NETWORK_CENTRIC_WARFARE',
  adv='ADVISOR_MILITARY',
  eff=[('YieldChanges', yields(0, 6)), ('CommerceChanges', commerce(0, 5)),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_LAND', 5), ('DOMAIN_AIR', 3)])),
       ('SpecialistCounts', specialists([('SPECIALIST_MILITARY_INSTRUCTOR', 2)]))],
  flav=[('MILITARY', 5)],
  summary='+5 experience for land and +3 for air units, 2 Military Instructor slots, +6 production, +5 research',
  anchor='live, virtual and constructive training (US Department of Defense); Fort Irwin National Training Center',
  sources=[WP + 'Live,_virtual,_and_constructive', WP + 'Fort_Irwin_National_Training_Center'],
  pedia="Armed forces sort their simulations into three kinds. Live simulation has real people operating real "
        "systems, as in field exercises with real equipment; virtual simulation has real people operating "
        "simulated systems, such as flight simulators; and constructive simulation has simulated people operating "
        "simulated systems, as in computer war games. A modern range links all three, so that a tank crew on real "
        "ground can fight beside aircraft flown in simulators and units that exist only in software. The model "
        "is the great desert training areas, such as the National Training Center at Fort Irwin in the Mojave "
        "Desert of California, where a permanent opposing force, the 11th Armored Cavalry Regiment, fights each "
        "unit that comes there on a training rotation. The divisions between the three kinds blur as the networks "
        "grow.",
  strategy="A range linking live exercises, simulators and computer forces trains much better land and air units "
           "and adds production and research.",
  icon='A tank on desert ground under a translucent grid of glowing network lines linking it to a simulator dome. '
       'Desert tan, olive and network cyan.')

# ------------------------------------------------------------------ Ocean Floor Mining (142)
B(key='HZ_SUBSEA_VEHICLE_YARD', name='Subsea Vehicle Yard', tech='TECH_HZ_OCEAN_FLOOR_MINING', adv='ADVISOR_ECONOMY',
  gates=[('bWater', 1)],
  eff=[('YieldChanges', yields(1, 5)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(3, 2)),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_SEA', 15)]))],
  props=[('WATER_POLLUTION', 1)], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+5 production, +10 percent production, +1 food, +3 gold, +2 research, +15 percent sea unit production, '
          'water pollution 1; coastal',
  anchor='remotely operated and autonomous underwater vehicles (POODLE 1953, SPURV 1957, CURV 1960s)',
  sources=[WP + 'Remotely_operated_underwater_vehicle', WP + 'Autonomous_underwater_vehicle'],
  pedia="The deep sea is worked by robots. The first remotely operated vehicle, POODLE, was built in 1953 by the "
        "French engineer and underwater photographer Dimitri Rebikoff, and in the 1960s the United States Navy "
        "paid for most of the early technology in its Cable-Controlled Underwater Recovery Vehicle. Such vehicles "
        "hang from a host ship by a tether that carries power, video and data, since radio waves die quickly in "
        "water. The first autonomous underwater vehicle, the Self-Propelled Underwater Research Vehicle, was "
        "developed at the University of Washington as early as 1957. Today these machines inspect pipelines, "
        "turn valves for the offshore oil and gas industry, map the seabed, find wrecks such as the Titanic and "
        "collect rock samples, and autonomous vehicles are being developed to harvest polymetallic nodules from "
        "the ocean floor.",
  strategy="A yard building underwater robots adds production, gold, research and faster shipbuilding to a "
           "coastal city.",
  icon='A yellow box-shaped underwater robot with lights and two arms hanging from a crane over a dock. Safety '
       'yellow, sea blue and steel.')

# ------------------------------------------------------------------ Analog Missions (144)
B(key='HZ_MARS_500', name='Mars-500', tech='TECH_HZ_ANALOG_MISSIONS', kind='WW', adv='ADVISOR_SCIENCE',
  eff=[('CommerceChanges', commerce(0, 30, 8)), ('iHappiness', 2), ('iHealth', 2)],
  gp=('UNIT_SCIENTIST', 4), props=[('EDUCATION', 20), ('TOURISM', 4)], flav=[('SCIENCE', 6), ('CULTURE', 2)],
  summary='a 520-day simulated flight to Mars: research 30, culture 8, +2 happiness, +2 health, Great Scientist 4, '
          'education, visitors',
  anchor='MARS-500 isolation experiment (520 days, 3 June 2010 to 4 November 2011)', place='Moscow, Russia',
  sources=[WP + 'MARS-500'],
  pedia="Between 2007 and 2011 Russia, the European Space Agency and China ran MARS-500, an isolation experiment "
        "in preparation for a future crewed flight to Mars, at the Institute of Biomedical Problems of the "
        "Russian Academy of Sciences in Moscow. Three crews of volunteers lived and worked in a sealed mock-up of "
        "an Earth-Mars spacecraft, a landing craft and the Martian surface. The final stage, simulating a "
        "full-length mission of 520 days, began on 3 June 2010 with an international crew of six men. Messages "
        "to the outside world were delayed by up to 25 minutes, as they would be from Mars, and food and water "
        "had to be managed as on a real ship. In February 2011 the crew made three simulated walks on Mars. They "
        "came out on 4 November 2011, reportedly in excellent condition, with data on the body and mind in "
        "long confinement.",
  strategy="The great rehearsal of a Mars voyage brings research, culture, happiness, health, Great "
           "Scientist points, education and visitors.",
  icon='A row of white cylindrical habitat modules joined by short tunnels, a red Mars landscape panel beside it.',
  splash='Inside a large hall, white cylindrical habitat modules joined by hatches sit on supports; through a '
         'porthole a crew member in a blue jumpsuit writes in a log, while next door a mock Martian surface of red '
         'sand and rocks waits under lights; a big clock counts the days.',
  palette='Module white, Mars red, crew blue and hall grey; patient, determined.')


# ====================================================================================== WRITE
if __name__ == '__main__':
    sys.exit(X.main(sys.modules[__name__]))
