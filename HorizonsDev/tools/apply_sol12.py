# -*- coding: utf-8 -*-
"""Replace the body of the "Sol 12 - The Sol Map" guide page in the staged PD text with tools/sol12_v2.txt.

The PD author's generator (staging/PD/_work/pd_build.py) describes the old, defective map script; the page that ships must
describe the script that ships (mapfix/v2). Run after any regeneration of PD and before `integrate.py gather`. Idempotent.
"""
import os, re
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
path = os.path.join(S, 'staging', 'PD', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PD_CIV4GameText.xml')
body = open(os.path.join(HERE, 'sol12_v2.txt'), encoding='utf-8').read().strip()
body.encode('ascii')
assert '\n' not in body and '%' not in body
assert body.count('[LINK=') == body.count('[\\LINK]') and body.count('[BOLD]') == body.count('[\\BOLD]')
raw = open(path, 'rb').read()
text = raw.decode('utf-8')
m = re.search(r'(<Tag>TXT_KEY_CONCEPT_HZ_SOL_MAP_PEDIA</Tag>\s*<English>)(.*?)(</English>)', text, re.S)
assert m, 'Sol 12 page not found'
import sys
if '--if-stale' in sys.argv:
    cur = m.group(2)
    stale = [w for w in ('Uranus', 'Neptune', 'Triton', 'Umbriel') if w not in cur] + [w for w in ('dice', 'no space features') if w in cur]
    if not stale:
        print('Sol 12: the staged page already describes the new map (left as written by the PD author)')
        raise SystemExit(0)
    print('Sol 12: staged page is stale (%s) - replacing it with tools/sol12_v2.txt' % ', '.join(stale))
new = text[:m.start(2)] + escape(body) + text[m.end(2):]
if new == text:
    print('Sol 12: already up to date')
else:
    open(path, 'wb').write(new.encode('utf-8'))
    print('Sol 12: page body replaced (%d -> %d chars)' % (len(m.group(2)), len(escape(body))))
