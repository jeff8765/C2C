# -*- coding: utf-8 -*-
"""Batch UE: print every tag of every staged unit that differs from its clone (the live unit it was copied from).
    python diff_ur.py > diff_ur.txt"""
import csv, io, os, sys
from lxml import etree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from livexml_ue import load, ln  # noqa: E402

UNITS, ARTS, _ = load()
rows = list(csv.DictReader(io.open(os.path.join(HERE, 'units_UE.tsv'), encoding='utf-8'), delimiter='\t'))
root = etree.parse(os.path.join(HERE, '..', 'Modules', 'Horizons', 'Horizons_UE_CIV4UnitInfos.xml'),
                   etree.XMLParser(remove_comments=True)).getroot()
staged = dict((e.find('{*}Type').text, e) for e in root.iter('{*}UnitInfo'))


def flat(el):
    if el is None:
        return None
    kids = [c for c in el.iter() if ln(c) and c is not el and not [k for k in c if ln(k)]]
    return ' '.join((c.text or '').strip() for c in kids) if kids else (el.text or '').strip()


def tags(el):
    return dict((ln(c), flat(c)) for c in el if ln(c))


for r in rows:
    new, old = tags(staged[r['type']]), tags(UNITS[r['clone']])
    print('== %s %s  (clone %s)' % (r['slot'], r['type'], r['clone']))
    for k in list(old) + [k for k in new if k not in old]:
        a, b = old.get(k), new.get(k)
        if a != b:
            if a is None:
                print('   + %-26s %s' % (k, (b or '')[:220]))
            elif b is None:
                print('   - %-26s (was %s)' % (k, a[:200]))
            else:
                print('   ~ %-26s %s  ->  %s' % (k, a[:110], b[:110]))
