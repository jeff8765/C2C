# -*- coding: utf-8 -*-
"""r14_rows.py - the round-14 tech plan as rows for the weave checker (content\\r14\\plan\\_work\\wv\\r12x\\weave).
One line per technology:
  thread | name | ERA | slot | row | OR (the arrow) | ANDs (;) | dependents (; name:form, c = added to its AND list,
  a = its arrow taken over) | why (the weave edge in words)
slot: a number = a column of the INSTALLED layout (generation r12); a letter = a new era-end column (COLS below).
Edit here, then: python wv/r12x/weave/techweave.py build | layout | check   and   python make_tables.py"""

# new columns: key -> (after old column, k-th inserted column of that gap, era, note)
COLS = {
    'C': (40, 3, 'CLASSICAL', 'Classical end: registers, balances, ballots, roofs, drove roads'),
    'M': (49, 5, 'MEDIEVAL', 'Medieval end: assizes, staples, worsted, notaries, electors, chimes'),
    'R': (60, 5, 'RENAISSANCE', 'Renaissance end: surveys of land and sea, pigments, number theory, carillons, carriage passes'),
    'I': (70, 8, 'INDUSTRIAL', 'Industrial end: the offices, ballots, signals, tunnels and nurses of the 1850s-1890s'),
    'A1': (85, 8, 'ATOMIC', 'Atomic end, first: the professions and services of the twentieth century'),
    'A2': (85, 9, 'ATOMIC', 'Atomic end, second: what grew out of them by the 1980s'),
    'A3': (85, 10, 'ATOMIC', 'Atomic end, third: the works of 1988-90'),
}

ROWS = r"""
JM|Standard Measures|CLASSICAL|46|1|Lexicography|Mathematics|Guilds:c|one script, one measure (Qin, 221 BC); guild quality marks rest on legal measures
JV|Sortition|CLASSICAL|46|3|Puppetry|Democracy|Civil Service:c|offices filled by lot (the kleroterion) come before offices filled by examination
JD|Centuriation|CLASSICAL|46|7|Court Ceremonial|Provincial Administration;Geography|Surveying:c|the Roman land grid is the school of the surveyor
JP|Pass Roads|CLASSICAL|46|11|Artificial Harbors|Paved Roads|Engineering:c|Roman roads over the Alpine passes (Via Claudia Augusta, AD 46): cuttings, galleries, hairpins
JT|Roof Tiles|CLASSICAL|46|19|Catoptrics|Mosaic Working||fired tegulae and imbrices; required by Roof Trusses
JM|Steelyard Balance|CLASSICAL|C|13|Market Wardens|Standard Measures|Alchemy:c|the statera of the market wardens; assaying needs the balance
JV|Ballot Tablets|CLASSICAL|C|3|Sortition|Citizenship||the Roman ballot laws (leges tabellariae, 139-107 BC); required by Electoral Colleges
JD|Property Registers|CLASSICAL|C|7|Centuriation|The Codex|Feudalism:c|the Egyptian bibliotheke enkteseon (AD 72): tenure needs a record of who holds what
JF|Transhumance|CLASSICAL|C|11|Pass Roads||Crop Rotation:c|drove roads (calles, tratturi) and the seasonal flock on the fallow
JT|Roof Trusses|CLASSICAL|C|19|Roof Tiles|Construction|Architecture:c|the tie-beam truss spans the basilica; great roofs come before great architecture
JT|Lead Roofing|MEDIEVAL|60|15|Flash Locks|Roof Trusses;Mine Drainage|Water Closets:c|cast lead sheet on cathedral roofs; the plumber, his pipes and cisterns
JL|Bell Founding|MEDIEVAL|60|17|Diving Bell|Monasticism;Blast Furnace|Gunpowder:c|the bell founders cast the first cannon
JI|Instrument Workshops|MEDIEVAL|60|19|Gem Cutting|Naked-Eye Observatories;Clockworks|Astrolabe:c|brass astrolabes, quadrants and sundials need a trade that makes them
JP|Alpine Hospices|MEDIEVAL|54|5|Invention|Pass Roads;Monasticism;Infirmaries|Mountaineering:a|Great St Bernard (c. 1050): shelter and rescue on the pass come before climbing for its own sake
JM|Assize of Measures|MEDIEVAL|M|1|Price Theory|Steelyard Balance;Common Law|Scientific Method:c|sworn measures and inspected weights (Assize of Bread and Ale, 1266): measurement one can trust
JF|Worsted Weaving|MEDIEVAL|M|3|Putting-Out System|Transhumance;Spinning Wheel||combed long wool (Worstead, Norfolk); required by Merino Breeding and Machine Combing
JF|Wool Staple|MEDIEVAL|M|5|Diasporas|Transhumance;Trade Fairs|Double-Entry Bookkeeping:c|the compulsory wool market (Staple of Calais, 1363); the wool merchants of Florence and Prato kept the first double-entry books
JD|Notarial Registers|MEDIEVAL|M|11|Dentistry|Property Registers;Charters;Paper|Jurisprudence:c|the notaries of Bologna and Genoa: the written, registered act
JV|Electoral Colleges|MEDIEVAL|M|13|Obstetrics|Ballot Tablets;Parliaments|Social Contract:c|the Venetian ducal election (1268), the conclave (1274), the Golden Bull (1356)
JL|Clock Chimes|MEDIEVAL|M|17|Bell Founding|Clockworks|Pendulum Clock:c|the striking and chiming turret clock
JH|Tide Tables|RENAISSANCE|65|11|Navigation||Heliocentrism:a|printed tide almanacs (Brouscon, 1540s); Galileo argued the motion of the Earth from the tides
JY|Punchcutting|RENAISSANCE|76|19|Decipherment|Printing Press;Metallurgy|Journalism:c|steel punches, matrices and cast type (Griffo, Garamond, Caslon): type in quantity for the press
JF|Merino Breeding|RENAISSANCE|77|1|Veterinary Schools|Selective Breeding;Worsted Weaving;Wool Staple|Ranching:c|the Spanish flock leaves Spain (Saxony 1765, Rambouillet 1786, New South Wales 1797)
JQ|Symbolic Algebra|RENAISSANCE|77|7|Plate Glass|Algebra;Printing Press|Mechanical Computation:c|letters for unknowns and constants (Viete, 1591): formulas a machine can be built to work
JL|Change Ringing|RENAISSANCE|77|11|Mutual Aid|Clock Chimes;Probability||ringing societies and the permutations of the bells (Stedman, 1668); required by Tuned Carillons
JT|Slate Quarrying|RENAISSANCE|77|15|Garden Cemeteries|Lead Roofing;Explosives|Suburbia:c|Welsh and Angevin slate: the roof of the terraced suburb
JE|Document Copying|RENAISSANCE|77|19|Punchcutting|Chancery;Stock Brokering|Typewriter:c|the letter-copying press (Watt, 1780) and the copy book
JO|Colour Theory|RENAISSANCE|R|1|Merino Breeding|Optics;Oil Painting|Synthetic Dyes:c|Newton's spectrum, Le Blon's three colours, Chevreul's law of contrast at the Gobelins dye works
JH|Hydrographic Survey|RENAISSANCE|R|3|River Regulation|Tide Tables;Marine Chronometer|Oceanography:c|the chart offices (Depot des cartes 1720, Hydrographic Office 1795) and the sounding lead
JO|Synthetic Pigments|RENAISSANCE|R|5|Factory System|Chemistry;Oil Painting|Impressionism:c|Prussian blue (1706), Scheele's green, cobalt blue (1802): the palette that plein-air painting needs
JQ|Number Theory|RENAISSANCE|R|7|Symbolic Algebra|Calculus||Fermat, Euler, Legendre, Gauss; two centuries later the arithmetic of primes guards secrets
JL|Tuned Carillons|RENAISSANCE|R|11|Change Ringing|Acoustics|National Symbols:c|the Hemony brothers tune bells on the lathe (Zutphen, 1644); the bell as the voice of a nation
JP|Carriage Passes|RENAISSANCE|R|15|Slate Quarrying|Alpine Hospices;Turnpike Roads|Package Tours:c|engineered pass roads for wheels (Brenner 1772, Col de Tende 1788, Simplon 1805)
JI|Dividing Engine|RENAISSANCE|R|17|Lighthouse Optics|Instrument Workshops;Sextant|Machine Tools:c|Ramsden's circular dividing engine (1773): graduation by machine, precision that can be copied
JD|Cadastral Survey|RENAISSANCE|R|19|Document Copying|Notarial Registers;Geodesy|Boulevard Planning:c|the parcel map of a whole country (Milan 1718-60, France 1807): expropriation needs it
JN|Ethnography|INDUSTRIAL|86|1|Criminology|Folklore Studies;Scientific Expeditions|Psychology:a|the description of peoples (ethnological societies, 1839-43); Wundt's psychology of peoples builds on it
JO|Colorimetry|INDUSTRIAL|87|19|Impressionism|Colour Theory;Spectroscopy|Expressionism:a|Maxwell's colour triangle (1860), Rood's Modern Chromatics (1879), Munsell (1905); colour television needs measured colour
JE|Vertical Filing|INDUSTRIAL|I|1|Scientific Management|Document Copying;Typewriter|Logistics:c|the filing cabinet (1893-98) and the card index: paperwork that scales
JQ|Set Theory|INDUSTRIAL|I|3|Statistical Mechanics|Number Theory|Abstract Mathematics:c|Cantor (1874) and Dedekind: the ground the abstract mathematics of 1900 stands on
JS|Block Signalling|INDUSTRIAL|I|5|Arc Lighting|Railroad;Telegraph|Traffic Control:c|one train in a section, signals interlocked with the points (Saxby, 1856; absolute block, 1870s)
JD|Title Registration|INDUSTRIAL|I|7|Free Ports|Cadastral Survey;Civil Service|Applied Economics:c|the Torrens title (South Australia, 1858): land as secure collateral
JV|Secret Ballot|INDUSTRIAL|I|11|Documentary Film|Electoral Colleges;Political Parties|Human Rights:c|the Australian ballot (1856): the secret vote later written into the Universal Declaration (art. 21)
JF|Machine Combing|INDUSTRIAL|I|13|Mendelian Inheritance|Merino Breeding;Jacquard Loom|Synthetic Fibers:c|Heilmann's and Lister's combs (1845-51) and the worsted mill; staple spinning carries over to man-made fibre
JP|Alpine Tunnels|INDUSTRIAL|I|15|Gas Liquefaction|Carriage Passes;Nitroglycerin;Railroad|Highway Systems:c|Mont Cenis (1871) and Gotthard (1882): compressed-air drills and dynamite
JU|Trained Nursing|INDUSTRIAL|I|17|Child Protection|Medicine|Modern Health Care:c|Kaiserswerth (1836), the Nightingale school (1860), district nursing (Liverpool, 1859)
JY|Hot Metal Typesetting|INDUSTRIAL|I|19|Perennial Irrigation|Punchcutting;Typewriter;Journalism|Propaganda:c|line-casting and single-type casting machines (1886-87): the mass daily paper
JN|Participant Observation|ATOMIC|102|3|Dada|Ethnography|Surrealism:a|fieldwork by living among people (Malinowski, 1915-18); the Paris surrealists and ethnographers shared a journal and a museum
JI|Mass Spectrometry|ATOMIC|102|13|Physical Chemistry|Dividing Engine;Electronics|Biological Warfare:a;Radiometric Dating:c|Aston's mass spectrograph (1919): isotopes weighed; trace analysis of agents; the tool of dating
JH|Echo Sounding|ATOMIC|102|17|Sonar|Hydrographic Survey|Radar:a;Deep Sea Exploration:c|the Fathometer and the Meteor expedition (1925-27): ranging by timed echo, at sea before in the air
NK|Reliability Engineering|ATOMIC|106|19|Semiconductors|Statistics|Personal Computers:a;Space Stations:c|the AGREE report (1957): failure rates designed down; machines for homes and for orbit must not need a mechanic
NF|Aviation Medicine|ATOMIC|107|9|Supersonic Flight|Pressure Physiology;Modern Health Care|Modern Warfare:a|pressure suits, g-suits, ejection and decompression: the pilot as the limiting part
JI|Chromatography|ATOMIC|108|7|Molecular Biology|Plastics|Genetics:a;DNA Sequencing:c|partition and paper chromatography (Martin and Synge, 1941-44): Chargaff's base ratios, Sanger's sequences
NF|Space Medicine|ATOMIC|108|11|Satellites|Aviation Medicine|Astronautics:a|Strughold's department (1949), the animal flights, the Moscow Institute of Biomedical Problems (1963)
JS|Automatic Train Control|ATOMIC|111|17|Microprocessor|Block Signalling;Feedback Control|Robotics:a;High-Speed Rail:c|cab signalling and automatic operation (Shinkansen ATC 1964, Victoria line 1968): the first public robot is a train
JR|Blood Banking|ATOMIC|118|5|Plastic Surgery|Cold Chain;Organ Transplantation||blood groups (1901), citrate (1914), the blood bank (Leningrad 1932, Chicago 1937), plasma fractionation
JV|Proportional Representation|ATOMIC|118|11|Game Theory|Secret Ballot;Political Parties||list systems and the single transferable vote (Belgium 1899, Ireland 1921); the theory of social choice
JD|Land Consolidation|ATOMIC|118|19|Occupational Safety|Title Registration;Green Revolution|Precision Agriculture:c|scattered strips redrawn into workable fields (Flurbereinigung, ruilverkaveling, remembrement)
JY|Phototypesetting|ATOMIC|A1|1|Digital Imaging|Hot Metal Typesetting;Photolithography||type set on film (Lumitype, 1949); required by Digital Typography
JY|Digital Typography|ATOMIC|A2|1|Phototypesetting|Personal Computers|Hypertext:c|outline fonts and page description (1977-85): every writer a typesetter
JR|Paramedicine|ATOMIC|A1|3|Welfare State|Blood Banking;Vertical Flight||mobile coronary care (Belfast, 1966), trained ambulance crews, air rescue; required by Trauma Systems
JR|Trauma Systems|ATOMIC|A2|3|Paramedicine|Intensive Care;Highway Systems|Medical Imaging:c|the trauma centre, the golden hour, triage by protocol (1966-76)
NM|Monument Protection|ATOMIC|A1|5|Underwater Habitats|Archeology;Nationalism||monument law and the charters of Athens (1931) and Venice (1964), the raising of the Vasa (1961); required by Digital Heritage
JN|Cultural Repatriation|ATOMIC|A2|5|Monument Protection|Participant Observation;Minority Rights|Digitization:c|the return of collections and remains (first laws 1989-90): research with consent, copies in place of trophies
JU|Intensive Care|ATOMIC|A1|11|Saturation Diving|Trained Nursing;Blood Banking||the Copenhagen polio epidemic (1952) and the first intensive care unit (Ibsen, 1953); required by Palliative Care
JU|Palliative Care|ATOMIC|A2|11|Intensive Care|Bioethics|Gerontology:c|St Christopher's Hospice (Saunders, 1967): care when cure is over
NX|Decimal Classification|ATOMIC|119|13|Laser Machining|Encyclopedism;Research Universities||Dewey (1876), the Universal Decimal Classification (1905), the card catalogue; required by Information Retrieval (layout arrow)
JH|Satellite Altimetry|ATOMIC|A1|15|Solid Propellants|Echo Sounding;Satellites;Radar|Satellite Navigation:c|Seasat (1978), Geosat, TOPEX/Poseidon: tides, the geoid and the sea floor measured from orbit; precise orbits for navigation
JD|Land Information Systems|ATOMIC|A2|15|Satellite Altimetry|Land Consolidation|E-Government:c|the digital cadastre and the parcel database (1970s-80s)
NL|Urban Mining|ATOMIC|A3|15|Land Information Systems|Recycling|Rare Earth Processing:c|the city as an ore body (Nanjo, 1988): metals from scrap electronics and old buildings
JE|Office Management|ATOMIC|A1|17|Mechanism Design|Vertical Filing;Management||Leffingwell (1917), the typing pool, the office landscape (1958); required by Telework
JE|Telework|ATOMIC|A2|17|Office Management|Computer Networks|Virtual Society:c|the telecommuting studies of 1973: the office leaves the building
NH|Single-Cell Protein|ATOMIC|A1|19|Family Planning|Petrochemicals;Molecular Biology|Cellular Agriculture:c|protein grown on methanol and gas (the Pruteen plant, 1979); mycoprotein; the first food without a field
JG|Vitrification|ATOMIC|A2|19|Single-Cell Protein|Nuclear Power;Technical Ceramics||high-level waste cast into glass (Marcoule, 1978); required by Decommissioning (layout arrow)
JG|Decommissioning|ATOMIC|A3|19|Vitrification|Robotics|Renewable Energy:c|reactors taken apart (Shippingport, 1989): the full life of a nuclear plant
NP|Peacekeeping|ATOMIC|A1|7|Opinion Polling|International Organizations;Human Rights||truce observers (UNTSO, 1948) and the first armed force between armies (UNEF, 1956); required by Humanitarian Demining and Peacebuilding
NP|Peacebuilding|ATOMIC|A2|7|Peacekeeping|||An Agenda for Peace (1992) and its forerunners (Namibia, 1989): disarmament, courts and schools after the ceasefire; required by Humanitarian Demining
NP|Humanitarian Demining|ATOMIC|A3|7|Peacebuilding|Robotics|Military Robotics:c|mine action after 1988 (Afghanistan, Cambodia, Mozambique): clearance to a civilian standard
NX|Information Retrieval|ATOMIC|A1|13|Decimal Classification|Computer Science;Information Theory|Knowledge Management:c|Mooers (1950), the Cranfield tests, the inverted index, the citation index (1964)
JN|Cross-Cultural Survey|ATOMIC|A2|13|Information Retrieval|Participant Observation|Computational Sociology:c|the Human Relations Area Files (Yale, 1949): cultures indexed, coded and compared
JV|Election Observation|ATOMIC|A3|13|Cross-Cultural Survey|Proportional Representation;International Organizations|Citizens' Assemblies:c|international observers and independent election commissions (Namibia 1989, Nicaragua 1990)
JI|Scanning Probe Microscopy|INFORMATION|122|3|Gene Manipulation|Mass Spectrometry;Electron Microscopy|Nanotechnology:a|the scanning tunnelling microscope (1981) and the atomic force microscope (1986): atoms seen and moved one by one
JQ|Proof Assistants|INFORMATION|123|17|Chaos Theory|Set Theory;Artificial Intelligence|Superstring Theory:a|Automath (1967), LCF, Coq (1989); computer-assisted proofs settled Feigenbaum's and Lorenz's questions; mathematics too large to check by hand
NX|Linked Data|INFORMATION|126|1|Genetic Biochemistry|Information Retrieval;Hypertext|Bioinformatics:a|shared identifiers and ontologies (the Gene Ontology, 1998; the semantic web, 2001): databases that answer each other
NM|Digital Heritage|INFORMATION|126|9|Virtual Reality|Monument Protection;World Heritage|3D Printing:a|laser scanning and photogrammetry of monuments (1990s): the measured copy, on screen and in the hand
NR|Reef Restoration|INFORMATION|133|7|Megacities|Conservation Biology;Aquaculture|Marine Architecture:a|coral gardening (Rinkevich, 1995), reef balls, seagrass and mangrove planting: building with living shorelines
JO|Colour Management|INFORMATION|129|15|Wearable Computers|Colorimetry;Digital Imaging|Organic Photonics:a|device profiles (ICC, 1993): the same colour on every screen and press; emissive displays are built to them
NK|Predictive Maintenance|INFORMATION|134|5|Asteroid Mining|Reliability Engineering;Machine Learning|Jovian Exploration:a|condition monitoring and prognostics (1990s-2010s): a probe that must work ten years unattended
JM|Quantum Standards|INFORMATION|134|9|Micromechanics|Assize of Measures;Atomic Timekeeping;Superconductors|Graphene Alloys:a|the Josephson volt and the quantum Hall ohm (1990), the SI on fixed constants (2019); graphene is the working resistance standard
JU|Care Robotics|NANOTECH|142|19|Gene Jurisprudence|Palliative Care;Automated Robotics|Rapid Recuperation:a|lifting, fetching and rehabilitation machines for the old and the sick (research since the 2000s)
JS|Virtual Coupling|NANOTECH|146|3|Supersonic Rails|Automatic Train Control;Mesh Networks|Skyroads:a|trains that run as radio-linked convoys at relative braking distance (European research, 2010s-20s): the proposal
JO|Structural Colour|NANOTECH|146|9|Amplified Wavelengths|Colour Management;Metamaterials|Quantum Computing:a|colour from structure, not from dye (photonic crystals and films): the cavities of photonic computing
NK|Self-Healing Materials|NANOTECH|146|13|Superstrong Alloys|Predictive Maintenance;Biomimetics|Ion Beams:a|microcapsule polymers (2001), self-healing concrete (2006), metals that mend radiation damage
NR|Ocean Alkalinity Enhancement|TRANSHUMAN|159|11|Gaia Ecology|Carbon Capture;Reef Restoration|Planetary Climate Engineering:c|ground silicate and lime added to the sea (Kheshgi, 1995): a real proposal, here carried out
JR|Emergency Preservation|TRANSHUMAN|163|9|Molecular Scanning|Trauma Systems;Cryonics||emergency preservation and resuscitation: the bleeding patient cooled to 10 C to buy an hour (trials from 2014); required by Synthetic Torpor
JG|Geological Disposal|TRANSHUMAN|163|11|Gossamer Structures|Decommissioning;Subterranean Exploration||WIPP (1999), Onkalo (2025): waste sealed in rock for 100,000 years; required by Waste Transmutation and Rolling Stewardship (layout arrow)
JQ|Automated Mathematics|TRANSHUMAN|163|17|Self-Repairing Machines|Proof Assistants;Language Models|Replicator Safeguards:c|machines that find and check proofs (autoformalisation, a research programme of the 2020s): safeguards proven, not tested
NH|Gas Fermentation|TRANSHUMAN|163|19|Solid-State Greenhouse|Single-Cell Protein;Carbon Capture||hydrogen-oxidising bacteria fed on hydrogen and carbon dioxide (NASA studies, 1960s; pilot plants, 2020s); required by Microbial Electrosynthesis
NH|Microbial Electrosynthesis|TRANSHUMAN|164|19|Gas Fermentation|Artificial Photosynthesis|Habitat Aquaculture:c|microbes fed with electrons at a cathode (Nevin and Lovley, 2010): feed and food from current
NL|Material Passports|TRANSHUMAN|164|1|Natural Capital Accounts|Urban Mining;Distributed Ledgers||every building a register of its materials (Buildings as Material Banks, 2015-19); required by Landfill Mining
NL|Landfill Mining|TRANSHUMAN|165|19|Microbial Electrosynthesis|Urban Mining;Material Passports|Earth Restoration:c|enhanced landfill mining (a European proposal of 2008-): the dumps of the industrial age leached, dug out and closed
NF|Synthetic Torpor|TRANSHUMAN|164|11|Emergency Preservation|Space Medicine|Generation Ships:c|induced hibernation for long voyages (NASA NIAC torpor habitat study, 2014; ESA, 2019-): a real proposal
JM|Relativistic Geodesy|TRANSHUMAN|164|15|Orbital Reflectors|Quantum Standards;Laser Cooling|Geosculpting:c|heights measured by the rate of optical clocks (Bjerhammar, 1985; first field tests 2018)
JG|Waste Transmutation|TRANSHUMAN|166|3|Nuclear Pulse Propulsion|Geological Disposal;Artificial Nucleosynthesis|Antimatter Production:c|partitioning and transmutation in accelerator-driven systems (a proposal since the 1990s): long-lived waste burnt short
NR|Assisted Evolution|TRANSHUMAN|166|15|Gene Drives|Reef Restoration;Genome Editing|Adaptive Radiation:c|selective breeding and conditioning of corals for warmer seas (van Oppen and Gates, 2015)
NM|Off-World Heritage|GALACTIC|171|19|Colony Dialects|Digital Heritage;Living Heritage|Ancestral Reconstruction:c|protection of the first landing sites and tracks (proposals since 2011; heritage clauses of 2020)
JG|Rolling Stewardship|GALACTIC|172|15|Interplanetary Federalism|Waste Transmutation;Deep-Time Semiotics|Existential Security:c|custody handed from generation to generation instead of forgetting (the proposal of the 1990s)
JP|Low-Energy Transfers|GALACTIC|172|17|Atmospheric Freeze-Out|Cycler Orbits|Orbital Engineering:c|the passes of the Solar System: the Interplanetary Transport Network through the Lagrange points (Lo and Ross, 1990s)
NH|Electro-Agriculture|GALACTIC|172|19|Atmospheric Freeze-Out|Microbial Electrosynthesis;Interplanetary Power Beaming|Artificial Planets:c|crops fed in the dark on acetate made by electrolysis (proposals of 2022-24): farming without sunlight
NK|Deep-Time Engineering|GALACTIC|173|1|Nanomorphic Troids|Self-Healing Materials;Millennial Institutions|Stellar Husbandry:c|machines designed for ten thousand years (the principles of the Clock of the Long Now; fifty-year probe studies): sober extrapolation
NR|Lunar Biorepository|GALACTIC|174|19|Perpetual Peace|Assisted Evolution;Cryopreservation|Jovian Terraforming:c|a passive cryogenic store of living cells in a permanently shadowed lunar crater (the proposal of 2024)
NF|Engineered Radioresistance|GALACTIC|176|19|Posthumanism|Synthetic Torpor;Extremophile Engineering|Artificial Stars:c|human cells protected by borrowed repair genes (the tardigrade Dsup protein, 2016; proposals of 2018)
JM|Pulsar Timescale|GALACTIC|176|17|Hypertelescopes|Relativistic Geodesy;Pulsar Navigation|Stellar Computing:c|a timescale kept by millisecond pulsars (proposed 1991, demonstrated 2012): one clock for a whole system
"""


def tech_type(name):
    import re
    return 'TECH_HZ_' + re.sub(r'[^A-Z0-9]+', '_', name.upper()).strip('_')


def rows():
    out = []
    for ln in ROWS.strip().splitlines():
        f = [x.strip() for x in ln.split('|')]
        if len(f) != 9:
            raise SystemExit('bad row: ' + ln)
        th, name, era, slot, row, or_, ands, to, why = f
        out.append({'thread': th, 'name': name, 'type': tech_type(name), 'era': era, 'slot': slot, 'row': int(row),
                    'or': or_, 'and': [a for a in ands.split(';') if a],
                    'to': [tuple(t.rsplit(':', 1)) for t in to.split(';') if t], 'why': why})
    return out


def add(N, COLUMNS):
    for key in ('C', 'M', 'R', 'I', 'A1', 'A2', 'A3'):
        a, k, era, note = COLS[key]
        COLUMNS.append((a, note))
    for r in rows():
        slot = r['slot']
        if slot in COLS:
            a, k, era, note = COLS[slot]
            slot = '%d+%d' % (a, k)
        else:
            slot = int(slot)
        N(r['type'], slot, r['row'], r['or'], r['and'], r['to'], name=r['name'], era=r['era'], note=r['why'],
          thread=r['thread'])
