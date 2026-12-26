# -*- coding: ascii -*-
"""Read-only peek at live entries (units, buildings, ...) for batch LA.  python peek_la.py UnitInfo UNIT_X [UNIT_Y ...]
   'full' as the first argument after the kind prints the whole entry."""
import json, os, sys
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def main():
    kind = sys.argv[1]
    args = sys.argv[2:]
    full = False
    if args and args[0] == 'full':
        full, args = True, args[1:]
    want = set(args)
    for rel in R['kinds'][kind]['files']:
        p = os.path.join(MOD, rel)
        if not os.path.isfile(p):
            continue
        root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) != kind:
                continue
            t = [c for c in e if ln(c) == 'Type']
            if not t or (t[0].text or '').strip() not in want:
                continue
            print('## %s  (%s)' % (t[0].text.strip(), rel))
            for c in e:
                if not ln(c):
                    continue
                kids = [x for x in c if ln(x)]
                if kids:
                    s = etree.tostring(c, encoding='unicode')
                    s = ' '.join(s.split())
                    s = s.replace(' xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml"', '')
                    if not full and len(s) > 300:
                        s = s[:300] + ' ...'
                    print('   ', s)
                else:
                    print('    %s=%s' % (ln(c), (c.text or '').strip()))


main()
