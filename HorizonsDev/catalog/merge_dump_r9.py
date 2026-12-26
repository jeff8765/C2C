# -*- coding: utf-8 -*-
"""Round 9: puts the game's help text of the round-9 items into the catalogue's help dumps, and nothing else.

    python merge_dump_r9.py

The game wrote a complete dump with round 9 in the game as a test stage (bench\\out\\r9_dump\\help_dump_r9.tsv and
help_dump_more_r9.tsv, 2026-11-16). The page keeps the rows of rounds 1-8 exactly as published (help_dump.tsv and
help_dump_more.tsv as they were before round 9: *.before-r9.bak), so that no earlier card changes; from the round-9 dump it
takes the rows of the Types the round-9 files declare (buildings, resources and trade goods, improvements) and the symbol
rows of code points the old dump did not name (the 14 signs of batch BR). Writes help_dump.tsv and help_dump_more.tsv and
prints how many rows of earlier rounds read differently with round 9 in the game (lines such as "required by ..." that
mention round-9 buildings; those rows are kept as they were and listed in help_dump_r9_merge.log).
"""
import glob, io, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
DEV = os.path.dirname(HERE)
FINAL = os.path.join(DEV, 'final', 'Assets', 'Modules', 'Horizons')
R9DUMP = os.path.join(DEV, 'bench', 'out', 'r9_dump')
R9 = ['BS', 'BL', 'BM', 'BI', 'BE', 'BH', 'BC', 'BG', 'BZ', 'BR', 'BX', 'BY', 'BQ', 'BA', 'BK']
def strip(t): return t.split('}')[-1]
types = {}
for f in glob.glob(os.path.join(FINAL, '*.xml')):
    m = re.match(r'^Horizons_([A-Z]{2})_CIV4(BuildingInfos|BonusInfos|ImprovementInfos)\.xml$', os.path.basename(f))
    if not m or m.group(1) not in R9: continue
    for e in ET.parse(f).getroot().iter():
        if strip(e.tag) in ('BuildingInfo', 'BonusInfo', 'ImprovementInfo'):
            types[[c for c in e if strip(c.tag) == 'Type'][0].text.strip()] = m.group(2)

def rows(p):
    out = []
    for line in io.open(p, encoding='utf-8'):
        line = line.rstrip('\r\n')
        if line.strip(): out.append(line)
    return out
log = []
def merge(old_p, new_p, out_p, kinds):
    old = rows(old_p); new = rows(new_p)
    old_key = {}; old_sym = set()
    for l in old:
        f = l.split('\t')
        if len(f) == 3 and (f[0] == 'symbol' or len(f[0]) == 1 or not f[0].isalpha()): old_sym.add(f[1].strip())
        else: old_key[f[1]] = l
    if any(t in old_key for t in types): raise SystemExit('%s already has rows of round 9: merge from its .before-r9.bak' % os.path.basename(old_p))
    add = []; syms = []; seen = set(); differ = []
    for l in new:
        f = l.split('\t')
        if len(f) == 3 and f[1].strip() not in old_key and (f[0] == 'symbol' or len(f[0]) == 1 or not f[0].isalpha()) and f[1].strip().isdigit():
            if f[1].strip() not in old_sym and f[2].strip().startswith('BONUS_HZ_') and f[2].strip() in types: syms.append(l)
            continue
        if f[1] in types:
            if f[0] not in kinds: raise SystemExit('round-9 row of kind %s in %s' % (f[0], os.path.basename(new_p)))
            if f[1] in seen: raise SystemExit('two rows for %s' % f[1])
            seen.add(f[1]); add.append(l)
        elif f[1] in old_key and old_key[f[1]] != l:
            differ.append(f[1])
    io.open(out_p, 'w', encoding='utf-8', newline='\n').write('\n'.join(old + add + syms) + '\n')
    log.append('%s: %d rows kept, %d round-9 rows added, %d new symbol rows; %d rows of earlier rounds read differently with round 9 in the game (kept as published): %s'
               % (os.path.basename(out_p), len(old), len(add), len(syms), len(differ), ' '.join(differ)))
    return seen

got = merge(os.path.join(HERE, 'help_dump.tsv.before-r9.bak'), os.path.join(R9DUMP, 'help_dump_r9.tsv'), os.path.join(HERE, 'help_dump.tsv'), ('building', 'bonus'))
got |= merge(os.path.join(HERE, 'help_dump_more.tsv.before-r9.bak'), os.path.join(R9DUMP, 'help_dump_more_r9.tsv'), os.path.join(HERE, 'help_dump_more.tsv'), ('improvement',))
miss = sorted(set(types) - got)
log.append('round-9 Types %d (%s); with a row %d; without %s' % (len(types), ', '.join('%d %s' % (sum(1 for v in types.values() if v == k), k) for k in sorted(set(types.values()))), len(got), miss))
io.open(os.path.join(HERE, 'help_dump_r9_merge.log'), 'w', encoding='utf-8', newline='\n').write('\n'.join(log) + '\n')
for l in log: print(l[:400])
if miss: sys.exit(1)
