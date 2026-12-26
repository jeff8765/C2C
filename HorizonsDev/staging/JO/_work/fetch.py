# -*- coding: ascii -*-
"""Fetch Wikipedia / Wikiquote article pages (HTML /wiki/ page, reduced to text) for fact checks.
The api.php endpoint is rate-limited for this machine (2026-12-05), the plain page is not.
    python fetch.py <outdir> [--site en.wikiquote.org] [--grep "regex"] "Title 1" "Title 2" ...
-> <outdir>/<Title>.txt (first line = URL); --grep prints only matching sentences."""
import sys, os, re, time, html, urllib.request, urllib.parse
sys.dont_write_bytecode = True
UA = {'User-Agent': 'Mozilla/5.0 research-script/1.0 (generic client)'}


def to_text(h):
    m = re.search(r'<div id="mw-content-text".*', h, re.S)
    if m:
        h = m.group(0)
    h = re.sub(r'(?s)<(script|style|table class="(?:infobox|navbox|sidebar)[^"]*")[^>]*>.*?</(script|style|table)>', ' ', h)
    h = re.sub(r'(?s)<sup[^>]*class="reference"[^>]*>.*?</sup>', '', h)
    h = re.sub(r'(?i)<(br|/p|/li|/h[1-6]|/tr|/dd|/dt)[^>]*>', '\n', h)
    h = re.sub(r'<[^>]+>', '', h)
    h = html.unescape(h)
    h = re.sub(r'[ \t]+', ' ', h)
    h = re.sub(r'\n\s*\n+', '\n', h)
    return h.strip()


def get(site, title):
    url = 'https://%s/wiki/%s' % (site, urllib.parse.quote(title.replace(' ', '_')))
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60)
    real = urllib.parse.unquote(r.geturl().rsplit('/wiki/', 1)[-1])
    return real, to_text(r.read().decode('utf-8', 'replace')), url


def main():
    out = sys.argv[1]
    args = sys.argv[2:]
    site, pat = 'en.wikipedia.org', None
    while args and args[0].startswith('--'):
        if args[0] == '--site':
            site = args[1]
        elif args[0] == '--grep':
            pat = re.compile(args[1], re.I)
        args = args[2:]
    os.makedirs(out, exist_ok=True)
    pre = '' if site == 'en.wikipedia.org' else site.split('.')[1] + '_'
    for t in args:
        fn = os.path.join(out, pre + re.sub(r'[^A-Za-z0-9]+', '_', t) + '.txt')
        if os.path.exists(fn) and os.path.getsize(fn) > 200:
            real, txt = t, open(fn, encoding='utf-8').read().split('\n', 1)[1]
        else:
            real = None
            for wait in (1, 5, 20):
                time.sleep(wait)
                try:
                    real, txt, url = get(site, t)
                    break
                except Exception as e:
                    err = e
            if real is None:
                print('FAIL %s: %s' % (t, err))
                continue
            open(fn, 'w', encoding='utf-8').write('https://%s/wiki/%s\n%s' % (site, real, txt))
        print('== %s (%s) %d chars' % (t, real, len(txt)))
        if pat:
            for s in re.split(r'(?<=[.!?])\s+', txt):
                if pat.search(s):
                    print('  - ' + s.strip()[:350])


if __name__ == '__main__':
    main()
