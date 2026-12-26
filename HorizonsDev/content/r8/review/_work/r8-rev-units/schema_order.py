# -*- coding: utf-8 -*-
"""Check child order / allowed children of staged XML against the C2C XDR schemas (reviewer r8-rev-units).

    python schema_order.py <staged batch dir>

For every element in every *.xml under Modules\ of the batch, finds the ElementType of the same name in the schema the
file names (x-schema:...), and reports children that are not declared or that appear out of sequence.
"""
import os, re, sys
import xml.etree.ElementTree as ET

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
SCHEMA_DIR = os.path.join(MOD, 'Assets', 'XML', 'Schema')

_cache = {}


def load_schema(name):
    if name in _cache:
        return _cache[name]
    raw = open(os.path.join(SCHEMA_DIR, name), encoding='utf-8', errors='replace').read()
    raw = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), raw, flags=re.S)
    types = {}
    for m in re.finditer(r'<ElementType\s+name="([^"]+)"([^>]*?)(/>|>(.*?)</ElementType>)', raw, re.S):
        nm, attrs, body = m.group(1), m.group(2), m.group(4) or ''
        order = 'seq'
        om = re.search(r'order="(\w+)"', attrs)
        if om:
            order = om.group(1)
        # group order="seq"/"one"/"many" inside: flatten, remember group membership
        kids = re.findall(r'<element\s+type="([^"]+)"', body)
        groups = re.findall(r'<group\s+order="(\w+)"', body)
        types[nm] = (order, kids, groups)
    _cache[name] = types
    return types


def strip(tag):
    return tag.split('}', 1)[-1]


def check(path):
    raw = open(path, encoding='utf-8').read()
    m = re.search(r'x-schema:[^"]*/([^"/]+\.xml)', raw)
    if not m:
        return []
    types = load_schema(m.group(1))
    root = ET.fromstring(raw.encode('utf-8'))
    probs = []

    def walk(el, ctx):
        nm = strip(el.tag)
        kids = list(el)
        if nm in types and kids:
            order, allowed, groups = types[nm]
            if order == 'seq' and not groups:
                pos = -1
                for k in kids:
                    kn = strip(k.tag)
                    if kn not in allowed:
                        probs.append('%s: <%s> not declared in <%s>' % (ctx, kn, nm))
                        continue
                    # allow repeated elements: find index >= pos
                    idxs = [i for i, a in enumerate(allowed) if a == kn]
                    nxt = [i for i in idxs if i >= pos]
                    if not nxt:
                        probs.append('%s: <%s> out of order in <%s> (after <%s>)' % (ctx, kn, nm, allowed[pos]))
                    else:
                        pos = nxt[0]
            else:
                for k in kids:
                    kn = strip(k.tag)
                    if kn not in allowed:
                        probs.append('%s: <%s> not declared in <%s> (order %s, groups %s)' % (ctx, kn, nm, order, groups))
        elif nm not in types and kids:
            probs.append('%s: element <%s> has no ElementType' % (ctx, nm))
        t = el.find('{*}Type')
        if t is None:
            t = el.find('Type')
        sub = ctx
        if t is not None and t.text:
            sub = t.text.strip()
        for k in kids:
            walk(k, sub)

    walk(root, os.path.basename(path))
    return probs


def main():
    base = sys.argv[1]
    n = 0
    for dp, dn, fn in os.walk(os.path.join(base, 'Modules')):
        for f in sorted(fn):
            if f.endswith('.xml'):
                p = os.path.join(dp, f)
                pr = check(p)
                print('== %s: %d problems' % (f, len(pr)))
                for x in pr:
                    print('  ' + x)
                n += len(pr)
    print('schema_order: %d problems' % n)


if __name__ == '__main__':
    main()
