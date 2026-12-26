import os,sys
sys.path.insert(0,'.')
import techweave as tw
before,plan,cols,notes=tw.load_all()
after,e=tw.expected_after(before,plan,cols)
import collections
by=collections.defaultdict(list)
for t,a in after.items():
    if not a.disabled and a.x>0: by[a.x].append(a)
for x in list(range(19,34))+list(range(41,54))+list(range(59,95)):
    print(x, cols.label(x), ' | '.join('%d:%s%s'%(a.y,a.name,'*' if a.new else '') for a in sorted(by[x],key=lambda a:a.y)))
