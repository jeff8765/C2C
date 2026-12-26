# -*- coding: utf-8 -*-
"""Read-only access to the LIVE unit infos and unit art defines (core + enabled modules + installed Horizons files).
First FULL definition of a Type wins; zDepend merge entries are returned separately by load_merges()."""
import json, os, glob, copy
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
MS = os.path.abspath(os.path.join(HERE, '..'))
HZ = os.path.abspath(os.path.join(MS, '..', '..'))
MOD = os.path.abspath(os.path.join(HZ, '..'))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def _files(kind):
    fs = [os.path.join(MOD, rel) for rel in R['kinds'][kind]['files']]
    suffix = {'UnitInfo': '_CIV4UnitInfos.xml', 'UnitArtInfo': '_CIV4ArtDefines_Unit.xml'}[kind]
    for f in sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', 'Horizons', '*' + suffix))):
        if f not in fs:
            fs.append(f)
    return fs


def load_live(kind):
    out, merges = {}, {}
    for f in _files(kind):
        root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        z = os.path.basename(f).lower().startswith('zdepend')
        for e in root.iter():
            if ln(e) == kind:
                t = [c for c in e if ln(c) == 'Type']
                if not (t and t[0].text):
                    continue
                name = t[0].text.strip()
                if z:
                    merges.setdefault(name, []).append((f, e))
                elif name not in out:
                    out[name] = e
    return out, merges


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def show(el):
    e = strip_ns(copy.deepcopy(el))
    return etree.tostring(e, pretty_print=True).decode()


if __name__ == '__main__':
    import sys
    U, M = load_live('UnitInfo')
    A, _ = load_live('UnitArtInfo')
    for t in sys.argv[1:]:
        if t in U:
            print(show(U[t]))
            for f, e in M.get(t, []):
                print('-- merge in', os.path.basename(f))
                print(show(e))
        elif t in A:
            print(show(A[t]))
        else:
            print('NOT FOUND', t)
