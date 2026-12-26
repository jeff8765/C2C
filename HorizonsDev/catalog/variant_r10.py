# -*- coding: utf-8 -*-
"""Round 10: the two page variants, without building anything again (the pictures are the same for both).

    python variant_r10.py "17 November 2026 18:30"

Reads template.html and data.json (as build_data.py and splice_r10.py left them) and writes
    horizons-catalogue.pending.html     status "Round 10 - written, reviewed and tested in the game; not yet installed"
    horizons-catalogue.installed.html   status "Round 10 installed <the date and time given>"
Both are assemble_page.py's page exactly, with only the data's "strata.installed" set (null, or the text given). Round 9's
status stays as published ("firmament.installed": "16 November 2026", given to build_data.py as --installed)."""
import io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
if len(sys.argv) != 2 or not sys.argv[1].strip(): raise SystemExit('usage: python variant_r10.py "<date and time of the install>"')
t = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
d = io.open(os.path.join(HERE, 'data.json'), encoding='utf-8').read()
m = re.search(r'"strata":\{"installed":(null|"(?:[^"\\]|\\.)*")', d)
if not m or len(re.findall(r'"strata":\{"installed":', d)) != 1: raise SystemExit('data.json has no "strata":{"installed":... (build with build_data.py first)')
if '"firmament":{"installed":"16 November 2026"' not in d: raise SystemExit('round 9 status is not the published one: build with --installed "16 November 2026"')
def page(val):
    dd = d[:m.start(1)] + val + d[m.end(1):]
    json.loads(dd)
    assert t.count('__DATA__') == 1
    return t.replace('__DATA__', dd.replace('<', '\\u003c'))
for name, val in (('horizons-catalogue.pending.html', 'null'), ('horizons-catalogue.installed.html', json.dumps(sys.argv[1].strip(), ensure_ascii=False))):
    s = page(val)
    io.open(os.path.join(HERE, name), 'w', encoding='utf-8', newline='\n').write(s)
    print(name, len(s.encode('utf-8')), 'bytes; status:', 'installed ' + sys.argv[1].strip() if val != 'null' else 'not yet installed')
