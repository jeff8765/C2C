p='place_r8.py'
s=open(p,encoding='utf-8').read()
old='''        if b not in self.after:
            return False
        direct = self.after[b].prereqs()'''
new='''        if b in self.placed:
            direct = [self.placed[b]['or']] + self.placed[b]['and']
        elif b in self.after:
            direct = self.after[b].prereqs()
        else:
            return False'''
assert old in s; s=s.replace(old,new)
old='''                for b in self.colx.get(x - dx, []):
                    if b in self.mand and self.after[b].era == era and b != p0 and b not in tw.GATEWAY_TYPES:'''
new='''                for b in self.colx.get(x - dx, []) + [k for k, r in self.placed.items() if r['x'] == x - dx and not r['leaf']]:
                    if (b in self.placed or (b in self.mand and self.after[b].era == era)) and b != p0 and \\
                            b not in tw.GATEWAY_TYPES:'''
assert old in s; s=s.replace(old,new)
s=s.replace("BRIDGE_DEPTHS = ((1, 20),)","BRIDGE_DEPTHS = ((1, 20), (2, 26), (3, 34))")
s=s.replace("DEP_DEPTH = 1","DEP_DEPTH = 2")
open(p,'w',encoding='utf-8',newline='\n').write(s)
