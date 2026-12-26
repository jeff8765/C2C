# -*- coding: ascii -*-
"""Fetch plain article texts for fact checks (after ZL's fetch.py).
    python fetch.py <outdir> [--site en.wikiquote.org] "Title 1" "Title 2" ...   -> <outdir>/<Title>.txt (first line = URL)
    python fetch.py <outdir> --url <https://...>                                  -> <outdir>/url_<slug>.txt (tags stripped)
    python fetch.py <outdir> --grep "regex" [--site S] "Title" ...                prints matching sentences only"""
import sys, os, json, re, time, html, urllib.request, urllib.parse
sys.dont_write_bytecode = True
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='ascii', errors='replace')
UA = {'User-Agent': 'research-script/1.0 (generic client)'}


def get(title, site):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'titles': title, 'format': 'json'})
    url = 'https://%s/w/api.php?%s' % (site, q)
    data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8'))
    p = list(data['query']['pages'].values())[0]
    return p.get('title', title), p.get('extract', '') or ''


def get_url(url):
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8', 'replace')
    raw = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', raw)
    raw = re.sub(r'(?s)<[^>]+>', ' ', raw)
    return re.sub(r'[ \t\r\f\v]+', ' ', html.unescape(raw))


def main():
    out = sys.argv[1]
    args = sys.argv[2:]
    pat, site = None, 'en.wikipedia.org'
    while args and args[0].startswith('--'):
        if args[0] == '--grep':
            pat = re.compile(args[1], re.I)
        elif args[0] == '--site':
            site = args[1]
        elif args[0] == '--url':
            break
        args = args[2:]
    os.makedirs(out, exist_ok=True)
    if args and args[0] == '--url':
        for u in args[1:]:
            fn = os.path.join(out, 'url_' + re.sub(r'[^A-Za-z0-9]+', '_', u)[-80:] + '.txt')
            txt = get_url(u)
            open(fn, 'w', encoding='utf-8').write(u + '\n' + txt)
            print('== %s %d chars -> %s' % (u, len(txt), os.path.basename(fn)))
        return
    pre = '' if site == 'en.wikipedia.org' else site.split('.')[0] + '_' + site.split('.')[1] + '_'
    for t in args:
        fn = os.path.join(out, pre + re.sub(r'[^A-Za-z0-9]+', '_', t) + '.txt')
        if os.path.exists(fn):
            real, txt = t, open(fn, encoding='utf-8').read().split('\n', 1)[1]
        else:
            real, err = None, None
            for wait in (3, 20, 60):
                time.sleep(wait)
                try:
                    real, txt = get(t, site)
                    break
                except Exception as e:
                    err = e
            if real is None:
                print('FAIL %s: %s' % (t, err))
                continue
            open(fn, 'w', encoding='utf-8').write('https://%s/wiki/%s\n%s' % (site, real.replace(' ', '_'), txt))
        print('== %s (%s) %d chars' % (t, real, len(txt)))
        if pat:
            for s in re.split(r'(?<=[.!?])\s+', txt):
                if pat.search(s):
                    print('  - ' + s.strip()[:400])


if __name__ == '__main__':
    main()
