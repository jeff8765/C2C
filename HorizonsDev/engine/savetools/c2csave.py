"""Reader for the tagged stream of a C2C save (read only).

Parser(raw, names).events() walks the stream and yields:
    ('start', name, pos) / ('end', name, pos) for object delimiters
    ('elem', name, type, pos, size, payload_offset) for value elements
Anything it cannot read is counted in .unparsed (bytes skipped one at a time).

Stream facts (CvTaggedSaveFormatWrapper.cpp): every entry starts with an int id; -1 = dictionary entry
(int id, int type, byte nameLen, name), -2 = object delimiter (bool start, byte nameLen, name),
-3 = class map (int classType, int count, count strings).  The first dictionary entries and the class maps sit in the
save's uncompressed head, so shell_names() collects those.
"""
import re
import struct
import zlib

FIXED = {0: 1, 1: 1, 4: 1, 6: 2, 7: 2, 10: 4, 11: 4, 14: 4, 15: 4, 18: 8, 19: 8, 22: 4, 24: 8}
ARRAY = {2: 1, 3: 1, 5: 1, 8: 2, 9: 2, 12: 4, 13: 4, 16: 4, 17: 4, 20: 8, 21: 8, 23: 4, 25: 8}
T_WSTRING, T_STRING, T_STD_STRING, T_STD_WSTRING, T_WSTRING_ARRAY, T_STRING_ARRAY = 26, 27, 28, 29, 30, 31
T_CLASS_ENUM, T_CLASS_INT_ARRAY, T_CLASS_BOOL_ARRAY, T_CLASS_ENUM_ARRAY, T_CLASS_ULL_ARRAY = 32, 33, 34, 35, 36

DICT_RX = re.compile(b'\xff\xff\xff\xff(....)(.)\x00\x00\x00(.)([\x20-\x7e]{2,255})', re.S)


def _body_start(data):
    n = struct.unpack_from('<I', data, 4)[0]
    header = 36 + n
    return header + struct.unpack_from('<I', data, header)[0] + 8


def exe_body(path):
    """The body as the exe's stream holds it (inflated), packed parts still packed."""
    data = open(path, 'rb').read()
    pos = _body_start(data)
    d = zlib.decompressobj()
    parts = []
    while True:
        length = struct.unpack_from('<I', data, pos)[0]
        pos += 4
        if length == 0:
            break
        parts.append(d.decompress(data[pos:pos + length]))
        pos += length
    return b''.join(parts)


PACK_MAGIC = 0x4B50485A
PACK_NAME = b'HzPack::iPacked'


def lz_unpack(src, raw_len):
    """LZ4 block layout, as written by hzLzPack (engine rebuilt10)."""
    out = bytearray()
    ip = 0
    n = len(src)
    while ip < n:
        token = src[ip]
        ip += 1
        lit = token >> 4
        if lit == 15:
            while True:
                b = src[ip]
                ip += 1
                lit += b
                if b != 255:
                    break
        out += src[ip:ip + lit]
        ip += lit
        if ip >= n:
            break
        off = src[ip] | (src[ip + 1] << 8)
        ip += 2
        ml = token & 15
        if ml == 15:
            while True:
                b = src[ip]
                ip += 1
                ml += b
                if b != 255:
                    break
        ml += 4
        start = len(out) - off
        if off == 0 or start < 0:
            raise ValueError('bad LZ offset')
        if off >= ml:
            out += out[start:start + ml]
        else:
            chunk = bytes(out[start:])
            out += (chunk * (ml // off + 1))[:ml]
    if len(out) != raw_len:
        raise ValueError('LZ block unpacks to %d bytes, %d expected' % (len(out), raw_len))
    return bytes(out)


def unpack_body(body, stats=None):
    """Replace every packed part (marker element + blocks, engine rebuilt10) by the bytes it stands for."""
    at = body.find(b'\xff\xff\xff\xff', 0)
    key = None
    k = body.find(PACK_NAME)
    if k < 0:
        return body
    # dictionary entry: int -1, int id, int type, byte nameLen, name
    ident = struct.unpack_from('<i', body, k - 9)[0]
    key = struct.pack('<iii', ident, 1, PACK_MAGIC)
    out = []
    pos = 0
    parts = blocks = packed = 0
    while True:
        m = body.find(key, pos)
        if m < 0:
            out.append(body[pos:])
            break
        out.append(body[pos:m])
        p = m + 8
        parts += 1
        while True:
            magic, raw_len = struct.unpack_from('<ii', body, p)
            if magic != PACK_MAGIC:
                raise ValueError('packed block does not start with the magic at %d' % p)
            p += 8
            if raw_len == 0:
                break
            stored, method = struct.unpack_from('<ii', body, p)
            p += 8
            chunk = body[p:p + stored]
            p += stored
            blocks += 1
            packed += stored
            if method == 0:
                out.append(chunk)
            elif method == 2:
                out.append(lz_unpack(chunk, raw_len))
            else:
                raise ValueError('unknown packing method %d' % method)
        pos = p
    if stats is not None:
        stats.update({'packed parts': parts, 'blocks': blocks, 'packed bytes': packed, 'exe stream bytes': len(body)})
    return b''.join(out)


def raw_body(path, stats=None):
    """The logical tagged stream of a save: inflated, and packed parts unpacked."""
    return unpack_body(exe_body(path), stats)


def shell_names(path):
    """Dictionary entries written before the compressed body (the save's uncompressed head)."""
    data = open(path, 'rb').read()
    names = {}
    for m in DICT_RX.finditer(data[:_body_start(data)]):
        ident = struct.unpack('<i', m.group(1))[0]
        nlen = m.group(3)[0]
        if 0 <= ident < 100000 and nlen <= len(m.group(4)) and m.group(2)[0] <= 36:
            names.setdefault(ident, (m.group(4)[:nlen].decode('latin-1'), m.group(2)[0]))
    return names


class Parser(object):
    def __init__(self, raw, names=None):
        self.raw = raw
        self.names = dict(names or {})
        self.class_maps = {}
        self.unparsed = 0
        self.first_bad = []
        self.head = 0

    def _string(self, p, wide):
        """Native FDataStream string.  Returns the position after it, or None."""
        ln = struct.unpack_from('<i', self.raw, p)[0]
        if not 0 <= ln < 4000000:
            return None
        return p + 4 + (2 * ln if wide else ln)

    def events(self):
        raw = self.raw
        total = len(raw)
        u32 = struct.Struct('<i').unpack_from
        names = self.names
        pos = 0
        end = total - 4
        while pos < end:
            ident = u32(raw, pos)[0]
            if ident == -1:
                did, dtype = struct.unpack_from('<ii', raw, pos + 4)
                nlen = raw[pos + 12]
                name = raw[pos + 13:pos + 13 + nlen]
                if 0 <= did < 200000 and 0 <= dtype <= 36 and nlen >= 1 and all(32 <= c < 127 for c in name):
                    names[did] = (name.decode('latin-1'), dtype)
                    pos += 13 + nlen
                    continue
            elif ident == -2:
                b_start = raw[pos + 4]
                nlen = raw[pos + 5]
                name = raw[pos + 6:pos + 6 + nlen]
                if b_start in (0, 1) and all(32 <= c < 127 for c in name):
                    yield ('start' if b_start else 'end', name.decode('latin-1'), pos)
                    pos += 6 + nlen
                    continue
            elif ident in names:
                name, t = names[ident]
                p = pos + 4
                ok = True
                if t in FIXED:
                    p += FIXED[t]
                elif t in ARRAY:
                    cnt = u32(raw, p)[0]
                    ok = 0 <= cnt < 50000000
                    p += 4 + cnt * ARRAY[t]
                elif t in (T_STRING, T_STD_STRING):
                    p = self._string(p, False)
                    ok = p is not None
                elif t in (T_WSTRING, T_STD_WSTRING):
                    p = self._string(p, True)
                    ok = p is not None
                elif t in (T_STRING_ARRAY, T_WSTRING_ARRAY):
                    cnt = u32(raw, p)[0]
                    ok = 0 <= cnt < 100000
                    p += 4
                    for _ in range(cnt if ok else 0):
                        p = self._string(p, t == T_WSTRING_ARRAY)
                        if p is None:
                            ok = False
                            break
                elif t == T_CLASS_ENUM:
                    p += 8
                elif t == T_CLASS_INT_ARRAY:
                    cnt = u32(raw, p + 4)[0]
                    ok = 0 <= cnt < 50000000
                    p += 8 + 4 * cnt
                elif t == T_CLASS_BOOL_ARRAY:
                    cnt = u32(raw, p + 4)[0]
                    ok = 0 <= cnt < 50000000
                    p += 8 + cnt
                elif t == T_CLASS_ULL_ARRAY:
                    cnt = u32(raw, p + 4)[0]
                    ok = 0 <= cnt < 50000000
                    p += 8 + 8 * cnt
                elif t == T_CLASS_ENUM_ARRAY:
                    cnt = u32(raw, p + 4)[0]
                    ok = 0 <= cnt < 50000000
                    if ok:
                        p4 = p + 8 + 4 * cnt
                        p2 = p + 8 + 2 * cnt
                        nxt4 = u32(raw, p4)[0] if p4 < end else -9
                        nxt2 = u32(raw, p2)[0] if p2 < end else -9
                        good4 = nxt4 in names or nxt4 in (-1, -2, -3)
                        good2 = nxt2 in names or nxt2 in (-1, -2, -3)
                        p = p2 if (good2 and not good4) else p4
                else:
                    ok = False
                if ok and p is not None and p <= total:
                    yield ('elem', name, t, pos, p - pos, pos + 4)
                    pos = p
                    continue
            if len(self.first_bad) < 12 and (not self.first_bad or pos - self.first_bad[-1][0] > 64):
                self.first_bad.append((pos, ident, names.get(ident)))
            self.unparsed += 1
            pos += 1
