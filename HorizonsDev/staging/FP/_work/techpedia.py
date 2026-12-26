# -*- coding: ascii -*-
"""Print the Civilopedia text of the FP plan technologies (read only). Output: _work/techpedia.txt"""
import csv, glob, io, os, re, sys
import xml.etree.ElementTree as ET

MOD = 'C:/Users/jeffr/Downloads/Caveman2Cosmos'
HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = MOD + '/HorizonsDev/content/r17/research/thin_techs_r17.tsv'
rows = [r for r in csv.DictReader(io.open(PLAN, encoding='utf-8'), delimiter='\t') if r['batch'] == 'FP']
want = set()
for r in rows:
    want.add('TXT_KEY_' + r['tech'] + '_PEDIA')
    want.add('TXT_KEY_' + r['tech'].replace('TECH_', 'TECH_') + '_PEDIA')
found = {}
files = glob.glob(MOD + '/Assets/XML/GameText/**/*.xml', recursive=True) + \
    glob.glob(MOD + '/Assets/Modules/**/*GameText*.xml', recursive=True)
for f in files:
    try:
        root = ET.parse(f).getroot()
    except Exception:
        continue
    for t in root.iter():
        if t.tag.endswith('TEXT'):
            tag = None
            eng = None
            for c in t:
                n = c.tag.split('}')[-1]
                if n == 'Tag':
                    tag = c.text
                elif n == 'English':
                    eng = ''.join(c.itertext()) if len(c) else c.text
            if tag in want and eng and tag not in found:
                found[tag] = eng
out = []
for r in rows:
    k = 'TXT_KEY_' + r['tech'] + '_PEDIA'
    txt = found.get(k, '(none)')
    txt = re.sub(r'\[[^\]]*\]', ' ', txt)
    txt = re.sub(r'\s+', ' ', txt).strip()
    out.append('== %s (col %s) %s\n%s\n' % (r['tech'], r['col'], r['name'], txt[:1800]))
io.open(os.path.join(HERE, 'techpedia.txt'), 'w', encoding='utf-8').write('\n'.join(out))
print(len(found), 'of', len(rows))
