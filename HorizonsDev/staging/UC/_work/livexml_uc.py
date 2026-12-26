# -*- coding: utf-8 -*-
"""Batch UC: the LIVE UnitInfo / UnitArtInfo entries as the game merges them (read-only for the game).

File order = the load order of tools\\build_names_r7.py (core XML, then the MLF-enabled module leaf folders in listed
order, files of a folder alphabetically - FindFirstFile on NTFS, CvXMLLoadUtilitySetMod.cpp 380).  A later entry with
the same Type is a sparse merge (CvXMLLoadUtilitySet.cpp copyNonDefaults): its LISTS are united with the earlier ones
(child elements not yet present are appended), its scalars replace; bForceOverwrite 1 replaces the whole entry.
Comments are dropped by the parser.  Only files whose name holds 'UnitInfos' or 'ArtDefines_Unit' are read.

    UNITS, ARTS = load()       # Type -> lxml element (namespace-free deep copy, merged)
"""
import copy, os, sys
from lxml import etree

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'tools'))
import build_names_r7 as BN  # noqa: E402
M = BN.M


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def strip_ns(el):
    for e in el.iter():
        if isinstance(e.tag, str) and '}' in e.tag:
            e.tag = e.tag.split('}', 1)[1]
    return el


def child(el, tag):
    for c in el:
        if ln(c) == tag:
            return c
    return None


def is_list(el):
    return len([c for c in el if ln(c)]) > 0


def _merge(old, new):
    for c in new:
        tag = ln(c)
        if not tag or tag == 'Type':
            continue
        o = child(old, tag)
        if o is None:
            old.append(copy.deepcopy(c))
        elif is_list(c):
            have = set(etree.tostring(x) for x in o if ln(x))
            for x in c:
                if ln(x) and etree.tostring(x) not in have:
                    o.append(copy.deepcopy(x))
        else:
            o.text = c.text


def files():
    out = list(BN.core_files())
    for d in M.module_leaf_dirs('listed')[0]:
        out += BN.module_files(d)
    return [p for p in out if 'unitinfos' in os.path.basename(p).lower() or 'artdefines_unit' in os.path.basename(p).lower()]


def load():
    units, arts, origin = {}, {}, {}
    parser = etree.XMLParser(remove_comments=True, huge_tree=True)
    for path in files():
        try:
            root = etree.parse(path, parser).getroot()
        except Exception:
            continue
        for e in root.iter():
            k = ln(e)
            if k not in ('UnitInfo', 'UnitArtInfo'):
                continue
            t = child(e, 'Type')
            if t is None or not (t.text or '').strip():
                continue
            t = t.text.strip()
            d = units if k == 'UnitInfo' else arts
            fo = child(e, 'bForceOverwrite')
            if t not in d or (fo is not None and (fo.text or '').strip() == '1'):
                d[t] = strip_ns(copy.deepcopy(e))
                origin[(k, t)] = path
            else:
                _merge(d[t], strip_ns(copy.deepcopy(e)))
    return units, arts, origin


if __name__ == '__main__':
    import time
    t0 = time.time()
    U, A, O = load()
    print('units', len(U), 'arts', len(A), '%.1f s' % (time.time() - t0))
    for t in sys.argv[1:]:
        e = U.get(t) if t in U else A.get(t)
        print(O.get(('UnitInfo', t)) or O.get(('UnitArtInfo', t)))
        print(etree.tostring(e, pretty_print=True).decode() if e is not None else 'MISSING')
