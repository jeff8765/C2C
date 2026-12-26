# -*- coding: utf-8 -*-
"""Which of the proposed great-person names (gp_names_OG.tsv) already exist anywhere in the mod's or the pack's text?"""
import io, os, re, glob, csv

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
names = {}
files = glob.glob(os.path.join(MOD, 'Assets', 'XML', 'GameText', '**', '*.xml'), recursive=True)
files += glob.glob(os.path.join(HZ, 'staging', '*', 'XML', 'GameText', '**', '*.xml'), recursive=True)
for p in files:
    try:
        s = io.open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    for k, v in re.findall(r'<Tag>(.*?)</Tag>\s*<English>(.*?)</English>', s, flags=re.S):
        if len(v) < 60:
            names.setdefault(re.sub(r'[^a-z]', '', v.lower()), []).append(k)


def norm(n):
    return re.sub(r'[^a-z]', '', n.lower())


rows = list(csv.DictReader(io.open(os.path.join(HERE, 'gp_names_OG.tsv'), encoding='utf-8'), delimiter='\t'))
for r in rows:
    n = r['name']
    hits = names.get(norm(n), [])
    # also the surname alone, to catch "Korolev" / "S. P. Korolev" style entries
    sur = norm(n.split()[-1])
    near = [k for nm, ks in names.items() if nm.endswith(sur) and nm != norm(n) for k in ks if 'GREAT_PERSON' in k or k.startswith('TXT_KEY_UNIT_')][:3]
    print('%-26s %s %s' % (n, 'EXISTS ' + ','.join(hits[:3]) if hits else 'free', ('~ ' + ', '.join(near)) if near else ''))
print(len(rows), 'names')
