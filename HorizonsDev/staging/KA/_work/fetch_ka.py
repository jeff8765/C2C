# -*- coding: utf-8 -*-
"""Fetch the encyclopedia pages batch KA's fact check rests on (plain-text extracts) into _work/src/<name>.txt.

    python fetch_ka.py            fetch every page of PAGES that is not there yet
"""
import io, json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'src')
PAGES = [
    ('en', 'Moddermolen'), ('nl', 'Baggermolen'), ('en', 'Trailing suction hopper dredger'), ('en', 'Dredging'),
    ('en', 'Polder'), ('en', 'Beemster'), ('en', 'Land reclamation'), ('en', 'Cut and fill'),
    ('en', 'Canal du Midi'), ('en', 'Kiel Canal'), ('en', 'Ship canal'), ('en', 'Barge canal'), ('en', 'Canal'),
    ('en', 'Irrigation in Mesopotamia'), ('en', 'Irrigation'), ('en', 'Tank cascade system'), ('en', 'Reservoir'),
    ('en', 'Embankment dam'), ('en', 'Desert greening'), ('en', 'Imperial Valley'), ('en', 'Leeghwater'),
    ('en', 'Jan Leeghwater'), ('en', 'Hydraulic fill'), ('en', 'Flevoland'), ('en', 'Manchester Ship Canal'),
    ('en', 'Erie Canal'), ('en', 'Grand Canal (China)'), ('en', 'Qanat'), ('en', 'Mesopotamia'),
    ('en', 'Nahrawan Canal'), ('en', 'Sri Lankan irrigation'), ('en', 'Earthworks (engineering)'),
    ('en', 'Steam shovel'), ('en', 'Panama Canal'),
]


def fetch(lang, title):
    q = urllib.parse.urlencode(dict(action='query', prop='extracts', explaintext=1, redirects=1, titles=title,
                                    format='json'))
    url = 'https://%s.wikipedia.org/w/api.php?%s' % (lang, q)
    req = urllib.request.Request(url, headers={'User-Agent': 'research-script/1.0 (encyclopedia fact check)'})
    data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
    pages = data.get('query', {}).get('pages', {})
    for pid, p in pages.items():
        if pid != '-1' and p.get('extract'):
            return p['title'], p['extract'], url
    return None, None, url


def main():
    os.makedirs(OUT, exist_ok=True)
    for lang, title in PAGES:
        name = '%s_%s.txt' % (lang, title.replace(' ', '_').replace('(', '').replace(')', ''))
        p = os.path.join(OUT, name)
        if os.path.isfile(p):
            continue
        t = text = None
        for attempt in range(5):
            time.sleep(6 + 20 * attempt)
            try:
                t, text, url = fetch(lang, title)
                break
            except Exception as e:
                print('retry %s:%s %s' % (lang, title, e))
                sys.stdout.flush()
        if t is None and text is None and attempt == 4:
            print('FAIL %s:%s' % (lang, title))
            continue
        if not text:
            print('MISSING %s:%s' % (lang, title))
            continue
        with io.open(p, 'w', encoding='utf-8') as f:
            f.write('SOURCE %s (title %s, fetched 2026-12-01)\n\n' % (url, t))
            f.write(text)
        print('ok %s:%s -> %s (%d chars)' % (lang, title, name, len(text)))


if __name__ == '__main__':
    main()
