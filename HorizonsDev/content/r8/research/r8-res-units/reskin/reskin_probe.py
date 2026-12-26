# -*- coding: utf-8 -*-
"""OFFLINE re-skin feasibility probe (nothing touches the game).
For each source .nif: read with the vendored PyFFI, list block types / textures / skinning, check that an unchanged
write is byte-identical, then point every NiSourceTexture at a new .dds name, write <name>_reskin.nif into out/,
re-read it and report the byte difference against the original.
    python reskin_probe.py <src.nif> [<src.nif> ...]
"""
import io, os, sys, time, collections
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'art3d', 'vendor'))
if not hasattr(time, 'clock'):
    time.clock = time.perf_counter
from pyffi.formats.nif import NifFormat


def read(path):
    d = NifFormat.Data()
    with open(path, 'rb') as f:
        d.read(f)
    return d


def tobytes(d):
    s = io.BytesIO()
    d.write(s)
    return s.getvalue()


def nm(x):
    return x.decode('latin1') if isinstance(x, bytes) else str(x)


os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
for src in sys.argv[1:]:
    raw = open(src, 'rb').read()
    d = read(src)
    types = collections.Counter(type(b).__name__ for b in d.blocks)
    print('==', os.path.basename(src), len(raw), 'bytes, version 0x%08X, %d blocks' % (d.version, len(d.blocks)))
    print('   block types:', ', '.join('%s %d' % kv for kv in types.most_common()))
    texs = [b for b in d.blocks if isinstance(b, NifFormat.NiSourceTexture)]
    for t in texs:
        print('   NiSourceTexture use_external=%s file_name=%r' % (t.use_external, nm(t.file_name)))
    skins = [b for b in d.blocks if isinstance(b, NifFormat.NiSkinInstance)]
    print('   skinned shapes:', len(skins), ' bones in first skin:', (skins[0].num_bones if skins else 0))
    strings = [nm(b.name) for b in d.blocks if hasattr(b, 'name') and nm(b.name)]
    print('   named nodes (first 25):', strings[:25])
    same = tobytes(d) == raw
    print('   unchanged PyFFI write byte-identical to the original:', same)
    # re-point textures
    for t in texs:
        old = nm(t.file_name)
        base = old.replace('\\', '/').split('/')[-1]
        new = 'hz_reskin_' + base
        t.file_name = new.encode('latin1')
    out = os.path.join(HERE, 'out', os.path.splitext(os.path.basename(src))[0] + '_reskin.nif')
    nb = tobytes(d)
    open(out, 'wb').write(nb)
    d2 = read(out)
    t2 = [nm(b.file_name) for b in d2.blocks if isinstance(b, NifFormat.NiSourceTexture)]
    print('   written', os.path.basename(out), len(nb), 'bytes; re-read OK, %d blocks; textures now %s' % (len(d2.blocks), t2))
    # structural compare: every block type sequence equal
    print('   block type sequence equal after re-skin:', [type(b).__name__ for b in d.blocks] == [type(b).__name__ for b in d2.blocks])
    print('   size delta = %+d bytes (expected = total length change of the texture names)' % (len(nb) - len(raw)))
