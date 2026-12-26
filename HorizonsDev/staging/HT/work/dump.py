# usage: python dump.py OUTFILE TYPE [TYPE ...]      (TYPE may omit the BUILDING_ prefix)
#        python dump.py --grep OUTFILE TAGPATH_REGEX [MAXHITS]   -> list entries whose XML matches a regex (with the matching snippet)
import json, os, io, re, sys, glob
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
W = os.path.join(S, "staging", "HT", "work")
CACHE = os.path.join(W, "entries.json")


def ln(el):
    t = el.tag
    if not isinstance(t, str):
        return None
    return t.rsplit('}', 1)[-1]


def ser(el, depth=0):
    """Serialize without namespace, tab indented."""
    name = ln(el)
    if name is None:
        return ''
    ch = [c for c in el if ln(c) is not None]
    ind = '\t' * depth
    if not ch:
        t = (el.text or '').strip()
        return '%s<%s>%s</%s>\n' % (ind, name, t, name)
    s = '%s<%s>\n' % (ind, name)
    for c in ch:
        s += ser(c, depth + 1)
    s += '%s</%s>\n' % (ind, name)
    return s


def build():
    R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
    files = sorted(glob.glob(os.path.join(MOD, 'Assets', 'XML', 'Buildings', '*CIV4BuildingInfos.xml')))
    for leaf in R['module_leaves']:
        for base, dirs, fs in os.walk(os.path.join(MOD, leaf)):
            for f in fs:
                if f.lower().endswith('civ4buildinginfos.xml'):
                    files.append(os.path.join(base, f))
    E = {}
    order = []
    for p in files:
        try:
            root = etree.parse(p, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()
        except Exception as e:
            print('PARSE FAIL', p, e)
            continue
        n = 0
        for el in root.iter():
            if ln(el) != 'BuildingInfo':
                continue
            t = None
            for c in el:
                if ln(c) == 'Type':
                    t = (c.text or '').strip()
                    break
            if not t:
                continue
            x = ser(el)
            fn = os.path.basename(p)
            if t in E:
                E[t].append([fn, x])
            else:
                E[t] = [[fn, x]]
                order.append(t)
            n += 1
        print('%5d  %s' % (n, os.path.relpath(p, MOD)))
    json.dump({'E': E, 'order': order}, io.open(CACHE, 'w', encoding='utf-8'))
    return E, order


def load():
    if not os.path.exists(CACHE):
        return build()
    d = json.load(io.open(CACHE, encoding='utf-8'))
    return d['E'], d['order']


def main(argv):
    E, order = load()
    if argv and argv[0] == '--grep':
        outp, rx = argv[1], re.compile(argv[2])
        mx = int(argv[3]) if len(argv) > 3 else 40
        ctx = int(argv[4]) if len(argv) > 4 else 0
        R = json.load(io.open(os.path.join(S, "tools", "hz_refs.json"), encoding='utf-8'))
        B = R['buildings']
        T = R['techs']
        hits = []
        for t in order:
            for fn, x in E[t]:
                m = rx.search(x)
                if m:
                    b = B.get(t, {})
                    tx = T.get(b.get('tech') or '', {}).get('x', -1)
                    hits.append((t, fn, b.get('cls'), b.get('tech'), tx, b.get('cost'), b.get('live'), x, m))
        out = io.open(os.path.join(W, outp), 'w', encoding='utf-8')
        out.write('regex %s : %d entries match\n' % (argv[2], len(hits)))
        import collections
        out.write('by class: %s\n' % dict(collections.Counter(h[2] for h in hits)))
        # prefer atomic-era hits first
        hits.sort(key=lambda h: (abs((h[4] if h[4] is not None else -1) - 77), h[0]))
        for h in hits[:mx]:
            t, fn, cls, tech, tx, cost, live, x, m = h
            lines = x.split('\n')
            # find the line index of the match
            pos = x.count('\n', 0, m.start())
            end = x.count('\n', 0, m.end())
            a = max(0, pos - ctx)
            b2 = min(len(lines), end + 1 + ctx)
            out.write('\n--- %s [%s] %s x%s cost %s live=%s (%s)\n' % (t, cls, tech, tx, cost, live, fn))
            out.write('\n'.join(lines[a:b2]) + '\n')
        out.close()
        print('wrote', outp, len(hits), 'hits')
        return
    outp = argv[0]
    out = io.open(os.path.join(W, outp), 'w', encoding='utf-8')
    for t in argv[1:]:
        if not t.startswith('BUILDING_'):
            t = 'BUILDING_' + t
        if t not in E:
            out.write('\n##### %s NOT FOUND\n' % t)
            continue
        for fn, x in E[t]:
            out.write('\n##### %s  (%s)\n' % (t, fn))
            out.write(x)
    out.close()
    print('wrote', outp)


if __name__ == '__main__':
    main(sys.argv[1:])
