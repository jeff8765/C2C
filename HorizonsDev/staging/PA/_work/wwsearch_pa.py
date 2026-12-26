# -*- coding: ascii -*-
"""Helper for batch PA (read-only): search every building (world / national wonders first) by keyword in its
display name AND in its pedia text (all GameText files under Assets and the staged round-11 folders).

    python wwsearch_pa.py build          (index -> _work/ww_index.json, once)
    python wwsearch_pa.py kw1 kw2 ...    (each keyword: case-insensitive regex)
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
IDX = os.path.join(HERE, 'ww_index.json')


def build():
    R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
    techs = R['techs']
    texts = {}
    tre = re.compile(r'<TEXT>\s*<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', re.S)
    for root in (os.path.join(MOD, 'Assets'), os.path.join(HZ, 'staging')):
        for d, _, fs in os.walk(root):
            for f in fs:
                if f.lower().endswith('.xml') and 'gametext' in (d + f).lower().replace('_', ''):
                    try:
                        s = io.open(os.path.join(d, f), encoding='utf-8', errors='replace').read()
                    except OSError:
                        continue
                    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
                    for k, v in tre.findall(s):
                        if k.startswith('TXT_KEY_BUILDING_') and k not in texts:
                            texts[k] = v
    out = []
    for b, v in R['buildings'].items():
        t = v.get('tech') or ''
        x = (techs.get(t) or {}).get('gx')
        ped = texts.get('TXT_KEY_' + b + '_PEDIA') or texts.get('TXT_KEY_' + b + '_CIVILOPEDIA') or ''
        if not ped:
            for k in (b.replace('BUILDING_', 'TXT_KEY_BUILDING_') + '_PEDIA',):
                ped = texts.get(k, '')
        out.append({'type': b, 'name': v.get('name'), 'cls': v.get('cls'), 'live': v.get('live'), 'tech': t, 'x': x,
                    'pedia': ped})
    json.dump(out, open(IDX, 'w'))
    print(len(out), 'buildings indexed;', sum(1 for o in out if o['pedia']), 'with pedia')


def search(kws):
    idx = json.load(open(IDX))
    for kw in kws:
        r = re.compile(kw, re.I)
        hits = [o for o in idx if r.search(o['name'] or '') or r.search(o['pedia'] or '')]
        hits.sort(key=lambda o: (o['cls'] not in ('WW', 'NW'), not r.search(o['name'] or ''), o['type']))
        print('== %s: %d' % (kw, len(hits)))
        for o in hits[:8]:
            where = 'NAME' if r.search(o['name'] or '') else 'pedia'
            print('   %-3s %-5s %-46s %-38s x%s' % (o['cls'], where, o['type'][:46], (o['name'] or '')[:38], o['x']))


if __name__ == '__main__':
    if sys.argv[1:] == ['build']:
        build()
    else:
        search(sys.argv[1:])
