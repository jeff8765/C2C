p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""                for b in self.colx.get(x - dx, []) + [k for k, r in self.placed.items() if r['x'] == x - dx and not r['leaf']]:
                    if (b in self.placed or (b in self.mand and self.after[b].era == era)) and b != p0 and \\
                            b not in tw.GATEWAY_TYPES:"""
new="""                for b in self.colx.get(x - dx, []):
                    if b in self.mand and self.after[b].era == era and b != p0 and b not in tw.GATEWAY_TYPES:"""
assert old in s; s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
