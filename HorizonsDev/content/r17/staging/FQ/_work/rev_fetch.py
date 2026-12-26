"""Reviewer fetch: Wikipedia plain-text extracts into _work/src/rev_<title>.txt (first line = URL).
python -B rev_fetch.py Title1 Title2 ...   (a few at a time)"""
import json, os, sys, time, urllib.parse, urllib.request
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
for t in sys.argv[1:]:
    u = ('https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&redirects=1&format=json&titles='
         + urllib.parse.quote(t))
    req = urllib.request.Request(u, headers={'User-Agent': 'research-client/1.0'})
    for i in range(3):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=30)); break
        except Exception as e:
            print('retry', t, e); time.sleep(5 * (i + 1))
    else:
        continue
    p = list(d['query']['pages'].values())[0]
    txt = p.get('extract', '')
    fn = os.path.join(S, 'rev_' + t.replace(' ', '_').replace('/', '_') + '.txt')
    open(fn, 'w', encoding='utf-8').write('SOURCE https://en.wikipedia.org/wiki/' + t.replace(' ', '_') + '\n' + txt)
    print(t, len(txt.split()), 'words')
    time.sleep(2)
