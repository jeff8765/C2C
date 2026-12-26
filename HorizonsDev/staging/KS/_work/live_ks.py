# -*- coding: ascii -*-
"""READ-ONLY loader of the live game for batch KS (merged XML of core + MLF modules, as the DLL loads it).

    python live_ks.py find "<english name>" ...     Types whose English name matches (all kinds)
    python live_ks.py show <TYPE>                   the merged entry's tags (first 60 lines)
    python live_ks.py dump                          writes _work/live_ks.json (types, names, key tags) for gen_ks.py

Uses HZ\\survey\\c2c_model.py (MLF order, sparse merges). Unit <Builds> lists are united over all entries.
"""
import io, os, sys, json, re
from collections import OrderedDict, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'survey'))
import c2c_model as M
from lxml import etree

LEAVES, DISABLED = M.module_leaf_dirs('listed')


def files(core_rel_dir, core_name, suffix):
    out = []
    if core_name:
        p = os.path.join(M.XML, core_rel_dir, core_name)
        if os.path.exists(p):
            out.append(p)
    out += [f for f in M.files_matching(os.path.join(M.XML, core_rel_dir), suffix, recursive=False) if f not in out]
    for d in LEAVES:
        out += M.files_matching(d, suffix)
    return out


KINDS = [
    ('tech', 'Technologies', 'CIV4TechInfos.xml', '_CIV4TechInfos.xml', 'TechInfo'),
    ('building', 'Buildings', 'CIV4BuildingInfos.xml', '_CIV4BuildingInfos.xml', 'BuildingInfo'),
    ('project', 'GameInfo', 'CIV4ProjectInfo.xml', '_CIV4ProjectInfo.xml', 'ProjectInfo'),
    ('unit', 'Units', 'CIV4UnitInfos.xml', '_CIV4UnitInfos.xml', 'UnitInfo'),
    ('build', 'Units', 'CIV4BuildInfos.xml', '_CIV4BuildInfos.xml', 'BuildInfo'),
    ('improvement', 'Terrain', 'CIV4ImprovementInfos.xml', '_CIV4ImprovementInfos.xml', 'ImprovementInfo'),
    ('terrain', 'Terrain', 'CIV4TerrainInfos.xml', '_CIV4TerrainInfos.xml', 'TerrainInfo'),
    ('feature', 'Terrain', 'CIV4FeatureInfos.xml', '_CIV4FeatureInfos.xml', 'FeatureInfo'),
    ('bonus', 'Terrain', 'CIV4BonusInfos.xml', '_CIV4BonusInfos.xml', 'BonusInfo'),
]

_cache = {}


def load(kind):
    if kind in _cache:
        return _cache[kind]
    for k, d, core, suf, tag in KINDS:
        if k == kind:
            fl = files(d, core, suf)
            merged, log = M.load_infos(fl, tag)
            if kind == 'unit':
                # Builds lists unite over all entries (CvUnitInfo copyNonDefaults)
                allb = defaultdict(list)
                for path in fl:
                    root = M.parse_xml(path)
                    for info in M.descend(root, 'UnitInfo'):
                        t = M.kidtxt(info, 'Type')
                        b = M.kid(info, 'Builds')
                        if b is not None:
                            for c in M.kids(b, 'BuildType'):
                                v = M.txt(c)
                                if v not in allb[t]:
                                    allb[t].append(v)
                merged['__builds__'] = allb
            _cache[kind] = merged
            return merged
    raise KeyError(kind)


_text = None


def text():
    global _text
    if _text is None:
        _text = M.load_gametext()[0]
    return _text


def name(e):
    k = e.get('Description')
    v = text().get(k) if k else None
    return M.clean_name(v) if v else ''


def find(pat):
    rx = re.compile(pat, re.I)
    for k, d, core, suf, tag in KINDS:
        m = load(k)
        for t, e in m.items():
            if t == '__builds__':
                continue
            n = name(e)
            if rx.search(n or '') or rx.search(t):
                print('%-12s %-55s %s  [%s]' % (k, t, n, M.rel(e.defined_in)))


def show(t):
    for k, d, core, suf, tag in KINDS:
        m = load(k)
        if t in m:
            e = m[t]
            print('#', k, t, name(e), M.rel(e.defined_in), 'patched by', [M.rel(p) for p in e.patched_by])
            for tg, el in e.tags.items():
                s = etree.tostring(el, encoding='unicode')
                s = re.sub(r'\s+', ' ', re.sub(r'xmlns="[^"]*"', '', s))
                print('  ', s[:300])
            if k == 'unit':
                print('   UNITED BUILDS:', m['__builds__'].get(t))
            return
    print('not found', t)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'find':
        for p in sys.argv[2:]:
            find(p)
    elif cmd == 'show':
        for t in sys.argv[2:]:
            show(t)
