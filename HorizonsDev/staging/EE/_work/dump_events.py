# -*- coding: utf-8 -*-
"""Dump live core events/triggers into compact one-line-per-entry text files for grepping."""
import os, re, sys, json
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))

def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None

def flat(el):
    """compact repr of an element subtree"""
    kids = [c for c in el if ln(c)]
    if not kids:
        return (el.text or '').strip()
    return '{' + ' '.join('%s=%s' % (ln(c), flat(c)) for c in kids) + '}'

def load(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True)).getroot()

def dump(path, kind, out):
    root = load(path)
    n = 0
    with open(out, 'w', encoding='utf-8') as f:
        for el in root.iter():
            if ln(el) != kind:
                continue
            n += 1
            parts = []
            for c in el:
                if ln(c) is None:
                    continue
                parts.append('%s=%s' % (ln(c), flat(c)))
            f.write(' | '.join(parts) + '\n')
    print(out, n)

dump(os.path.join(MOD, 'Assets', 'XML', 'Events', 'CIV4EventTriggerInfos.xml'), 'EventTriggerInfo', os.path.join(HERE, 'core_triggers.txt'))
dump(os.path.join(MOD, 'Assets', 'XML', 'Events', 'CIV4EventInfos.xml'), 'EventInfo', os.path.join(HERE, 'core_events.txt'))

# text: english only
root = load(os.path.join(MOD, 'Assets', 'XML', 'GameText', 'Events_CIV4GameText.xml'))
n = 0
with open(os.path.join(HERE, 'core_event_text.txt'), 'w', encoding='utf-8') as f:
    for t in root.iter():
        if ln(t) != 'TEXT':
            continue
        tag = eng = None
        for c in t:
            if ln(c) == 'Tag':
                tag = (c.text or '').strip()
            elif ln(c) == 'English':
                eng = (c.text or '').strip()
        f.write('%s\t%s\n' % (tag, (eng or '').replace('\n', ' ')))
        n += 1
print('text', n)
