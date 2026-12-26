"""Extract the lists that save compaction (rebuilt9) changed from a C2C save, in either format, as comparable data.

    python -I save_rows.py <save> <out.json>
    python -I save_rows.py --cmp <a.json> <b.json>

For every CvUnit / CvTeam / CvPlayer / CvCity object the non-zero rows are collected:
  unit   : unit-combat index -> the seven trap / heal values          (dense list in old saves, rows in new ones)
  team   : building index -> (specialist row, commerce row)
  player : building index -> commerce modifier row, -> commerce change row; bonus index -> commerce modifier row
  city   : bonus index -> property row
Indexes are the save's own class indexes (both saves come from the same assets, so they agree).
Read only.
"""
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2csave  # noqa: E402

UNIT7 = ['CvUnit::healUnitCombatTypeVolume', 'CvUnit::healUnitCombatTypeAdjacentVolume',
         'CvUnit::trapImmunityUnitCombatCount', 'CvUnit::targetUnitCombatCount',
         'CvUnit::extraTrapDisableUnitCombatType', 'CvUnit::extraTrapAvoidanceUnitCombatType',
         'CvUnit::extraTrapTriggerUnitCombatType']

# (class object name, count element, row element, [array elements of a row])
ROWSETS = {
    'CvTeam::write': [('CvTeam::iNumBuildingChangeRows', 'CvTeam::BuildingChangeRow',
                       ['CvTeam::m_ppiBuildingSpecialistChange[]', 'CvTeam::m_ppiBuildingCommerceModifier[]'])],
    'CvPlayer::write': [('CvPlayer::iNumBuildingCommerceModifierRows', 'CvPlayer::BuildingCommerceModifierRow',
                         ['CvPlayer::m_ppiBuildingCommerceModifier[]']),
                        ('CvPlayer::iNumBuildingCommerceChangeRows', 'CvPlayer::BuildingCommerceChangeRow',
                         ['CvPlayer::m_ppiBuildingCommerceChange[]']),
                        ('CvPlayer::iNumBonusCommerceModifierRows', 'CvPlayer::BonusCommerceModifierRow',
                         ['CvPlayer::m_ppiBonusCommerceModifier[]'])],
    'CvCity::write': [('CvCity::iNumExtraBonusAidModifierRows', 'CvCity::ExtraBonusAidModifierRow',
                       ['CvCity::m_ppaaiExtraBonusAidModifier[]'])],
}


def all_names(path, raw):
    names = c2csave.shell_names(path)
    for m in c2csave.DICT_RX.finditer(raw):
        ident = struct.unpack('<i', m.group(1))[0]
        nlen = m.group(3)[0]
        if 0 <= ident < 100000 and nlen <= len(m.group(4)) and m.group(2)[0] <= 36:
            names.setdefault(ident, (m.group(4)[:nlen].decode('latin-1'), m.group(2)[0]))
    return names


def objects(raw, cls):
    """Byte ranges of the top-most objects of a class (start of the first element .. matching end delimiter)."""
    key = b'\xfe\xff\xff\xff\x01' + bytes([len(cls)]) + cls.encode()
    delim = re.compile(b'\xfe\xff\xff\xff([\x00\x01])(.)', re.S)
    out = []
    pos = 0
    while True:
        at = raw.find(key, pos)
        if at < 0:
            break
        depth = 1
        p = at + len(key)
        end = None
        for m in delim.finditer(raw, p):
            if m.group(1) == b'\x01':
                nlen = m.group(2)[0]
                nm = raw[m.start() + 6:m.start() + 6 + nlen]
                if nlen >= 4 and all(32 <= c < 127 for c in nm):
                    depth += 1
            elif m.group(2) == b'\x00':
                depth -= 1
                if depth == 0:
                    end = m.start()
                    break
        if end is None:
            end = len(raw)
        out.append((at + len(key), end))
        pos = end
    return out


def elements(raw, start, end, names):
    """(name, type, payload offset, size) of the elements DIRECTLY inside one object (nested objects are skipped)."""
    u32 = struct.Struct('<i').unpack_from
    pos = start
    depth = 0
    stuck = 0
    while pos < end - 3:
        ident = u32(raw, pos)[0]
        if ident == -1:
            nlen = raw[pos + 12]
            pos += 13 + nlen
            continue
        if ident == -2:
            if raw[pos + 4] == 1:
                depth += 1
            else:
                depth -= 1
            pos += 6 + raw[pos + 5]
            continue
        if ident in names:
            name, t = names[ident]
            p = pos + 4
            if t in c2csave.FIXED:
                p += c2csave.FIXED[t]
            elif t in c2csave.ARRAY:
                p += 4 + u32(raw, p)[0] * c2csave.ARRAY[t]
            elif t in (27, 28):
                p += 4 + max(0, u32(raw, p)[0])      # -1 = a null pointer in a packed part (engine rebuilt10)
            elif t in (26, 29):
                p += 4 + 2 * max(0, u32(raw, p)[0])
            elif t == 32:
                p += 8
            elif t == 33:
                p += 8 + 4 * u32(raw, p + 4)[0]
            elif t == 34:
                p += 8 + u32(raw, p + 4)[0]
            elif t == 36:
                p += 8 + 8 * u32(raw, p + 4)[0]
            elif t == 35:
                cnt = u32(raw, p + 4)[0]
                p4 = p + 8 + 4 * cnt
                p2 = p + 8 + 2 * cnt
                n4 = u32(raw, p4)[0] if p4 < end - 3 else -9
                p = p4 if (n4 in names or n4 in (-1, -2)) else p2
            else:
                p = None
            if p is not None and pos < p <= end:
                if depth == 0:
                    yield name, t, pos + 4, p - pos - 4
                pos = p
                continue
        stuck += 1
        pos += 1
    elements.stuck += stuck


elements.stuck = 0


def ints(raw, off, size, t):
    if t in (33, 34, 36):          # class arrays: class type, count, values
        cnt = struct.unpack_from('<i', raw, off + 4)[0]
        if t == 33:
            return list(struct.unpack_from('<%di' % cnt, raw, off + 8))
        return list(raw[off + 8:off + 8 + cnt])
    cnt = struct.unpack_from('<i', raw, off)[0]
    return list(struct.unpack_from('<%di' % cnt, raw, off + 4))


def extract(path):
    raw = c2csave.raw_body(path)
    names = all_names(path, raw)
    out = {'units': {}, 'rows': {}, 'counts': {}}
    # units
    u32 = struct.Struct('<i').unpack_from
    units = objects(raw, 'CvUnit::write')
    out['counts']['CvUnit::write'] = len(units)
    fmt_new = 0
    for start, end in units:
        ident = owner = None
        dense = dict((n, []) for n in UNIT7)
        rows = {}
        cur = None
        has_count = False
        for name, t, off, size in elements(raw, start, end, names):
            if name == 'CvUnit::m_iID':
                ident = u32(raw, off)[0]
            elif name == 'CvUnit::m_eOwner':
                owner = struct.unpack_from('<b', raw, off)[0] if size == 1 else u32(raw, off)[0]
            elif name == 'CvUnit::iNumTrapHealUnitCombatRows':
                has_count = True
            elif name == 'CvUnit::trapHealUnitCombat':
                cur = u32(raw, off)[0]
                rows[cur] = []
            elif name in dense:
                if has_count:
                    rows[cur].append(u32(raw, off)[0])
                else:
                    dense[name].append(u32(raw, off)[0])
        if has_count:
            fmt_new += 1
            got = dict((k, v) for k, v in rows.items() if any(v))
        else:
            n = len(dense[UNIT7[0]])
            got = {}
            for k in range(n):
                vals = [dense[nm][k] if k < len(dense[nm]) else None for nm in UNIT7]
                if any(vals):
                    got[n - 1 - k] = vals          # the dense list runs from the last unit combat down to 0
        key = '%s/%s' % (owner, ident)
        if key in out['units']:
            key += '#%d' % start
        out['units'][key] = dict((str(k), v) for k, v in sorted(got.items()))
    out['counts']['units in the new format'] = fmt_new
    # row sets
    for cls, sets in ROWSETS.items():
        objs = objects(raw, cls)
        out['counts'][cls] = len(objs)
        for n_obj, (start, end) in enumerate(objs):
            per = {}
            for count_name, row_name, arrays in sets:
                per[row_name] = {}
            seen = dict((a, 0) for _, _, arrs in sets for a in arrs)
            counted = set()
            cur = {}
            for name, t, off, size in elements(raw, start, end, names):
                for count_name, row_name, arrays in sets:
                    if name == count_name:
                        counted.add(row_name)
                    elif name == row_name:
                        cur[row_name] = u32(raw, off + 4)[0]          # class enum: class type, value
                        per[row_name].setdefault(str(cur[row_name]), {})
                    elif name in arrays:
                        vals = ints(raw, off, size, t)
                        if row_name in counted:
                            # a count but no row index before the array = the walker lost its place in something
                            # it cannot read and re-synchronised on a chance match: not a row
                            if row_name in cur:
                                per[row_name][str(cur[row_name])][name] = vals
                            else:
                                out['counts']['chance matches ignored'] = out['counts'].get('chance matches ignored', 0) + 1
                        else:
                            k = seen[name]
                            seen[name] += 1
                            if any(vals):
                                per[row_name].setdefault(str(k), {})[name] = vals
            # normalise: drop all-zero arrays and empty rows
            for row_name in per:
                clean = {}
                for k, d in per[row_name].items():
                    d2 = dict((a, v) for a, v in d.items() if any(v))
                    if d2:
                        clean[k] = d2
                per[row_name] = clean
            per['_format'] = 'rows' if counted else 'dense'
            out['rows']['%s #%d' % (cls, n_obj)] = per
    out['counts']['bytes skipped while reading'] = elements.stuck
    out['counts']['raw bytes'] = len(raw)
    return out


def compare(a, b):
    A = json.load(open(a))
    B = json.load(open(b))
    print('A: %s' % json.dumps(A['counts'], sort_keys=True))
    print('B: %s' % json.dumps(B['counts'], sort_keys=True))
    bad = 0
    ua, ub = A['units'], B['units']
    if set(ua) != set(ub):
        print('!!! unit keys differ: only A %d, only B %d' % (len(set(ua) - set(ub)), len(set(ub) - set(ua))))
        bad += 1
    nz = 0
    for k in sorted(set(ua) & set(ub)):
        if ua[k] != ub[k]:
            bad += 1
            if bad < 8:
                print('!!! unit %s differs: %s | %s' % (k, ua[k], ub[k]))
        if ua[k]:
            nz += 1
    print('units compared %d, with values %d' % (len(set(ua) & set(ub)), nz))
    ra, rb = A['rows'], B['rows']
    if set(ra) != set(rb):
        print('!!! object keys differ')
        bad += 1
    rows = 0
    for k in sorted(set(ra) & set(rb)):
        for row_name in ra[k]:
            if row_name == '_format':
                continue
            rows += len(ra[k][row_name])
            if ra[k][row_name] != rb[k].get(row_name):
                bad += 1
                if bad < 8:
                    da, db = ra[k][row_name], rb[k].get(row_name) or {}
                    only_a = sorted(set(da) - set(db))[:5]
                    only_b = sorted(set(db) - set(da))[:5]
                    print('!!! %s %s differs: rows %d | %d, only A %s, only B %s' % (k, row_name, len(da), len(db), only_a, only_b))
    fa = sorted(set(v['_format'] for v in ra.values()))
    fb = sorted(set(v['_format'] for v in rb.values()))
    print('objects compared %d, rows with values %d; formats A %s, B %s' % (len(set(ra) & set(rb)), rows, fa, fb))
    print('RESULT: %s' % ('EQUAL' if not bad else '%d DIFFERENCES' % bad))
    return bad


if __name__ == '__main__':
    if sys.argv[1] == '--cmp':
        sys.exit(1 if compare(sys.argv[2], sys.argv[3]) else 0)
    data = extract(sys.argv[1])
    json.dump(data, open(sys.argv[2], 'w'))
    print(json.dumps(data['counts'], sort_keys=True))
    print('units with values: %d; rows: %s' % (
        sum(1 for v in data['units'].values() if v),
        dict((k, sum(len(r) for n, r in v.items() if n != '_format')) for k, v in list(data['rows'].items())[:4])))
