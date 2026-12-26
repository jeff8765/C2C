# Fetch plain-text extracts of Wikipedia articles (anchors for the interstellar paper). Output: web/<title>.txt
import os, sys, json, time, urllib.request, urllib.parse
W = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(W, 'web')
os.makedirs(OUT, exist_ok=True)
titles = [l.strip() for l in open(os.path.join(W, 'titles.txt'), encoding='utf-8') if l.strip()]
for t in titles:
    fn = os.path.join(OUT, t.replace('/', '_').replace(':', '_') + '.txt')
    if os.path.exists(fn) and os.path.getsize(fn) > 200:
        continue
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts|revisions', 'rvprop': 'timestamp', 'explaintext': 1,
                                'redirects': 1, 'format': 'json', 'titles': t})
    req = urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers={'User-Agent': 'research-script/1.0 (read-only)'})
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8'))
        pages = data['query']['pages']
        p = list(pages.values())[0]
        txt = p.get('extract', '') or ''
        rev = (p.get('revisions') or [{}])[0].get('timestamp', '')
        open(fn, 'w', encoding='utf-8').write('TITLE: %s\nREV: %s\nURL: https://en.wikipedia.org/wiki/%s\n\n%s' % (
            p.get('title', t), rev, urllib.parse.quote(p.get('title', t).replace(' ', '_')), txt))
        print('ok', ascii(t), len(txt))
    except Exception as e:
        print('FAIL', ascii(t), e); time.sleep(20)
    time.sleep(2.5)
