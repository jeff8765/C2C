p='place_r8.py'
s=open(p,encoding='utf-8-sig').read()
old="""        if 'ors' in o:
            p0 = prereqs[0] if prereqs else None
            for i, (nmx, why) in enumerate(o['ors']):"""
new="""        if STRICT:
            # repair pass (2026-11-15): the arrow comes from the draft's own predecessors (from, then also) or from
            # a hand-vetted TRUE predecessor in OVR 'true_ors' - never from a bridge, a gateway or a weak source
            o = dict(o)
            o['ors'] = [(self.nm(p), 'draft') for p in prereqs] + list(o.get('true_ors', []))
        if 'ors' in o:
            p0 = prereqs[0] if prereqs else None
            for i, (nmx, why) in enumerate(o['ors']):"""
assert old in s; s=s.replace(old,new)
s=s.replace("COLUMN_FILL_BONUS = 3","COLUMN_FILL_BONUS = 3\nSTRICT = True")
old="""                if o.get('col') and self.cols.label(x) == o['col']:"""
new="""                if o.get('col') and self.cols.label(x) == o['col'] and not STRICT:"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
