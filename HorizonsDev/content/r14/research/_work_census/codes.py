"""Two-letter batch codes used so far, and free ones."""
import csv
import os
import re
import string
import sys
from collections import Counter

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'tools'))
used = {}
for d in os.listdir(os.path.join(HZ, 'staging')):
    if re.match(r'^[A-Z]{2}$', d):
        used.setdefault(d, set()).add('staging')
src = open(os.path.join(HZ, 'tools', 'integrate.py'), encoding='utf-8').read()
m = re.search(r"BATCHES = \[(.*?)\]\n", src, re.S)
for c in re.findall(r"'([A-Z]{2})'", m.group(1)):
    used.setdefault(c, set()).add('integrate.BATCHES r1-10')
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r11', 'BATCHES_R11.tsv'), encoding='utf-8-sig'), delimiter='\t'):
    used.setdefault(r['code'].strip(), set()).add('BATCHES_R11 ' + r['status'])
for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r12', 'BATCHES_R12.tsv'), encoding='utf-8-sig'), delimiter='	'):
    used.setdefault(r['code'].strip(), set()).add('BATCHES_R12 ' + r['status'])
# any other batch registries (e.g. *BATCH* files of earlier rounds)
for base, dirs, files in os.walk(os.path.join(HZ, 'content')):
    for f in files:
        if re.search(r'batch', f, re.I) and f.endswith(('.tsv', '.md')) and 'r13' not in base:
            for line in open(os.path.join(base, f), encoding='utf-8', errors='replace'):
                for c in re.findall(r'(?:^|\|\s*|\t)([A-Z]{2})(?=\s*\||\t)', line):
                    used.setdefault(c, set()).add('table ' + f)
print('used', len(used))
print(' '.join(sorted(used)))
first = Counter(c[0] for c in used)
print('first letters', ''.join('%s%d ' % (k, first.get(k, 0)) for k in string.ascii_uppercase))
free = [a + b for a in string.ascii_uppercase for b in string.ascii_uppercase if a + b not in used]
print('free', len(free))
for a in string.ascii_uppercase:
    print(a, ' '.join(f for f in free if f[0] == a))
