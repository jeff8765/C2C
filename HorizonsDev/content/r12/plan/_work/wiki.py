"""python -I wiki.py out.txt Title_1 Title_2 ...   -- plain-text intro of English Wikipedia pages (for fact checks).
Appends 'TITLE | first N chars of the intro' to out.txt.  Batches of 18 titles per request, 6 s apart.
Generic client name, no personal data."""
import json
import sys
import time
import urllib.parse
import urllib.request

out = sys.argv[1]
N = 1400
titles = sys.argv[2:]
with open(out, 'a', encoding='utf-8') as f:
    for i in range(0, len(titles), 18):
        chunk = titles[i:i + 18]
        url = ('https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=1&explaintext=1&redirects=1&exlimit=max'
               '&format=json&titles=' + urllib.parse.quote('|'.join(chunk)))
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'factcheck-script/1.0 (generic client)'})
                d = json.loads(urllib.request.urlopen(req, timeout=40).read().decode('utf-8'))
                for k, p in d['query']['pages'].items():
                    txt = (p.get('extract') or 'NO PAGE').replace('\n', ' ')
                    f.write('== %s\n%s\n\n' % (p.get('title'), txt[:N]))
                break
            except Exception as e:
                f.write('== chunk %d attempt %d ERROR %s\n' % (i, attempt, e))
                time.sleep(20)
        time.sleep(6)
print('done')
