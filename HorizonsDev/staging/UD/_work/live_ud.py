# -*- coding: utf-8 -*-
"""READ-ONLY helper for batch UD (round 11): every live UnitInfo / UnitArtInfo as the game merges them.

File order = tools/hz_refs_r11_installed.json 'kinds' (core XML, enabled modules, the installed Horizons files incl.
their zDepend merges). The first FULL definition of a Type is its base; every later entry with the same Type is a
sparse merge: a scalar it carries replaces the base value, a list it carries is UNITED with the base list
(CvXMLLoadUtility.h CopyNonDefaultsFromVector, ENGINE_FACTS_R8_UNITS 3.2 trap 1); bForceOverwrite 1 replaces all.
Comments are stripped by the parser.

    load('UnitInfo')            -> {Type: merged element}
    load('UnitInfo', raw=True)  -> ({Type: first full element}, {Type: [(file, merge element), ...]})
    python live_ud.py UNIT_X ... prints each unit compactly."""
import copy, json, os, sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def kids(el):
    return [c for c in el if ln(c)]


def _flat(e):
    return etree.tostring(e, encoding='unicode', with_tail=False)


def _merge(base, m):
    """apply sparse merge element m onto base (both namespace-free)."""
    for c in kids(m):
        tag = ln(c)
        if tag == 'Type':
            continue
        old = None
        for b in kids(base):
            if ln(b) == tag:
                old = b
                break
        if kids(c) and old is not None:      # a list / block: unite by child
            have = set(_flat(x) for x in kids(old))
            for x in kids(c):
                if _flat(x) not in have:
                    old.append(copy.deepcopy(x))
        elif old is not None:
            old.text = c.text
        else:
            base.append(copy.deepcopy(c))


_CACHE = {}


def load(kind, raw=False):
    key = (kind, raw)
    if key in _CACHE:
        return _CACHE[key]
    base, merges = {}, {}
    for rel in R['kinds'][kind]['files']:
        p = os.path.join(MOD, rel)
        if not os.path.exists(p):
            continue
        root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for e in root.iter():
            if ln(e) != kind:
                continue
            t = [c for c in e if ln(c) == 'Type']
            if not t or not t[0].text:
                continue
            k = t[0].text.strip()
            if k not in base:
                base[k] = strip_ns(copy.deepcopy(e))
            else:
                merges.setdefault(k, []).append((rel, strip_ns(copy.deepcopy(e))))
    if raw:
        _CACHE[key] = (base, merges)
        return base, merges
    out = {}
    for k, e in base.items():
        b = copy.deepcopy(e)
        for rel, m in merges.get(k, []):
            fo = [c for c in m if ln(c) == 'bForceOverwrite']
            if fo and (fo[0].text or '').strip() == '1':
                b = copy.deepcopy(m)
            else:
                _merge(b, m)
        out[k] = b
    _CACHE[key] = out
    return out


def show(e, width=300):
    for c in e:
        if not ln(c):
            continue
        ks = kids(c)
        if not ks:
            print('  %s = %s' % (ln(c), (c.text or '').strip()))
        else:
            leaves = [(ln(k), (k.text or '').strip()) for k in c.iter() if ln(k) and not kids(k)]
            s = ' '.join(v if v else n for n, v in leaves)
            print('  %s [%d]: %s' % (ln(c), len(ks), s[:width]))


if __name__ == '__main__':
    U = load('UnitInfo')
    base, mg = load('UnitInfo', raw=True)
    for t in sys.argv[1:]:
        print('=== ' + t)
        if t in U:
            show(U[t])
            for rel, m in mg.get(t, []):
                print('  [merge from %s: %s]' % (os.path.basename(rel), ' '.join(ln(c) for c in kids(m))))
        else:
            print('  (not found)')
