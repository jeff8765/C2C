def sub(p, old, new, n=1):
    s=open(p,encoding='utf-8-sig').read()
    assert s.count(old)==n, (p, old[:70], s.count(old))
    s=s.replace(old,new)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
p='techweave.py'
sub(p, "MAX_ARROW = 3                           # columns an arrow into a new tech may span",
"MAX_ARROW = 3                           # columns an arrow into a new tech may span\nMAX_ARROW_R8 = 8                        # round 8 only (coordinator, 2026-11-15): a true source beats a short arrow")
sub(p, """            for o in a.ors:
                if o in after and a.x - after[o].x > MAX_ARROW:
                    bad('arrow', '%s: arrow from %s spans %d columns (max %d)' % (n.type, o, a.x - after[o].x, MAX_ARROW))""",
"""            lim = MAX_ARROW_R8 if getattr(n, 'round', 7) >= 8 else MAX_ARROW
            for o in a.ors:
                if o in after and a.x - after[o].x > lim:
                    bad('arrow', '%s: arrow from %s spans %d columns (max %d)' % (n.type, o, a.x - after[o].x, lim))""")
p='place_r8.py'
s=open(p,encoding='utf-8-sig').read()
s=s.replace("tw.MAX_ARROW", "tw.MAX_ARROW_R8")
s=s.replace("""                if b == p0:
                    opts.append((b, None, i * 6))
                else:""","""                if b == p0:
                    opts.append((b, None, i * 6))
                elif b in prereqs:
                    opts.append((b, 'arrow from %s (%s), %s becomes an AND' % (self.nm(b), why, self.nm(p0)), 60 + i * 6))
                    continue
                else:""")
s=s.replace("""                        i * 6))
            prereqs = list(prereqs)""","""                        100 + i * 6))
            prereqs = list(prereqs)""")
s=s.replace("(tw.MAX_ARROW_R8 + 1)","(tw.MAX_ARROW_R8 + 1)")
s=s.replace("""(x - self.xof(prereqs[0])), tw.MAX_ARROW_R8), 0 if i == 0 else 15))""","""(x - self.xof(prereqs[0])), tw.MAX_ARROW_R8), 0 if i == 0 else 60))""")
s=s.replace("BRIDGE_DEPTHS = ((1, 20), (2, 26), (3, 34))","BRIDGE_DEPTHS = ((1, 120), (2, 126), (3, 134))")
s=s.replace("""            opts.append((gw, 'arrow from the era gateway %s' % self.nm(gw), 30))""","""            opts.append((gw, 'arrow from the era gateway %s' % self.nm(gw), 110))""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
print(s.count('MAX_ARROW_R8'))
