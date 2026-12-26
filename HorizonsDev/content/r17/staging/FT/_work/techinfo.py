# -*- coding: ascii -*-
"""Print, for every plan row of a batch: the tech's Civilopedia text (live), its row, and the techs of the same column
with what they unlock today.   python -B techinfo.py FT > techinfo_FT.txt"""
import glob, io, os, re, sys
import xml.etree.ElementTree as ET

MOD = 'C:/Users/jeffr/Downloads/Caveman2Cosmos'
R17 = MOD + '/HorizonsDev/content/r17'
B = sys.argv[1]


def rows(p):
    L = io.open(p, encoding='utf-8').read().splitlines()
    h = L[0].split('\t')
    return [dict(zip(h, l.split('\t'))) for l in L[1:] if l.strip()]


plan = [r for r in rows(R17 + '/research/thin_techs_r17.tsv') if r['batch'] == B]
dens = rows(R17 + '/research/tech_density_r17.tsv')
want = set(r['tech'] for r in plan)

ped = {}
files = [MOD + '/Assets/XML/Technologies/CIV4TechInfos.xml'] + glob.glob(MOD + '/Assets/Modules/**/*TechInfos.xml', recursive=True)
for f in files:
    s = io.open(f, encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
    for m in re.finditer(r'<TechInfo>(.*?)</TechInfo>', s, re.S):
        t = re.search(r'<Type>(.*?)</Type>', m.group(1))
        c = re.search(r'<Civilopedia>(.*?)</Civilopedia>', m.group(1))
        q = re.search(r'<Quote>(.*?)</Quote>', m.group(1))
        if t and t.group(1) in want:
            ped[t.group(1)] = (c.group(1) if c else '', q.group(1) if q else '')
keys = set(v for p in ped.values() for v in p if v)
txt = {}
for f in glob.glob(MOD + '/Assets/XML/**/*.xml', recursive=True) + glob.glob(MOD + '/Assets/Modules/**/*.xml', recursive=True):
    if 'GameText' not in f and 'Text' not in f:
        continue
    s = io.open(f, encoding='utf-8', errors='replace').read()
    if not any(k in s for k in keys):
        continue
    for m in re.finditer(r'<TEXT>\s*<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', s, re.S):
        if m.group(1) in keys:
            txt[m.group(1)] = re.sub(r'\s+', ' ', m.group(2))
for r in plan:
    print('=' * 100)
    print('%s %s col %s row %s need %s | has: %s | weak: %s | special: %s | units: %s' % (
        r['tech'], r['name'], r['col'], r['row'], r['need'], r['has'], r['weak'], r['special'], r['units']))
    c, q = ped.get(r['tech'], ('', ''))
    print('QUOTE:', txt.get(q, q)[:300])
    print('PEDIA:', txt.get(c, c)[:1500])
    print('-- same column:')
    for d in dens:
        if d['col'] == r['col'] and d['tech'] != r['tech']:
            print('   %s (%s): %s' % (d['name'], d['row'], (d['has'] + ' | ' + d['weak'])[:200]))
