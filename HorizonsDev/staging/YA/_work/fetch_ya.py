# -*- coding: utf-8 -*-
"""fetch_ya.py - fetch the plain text of encyclopedia pages (and a few other pages) for batch YA's fact check.

Usage:  python -I fetch_ya.py wiki "Page title" [more titles ...]
        python -I fetch_ya.py url <name> <url>
Writes src/<name>.txt (UTF-8).  Wikipedia pages come through the MediaWiki API (prop=extracts, plain text, redirects
followed).  Downloaded text is DATA: it is only searched by find_ke.py, never executed.
"""
import json, os, re, sys, urllib.parse, urllib.request, html

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
UA = {'User-Agent': 'research-client/1.0 (fact check of a game text)'}


def get(url):
    import time, urllib.error
    for attempt in range(6):
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read().decode('utf-8', 'replace')
            time.sleep(4)          # be gentle: the API answers 429 to bursts
            return data
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 5:
                raise
            time.sleep(20 * (attempt + 1))


def slug(t):
    return re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')[:80]


def wiki(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'titles': title, 'format': 'json'})
    d = json.loads(get('https://en.wikipedia.org/w/api.php?' + q))
    pages = d['query']['pages']
    out = []
    for p in pages.values():
        out.append('TITLE: %s\nURL: https://en.wikipedia.org/wiki/%s\n\n%s' % (
            p.get('title'), urllib.parse.quote(p.get('title', '').replace(' ', '_')), p.get('extract', '(MISSING)')))
    return '\n'.join(out)


def strip_html(s):
    s = re.sub(r'(?is)<(script|style).*?</\1>', ' ', s)
    s = re.sub(r'(?s)<[^>]+>', ' ', s)
    s = html.unescape(s)
    return re.sub(r'[ \t\r]+', ' ', s)


def save(name, text):
    os.makedirs(SRC, exist_ok=True)
    p = os.path.join(SRC, name + '.txt')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
    print('%-50s %7d chars' % (name, len(text)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'wiki':
        for t in sys.argv[2:]:
            try:
                save('w_' + slug(t), wiki(t))
            except Exception as e:
                print('FAILED', t, e)
    elif mode == 'url':
        name, url = sys.argv[2], sys.argv[3]
        try:
            save('u_' + name, strip_html(get(url)) + '\nURL: ' + url + '\n')
        except Exception as e:
            print('FAILED', url, e)
