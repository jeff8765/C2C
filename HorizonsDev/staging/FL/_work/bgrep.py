# -*- coding: ascii -*-
"""Concept search: building (and other) display names matching a regex, with tech.  python -B bgrep.py REGEX [...]"""
import csv, io, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'tools', 'names_existing_r17.tsv'))
rows = list(csv.DictReader(io.open(P, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
for pat in sys.argv[1:]:
    rx = re.compile(pat, re.I)
    hits = [r for r in rows if r['kind'] in ('building', 'unit', 'project', 'tech', 'bonus', 'improvement', 'civic')
            and rx.search(r['name'] or '')]
    print('== %s: %d' % (pat, len(hits)))
    for r in hits[:25]:
        print('   %-10s %-48s %-40s %s %s %s' % (r['kind'], r['type'][:48], r['name'][:40], r['tech'], r['source'][:20],
                                              r['dead'][:20]))
