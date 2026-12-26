# -*- coding: utf-8 -*-
"""subject_scan.py - where does the live mod (all GameText incl. modules) and the staged Horizons rounds mention a
subject?  For each keyword prints the number of text keys that mention it and up to N key names (with the English
name of the key if it is a name key).  Usage: python subject_scan.py [N] kw1 kw2 ...  (case-insensitive substrings)"""
import os, sys, re, glob
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
STAGING = os.path.dirname(os.path.dirname(HERE))
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
GT = os.path.join(MOD, 'Assets', 'XML', 'GameText')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def load(paths):
    out = {}
    for p in paths:
        try:
            root = etree.parse(p, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()
        except Exception:
            continue
        for t in root.iter():
            if ln(t) != 'TEXT':
                continue
            tag = eng = None
            for c in t:
                if ln(c) == 'Tag':
                    tag = (c.text or '').strip()
                elif ln(c) == 'English':
                    inner = [x for x in c if ln(x) == 'Text']
                    eng = ((inner[0].text if inner else c.text) or '').strip()
            if tag:
                out[tag] = (eng or '', os.path.relpath(p, MOD))
    return out


live = load([p for p in glob.glob(os.path.join(GT, '**', '*.xml'), recursive=True)])
staged = load(glob.glob(os.path.join(STAGING, '*', 'XML', 'GameText', '**', '*.xml'), recursive=True))
args = sys.argv[1:]
n = 6
if args and args[0].isdigit():
    n = int(args[0])
    args = args[1:]
for kw in args:
    k = kw.lower()
    for label, d in (('live', live), ('staged', staged)):
        hits = [(t, e, f) for t, (e, f) in d.items() if k in e.lower()]
        names = [(t, e) for t, e, f in hits if len(e) < 60]
        print('%-22s %-6s %4d keys; names: %s' % (kw, label, len(hits), '; '.join('%s=%s' % (t, e) for t, e in names[:n])))
        if hits and not names:
            print('%28s first: %s (%s)' % ('', hits[0][0], hits[0][2]))
