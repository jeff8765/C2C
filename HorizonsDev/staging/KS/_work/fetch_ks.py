# -*- coding: ascii -*-
"""fetch_ks.py - fetch sources for batch KS's fact check (data only: searched with grep, never executed).

    python -I fetch_ks.py wiki "Page title" [...]      raw wikitext (references included) -> src/w_<slug>.txt
    python -I fetch_ks.py url <name> <url>             any page -> src/u_<name>.txt (HTML tags stripped)
"""
import os, re, sys, time, html, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
UA = {'User-Agent': 'research-client/1.0 (fact check of a game text)'}


def get(url):
    for attempt in range(5):
        req = urllib.request.Request(url, headers=UA)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read().decode('utf-8', 'replace')
            time.sleep(2)
            return data
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 4:
                raise
            time.sleep(15 * (attempt + 1))


def slug(t):
    return re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')[:80]


def save(name, text):
    if not os.path.isdir(SRC):
        os.makedirs(SRC)
    p = os.path.join(SRC, name + '.txt')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
    print('%-60s %7d chars' % (name, len(text)))


def main():
    mode = sys.argv[1]
    if mode == 'wiki':
        for t in sys.argv[2:]:
            q = urllib.parse.urlencode({'title': t, 'action': 'raw', 'redirect': 'yes'})
            try:
                txt = get('https://en.wikipedia.org/w/index.php?' + q)
            except Exception as e:
                print('FAIL', t, e)
                continue
            m = re.match(r'#REDIRECT\s*\[\[([^\]]+)\]\]', txt, re.I)
            if m:
                q = urllib.parse.urlencode({'title': m.group(1), 'action': 'raw'})
                txt = get('https://en.wikipedia.org/w/index.php?' + q)
            save('w_' + slug(t), txt)
    elif mode == 'url':
        name, url = sys.argv[2], sys.argv[3]
        try:
            raw = get(url)
        except Exception as e:
            print('FAIL', name, e)
            return
        raw = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', raw)
        txt = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
        txt = re.sub(r'[ \t\r\f\v]+', ' ', txt)
        txt = re.sub(r'\n\s*\n+', '\n', txt)
        save('u_' + name, txt)


if __name__ == '__main__':
    main()
