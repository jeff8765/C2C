# -*- coding: ascii -*-
"""Fetch the plain-text extract of Wikipedia pages into src\\<slug>.txt (sources of the civic texts).

    python fetch_src.py "Page title" ["Other title" ...]        (lang prefix "de:" allowed; existing files are skipped)
    python fetch_src.py --url https://... name                   any page, tags stripped, into src\\<name>.txt
    python fetch_src.py --grep "Page title" "regex"            print matching sentences of a fetched page
"""
import os, re, sys, json, time, html, urllib.request, urllib.parse, urllib.error
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
UA = 'Mozilla/5.0 (compatible; C2C-mod-research-script/1.0; personal non-commercial use)'


def out(s):
    print(s.encode('ascii', 'replace').decode())


def slug(t):
    t = t.encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')[:80]


def get(url):
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as ex:
            if ex.code != 429:
                raise
    raise RuntimeError('429 three times')


def path_of(title):
    lang = 'en'
    if re.match(r'^[a-z]{2}:', title):
        lang, title = title[:2], title[3:]
    return lang, title, os.path.join(SRC, slug(lang + '_' + title) + '.txt')


def fetch(title):
    lang, title, path = path_of(title)
    if os.path.exists(path):
        return title, len(open(path, encoding='utf-8').read().split()), path
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1, 'format': 'json',
                                'titles': title})
    data = json.loads(get('https://%s.wikipedia.org/w/api.php?%s' % (lang, q)))
    p = list(data['query']['pages'].values())[0]
    text = p.get('extract') or ''
    if not text:
        return p.get('title', title), 0, None
    real = p.get('title', title)
    os.makedirs(SRC, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('URL https://%s.wikipedia.org/wiki/%s\nFETCHED 2026-12-05\n\n' % (lang, urllib.parse.quote(real.replace(' ', '_'))))
        f.write(text)
    time.sleep(1.5)
    return real, len(text.split()), path


def fetch_url(url, name):
    raw = get(url)
    raw = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', raw)
    text = html.unescape(re.sub(r'(?s)<[^>]+>', ' ', raw))
    text = re.sub(r'[ \t\r\f\v]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n', text)
    os.makedirs(SRC, exist_ok=True)
    path = os.path.join(SRC, slug(name) + '.txt')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('URL %s\nFETCHED 2026-12-05\n\n' % url)
        f.write(text)
    return len(text.split()), path


def grep(title, rx):
    p = path_of(title)[2]
    if not os.path.exists(p):
        p = os.path.join(SRC, slug(title) + '.txt')
    text = open(p, encoding='utf-8').read()
    for s in re.split(r'(?<=[.!?])\s+', text):
        if re.search(rx, s, re.I):
            out('- ' + s.strip()[:400])


if __name__ == '__main__':
    if sys.argv[1] == '--grep':
        grep(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == '--url':
        n, p = fetch_url(sys.argv[2], sys.argv[3])
        out('%s -> %d words' % (sys.argv[3], n))
    else:
        for t in sys.argv[1:]:
            try:
                real, n, path = fetch(t)
                out('%-45s -> %-45s %6d words%s' % (t[:45], real[:45], n, '' if path else ' NO PAGE'))
            except Exception as ex:
                out('%-45s FAILED %s' % (t, ex))
