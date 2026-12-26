# -*- coding: utf-8 -*-
"""Print the live XML of unit Types (or art defines with --art), comments removed.  python show.py [--art] TYPE ...
--heroes prints a one-line summary of every unit with iMaxGlobalInstances in the live game."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
R = json.load(open(os.path.join(S, 'tools', 'hz_refs_r11_installed.json'), encoding='utf-8'))
args = sys.argv[1:]
kind = 'UnitInfo'
if args and args[0] == '--art':
    kind = 'UnitArtInfo'
    args = args[1:]
heroes = args and args[0] == '--heroes'
want = set(args)


def g(b, tag):
    m = re.search(r'<%s>(.*?)</%s>' % (tag, tag), b, flags=re.S)
    return m.group(1).strip() if m else '-'


for rel in R['kinds'][kind]['files']:
    s = open(os.path.join(MOD, rel), encoding='utf-8', errors='replace').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for m in re.finditer(r'<%s>.*?</%s>' % (kind, kind), s, flags=re.S):
        b = m.group(0)
        t = re.search(r'<Type>(.*?)</Type>', b)
        if not t:
            continue
        if heroes:
            if '<iMaxGlobalInstances>' in b:
                fp = re.findall(r'<PromotionType>(.*?)</PromotionType>', g(b, 'FreePromotions'))
                print('%-34s %-18s %-26s c%-5s s%-4s max%s upg=%s bonus=%s promos=%s  %s' % (
                    t.group(1), g(b, 'Combat'), g(b, 'PrereqTech'), g(b, 'iCost'), g(b, 'iCombat'),
                    g(b, 'iMaxGlobalInstances'), 'Y' if '<UnitUpgrades>' in b else 'N', g(b, 'BonusType'),
                    ','.join(fp), os.path.basename(rel)))
            continue
        if t.group(1).strip() in want:
            b = re.sub(r'\n\s*\n', '\n', b)
            print('### %s  (%s)' % (t.group(1), rel))
            print(b)
