# -*- coding: utf-8 -*-
"""BR stage 1 name check (read-only): each candidate display name against
  - content/r8/names_existing_r8.tsv (Types and names of the game before round 8)
  - every English <Text>/<English> of the live game text files (Assets/XML/Text + module GameText) = round 8 included
  - every GameText file under HZ/staging (other batches, round 9 included)
Prints EXACT (normalised equal) and CONTAINS (candidate inside a name, or a name inside the candidate if >= 2 words)."""
import os, re, sys, glob, io

MOD = r"C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
HZ = MOD + '/HorizonsDev'
CANDS = [l.strip() for l in io.open(sys.argv[1], encoding='utf-8') if l.strip() and not l.startswith('#')]


def norm(s):
    s = re.sub(r'\[[^\]]*\]', ' ', s)
    s = re.sub(r'[^a-z0-9 ]', ' ', s.lower())
    s = re.sub(r'^the ', '', ' '.join(s.split()))
    return s


names = {}  # norm -> set(sources)
for line in io.open(HZ + '/content/r8/names_existing_r8.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) > 2 and p[2]:
        names.setdefault(norm(p[2]), set()).add('r8tsv:' + p[1])

rx_tag = re.compile(r'<Tag>(.*?)</Tag>.*?<English>(?:\s*<Text>)?(.*?)(?:</Text>|</English>)', re.S)
files = []
for d in (MOD + '/Assets/XML/GameText', HZ + '/staging'):
    for root, dn, fn in os.walk(d):
        for f in fn:
            if f.lower().endswith('.xml') and 'gametext' in (root + f).lower():
                files.append(os.path.join(root, f))
for p in files:
    try:
        s = io.open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    s = re.sub(r'<!--.*?-->', ' ', s, flags=re.S)
    src = 'staging' if '/staging' in p.replace('\\', '/') else 'live'
    for m in rx_tag.finditer(s):
        tag, txt = m.group(1).strip(), m.group(2)
        if tag.endswith('_PEDIA') or tag.endswith('_STRATEGY') or tag.endswith('_HELP') or len(txt) > 80:
            continue
        names.setdefault(norm(txt), set()).add('%s:%s' % (src, tag))

for c in CANDS:
    n = norm(c)
    ex = names.get(n, set())
    cont = []
    for k, v in names.items():
        if k == n or not k:
            continue
        if (' %s ' % n) in (' %s ' % k) or ((' %s ' % k) in (' %s ' % n) and len(k.split()) >= 2):
            cont.append((k, sorted(v)[:2]))
    print('%-34s EXACT %s' % (c, sorted(ex)[:4] if ex else '-'))
    for k, v in cont[:6]:
        print('      ~ %s  %s' % (k, v))
