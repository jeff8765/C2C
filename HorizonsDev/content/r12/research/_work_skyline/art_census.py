# Read-only census: building art defines (core + loaded modules) joined with BuildingInfos.
# Writes art_census_out.txt (summary) and art_census.tsv (one row per building Type).
# usage: python -I art_census.py
import os, re, sys, glob, collections
from xml.etree import ElementTree as ET
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(MOD, 'HorizonsDev', 'art'))
import fpk
LOADED = ['Alt_Timelines', 'Cultures', 'Pepper2000', 'FutureBuildings', 'Horizons', 'Thunderbrd', 'NotSoGood', 'Bad_Karma']

def strip_ns(txt):
    txt = re.sub(r'\sxmlns(:\w+)?="[^"]*"', '', txt)
    txt = re.sub(r'\sxsi:\w+="[^"]*"', '', txt)
    return txt

def parse(p):
    t = open(p, encoding='utf-8', errors='replace').read()
    try:
        return ET.fromstring(strip_ns(t).encode('utf-8'))
    except ET.ParseError as e:
        print('PARSE FAIL', p, e); return None

def files(pattern_core, pattern_mod):
    out = sorted(glob.glob(os.path.join(MOD, 'Assets', 'XML', pattern_core)))
    for m in LOADED:
        out += sorted(glob.glob(os.path.join(MOD, 'Assets', 'Modules', m, '**', pattern_mod), recursive=True))
    return out

# --- art defines, later entry replaces (module after core)
art = {}
artsrc = {}
for p in files(os.path.join('Art', '*CIV4ArtDefines_Building.xml'), '*CIV4ArtDefines_Building.xml'):
    r = parse(p)
    if r is None: continue
    for e in r.iter('BuildingArtInfo'):
        t = e.findtext('Type')
        art[t] = dict(lsys=(e.findtext('LSystem') or '').strip(), nif=(e.findtext('NIF') or '').strip(),
                      scale=(e.findtext('fScale') or '').strip(), kfm=(e.findtext('KFM') or '').strip(),
                      anim=(e.findtext('bAnimated') or '').strip())
        artsrc[t] = os.path.relpath(p, MOD)
# --- buildings
bld = {}
for p in files(os.path.join('Buildings', '*BuildingInfos.xml'), '*BuildingInfos.xml'):
    r = parse(p)
    if r is None: continue
    for e in r.iter('BuildingInfo'):
        t = e.findtext('Type')
        d = bld.setdefault(t, {})
        for k in ('ArtDefineTag', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'fVisibilityPriority', 'PrereqTech', 'MovieDefineTag', 'iCost'):
            v = e.findtext(k)
            if v is not None: d[k] = v.strip()
        d.setdefault('src', os.path.relpath(p, MOD))
# --- fpk index
idx = {}
for a in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK'):
    ap = os.path.join(MOD, 'Assets', a)
    if os.path.isfile(ap):
        for name, (size, off) in fpk.read_index(ap).items():
            idx[name.lower().replace('\\', '/')] = size

BASE = os.path.dirname(os.path.dirname(os.path.dirname(MOD)))   # ...\Sid Meier's Civilization IV Beyond the Sword
GAMEDIRS = [('bts', os.path.join(BASE, 'Beyond the Sword', 'Assets')), ('warlords', os.path.join(BASE, 'Warlords', 'Assets')), ('vanilla', os.path.join(BASE, 'Assets'))]
vidx = {}
for a in (os.path.join(BASE, 'Assets', 'Art0.FPK'),):
    if os.path.isfile(a):
        for name, (size, off) in fpk.read_index(a).items():
            vidx[name.lower().replace('\\', '/')] = size
def nif_where(n):
    if not n: return ('none', 0)
    k = n.lower().replace('\\', '/')
    lp = os.path.join(MOD, 'Assets', n.replace('/', os.sep))
    if os.path.isfile(lp): return ('loose', os.path.getsize(lp))
    if k in idx: return ('fpk', idx[k])
    for tag, d in GAMEDIRS:
        lp = os.path.join(d, n.replace('/', os.sep))
        if os.path.isfile(lp): return (tag, os.path.getsize(lp))
    if k in vidx: return ('vanillafpk', vidx[k])
    return ('MISSING', 0)

def show(a):
    if a is None: return False
    try: sc = float(a['scale'] or 0)
    except ValueError: sc = 0
    return not (sc == 0.0 or a['nif'].lower() == 'art/empty.nif')

rows = []
for t, d in bld.items():
    tag = d.get('ArtDefineTag', '')
    a = art.get(tag)
    ww = d.get('iMaxGlobalInstances', '') == '1'
    nw = d.get('iMaxPlayerInstances', '') == '1'
    w, sz = nif_where(a['nif']) if a else ('noart', 0)
    vis = bool(tag) and show(a)
    rows.append((t, 'WW' if ww else ('NW' if nw else 'B'), 'HZ' if '_HZ_' in t or 'Horizons' in d['src'] else 'C2C',
                 tag, a['lsys'] if a else '', a['nif'] if a else '', a['scale'] if a else '', w, sz, int(vis),
                 d.get('fVisibilityPriority', ''), d.get('PrereqTech', ''), d['src'], artsrc.get(tag, '')))
rows.sort()
with open(os.path.join(HERE, 'art_census.tsv'), 'w', encoding='utf-8') as f:
    f.write('type\tkind\torigin\tartdef\tlsystem\tnif\tscale\tnif_where\tnif_bytes\tshown\tvispri\tprereq\tsrc\tartsrc\n')
    for r in rows: f.write('\t'.join(str(x) for x in r) + '\n')
out = open(os.path.join(HERE, 'art_census_out.txt'), 'w', encoding='utf-8')
def P(*a): print(*a, file=out)
P('art defines:', len(art), ' buildings:', len(bld))
c = collections.Counter((r[1], r[2], r[9]) for r in rows)
for k in sorted(c): P('  kind %s origin %s shown %d : %d' % (k[0], k[1], k[2], c[k]))
P()
P('LSystem values of SHOWN buildings by kind:')
c2 = collections.Counter((r[1], r[4]) for r in rows if r[9])
for k in sorted(c2): P('  %s %-28s %d' % (k[0], k[1], c2[k]))
P()
P('nif location of SHOWN buildings:', collections.Counter(r[7] for r in rows if r[9]))
P('missing nifs among shown:', [r[0] + ' ' + r[5] for r in rows if r[9] and r[7] == 'MISSING'][:40])
P()
P('non-shown art: nif values', collections.Counter((r[5] if r[5].lower() in ('', 'art/empty.nif') else 'other') + ' scale=' + (r[6] or '?') for r in rows if not r[9]).most_common(12))
P()
P('fVisibilityPriority distribution among shown buildings by kind:')
c3 = collections.Counter((r[1], r[10] or '(none)') for r in rows if r[9])
for k in sorted(c3): P('  %s %-10s %d' % (k[0], k[1], c3[k]))
P('fVisibilityPriority distribution among ALL buildings by kind:')
c4 = collections.Counter((r[1], r[10] or '(none)') for r in rows)
for k in sorted(c4): P('  %s %-10s %d' % (k[0], k[1], c4[k]))
P()
ws = sorted([r[8] for r in rows if r[9] and r[1] == 'WW' and r[8]])
if ws:
    P('shown WW nif bytes: n %d median %d min %d max %d sum %d' % (len(ws), ws[len(ws)//2], ws[0], ws[-1], sum(ws)))
out.close()
print('ok', len(rows))
