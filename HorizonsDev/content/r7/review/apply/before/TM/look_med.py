# -*- coding: utf-8 -*-
"""Survey helper for batch TM: live buildings on medical technologies, and medical-sounding wonders."""
import csv, io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
P = os.path.join(HZ, 'survey', 'buildings_all.tsv')
rows = list(csv.DictReader(io.open(P, encoding='utf-8'), delimiter='\t'))
pat = re.compile(sys.argv[1], re.I) if len(sys.argv) > 1 else None
techpat = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
for r in rows:
    if r['Buildable'] != '1':
        continue
    hit = False
    if pat and pat.search(r['EnglishName'] + ' ' + r['Type']):
        hit = True
    if techpat and techpat.search(r['PrereqTech'] or ''):
        hit = True
    if hit:
        print('%-3s %-6s %-48s %-34s %-4s %6s %s obs=%s' % (r['Class'], r['SubClass'][:6], r['Type'][9:], r['PrereqTech'][5:], r['TechGridX'], r['iCost'],
                                                 r['MapCategories'][:20], r['ObsoleteTech'][5:]))
