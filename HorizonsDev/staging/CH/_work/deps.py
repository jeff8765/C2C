# -*- coding: ascii -*-
"""Read-only helper of batch CH: who names a Type? (re-home checks by hand, since tools\\rehome_check.py does not
know the round-8 technologies yet).

    python deps.py TYPE [TYPE ...]

For each Type: every live (Assets\\XML, Assets\\Modules) and staged (HZ\\staging\\*) XML entry that names it, with the
tag it sits in and that entry's PrereqTech / TechTypes and their frozen cost columns (content\\r7\\cost_columns.tsv),
and every Assets\\Python file that names it.
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
from look import blank_comments  # noqa: E402

COL = {}
for ln in io.open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 1:
        COL[p[0]] = p[1]
for ln in io.open(os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv'), encoding='utf-8').read().splitlines()[1:]:
    p = ln.split('\t')
    if len(p) > 7:
        COL.setdefault(p[1], p[7])

ENTRY = re.compile(r'<(\w+Info)>(.*?)</\1>', re.S)


def xml_files():
    for base in (os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules'), os.path.join(HZ, 'staging')):
        for dp, dn, fn in os.walk(base):
            if '_work' in dp or 'GameText' in dp:
                continue
            for f in fn:
                if f.lower().endswith('.xml'):
                    yield os.path.join(dp, f)


def main(types):
    hits = dict((t, []) for t in types)
    rx = re.compile(r'\b(%s)\b' % '|'.join(re.escape(t) for t in types))
    for p in xml_files():
        try:
            s = io.open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if not rx.search(s):
            continue
        s = blank_comments(s)
        for m in ENTRY.finditer(s):
            body = m.group(2)
            if not rx.search(body):
                continue
            tm = re.search(r'<Type>([^<]+)</Type>', body)
            et = tm.group(1) if tm else '?'
            pt = re.findall(r'<PrereqTech>([^<]+)</PrereqTech>', body)
            for h in rx.finditer(body):
                if h.group(1) == et:
                    continue
                # the tag the hit sits in: last opening tag before the hit that is not closed
                before = body[:h.start()]
                opens = re.findall(r'<(/?)(\w+)>', before)
                stack = []
                for close, tag in opens:
                    if close:
                        while stack and stack[-1] != tag:
                            stack.pop()
                        if stack:
                            stack.pop()
                    else:
                        stack.append(tag)
                path = '/'.join(stack[-3:])
                hits[h.group(1)].append('%-50s %-14s %-60s techs %s  (%s)' % (
                    et, m.group(1), path, ' '.join('%s[%s]' % (t, COL.get(t, '?')) for t in pt),
                    os.path.relpath(p, MOD)))
    pyroot = os.path.join(MOD, 'Assets', 'Python')
    for dp, dn, fn in os.walk(pyroot):
        for f in fn:
            if f.endswith('.py'):
                s = io.open(os.path.join(dp, f), encoding='utf-8', errors='replace').read()
                for h in set(rx.findall(s)):
                    hits[h].append('PYTHON %s' % os.path.relpath(os.path.join(dp, f), MOD))
    for t in types:
        print('##### %s' % t)
        for h in sorted(set(hits[t])):
            print('  ' + h)


if __name__ == '__main__':
    main(sys.argv[1:])
