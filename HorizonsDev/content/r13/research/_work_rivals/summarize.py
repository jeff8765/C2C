"""Summarize rs.json per player.   python -I summarize.py rs.json"""
import collections
import json
import sys

d = json.load(open(sys.argv[1]))
P = d['players']
cities = collections.defaultdict(list)
for c in d['cities']:
    cities[c.get('m_eOwner')].append(c)
units = collections.defaultdict(collections.Counter)
settlers = collections.defaultdict(list)
for un in d['units']:
    o = un.get('m_eOwner')
    units[o][un.get('m_eUnitType')] += 1
    if un.get('m_eUnitType') in ('UNIT_BAND', 'UNIT_TRIBE', 'UNIT_SETTLER', 'UNIT_HZ_OIKISTES', 'UNIT_COLONIST'):
        settlers[o].append((un['m_eUnitType'], un.get('m_iX'), un.get('m_iY'), un.get('m_iGameTurnCreated')))
KEY = ['TECH_TRIBALISM', 'TECH_SEDENTARY_LIFESTYLE', 'TECH_HZ_DAUGHTER_COLONIES']
for pid in sorted(P, key=lambda x: int(x)):
    p = P[pid]
    ip = int(pid)
    if not p.get('m_bAlive') and ip not in cities:
        continue
    tm = d['teams'].get(str(p.get('m_eTeamType', ip)), d['teams'].get(pid, {}))
    techs = set(tm.get('techs', []))
    print('=== P%s alive=%s era=%s gold=%s gpt=%s commerce%%=%s rate=%s citylimit=%s overlimitunh=%s start=(%s,%s) techs=%d %s' % (
        pid, p.get('m_bAlive'), p.get('m_eCurrentEra'), p.get('m_iGold'), p.get('m_iGoldPerTurn'),
        p.get('m_aiCommercePercent'), p.get('m_aiCommerceRate'), p.get('m_iCityLimit'), p.get('m_iCityOverLimitUnhappy'),
        p.get('m_iStartingX'), p.get('m_iStartingY'), len(techs), ' '.join(k[5:] for k in KEY if k in techs)))
    print('   civics', p.get('civics'), 'research', p.get('researching'))
    for c in cities.get(ip, []):
        print('   city (%s,%s) pop %s hi %s founded %s acq %s orig %s bld %s food %s  %s' % (
            c.get('m_iX'), c.get('m_iY'), c.get('m_iPopulation'), c.get('m_iHighestPopulation'), c.get('m_iGameTurnFounded'),
            c.get('m_iGameTurnAcquired'), c.get('m_eOriginalOwner'), c.get('m_iNumBuildings'), c.get('m_iFood'), c.get('orders')[:3]))
    print('   units %d: %s' % (sum(units[ip].values()), ', '.join('%s %d' % (k[5:], v) for k, v in units[ip].most_common(14))))
    if settlers.get(ip):
        print('   SETTLERS', settlers[ip])
