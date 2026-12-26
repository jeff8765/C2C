"""Fetch plain-text Wikipedia extracts of the batch VL monuments into refs\\ (run with python -I)."""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'refs')
os.makedirs(OUT, exist_ok=True)
TITLES = sys.argv[1:] or ['Çatalhöyük', 'Nabta Playa', 'Dolní Věstonice (archaeological site)',
                          'Tower of Hercules', 'Pyramids of Meroe', 'Pillars of Ashoka', 'Tower of London', 'White Tower (Tower of London)',
                          'Meroe', 'Lion Capital of Ashoka']
for t in TITLES:
    url = ('https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&redirects=1&titles='
           + urllib.parse.quote(t))
    req = urllib.request.Request(url, headers={'User-Agent': 'research-script/1.0'})
    try:
        data = None
        for k in range(6):
            try:
                data = json.loads(urllib.request.urlopen(req, timeout=40).read().decode('utf-8'))
                break
            except urllib.error.HTTPError as e:
                if e.code != 429 or k == 5:
                    raise
                time.sleep(10 * (k + 1))
        time.sleep(3)
        pages = data['query']['pages']
        txt = '\n'.join(p.get('extract', '') for p in pages.values())
        name = 'wp_' + ''.join(c if c.isalnum() else '_' for c in t.encode('ascii', 'ignore').decode()) + '.txt'
        open(os.path.join(OUT, name), 'w', encoding='utf-8').write('SOURCE: %s\n\n%s' % (url, txt))
        print(name, len(txt))
    except Exception as e:
        print('FAILED', ascii(t), e)
