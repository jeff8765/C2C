"""T6 analysis (r14-bench, 2026-12-06): what the AI built / could build / adopted in the soak run (offline, read only).

    python -I t6_analyse.py <run>      reads HZ/bench/out/<run>/soak_*.tsv and bench.log
                                       -> R14/bench/runs/t6_<run>.txt
Era of a building = era of its PrereqTech in round 14's grid (bench/out/r14_T2b/tech_dump.tsv).
"""
import collections
import os
import re
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
R14 = os.path.join(HZ, 'content', 'r14')
run = sys.argv[1]
D = os.path.join(HZ, 'bench', 'out', run)
ERAS = ['Prehistoric', 'Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information', 'Nanotech',
        'Transhuman', 'Galactic']


def tsv(p):
    rows = [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8', errors='replace') if l.strip()]
    return [dict(zip(rows[0], r)) for r in rows[1:]]


tech = {r['type']: r for r in tsv(os.path.join(HZ, 'bench', 'out', 'r14_T2b', 'tech_dump.tsv'))}
ref = {r['type']: r for r in tsv(os.path.join(R14, 'bench', 'ref', 'r14_buildings.tsv'))}
civref = {r['type']: r for r in tsv(os.path.join(R14, 'bench', 'ref', 'r14_civics.tsv'))}


def era(b):
    t = ref[b]['prereq_tech']
    return int(tech[t]['era']) if t in tech else -1


def kind(b):
    r = ref[b]
    if 'CAPSTONE' in b:
        return 'capstone'
    if r['max_global'] == '1':
        return 'world wonder'
    if r['max_player'] == '1':
        return 'national wonder'
    return 'building'


built = tsv(os.path.join(D, 'soak_built.tsv'))
could = tsv(os.path.join(D, 'soak_could.tsv'))
civics = tsv(os.path.join(D, 'soak_civics.tsv'))
ladders = tsv(os.path.join(D, 'soak_ladders.tsv'))
switches = tsv(os.path.join(D, 'soak_switches.tsv'))
techs = tsv(os.path.join(D, 'soak_tech.tsv'))
civname = {r['player']: r['civ'].replace('CIVILIZATION_', '') + ' (%s cities)' % r['cities'] for r in techs}
out = []
w = out.append
log = open(os.path.join(D, 'bench.log'), encoding='utf-8', errors='replace').read()
for l in log.split('\n'):
    if l.startswith('R14A GRANT') or l.startswith('R14A END') or l.startswith('R14A SPACE') or l.startswith('R14A RECALC'):
        w(l)
w('')
# per player and era: could build (ever, distinct) vs built (distinct)
cb = collections.defaultdict(lambda: collections.defaultdict(set))
bb = collections.defaultdict(lambda: collections.defaultdict(set))
for r in could:
    cb[r['player']][era(r['building'])].add(r['building'])
for r in built:
    bb[r['player']][era(r['building'])].add(r['building'])
    cb[r['player']][era(r['building'])].add(r['building'])      # built = could build at some time
eras = sorted(set(e for p in cb.values() for e in p) | set(e for p in bb.values() for e in p))
w('## per civilization and era: round-14 buildings it could build (distinct, ever) / it built (distinct)')
w('player\t' + '\t'.join(ERAS[e] if 0 <= e < len(ERAS) else str(e) for e in eras) + '\ttotal')
tot_c = collections.Counter()
tot_b = collections.Counter()
for p in sorted(set(cb) | set(bb), key=int):
    cells = []
    sc = sb = 0
    for e in eras:
        c = len(cb[p][e])
        b = len(bb[p][e])
        sc += c
        sb += b
        tot_c[e] += c
        tot_b[e] += b
        cells.append('%d/%d' % (c, b))
    w('%s %s\t%s\t%d/%d' % (p, civname.get(p, '?'), '\t'.join(cells), sc, sb))
w('ALL\t' + '\t'.join('%d/%d' % (tot_c[e], tot_b[e]) for e in eras) + '\t%d/%d' % (sum(tot_c.values()), sum(tot_b.values())))
w('')
kinds = collections.Counter(kind(r['building']) for r in built)
w('## built, by kind (civilization x building pairs): %s' % dict(kinds))
bycnt = collections.Counter(r['building'] for r in built)
for k in ('world wonder', 'national wonder', 'capstone'):
    xs = sorted(b for b in bycnt if kind(b) == k)
    w('%s built (%d): %s' % (k, len(xs), ', '.join('%s x%d [%s]' % (b.replace('BUILDING_HZ_', ''), bycnt[b], ref[b]['batch']) for b in xs)))
xs = sorted(((n, b) for b, n in bycnt.items() if kind(b) == 'building'), reverse=True)
w('ordinary buildings built (%d distinct): %s' % (len(xs), ', '.join('%s x%d' % (b.replace('BUILDING_HZ_', ''), n) for n, b in xs[:60])))
couldset = set(r['building'] for r in could) | set(bycnt)
never = sorted(b for b in couldset if b not in bycnt)
w('buildable by some civilization but never built (%d): by kind %s' % (len(never), dict(collections.Counter(kind(b) for b in never))))
w('  wonders / capstones among them: %s' % ', '.join(b.replace('BUILDING_HZ_', '') for b in never if kind(b) != 'building'))
unreach = sorted(b for b in ref if b not in couldset)
w('never buildable anywhere in the run (%d): by era %s' % (len(unreach), dict(collections.Counter(ERAS[era(b)] if era(b) >= 0 else '?' for b in unreach))))
w('  of them in eras <= Information: %s' % ', '.join('%s [%s]' % (b.replace('BUILDING_HZ_', ''), ref[b]['batch']) for b in unreach if 0 <= era(b) <= 7))
w('')
# civics
w('## round-14 civics: adoptions and switches')
adopt = collections.defaultdict(set)
first = {}
for r in civics:
    if r['to'] in civref:
        adopt[r['to']].add(r['player'])
        first.setdefault(r['to'], r['turn'])
for c in sorted(civref):
    w('%-40s %-26s adopted by %2d civilizations %s' % (c.replace('CIVIC_HZ_', ''), civref[c]['option'].replace('CIVICOPTION_', ''), len(adopt[c]),
                                                       ('(first turn %s)' % first[c]) if c in first else ''))
w('')
w('## flip-flops: a civilization returning to a civic it left in the same category (A > B > A), and switches per category')
seq = collections.defaultdict(list)
for r in civics:
    seq[(r['player'], r['option'])].append((r['turn'], r['from'], r['to']))
ff = []
for (p, o), s in seq.items():
    hist = []
    for t, a, b in s:
        if a != 'START' and (not hist or hist[-1] != a):
            hist.append(a)
        if b in hist and (not hist or hist[-1] != b):
            ff.append((p, o, t, a, b))
        if not hist or hist[-1] != b:
            hist.append(b)
w('flip-flops touching a round-14 civic: %d' % len(ff))
for x in ff[:30]:
    w('  player %s %s turn %s: %s -> %s' % x)
sw = collections.Counter()
for r in switches:
    sw[r['option']] += int(r['switches'])
w('switches per category (all civilizations, all civics): %s' % dict(sw.most_common()))
w('')
w('## ladder sequences (pack ladders)')
for r in ladders:
    w('%s %s %s: %s' % (r['player'], civname.get(r['player'], '?'), r['option'].replace('CIVICOPTION_', ''), r['sequence'].replace('CIVIC_HZ_', '').replace('CIVIC_', '')))
open(os.path.join(R14, 'bench', 'runs', 't6_%s.txt' % run), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
