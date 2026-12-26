# -*- coding: utf-8 -*-
"""early_core.py - list core triggers that can fire in the Prehistoric..Medieval eras, with window and weight."""
import os, re, json, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
techs = R['techs']
trig = [l.rstrip('\n') for l in open(os.path.join(HERE, 'core_triggers.txt'), encoding='utf-8')]
evs = {}
for l in open(os.path.join(HERE, 'core_events.txt'), encoding='utf-8'):
    m = re.match(r'Type=(\S+)', l)
    if m:
        evs[m.group(1)] = l.rstrip('\n')


def field(l, name):
    m = re.search(r'(?:^| \| )%s=([^|]*?)(?: \||$)' % name, l)
    return m.group(1).strip() if m else None


ERAS = ['C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL', 'C2C_ERA_MEDIEVAL', 'C2C_ERA_RENAISSANCE']
# x range per era
xr = collections.defaultdict(list)
for t, v in techs.items():
    if v['enabled']:
        xr[v['era']].append(v['x'])
for e in ERAS:
    print(e, min(xr[e]), max(xr[e]))
maxx = max(xr['C2C_ERA_MEDIEVAL'])
rows = []
for l in trig:
    typ = field(l, 'Type')
    w = field(l, 'iWeight')
    if w is None:
        continue
    obs = re.findall(r'ObsoleteTech=(TECH_\w+)', l)
    obsx = min([techs[t]['x'] for t in obs if t in techs and techs[t]['enabled']] or [999])
    pre = re.findall(r'PrereqTech=(TECH_\w+)', l)
    prex = min([techs[t]['x'] for t in pre if t in techs] or [0])
    if prex > maxx:
        continue
    rows.append((prex, obsx, typ, int(w), field(l, 'iPercentGamesActive'), field(l, 'bRecurring'), 'Py' if 'Python' in l else ''))
rows.sort()
for r in rows:
    print('%3d-%3d %-45s w=%-4d pga=%s rec=%s %s' % r)
if len(sys.argv) > 1:
    for name in sys.argv[1:]:
        for l in trig:
            if field(l, 'Type') == name:
                print('\n' + l)
                for e in re.findall(r'Event=(EVENT_\w+)', field(l, 'Events') or ''):
                    print('   ' + evs.get(e, e + ' ?'))
