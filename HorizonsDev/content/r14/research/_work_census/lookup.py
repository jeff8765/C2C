"""Column / source / kind of named Types (buildings, projects, techs). Read only.  python -I lookup.py TYPE ..."""
import sys, os
sys.path.insert(0, r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\content\r13\research\_work_census")
sys.argv = [sys.argv[0], 'cen'] + sys.argv[1:]
WANT = sys.argv[2:]
import census_r13 as C  # noqa  (re-runs the census quickly; tables are rewritten identically)
for t in WANT:
    for k in ('building', 'project', 'tech', 'unit', 'improvement', 'eventtrigger', 'feature'):
        e = C.D[k].get(t)
        if e is None:
            continue
        if k == 'tech':
            print(t, k, C.T[t]['col'], C.T[t]['era'], C.src(e)); break
        pre = C.g(e, 'TechPrereq') if k == 'project' else C.g(e, 'PrereqTech')
        techs = [pre] + C.lst(e, 'TechTypes')
        tt, col = C.techcol(techs)
        gl, pl = C.gi(e, 'iMaxGlobalInstances', -1), C.gi(e, 'iMaxPlayerInstances', -1)
        print('%s\t%s\t%s\tcol %s\t%s\tdead=%d\tglobal=%d player=%d\t%s' % (t, k, C.eng(C.g(e, 'Description')), col, tt, C.dead(techs), gl, pl, C.src(e)))
        break
    else:
        print(t, 'NOT FOUND')
