import re
p='place_r8.py'
s=open(p,encoding='utf-8').read()
s=s.replace("""    def core_ok_dep(self, s):
        a = self.after.get(s)
        return a is not None and not a.disabled and s not in self.r7 and s in self.mand""","""    def core_ok_dep(self, s):
        a = self.after.get(s)
        return a is not None and not a.disabled and s not in self.r7 and s in self.mand and s not in tw.GATEWAY_TYPES

    def builds_on(self, b, p, depth=2):
        \"\"\"b lists p as a direct prerequisite, or one of b's direct prerequisites does (depth 2).\"\"\"
        if b not in self.after:
            return False
        direct = self.after[b].prereqs()
        if p in direct:
            return True
        return depth > 1 and any(self.builds_on(q, p, depth - 1) for q in direct)""")
s=s.replace("""b not in tw.GATEWAY_TYPES and self.needs(b, p0):""","""b not in tw.GATEWAY_TYPES and self.builds_on(b, p0):""")
s=s.replace("""and self.needs(s, d0)]""","""and self.builds_on(s, d0)]""")
s=s.replace("""            for nmx in names:
                s = self.res(nmx)
                if s is None:
                    self.failures.append((t, 'unknown dependent %r' % nmx))
                    return
                if s in self.placed:""","""            for nmx in names:
                s = self.res(nmx)
                if s is None:
                    self.failures.append((t, 'unknown dependent %r' % nmx))
                    return
                if s in tw.GATEWAY_TYPES:
                    why0.append('not required by %s: an era gateway keeps its prerequisites' % self.nm(s))
                    continue
                if s in self.placed:""")
s=s.replace("NEW_COLS = []","""NEW_COLS = [
    (31, 'ANCIENT: room at the end of the era (the edge into Classical is crossed by one arrow)'),
    (49, 'MEDIEVAL: room at the end of the era (the edge into Renaissance is crossed by one arrow)'),
    (60, 'RENAISSANCE: room at the end of the era (the edge into Industrial is crossed by one arrow)'),
    (70, 'INDUSTRIAL: room at the end of the era (the edge into Atomic is crossed by one arrow); Industrial had 4 usable cells'),
    (70, 'INDUSTRIAL: second column at the end of the era'),
    (70, 'INDUSTRIAL: third column at the end of the era'),
    (85, 'ATOMIC: room at the end of the era (the edge into Information is crossed by one arrow)'),
    (85, 'ATOMIC: second column at the end of the era'),
    (109, 'NANOTECH: room at the end of the era (the edge into Transhuman is crossed by two arrows)'),
]""")
open(p,'w',encoding='utf-8',newline='\n').write(s)
