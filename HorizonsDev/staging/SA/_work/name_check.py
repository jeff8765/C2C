# -*- coding: utf-8 -*-
"""name_check.py - are candidate English names free?  Checks the validator's name index (tools/hz_names.json: every
English name in the live mod incl. projects, units, techs ...), the survey building names and the English text of every
staged batch.  Usage: python name_check.py "Name one" "Name two" ..."""
import os, sys, re, json, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.dirname(os.path.dirname(HERE))
HZ = os.path.dirname(STAGING)


def norm(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


names = json.load(open(os.path.join(HZ, 'tools', 'hz_names.json'), encoding='utf-8'))
staged = {}
for f in glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', '**', '*.xml'), recursive=True):
    if os.sep + 'SA' + os.sep in f:
        continue
    for t in etree.parse(f, etree.XMLParser(recover=True)).getroot().iter():
        if isinstance(t.tag, str) and t.tag.endswith('TEXT'):
            tag = eng = None
            for c in t:
                if isinstance(c.tag, str) and c.tag.endswith('Tag'):
                    tag = c.text
                elif isinstance(c.tag, str) and c.tag.endswith('English'):
                    eng = c.text or ''
            if tag and eng and len(eng) < 80:
                staged.setdefault(norm(eng), []).append(tag)
for cand in sys.argv[1:]:
    n = norm(cand)
    hits = names.get(n, [])
    sh = staged.get(n, [])
    sub = [k for k in names if n and len(n) > 5 and n in k and k != n][:6]
    print('%-40s live=%s staged=%s similar=%s' % (cand, hits[:3] or '-', sh[:3] or '-', sub or '-'))
