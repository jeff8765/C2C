import re, collections
L = open(r'C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\review\f3\q_out.txt').read().splitlines()
units = [l for l in L if l.startswith('UNIT_')]
by = collections.defaultdict(list)
want = ['UNIT_SEAPLANE', 'UNIT_EARLY_CARRIER', 'UNIT_CARRIER', 'UNIT_NUCLEAR_CARRIER', 'UNIT_AIRSHIP', 'UNIT_SUBMARINE', 'UNIT_UBOAT', 'UNIT_ATTACK_SUBMARINE', 'UNIT_NUCLEAR_SUBMARINE', 'UNIT_STEALTH_SUBMARINE', 'UNIT_UNMANNED_SUBMARINE', 'UNIT_SATELLITE', 'UNIT_LUNAR_ROVER', 'UNIT_SPACE_SHUTTLE', 'UNIT_PLANET_PROBE', 'UNIT_SOLARSAIL_WORKER', 'UNIT_PLASMA_ARMOR']
for l in units:
    ty = l.split()[0]
    m = re.search(r"combat \[([^\]]*)\]", l)
    combats = m.group(1) if m else ''
    for k in ('UNITCOMBAT_SUBMARINE', 'UNITCOMBAT_STEALTH', 'UNITCOMBAT_DREADNOUGHT', 'UNITCOMBAT_HEALS_AS_NAVAL'):
        if "'%s'" % k in combats: by[k].append(ty + ' ' + re.search(r'tech (\S+)', l).group(1))
    if ty in want:
        print(l[:330])
for k, v in by.items():
    print(k, len(v), v[:40])
on = False
for l in L:
    if l.startswith('#### RESEARCH') or l.startswith('#### PROMOTION'): on = True
    if l.startswith('#### BONUSES'): on = False
    if on: print(l[:3000])
for l in L:
    if '-- ' in l[:3] or l.startswith('-- '): print(l)
for l in L:
    if l.strip().startswith(('iAirUnitCapacity', )) : pass
