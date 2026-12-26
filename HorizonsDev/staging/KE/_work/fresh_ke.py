# -*- coding: utf-8 -*-
"""fresh_ke.py - is a story subject already told somewhere?  Searches every XML text of the live game (Assets) and of
every staged batch (HorizonsDev/staging, KE itself excluded) for the batch's subject words; prints, per term, the files
and the text tag around each hit.  Read-only.  Usage: python fresh_ke.py [term-regex ...]"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
KE = os.path.dirname(HERE)
STAGING = os.path.dirname(KE)
HZ = os.path.dirname(STAGING)
MOD = os.path.dirname(HZ)
TERMS = sys.argv[1:] or [
    r'Kafara', r'Hammurabi', r'nilometer', r'Palermo Stone', r'Eupalinos', r'Athos', r'Xerxes.{0,40}canal',
    r'Zheng ?Guo', r'Fucine|Fucino', r'Marib', r'Fossa Carolina|Charlemagne.{0,60}(canal|ditch)', r'subak',
    r'Stecknitz', r'Elizabeth.{0,10}flood|Grote Waard|Biesbosch', r'mitre gate|miter gate|San Marco lock',
    r'Pan Jixun', r'Fen Tigers|fenmen|Vermuyden', r'Riquet|Saint-Ferr|St\.? Ferr', r'Bridgewater|Brindley|Barton',
    r'Haarlemmermeer|Cruquius', r'Holme', r'Back Bay', r'Johnstown|South Fork', r'Chicago (River|Sanitary)',
    r'Colorado River Compact|Santa Fe Compact', r'1927.{0,40}Mississippi|Mississippi.{0,40}1927',
    r'St\.? Francis Dam|Mulholland', r'1953|Delta Works|Twee Gebroeders', r'Kariba|Operation Noah',
    r'Vajont|Vaiont|Longarone', r'Aral Sea|Kokaral', r'Room for the River', r'Canal du Midi']
pats = [(t, re.compile(t, re.I)) for t in TERMS]


def files():
    for root in (os.path.join(MOD, 'Assets'), STAGING):
        for d, dirs, fs in os.walk(root):
            if os.path.abspath(d).startswith(os.path.abspath(KE)):
                continue
            for f in fs:
                if f.lower().endswith('.xml') and ('text' in f.lower() or 'gametext' in d.lower().replace('\\', '/')):
                    yield os.path.join(d, f)


hits = {t: [] for t in TERMS}
for p in files():
    try:
        s = open(p, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    s = re.sub(r'(?s)<!--.*?-->', lambda m: ' ' * len(m.group(0)), s)
    for t, rx in pats:
        for m in rx.finditer(s):
            tag = re.findall(r'<Tag>([^<]+)</Tag>', s[:m.start()])
            hits[t].append((os.path.relpath(p, MOD), tag[-1] if tag else '?', s[max(0, m.start() - 70):m.end() + 70].replace('\n', ' ')))
for t in TERMS:
    h = hits[t]
    print('== %s: %d hit(s)' % (t, len(h)))
    seen = set()
    for f, tag, ctx in h:
        if (f, tag) in seen:
            continue
        seen.add((f, tag))
        print('   %s | %s | %s' % (f[-70:], tag, ctx.encode('ascii', 'replace').decode()))
        if len(seen) >= 6:
            break
