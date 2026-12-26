# -*- coding: ascii -*-
"""Read-only helper of batch CH: print live XML entries (comments blanked) for given Types.

    python look.py BUILDING_X UNIT_Y ...        -> the entries, from Assets\\XML and Assets\\Modules
    python look.py --cost 38 49 70              -> the mod's cost table at those columns
    python look.py --grep REGEX                 -> Types of building entries whose text matches REGEX
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))


def blank_comments(s):
    out = []
    i = 0
    while True:
        j = s.find('<!--', i)
        if j < 0:
            out.append(s[i:])
            break
        k = s.find('-->', j + 4)
        if k < 0:
            k = len(s) - 3
        out.append(s[i:j])
        out.append(re.sub(r'[^\n]', ' ', s[j:k + 3]))
        i = k + 3
    return ''.join(out)


def files(kind):
    for base in ('Assets\\XML', 'Assets\\Modules'):
        for dp, dn, fn in os.walk(os.path.join(MOD, base)):
            for f in fn:
                if f.lower().endswith('.xml') and kind.lower() in f.lower():
                    yield os.path.join(dp, f)


def entries(kind, tag):
    pat = re.compile(r'<%s>.*?</%s>' % (tag, tag), re.S)
    for p in files(kind):
        try:
            s = blank_comments(io.open(p, encoding='utf-8', errors='replace').read())
        except Exception:
            continue
        for m in pat.finditer(s):
            t = re.search(r'<Type>([^<]+)</Type>', m.group(0))
            if t:
                yield t.group(1), p, m.group(0)


def main(a):
    if a and a[0] == '--cost':
        cb = dict((int(k), v) for k, v in R['cost_base'].items())
        for c in a[1:]:
            print(c, cb[int(c)])
        return
    if a and a[0] == '--grep':
        rx = re.compile(a[1], re.I)
        for t, p, e in entries('BuildingInfos', 'BuildingInfo'):
            if rx.search(e):
                pt = re.search(r'<PrereqTech>([^<]+)', e)
                print(t, pt.group(1) if pt else '-', os.path.basename(p))
        return
    want = set(a)
    kinds = [('BuildingInfos', 'BuildingInfo'), ('UnitInfos', 'UnitInfo'), ('TechInfos', 'TechInfo'),
             ('CivicInfos', 'CivicInfo'), ('PromotionInfos', 'PromotionInfo'), ('SpecialistInfos', 'SpecialistInfo')]
    for kind, tag in kinds:
        if not any(w.startswith(tag.replace('Info', '').upper()[:4]) for w in want):
            continue
        for t, p, e in entries(kind, tag):
            if t in want:
                e = re.sub(r'\n\s*\n+', '\n', e)
                print('=== %s  (%s)' % (t, os.path.relpath(p, MOD)))
                print(e)


if __name__ == '__main__':
    main(sys.argv[1:])
