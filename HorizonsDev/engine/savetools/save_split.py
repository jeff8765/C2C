"""Read a Civ4 save (read only), report its zlib blocks, and time re-compressing the raw body.

Layout taken from the Continuous Saves worker's validate_shell():
uint32 version, uint32 n -> header ends at 36 + n; uint32 m -> body starts at header + m + 8;
body = repeated (uint32 length, zlib bytes) until length 0.
"""
import struct
import sys
import time
import zlib


def main(path):
    data = open(path, 'rb').read()
    version, n = struct.unpack_from('<II', data, 0)
    header = 36 + n
    m = struct.unpack_from('<I', data, header)[0]
    pos = header + m + 8
    print('file bytes %d, version %d, shell (uncompressed head) %d bytes' % (len(data), version, pos))
    blocks = []
    while pos + 4 <= len(data):
        length = struct.unpack_from('<I', data, pos)[0]
        pos += 4
        if length == 0:
            break
        blocks.append(data[pos:pos + length])
        pos += length
    print('blocks %d, compressed %d bytes, trailing %d bytes' % (len(blocks), sum(map(len, blocks)), len(data) - pos))
    print('first block header bytes %s' % blocks[0][:2].hex())
    # one stream cut into blocks, or one stream per block?
    t = time.perf_counter()
    try:
        raws = [zlib.decompress(b) for b in blocks]
        mode = 'one zlib stream per block'
    except zlib.error:
        d = zlib.decompressobj()
        raws = [d.decompress(b) for b in blocks]
        raws.append(d.flush())
        mode = 'one zlib stream across blocks'
    t_inf = time.perf_counter() - t
    raw = b''.join(raws)
    sizes = sorted(set(len(r) for r in raws))
    print('%s; raw body %d bytes (%.1f MB); inflate %.3f s; raw block sizes %s' % (
        mode, len(raw), len(raw) / 1048576.0, t_inf, sizes[:4] + sizes[-2:]))
    for level in (1, 6, 9):
        best = None
        for _ in range(3):
            t = time.perf_counter()
            if mode.startswith('one zlib stream per'):
                out = sum(len(zlib.compress(r, level)) for r in raws)
            else:
                out = len(zlib.compress(raw, level))
            dt = time.perf_counter() - t
            best = dt if best is None else min(best, dt)
        print('deflate level %d: %.3f s -> %d bytes (%.2f MB)' % (level, best, out, out / 1048576.0))
    print('python zlib runtime %s' % zlib.ZLIB_RUNTIME_VERSION)


if __name__ == '__main__':
    main(sys.argv[1])
