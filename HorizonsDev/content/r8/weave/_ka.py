import sys; sys.path.insert(0,'.')
import techweave as tw
before,plan,cols,notes=tw.load_all()
after,e=tw.expected_after(before,plan,cols)
for t in ('TECH_KARDASHEV_ASCENSION','TECH_ASTROENGINEERING'):
    a=after[t]; b=before[t]
    print(t, 'x', a.x, 'new prereqs', [p for p in a.prereqs() if p not in b.prereqs()])
ka=after['TECH_KARDASHEV_ASCENSION']
print('techs in KA column:', [t for t,x in after.items() if x.x==ka.x and not x.disabled])
print('last enabled col', max(x.x for x in after.values() if not x.disabled))
r8=[n for n in plan if n.round==8]
import collections
print('r8 per era', dict(collections.Counter(n.era for n in r8)), 'leaves', sum(n.leaf for n in r8))
