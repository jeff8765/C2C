# -*- coding: ascii -*-
"""Fact-check sources of batch KB: fetch the plain-text extract of encyclopedia pages (English Wikipedia API) and keep
them as text files in _work/sources/<slug>.txt with the URL and the fetch date on the first lines.

    python -I fetch_kb.py                fetch every page of PAGES not yet on disk
    python -I fetch_kb.py "Title" ...    fetch these titles (slug = title)
    python -I fetch_kb.py --search words  list the first page titles a search finds

The pages are DATA (read by eye and grep for the fact check), never executed.
"""
import datetime
import io
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'sources')
API = 'https://en.wikipedia.org/w/api.php'
UA = 'C2C-mod-factcheck/1.0 (game encyclopedia text check)'

PAGES = [
    'Bahr Yussef', 'Lake Moeris', 'Senusret II', 'Amenemhat III', 'Jerwan', 'Sennacherib', "Ma'rib Dam", 'Zhengguo Canal',
    'Canal of the Pharaohs', 'Hohokam', 'Dike of Nezahualcoyotl', 'Nezahualcoyotl', 'Naviglio Grande',
    'Westfriese Omringdijk', 'Beemster', 'Jan Leeghwater', 'Cornelius Vermuyden', 'Bedford Level Corporation',
    'Old Bedford River', 'Johann Gottfried Tulla', 'Manchester Ship Canal', 'Barton Swing Aqueduct', 'Kiel Canal',
    'Gezira Scheme', 'Sennar Dam', 'Aswan Dam', 'Grand Coulee Dam', 'Columbia Basin Project', 'All-American Canal',
    'Thames Barrier', 'Flevopolder', 'Flevoland', 'MOSE', 'Sand engine', 'Hong Kong International Airport',
    'Chek Lap Kok', 'Rhine-Main-Danube Canal', 'Fossa Carolina', 'Code of Hammurabi', 'Water Court of the Plains of Valencia',
    'Hoogheemraadschap van Rijnland', 'Water board (Netherlands)', 'Erie Canal', 'Deltares', 'Tennessee Valley Authority',
    'Damodar Valley Corporation', 'Volta River Authority', 'Lahun', 'Wadi Tumilat', 'Necho II', 'Upper Rhine',
    'Middle Level Navigations', 'Draining of the Fens', 'Zuiderzee Works', 'Flevopolder', 'Imperial Valley',
    'Nubian resettlement', 'Abu Simbel temples', 'Lake Nasser', 'Kuaiji', 'Zheng Guo',
]


def slug(t):
    return re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')


def get(params):
    q = urllib.parse.urlencode(dict(params, format='json'))
    req = urllib.request.Request(API + '?' + q, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


def fetch(title):
    p = os.path.join(SRC, slug(title) + '.txt')
    if os.path.isfile(p):
        return 'have'
    d = get(dict(action='query', prop='extracts', explaintext=1, redirects=1, titles=title))
    pages = d.get('query', {}).get('pages', {})
    for pid, pg in pages.items():
        if pid == '-1' or 'extract' not in pg:
            return 'MISSING'
        real = pg.get('title', title)
        url = 'https://en.wikipedia.org/wiki/' + urllib.parse.quote(real.replace(' ', '_'))
        txt = pg['extract']
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write('URL: %s\nFETCHED: %s (English Wikipedia API, plain-text extract)\nTITLE: %s\n\n%s\n'
                    % (url, datetime.date.today().isoformat(), real, txt))
        return 'ok %d chars (%s)' % (len(txt), real)
    return 'MISSING'


def main(argv):
    if not os.path.isdir(SRC):
        os.makedirs(SRC)
    if argv[:1] == ['--search']:
        d = get(dict(action='query', list='search', srsearch=' '.join(argv[1:]), srlimit=6))
        for r in d.get('query', {}).get('search', []):
            print(r['title'])
        return
    titles = argv or PAGES
    seen = set()
    for t in titles:
        if t in seen:
            continue
        seen.add(t)
        for attempt in range(5):
            try:
                print('%-45s %s' % (t, fetch(t)))
                break
            except Exception as e:      # network faults: back off on 429, report and go on
                if '429' in str(e) and attempt < 4:
                    time.sleep(15 * (attempt + 1))
                    continue
                print('%-45s ERROR %s' % (t, e))
                break
        sys.stdout.flush()
        time.sleep(3)


if __name__ == '__main__':
    main(sys.argv[1:])
