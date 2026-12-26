# -*- coding: ascii -*-
"""python -B fetch2.py <outdir> "Title" ...  : Wikipedia plain extract (API); on failure the raw wikitext (index.php?action=raw,
markup stripped roughly). First line of each file = URL. Titles may use \\uXXXX escapes."""
import sys, os, re, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch
import importlib.util
spec = importlib.util.spec_from_file_location('fr', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fetch_raw_lib.py'))
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
import urllib.request, urllib.parse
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
    return re.sub(r'<[^>]+>', '', t)
for t in sys.argv[2:]:
    t = t.encode('ascii').decode('unicode_escape')
    fn = os.path.join(out, re.sub(r'[^A-Za-z0-9]+', '_', t.encode('ascii', 'replace').decode()) + '.txt')
    if os.path.exists(fn) and os.path.getsize(fn) > 300:
        print('== have', t); continue
    real = txt = None
    try:
        time.sleep(2)
        real, txt = fetch.get(t)
    except Exception as e:
        try:
            time.sleep(4)
            real, txt = raw(t); txt = strip(txt)
        except Exception as e2:
            print('FAIL', t, e2); continue
    if txt:
        open(fn, 'w', encoding='utf-8').write('https://en.wikipedia.org/wiki/%s\n%s' % (real.replace(' ', '_'), txt))
    print('==', t, '->', real, len(txt or ''))
