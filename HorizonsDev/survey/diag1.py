# -*- coding: utf-8 -*-
"""Diagnostics on the merged model (read-only)."""
import sys
from collections import Counter, defaultdict
import c2c_model as M

m = M.build('listed')
L = m.building_log

print("=== building files in load order (entries per file) ===")
for f, n in L['file_counts']:
    print("%6d  %s" % (n, f))
print("total loaded Types:", len(m.buildings))

print("\n=== merge events ===")
print("sparse patches:", len(L['patch']))
print("force overwrites of existing:", len(L['force_overwrite']))
print("bForceOverwrite on brand-new type:", len(L['force_on_new']))
print("force deletes:", L['force_delete'])
print("replacement entries (ReplacementID):", len(L['replacement']))
for r in L['replacement'][:40]:
    print("   ", r)
print("entries with dependency tags:", len(L['dependency']))
for r in L['dependency'][:20]:
    print("   ", r)
print("entries without Type:", L['no_type'])

print("\n--- patches by (base file -> patch file) ---")
c = Counter((a, b) for (t, a, b, k) in L['patch'])
for (a, b), n in sorted(c.items(), key=lambda x: -x[1]):
    print("%5d  %s  <-  %s" % (n, a, b))
print("\n--- patch tag usage ---")
c = Counter()
for (t, a, b, k) in L['patch']:
    for kk in k:
        c[kk] += 1
for k, n in c.most_common():
    print("%5d  %s" % (n, k))

print("\n--- force overwrites by (old file -> new file) ---")
c = Counter((a, b) for (t, a, b) in L['force_overwrite'])
for (a, b), n in sorted(c.items(), key=lambda x: -x[1]):
    print("%5d  %s  <-  %s" % (n, a, b))
c = Counter(b for (t, b) in L['force_on_new'])
print("\n--- bForceOverwrite on new types, by file ---")
for b, n in c.most_common():
    print("%5d  %s" % (n, b))

print("\n--- patches where patch and base are in the same file, or core->core ---")
for (t, a, b, k) in L['patch']:
    if 'Modules' not in b:
        print("   ", t, a, "<-", b, k)

print("\n--- duplicate tags inside one entry ---")
n = 0
dc = Counter()
for t, e in m.buildings.items():
    for d in e.dup_tags:
        dc[d] += 1
        n += 1
print("total:", n, dc.most_common(30))
KEY = ('PrereqTech', 'iCost', 'iMaxGlobalInstances', 'iMaxPlayerInstances', 'MapCategoryTypes', 'Description', 'SpecialBuildingType', 'PrereqReligion', 'TechTypes')
for t, e in m.buildings.items():
    for d in e.dup_tags:
        if d in KEY:
            print("   KEY DUP:", t, d, M.rel(e.defined_in))

print("\n=== order sensitivity: listed vs bfs ===")
m2 = M.build('bfs')
print("bfs leaves:", [M.rel(d) for d in m2.leaves])
diff = 0
for t in set(m.buildings) | set(m2.buildings):
    a = m.buildings.get(t)
    b = m2.buildings.get(t)
    if a is None or b is None:
        diff += 1
        print("  only in one:", t)
        continue
    ka = dict((k, M.etree.tostring(v)) for k, v in a.tags.items())
    kb = dict((k, M.etree.tostring(v)) for k, v in b.tags.items())
    if ka != kb:
        diff += 1
        print("  differs:", t)
print("differences:", diff)

print("\n=== type collisions between different module leaves ===")
seen = defaultdict(set)
for t, e in m.buildings.items():
    for (p, kind) in e.history:
        seen[t].add(M.rel(p))
multi = [(t, s) for t, s in seen.items() if len(s) > 1]
print("types touched by >1 file:", len(multi))
c = Counter(tuple(sorted(s)) for t, s in multi)
for s, n in c.most_common(40):
    print("%5d  %s" % (n, " | ".join(s)))

print("\n=== files sitting directly in a directory that has an MLF (never in a leaf) ===")
for p in M.files_in_mlf_dirs_directly():
    print("   ", M.rel(p))

print("\n=== key tag value distributions ===")
for tag in ('iMaxGlobalInstances', 'iMaxPlayerInstances', 'iMaxTeamInstances', 'iExtraPlayerInstances', 'bNoLimit', 'bAutoBuild', 'bGraphicalOnly'):
    c = Counter(e.get(tag, '<absent>') for e in m.buildings.values())
    print(tag, dict(c.most_common(12)))
c = Counter()
for e in m.buildings.values():
    v = e.get('iCost')
    if v is None:
        c['<absent>'] += 1
    else:
        try:
            iv = int(v)
        except ValueError:
            c['<nonint:%s>' % v] += 1
            continue
        c['-1' if iv == -1 else '0' if iv == 0 else '<-1' if iv < -1 else '>0'] += 1
print("iCost", dict(c))
c = Counter()
for e in m.buildings.values():
    el = e.el('MapCategoryTypes')
    if el is None:
        c['<absent>'] += 1
    else:
        cats = tuple(sorted(e.list('MapCategoryTypes')))
        c[cats if cats else '<empty>'] += 1
print("MapCategoryTypes combos:", len(c))
for k, n in c.most_common(60):
    print("%5d  %s" % (n, k if isinstance(k, str) else "|".join(x.replace('MAPCATEGORY_', '') for x in k)))
c = Counter(e.get('PrereqTech', '<absent>') in ('<absent>', '', 'NONE') and e.get('PrereqTech', '<absent>') or 'has' for e in m.buildings.values())
print("PrereqTech:", dict(c))
print("Description absent:", sum(1 for e in m.buildings.values() if not e.get('Description')))
for tag in ('SpecialBuildingType', 'PrereqReligion', 'ReligionType', 'StateReligion', 'HolyCity', 'bNeedStateReligionInCity', 'TechTypes', 'ConstructCondition', 'NewCityFree', 'PrereqAmountBuildings', 'PrereqInCityBuildings', 'PrereqNotInCityBuildings', 'PrereqOrBuildings', 'ReplacementBuildings', 'ExtendsBuilding', 'ObsoletesToBuilding', 'FreeBuilding', 'FreeAreaBuilding', 'ProductionContinueBuilding', 'MovieDefineTag', 'VictoryPrereq', 'PrereqGameOption', 'NotGameOption', 'EnabledCivilizationTypes', 'PrereqOrCivics', 'PrereqAndCivics', 'PrereqCultureLevel', 'iPrereqPopulation', 'iCitiesPrereq', 'iTeamsPrereq', 'iLevelPrereq', 'PrereqOrHeritage'):
    n = sum(1 for e in m.buildings.values() if e.el(tag) is not None)
    print("%6d  have <%s>" % (n, tag))

print("\n=== techs ===")
T = m.techs
print("tech files:", [M.rel(p) for p in m.tech_files])
print("total:", len(T))
c = Counter(e.get('bDisable', '<absent>') for e in T.values())
print("bDisable:", dict(c))
c = Counter((e.get('Era'), e.get('bDisable', '0') == '1') for e in T.values())
for era in m.eras:
    print("  %-24s enabled=%4d disabled=%4d" % (era, c.get((era, False), 0), c.get((era, True), 0)))
other = [(k, v) for k, v in c.items() if k[0] not in m.era_index]
print("  other eras:", other)
d = T.get('TECH_DUMMY')
if d is not None:
    print("TECH_DUMMY:", dict((k, M.txt(v)) for k, v in d.tags.items() if len(v) == 0))
else:
    print("TECH_DUMMY not found as a tech")
print("tech patches:", len(m.tech_log['patch']), "force:", len(m.tech_log['force_overwrite']))
gx = [int(e.get('iGridX', '0')) for e in T.values()]
print("gridX range:", min(gx), max(gx))

print("\n=== text ===")
print("conflicting duplicate tags:", len(m.text_conflicts))
for k, v in list(m.text_conflicts.items())[:20]:
    print("  ", k, v)
print("\nparse notes:", m.parse_notes)
print("notes:", m.notes)
