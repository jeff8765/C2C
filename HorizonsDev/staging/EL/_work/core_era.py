# -*- coding: utf-8 -*-
"""core_era.py - calibration: core triggers whose gate falls in the Renaissance..Information eras, with their events."""
import os, re, json, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
techs = R['techs']
B = R['buildings']
ERAS = ['C2C_ERA_RENAISSANCE', 'C2C_ERA_INDUSTRIAL', 'C2C_ERA_ATOMIC', 'C2C_ERA_INFORMATION']
xr = collections.defaultdict(list)
for t, v in techs.items():
    if v['enabled']:
        xr[v['era']].append(v['x'])
for e in sorted(xr, key=lambda e: min(xr[e])):
    print('%-26s x %d-%d  (%d techs)' % (e, min(xr[e]), max(xr[e]), len(xr[e])))


def field(l, name):
    m = re.search(r'(?:^| \| )%s=([^|]*?)(?: \||$)' % name, l)
    return m.group(1).strip() if m else None


evs = {}
for l in open(os.path.join(HERE, 'core_events.txt'), encoding='utf-8'):
    evs[field(l, 'Type')] = l.strip()

lo = min(xr['C2C_ERA_RENAISSANCE']); hi = max(xr['C2C_ERA_INFORMATION'])
mode = sys.argv[1] if len(sys.argv) > 1 else 'list'
for l in open(os.path.join(HERE, 'core_triggers.txt'), encoding='utf-8'):
    l = l.strip()
    typ = field(l, 'Type')
    pre = re.findall(r'PrereqTech=(TECH_\w+)', l)
    bl = re.findall(r'Building=(BUILDING_\w+)', l)
    gx = [techs[t]['x'] for t in pre if t in techs]
    for b in bl:
        if b in B and B[b].get('tech') in techs:
            gx.append(techs[B[b]['tech']]['x'])
    if not gx:
        continue
    x = max(gx)
    if not (lo <= x <= hi):
        continue
    era = [e for e in ERAS if min(xr[e]) <= x <= max(xr[e])]
    obs = re.findall(r'ObsoleteTech=(TECH_\w+)', l)
    ox = min([techs[t]['x'] for t in obs if t in techs] or [999])
    print('%-44s x=%-3d obs=%-3s w=%-4s act=%-3s rec=%s pc=%s py=%s %s' % (typ.replace('EVENTTRIGGER_', ''), x, ox, field(l, 'iWeight'),
          field(l, 'iPercentGamesActive'), field(l, 'bRecurring') or '0', field(l, 'bPickCity') or '0', 'Y' if 'Python' in l else '', era[0][8:] if era else '?'))
    if mode == 'full':
        print('    T: ' + re.sub(r'(WorldNewsTexts|TriggerTexts)=\{[^|]*\}', '', l)[:600])
        for e in re.findall(r'Event=(EVENT_\w+)', field(l, 'Events') or ''):
            if e in evs:
                s = re.sub(r'(Description|Button|WorldNewsTexts|LocalInfoText|OtherPlayerPopup|PythonHelp)=[^|]*\| ?', '', evs[e])
                print('    E: ' + s[:400])
