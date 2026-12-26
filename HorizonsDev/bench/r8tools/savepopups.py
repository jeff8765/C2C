# Round 8 bench owner: read the popups a C2C save holds for player 0 (the human), without starting the game.
#   python savepopups.py <save> [...]
# Format (READ): after the uncompressed init core the game part is ONE zlib stream cut into chunks of
# [int length][length bytes] (64 KB each); inflated, it is the tagged format of CvTaggedSaveFormatWrapper.cpp
# (dictionary entry: int -1, int id, int type, byte nameLen, name; value entry: int id, value - see
# engine\save_victories.py).  CvPlayer::write (engine\c2c\Sources\CvPlayer.cpp 20126-20153) writes for every player
# "CvPlayer::numPopups" = popups on screen + popups queued (only a HUMAN player queues any: CvPlayer::addPopup 15410),
# followed by the raw CvPopupInfo records (CvPopupInfo.cpp 224-247: data1, data2, data3, flags, option1, option2,
# button popup type, text, python callbacks, module, python buttons).  Player 0 is written first, so the first
# "numPopups" entry is player 0's.
import struct, sys, zlib

TYPES = ('TEXT MAIN_MENU CONFIRM_MENU DECLAREWARMOVE CONFIRMCOMMAND LOADUNIT LEADUNIT DOESPIONAGE DOESPIONAGE_TARGET '
         'CHOOSETECH RAZECITY DISBANDCITY CHOOSEPRODUCTION CHANGECIVIC CHANGERELIGION CHOOSEELECTION DIPLOVOTE ALARM '
         'DEAL_CANCELED PYTHON PYTHON_SCREEN DETAILS ADMIN ADMIN_PASSWORD EXTENDED_GAME DIPLOMACY ADDBUDDY '
         'FORCED_DISCONNECT PITBOSS_DISCONNECT KICKED VASSAL_DEMAND_TRIBUTE VASSAL_GRANT_TRIBUTE EVENT FREE_COLONY LAUNCH '
         'FOUND_RELIGION SELECT_UNIT SELECT_DISCOVERY_TECH GET_SAVE_FORMAT MODIFIER_RECALCULATION NAME_LIST CHOOSE_TRAIT '
         'CHOOSE_TRAIT_NEGATIVE GOTO_CITY CHOOSE_MERGE_UNIT CONFIRM_SPLIT_UNIT IMPROVEMENT_UPGRADE_OPTIONS CHOOSE_BUILDUP '
         'CHOOSE_ARREST_UNIT CONFIRM_AMBUSH').split()


def game_part(d):
    k = d.rfind(b'CvInitCore::')
    j = d.find(b'x\x9c', k) - 4
    parts = []
    p = j
    while p + 4 <= len(d):
        n = struct.unpack_from('<i', d, p)[0]
        if n <= 0 or p + 4 + n > len(d):
            break
        parts.append(d[p + 4:p + 4 + n])
        p += 4 + n
    return zlib.decompressobj().decompress(b''.join(parts))


class Rd:
    def __init__(self, b, p):
        self.b, self.p = b, p

    def i(self):
        v = struct.unpack_from('<i', self.b, self.p)[0]
        self.p += 4
        return v

    def bo(self):
        v = self.b[self.p]
        self.p += 1
        return v

    def ws(self):
        n = self.i()
        s = self.b[self.p:self.p + 2 * n].decode('utf-16-le', 'replace')
        self.p += 2 * n
        return s

    def s(self):
        n = self.i()
        s = self.b[self.p:self.p + n].decode('latin-1', 'replace')
        self.p += n
        return s


def class_map(d, first_name):
    """the save's class map (int -3, int classType, int count, count x (int len, chars)) that holds first_name"""
    j = d.find(first_name)
    while j > 0:
        # walk back from the first entry of the map to its header
        q = j - 4
        hdr = q - 12
        esc, ctype, n = struct.unpack_from('<iii', d, hdr)
        if esc == -3:
            names = []
            r = q
            for _ in range(n):
                ln = struct.unpack_from('<i', d, r)[0]
                names.append(d[r + 4:r + 4 + ln].decode('latin-1'))
                r += 4 + ln
            return ctype, names
        j = d.find(first_name, j + 1)
    return None, []


def event_triggers(d, blob, ids):
    """{triggered-data id: (trigger Type, turn)} from the EventTriggeredData records (CvStructs.cpp 83-: tagged
    m_iId, then m_eTrigger as a class enum (int id, int class type, int value), then m_iTurn)"""
    k = blob.find(b'EventTriggeredData::m_iId')
    k2 = blob.find(b'EventTriggeredData::m_eTrigger')
    k3 = blob.find(b'EventTriggeredData::m_iTurn')
    if min(k, k2, k3) < 0:
        return {}
    idA = struct.unpack_from('<i', blob, k - 9)[0]
    idB = struct.unpack_from('<i', blob, k2 - 9)[0]
    idC = struct.unpack_from('<i', blob, k3 - 9)[0]
    j = d.find(b'\x00EVENTTRIGGER_')
    ctype, names = class_map(d, d[j + 1:j + 14]) if j > 0 else (None, [])
    out = {}
    for x in ids:
        p = blob.find(struct.pack('<ii', idA, x))
        while p >= 0:
            q = p + 8
            # the next entry may be the dictionary entry of m_eTrigger (first record only)
            if struct.unpack_from('<i', blob, q)[0] == -1:
                q = blob.find(b'EventTriggeredData::m_eTrigger', q) + len('EventTriggeredData::m_eTrigger')
            vid, ct, val = struct.unpack_from('<iii', blob, q)
            if vid == idB:
                q += 12
                if struct.unpack_from('<i', blob, q)[0] == -1:
                    q = blob.find(b'EventTriggeredData::m_iTurn', q) + len('EventTriggeredData::m_iTurn')
                tid, turn = struct.unpack_from('<ii', blob, q)
                nm = names[val] if ct == ctype and 0 <= val < len(names) else 'class %d #%d' % (ct, val)
                out[x] = (nm, turn if tid == idC else None)
                break
            p = blob.find(struct.pack('<ii', idA, x), p + 1)
    return out


def popups(path):
    d0 = open(path, 'rb').read()
    blob = game_part(d0)
    nm = b'CvPlayer::numPopups'
    k = blob.find(nm)
    if k < 0:
        return None, []
    did = struct.unpack_from('<i', blob, k - 9)[0]
    r = Rd(blob, k + len(nm))
    vid = r.i()
    assert vid == did, 'value entry does not follow the dictionary entry'
    n = r.i()
    out = []
    for _ in range(n):
        d1, d2, d3, fl = r.i(), r.i(), r.i(), r.i()
        o1, o2 = r.bo(), r.bo()
        t = r.i()
        text = r.ws()
        foc, clk, mod = r.s(), r.s(), r.s()
        nb = r.i()
        for _ in range(nb):
            r.ws()
            r.s()
        out.append([TYPES[t] if 0 <= t < len(TYPES) else str(t), d1, d2, d3, text[:60], clk or foc or mod])
    ev = event_triggers(d0, blob, [o[1] for o in out if o[0] == 'EVENT'])
    for o in out:
        if o[0] == 'EVENT' and o[1] in ev:
            o[4] = '%s (turn %s)' % ev[o[1]]
    return n, [tuple(o) for o in out]


def main():
    for path in sys.argv[1:]:
        n, out = popups(path)
        print('%s: player 0 holds %s popups' % (path, n))
        by = {}
        for o in out:
            by[o[0]] = by.get(o[0], 0) + 1
        print('  by type: %s' % sorted(by.items(), key=lambda x: -x[1]))
        for o in out[:80]:
            print('   %-22s data %d / %d / %d  %r %s' % o)


if __name__ == '__main__':
    main()
