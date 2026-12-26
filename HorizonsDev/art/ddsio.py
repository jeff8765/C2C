"""Minimal DDS reader/writer for Civ4 button art (uncompressed A8R8G8B8 + DXT1/3/5 decode)."""
import struct
import numpy as np
from PIL import Image

def read_header(b):
    assert b[:4] == b'DDS ', 'not dds'
    (size, flags, h, w, pitch, depth, mips) = struct.unpack_from('<7I', b, 4)
    pf_size, pf_flags, fourcc, bitcount, rm, gm, bm, am = struct.unpack_from('<2I4s5I', b, 76)
    caps = struct.unpack_from('<4I', b, 108)
    return dict(size=size, flags=flags, h=h, w=w, pitch=pitch, depth=depth, mips=mips,
                pf_size=pf_size, pf_flags=pf_flags, fourcc=fourcc, bitcount=bitcount,
                masks=(rm, gm, bm, am), caps=caps)

def _c565(c):
    r = ((c >> 11) & 31) * 255 // 31
    g = ((c >> 5) & 63) * 255 // 63
    b = (c & 31) * 255 // 31
    return (r, g, b)

def _decode_dxt(b, w, h, kind):
    out = np.zeros((h, w, 4), np.uint8)
    off = 128
    bs = 8 if kind == 1 else 16
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            blk = b[off:off+bs]; off += bs
            if len(blk) < bs:
                return out
            alpha = [255]*16
            if kind == 3:
                a = struct.unpack_from('<Q', blk, 0)[0]
                alpha = [((a >> (4*i)) & 15) * 17 for i in range(16)]
                cb = blk[8:]
            elif kind == 5:
                a0, a1 = blk[0], blk[1]
                bits = int.from_bytes(blk[2:8], 'little')
                if a0 > a1:
                    tab = [a0, a1] + [((7-i)*a0 + i*a1)//7 for i in range(1, 7)]
                else:
                    tab = [a0, a1] + [((5-i)*a0 + i*a1)//5 for i in range(1, 5)] + [0, 255]
                alpha = [tab[(bits >> (3*i)) & 7] for i in range(16)]
                cb = blk[8:]
            else:
                cb = blk
            c0, c1, idx = struct.unpack_from('<HHI', cb, 0)
            p0, p1 = _c565(c0), _c565(c1)
            if kind != 1 or c0 > c1:
                cols = [p0, p1, tuple((2*p0[i]+p1[i])//3 for i in range(3)), tuple((p0[i]+2*p1[i])//3 for i in range(3))]
                ca = [255]*4
            else:
                cols = [p0, p1, tuple((p0[i]+p1[i])//2 for i in range(3)), (0, 0, 0)]
                ca = [255, 255, 255, 0]
            for i in range(16):
                x = bx + (i % 4); y = by + (i // 4)
                if x < w and y < h:
                    k = (idx >> (2*i)) & 3
                    a = alpha[i] if kind != 1 else ca[k]
                    out[y, x] = (*cols[k], a)
    return out

def load(path_or_bytes):
    b = path_or_bytes if isinstance(path_or_bytes, (bytes, bytearray)) else open(path_or_bytes, 'rb').read()
    hd = read_header(b)
    w, h = hd['w'], hd['h']
    fc = hd['fourcc']
    if hd['pf_flags'] & 4 and fc in (b'DXT1', b'DXT3', b'DXT5'):
        arr = _decode_dxt(b, w, h, int(fc[3:4]))
    else:
        bc = hd['bitcount']
        n = bc // 8
        raw = np.frombuffer(b, np.uint8, count=w*h*n, offset=128).reshape(h, w, n)
        arr = np.zeros((h, w, 4), np.uint8); arr[..., 3] = 255
        if n == 4:
            arr[..., 0] = raw[..., 2]; arr[..., 1] = raw[..., 1]; arr[..., 2] = raw[..., 0]
            if hd['pf_flags'] & 1: arr[..., 3] = raw[..., 3]
        elif n == 3:
            arr[..., 0] = raw[..., 2]; arr[..., 1] = raw[..., 1]; arr[..., 2] = raw[..., 0]
        else:
            raise ValueError('unsupported bitcount %d' % bc)
    return Image.fromarray(arr, 'RGBA'), hd

def save_a8r8g8b8(img, path):
    """Legacy uncompressed 32-bit DDS, no mipmaps (matches the FutureBuildings icons)."""
    img = img.convert('RGBA')
    w, h = img.size
    a = np.asarray(img, np.uint8)
    bgra = np.empty_like(a)
    bgra[..., 0] = a[..., 2]; bgra[..., 1] = a[..., 1]; bgra[..., 2] = a[..., 0]; bgra[..., 3] = a[..., 3]
    DDSD_CAPS, DDSD_HEIGHT, DDSD_WIDTH, DDSD_PITCH, DDSD_PIXELFORMAT = 0x1, 0x2, 0x4, 0x8, 0x1000
    flags = DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PITCH | DDSD_PIXELFORMAT
    hdr = b'DDS ' + struct.pack('<7I', 124, flags, h, w, w*4, 0, 0) + b'\0'*44
    hdr += struct.pack('<2I4s5I', 32, 0x41, b'\0\0\0\0', 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000)
    hdr += struct.pack('<4I', 0x1000, 0, 0, 0) + struct.pack('<I', 0)
    assert len(hdr) == 128, len(hdr)
    open(path, 'wb').write(hdr + bgra.tobytes())
