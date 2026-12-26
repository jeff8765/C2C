p='place_r8.py'
s=open(p,encoding='utf-8').read()
# 1. ORs from OVR 'ors': (name, why)
old='''        gw = tw.GATEWAY.get(era)
        opts = []
        for i, p in enumerate(prereqs):'''
new='''        gw = tw.GATEWAY.get(era)
        opts = []
        if 'ors' in o:
            p0 = prereqs[0] if prereqs else None
            for i, (nmx, why) in enumerate(o['ors']):
                b = self.res(nmx)
                if b is None or not (1 <= x - self.xof(b) <= tw.MAX_ARROW):
                    continue
                if b == p0:
                    opts.append((b, None, i * 6))
                else:
                    opts.append((b, 'arrow from %s (%s)%s' % (self.nm(b), why, (
                        '; %s becomes an AND: no free cell lies within reach of it' % self.nm(p0)) if p0 and p0 in prereqs else ''),
                        i * 6))
            prereqs = list(prereqs)
        for i, p in enumerate(prereqs if 'ors' not in o else []):'''
assert old in s; s=s.replace(old,new)
old='''        if prereqs and 'or' not in o:
            p0 = prereqs[0]'''
new='''        if prereqs and 'or' not in o and 'ors' not in o:
            p0 = prereqs[0]'''
assert old in s; s=s.replace(old,new)
old='''        if gw and 1 <= x - self.xof(gw) <= tw.MAX_ARROW and 'or' not in o:'''
new='''        if gw and 1 <= x - self.xof(gw) <= tw.MAX_ARROW and 'or' not in o and 'ors' not in o:'''
assert old in s; s=s.replace(old,new)
# 2. prereqs: an 'ors' choice outside the draft joins the prerequisites (the draft ones become ANDs)
old='''        best = None
        for x in range(1, self.maxx + 1):'''
new='''        tos = []
        for item in o.get('tos', []):
            s_ = self.res(item[0])
            if s_ is None:
                self.failures.append((t, 'unknown OVR dependent %r' % item[0]))
                return
            tos.append((s_, 'n' if s_ in self.placed else 'c', None, 'required by %s instead (%s)' % (self.nm(s_), item[1])))
        best = None
        for x in range(1, self.maxx + 1):'''
assert old in s; s=s.replace(old,new)
old='''            fb = None
            if not leaf and not dl and deps:'''
new='''            fb = None
            if not leaf and not dl and tos:
                tl = [dd for dd in tos if self.xof(dd[0]) > x and (dd[1] != 'c' or len(self.ands_now[dd[0]]) < tw.MAX_AND)]
                if not tl:
                    continue
                dl = tl[:1]
                fb = dl[0]
            if not leaf and not dl and deps and not tos:'''
assert old in s; s=s.replace(old,new)
# choose_or returns the OR; with ors the OR may be outside prereqs: ands = prereqs minus OR (already so)
open(p,'w',encoding='utf-8',newline='\n').write(s)
print('ok')
