# -*- coding: ascii -*-
"""Helper for batch KB (read-only): search every live building by keyword in its display name AND its pedia text
(all GameText files under Assets and under the staged batches), and every live text of any kind by name.

    python wwsearch_kb.py build          (index -> _work/ww_index_kb.json, once)
    python wwsearch_kb.py subjects       (the 30 subjects of the batch with their search words -> _work/dupcheck_kb.txt)
    python wwsearch_kb.py kw1 kw2 ...    (each keyword: case-insensitive regex)
Model: staging/PA/_work/wwsearch_pa.py (round 11).
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
IDX = os.path.join(HERE, 'ww_index_kb.json')

# subject -> search words (regex). Names, other names, place names, builders.
SUBJECTS = [
    ('Bahr Yussef', [r'bahr', r'yus[us]?s?ef', r'faiyum|fayum', r'lahun', r'moeris']),
    ("Sennacherib's Canal", [r'sennacherib', r'jerwan', r'nineveh', r'khinis|khanis']),
    ('Marib Dam', [r'marib|ma\'rib', r'sabae', r'adhanah']),
    ('Zhengguo Canal', [r'zheng ?guo', r'cheng-?kuo']),
    ('Canal of the Pharaohs', [r'pharaohs', r'necho', r'darius', r'wadi tumilat', r'ancient suez']),
    ('Hohokam Canals', [r'hohokam', r'salt river', r'gila']),
    ('Dike of Nezahualcoyotl', [r'nezahual', r'texcoco', r'albarradon']),
    ('Naviglio Grande', [r'naviglio', r'navigli', r'darsena', r'ticino']),
    ('Westfriese Omringdijk', [r'omringdijk', r'west ?fri', r'ring dike']),
    ('Beemster Polder', [r'beemster', r'leeghwater']),
    ('Bedford Level', [r'bedford', r'vermuyden', r'\bfens?\b', r'great level']),
    ('The Upper Rhine Correction', [r'tulla', r'rhine correction', r'rhine regulation', r'rheinbegradigung']),
    ('Manchester Ship Canal', [r'manchester ship', r'barton', r'ship canal']),
    ('Kiel Canal', [r'kiel', r'nord-?ostsee', r'kaiser-wilhelm']),
    ('Gezira Scheme', [r'gezira', r'sennar']),
    ('Aswan High Dam', [r'aswan', r'nasser', r'sadd el-?aali', r'high dam']),
    ('Grand Coulee Dam', [r'coulee', r'columbia basin', r'columbia river']),
    ('All-American Canal', [r'all-?american', r'imperial valley', r'imperial dam']),
    ('Thames Barrier', [r'thames barrier', r'thames', r'flood barrier', r'storm surge']),
    ('Flevoland Polders', [r'flevo', r'zuiderzee', r'ijsselmeer', r'noordoostpolder', r'lelystad']),
    ('MOSE', [r'\bmose\b', r'venice lagoon|venetian lagoon', r'acqua alta']),
    ('The Sand Motor', [r'sand motor', r'zandmotor', r'sand engine', r'nourishment']),
    ('Chek Lap Kok', [r'chek lap', r'hong kong.*airport|airport.*hong kong', r'kai tak']),
    ('Rhine-Main-Danube Canal', [r'main-danube|main danube', r'ludwig canal|ludwigskanal', r'fossa carolina', r'rhine-main']),
    ('Canal Inspectorate', [r'inspectorate', r'gugal', r'canal inspector']),
    ('Tribunal of Waters', [r'tribunal', r'tribunal de les aig', r'valencia']),
    ('Water Board', [r'water ?board', r'waterschap', r'hoogheemraad', r'rijnland', r'dike reeve']),
    ('Canal Commission', [r'canal commission', r'erie canal commission']),
    ('Hydraulics Laboratory', [r'hydraulics? lab', r'waterloopkund', r'delft hydraulic']),
    ('River Basin Authority', [r'basin authority', r'tennessee valley', r'\btva\b', r'damodar', r'volta river']),
]


def build():
    R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
    techs = R['techs']
    texts, alltexts = {}, {}
    tre = re.compile(r'<TEXT>\s*<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', re.S)
    for root in (os.path.join(MOD, 'Assets'), os.path.join(HZ, 'staging')):
        for d, dirs, fs in os.walk(root):
            if os.sep + 'KB' + os.sep in d + os.sep:
                continue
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
                        if k not in alltexts and len(v) < 80:
                            alltexts[k] = v
    out = []
    for b, v in R['buildings'].items():
        t = v.get('tech') or ''
        x = (techs.get(t) or {}).get('gx')
        ped = texts.get('TXT_KEY_' + b + '_PEDIA') or texts.get('TXT_KEY_' + b + '_CIVILOPEDIA') or ''
        out.append({'type': b, 'name': v.get('name'), 'cls': v.get('cls'), 'live': v.get('live'), 'tech': t, 'x': x,
                    'pedia': ped})
    json.dump({'b': out, 'short': alltexts}, open(IDX, 'w'))
    print(len(out), 'buildings indexed;', sum(1 for o in out if o['pedia']), 'with pedia;', len(alltexts), 'short texts')


def search(kws, fout=None, limit=8):
    idx = json.load(open(IDX))
    lines = []
    for kw in kws:
        r = re.compile(kw, re.I)
        hits = [o for o in idx['b'] if r.search(o['name'] or '') or r.search(o['pedia'] or '')]
        hits.sort(key=lambda o: (o['cls'] not in ('WW', 'NW'), not r.search(o['name'] or ''), o['type']))
        names = sorted(k for k, v in idx['short'].items() if r.search(v) and not k.startswith('TXT_KEY_BUILDING_'))
        lines.append('  == /%s/: %d buildings (name or pedia); other short texts: %d %s' % (
            kw, len(hits), len(names), ', '.join(names[:5])))
        for o in hits[:limit]:
            where = 'NAME' if r.search(o['name'] or '') else 'pedia'
            lines.append('     %-3s %-5s %-46s %-38s x%s' % (o['cls'], where, o['type'][:46], (o['name'] or '')[:38], o['x']))
    if fout is None:
        print('\n'.join(lines))
    return lines


if __name__ == '__main__':
    if sys.argv[1:] == ['build']:
        build()
    elif sys.argv[1:] == ['subjects']:
        L = ['Duplicate search of batch KB (wwsearch_kb.py subjects): every live building name and pedia text, and every '
             'short live text of any kind, per subject and search word.', '']
        for name, kws in SUBJECTS:
            L.append('%s' % name)
            L += search(kws, fout=True, limit=6)
            L.append('')
        io.open(os.path.join(HERE, 'dupcheck_kb.txt'), 'w', encoding='ascii', errors='replace', newline='\n').write('\n'.join(L))
        print('written', os.path.join(HERE, 'dupcheck_kb.txt'))
    else:
        search(sys.argv[1:])
