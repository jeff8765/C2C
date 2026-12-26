"""Read game facts and the techs of every team from a save copy (offline, read only).

    python -I read_save.py <save> <out.json>
"""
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


def val(t, off, n):
    if t == 32:
        return list(u('<ii', raw, off))
    if t in (33, 34, 36):
        ct, cnt = u('<ii', raw, off)
        if t == 33:
            return {'ct': ct, 'v': list(u('<%di' % cnt, raw, off + 8))}
        if t == 34:
            return {'ct': ct, 'v': list(raw[off + 8:off + 8 + cnt])}
        return {'ct': ct, 'n': cnt}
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
    if n == 8:
        return u('<q', raw, off)[0]
    if t in (12, 13, 16, 17):  # int arrays
        cnt = u('<i', raw, off)[0]
        return list(u('<%di' % cnt, raw, off + 4))
    if t in (2, 3, 5):
        cnt = u('<i', raw, off)[0]
        return list(raw[off + 4:off + 4 + cnt])
    return '<t%d n%d>' % (t, n)


out = {'class_maps': dict((ct, (len(v), v[:3])) for ct, v in CM.items())}
game = {}
for start, end in save_rows.objects(raw, 'CvGame::write'):
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        v = val(t, off, n)
        if isinstance(v, (list, dict)) and not name.endswith('TechGameTurnDiscovered'):
            continue
        game[name] = v
out['game'] = game
teams = []
for start, end in save_rows.objects(raw, 'CvTeam::write'):
    tm = {}
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        k = name.split('::')[-1]
        if k in ('m_eID', 'm_pabHasTech', 'm_paiResearchProgress', 'm_iNumMembers', 'm_bAlive', 'm_iNumCities',
                 'm_eCurrentEra', 'm_paiTechCount', 'm_iTotalPopulation') or 'Research' in k:
            tm[k] = val(t, off, n)
    teams.append(tm)
out['teams'] = teams
players = []
for start, end in save_rows.objects(raw, 'CvPlayer::write'):
    pl = {}
    for name, t, off, n in save_rows.elements(raw, start, end, names):
        k = name.split('::')[-1]
        if k in ('m_eID', 'm_eTeamType', 'm_eCivilizationType', 'm_eLeaderType', 'm_szName', 'm_bAlive', 'm_iNumCities',
                 'm_iTotalPopulation', 'm_eCurrentEra', 'm_iGold', 'm_pabResearchingTech', 'm_eID', 'm_eHandicap',
                 'm_iTechScore') or k.startswith('m_researchQueue') or 'Research' in k:
            pl.setdefault(k, val(t, off, n))
    players.append(pl)
out['players'] = players
json.dump(out, open(sys.argv[2], 'w'), indent=0, default=str)
print('class maps', sorted((ct, len(v)) for ct, v in CM.items()))
print('game keys', len(game))
print('teams', len(teams), 'players', len(players))
