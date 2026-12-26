# -*- coding: ascii -*-
"""Batch FD: fetch the plain-text extracts of the English Wikipedia pages the fact check uses -> _work/src/w_<title>.txt
    python fetch_fd.py [title ...]      (no argument: the whole list)
Generic client name; nothing about the user or the project is sent."""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
UA = 'Mozilla/5.0 (research script; plain-text extracts)'
TITLES = [
    'Ohalo II', 'Xianrendong Cave', 'Chauvet Cave', 'Mezhyrich', 'Sungir', 'Shigir Idol', 'Star Carr',
    'Cave of Swimmers', 'Yana Rhinoceros Horn Site', "Cantre'r Gwaelod", 'Borth',
    'Willandra Lakes Region', 'Mungo National Park', 'White Sands National Park', 'Beringia', 'Cosquer Cave',
    'Missoula floods', 'Meltwater pulse 1A', 'Sundaland', 'Natufian culture', 'Ain Mallaha', 'Paisley Caves',
    'Younger Dryas', 'Dryas octopetala', 'Abu Hureyra', 'Ahrensburg culture', 'Younger Dryas impact hypothesis',
    'North Greenland Ice Core Project', 'Quaternary extinction event', 'Gobero', 'Storegga Slide', 'Doggerland',
    'Black Sea deluge hypothesis', 'Lake Agassiz', '8.2-kiloyear event', "Tassili n'Ajjer", 'Lake Mega-Chad',
    'Woolly mammoth', 'Wrangel Island', 'Jomon period', 'Settlement of the Americas', 'African humid period',
    'Last Glacial Maximum', 'Greenland ice cores', 'Dryas (plant)', 'Paleolithic dog',
]


def fetch(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'format': 'json', 'titles': title})
    req = urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers={'User-Agent': UA})
    data = json.loads(urllib.request.urlopen(req, timeout=60).read().decode('utf-8'))
    pages = data['query']['pages']
    p = list(pages.values())[0]
    txt = p.get('extract') or ''
    fn = os.path.join(SRC, 'w_' + title.replace(' ', '_').replace("'", '').replace('/', '_') + '.txt')
    with open(fn, 'w', encoding='utf-8') as f:
        f.write('SOURCE https://en.wikipedia.org/wiki/%s (title %s, fetched %s)\n\n' % (
            urllib.parse.quote(title.replace(' ', '_')), p.get('title'), time.strftime('%Y-%m-%d')))
        f.write(txt)
    return p.get('title'), len(txt)


if __name__ == '__main__':
    os.makedirs(SRC, exist_ok=True)
    for t in (sys.argv[1:] or TITLES):
        fn = os.path.join(SRC, 'w_' + t.replace(' ', '_').replace("'", '').replace('/', '_') + '.txt')
        if os.path.isfile(fn) and not sys.argv[1:]:
            continue
        for attempt in range(6):
            try:
                print(t, '->', fetch(t))
                break
            except Exception as e:
                print(t, 'FAILED', e, '- retry')
                time.sleep(15 * (attempt + 1))
        time.sleep(4)
