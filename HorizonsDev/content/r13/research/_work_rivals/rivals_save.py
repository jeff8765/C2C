"""Rivals research: per player cities, units, economy, civics, key techs from a save COPY.  Read only.
    python -I rivals_save.py <save> <out.json>
"""
import collections
import json
import struct
import sys

sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\savetools")
import c2csave  # noqa: E402
import save_rows  # noqa: E402

path = sys.argv[1]
data = open(path, 'rb').read()
head = data[:c2csave._body_start(data)]


def class_maps():
    out = {}
    pos = 0
    while True:
        at = head.find(b'\xfd\xff\xff\xff', pos)
        if at < 0:
            return out
        ct, cnt = struct.unpack_from('<ii', head, at + 4)
        if 0 <= ct < 200 and 0 < cnt < 20000 and ct not in out:
            lst = []
            p = at + 12
            ok = True
            for _ in range(cnt):
                n = struct.unpack_from('<i', head, p)[0]
                if not 0 < n < 200:
                    ok = False
                    break
                lst.append(head[p + 4:p + 4 + n].decode('latin-1'))
                p += 4 + n
            if ok:
                out[ct] = lst
        pos = at + 4


CM = class_maps()
raw = c2csave.raw_body(path)
names = save_rows.all_names(path, raw)
u = struct.unpack_from


def cm_by_prefix(pfx):
    for ct, v in CM.items():
        if v and v[0].startswith(pfx):
            return ct, v
    return None, []


def val(t, off, n):
    if t == 32:
        ct, i = u('<ii', raw, off)
        return ('cls', ct, i)
    if t in (33, 34, 36):
        ct, cnt = u('<ii', raw, off)
        if t == 33:
            return ('arr', ct, list(u('<%di' % cnt, raw, off + 8)))
        if t == 34:
            return ('arr', ct, list(raw[off + 8:off + 8 + cnt]))
        return ('arr36', ct, cnt)
    if t in (26, 29):
        cnt = u('<i', raw, off)[0]
        return raw[off + 4:off + 4 + 2 * max(cnt, 0)].decode('utf-16-le', 'replace')
    if t in (27, 28):
        cnt = u('<i', raw, off)[0]
        return raw[off + 4:off + 4 + max(cnt, 0)].decode('latin-1')
    if n == 1:
        return u('<b', raw, off)[0]
    if n == 2:
        return u('<h', raw, off)[0]
    if n == 4:
        return u('<i', raw, off)[0]
    if n == 8 and t in (14, 15, 18, 19, 20, 21):
        return u('<q', raw, off)[0]
    if t in (12, 13, 16, 17):
        cnt = u('<i', raw, off)[0]
        return list(u('<%di' % cnt, raw, off + 4))
    if t in (2, 3, 5):
        cnt = u('<i', raw, off)[0]
        return list(raw[off + 4:off + 4 + cnt])
    return '<t%d n%d>' % (t, n)


def cname(v):
    if isinstance(v, tuple) and v[0] == 'cls':
        lst = CM.get(v[1], [])
        return lst[v[2]] if 0 <= v[2] < len(lst) else v[2]
    return v


_, UNITS = cm_by_prefix('UNIT_')
_, BLDS = cm_by_prefix('BUILDING_')
_, TECHS = cm_by_prefix('TECH_')
_, CIVICS = cm_by_prefix('CIVIC_')
out = {'players': {}, 'cities': [], 'units': [], 'teams': {}}

# ---- players
PWANT = None
pnames = collections.Counter()
for start, end in save_rows.objects(raw, 'CvPlayer::write'):
    p = {}
    civics = []
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        pnames[nm] += 1
        k = nm.split('::')[-1]
        if nm.startswith('CvPlayer::') or nm.startswith('CvPlayerAI::'):
            if k == 'm_paeCivics[]':
                civics.append(cname(val(t, off, n)))
                continue
            if t in (10, 11, 4, 6, 7, 8, 9, 14, 15, 18, 19) and k not in p:
                v = val(t, off, n)
                if isinstance(v, int):
                    p[k] = v
            if k in ('m_aiCommercePercent', 'm_aiCommerceRate', 'm_aiStrategyHash') and k not in p:
                p[k] = val(t, off, n)
            if k == 'm_pabResearchingTech' and k not in p:
                v = val(t, off, n)
                if isinstance(v, tuple):
                    p['researching'] = [TECHS[i] for i, x in enumerate(v[2]) if x and i < len(TECHS)]
    p['civics'] = civics
    out['players'][p.get('m_eID', len(out['players']))] = p
out['player_element_names'] = sorted(pnames)

# ---- teams: techs
for start, end in save_rows.objects(raw, 'CvTeam::write'):
    tm = {}
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        k = nm.split('::')[-1]
        if k == 'm_eID' and 'id' not in tm:
            tm['id'] = val(t, off, n)
        if k == 'm_pabHasTech' and 'techs' not in tm:
            v = val(t, off, n)
            if isinstance(v, tuple):
                tm['techs'] = [CM[v[1]][i] for i, x in enumerate(v[2]) if x and i < len(CM[v[1]])]
    out['teams'][tm.get('id')] = tm

# ---- cities
for start, end in save_rows.objects(raw, 'CvCity::write'):
    c = {'orders': []}
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        k = nm.split('::')[-1]
        if k in ('m_iX', 'm_iY', 'm_iGameTurnFounded', 'm_iPopulation', 'm_iHighestPopulation', 'm_iNumBuildings',
                 'm_eOwner', 'm_eOriginalOwner', 'm_iFood', 'm_iProduction', 'm_iID', 'm_iGameTurnAcquired',
                 'm_iCultureLevel', 'm_iHappinessPercentPerPopulation') and k not in c:
            v = val(t, off, n)
            c[k] = v[2] if isinstance(v, tuple) else v
        elif k == 'm_szName' and 'name' not in c:
            c['name'] = val(t, off, n)
        elif k == 'OrderData':
            b = raw[off + 4:off + 4 + 20] if t == 3 else raw[off:off + 20]
            # t3 = array with count prefix
            cnt = u('<i', raw, off)[0]
            b = raw[off + 4:off + 4 + cnt]
            if len(b) >= 12:
                ot, d1, d2 = u('<iii', b, 0)
                typ = d1 & 0xffff
                if ot == 0:
                    c['orders'].append('TRAIN ' + (UNITS[typ] if typ < len(UNITS) else str(typ)) + ' ai%d' % (d2 & 0xffff))
                elif ot == 1:
                    c['orders'].append('BUILD ' + (BLDS[d1] if 0 <= d1 < len(BLDS) else str(d1)))
                else:
                    c['orders'].append('ORDER%d %d %d' % (ot, d1, d2))
    out['cities'].append(c)

# ---- units
for start, end in save_rows.objects(raw, 'CvUnit::write'):
    un = {}
    for nm, t, off, n in save_rows.elements(raw, start, end, names):
        k = nm.split('::')[-1]
        if k in ('m_iX', 'm_iY', 'm_eOwner', 'm_iGameTurnCreated', 'm_eUnitType', 'm_eUnitAIType', 'm_iLevel') and k not in un:
            v = val(t, off, n)
            un[k] = cname(v)
    out['units'].append(un)
json.dump(out, open(sys.argv[2], 'w'), indent=0, default=str)
print('players', len(out['players']), 'cities', len(out['cities']), 'units', len(out['units']))
