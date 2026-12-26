"""Two-letter batch codes used anywhere (installed files, registries, staging dirs, tool registries). Read only."""
import csv
import glob
import os
import re
from collections import defaultdict
from string import ascii_uppercase as U

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
used = defaultdict(set)

for base, dirs, files in os.walk(os.path.join(MOD, 'Assets')):
    for f in files:
        m = re.match(r'(?:zDepend_)?Horizons_([A-Z]{2})_', f)
        if m:
            used[m.group(1)].add('installed')
for p in glob.glob(os.path.join(HZ, 'content', 'r1*', 'BATCHES_R1*.tsv')):
    rnd = os.path.basename(p)[8:11]
    for row in csv.reader(open(p, encoding='utf-8'), delimiter='\t'):
        if row and re.fullmatch(r'[A-Z]{2}', row[0].strip()):
            used[row[0].strip()].add(rnd + (':' + row[1][:20] if len(row) > 1 else ''))
for d in ('staging', 'final'):
    root = os.path.join(HZ, d)
    if os.path.isdir(root):
        for n in os.listdir(root):
            if re.fullmatch(r'[A-Z]{2}', n):
                used[n].add(d)
for p in glob.glob(os.path.join(HZ, 'tools', 'hz_r*.py')) + [os.path.join(HZ, 'tools', 'integrate.py')]:
    if p.endswith('.bak') or '.bak_' in p:
        continue
    txt = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r"['\"]([A-Z]{2})['\"]", txt):
        used[m.group(1)].add(os.path.basename(p))
for p in glob.glob(os.path.join(HZ, 'content', 'r*', 'DECISIONS_R*.md')):
    txt = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'\b(?:code|codes|batch|batches)\b[^.\n]{0,80}', txt, re.I):
        for c in re.findall(r'\b([A-Z]{2})\b', m.group(0)):
            used[c].add('decisions:' + os.path.basename(p)[10:13])
used['NC'].add('RESERVED (brief)')
# noise words that are not codes
for w in ('OK', 'AI', 'NO', 'IN', 'ON', 'OF', 'TO', 'BY', 'OR', 'IS', 'IT', 'AT', 'AN', 'AS', 'BE', 'DO', 'GO', 'IF', 'ME', 'MY', 'SO', 'UP', 'US', 'WE', 'HE'):
    pass
allc = [a + b for a in U for b in U]
free = [c for c in allc if c not in used]
with open(os.path.join(HZ, r'content\r16\research\_work_census\out\codes_used.tsv'), 'w', encoding='utf-8') as f:
    for c in sorted(used):
        f.write('%s\t%s\n' % (c, '; '.join(sorted(used[c]))[:200]))
print('used', len(used), 'free', len(free))
print('free with S/W/D/M/L/B starts:', [c for c in free if c[0] in 'SWDMLBYU'][:80])
