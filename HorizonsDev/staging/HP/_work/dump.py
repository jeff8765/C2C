# usage: python dump.py TYPE [TYPE ...]   -> prints live BuildingInfo entries (comments stripped), compacted
import sys, os, glob, re
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
want = [a for a in sys.argv[1:] if not a.startswith('--')]
compact = '--full' not in sys.argv
files = sorted(glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*CIV4BuildingInfos.xml')))
found = {}
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
def render(e, depth=0):
    # compact rendering: leaf -> "Tag: value", list of same leaf children on one line
    out = []
    ch = [c for c in e if ln(c)]
    if not ch:
        return ['  ' * depth + '%s: %s' % (ln(e), (e.text or '').strip())]
    if all(len(c) == 0 for c in ch) and len(set(ln(c) for c in ch)) == 1:
        return ['  ' * depth + '%s: [%s]' % (ln(e), ', '.join((c.text or '').strip() for c in ch))]
    out.append('  ' * depth + ln(e) + ':')
    for c in ch:
        out.extend(render(c, depth + 1))
    return out
for f in files:
    if len(found) == len(want):
        break
    root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
    for el in root.iter():
        if ln(el) != 'BuildingInfo':
            continue
        t = None
        for c in el:
            if ln(c) == 'Type':
                t = (c.text or '').strip()
                break
        if t in want and t not in found:
            found[t] = (f, el)
for t in want:
    if t not in found:
        print('### %s NOT FOUND in core building files' % t)
        continue
    f, el = found[t]
    print('### %s  (%s)' % (t, os.path.basename(f)))
    if compact:
        for c in el:
            if ln(c):
                print('\n'.join(render(c, 1)))
    else:
        print(etree.tostring(el, encoding='unicode'))
    print()
