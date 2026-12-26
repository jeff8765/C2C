import json, os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__))
C = json.load(open(os.path.join(HERE, 'cache.json'), encoding='utf-8'))
S = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
for bonus in sys.argv[1:]:
    print('== providers of', bonus)
    for t, d in sorted(C.items(), key=lambda kv: kv[1]['x']):
        v = d['tags'].get('ExtraFreeBonuses', '')
        if ('FreeBonus=%s;' % bonus) in v and d['live']:
            ot = d['tags'].get('ObsoleteTech', '').replace('ObsoleteTech=', '')
            print('  x%-3s %-45s %-4s obsolete %s (x%s) cats %s' % (d['x'], t, d['cls'], ot or '-', R['techs'].get(ot, {}).get('x', '-'), ','.join(c.replace('MAPCATEGORY_', '') for c in (d['cats'] or []))))
