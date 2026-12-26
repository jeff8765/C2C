import io,os,sys,time
HZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..','..'))
sys.path.insert(0,os.path.join(HZ,'art3d','vendor'))
time.clock=getattr(time,'clock',time.perf_counter)
from pyffi.formats.nif import NifFormat
src=sys.argv[1]
raw=open(src,'rb').read()
d=NifFormat.Data(); d.read(open(src,'rb'))
s=io.BytesIO(); d.write(s); nb=s.getvalue()
print(len(raw),len(nb))
diffs=[i for i in range(min(len(raw),len(nb))) if raw[i]!=nb[i]]
print('n diff bytes',len(diffs),'first',diffs[:20])
if diffs:
    i=diffs[0]; print(raw[i-40:i+40]); print(nb[i-40:i+40])
