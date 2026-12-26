def sub(p, old, new):
    s=open(p,encoding='utf-8').read()
    assert old in s, (p, old[:70])
    s=s.replace(old,new,1)
    open(p,'w',encoding='utf-8',newline='\n').write(s)
p='place_r8.py'
sub(p, '''          "def N(type_, slot, row, or_, and_=(), to=(), dev=None, leaf=False):",
          "    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),",
          "                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf})", '']''',
'''          "def N(type_, slot, row, or_, and_=(), to=(), dev=None, leaf=False, era=None):",
          "    NEW.append({'type': type_, 'slot': slot, 'y': row, 'or': [or_] if isinstance(or_, str) else list(or_),",
          "                'and': list(and_), 'to': list(to), 'dev': dev, 'leaf': leaf, 'era': era})", '']''')
sub(p, '''        for (s, form, rep, w) in sorted(dl, key=lambda dd: self.xof(dd[0])):
            if form == 'n':''', '''        seen_s = set()
        for (s, form, rep, w) in sorted(dl, key=lambda dd: self.xof(dd[0])):
            if s in seen_s:
                continue
            seen_s.add(s)
            if form == 'n':''')
