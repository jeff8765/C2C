# -*- coding: utf-8 -*-
"""Round 10: the game's help text of round 10 for the catalogue, and nothing else.

    python merge_dump_r10.py

The game wrote it with round 10 INSTALLED (bench\\out\\r10_dump\\help_dump_more_r10.tsv, 2026-11-17 16:43; round 9's row
format: kind, Type, name, text with newlines as \\n): 87 improvement rows (getImprovementHelp: the 45 complementary types
and 42 primaries), 93 build rows (CvBuildInfo.getHelp), 1 option row. The page keeps every row of rounds 1-9 exactly as
published (help_dump.tsv and help_dump_more.tsv are NOT changed: the round-10 rows go into help_dump_r10.tsv, which only
build_r10.py reads, so that a round-8 or round-9 improvement keeps its published card while the Strata tab shows the same
Type as the game describes it now). Writes help_dump_r10.tsv and help_dump_r10_merge.log: the rows taken, and the rows of
earlier rounds that read differently with round 10 in the game (kept as published)."""
import io, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
SRC = os.path.join(DEV, 'bench', 'out', 'r10_dump', 'help_dump_more_r10.tsv')
def rows(p):
    out = []
    for line in io.open(p, encoding='utf-8'):
        line = line.rstrip('\r\n')
        if line.strip(): out.append(line.split('\t'))
    return out
new = rows(SRC)
kinds = {}
for f in new:
    if len(f) < 3 or f[0] not in ('improvement', 'build', 'option'): raise SystemExit('unhandled row %r' % f[:2])
    if f[1] in kinds: raise SystemExit('two rows for %s' % f[1])
    if 'TXT_KEY_' in '\t'.join(f): raise SystemExit('raw text key in the row of %s' % f[1])
    kinds[f[1]] = f[0]
old = {}
for p in ('help_dump.tsv', 'help_dump_more.tsv'):
    for f in rows(os.path.join(HERE, p)):
        if len(f) >= 3 and f[0].isalpha() and f[0] != 'symbol': old[f[1]] = (p, f)
differ = []; same = []
for f in new:
    if f[1] in old:
        o = old[f[1]][1]
        if o[2:] != f[2:]: differ.append('%s (%s): name %r -> %r; text %d -> %d characters' % (f[1], old[f[1]][0], o[2], f[2], len('\t'.join(o[3:])), len('\t'.join(f[3:]))))
        else: same.append(f[1])
io.open(os.path.join(HERE, 'help_dump_r10.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join('\t'.join(f) for f in new) + '\n')
c = {k: sum(1 for v in kinds.values() if v == k) for k in ('improvement', 'build', 'option')}
empty = [f[1] for f in new if f[0] == 'build' and not ''.join(f[3:]).strip()]
log = ['help_dump_r10.tsv: %d rows (%s) from %s' % (len(new), ', '.join('%d %s' % (v, k) for k, v in c.items()), os.path.relpath(SRC, DEV)),
       'help_dump.tsv and help_dump_more.tsv: unchanged (rows of rounds 1-9 as published)',
       '%d of these Types already had a row in the published dumps; %d read the same, %d read differently with round 10 in the game (kept as published there, shown as the game reads now on the Strata tab only): %s'
       % (len(same) + len(differ), len(same), len(differ), '; '.join(differ) or '-'),
       'build rows with an empty help text: %d of %d (CvBuildInfo.getHelp has nothing to add for them)' % (len(empty), c['build'])]
io.open(os.path.join(HERE, 'help_dump_r10_merge.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
print('\n'.join(l[:600] for l in log))
