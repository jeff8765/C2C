# -*- coding: ascii -*-
"""Polite, slow Wikipedia extract fetcher (one request at a time, honours 429 / Retry-After).
    python wfetch.py <outdir> "Title" "fr:Titre" ...   -> <outdir>/<Title>.txt (first line = URL)
Progress lines go to stdout, flushed. Skips titles already fetched."""
import sys, os, json, re, time, urllib.request, urllib.parse, urllib.error
sys.dont_write_bytecode = True
UA = {'User-Agent': 'research-script/1.0 (generic client)'}


def get(lang, title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'titles': title, 'format': 'json'})
    url = 'https://%s.wikipedia.org/w/api.php?%s' % (lang, q)
    data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8'))
    p = list(data['query']['pages'].values())[0]
    return p.get('title', title), p.get('extract', '') or ''


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for t in sys.argv[2:]:
        lang, title = ('en', t)
        if re.match(r'^[a-z]{2}:', t):
            lang, title = t[:2], t[3:]
        fn = os.path.join(out, (lang + '_' if lang != 'en' else '') + re.sub(r'[^A-Za-z0-9]+', '_', title) + '.txt')
        if os.path.exists(fn):
            print('have %s' % t, flush=True)
            continue
        done = False
        for attempt in range(8):
            try:
                real, txt = get(lang, title)
                open(fn, 'w', encoding='utf-8').write('https://%s.wikipedia.org/wiki/%s\n%s' % (lang, real.replace(' ', '_'), txt))
                print('ok   %s (%s) %d chars' % (t, real, len(txt)), flush=True)
                done = True
                break
            except urllib.error.HTTPError as e:
                ra = e.headers.get('Retry-After')
                w = int(ra) if (ra and ra.isdigit()) else 60 * (attempt + 1)
                print('wait %s: HTTP %s, %d s' % (t, e.code, w), flush=True)
                time.sleep(min(w, 300))
            except Exception as e:
                print('wait %s: %s' % (t, e), flush=True)
                time.sleep(30)
        if not done:
            print('FAIL %s' % t, flush=True)
        time.sleep(8)
    print('END', flush=True)


if __name__ == '__main__':
    main()
