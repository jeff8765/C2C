"""Pace arithmetic for C2: Snail calendar, road costs, turns at given rates. Read only."""
import json
import os
import re

W = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r16\research\_work_census"
A = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\Assets"
t = open(os.path.join(A, r"XML\GameInfo\CIV4GameSpeedInfo.xml"), encoding='utf-8').read()
cal = {}
for b in t.split('<GameSpeedInfo>')[1:]:
    ty = re.search(r'<Type>(\w+)', b).group(1)
    cal[ty] = [(int(m or 0), int(d or 0), int(n)) for m, d, n in re.findall(
        r'<GameTurnInfo>\s*(?:<iMonthIncrement>(\d+)</iMonthIncrement>)?\s*(?:<iDayIncrement>(\d+)</iDayIncrement>)?\s*<iTurnsPerIncrement>(\d+)', b)]


def years(speed, start=-200000):
    """(turn, year) at each segment end; days counted as 1/360 year (C2C calendar months of 30 days: UNVERIFIED)"""
    y = float(start)
    turn = 0
    out = [(0, y)]
    for m, d, n in cal[speed]:
        step = m / 12.0 if m else d / 360.0
        y += step * n
        turn += n
        out.append((turn, round(y, 1), round(step, 3)))
    return out


for sp in ('GAMESPEED_SNAIL', 'GAMESPEED_NORMAL'):
    print(sp)
    for r in years(sp):
        print('   ', r)

T = json.load(open(os.path.join(W, 'techs.json')))
road = ['TECH_STELLAR_COMPUTING', 'TECH_STELLAR_ENGINE', 'TECH_KARDASHEV_ASCENSION']
for sp, mult in (('normal', 1), ('snail', 6)):
    tot = sum(T[x]['normal'] * mult for x in road)
    print(sp, 'Astro->Coordinator beakers', tot)
    for R in (3250000, 5000000, 10000000):
        print('   at %d bpt: %.1f turns (capstone alone %.1f)' % (R, tot / R, T['TECH_KARDASHEV_ASCENSION']['normal'] * mult / R))
# all live techs in cols 176..186
for lo in (176, 184):
    s = sum(d['normal'] for d in T.values() if not d['dis'] and lo <= d['iGridX'] <= 186)
    n = sum(1 for d in T.values() if not d['dis'] and lo <= d['iGridX'] <= 186)
    print('cols %d-186: %d techs, %d beakers Normal, %d Snail' % (lo, n, s, s * 6))
# capstone options
c186 = T['TECH_STELLAR_ENGINE']['iCost']
for k in (1.0, 1.08, 2, 3, 5, 5.35):
    ic = int(round(c186 * k, -3))
    print('capstone x%.2f of col186: iCost %d -> Normal %d, Snail %d, Eternity %d; Snail turns at 3.25M/5M/10M: %.0f/%.0f/%.0f' % (
        k, ic, ic * 30, ic * 180, ic * 300, ic * 180 / 3.25e6, ic * 180 / 5e6, ic * 180 / 1e7))
