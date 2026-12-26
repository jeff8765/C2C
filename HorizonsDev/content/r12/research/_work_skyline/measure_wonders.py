# Read-only: copy a few stock / C2C wonder models (and their textures) into models\ and measure them.
# usage: python -I measure_wonders.py > measure_wonders_out.txt
import os, sys, csv, glob
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HZ, 'art')); sys.path.insert(0, os.path.join(HZ, 'art3d'))
import fpk
BASE = os.path.dirname(os.path.dirname(os.path.dirname(MOD)))
ARCH = [os.path.join(MOD, 'Assets', a) for a in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')]
VAN = os.path.join(BASE, 'Assets', 'Art0.FPK')
idx = {}
for a in ARCH:
    for k, v in fpk.read_index(a).items(): idx[k] = (a, v)
vidx = {k: (VAN, v) for k, v in fpk.read_index(VAN).items()}
LOOSE = [os.path.join(MOD, 'Assets'), os.path.join(BASE, 'Beyond the Sword', 'Assets'), os.path.join(BASE, 'Warlords', 'Assets'), os.path.join(BASE, 'Assets')]

def fetch(rel, dest):
    k = rel.lower().replace('\\', '/')
    if k in idx:
        fpk.extract(idx[k][0], idx[k][1], dest); return 'modfpk'
    for d in LOOSE:
        p = os.path.join(d, rel.replace('/', os.sep))
        if os.path.isfile(p):
            open(dest, 'wb').write(open(p, 'rb').read()); return 'loose:' + os.path.basename(os.path.dirname(d)) if False else 'loose'
    if k in vidx:
        fpk.extract(vidx[k][0], vidx[k][1], dest); return 'vanfpk'
    return None

WANT = sys.argv[1:] or ['BUILDING_THE_GREAT_PYRAMID', 'BUILDING_THE_GREAT_LIGHTHOUSE', 'BUILDING_THE_ORACLE', 'BUILDING_STONEHENGE',
    'BUILDING_THE_COLOSSUS', 'BUILDING_THE_GREAT_SPHINX', 'BUILDING_THE_PARTHENON', 'BUILDING_TAJ_MAHAL', 'BUILDING_THE_HANGING_GARDENS',
    'BUILDING_EIFFEL_TOWER', 'BUILDING_STATUE_OF_LIBERTY', 'BUILDING_NOTRE_DAME', 'BUILDING_HAGIA_SOPHIA', 'BUILDING_TERRACOTTA_ARMY',
    'BUILDING_SPACE_ELEVATOR', 'BUILDING_ANGKOR_WAT', 'BUILDING_MAUSOLEUM_OF_MAUSSOLLOS', 'BUILDING_TEMPLE_OF_ARTEMIS', 'BUILDING_THE_KREMLIN',
    'BUILDING_PYRAMID_OF_THE_SUN']
rows = {r['type']: r for r in csv.DictReader(open(os.path.join(HERE, 'art_census.tsv'), encoding='utf-8'), delimiter='\t')}
import numpy as np, nifkit
os.makedirs(os.path.join(HERE, 'models'), exist_ok=True)
print('type | lsystem | fScale | tris | world x / y / z-range | textures (n, bytes) | nif bytes')
for t in WANT:
    r = rows.get(t)
    if not r or not r['nif']:
        print(t, 'no art'); continue
    d = os.path.join(HERE, 'models', t.replace('BUILDING_', '').lower()); os.makedirs(d, exist_ok=True)
    dest = os.path.join(d, os.path.basename(r['nif']))
    src = fetch(r['nif'], dest)
    if not src:
        print(t, 'not found'); continue
    try:
        m = nifkit.load(dest)
    except Exception as e:
        print('%s | %s | load failed %s %s' % (t, r['nif'], type(e).__name__, str(e)[:80])); continue
    sc = float(r['scale'] or 1)
    V = np.concatenate([s['v'] for s in m['shapes'] if not s['hidden']]) * sc
    tris = sum(len(s['f']) for s in m['shapes'])
    texn = set()
    for s in m['shapes']:
        for slot, tv in s['props'].get('textures', {}).items():
            if tv and tv[0]: texn.add(tv[0])
    tb = 0; got = 0
    folder = os.path.dirname(r['nif'])
    for tn in texn:
        base = os.path.basename(str(tn).replace('\\', '/'))
        td = os.path.join(d, base)
        if fetch(folder + '/' + base, td):
            tb += os.path.getsize(td); got += 1
    mn, mx = V.min(0), V.max(0)
    print('%s | %s | %s | %d | %.0f x %.0f, z %.0f..%.0f | %d/%d, %d | %d | %s | v%s skipped %s' % (
        t, r['lsystem'], r['scale'], tris, mx[0] - mn[0], mx[1] - mn[1], mn[2], mx[2], got, len(texn), tb,
        os.path.getsize(dest), src, m['version'], sorted(set(m['skipped']))[:4]))
