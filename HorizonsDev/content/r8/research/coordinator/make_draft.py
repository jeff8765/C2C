"""Build content\\r8\\TECH_DRAFT_R8.tsv from the scouts' candidate tables and the coordinator's picks.

usage: python make_draft.py            (writes the draft, prints counts per thread and era)

PICKS: scout domain -> (thread code, thread name, [display names in thread order]).
A name that is not found in the scouts' tables is reported and the script exits with 1.
"""
import csv
import glob
import io
import os
import sys

R8 = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

PICKS = [
    ('arena', 'CA', 'the Arena', ['Ball Games', 'Playing Cards', 'Horse Racing', 'Sports Federations',
                                  'Electronic Games', 'Game-Playing Machines', 'Robot Leagues']),
    ('brush', 'CB', 'the Brush', ['Figurines', 'Fresco Painting', 'Landscape Painting', 'Public Museums',
                                  'Lithography', 'Comics', 'Generative Art']),
    ('stage', 'CS', 'the Stage', ['Ritual Masks', 'Puppetry', 'Mystery Plays', 'Stagecraft', 'Variety Theatre',
                                  'Immersive Cinema']),
    ('tale', 'CT', 'the Tale', ['Epic Poetry', 'Historiography', 'Translation Movement', 'The Novel',
                                'Folklore Studies', 'Science Fiction', 'Deep-Time Archives']),
    ('inn', 'CI', 'the Inn', ['Public Baths', 'Merchant Inns', 'Grand Tour', 'Seaside Resorts', 'Package Tours',
                              'Theme Parks', 'World Heritage']),
    ('lens', 'CL', 'the Lens', ['Catoptrics', 'Achromatic Lenses', 'Spectroscopy', 'Electron Microscopy',
                                'Photolithography', 'Adaptive Optics', 'Exo-Earth Imaging']),
    ('flask', 'CF', 'the Flask', ['Perfumery', 'Mineral Acids', 'Pneumatic Chemistry', 'Heavy Chemicals',
                                  'Periodic Law', 'Petrochemicals', 'Molecular Machines']),
    ('mine', 'CM', 'the Mine', ['Fire-Setting', 'Mine Drainage', 'Silver Amalgamation', 'Oil Drilling',
                                'Open-Pit Mining', 'Ocean-Floor Mining', 'Mercury Disassembly']),
    ('wheel', 'CW', 'the Wheel', ['Sledges', 'Turnpike Roads', 'Streetcars', 'Traffic Control', 'High-Speed Rail',
                                  'Electric Vehicles', 'Pressurized Rovers']),
    ('wing', 'CV', 'the Wing', ['Kites', 'Aerodynamics', 'Airlines', 'Air Traffic Control', 'Reusable Launchers',
                                'In-Space Assembly', 'Cycler Orbits']),
    ('seal', 'CD', 'the Seal', ['Census', 'Provincial Administration', 'Chancery', 'Resident Embassies',
                                'International Organizations', 'E-Government', 'Commons Governance',
                                'Interplanetary Federalism']),
    ('shadow', 'CH', 'the Shadow', ['Spycraft', 'Cryptanalysis', 'Modern Policing', 'Secret Services',
                                    'Signals Intelligence', 'Space Domain Awareness', 'Post-Quantum Cryptography']),
    ('wall', 'CR', 'the Wall', ['Fortification', 'Castle Building', 'Bastion Fortification',
                                'Integrated Air Defense', 'Missile Defense', 'Asteroid Deflection',
                                'Directed-Energy Deflection']),
    ('bell', 'CU', 'the Bell', ['Famine Relief', 'Quarantine', 'Building Codes', 'Sea Rescue', 'Civil Defense',
                                'Space Weather Forecasting', 'Existential Risk Studies', 'Civilizational Refuges']),
    ('altar', 'CP', 'the Altar', ['Asceticism', 'Scholasticism', 'Toleration', 'Comparative Religion', 'Cosmism',
                                  'Bioethics', 'Astroethics']),
    ('beast', 'CZ', 'the Beast', ['Honey Hunting', 'Draught Animals', 'Menageries', 'Zoological Gardens',
                                  'Ethology', 'Rewilding', 'Assisted Migration']),
    ('garden', 'CG', 'the Grove', ['Paradise Gardens', 'Glasshouses', 'Landscape Gardens', 'Silviculture',
                                   'Public Parks', 'Gene Banks', 'Ecopoiesis']),
    ('cloud', 'CC', 'the Cloud', ['Wind Rose', 'Rain Gauges', 'Climatology', 'Upper-Air Soundings',
                                  'Atmospheric Chemistry', 'Solar Geoengineering',
                                  'Planetary Climate Engineering']),
    ('home', 'CO', 'the Home', ['Window Glass', 'Water Closets', 'Home Appliances', 'Air Conditioning', 'Suburbia',
                                'Home Automation', 'Grown Architecture']),
    ('mind', 'CN', 'the Mind', ['Memory Arts', 'Psychiatry', 'Neurology', 'Psychoanalysis', 'Cognitive Science',
                                'Artificial Intelligence', 'Language Models', 'Memory Prostheses',
                               'Machine Ethics']),
]

# display-name changes decided by the coordinator (scout name -> final name); the Type stays the scout's
RENAMES = {
    'Streetcars': 'Electric Tramways',     # live building BUILDING_STREET_CARS "Street Cars" (2026-11-14 23:10)
}

# destiny picks are appended by picks_late.py-style entries once the Stellar scout has reported
LATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'picks_late.tsv')   # domain, code, thread, name


def load():
    rows = {}
    for p in sorted(glob.glob(os.path.join(R8, 'scout', 'candidates_*.tsv'))):
        with open(p, encoding='utf-8', errors='replace', newline='') as f:
            for r in csv.DictReader(f, delimiter='\t'):
                d = (r.get('domain') or '').strip().lower()
                n = (r.get('name') or '').strip()
                rows[(d, n.lower())] = r
    return rows


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    rows = load()
    picks = [(d, c, t, n) for d, c, t, names in PICKS for n in names]
    if os.path.exists(LATE):
        with open(LATE, encoding='utf-8') as f:
            for line in f:
                line = line.rstrip('\n')
                if not line.strip() or line.startswith('#'):
                    continue
                d, c, t, n = line.split('\t')[:4]
                picks.append((d.strip().lower(), c.strip(), t.strip(), n.strip()))
    out = []
    missing = []
    for d, c, t, n in picks:
        r = rows.get((d, n.lower()))
        if r is None:
            missing.append('%s / %s' % (d, n))
            continue
        nm = (r.get('name') or '').strip()
        out.append([c, (r.get('type') or '').strip(), RENAMES.get(nm, nm),
                    (r.get('era') or '').strip().upper(), (r.get('from') or '').strip(),
                    (r.get('also') or '').strip(), (r.get('to') or '').strip(),
                    (r.get('note') or '').strip().replace('\t', ' ')])
    if missing:
        print('NOT FOUND in the scouts\' tables:')
        for m in missing:
            print('  ' + m)
        sys.exit(1)
    types = [o[1] for o in out]
    dup = sorted(set(x for x in types if types.count(x) > 1))
    if dup:
        print('duplicate types: %s' % dup)
        sys.exit(1)
    path = os.path.join(R8, 'TECH_DRAFT_R8.tsv')
    with open(path, 'w', encoding='utf-8', newline='') as f:
        f.write('thread\ttype\tname\tera\tfrom\talso\tto\tnote\n')
        for o in out:
            f.write('\t'.join(o) + '\n')
    per_thread = {}
    per_era = {}
    for o in out:
        per_thread[o[0]] = per_thread.get(o[0], 0) + 1
        per_era[o[3]] = per_era.get(o[3], 0) + 1
    print('wrote %s: %d technologies' % (path, len(out)))
    print('per thread: ' + ', '.join('%s %d' % (k, v) for k, v in sorted(per_thread.items())))
    order = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC',
             'INFORMATION', 'NANOTECH', 'TRANSHUMAN', 'STELLAR']
    print('per era: ' + ', '.join('%s %d' % (e[:3], per_era.get(e, 0)) for e in order))


main()
