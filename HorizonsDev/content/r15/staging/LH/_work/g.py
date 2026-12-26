import sys,re
pat=re.compile(sys.argv[1],re.I)
for f in sys.argv[2:]:
    t=open('src/'+f,encoding='utf-8',errors='replace').read()
    for s in re.split(r'(?<=[.!?])\s+',t):
        if pat.search(s): print(f[:14],'|',' '.join(s.split())[:360])
