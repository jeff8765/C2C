# -*- coding: ascii -*-
"""Reviewer r14-rev-c: fetch pages MYSELF (fresh, into rev_src\\) and print the sentences that carry each claim.

    python rev_fact.py <checks file>     lines:  "lang:Page title" | regex | regex ...    (# = comment)

Fetch = Wikipedia API plain-text extract (as the author's fetch_src.py), cached in rev_src\\ for this review only.
A regex with no matching sentence prints MISSING - that claim is then rewritten or removed in the text.
"""
import os, re, sys, json, time, urllib.request, urllib.parse, urllib.error
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'rev_src')
UA = 'Mozilla/5.0 (compatible; mod-research-script/1.0; personal non-commercial use)'


def out(s):
    print(s.encode('ascii', 'replace').decode())


def fetch(spec):
    lang, title = ('en', spec)
    if re.match(r'^[a-z]{2}:', spec):
        lang, title = spec[:2], spec[3:]
    path = os.path.join(SRC, re.sub(r'[^A-Za-z0-9]+', '_', lang + '_' + title.encode('ascii', 'ignore').decode())[:80] + '.txt')
    if os.path.exists(path):
        return open(path, encoding='utf-8').read()
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1, 'format': 'json',
                                'titles': title})
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            req = urllib.request.Request('https://%s.wikipedia.org/w/api.php?%s' % (lang, q), headers={'User-Agent': UA})
            data = json.loads(urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace'))
            break
        except urllib.error.HTTPError as ex:
            if ex.code != 429:
                raise
    p = list(data['query']['pages'].values())[0]
    text = p.get('extract') or ''
    os.makedirs(SRC, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('URL https://%s.wikipedia.org/wiki/%s\n\n%s' % (lang, urllib.parse.quote(p.get('title', title).replace(' ', '_')), text))
    time.sleep(1.0)
    return open(path, encoding='utf-8').read()


def main(fn):
    for line in open(fn, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = [x.strip() for x in line.split(' | ')]
        try:
            text = fetch(parts[0])
        except Exception as ex:
            out('== %s FAILED %s' % (parts[0], ex))
            continue
        out('== %s (%d words)' % (parts[0], len(text.split())))
        sents = re.split(r'(?<=[.!?])\s+|\n+', text)
        for rx in parts[1:]:
            hits = [s for s in sents if re.search(rx, s, re.I)]
            if not hits:
                out('  MISSING  /%s/' % rx)
            for s in hits[:2]:
                out('  [%s] %s' % (rx[:18], s.strip()[:260]))


if __name__ == '__main__':
    main(sys.argv[1])
