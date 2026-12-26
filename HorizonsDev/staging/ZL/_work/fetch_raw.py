# -*- coding: ascii -*-
"""Fetch Wikipedia wikitext (index.php?action=raw, follows #REDIRECT) when the API is rate-limited; markup stripped
roughly.  python fetch_raw.py <outdir> "Title" ...  -> <outdir>/<Title>.txt (first line = URL)"""
import sys, os, re, time, urllib.request, urllib.parse
sys.dont_write_bytecode = True
UA = {'User-Agent': 'research-script/1.0 (generic client)'}


def raw(title):
    for _ in range(3):
        url = 'https://en.wikipedia.org/w/index.php?' + urllib.parse.urlencode({'title': title, 'action': 'raw'})
        txt = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode('utf-8')
        m = re.match(r'\s*#REDIRECT\s*\[\[([^\]|#]+)', txt, re.I)
        if not m:
            return title, txt
        title = m.group(1)
    return title, txt


def strip(t):
    t = re.sub(r'<ref[^>]*/>', '', t)
    t = re.sub(r'<ref.*?</ref>', '', t, flags=re.S)
    for _ in range(3):
        t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'{2,}", '', t)
    t = re.sub(r'<[^>]+>', '', t)
    return t


out = sys.argv[1]
os.makedirs(out, exist_ok=True)
for t in sys.argv[2:]:
    fn = os.path.join(out, re.sub(r'[^A-Za-z0-9]+', '_', t) + '.txt')
    if os.path.exists(fn) and os.path.getsize(fn) > 200:
        print('== %s (cached)' % t)
        continue
    try:
        real, txt = raw(t)
    except Exception as e:
        print('FAIL %s: %s' % (t, e))
        time.sleep(5)
        continue
    txt = strip(txt)
    open(fn, 'w', encoding='utf-8').write('https://en.wikipedia.org/wiki/%s\n%s' % (real.replace(' ', '_'), txt))
    print('== %s (%s) %d chars' % (t, real, len(txt)))
    time.sleep(1.5)
