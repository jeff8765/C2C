# -*- coding: utf-8 -*-
"""Reviewer r8-rev-threads-3: every live / staged info entry that names one of the given Types (comments ignored),
with the entry's own PrereqTech (or TechPrereq) and its frozen cost column.

    python refs.py TYPE [TYPE ...]
"""
import os, sys, re
from lxml import etree
import live

MOD = live.MOD
HZ = live.HZ


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def files():
    for base in (os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules'), os.path.join(HZ, 'staging')):
        for dp, dn, fn in os.walk(base):
            if os.sep + '_work' in dp or 'GameText' in dp or os.sep + 'Art' in dp:
                continue
            for f in fn:
                if f.lower().endswith('.xml') and 'infos' in f.lower() and 'artdefines' not in f.lower():
                    yield os.path.join(dp, f)


def main():
    want = sys.argv[1:]
    rx = re.compile(r'\b(' + '|'.join(map(re.escape, want)) + r')\b')
    for p in files():
        raw = open(p, 'rb').read()
        if not rx.search(raw.decode('utf-8', 'replace')):
            continue
        try:
            t = etree.parse(p, etree.XMLParser(recover=True, remove_comments=True))
        except Exception:
            continue
        for e in t.iter():
            if not isinstance(e.tag, str):
                continue
            kids = [c for c in e if ln(c) == 'Type']
            if not kids:
                continue
            own = (kids[0].text or '').strip()
            s = etree.tostring(e, encoding='unicode')
            hits = set(rx.findall(s)) - {own}
            if not hits:
                continue
            # skip nested entries (report the innermost entry only)
            inner = [d for d in e.iter() if d is not e and isinstance(d.tag, str) and [c for c in d if ln(c) == 'Type']
                     and set(rx.findall(etree.tostring(d, encoding='unicode'))) - {(d.find('Type').text or '').strip() if d.find('Type') is not None else ''}]
            if inner and ln(e) not in ('BuildingInfo', 'UnitInfo', 'CivicInfo', 'EventTriggerInfo', 'EventInfo', 'TraitInfo',
                                       'ProjectInfo', 'PromotionInfo', 'TechInfo', 'BonusInfo', 'ImprovementInfo'):
                continue
            tech = ''
            for tag in ('PrereqTech', 'TechPrereq'):
                x = e.find('.//' + tag) if e.find(tag) is None else e.find(tag)
                if x is not None and x.text:
                    tech = x.text.strip()
                    break
            ctx = []
            for h in hits:
                for m in re.finditer(r'<(\w+)>\s*' + re.escape(h), s):
                    ctx.append(m.group(1))
                for m in re.finditer(r'<(\w+)>[^<]*</\w+>\s*<\w+>\s*' + re.escape(h), s):
                    pass
            print('%-45s %-14s %-32s c%-4s names %s via %s   [%s]' % (own, ln(e), tech, live.COLS.get(tech, '?'),
                  ','.join(sorted(hits)), ','.join(sorted(set(ctx))), os.path.relpath(p, MOD)))


if __name__ == '__main__':
    main()
