"""XDR schema order checker (r8-rev-destiny). Usage: python xdr_order.py <staged xml file>...
Reads the x-schema named in the root, checks every element's children against its ElementType:
unknown child, order (seq), required child missing, repeated child without maxOccurs="*".
"""
import os, re, sys
import xml.etree.ElementTree as ET

SCHEMA_DIR = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets\XML\Schema"

_cache = {}

def load_schema(name):
    if name in _cache:
        return _cache[name]
    path = os.path.join(SCHEMA_DIR, name)
    txt = open(path, encoding='utf-8', errors='replace').read()
    txt = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), txt, flags=re.S)
    root = ET.fromstring(txt)
    types = {}
    for et in root.iter():
        tag = et.tag.split('}')[-1]
        if tag != 'ElementType':
            continue
        nm = et.get('name')
        order = et.get('order', 'seq')
        content = et.get('content', 'mixed')
        kids = []
        for ch in et:
            ctag = ch.tag.split('}')[-1]
            if ctag == 'element':
                kids.append((ch.get('type'), ch.get('minOccurs', '1'), ch.get('maxOccurs', '1')))
            elif ctag == 'group':
                # flatten groups (rare); mark order many
                order = 'many'
                for g in ch:
                    if g.tag.split('}')[-1] == 'element':
                        kids.append((g.get('type'), '0', '*'))
        types[nm] = (order, content, kids)
    _cache[name] = types
    return types


def check_elem(el, types, path, out):
    tag = el.tag.split('}')[-1]
    if tag not in types:
        return
    order, content, kids = types[tag]
    children = [c for c in el if isinstance(c.tag, str)]
    if content == 'textOnly':
        if children:
            out.append('%s: textOnly element has children' % path)
        return
    names = [k[0] for k in kids]
    for c in children:
        ct = c.tag.split('}')[-1]
        if ct not in names:
            out.append('%s: unknown child <%s>' % (path, ct))
    if order == 'seq':
        i = 0
        for c in children:
            ct = c.tag.split('}')[-1]
            if ct not in names:
                continue
            # advance i to ct
            j = i
            ok = False
            while j < len(kids):
                if kids[j][0] == ct:
                    ok = True
                    break
                j += 1
            if not ok:
                # maybe repeated same as previous
                if i > 0 and kids[i - 1][0] == ct and kids[i - 1][2] == '*':
                    continue
                prev = kids[i - 1][0] if i > 0 else '(start)'
                out.append('%s: <%s> out of schema order (after <%s>)' % (path, ct, prev))
                continue
            # required skipped?
            for k in range(i, j):
                if kids[k][1] != '0':
                    out.append('%s: required <%s> missing before <%s>' % (path, kids[k][0], ct))
            if kids[j][2] == '*':
                i = j  # allow repeat
                # next different element moves on
                i = j + 1
                # but repeats of the same are handled by the 'repeated' rule below
            else:
                i = j + 1
        # repeated non-* elements
        seen = {}
        for c in children:
            ct = c.tag.split('}')[-1]
            seen[ct] = seen.get(ct, 0) + 1
        for nm, cnt in seen.items():
            for k in kids:
                if k[0] == nm and k[2] != '*' and cnt > 1:
                    out.append('%s: <%s> appears %d times' % (path, nm, cnt))
    for idx, c in enumerate(children):
        ct = c.tag.split('}')[-1]
        tchild = c.find('{*}Type') if False else None
        label = ct
        tnode = None
        for cc in c:
            if isinstance(cc.tag, str) and cc.tag.split('}')[-1] == 'Type':
                tnode = cc
                break
        if tnode is not None and tnode.text:
            label = '%s[%s]' % (ct, tnode.text.strip())
        check_elem(c, types, path + '/' + label, out)


def fix_repeats(xml_path):
    pass


def main(paths):
    total = 0
    for p in paths:
        raw = open(p, encoding='utf-8').read()
        m = re.search(r'x-schema:[^"]*?([A-Za-z0-9_]+\.xml)', raw)
        if not m:
            print('%s: no x-schema' % p)
            continue
        types = load_schema(m.group(1))
        root = ET.fromstring(raw.encode('utf-8'))
        out = []
        check_elem(root, types, root.tag.split('}')[-1], out)
        # The seq walker above allows a '*' element once per position; re-check true repeats separately
        for line in out:
            print('%s: %s' % (os.path.basename(p), line))
        total += len(out)
        print('%s: %d problems (schema %s)' % (os.path.basename(p), len(out), m.group(1)))
    return total

if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
