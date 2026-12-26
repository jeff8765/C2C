"""READ-ONLY: estimate how many unit NIFs in the FPKs differ from a sibling only by texture names.
Method: for every pair of art/units NIFs in the same folder, if removing all length-prefixed *.dds / *.tga / *.bmp
strings makes the remaining bytes identical, the two differ only in texture names."""
import os, sys, re, struct, collections
HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'tools')); sys.path.insert(0, os.path.join(HZ, 'art'))
import fpk_extract
idx = fpk_extract.index()
nifs = [k for k in idx if k.startswith('art/units/') and k.endswith('.nif')]
byfolder = collections.defaultdict(list)
for k in nifs:
    byfolder[os.path.dirname(k)].append(k)
TEX = re.compile(rb'(.{4})([ -~]{1,200}?\.(?:dds|tga|bmp|DDS|TGA|BMP))', re.S)
def strip(b):
    out = []; pos = 0
    for m in TEX.finditer(b):
        L = struct.unpack('<I', m.group(1))[0]
        if L == len(m.group(2)):
            out.append(b[pos:m.start()]); pos = m.end()
    out.append(b[pos:]); return b''.join(out)
handles = {}
def data(k):
    a, size, off = idx[k]
    f = handles.setdefault(a, open(a, 'rb')); f.seek(off); return f.read(size)
groups = 0; files = 0; ex = []
for fo, ks in byfolder.items():
    if len(ks) < 2: continue
    sig = collections.defaultdict(list)
    for k in ks:
        sig[hash(strip(data(k)))].append(k)
    for v in sig.values():
        if len(v) > 1:
            groups += 1; files += len(v)
            if len(ex) < 10: ex.append(v[:3])
print('unit NIFs in FPKs:', len(nifs))
print('groups of NIFs in one folder that differ ONLY in texture names:', groups, 'files', files)
for e in ex: print('  ', e)
