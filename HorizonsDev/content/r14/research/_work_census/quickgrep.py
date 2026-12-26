"""quickgrep.py <out dir> <regex> ... : live items (Type or name) matching each regex."""
import csv
import os
import re
import sys

OUT = sys.argv[1]
N = list(csv.DictReader(open(os.path.join(OUT, 'names_live_r14.tsv'), encoding='utf-8'), delimiter='\t'))
for rx in sys.argv[2:]:
    r = re.compile(rx)
    hits = ['%s "%s"' % (x['type'], x['name']) for x in N if r.search(x['type'] + ' ' + x['name'].upper().replace(' ', '_').replace('-', '_').replace("'", ''))]
    print('%-50s %3d  %s' % (rx, len(hits), ' | '.join(hits[:6])[:260]))
