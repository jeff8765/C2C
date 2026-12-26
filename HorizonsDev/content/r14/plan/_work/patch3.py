import io
E = [
('threads_a.py', "Wool Staple | Wool Staple | the one lawful market: +gold %, +trade routes | -> Wool Warehouse", "Staple Hall | Wool Staple | the one lawful market: +gold %, +trade routes | -> Wool Warehouse"),
('threads_a.py', "bales classed and stored: +gold, +trade | <- Wool Staple", "bales classed and stored: +gold, +trade | <- Staple Hall"),
('threads_a.py', """Ulugh Beg Observatory | 1420 | Instrument Workshops | the 40-metre meridian arc of Samarkand: an instrument as large as a building | cand
Jantar Mantar | 1734 | Dividing Engine | Jai Singh's masonry instruments, the largest sundial on Earth | cand""",
"""Maragheh Observatory | 1259 | Instrument Workshops | al-Tusi's observatory and the workshop of al-Urdi, who wrote down how each instrument was built | new
Dollond Optical Shop | 1758 | Dividing Engine | the London shop of the achromatic lens, instrument maker to every observatory of Europe | anchor"""),
('threads_b.py', "Counting House | Document Copying | high desks and ledgers: +gold, +trade | -> Clerical Office", "Scrivener's Office | Document Copying | high desks, fair copies and ledgers: +gold, +trade | -> Clerical Office"),
('threads_b.py', "<- Counting House", "<- Scrivener's Office"),
('threads_b.py', "Typing Pool | Office Management", "Stenographers' Bureau | Office Management"),
('threads_b.py', "Shinkansen General Control Centre | 1964 | Automatic Train Control | one room in Tokyo that sees and commands every train of the line | new", "VAL Metro of Lille | 1983 | Automatic Train Control | the first metro without drivers: trains a minute apart, run by the track itself | new"),
('threads_b.py', "Argo Float Array | 2000 | Satellite Altimetry | four thousand drifting profilers that measure the upper ocean every ten days | cand", "TOPEX/Poseidon | 1992 | Satellite Altimetry | the radar altimeter that mapped the level of every ocean to three centimetres, every ten days for thirteen years | new"),
('threads_b.py', "Pilots' Guild Hall | Tide Tables | sworn pilots for the bar and the channel: +trade route yield by sea | -", "Bar Pilots' Lookout | Tide Tables | sworn pilots wait for the tide over the bar: +trade route yield by sea | -"),
('threads_b.py', "Tide Gauge House | Hydrographic Survey | the float and the clockwork pen: +research, +flood warning | <- Harbour Tide Pole", "Harbour Datum Office | Hydrographic Survey | the self-recording gauge and the chart datum: +research, +flood warning | <- Harbour Tide Pole"),
('threads_b.py', "-> Tide Gauge House", "-> Harbour Datum Office"),
('threads_b.py', "Phonogram Archive | Participant Observation | songs and speech on wax cylinders: +culture, +research | -> Sound and Film Archive", "Phonogram Archive | Participant Observation | songs and speech on wax cylinders: +culture, +research | -"),
('threads_b.py', "Sound and Film Archive | Cross-Cultural Survey | recordings kept and copied: +culture | <- Phonogram Archive", "Ethnographic Film Unit | Cross-Cultural Survey | daily life filmed and kept: +culture, +education | -"),
('threads_b.py', "Antarctic Treaty | 1959 | Peacekeeping | a continent without arms, open to inspection by any party | cand", "UNTAG Namibia Mission | 1989 | Peacebuilding | eight thousand soldiers, police and election staff who saw a country from war to its first vote in one year | new"),
('threads_c.py', """Library of Congress | 1800 | Decimal Classification | the largest library on Earth, and the printed catalogue cards it sold to every other one from 1901 | cand
Science Citation Index | 1964 | Information Retrieval | Garfield's index of who cites whom: the literature as a network | new""",
"""Index Medicus | 1879 | Decimal Classification | Billings's monthly index of the world's medical journals, kept up for 125 years | new
National Union Catalog | 1968 | Information Retrieval | 754 folio volumes: every book printed before 1956 and the libraries that hold it | new"""),
('threads_c.py', "Kalundborg Symbiosis | 1972 | Urban Mining | a power station, a refinery, a plasterboard works and a town that live on each other's waste | new", "Freshkills Park | 2036 | Landfill Mining | the largest dump on Earth capped, drained of its gas and made into 890 hectares of park | new"),
('threads_c.py', "Carbon Dioxide Feedstock Works | Gas Fermentation", "Flue Gas Feed Plant | Gas Fermentation"),
]
for fn, a, b in E:
    s = io.open(fn, encoding='utf-8').read()
    assert a in s, (fn, a[:50])
    io.open(fn, 'w', encoding='utf-8', newline='\n').write(s.replace(a, b))
print('ok')
