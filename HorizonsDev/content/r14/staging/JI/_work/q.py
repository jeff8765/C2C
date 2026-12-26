# -*- coding: ascii -*-
"""Read-only lookup in the round-14 refs (helper of r14-th3).
    python q.py b <regex>     live buildings whose Type or name matches: Type, cls, cost, tech, live column, name
    python q.py t <regex>     Types of any kind matching (bonuses, specialists, unit combats ...)
    python q.py tech <regex>  techs matching: Type, era, gx, enabled"""
import io, json, re, sys
sys.dont_write_bytecode = True
R = json.load(io.open(r'C:\Program Files (x86)\Steam\steamapps\common\Sid Meier' + "'" +
                      r's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r14\tools\hz_refs_r14.json',
                      encoding='utf-8'))
mode, pat = sys.argv[1], re.compile(sys.argv[2], re.I)
if mode == 'b':
    for t, b in sorted(R['buildings'].items(), key=lambda kv: R['techs'].get(kv[1].get('tech'), {}).get('gx', 0)):
        if pat.search(t) or pat.search(b.get('name', '')):
            tt = R['techs'].get(b.get('tech'), {})
            print('%-48s %-3s %6s %-36s %4s %s %s' % (t, b.get('cls'), b.get('cost'), b.get('tech'), tt.get('gx'),
                                                    b.get('name'), '' if b.get('live') else '(not live)'))
elif mode == 't':
    for t in R['types']:
        if pat.search(t):
            print(t)
elif mode == 'tech':
    for t, i in R['techs'].items():
        if pat.search(t) or pat.search(i.get('desc', '')):
            print(t, i.get('era'), i.get('gx'), i.get('enabled'), i.get('desc'))
