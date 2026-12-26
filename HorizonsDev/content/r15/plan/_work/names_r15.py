# -*- coding: utf-8 -*-
"""names_r15.py - read only name check for the round-15 plan.
Index = every <Tag>/<English> of every GameText file under <mod>\\Assets (the live game = rounds 1-14 installed)
whose tag names an item (TXT_KEY_TECH_ / BUILDING_ / PROJECT_ / UNIT_ / CIVIC_ / EVENT / IMPROVEMENT_ / BONUS_ / PROMOTION_ /
CORPORATION_ / CONCEPT_ ...), short texts only (names, not pedia), plus every <Type> of the live XML.
  python names_r15.py build            -> names_live_r15.tsv, types_live_r15.txt (in this folder)
  python names_r15.py grep  <regex>    -> names / Types matching (case-insensitive)
  python names_r15.py check <file.tsv> -> exact clashes of column `name` and column `type` of a plan table
"""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
ASSETS = os.path.join(MOD, 'Assets')
NAMES = os.path.join(HERE, 'names_live_r15.tsv')
TYPES = os.path.join(HERE, 'types_live_r15.txt')


def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def build():
    names = []
    types = set()
    nfiles = 0
    for root, dirs, files in os.walk(ASSETS):
        for fn in files:
            if not fn.lower().endswith('.xml'):
                continue
            p = os.path.join(root, fn)
            try:
                s = open(p, encoding='utf-8', errors='replace').read()
            except OSError:
                continue
            s = blank_comments(s)
            nfiles += 1
            if '<TEXT>' in s:
                for m in re.finditer(r'<TEXT>\s*<Tag>([^<]+)</Tag>(.*?)</TEXT>', s, re.S):
                    tag = m.group(1).strip()
                    e = re.search(r'<English>(.*?)</English>', m.group(2), re.S)
                    if not e:
                        continue
                    txt = re.sub(r'\s+', ' ', e.group(1)).strip()
                    if '<Text>' in txt:
                        t2 = re.search(r'<Text>(.*?)</Text>', txt)
                        txt = t2.group(1) if t2 else txt
                    if len(txt) > 70 or not txt:
                        continue
                    if re.search(r'_(PEDIA|STRATEGY|HELP|QUOTE|TEXT|DESC|BODY|NEWS)\b', tag):
                        continue
                    names.append((txt, tag, os.path.relpath(p, ASSETS)))
            else:
                for m in re.finditer(r'<Type>\s*([A-Z0-9_]+)\s*</Type>', s):
                    types.add(m.group(1))
    with open(NAMES, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['name', 'tag', 'file'])
        for r in sorted(set(names)):
            w.writerow(r)
    with open(TYPES, 'w', encoding='utf-8') as f:
        f.write('\n'.join(sorted(types)) + '\n')
    print('files read', nfiles, 'names', len(set(names)), 'types', len(types))


def load():
    names = list(csv.DictReader(open(NAMES, encoding='utf-8'), delimiter='\t'))
    types = open(TYPES, encoding='utf-8').read().split()
    return names, types


def norm(s):
    s = s.lower()
    s = re.sub(r"^(the|a|an) ", '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def grep(rx):
    names, types = load()
    r = re.compile(rx, re.I)
    for n in names:
        if r.search(n['name']):
            print('%-45s %s' % (n['name'][:45], n['tag']))
    for t in types:
        if r.search(t):
            print('TYPE', t)


def check(path):
    names, types = load()
    byname = {}
    for n in names:
        byname.setdefault(norm(n['name']), []).append(n['tag'])
    tset = set(types)
    bad = 0
    rows = list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'))
    seen_n, seen_t = {}, {}
    for r in rows:
        nm = (r.get('name') or '').strip()
        ty = (r.get('type') or '').strip()
        if ty and ty in tset:
            print('TYPE TAKEN', ty)
            bad += 1
        if ty:
            if ty in seen_t:
                print('TYPE TWICE IN PLAN', ty)
                bad += 1
            seen_t[ty] = 1
        if nm:
            k = norm(nm)
            if k in byname:
                print('NAME TAKEN %-40s %s' % (nm, ' '.join(byname[k][:4])))
                bad += 1
            if k in seen_n:
                print('NAME TWICE IN PLAN', nm)
                bad += 1
            seen_n[k] = 1
    print('%s: %d rows, %d clashes' % (os.path.basename(path), len(rows), bad))
    return bad


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'build':
        build()
    elif cmd == 'grep':
        grep(sys.argv[2])
    elif cmd == 'check':
        sys.exit(1 if check(sys.argv[2]) else 0)
    else:
        print(__doc__)
