import re,sys,io
fn=sys.argv[1]; pat=re.compile(sys.argv[2],re.I); w=int(sys.argv[3]) if len(sys.argv)>3 else 160
t=open(fn,encoding='utf-8').read()
for m in pat.finditer(t):
    s=t[max(0,m.start()-w):m.end()+w].replace('\n',' ')
    print('...'+s.encode('ascii','replace').decode()+'...'); print('--')
