# usage: python infos.py <relative xml under Assets/XML> <InfoTag> TYPE [TYPE...]  -> compact dump of non-default fields
import sys, os
from lxml import etree
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
path = os.path.join(MOD, 'Assets', 'XML', sys.argv[1])
tag = sys.argv[2]
want = sys.argv[3:]
def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
def flat(e):
    ch = [c for c in e if ln(c)]
    if not ch:
        return '%s=%s' % (ln(e), (e.text or '').strip())
    return '%s{%s}' % (ln(e), '; '.join(flat(c) for c in ch))
root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
for el in root.iter():
    if ln(el) != tag:
        continue
    t = None
    for c in el:
        if ln(c) == 'Type':
            t = (c.text or '').strip()
    if want and not any((w == t) or (w.endswith('*') and t and t.startswith(w[:-1])) for w in want):
        continue
    parts = []
    for c in el:
        n = ln(c)
        if n is None or n in ('Type', 'Civilopedia', 'Strategy', 'Help', 'Button', 'Sound', 'Quote', 'SoundMP', 'iOrderPriority', 'HotKey', 'bAltDown', 'bShiftDown', 'bCtrlDown', 'iHotKeyPriority'):
            continue
        v = (c.text or '').strip()
        if not len(c) and v in ('', '0', 'NONE', '0.0'):
            continue
        parts.append(flat(c))
    print('### %s\n%s\n' % (t, ' | '.join(parts)))
