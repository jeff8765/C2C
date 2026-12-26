"""Cities and the land around them from a save copy, with the culture distance the engine's formula gives.  Read only.

    python -I dump2.py <save> [owner to show in detail, default 0]
"""
import json
import os
import re
import struct
import sys

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402
import save_rows  # noqa: E402

ASSETS = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
path = sys.argv[1]
SHOW = int(sys.argv[2]) if len(sys.argv) > 2 else 0
data = open(path, 'rb').read()
head = data[:c2csave._body_start(data)]


def class_map(ct_want):
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return []
        ct, cnt = struct.unpack_from('<ii', head, at + 4)
        if ct == ct_want and 0 < cnt < 20000:
            out = []
            p = at + 12
            for _ in range(cnt):
                n = struct.unpack_from('<i', head, p)[0]
                out.append(head[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            return out
        pos = at + 4


FEAT = class_map(18)
TERR = class_map(21)
IMPR = class_map(5)
BONUS = class_map(2)


def xml_vals(fn, tag):
    raw = open(os.path.join(ASSETS, fn), encoding='latin-1').read()
    out = {}
    for b in raw.split('<%s>' % tag)[1:]:
        t = re.search(r'<Type>(\w+)</Type>', b).group(1)
        m = re.search(r'<iCultureDistance>(-?\d+)', b)
        out[t] = (int(m.group(1)) if m else 0, '<bIgnoreTerrainCulture>1' in b, '<bFreshWaterTerrain>1' in b or '<bAddsFreshWater>1' in b, '<bCountsAsPeak>1' in b)
    return out


TINFO = xml_vals(r'XML\Terrain\CIV4TerrainInfos.xml', 'TerrainInfo')
FINFO = xml_vals(r'XML\Terrain\CIV4FeatureInfos.xml', 'FeatureInfo')

raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
u = struct.unpack_from


def val(t, off, n):
    if n == 1:
        return u('<b', raw, off)[0]
    if n == 2:
        return u('<h', raw, off)[0]
    if n == 4:
        return u('<i', raw, off)[0]
    if t == 32:
        return u('<i', raw, off + 4)[0]
    return None


plots = {}
for start, end in save_rows.objects(raw, 'CvPlot::write'):
    p = {'cult': {}, 'rateLast': [], 'infl': []}
    pend = None
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        k = name.split('::')[-1]
        if k in ('m_iX', 'm_iY', 'm_ePlotType', 'm_eOwner', 'm_bNOfRiver', 'm_bWOfRiver', 'm_iRiverCrossingCount',
                 'm_eTerrainType', 'm_eFeatureType', 'm_eBonusType', 'm_eImprovementType', 'm_eRouteType', 'm_iArea', 'm_bPotentialCityWork'):
            p[k] = val(t, off, n)
        elif k == 'm_aiCulture':
            cnt = u('<i', raw, off)[0]
            vals = u('<%di' % cnt, raw, off + 4)
            p['cult'] = dict((i, v) for i, v in enumerate(vals) if v)
        elif k == 'm_abRiverCrossing':
            cnt = u('<i', raw, off)[0]
            p['cross'] = list(raw[off + 4:off + 4 + cnt])
        elif k == 'CultureRatesLastTurnPlayer':
            pend = val(t, off, n)
        elif k == 'CultureRatesLastTurnRate':
            p['rateLast'].append((pend, val(t, off, n)))
        elif k == 'InfluencedByCityByPlayerLastTurn':
            p['infl'].append(val(t, off, n))
    plots[(p['m_iX'], p['m_iY'])] = p
W = max(x for x, y in plots) + 1
H = max(y for x, y in plots) + 1

cities = []
for start, end in save_rows.objects(raw, 'CvCity::write'):
    c = {}
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        k = name.split('::')[-1]
        if k in ('m_iX', 'm_iY', 'm_eOwner', 'm_eCultureLevel', 'm_iPopulation', 'm_iID'):
            c[k] = val(t, off, n)
        elif k == 'm_szName':
            cnt = u('<i', raw, off)[0]
            c['name'] = raw[off + 4:off + 4 + 2 * cnt].decode('utf-16-le')
        elif k == 'm_aiCulture':
            cnt = u('<i', raw, off)[0]
            vals = u('<%di' % cnt, raw, off + 4)
            c['culture'] = dict((i, v // 100) for i, v in enumerate(vals) if v)
    cities.append(c)


def P(x, y):
    return plots.get((x % W, y)) if 0 <= y < H else None


def tname(p):
    return TERR[p['m_eTerrainType']] if 0 <= p['m_eTerrainType'] < len(TERR) else 'TERRAIN_?'


def fname(p):
    f = p['m_eFeatureType']
    return FEAT[f] if 0 <= f < len(FEAT) else None


def is_water(p):
    return p['m_ePlotType'] == 3


def is_river(p):
    return p.get('m_iRiverCrossingCount', 0) > 0


def fresh(p):
    if TINFO.get(tname(p), (0, 0, 0, 0))[2]:
        return True
    if is_water(p):
        return False
    if is_river(p):
        return True
    f = fname(p)
    if f and FINFO.get(f, (0, 0, 0, 0))[2]:
        return True
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            q = P(p['m_iX'] + dx, p['m_iY'] + dy)
            if q and is_water(q) and TINFO.get(tname(q), (0, 0, 0, 0))[2]:
                return True
    return False


DIRS = {(0, 1): 0, (1, 0): 2, (0, -1): 4, (-1, 0): 6}


def crossing(p, d):
    c = p.get('cross')
    return 1 if c and d < len(c) and c[d] else 0


def terrain_distance(p):
    """The engine's terrainDistance for a team with none of the helping technologies (early game)."""
    td = 0
    f = fname(p)
    notes = []
    if p['m_ePlotType'] == 0 or (f and FINFO.get(f, (0, 0, 0, 0))[3]):
        td += TINFO['TERRAIN_PEAK'][0] + 3
        notes.append('peak %d' % (TINFO['TERRAIN_PEAK'][0] + 3))
    else:
        td += TINFO.get(tname(p), (0,))[0]
        notes.append('%s %d' % (tname(p)[8:].lower(), TINFO.get(tname(p), (0,))[0]))
        if is_water(p):
            td += 2
            notes.append('no sea trade 2')
        else:
            if not fresh(p):
                td += 1
                notes.append('no fresh water 1')
            if p['m_ePlotType'] == 1:
                td += TINFO['TERRAIN_HILL'][0] + 2
                notes.append('hills %d' % (TINFO['TERRAIN_HILL'][0] + 2))
    if f:
        fi = FINFO.get(f, (0, 0, 0, 0))
        if fi[1]:
            td = 0
            notes = ['%s ignores terrain' % f[8:].lower()]
        elif p['m_eImprovementType'] < 0:
            td += 1
            notes.append('unimproved %s 1' % f[8:].lower())
        else:
            notes.append('improved %s (+1 if outside city range)' % f[8:].lower())
        td += fi[0]
        notes.append('%s %d' % (f[8:].lower(), fi[0]))
    bonus = p['m_eBonusType'] >= 0
    if not is_water(p) and not bonus:
        before = td
        td = max(0, 1 + 2 * (td - 1))        # route tier 0 (assumed: no route counted)
        notes.append('no route: %d -> %d' % (before, td))
    if bonus:
        td //= 2
        notes.append('resource: halved')
    return td, notes


def distances(cx, cy, level, mcb=False):
    dist = {(cx, cy): 0}
    ring = set((cx + dx, cy + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)) - {(cx, cy)} if mcb else set()
    for k in ring:
        dist[k] = 1
    rng = [(cx + dx, cy + dy) for dx in range(-level, level + 1) for dy in range(-level, level + 1)]
    changed = True
    loops = 0
    while changed and loops < 100:
        changed = False
        loops += 1
        for (x, y) in rng:
            if (x, y) == (cx, cy) or (x, y) in ring:
                continue
            p = P(x, y)
            if p is None:
                continue
            best = None
            td = terrain_distance(p)[0]
            for (dx, dy), d in DIRS.items():
                nd = dist.get((x + dx, y + dy))
                if nd is None or (nd == 0 and (x + dx, y + dy) != (cx, cy)):
                    continue
                mod = td
                if nd == 0:
                    mod += crossing(p, d) * 2
                    mod //= 3
                else:
                    mod += crossing(p, d) * 3 * 2
                v = nd + 1 + max(0, mod)
                if best is None or v < best:
                    best = v
            if best is not None and dist.get((x, y)) != best:
                dist[(x, y)] = best
                changed = True
    return dist


owners = {}
for c in cities:
    owners.setdefault(c['m_eOwner'], []).append(c)
print('map %d x %d; cities %d; plots with any culture %d; plots owned %d' % (
    W, H, len(cities), sum(1 for p in plots.values() if p['cult']), sum(1 for p in plots.values() if p['m_eOwner'] >= 0)))
print('%-5s %-28s %-9s %4s %6s %9s %7s %7s %s' % ('owner', 'city', 'at', 'pop', 'level', 'culture', 'tiles', 'reach', 'cardinal neighbours: distance'))
for o in sorted(owners):
    for c in owners[o]:
        x, y, lvl = c['m_iX'], c['m_iY'], c['m_eCultureLevel']
        dist = distances(x, y, max(lvl, 1) + 6)
        owned = sum(1 for (px, py), p in plots.items() if p['m_eOwner'] == o and max(abs(px - x), abs(py - y)) <= 3 and (px, py) != (x, y)
                    and not any(max(abs(px - c2['m_iX']), abs(py - c2['m_iY'])) < max(abs(px - x), abs(py - y)) for c2 in owners[o]))
        reach = sum(1 for k, v in dist.items() if 0 < v <= lvl)
        card = ' '.join('%s' % dist.get((x + dx, y + dy), '-') for (dx, dy) in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        print('%-5d %-28s %3d,%-5d %4d %6d %9d %7d %7d N E S W = %s' % (o, c.get('name', '?')[:28], x, y, c['m_iPopulation'], lvl, c.get('culture', {}).get(o, 0), owned, reach, card))
        c['dist'] = dist

print()
for c in owners.get(SHOW, []):
    x, y, lvl = c['m_iX'], c['m_iY'], c['m_eCultureLevel']
    print('=== %s at %d,%d  level %d  culture %s' % (c.get('name'), x, y, lvl, c.get('culture')))
    for dy in (2, 1, 0, -1, -2):
        for dx in (-2, -1, 0, 1, 2):
            p = P(x + dx, y + dy)
            if p is None or (dx, dy) == (0, 0):
                continue
            td, notes = terrain_distance(p)
            cr = ''.join('NESW'[i] for i, d in enumerate((0, 2, 4, 6)) if crossing(p, d))
            print('  %+d,%+d dist %-3s owner %-3s cult %-14s rateLast %-10s infl %-5s river-cross %-4s bonus %-3s impr %-3s | td %2d: %s' % (
                dx, dy, c['dist'].get((x + dx, y + dy), '-'), p['m_eOwner'], p['cult'] or '', p['rateLast'] or '', p['infl'] or '', cr or '-',
                'yes' if p['m_eBonusType'] >= 0 else '-', 'yes' if p['m_eImprovementType'] >= 0 else '-', td, '; '.join(notes)))
    print()

print('with "Minimum City Border" on (same culture levels):')
for c in owners.get(SHOW, []):
    x, y, lvl = c['m_iX'], c['m_iY'], c['m_eCultureLevel']
    d2 = distances(x, y, max(lvl, 1) + 6, True)
    now = sum(1 for k, v in c['dist'].items() if 0 < v <= lvl)
    new = sum(1 for k, v in d2.items() if 0 < v <= max(lvl, 1))
    land = sum(1 for k, v in d2.items() if 0 < v <= max(lvl, 1) and not is_water(P(*k)))
    print('  %-30s level %d: tiles now %2d -> %2d (%d land)' % (c['name'][18:], lvl, now, new, land))
