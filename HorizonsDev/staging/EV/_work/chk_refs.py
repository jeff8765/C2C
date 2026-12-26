# -*- coding: utf-8 -*-
"""chk_refs.py TYPE [TYPE ...] - look up buildings / techs / other identifiers in the validator's reference cache."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, '..', '..', '..', 'tools', 'hz_refs.json'), encoding='utf-8'))
types = set(R['types'])
for a in sys.argv[1:]:
    if a.startswith('BUILDING_'):
        b = R['buildings'].get(a)
        if b is None:
            print('%-55s MISSING' % a)
        else:
            t = R['techs'].get(b['tech'] or '', {})
            print('%-55s %s live=%s cls=%s tech=%s x=%s era=%s cats=%s name="%s"' % (
                a, 'ok', b['live'], b['cls'], b['tech'], t.get('x'), (t.get('era') or '').replace('C2C_ERA_', ''), ','.join(c.replace('MAPCATEGORY_', '') for c in (b['cats'] or [])), b['name']))
    elif a.startswith('TECH_'):
        t = R['techs'].get(a)
        print('%-55s %s' % (a, 'MISSING' if t is None else 'ok enabled=%s x=%s era=%s desc="%s"' % (t['enabled'], t['x'], t['era'], t['desc'])))
    else:
        print('%-55s %s' % (a, 'ok (type)' if a in types else 'MISSING from types; in event values: %s / trigger values: %s' % (
            a in R['kinds']['EventInfo']['values'], a in R['kinds']['EventTriggerInfo']['values'])))
