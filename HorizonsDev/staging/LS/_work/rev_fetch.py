# Reviewer's own fetch (r15-rev-ev): Wikipedia plain-text extracts into <outdir>/<title>.txt
#   python rev_fetch.py <outdir> "Title 1" "Title 2" ...
import os, sys, json, time, urllib.request, urllib.parse
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
for t in sys.argv[2:]:
    fn = os.path.join(OUT, t.replace('/', '_').replace(':', '_') + '.txt')
    if os.path.exists(fn) and os.path.getsize(fn) > 200:
        continue
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts|revisions', 'rvprop': 'timestamp', 'explaintext': 1,
                                'redirects': 1, 'format': 'json', 'titles': t})
    req = urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers={'User-Agent': 'research-script/1.0 (read-only)'})
    for attempt in range(3):
        try:
            data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
            p = list(data['query']['pages'].values())[0]
            txt = p.get('extract', '') or ''
            rev = (p.get('revisions') or [{}])[0].get('timestamp', '')
            open(fn, 'w', encoding='utf-8').write('TITLE: %s\nREV: %s\n\n%s' % (p.get('title', t), rev, txt))
            print('ok', ascii(t), len(txt))
            break
        except Exception as e:
            print('retry', ascii(t), e)
            time.sleep(15)
    time.sleep(3)
