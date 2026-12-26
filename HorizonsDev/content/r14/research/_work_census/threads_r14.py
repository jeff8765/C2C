"""threads_r14.tsv: every thread of rounds 7, 8, 11, 12 (+ wonder batches and other rounds' themes), live columns."""
import csv
import os
import re
import sys
from collections import defaultdict

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
C = os.path.join(HZ, 'content')
OUT = sys.argv[1]
P = list(csv.DictReader(open(os.path.join(C, 'r12', 'TECH_PLAN_R12.tsv'), encoding='utf-8'), delimiter='\t'))
L = {r['type']: r for r in csv.DictReader(open(os.path.join(OUT, 'techs_live_r14.tsv'), encoding='utf-8'), delimiter='\t')}
B = {r['batch']: r for r in csv.DictReader(open(os.path.join(OUT, 'pack_batches_r14.tsv'), encoding='utf-8'), delimiter='\t')}
names = {}
for r in csv.DictReader(open(os.path.join(C, 'r7', 'THREADS_R7.tsv'), encoding='utf-8'), delimiter='\t'):
    names[r['batch']] = (r['thread'], r['scope'])
for f, rx in (('ROUND8_GUIDE.md', r'^\| ([A-Z]{2}) \| (the [^|]+?) \| ([^|]+?) \|'), ('ROUND11_GUIDE.md', r'^\| ([A-Z]{2}) \| (the [^|]+?) \| [A-Z]+ \| ([^|]+?) \|')):
    for line in open(os.path.join(C, f), encoding='utf-8'):
        m = re.match(rx, line)
        if m and m.group(1) not in names:
            names[m.group(1)] = (m.group(2).strip(), m.group(3).strip())
names['KT'] = ('Earthworks', 'canals, dams, dikes, polders, terraforming (round 12)')
techs = defaultdict(list)
rnd = {}
for r in P:
    techs[r['thread']].append(r['type'])
    rnd[r['thread']] = r['round']
rows = []
for th, ts in sorted(techs.items(), key=lambda x: (int(rnd[x[0]]), x[0])):
    cols = sorted((int(L[t]['col']), L[t]['name']) for t in ts if t in L)
    b = B.get(th, {})
    nm, scope = names.get(th, ('', ''))
    rows.append([th, 'r' + rnd[th], 'thread', nm, scope, str(len(cols)), str(cols[0][0]) if cols else '', str(cols[-1][0]) if cols else '',
                 '; '.join('%s %d' % (n, c) for c, n in cols), b.get('bld', ''), b.get('nw', ''), b.get('ww', ''), b.get('capstones', ''), b.get('ww_names', '')])
WB = [  # wonder / theme batches that are not threads (subject from the wonder names, round from integrate.BATCHES / guides)
    ('HP', 'r1', 'wonders', 'Prehistoric wonders', 'early humans, first art, first settlements'),
    ('HA', 'r1', 'wonders', 'Ancient wonders', 'Jericho to Ur: first cities, tombs, trade, games'),
    ('HC', 'r1', 'wonders', 'Classical-Medieval wonders', 'Euclid, Royal Road, Pantheon, Dujiangyan, Domesday'),
    ('HR', 'r1', 'wonders', 'Renaissance wonders', 'printing, academies, Potosi, bourse, botanic gardens'),
    ('HI', 'r1', 'wonders', 'Industrial wonders', 'canals, bridges, underground, sewers, armories'),
    ('HT', 'r1', 'wonders', 'Atomic wonders', 'aviation, radar, codebreaking, observatories'),
    ('HN', 'r1', 'wonders', 'Information wonders', 'labs, maglev, cables, AlphaGo, LIGO, CRISPR, the Web'),
    ('HL', 'r1', 'national wonders', 'landmark national wonders', '12 national wonders'),
    ('IG', 'r1', 'wonders', 'late landmarks', 'Globe of Miranda, Kuiper Gate'),
    ('FW', 'r2', 'wonders', 'future world wonders', 'real megaprojects and proposals, Nanotech-Stellar'),
    ('OW', 'r3', 'wonders', 'orbital wonders', 'space habitats and megastructures'),
    ('QF', 'r4', 'wonders', 'follies', 'eccentric buildings across history'),
    ('QC', 'r4', 'wonders', 'cabinets of curiosity', 'curiosities, automata, museums of wonders'),
    ('AO', 'r6', 'wonders', 'outbound', 'telescopes, probes, interstellar precursors'),
    ('XA', 'r8-10', 'wonders', 'the Almanac', 'calendars, instruments, music makers, cooperatives'),
    ('WT', 'r8-10', 'wonders', 'living worlds', 'terraformed gardens of the Moon and Mars'),
    ('BX', 'r9', 'wonders', 'Firmament Wonders I', 'Nanotech-era space wonders'),
    ('BY', 'r9', 'wonders', 'Firmament Wonders II', 'Transhuman-era space wonders'),
    ('BQ', 'r9', 'wonders', 'Firmament Wonders III', 'Stellar-era wonders'),
    ('FA', 'r8', 'wonders', 'new religions', 'shrines of the six pack religions'),
    ('PA', 'r11', 'wonders', 'wonders of Africa and the Near East', 'Meroe to Touba'),
    ('PB', 'r11', 'wonders', 'wonders of South and Southeast Asia', 'Iron Pillar to Istiqlal'),
    ('PC', 'r11', 'wonders', 'wonders of East and Central Asia', 'Mogao to FAST'),
    ('PF', 'r11', 'wonders', 'wonders of Europe', 'Tower of Hercules to Tallinn'),
    ('PG', 'r11', 'wonders', 'wonders of the Americas and Oceania', 'Monte Alban to Rothko Chapel'),
    ('PH', 'r11', 'wonders', 'wonders of the Solar System', 'future solar-system wonders'),
    ('KB', 'r12', 'wonders', 'great works of the land', 'canals, dams, polders (Earthworks)'),
    ('FD', 'r13 staged', 'wonders', 'flooded lands and Ice-Age sites', 'Ohalo II, Chauvet, Mezhyrich, Star Carr'),
    ('YA', 'r13 staged', 'wonders', 'climate history', 'Nilometer, Norse Greenland, Little Ice Age, Summit Station'),
    ('TR', 'r7', 'wonders', 'map resources', '2 wonders'),
]
for code, r, kind, nm, scope in WB:
    b = B.get(code, {})
    rows.append([code, r, kind, nm, scope, '', b.get('col_min', ''), b.get('col_max', ''), '', b.get('bld', ''), b.get('nw', ''), b.get('ww', ''), '', b.get('ww_names', '')])
OTHER = [
    ('r1', 'Horizons pack round 1', 'era wonders HP-HN, landmarks, events'),
    ('r2', 'second round', 'future wonders FW, units UA, projects PJ, events'),
    ('r3', 'Orbitals', 'orbital megacities, habitats, power beaming'),
    ('r4', 'Curiosities', 'follies, cabinets, touring troupes, true-story events'),
    ('r5', 'Epics', 'world races, sagas (events only)'),
    ('r6', 'Atlas', '46 natural wonders, Great Survey, 16 civs, outbound'),
    ('r9', 'Firmament', 'orbital-city parity: 374 space buildings, 55 WW, charters'),
    ('r10', 'Strata', 'several improvements per tile, layers'),
    ('r12', 'Worldwright', 'Earthworks: canals, dams, polders, terraforming, History screen'),
    ('r13', 'Deep Time', 'Ice-Age start + thaw, climate epochs, Anthropocene, flooded lands, Little Ice Age'),
]
for r, nm, scope in OTHER:
    rows.append(['-', r, 'round theme', nm, scope] + [''] * 9)
with open(os.path.join(OUT, 'threads_r14.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('\t'.join(['code', 'round', 'kind', 'name', 'subject', 'techs', 'col_min', 'col_max', 'techs_with_col', 'bld', 'nw', 'ww', 'capstone_nw',
                       'ww_names']) + '\n')
    for r in rows:
        f.write('\t'.join(str(x) for x in r) + '\n')
print(len(rows), 'threads', sum(1 for r in rows if r[2] == 'thread'))
