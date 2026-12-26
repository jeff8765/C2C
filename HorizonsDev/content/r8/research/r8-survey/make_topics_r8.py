# -*- coding: utf-8 -*-
"""Writes HZ\\content\\r8\\pack_topics_r8.md from
    pack_batches_r8.tsv            (survey_r8.py: per batch counts + example names, read from the LIVE module files)
    themes_final_r8.tsv            (the open themes, hand-written)
    check_themes_final_r8.txt      (theme_check_r8.py themes_final_r8.tsv: live names hit per theme, collisions)
Run after survey_r8.py and theme_check_r8.py.
"""
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
R8 = os.path.dirname(os.path.dirname(HERE))

ROUNDS = [
    ('Round 1 (2026-11-10)', [
        ('HP', 'Prehistoric wonders and first crafts (footprints, flutes, kilns, cairns)'),
        ('HA', 'Ancient wonders (Jericho, Newgrange, Djoser, Punt, Ur, Nebra disc)'),
        ('HC', 'Classical wonders (Euclid, scytale, Royal Road, Pantheon, Dujiangyan, Domesday)'),
        ('HR', 'Renaissance wonders (Gutenberg, Royal Society, Encyclopedie, Kew, Potosi mint, Manila galleon)'),
        ('HI', 'Industrial wonders (Suez, Panama, Brooklyn Bridge, Underground, Nobel, Tour de France)'),
        ('HT', 'Early-modern / atomic wonders (Bletchley, Kitty Hawk, Haber-Bosch, Chain Home, Arecibo)'),
        ('HN', 'Information / nano wonders (Skunk Works, NIF, CRISPR, WWW, LIGO, OSIRIS-REx)'),
        ('HL', 'Legacy sets: National Wonders that crown a set of earlier wonders'),
        ('IG', 'Uranus and Neptune: ice-giant buildings and two wonders'),
        ('RS', 'Space trade goods (resources) and the buildings that make and use them'),
        ('EV', 'Space-age events: first colonies, storms, blights, quakes'),
        ('UN', 'Space units: freighters, tankers, infantry, corvettes'),
        ('PD', 'Sol guide pages (Pedia concepts)'),
        ('XX', 'Generated guide pages'),
    ]),
    ('Round 2 (2026-11-11)', [
        ('FW', 'Future-era Earth wonders (Destination Earth, Quantum Internet, Sahara Forest, Tatlin\'s Tower)'),
        ('EE', 'Events of the early ages (long winter, strangers at the fire, plague ship)'),
        ('EL', 'Events of the later ages (bulb mania, longitude prize, gauge war, radio panic)'),
        ('UA', 'Units of the ages (houndsman, bonesetter, longship, dhow, survey party, response team)'),
        ('PJ', 'Projects (Transit of Venus, Prime Meridian, smallpox eradication, Spaceguard)'),
        ('LD', 'Leaders and civilizations (Scythians, Tibet, Poland, Benin + 8 leaders for existing civs)'),
        ('XY', 'Generated guide pages'),
    ]),
    ('Round 3 "Orbitals" (2026-11-12)', [
        ('OH', 'Habitat hulls, life support and per-citizen districts for orbital megacities'),
        ('OW', 'Orbital wonders and national wonders (Noordung\'s Wheel, Island One, Aldrin cyclers)'),
        ('OP', 'Power beaming and orbital trade goods'),
        ('OT', 'Open-space tile improvements (habitat outposts, clusters, flotillas, mirror swarms)'),
        ('OU', 'Seed ships and liners'),
        ('OE', 'Orbital events (census days, first rain, day-length vote)'),
        ('OG', 'Guide pages, hints, great-people names'),
    ]),
    ('Round 4 "Curiosities" (2026-11-12)', [
        ('QF', 'Follies (Nero\'s dining room, Dunmore Pineapple, Winchester house, Big Duck)'),
        ('QC', 'Cabinets of curiosity (Phaistos disc, Voynich, Kunstkammer, Barnum, escape room)'),
        ('QP', 'Touring troupes with the Perform action (bone-flute band to zero-g acrobats)'),
        ('QA', 'Happy accidents (natron beach, Eureka, mauve, accidental lens)'),
        ('QH', 'Hoaxes, manias and bloodless wars (dancing plague, Pig War, spaghetti harvest)'),
        ('QZ', 'Famous animals (Bucephalus, Hachiko, Clever Hans, Emu War) and their memorials'),
        ('QG', 'Guide pages, hints, great-people names'),
    ]),
    ('Round 5 "Epics" (2026-11-12)', [
        ('SR', 'World races with one-of-a-kind trophies (Golden Milestone, Polheim, Orteig Prize, Golden Record)'),
        ('SA', 'Sagas: the Book, the Sky, the Wing (relics and crowns)'),
        ('SB', 'Sagas: the Road, the Map, the Healer (relics and crowns)'),
        ('SG', 'Guide pages, hints, great-people names'),
    ]),
    ('Round 6 "Atlas" (2026-11-13)', [
        ('AN', '28 natural wonders of the Earth (map features with own 3D models)'),
        ('AS', '18 natural wonders of the Solar System'),
        ('AB', 'Wonder-of-Nature landmark buildings'),
        ('AV', 'True stories of the Earth wonders'),
        ('AW', 'True stories of the space wonders'),
        ('AY', 'The Great Survey (Python decision)'),
        ('AP', '8 civilizations + 9 leaders (Dai Viet, Majapahit, Chola, Kush, Swahili, Kongo, Phoenicia, Armenia)'),
        ('AQ', '8 civilizations + 8 leaders (Georgia, Hungary, Venice, Huns, Mapuche, Shawnee, Haiti, Gran Colombia)'),
        ('AA', 'Spirit of the Age: one of three spirits per era'),
        ('AO', 'Great telescopes, probes and the reports that come back'),
        ('AX', 'Worldship Yard, departure halls, six worldships, letters home'),
        ('AG', 'Guide pages, hints, great-people names'),
    ]),
    ('Round 7 "Tapestry" (2026-11-14)', [
        ('TX', 'The weave: 141 technologies in 19 threads; re-homes; the Old Books / Prospectors questions'),
        ('TL', 'the Loom: fibres, cloth, dyes'),
        ('TH', 'the Hearth: food and drink'),
        ('TN', 'the Tally: number and computation'),
        ('TC', 'the Chart: maps, travel, position, pilgrimage'),
        ('TK', 'the Hour: clocks and time'),
        ('TQ', 'the Keel: ships and the sea'),
        ('TM', 'the Remedy: medicine and public health'),
        ('TS', 'the Song: music and performance'),
        ('TJ', 'the Scales: law and rights'),
        ('TP', 'the Purse: money and trade'),
        ('TA', 'the Arch: building and water engineering'),
        ('TF', 'the Furrow: farming'),
        ('TG', 'the Forge: fire, metal, materials'),
        ('TW', 'the Word: signals, books, press, networks'),
        ('TU', 'the Lamp: learning and its institutions'),
        ('TB', 'the Naturalist: natural history, Earth and life sciences'),
        ('TE', 'the Engine: power and energy'),
        ('TO', 'the Orbit: living off the Earth'),
        ('TD', 'the Deep: the far Solar System and the road beyond'),
        ('TV', 'Civics (29) and the Justice category'),
        ('TI', 'Civics (41) and the Foreign Affairs category'),
        ('TR', '17 map resources and the buildings that need them'),
        ('ZA', 'True stories (21 triggers)'),
        ('ZB', 'True stories (18 triggers)'),
        ('ZC', 'True stories (18 triggers)'),
        ('TY', 'Guide pages "Tapestry 1-48", hints, great-people names'),
    ]),
]


def tsv(path):
    with io.open(path, encoding='utf-8') as f:
        hdr = f.readline().rstrip('\n').split('\t')
        return [dict(zip(hdr, l.rstrip('\n').split('\t'))) for l in f if l.strip()]


def main():
    batches = dict((r['batch'], r) for r in tsv(os.path.join(HERE, 'pack_batches_r8.tsv')))
    themes = tsv(os.path.join(HERE, 'themes_final_r8.tsv'))
    hits = {}
    taken = {}
    cur = None
    with io.open(os.path.join(HERE, 'check_themes_final_r8.txt'), encoding='utf-8') as f:
        for line in f:
            m = re.match(r'^(G\d+)\t.*\thits (\d+): ?(.*)$', line.rstrip('\n'))
            if m:
                cur = m.group(1)
                hits[cur] = (int(m.group(2)), m.group(3))
                continue
            m = re.match(r'^\s+TAKEN: (.*)$', line.rstrip('\n'))
            if m and cur:
                taken[cur] = m.group(1)
    o = []
    o.append('# What the Horizons pack already covers (rounds 1-7), and what nobody covers yet')
    o.append('')
    o.append('Written by `research\\r8-survey\\make_topics_r8.py` from the LIVE module files (`survey_r8.py` -> '
             '`pack_batches_r8.tsv`: counts and examples per batch file `Horizons_<B>_*.xml`), the round guides and '
             '`content\\r7\\THREADS_R7.tsv` (themes). Re-run after round 8: `python survey_r8.py`, '
             '`python theme_check_r8.py themes_final_r8.tsv`, `python make_topics_r8.py`.')
    o.append('')
    o.append('Counts are entries in the live files (building_REG = ordinary building, building_NW / building_WW = '
             'National / World Wonder, eventtrigger / event = trigger / event-choice entries, concept = guide page).')
    o.append('')
    o.append('## Part 1 - topic digest per round and batch')
    o.append('')
    seen = set()
    for title, rows in ROUNDS:
        o.append('### ' + title)
        o.append('')
        for b, theme in rows:
            seen.add(b)
            r = batches.get(b)
            if r is None:
                o.append('- **%s** - %s. (no live entries of the counted kinds)' % (b, theme))
                continue
            ex = r['examples']
            o.append('- **%s** - %s. [%s]%s' % (b, theme, r['counts'], (' Examples: ' + ex) if ex else ''))
        o.append('')
    rest = sorted(set(batches) - seen)
    if rest:
        o.append('Batches in the live files that no round list above names: ' + ', '.join(rest))
        o.append('')
    o.append('## Part 2 - %d open themes (neither the core mod nor the pack covers them well)' % len(themes))
    o.append('')
    o.append('Each theme was checked with `theme_check_r8.py` against `names_existing_r8.tsv` (every live name of '
             'buildings, units, civics, projects, resources, techs, improvements, promotions, specialists, features, '
             'corporations, heritage, routes and event-trigger titles; whole-word keyword search). "Live hits" are the '
             'names that share a keyword - read them before you design (some are only near misses). Every example '
             'name below is checked to be UNUSED as an exact name in the game (any kind, live, dead or not loaded) - '
             'still run the validator\'s name check on the final names.')
    o.append('')
    o.append('| # | theme | eras | kinds | example names (all unused) | live hits (keyword) |')
    o.append('|---|---|---|---|---|---|')
    for t in themes:
        h = hits.get(t['id'], (0, ''))
        hs = h[1]
        if len(hs) > 160:
            hs = hs[:160].rsplit(';', 1)[0] + ' ...'
        tk = taken.get(t['id'], '-')
        note = '' if tk == '-' else ' TAKEN: ' + tk
        o.append('| %s | %s | %s | %s | %s%s | %d%s |' % (t['id'], t['theme'], t['era'], t['kinds'], t['examples'],
                                                       note, h[0], (': ' + hs) if hs else ''))
    o.append('')
    with io.open(os.path.join(R8, 'pack_topics_r8.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(o) + '\n')
    print('wrote pack_topics_r8.md: %d themes, %d batches' % (len(themes), len(batches)))


if __name__ == '__main__':
    main()
