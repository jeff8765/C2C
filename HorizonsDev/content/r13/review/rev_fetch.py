# -*- coding: ascii -*-
"""Reviewer's own fetch (r13-rev): English Wikipedia plain-text extracts -> review/src/w_<title>.txt,
and any other URL -> review/src/u_<name>.txt (HTML stripped).
    python rev_fetch.py wiki <title> ...
    python rev_fetch.py url <name> <url>
Generic client name; nothing about the user or the project is sent."""
import json
import os
import re
import sys
import time
import html
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
UA = 'Mozilla/5.0 (research script; plain-text extracts)'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    return urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')


def wiki(title):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'explaintext': 1, 'redirects': 1,
                                'format': 'json', 'titles': title})
    data = json.loads(get('https://en.wikipedia.org/w/api.php?' + q))
    p = list(data['query']['pages'].values())[0]
    txt = p.get('extract') or ''
    fn = os.path.join(SRC, 'w_' + re.sub(r"[^A-Za-z0-9.\-]+", '_', title) + '.txt')
    with open(fn, 'w', encoding='utf-8') as f:
        f.write('SOURCE https://en.wikipedia.org/wiki/%s (title %s, fetched %s)\n\n' % (
            urllib.parse.quote(title.replace(' ', '_')), p.get('title'), time.strftime('%Y-%m-%d')))
        f.write(txt)
    return p.get('title'), len(txt)


def url(name, u):
    raw = get(u)
    raw = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', raw)
    txt = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
    txt = re.sub(r'[ \t\r\f\v]+', ' ', txt)
    txt = re.sub(r'\n\s*\n+', '\n', txt)
    fn = os.path.join(SRC, 'u_' + name + '.txt')
    with open(fn, 'w', encoding='utf-8') as f:
        f.write('SOURCE %s (fetched %s)\n\n' % (u, time.strftime('%Y-%m-%d')))
        f.write(txt)
    return name, len(txt)


if __name__ == '__main__':
    os.makedirs(SRC, exist_ok=True)
    mode = sys.argv[1]
    if mode == 'wiki':
        for t in sys.argv[2:]:
            for attempt in range(4):
                try:
                    print(t, '->', wiki(t))
                    break
                except Exception as e:
                    print(t, 'FAILED', e)
                    time.sleep(10 * (attempt + 1))
            time.sleep(2)
    else:
        try:
            print(url(sys.argv[2], sys.argv[3]))
        except Exception as e:
            print(sys.argv[2], 'FAILED', e)
