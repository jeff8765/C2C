"""Re-skin by byte patch: replace a length-prefixed texture name (uint32 len + chars) in a NIF 20.0.0.4 file.
   python bytepatch.py <src.nif> <old name> <new name> <out.nif>   (then re-read with PyFFI to verify)"""
import io,os,sys,time,struct
HZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..','..'))
sys.path.insert(0,os.path.join(HZ,'art3d','vendor'))
time.clock=getattr(time,'clock',time.perf_counter)
from pyffi.formats.nif import NifFormat
src,old,new,out=sys.argv[1:5]
raw=open(src,'rb').read()
o=struct.pack('<I',len(old))+old.encode('latin1'); n=struct.pack('<I',len(new))+new.encode('latin1')
c=raw.count(o); print('occurrences of the length-prefixed name:',c)
nb=raw.replace(o,n)
open(out,'wb').write(nb)
d=NifFormat.Data(); d.read(open(out,'rb'))
d0=NifFormat.Data(); d0.read(open(src,'rb'))
def nm(x): return x.decode('latin1') if isinstance(x,bytes) else str(x)
print('re-read OK:',len(d.blocks),'blocks (original',len(d0.blocks),')')
print('textures:',[nm(b.file_name) for b in d.blocks if isinstance(b,NifFormat.NiSourceTexture)])
# all other blocks equal: compare per-block serialised bytes except NiSourceTexture
def blk(b,data):
    s=io.BytesIO(); b.write(s,data=data); return s.getvalue()
neq=[i for i,(a,b) in enumerate(zip(d0.blocks,d.blocks)) if not isinstance(a,NifFormat.NiSourceTexture) and blk(a,d0)!=blk(b,d)]
print('non-texture blocks that differ:',neq)
