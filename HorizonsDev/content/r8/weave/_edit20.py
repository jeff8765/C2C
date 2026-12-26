import re
def sub(p, old, new, cnt=1):
    s=open(p,encoding='utf-8').read()
    assert s.count(old)>=1, (p, old[:60])
    s=s.replace(old,new) if cnt==0 else s.replace(old,new,cnt)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
# conf
sub('weave_conf.py', "R8_EMPTY = (os.environ.get('HZ_WEAVE_R8_EMPTY') or '').strip() == '1'",
"""R8_EMPTY = (os.environ.get('HZ_WEAVE_R8_EMPTY') or '').strip() == '1'
# the religion leaves of round 8 (thread FA, FB): the faith authors' tables are their draft rows (header type name era
# leaf_under ...; leaf_under = OR then ANDs).  Read only.
R8_LEAF_TABLES = [os.path.join(MOD, 'HorizonsDev', 'staging', b, 'techs_%s.tsv' % b) for b in ('FA', 'FB')]
# draft threads not placed yet (Stage 2b: the destinies D*): skipped by build until the architect places them
R8_SKIP_THREADS = ('D',)""")
# techweave: fields, NewTech, load_plan, check rules
sub('techweave.py', """    PLAN_FIELDS = PLAN_FIELDS + ['round']""", """    PLAN_FIELDS = PLAN_FIELDS + ['round', 'leaf']     # leaf: 1 = a religion founding tech nothing requires""")
sub('techweave.py', """    __slots__ = ('thread', 'type', 'name', 'era', 'gera', 'x', 'y', 'cost', 'cost_col', 'ors', 'ands', 'req', 'note',
                 'round')""", """    __slots__ = ('thread', 'type', 'name', 'era', 'gera', 'x', 'y', 'cost', 'cost_col', 'ors', 'ands', 'req', 'note',
                 'round', 'leaf')""")
sub('techweave.py', """        n.round = int(r.get('round') or 7)      # a plan without the round column is round 7's""",
"""        n.round = int(r.get('round') or 7)      # a plan without the round column is round 7's
        n.leaf = (r.get('leaf') or '').strip() == '1'""")
sub('techweave.py', """            if not deps.get(n.type):
                bad('required', '%s is required by no tech' % n.type)""",
"""            if getattr(n, 'leaf', False):
                # round 8: a religion founding tech is a LEAF like the 29 live ones - nothing may require it, and it is
                # not on the mandatory path to the capstone (coordinator's decision of 2026-11-14)
                if deps.get(n.type):
                    bad('leaf', '%s is a leaf but %s require(s) it' % (n.type, [d for d, k in deps[n.type]]))
                if (cap_nec >> idx[n.type]) & 1:
                    bad('leaf', '%s is a leaf but mandatory for %s' % (n.type, CAPSTONE))
                continue
            if not deps.get(n.type):
                bad('required', '%s is required by no tech' % n.type)""")
