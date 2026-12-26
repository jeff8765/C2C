# -*- coding: ascii -*-
"""Fetch Wikipedia article texts (plain extracts) for fact checks.
    python fetch.py <outdir> "Title 1" "Title 2" ...      -> <outdir>/<Title>.txt (+ first line = URL)
    python fetch.py <outdir> --grep "regex" "Title" ...   prints matching sentences only"""
import sys, os, json, re, time, urllib.request, urllib.parse
sys.dont_write_bytecode = True
UA = {'User-Agent': 'research-script/1.0 (generic client)'}


def get(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'titles': title, 'format': 'json'})
    url = 'https://en.wikipedia.org/w/api.php?' + q
    data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8'))
    pages = data['query']['pages']
    p = list(pages.values())[0]
    return p.get('title', title), p.get('extract', '') or ''


def main():
    out = sys.argv[1]
    args = sys.argv[2:]
    pat = None
    if args and args[0] == '--grep':
        pat = re.compile(args[1], re.I)
        args = args[2:]
    os.makedirs(out, exist_ok=True)
    for t in args:
        fn = os.path.join(out, re.sub(r'[^A-Za-z0-9]+', '_', t) + '.txt')
        if os.path.exists(fn):
            real, txt = t, open(fn, encoding='utf-8').read().split('\n', 1)[1]
        else:
            real = None
            for wait in (3, 20, 45):
                time.sleep(wait)
                try:
                    real, txt = get(t)
                    break
                except Exception as e:
                    err = e
            if real is None:
                print('FAIL %s: %s' % (t, err))
                continue
            open(fn, 'w', encoding='utf-8').write('https://en.wikipedia.org/wiki/%s\n%s' % (real.replace(' ', '_'), txt))
        print('== %s (%s) %d chars' % (t, real, len(txt)))
        if pat:
            for s in re.split(r'(?<=[.!?])\s+', txt):
                if pat.search(s):
                    print('  - ' + s.strip()[:400].encode('ascii','replace').decode())


if __name__ == '__main__':
    main()
