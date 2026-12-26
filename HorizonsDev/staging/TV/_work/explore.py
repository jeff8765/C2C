# -*- coding: ascii -*-
"""Design-time explorer for batch TV (read-only).

    python explore.py b <regex>        live buildings whose Type or English name matches: tech, era, x, class, key numbers
    python explore.py u <regex>        live units
    python explore.py k <kind> <regex> any kind of live_tv.KINDS: just the Types
    python explore.py name <regex>     every live English text that matches (display-name collisions)
"""
import re, sys
import live_tv as L


def props(e):
    out = []
    pm = L.kid(e, 'PropertyManipulators')
    if pm is None:
        return ''
    for ps in pm:
        if L.ln(ps) != 'PropertySource':
            continue
        out.append('%s %s%s' % (L.kidtxt(ps, 'PropertyType', '?').replace('PROPERTY_', ''), L.kidtxt(ps, 'iAmountPerTurn', '?'),
                                '' if L.kidtxt(ps, 'PropertySourceType') == 'PROPERTYSOURCE_CONSTANT' else '(' + L.kidtxt(ps, 'PropertySourceType', '') + ')'))
    return '; '.join(out)


def lst(e, tag):
    c = L.kid(e, tag)
    if c is None:
        return ''
    return ' '.join((x.text or '').strip() for x in c.iter() if x is not c and not len(x) and (x.text or '').strip())


def main():
    live = L.Live()
    mode = sys.argv[1]
    if mode in ('b', 'u'):
        rx = re.compile(sys.argv[2], re.I)
        techs = live.techs()
        texts = live.texts()
        rows = []
        for t, (e, f) in live.infos('building' if mode == 'b' else 'unit').items():
            name = texts.get(L.kidtxt(e, 'Description', ''), '')
            if not (rx.search(t) or rx.search(name)):
                continue
            tech = L.kidtxt(e, 'PrereqTech', 'NONE')
            td = techs.get(tech, {})
            if mode == 'b':
                cls = 'WW' if L.kidtxt(e, 'iMaxGlobalInstances', '-1') not in ('-1', '0', None) else (
                    'NW' if L.kidtxt(e, 'iMaxPlayerInstances', '-1') not in ('-1', '0', None) else 'reg')
                extra = 'cost %s happy %s health %s obs %s repl[%s] cats[%s] props[%s]' % (
                    L.kidtxt(e, 'iCost', '-'), L.kidtxt(e, 'iHappiness', '0'), L.kidtxt(e, 'iHealth', '0'),
                    L.kidtxt(e, 'ObsoleteTech', '-'), lst(e, 'ReplacementBuildings'),
                    lst(e, 'MapCategoryTypes').replace('MAPCATEGORY_', ''), props(e))
            else:
                cls = L.kidtxt(e, 'Combat', '')
                extra = 'cost %s str %s domain %s ai %s' % (L.kidtxt(e, 'iCost', '-'), L.kidtxt(e, 'iCombat', '-'),
                                                           L.kidtxt(e, 'Domain', ''), L.kidtxt(e, 'DefaultUnitAI', ''))
            rows.append((td.get('x', -1), t, name, tech, td.get('era', '').replace('C2C_ERA_', ''), 'DIS' if td.get('disabled') else '',
                         cls, extra))
        for r in sorted(rows):
            print('x%-4s %-44s %-34s %-30s %-11s %-3s %-4s %s' % r)
    elif mode == 'k':
        rx = re.compile(sys.argv[3], re.I)
        for t in sorted(live.types(sys.argv[2])):
            if rx.search(t):
                print(t)
    elif mode == 'name':
        rx = re.compile(sys.argv[2], re.I)
        for k, v in sorted(live.texts().items()):
            if rx.search(v) and len(v) < 60:
                print('%-60s %s' % (k, v))


if __name__ == '__main__':
    main()
