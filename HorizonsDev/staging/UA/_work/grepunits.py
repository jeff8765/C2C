# -*- coding: utf-8 -*-
"""python grepunits.py REGEX  -> list live unit Types whose (comment-free) XML block matches REGEX, with the matching snippet."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
kind = 'UnitInfo'
args = sys.argv[1:]
if args[0] == '--art':
    kind = 'UnitArtInfo'
    args = args[1:]
rx = re.compile(args[0], re.S)
ctx = int(args[1]) if len(args) > 1 else 60
for rel in R['kinds'][kind]['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<%s>.*?</%s>' % (kind, kind), s, flags=re.S):
        b = m.group(0)
        mm = rx.search(b)
        if mm:
            t = re.search(r'<Type>(.*?)</Type>', b).group(1)
            snip = re.sub(r'\s+', ' ', b[max(0, mm.start() - 10):mm.end() + ctx])
            print('%-14s %-34s %s' % (os.path.basename(rel)[:14], t, snip[:220]))
