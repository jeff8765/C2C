# -*- coding: ascii -*-
"""Print, for each plan technology of a batch: its Civilopedia (short), and the live column neighbours with
what they unlock (tech_density_r17.tsv). Read only.   python -B techinfo.py FL [chars]"""
import csv, glob, io, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
R17 = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
MOD = os.path.normpath(os.path.join(R17, '..', '..', '..'))
B = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 700

rows = list(csv.DictReader(io.open(os.path.join(R17, 'research', 'tech_density_r17.tsv'), encoding='utf-8'),
                           delimiter='\t', quoting=csv.QUOTE_NONE))
mine = [r for r in rows if r['batch'] == B]
want = set('TXT_KEY_%s_PEDIA' % r['tech'] for r in mine)
texts = {}
for p in glob.glob(os.path.join(MOD, 'Assets', '**', '*.xml'), recursive=True):
    if 'GameText' not in p and 'Text' not in os.path.basename(p):
        continue
    try:
        root = ET.parse(p).getroot()
    except Exception:
        continue
    for t in root.iter():
        if t.tag.split('}')[-1] != 'TEXT':
            continue
        tag = eng = None
        for c in t:
            n = c.tag.split('}')[-1]
            if n == 'Tag':
                tag = (c.text or '').strip()
            elif n == 'English':
                eng = ''.join(c.itertext())
        if tag in want and eng:
            texts[tag] = eng
for r in mine:
    col = int(r['col'])
    print('=' * 100)
    print('%s %s col %s row %s need %s | has: %s | weak: %s | special: %s | units: %s' % (
        r['tech'], r['name'], r['col'], r['row'], r['need'], r['has'], r['weak'], r['special'], r['units'][:120]))
    t = texts.get('TXT_KEY_%s_PEDIA' % r['tech'], '(no pedia)')
    t = re.sub(r'\[[^\]]*\]', '', t)
    print('  PEDIA: ' + re.sub(r'\s+', ' ', t)[:N])
    for o in rows:
        if abs(int(o['col']) - col) <= 0 and o['tech'] != r['tech'] and o['has']:
            print('   nb c%s %s: %s' % (o['col'], o['name'], o['has'][:200]))
