# -*- coding: utf-8 -*-
"""READ-ONLY survey helper of batch MA. Print the live XML of unit Types (or art defines with --art), comments
removed; --files lists the files the refs catalogue knows.  python show.py [--art] TYPE ..."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs.json'), encoding='utf-8'))
args = sys.argv[1:]
kind = 'UnitInfo'
if args and args[0] == '--files':
    print(list(R.keys()))
    for k in ('UnitInfo', 'UnitArtInfo'):
        print(k, R['kinds'][k]['files'])
    sys.exit()
if args and args[0] == '--art':
    kind = 'UnitArtInfo'
    args = args[1:]
if args and args[0] == '--kind':
    kind = args[1]
    args = args[2:]
want = set(args)
for rel in R['kinds'][kind]['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<%s>.*?</%s>' % (kind, kind), s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b)
        if t and t.group(1).strip() in want:
            b = re.sub(r'\n\s*\n', '\n', b)
            if '--short' in sys.argv:
                b = re.sub(r'<SubCombatTypes>.*?</SubCombatTypes>', lambda m: '<SubCombatTypes>[%d]</SubCombatTypes>' % m.group(0).count('<SubCombatType>'), b, flags=re.S)
            print('### %s  (%s)' % (t.group(1), rel))
            print(b)
