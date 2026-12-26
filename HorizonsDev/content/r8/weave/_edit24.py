def sub(p, old, new, n=1):
    s=open(p,encoding='utf-8').read()
    assert s.count(old)==n, (p, old[:70], s.count(old))
    s=s.replace(old,new)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
sub(p, """    ins7, notes7 = tw.load_columns()
    c7 = tw.Columns(before, ins7, collections.Counter(ins7))""", """    ins7 = r7_columns()
    c7 = tw.Columns(before, ins7, collections.Counter(ins7))""")
sub(p, """        ins7, notes7 = tw.load_columns()
        self.fr = collections.Counter(ins7)""", """        ins7 = r7_columns()
        self.fr = collections.Counter(ins7)""")
sub(p, """        plan = [n for n in tw.load_plan() if n.round == 7]""", """        plan = tw.load_plan(conf.R7_PLAN_FROZEN)        # round 7 as installed (x under round 7's columns)""")
sub(p, """def remap_r7(before, plan, cols):""", """def r7_columns():
    \"\"\"Round 7's inserted columns (old numbering), from round 7's own source - never from columns.tsv, which the build
    of the extended weave rewrites with round 8's columns in it.\"\"\"
    import weave_src
    return sorted(a for a, note in weave_src.COLUMNS)


def remap_r7(before, plan, cols):""")
