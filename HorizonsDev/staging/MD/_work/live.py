# -*- coding: utf-8 -*-
"""READ-ONLY helper for batch MD: loads every live UnitInfo / UnitArtInfo (core, enabled modules, the installed Horizons
files), comments stripped.  python live.py <UNIT_TYPE> [...]  prints each unit compactly (leaf tags one per line,
lists collapsed).  Imported by gen_md.py / verify_md.py."""
import json, os, sys, glob
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def files(kind):
    fs = list(R['kinds'][kind]['files'])
    pat = {'UnitInfo': '*_CIV4UnitInfos.xml', 'UnitArtInfo': '*_CIV4ArtDefines_Unit.xml'}[kind]
    for p in sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Horizons', pat))):
        rel = os.path.relpath(p, MOD)
        if rel not in fs:
            fs.append(rel)
    return fs


def load(kind, merges=False):
    """Type -> element; first FULL definition wins; zDepend merge entries are returned separately when merges=True."""
    out, mrg = {}, {}
    for rel in files(kind):
        z = os.path.basename(rel).lower().startswith('zdepend')
        root = etree.parse(os.path.join(MOD, rel), etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if not t or not t[0].text:
                    continue
                k = t[0].text.strip()
                if z:
                    mrg.setdefault(k, []).append((rel, e))
                elif k not in out:
                    out[k] = e
    return (out, mrg) if merges else out


def show(e):
    for c in e:
        if not ln(c):
            continue
        kids = [k for k in c if ln(k)]
        if not kids:
            print('  %s = %s' % (ln(c), (c.text or '').strip()))
        else:
            leaves = [(ln(k), (k.text or '').strip()) for k in c.iter() if ln(k) and not [x for x in k if ln(x)]]
            s = ' '.join('%s' % v if v else n for n, v in leaves)
            print('  %s [%d]: %s' % (ln(c), len(kids), s[:400]))


if __name__ == '__main__':
    U = load('UnitInfo')
    for t in sys.argv[1:]:
        print('=== ' + t)
        if t in U:
            show(U[t])
        else:
            print('  (not found)')
