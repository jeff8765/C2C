exec(open("pd_check.py").read().split("want = [")[0])
import collections
Tm={}
for t,lst in T.items():
    d={}
    for e,f in lst: d.update({ln(c):(c.text or '').strip() for c in e if ln(c)})
    Tm[t]=(d.get('Era','')[8:], int(d.get('iGridX') or 0))
for core in ['BUILDING_SPACE_COLONY_CISLUNAR','BUILDING_SPACE_COLONY_LUNAR_BASE','BUILDING_SPACE_COLONY_MARTIAN','BUILDING_SPACE_COLONY_VENUS','BUILDING_SPACE_COLONY_TITAN_BASE','BUILDING_SPACE_COLONY_DEEP_SPACE']:
    e,f=B[core][-1]
    per=collections.Counter(); rows=[]
    for ty in e.iter():
        if ln(ty)=='TechYieldChange':
            tech=[c.text for c in ty.iter() if ln(c)=='PrereqTech'][0]
            ys=[c for c in ty.iter() if ln(c)=='iYield']
            food=int(ys[0].text)/100 if ys else 0
            per[Tm[tech][0]]+=food; rows.append('%s:%g'%(tech[5:],food))
    print(core[21:], dict(per), 'total', sum(per.values())); print('   ', ' '.join(rows))
def show(t, keys=None):
    for e,f in B.get(t,[])+[]:
        print(t, os.path.relpath(f,A), compact(e)[:900])
show('BUILDING_EFFECT_SOLAR_DYSON_SPHERE'); show('BUILDING_EFFECT_CISLUNAR_ECONOMY')
U=load('UnitInfo','*UnitInfos*.xml')
for u in ['UNIT_LUNARSETTLER','UNIT_PLANETARYSETTLER','UNIT_CISLUNARSETTLER','UNIT_ONEILLSETTLER']:
    e,f=U[u][-1]
    print(u, [ (ln(c),c.text) for c in e if ln(c) in ('BonusType','PrereqAndBonus')], [ (x.text) for x in e.iter() if ln(x) in ('TerrainType','PassableTech')])
BI=load('BuildInfo','*BuildInfos*.xml')
for t,lst in BI.items():
    if 'SUN' in t or 'SCOOP' in t:
        e,f=lst[-1]; print(t, compact(e)[:300])
for u in ['UNIT_MAGSAIL_WORKER','UNIT_NANOWORKER']:
    e,f=U[u][-1]; print(u, [x.text for x in e.iter() if ln(x)=='BuildType' and 'SUN' in (x.text or '')])
IM=load('ImprovementInfo','*ImprovementInfos*.xml')
e,f=IM['IMPROVEMENT_COLONY_HYDROPONICS'][-1]
techs=[x.text for x in e.iter() if ln(x)=='PrereqTech']
print('hydroponics techs', len(techs), techs)
