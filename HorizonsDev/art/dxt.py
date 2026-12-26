"""DXT1 (BC1) encoder + DDS writer, for wonder splash (720x480) and event (256x256) images.

December 2026: the endpoints of every 4x4 block are now searched, not only fitted: principal axis -> least-squares refit of the two
end colours for the chosen indices (a few rounds) -> greedy search of the neighbouring 565 colours.  Compiled with numba; without
numba the first, simpler encoder (encode_dxt1_v1) is used.  Same file headers as before.
"""
import struct
import numpy as np
from PIL import Image

try:
    from numba import njit, prange
except ImportError:                                     # the simple encoder still works
    njit = None


def _to565(c):
    """c: (N,3) float 0..255 -> (N,) uint16 and the decoded (N,3) float colours."""
    r = np.clip(np.round(c[:, 0] * 31.0 / 255.0), 0, 31).astype(np.uint16)
    g = np.clip(np.round(c[:, 1] * 63.0 / 255.0), 0, 63).astype(np.uint16)
    b = np.clip(np.round(c[:, 2] * 31.0 / 255.0), 0, 31).astype(np.uint16)
    v = (r << 11) | (g << 5) | b
    dec = np.stack([r * 255.0 / 31.0, g * 255.0 / 63.0, b * 255.0 / 31.0], axis=1)
    return v, dec


def encode_dxt1_v1(rgb):
    """The first encoder: principal axis only.  rgb: (H, W, 3) uint8 with H, W multiples of 4 -> bytes of DXT1 blocks."""
    h, w, _ = rgb.shape
    assert h % 4 == 0 and w % 4 == 0, (w, h)
    px = rgb.astype(np.float32).reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 3)
    n = px.shape[0]
    mean = px.mean(axis=1, keepdims=True)
    d = px - mean
    cov = np.einsum('nki,nkj->nij', d, d)
    # principal axis by power iteration
    v = np.tile(np.array([0.577, 0.577, 0.577], np.float32), (n, 1))
    # start from the bounding-box diagonal for better convergence
    diag = px.max(axis=1) - px.min(axis=1)
    v = np.where(np.linalg.norm(diag, axis=1, keepdims=True) > 1e-6, diag, v)
    for _ in range(8):
        v = np.einsum('nij,nj->ni', cov, v)
        nrm = np.linalg.norm(v, axis=1, keepdims=True)
        v = np.where(nrm > 1e-6, v / np.maximum(nrm, 1e-6), np.array([0.577, 0.577, 0.577], np.float32))
    t = np.einsum('nki,ni->nk', d, v)
    tmax = t.max(axis=1, keepdims=True)
    tmin = t.min(axis=1, keepdims=True)
    e0 = mean[:, 0, :] + v * tmax
    e1 = mean[:, 0, :] + v * tmin
    c0, d0 = _to565(e0)
    c1, d1 = _to565(e1)
    # 4-colour mode needs c0 > c1
    swap = c0 < c1
    c0s = np.where(swap, c1, c0)
    c1s = np.where(swap, c0, c1)
    d0s = np.where(swap[:, None], d1, d0)
    d1s = np.where(swap[:, None], d0, d1)
    pal = np.stack([d0s, d1s, (2 * d0s + d1s) / 3.0, (d0s + 2 * d1s) / 3.0], axis=1)   # (n,4,3)
    dist = ((px[:, :, None, :] - pal[:, None, :, :]) ** 2).sum(axis=3)                    # (n,16,4)
    idx = dist.argmin(axis=2).astype(np.uint32)
    equal = (c0s == c1s)
    idx[equal] = 0
    shifts = (2 * np.arange(16, dtype=np.uint32))[None, :]
    bits = (idx << shifts).sum(axis=1).astype(np.uint32)
    return _blocks(c0s, c1s, bits)


def _blocks(c0, c1, bits):
    out = np.zeros(len(bits), dtype=[('c0', '<u2'), ('c1', '<u2'), ('bits', '<u4')])
    out['c0'] = c0
    out['c1'] = c1
    out['bits'] = bits
    return out.tobytes()


if njit is not None:
    # weights of the squared error: the eye is most sensitive to green, least to blue
    _WR, _WG, _WB = 0.9, 1.3, 0.6

    @njit(cache=False, fastmath=True)
    def _cost(px, q, idx):
        """Error of the block for the 565 end colours q = (r0, g0, b0, r1, g1, b1); writes the best index of every pixel."""
        r0, g0, b0 = q[0] * 255.0 / 31.0, q[1] * 255.0 / 63.0, q[2] * 255.0 / 31.0
        r1, g1, b1 = q[3] * 255.0 / 31.0, q[4] * 255.0 / 63.0, q[5] * 255.0 / 31.0
        pr = (r0, r1, (2 * r0 + r1) / 3.0, (r0 + 2 * r1) / 3.0)
        pg = (g0, g1, (2 * g0 + g1) / 3.0, (g0 + 2 * g1) / 3.0)
        pb = (b0, b1, (2 * b0 + b1) / 3.0, (b0 + 2 * b1) / 3.0)
        tot = 0.0
        for k in range(16):
            best, bj = 1e30, 0
            for j in range(4):
                a, b, c = px[k, 0] - pr[j], px[k, 1] - pg[j], px[k, 2] - pb[j]
                e = _WR * a * a + _WG * b * b + _WB * c * c
                if e < best:
                    best, bj = e, j
            idx[k] = bj
            tot += best
        return tot

    @njit(cache=False, fastmath=True)
    def _block(px, idx):
        """-> (q, cost): the best 565 end colours found for a block of 16 pixels"""
        mean = np.zeros(3)
        for k in range(16):
            for c in range(3):
                mean[c] += px[k, c] / 16.0
        cov = np.zeros((3, 3))
        for k in range(16):
            for a in range(3):
                for b in range(3):
                    cov[a, b] += (px[k, a] - mean[a]) * (px[k, b] - mean[b])
        v = np.zeros(3)
        for c in range(3):
            v[c] = px[:, c].max() - px[:, c].min()
        if v[0] + v[1] + v[2] < 1e-6:
            v[:] = 0.577
        for _ in range(10):
            x = cov[0, 0] * v[0] + cov[0, 1] * v[1] + cov[0, 2] * v[2]
            y = cov[1, 0] * v[0] + cov[1, 1] * v[1] + cov[1, 2] * v[2]
            z = cov[2, 0] * v[0] + cov[2, 1] * v[1] + cov[2, 2] * v[2]
            n = (x * x + y * y + z * z) ** 0.5
            if n < 1e-6:
                break
            v[0], v[1], v[2] = x / n, y / n, z / n
        lo, hi = 1e30, -1e30
        for k in range(16):
            t = (px[k, 0] - mean[0]) * v[0] + (px[k, 1] - mean[1]) * v[1] + (px[k, 2] - mean[2]) * v[2]
            lo, hi = min(lo, t), max(hi, t)
        mx = (31.0, 63.0, 31.0)
        q = np.zeros(6, np.int64)
        best_q = np.zeros(6, np.int64)
        for c in range(3):
            q[c] = int(min(mx[c], max(0.0, np.floor((mean[c] + v[c] * hi) * mx[c] / 255.0 + 0.5))))
            q[c + 3] = int(min(mx[c], max(0.0, np.floor((mean[c] + v[c] * lo) * mx[c] / 255.0 + 0.5))))
        tmp = np.zeros(16, np.int64)
        best = _cost(px, q, idx)
        best_q[:] = q
        # least squares for the chosen indices
        wt = (1.0, 0.0, 2.0 / 3.0, 1.0 / 3.0)
        tmp[:] = idx
        for _ in range(5):
            aa = ab = bb = 0.0
            sx0 = sx1 = sx2 = sy0 = sy1 = sy2 = 0.0
            for k in range(16):
                a = wt[tmp[k]]
                b = 1.0 - a
                aa += a * a; ab += a * b; bb += b * b
                sx0 += a * px[k, 0]; sx1 += a * px[k, 1]; sx2 += a * px[k, 2]
                sy0 += b * px[k, 0]; sy1 += b * px[k, 1]; sy2 += b * px[k, 2]
            det = aa * bb - ab * ab
            if abs(det) < 1e-6:
                break
            s = (sx0, sx1, sx2)
            t = (sy0, sy1, sy2)
            for c in range(3):
                q[c] = int(min(mx[c], max(0.0, np.floor((bb * s[c] - ab * t[c]) / det * mx[c] / 255.0 + 0.5))))
                q[c + 3] = int(min(mx[c], max(0.0, np.floor((aa * t[c] - ab * s[c]) / det * mx[c] / 255.0 + 0.5))))
            e = _cost(px, q, tmp)
            if e < best - 1e-6:
                best = e
                best_q[:] = q
                idx[:] = tmp
            else:
                break
        # neighbouring colours, one step at a time
        for _ in range(12):
            moved = False
            for c in range(6):
                for st in (-1, 1):
                    q[:] = best_q
                    q[c] += st
                    if q[c] < 0 or q[c] > mx[c % 3]:
                        continue
                    e = _cost(px, q, tmp)
                    if e < best - 1e-6:
                        best = e
                        best_q[:] = q
                        idx[:] = tmp
                        moved = True
                if c < 3:                               # both ends together (moves the whole line)
                    for st in (-1, 1):
                        q[:] = best_q
                        q[c] += st
                        q[c + 3] += st
                        if q[c] < 0 or q[c] > mx[c] or q[c + 3] < 0 or q[c + 3] > mx[c]:
                            continue
                        e = _cost(px, q, tmp)
                        if e < best - 1e-6:
                            best = e
                            best_q[:] = q
                            idx[:] = tmp
                            moved = True
            if not moved:
                break
        return best_q

    @njit(cache=False, fastmath=True)
    def _encode(rgb, c0, c1, bits):
        h, w = rgb.shape[0] // 4, rgb.shape[1] // 4
        px = np.zeros((16, 3))
        idx = np.zeros(16, np.int64)
        flip = (1, 0, 3, 2)
        for by in range(h):
            for bx in range(w):
                for y in range(4):
                    for x in range(4):
                        for c in range(3):
                            px[4 * y + x, c] = rgb[4 * by + y, 4 * bx + x, c]
                q = _block(px, idx)
                a = (q[0] << 11) | (q[1] << 5) | q[2]
                b = (q[3] << 11) | (q[4] << 5) | q[5]
                n = by * w + bx
                v = 0
                if a == b:                              # one colour: all indices 0
                    pass
                elif a > b:
                    for k in range(16):
                        v |= idx[k] << (2 * k)
                else:                                   # the four-colour mode needs c0 > c1
                    a, b = b, a
                    for k in range(16):
                        v |= flip[idx[k]] << (2 * k)
                c0[n], c1[n], bits[n] = a, b, v


def encode_dxt1(rgb):
    """rgb: (H, W, 3) uint8 with H, W multiples of 4 -> bytes of DXT1 blocks."""
    h, w, _ = rgb.shape
    assert h % 4 == 0 and w % 4 == 0, (w, h)
    if njit is None:
        return encode_dxt1_v1(rgb)
    n = (h // 4) * (w // 4)
    c0, c1, bits = np.zeros(n, np.int64), np.zeros(n, np.int64), np.zeros(n, np.int64)
    _encode(np.ascontiguousarray(rgb), c0, c1, bits)
    return _blocks(c0, c1, bits)


def save_dxt1(img, path, splash_header=False, encoder=None):
    """Write a single-level DXT1 .dds.

    splash_header=False -> header identical to the mod's event images (flags 0x81007, mip count 0)
    splash_header=True  -> header identical to the mod's 720x480 wonder splashes (flags 0xA1007, depth 1, mip count 1)
    """
    img = img.convert('RGB')
    w, h = img.size
    data = (encoder or encode_dxt1)(np.asarray(img, np.uint8))
    DDSD_CAPS, DDSD_HEIGHT, DDSD_WIDTH, DDSD_PIXELFORMAT, DDSD_MIPMAPCOUNT, DDSD_LINEARSIZE = 0x1, 0x2, 0x4, 0x1000, 0x20000, 0x80000
    flags = DDSD_CAPS | DDSD_HEIGHT | DDSD_WIDTH | DDSD_PIXELFORMAT | DDSD_LINEARSIZE
    depth = mips = 0
    if splash_header:
        flags |= DDSD_MIPMAPCOUNT
        depth = mips = 1
    hdr = b'DDS ' + struct.pack('<7I', 124, flags, h, w, len(data), depth, mips) + b'\0' * 44
    hdr += struct.pack('<2I4s5I', 32, 0x4, b'DXT1', 0, 0, 0, 0, 0)
    hdr += struct.pack('<4I', 0x1000, 0, 0, 0) + struct.pack('<I', 0)
    assert len(hdr) == 128, len(hdr)
    with open(path, 'wb') as f:
        f.write(hdr + data)


def decode_dxt1(data, w, h):
    """The blocks as the graphics card shows them: (h, w, 3) uint8."""
    b = np.frombuffer(data, dtype=[('c0', '<u2'), ('c1', '<u2'), ('bits', '<u4')], count=(w // 4) * (h // 4))
    def rgb(c):
        c = c.astype(np.int64)
        return np.stack([(c >> 11 & 31) * 255 / 31.0, (c >> 5 & 63) * 255 / 63.0, (c & 31) * 255 / 31.0], 1)
    a, z = rgb(b['c0']), rgb(b['c1'])
    four = (b['c0'] > b['c1'])[:, None]
    pal = np.stack([a, z, np.where(four, (2 * a + z) / 3, (a + z) / 2), np.where(four, (a + 2 * z) / 3, 0)], 1)
    idx = (b['bits'].astype(np.int64)[:, None] >> (2 * np.arange(16))[None]) & 3
    px = pal[np.arange(len(b))[:, None], idx].reshape(h // 4, w // 4, 4, 4, 3).transpose(0, 2, 1, 3, 4).reshape(h, w, 3)
    return np.uint8(np.round(px))


if __name__ == '__main__':
    import sys, time
    for p in sys.argv[1:]:
        im = np.asarray(Image.open(p).convert('RGB'))
        h, w = im.shape[0] // 4 * 4, im.shape[1] // 4 * 4
        im = im[:h, :w]
        encode_dxt1(im[:8, :8])
        for f in (encode_dxt1_v1, encode_dxt1):
            t = time.time()
            d = decode_dxt1(f(im), w, h).astype(np.float64)
            print('%-16s %5.2f s  PSNR %.2f dB  %s' % (f.__name__, time.time() - t, 10 * np.log10(255 ** 2 / ((im - d) ** 2).mean()), p.replace('\\', '/').split('/')[-1]))
