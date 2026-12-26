p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""            dl = [dd for dd in deps if self.xof(dd[0]) > x]"""
new="""            dl = [dd for dd in deps if self.xof(dd[0]) > x and (dd[1] != 'c' or len(self.ands_now[dd[0]]) < tw.MAX_AND)]"""
assert old in s; s=s.replace(old,new)
old="""                cands = [s for s in self.after if self.after[s].x > x and self.core_ok_dep(s) and s != d0"""
new="""                cands = [s for s in self.after if self.after[s].x > x and self.core_ok_dep(s) and s != d0
                         and len(self.ands_now[s]) < tw.MAX_AND"""
assert old in s; s=s.replace(old,new)
old="""    (85, 'ATOMIC: second column at the end of the era'),"""
new="""    (85, 'ATOMIC: second column at the end of the era'),
    (85, 'ATOMIC: third column at the end of the era'),
    (85, 'ATOMIC: fourth column at the end of the era'),
    (98, 'INFORMATION: room at the end of the era (the edge into Nanotech is crossed by three arrows)'),
    (109, 'NANOTECH: second column at the end of the era'),"""
assert old in s; s=s.replace(old,new)
old="""    (70, 'INDUSTRIAL: third column at the end of the era'),"""
new="""    (70, 'INDUSTRIAL: third column at the end of the era'),
    (70, 'INDUSTRIAL: fourth column at the end of the era'),
    (70, 'INDUSTRIAL: fifth column at the end of the era'),"""
assert old in s; s=s.replace(old,new)
old="""    (60, 'RENAISSANCE: room at the end of the era (the edge into Industrial is crossed by one arrow)'),"""
new=old+"""
    (60, 'RENAISSANCE: second column at the end of the era'),"""
s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
