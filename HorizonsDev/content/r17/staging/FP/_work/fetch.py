# -*- coding: ascii -*-
"""Fetch plain-text Wikipedia extracts into _work/src/<title>.txt (skips files already there).
    python -B fetch.py Title_One "Title Two" ...
"""
import json, os, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
os.makedirs(SRC, exist_ok=True)
UA = 'HorizonsResearch/1.0 (offline game-mod fact check; python urllib)'


def fetch(title):
    fn = os.path.join(SRC, title.replace(' ', '_').replace('/', '_') + '.txt')
    if os.path.exists(fn) and os.path.getsize(fn) > 200:
        return 'cached'
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'titles': title,
                                'format': 'json', 'redirects': 1})
    req = urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers={'User-Agent': UA})
    data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
    pages = data['query']['pages']
    p = list(pages.values())[0]
    txt = p.get('extract') or ''
    if not txt:
        return 'MISSING'
    url = 'https://en.wikipedia.org/wiki/' + p['title'].replace(' ', '_')
    with open(fn, 'w', encoding='utf-8') as f:
        f.write('SOURCE ' + url + '\n\n' + txt)
    return '%d chars (%s)' % (len(txt), p['title'])


for t in sys.argv[1:]:
    for attempt in range(5):
        try:
            print(t, fetch(t), flush=True)
            break
        except Exception as ex:  # noqa
            print(t, 'ERROR', ex, flush=True)
            time.sleep(15 * (attempt + 1))
    time.sleep(4)
