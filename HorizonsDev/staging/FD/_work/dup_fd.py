# -*- coding: ascii -*-
"""Batch FD (round 13 Deep Time), read-only helper: is a subject already told or built in the live game or in staging?

    python dup_fd.py build            index every English text of Assets and staging (FD excluded) -> _work/dup_index_fd.json
    python dup_fd.py subjects         every FD subject with its search words -> _work/dupcheck_fd.txt
    python dup_fd.py kw1 kw2 ...      ad-hoc search (case-insensitive regex)
Model: staging/KB/_work/wwsearch_kb.py (round 12), widened to every text key (stories as well as buildings).
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
MOD = os.path.dirname(HZ)
IDX = os.path.join(HERE, 'dup_index_fd.json')

SUBJECTS = [
    # wonders
    ('W Ohalo II', [r'ohalo']),
    ('W Xianrendong', [r'xianrendong', r'yuchanyan', r'oldest pottery', r'earliest pottery']),
    ('W Chauvet', [r'chauvet', r'pont[- ]d.arc']),
    ('W Mezhyrich', [r'mezhyrich|mezhirich|mejiritch', r'mammoth[- ]bone (hut|dwelling|house)']),
    ('W Sungir', [r'sungh?ir']),
    ('W Shigir Idol', [r'shigir']),
    ('W Star Carr', [r'star carr', r'frontlet', r'antler head']),
    ('W Cave of Swimmers', [r'swimmers', r'wadi sura', r'gilf kebir']),
    ('N Zhokhov sled dogs', [r'zhokhov', r'sled ?dog|sledge dog|dog ?sled']),
    ("N Cantre'r Gwaelod", [r'gwaelod', r'drowned (hundred|land|kingdom)', r'\bborth\b', r'\bys\b|ker-?ys', r'lyonesse']),
    # stories
    ('S Willandra footprints', [r'willandra', r'\bmungo\b']),
    ('S White Sands footprints', [r'white sands', r'lake otero']),
    ('S Beringian standstill', [r'beringi', r'standstill']),
    ('S Cosquer', [r'cosquer', r'calanque']),
    ('S Missoula floods', [r'missoula', r'scablands?', r'bretz']),
    ('S Sundaland / MWP-1A', [r'sunda', r'meltwater pulse']),
    ('S Natufians', [r'natufian', r'mallaha|eynan']),
    ('S Paisley Caves', [r'paisley cave', r'coprolite', r'kelp highway', r'ice-free corridor']),
    ('S Dryas', [r'dryas']),
    ('S Abu Hureyra', [r'hureyra']),
    ('S Stellmoor', [r'stellmoor', r'ahrensburg']),
    ('S Black mat', [r'black mat', r'impact hypothesis', r'clovis comet']),
    ('S Ice cores', [r'ice core', r'\bgrip\b|ngrip', r'dansgaard']),
    ('S Bering cut', [r'land bridge', r'bering strait']),
    ('S Overkill', [r'overkill', r'blitzkrieg', r'megafaunal? extinction']),
    ('S Gobero', [r'gobero', r'kiffian', r'tenerean']),
    ('S Storegga', [r'storegga', r'tsunami']),
    ('S Colinda', [r'colinda', r'leman and ower', r'doggerland', r'dogger bank']),
    ('S Black Sea', [r'black sea (deluge|flood)', r'pitman']),
    ('S Agassiz', [r'agassiz', r'8\.2', r'ojibway']),
    ('S Tassili', [r'tassili', r'round head']),
    ('S Mega-Chad', [r'mega-?chad', r'lake chad']),
    ('S Jomon', [r'jomon|j.mon', r'shell mound|kaizuka', r'transgression']),
    ('S Wrangel', [r'wrangel', r'last mammoth']),
]


def build():
    R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json')))
    tre = re.compile(r'<TEXT>\s*<Tag>([^<]+)</Tag>\s*<English>(.*?)</English>', re.S)
    texts = {}
    for root in (os.path.join(MOD, 'Assets'), os.path.join(HZ, 'staging')):
        for d, dirs, fs in os.walk(root):
            if (os.sep + 'FD' + os.sep) in (d + os.sep):
                continue
            for f in fs:
                if not f.lower().endswith('.xml'):
                    continue
                p = os.path.join(d, f)
                try:
                    s = io.open(p, encoding='utf-8', errors='replace').read()
                except OSError:
                    continue
                if '<TEXT>' not in s:
                    continue
                s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
                where = 'staging' if p.startswith(os.path.join(HZ, 'staging')) else 'live'
                for k, v in tre.findall(s):
                    if k not in texts:
                        texts[k] = (where, v)
    names = {}
    for b, v in R['buildings'].items():
        names[b] = v.get('name') or ''
    json.dump({'texts': texts, 'bnames': names}, open(IDX, 'w'))
    print(len(texts), 'texts;', len(names), 'building names')


def search(kws, limit=10):
    idx = json.load(open(IDX))
    lines = []
    for kw in kws:
        r = re.compile(kw, re.I)
        bn = sorted(b for b, n in idx['bnames'].items() if r.search(n))
        tx = sorted(k for k, (w, v) in idx['texts'].items() if r.search(v))
        lines.append('  == /%s/: %d building NAMES %s; %d texts' % (kw, len(bn), ', '.join(bn[:6]), len(tx)))
        for k in tx[:limit]:
            w, v = idx['texts'][k]
            m = r.search(v)
            a = max(0, m.start() - 60)
            lines.append('     %-7s %-60s ...%s...' % (w, k[:60], v[a:m.end() + 60].replace('\n', ' ')))
    return lines


if __name__ == '__main__':
    if sys.argv[1:] == ['build']:
        build()
    elif sys.argv[1:] == ['subjects']:
        L = ['Duplicate search of batch FD (dup_fd.py subjects): every building name (hz_refs_r11_installed.json) and '
             'every English text of Assets and staging (FD excluded), per subject and search word.', '']
        for name, kws in SUBJECTS:
            L.append(name)
            L += search(kws, limit=6)
            L.append('')
        io.open(os.path.join(HERE, 'dupcheck_fd.txt'), 'w', encoding='ascii', errors='replace',
                newline='\n').write('\n'.join(L))
        print('written dupcheck_fd.txt')
    else:
        print('\n'.join(search(sys.argv[1:], limit=20)))
