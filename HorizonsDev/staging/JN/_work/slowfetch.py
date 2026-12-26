# -*- coding: ascii -*-
"""Slow fetch of a title list (one request every 20 s; Wikipedia rate-limits shared clients).
    python slowfetch.py <listfile>    lines: <outdir>|<site>|<title>   ; writes DONE marker line at the end"""
import sys, os, time, re
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch as F

for ln in open(sys.argv[1], encoding='utf-8').read().splitlines():
    if not ln.strip():
        continue
    out, site, title = ln.split('|', 2)
    pre = '' if site == 'en.wikipedia.org' else site.split('.')[0] + '_' + site.split('.')[1] + '_'
    fn = os.path.join(out, pre + re.sub(r'[^A-Za-z0-9]+', '_', title) + '.txt')
    if os.path.exists(fn) and os.path.getsize(fn) > 300:
        continue
    os.makedirs(out, exist_ok=True)
    for attempt in range(4):
        time.sleep(30 + 60 * attempt)
        try:
            real, txt = F.get(title, site)
            open(fn, 'w', encoding='utf-8').write('https://%s/wiki/%s\n%s' % (site, real.replace(' ', '_'), txt))
            print('ok %s %d' % (title, len(txt)), flush=True)
            break
        except Exception as e:
            print('retry %s %s' % (title, e), flush=True)
print('DONE', flush=True)
