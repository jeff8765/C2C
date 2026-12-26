import sys; sys.path.insert(0,'.')
import techweave as tw
before,plan,cols,notes=tw.load_all()
after,e=tw.expected_after(before,plan,cols)
idx=dict((t,i) for i,t in enumerate(after)); nec=tw.necessary_sets(after,idx)
LL='TECH_HZ_LAUNCH_LOOPS'; BP='TECH_HZ_BEAMED_PROPULSION'
for n in plan:
    if n.round==8 and (nec[LL]>>idx[n.type])&1 and (nec[n.type]>>idx[BP])&1:
        print(n.type, n.ors, n.ands, [s for s,f,p in n.req])
print('LL prereqs', after[LL].ors, after[LL].ands)
