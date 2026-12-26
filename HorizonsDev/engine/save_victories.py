# -*- coding: utf-8 -*-
"""Read the per-game victory switches of a Caveman2Cosmos save without starting the game (round 8, 2026-11-14).

    python save_victories.py <save> [<save> ...]

CvInitCore::write (engine\\c2c\\Sources\\CvInitCore.cpp) stores them in the tagged save format of
CvTaggedSaveFormatWrapper.cpp as a dictionary entry (int -1, int id, int type, byte nameLen, name) for
"CvInitCore::m_iNumVictories" followed by its value entry (int id, int value), then the same for
"CvInitCore::m_abVictories" (int id, int count, count bytes).  The save's class map for victories
(int -3, int classType, int count, then count x (int len, chars)) gives their Type names in saved order.
Only reads the file.  The init core is at the start of the save and is not compressed.
"""
import struct, sys


def victories(path):
    d = open(path, 'rb').read()
    out = {'file': path}
    k = d.find(b'CvInitCore::m_iNumVictories')
    if k < 0:
        out['error'] = 'no CvInitCore::m_iNumVictories entry (not a tagged-format C2C save?)'
        return out
    name_len = d[k - 1]
    did = struct.unpack_from('<i', d, k - 9)[0]
    p = k + name_len
    vid, num = struct.unpack_from('<ii', d, p)
    assert vid == did, 'value entry does not follow the dictionary entry'
    out['count'] = num
    k2 = d.find(b'CvInitCore::m_abVictories', p)
    if k2 >= 0:
        did2 = struct.unpack_from('<i', d, k2 - 9)[0]
        p2 = k2 + d[k2 - 1]
        vid2, cnt = struct.unpack_from('<ii', d, p2)
        assert vid2 == did2
        out['switches'] = list(d[p2 + 8:p2 + 8 + cnt])
    # victory class map: find the first VICTORY_ type name and walk back to the -3 entry
    j = d.find(b'VICTORY_')
    names = []
    if j > 0:
        # walk back over the length prefix to the class-map header
        q = j - 4
        hdr = q - 12
        esc, ctype, n = struct.unpack_from('<iii', d, hdr)
        if esc == -3:
            r = q
            for _ in range(n):
                ln = struct.unpack_from('<i', d, r)[0]
                names.append(d[r + 4:r + 4 + ln].decode('latin-1'))
                r += 4 + ln
    out['types'] = names
    return out


def main():
    for p in sys.argv[1:]:
        o = victories(p)
        print(o['file'])
        if 'error' in o:
            print('   ' + o['error'])
            continue
        print('   saved victory count: %d' % o['count'])
        sw = o.get('switches', [])
        for i in range(max(len(sw), len(o['types']))):
            print('   %2d  %-22s %s' % (i, o['types'][i] if i < len(o['types']) else '?', ('ON' if sw[i] else 'off') if i < len(sw) else '-'))


if __name__ == '__main__':
    main()
