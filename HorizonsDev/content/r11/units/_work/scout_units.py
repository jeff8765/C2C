# -*- coding: utf-8 -*-
"""Rank-A scout candidates: all of them (type, era, from) + those whose unlocks name a unit -> scout_A.txt"""
import csv, glob, io, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, '..', '..', 'scout')
out = io.open(os.path.join(HERE, 'scout_A.txt'), 'w', encoding='utf-8')
n = 0
for p in sorted(glob.glob(os.path.join(S, 'candidates_*.tsv'))):
    for r in csv.DictReader(io.open(p, encoding='utf-8-sig'), delimiter='\t'):
        if (r.get('rank') or '').strip() != 'A':
            continue
        n += 1
        u = r.get('unlocks') or ''
        unit_bits = [b.strip() for b in u.split(';') if re.search(r'\bunit|regiment|ship|company|corps|troop|squadron', b, re.I)]
        frm = re.findall(r'TECH_\w+', r.get('from') or '')
        out.write('%s | %s | %s | %s | from %s | %s\n' % (r['domain'], r['type'], r['name'], r['era'], ','.join(frm),
                                                      ' ;; '.join(unit_bits)[:400]))
print(n)
