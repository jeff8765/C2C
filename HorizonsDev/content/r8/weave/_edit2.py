p='place_r8.py'
s=open(p,encoding='utf-8').read()
old="""            for dx in range(1, tw.MAX_ARROW + 1):
                for b in self.colx.get(x - dx, []):
                    if b in self.mand and self.after[b].era == era and b not in self.r7 and b != p0 and \\
                            b not in tw.GATEWAY_TYPES and self.builds_on(b, p0):
                        opts.append((b, 'arrow from %s, which itself needs %s (%s stays required through it; it lies '
                                     '%d columns to the left)' % (self.nm(b), self.nm(p0), self.nm(p0), x - self.xof(p0)),
                                     25))"""
new="""            for dx in range(1, tw.MAX_ARROW + 1):
                for b in self.colx.get(x - dx, []):
                    if b in self.mand and self.after[b].era == era and b != p0 and b not in tw.GATEWAY_TYPES:
                        for depth, pen in ((1, 20), (2, 26), (3, 34)):
                            if self.builds_on(b, p0, depth):
                                opts.append((b, 'arrow from %s, which builds on %s (%s stays required through it; it '
                                             'lies %d columns to the left, an arrow may span %d)'
                                             % (self.nm(b), self.nm(p0), self.nm(p0), x - self.xof(p0), tw.MAX_ARROW), pen))
                                break"""
assert old in s
s=s.replace(old,new)
open(p,'w',encoding='utf-8',newline='\n').write(s)
