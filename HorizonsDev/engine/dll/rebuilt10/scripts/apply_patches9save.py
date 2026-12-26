# -*- coding: ascii -*-
"""Engine rebuilt9: smaller and faster saves ("save compaction", 2026-11-19).

Measured on the player's save of 2026-11-18 (Giant map, turn ~300, 1,704 units, 51 teams): the game writes 225 MB of
raw data per save, of which
  * 105 MB are seven values for EVERY unit combat class (1,098) of EVERY unit, nearly all zero   (CvUnit::write)
  *  75 MB are one specialist row + one commerce row for EVERY building (7,188) of EVERY team    (CvTeam::write)
  *   7 MB are the same kind of per-building / per-bonus commerce rows of the players            (CvPlayer::write)
  *   1 MB are per-bonus property rows of the cities                                             (CvCity::write)
Every element is a call into the exe's stream and is then deflated by the exe, so the pause grows with the data.

The change: each of these lists is written as a COUNT followed by only the rows that hold a value, each row led by
its index (class-remapped on load, like the lists that C2C already writes "condensed").  A row that is not in the save
keeps the value the object's reset() gave it, which is zero for all of them.

Old saves stay loadable: the count element is new, so a save without it leaves the count at -1 and the old dense
loop runs exactly as before.  A save written by this DLL is NOT loadable by an older DLL (it would miss the rows).

Apply after the rebuilt8 state (see content\\r10\\engine\\dll\\rebuilt8-rc3\\RECIPE.txt).

    python apply_patches9save.py --src=<copy>\\Sources            apply to a build copy
    python apply_patches9save.py --check --src=<copy>\\Sources    report only
"""
import io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = '--check' in sys.argv

TAG = 'Horizons save compaction (rebuilt9)'

UNIT_FIELDS = [
    ('m_iHealUnitCombatTypeVolume', 'healUnitCombatTypeVolume'),
    ('m_iHealUnitCombatTypeAdjacentVolume', 'healUnitCombatTypeAdjacentVolume'),
    ('m_iTrapImmunityUnitCombatCount', 'trapImmunityUnitCombatCount'),
    ('m_iTargetUnitCombatCount', 'targetUnitCombatCount'),
    ('m_iExtraTrapDisableUnitCombatType', 'extraTrapDisableUnitCombatType'),
    ('m_iExtraTrapAvoidanceUnitCombatType', 'extraTrapAvoidanceUnitCombatType'),
    ('m_iExtraTrapTriggerUnitCombatType', 'extraTrapTriggerUnitCombatType'),
]


def unit_write():
    cond = ' || '.join('info.%s != 0' % f for f, _ in UNIT_FIELDS)
    it = 'std::map<UnitCombatTypes, UnitCombatKeyedInfo>::const_iterator'
    out = ['// %s: a count, then only the unit combats that hold a value (was: seven' % TAG,
           '// values for every unit combat class of every unit - nearly all of them zero)',
           '{',
           '    const int iNumRowClasses = GC.getNumUnitCombatInfos();',
           '    int iNumTrapHealRows = 0;',
           '    for (%s itCount = m_unitCombatKeyedInfo.begin(); itCount != m_unitCombatKeyedInfo.end(); ++itCount)' % it,
           '    {',
           '        const UnitCombatKeyedInfo& info = itCount->second;',
           '        if ((int)itCount->first >= 0 && (int)itCount->first < iNumRowClasses',
           '            && (' + cond + '))',
           '        {',
           '            iNumTrapHealRows++;',
           '        }',
           '    }',
           '    WRAPPER_WRITE_DECORATED(wrapper, "CvUnit", iNumTrapHealRows, "iNumTrapHealUnitCombatRows");',
           '    for (%s itRow = m_unitCombatKeyedInfo.begin(); itRow != m_unitCombatKeyedInfo.end(); ++itRow)' % it,
           '    {',
           '        const UnitCombatKeyedInfo& info = itRow->second;',
           '        if ((int)itRow->first >= 0 && (int)itRow->first < iNumRowClasses',
           '            && (' + cond + '))',
           '        {',
           '            WRAPPER_WRITE_DECORATED(wrapper, "CvUnit", (int)itRow->first, "trapHealUnitCombat");']
    for f, name in UNIT_FIELDS:
        out.append('            WRAPPER_WRITE_DECORATED(wrapper, "CvUnit", (int)info.%s, "%s");' % (f, name))
    out += ['        }', '    }', '}']
    return out


def unit_read():
    out = ['// %s: new saves hold a count and one row per unit combat with a value;' % TAG,
           '// a save without the count (older DLL) leaves it at -1 and holds the dense list read below',
           'int iNumTrapHealRows = -1;',
           'WRAPPER_READ_DECORATED(wrapper, "CvUnit", &iNumTrapHealRows, "iNumTrapHealUnitCombatRows");',
           'for (int iTrapHealRow = 0; iTrapHealRow < iNumTrapHealRows; iTrapHealRow++)',
           '{',
           '    int iOldRowIndex = -1;',
           '    int aiRowValue[%d] = { %s };' % (len(UNIT_FIELDS), ', '.join('0' for _ in UNIT_FIELDS)),
           '    WRAPPER_READ_DECORATED(wrapper, "CvUnit", &iOldRowIndex, "trapHealUnitCombat");']
    for k, (f, name) in enumerate(UNIT_FIELDS):
        out.append('    WRAPPER_READ_DECORATED(wrapper, "CvUnit", &aiRowValue[%d], "%s");' % (k, name))
    out += ['    const int iNewRowIndex = (iOldRowIndex == -1 ? -1 : wrapper.getNewClassEnumValue(REMAPPED_CLASS_TYPE_COMBATINFOS, iOldRowIndex, true));',
            '    if (iNewRowIndex != -1)',
            '    {',
            '        UnitCombatKeyedInfo* info = findOrCreateUnitCombatKeyedInfo((UnitCombatTypes)iNewRowIndex);']
    for k, (f, name) in enumerate(UNIT_FIELDS):
        out.append('        info->%s = aiRowValue[%d];' % (f, k))
    out += ['    }', '}']
    return out


def rows_write(cls, count_expr, row_class, count_name, row_name, tests, writes, why):
    """tests: [(member, inner count expression)]; writes: macro lines that use the index iI."""
    out = ['// %s: a count, then only the rows that hold a value (was: %s)' % (TAG, why),
           '{',
           '    std::vector<int> aiValueRows;',
           '    for (int iRowScan = 0; iRowScan < %s; iRowScan++)' % count_expr,
           '    {',
           '        bool bRowHasValue = false;']
    for k, (member, n) in enumerate(tests):
        out += ['        for (int iRowScan%d = 0; !bRowHasValue && iRowScan%d < %s; iRowScan%d++)' % (k, k, n, k),
                '        {',
                '            bRowHasValue = (%s[iRowScan][iRowScan%d] != 0);' % (member, k),
                '        }']
    out += ['        if (bRowHasValue)',
            '        {',
            '            aiValueRows.push_back(iRowScan);',
            '        }',
            '    }',
            '    WRAPPER_WRITE_DECORATED(wrapper, "%s", (int)aiValueRows.size(), "%s");' % (cls, count_name),
            '    for (size_t iValueRow = 0; iValueRow < aiValueRows.size(); iValueRow++)',
            '    {',
            '        const int iI = aiValueRows[iValueRow];',
            '        WRAPPER_WRITE_CLASS_ENUM_DECORATED(wrapper, "%s", %s, iI, "%s");' % (cls, row_class, row_name)]
    out += ['        ' + w for w in writes]
    out += ['    }', '}']
    return out


def rows_read(cls, row_class, count_name, row_name, var, reads, skips):
    """reads / skips: macro lines that use the index iRowIndex."""
    out = ['// %s: new saves hold a count and only the rows with a value; a save' % TAG,
           '// without the count (older DLL) leaves it at -1 and holds the dense list read below',
           'int %s = -1;' % var,
           'WRAPPER_READ_DECORATED(wrapper, "%s", &%s, "%s");' % (cls, var, count_name),
           'for (int %sAt = 0; %sAt < %s; %sAt++)' % (var, var, var, var),
           '{',
           '    int iRowIndex = -1;',
           '    WRAPPER_READ_CLASS_ENUM_DECORATED_ALLOW_MISSING(wrapper, "%s", %s, &iRowIndex, "%s");' % (cls, row_class, row_name),
           '    if (iRowIndex != -1)',
           '    {']
    out += ['        ' + r for r in reads]
    out += ['    }', '    else', '    {', '        // the class no longer exists: consume its row']
    out += ['        ' + s for s in skips]
    out += ['    }', '}']
    return out


B = 'REMAPPED_CLASS_TYPE_BUILDINGS'
N = 'REMAPPED_CLASS_TYPE_BONUSES'
OLD_B = 'for (int i = 0; i < wrapper.getNumClassEnumValues(REMAPPED_CLASS_TYPE_BUILDINGS); ++i)'
OLD_N = 'for (int i = 0; i < wrapper.getNumClassEnumValues(REMAPPED_CLASS_TYPE_BONUSES); ++i)'


def player_set(member, row_class, count_expr, old_head, write_var, why):
    count_name = 'iNum' + member[5:] + 'Rows'          # m_ppiBuildingCommerceModifier -> iNumBuildingCommerceModifierRows
    row_name = member[5:] + 'Row'
    var = count_name
    w = ('write', 'CvPlayer.cpp',
         'WRAPPER_WRITE_ARRAY(wrapper, "CvPlayer", NUM_COMMERCE_TYPES, %s[i]);' % member,
         'for (int i = 0; i < %s; ++i)' % count_expr,
         rows_write('CvPlayer', count_expr, row_class, count_name, row_name, [(member, 'NUM_COMMERCE_TYPES')],
                    ['WRAPPER_WRITE_ARRAY(wrapper, "CvPlayer", NUM_COMMERCE_TYPES, %s[iI]);' % member], why))
    r = ('read', 'CvPlayer.cpp',
         'WRAPPER_READ_ARRAY(wrapper, "CvPlayer", NUM_COMMERCE_TYPES, %s[iI]);' % member,
         old_head, var,
         rows_read('CvPlayer', row_class, count_name, row_name, var,
                   ['WRAPPER_READ_ARRAY(wrapper, "CvPlayer", NUM_COMMERCE_TYPES, %s[iRowIndex]);' % member],
                   ['WRAPPER_SKIP_ELEMENT(wrapper, "CvPlayer", %s[iRowIndex], SAVE_VALUE_TYPE_INT_ARRAY);' % member]))
    return [w, r]


# ('write', file, anchor line, text the loop's "for" line starts with, new block)   - the whole loop is replaced
# ('read',  file, anchor line, text the loop's "for" line starts with, count variable, block put in front) - the old
#           loop stays and only runs when the count variable is negative (an older save)
OPS = [
    ('write', 'CvUnit.cpp',
     'WRAPPER_WRITE_DECORATED(wrapper, "CvUnit", info ? info->m_iHealUnitCombatTypeVolume : 0, "healUnitCombatTypeVolume");',
     'for (int iI = GC.getNumUnitCombatInfos() - 1; iI > -1; iI--)', unit_write()),
    ('read', 'CvUnit.cpp',
     'WRAPPER_READ_DECORATED(wrapper, "CvUnit", &g_paiTempHealUnitCombatTypeVolume[iI], "healUnitCombatTypeVolume");',
     'for (int iI = GC.getNumUnitCombatInfos() - 1; iI > -1; iI--)', 'iNumTrapHealRows', unit_read()),

    ('write', 'CvTeam.cpp',
     'WRAPPER_WRITE_CLASS_ARRAY(wrapper, "CvTeam", REMAPPED_CLASS_TYPE_SPECIALISTS, GC.getNumSpecialistInfos(), m_ppiBuildingSpecialistChange[iI]);',
     'for (int iI = 0; iI < GC.getNumBuildingInfos(); iI++)',
     rows_write('CvTeam', 'GC.getNumBuildingInfos()', B, 'iNumBuildingChangeRows', 'BuildingChangeRow',
                [('m_ppiBuildingSpecialistChange', 'GC.getNumSpecialistInfos()'),
                 ('m_ppiBuildingCommerceModifier', 'NUM_COMMERCE_TYPES')],
                ['WRAPPER_WRITE_CLASS_ARRAY(wrapper, "CvTeam", REMAPPED_CLASS_TYPE_SPECIALISTS, GC.getNumSpecialistInfos(), m_ppiBuildingSpecialistChange[iI]);',
                 'WRAPPER_WRITE_ARRAY(wrapper, "CvTeam", NUM_COMMERCE_TYPES, m_ppiBuildingCommerceModifier[iI]);'],
                'a specialist row and a commerce row for every building of every team')),
    ('read', 'CvTeam.cpp',
     'WRAPPER_READ_CLASS_ARRAY(wrapper, "CvTeam", REMAPPED_CLASS_TYPE_SPECIALISTS, GC.getNumSpecialistInfos(), m_ppiBuildingSpecialistChange[newIndex]);',
     OLD_B, 'iNumBuildingChangeRows',
     rows_read('CvTeam', B, 'iNumBuildingChangeRows', 'BuildingChangeRow', 'iNumBuildingChangeRows',
               ['WRAPPER_READ_CLASS_ARRAY(wrapper, "CvTeam", REMAPPED_CLASS_TYPE_SPECIALISTS, GC.getNumSpecialistInfos(), m_ppiBuildingSpecialistChange[iRowIndex]);',
                'WRAPPER_READ_ARRAY(wrapper, "CvTeam", NUM_COMMERCE_TYPES, m_ppiBuildingCommerceModifier[iRowIndex]);'],
               ['WRAPPER_SKIP_ELEMENT(wrapper, "CvTeam", m_ppiBuildingSpecialistChange[iRowIndex], SAVE_VALUE_TYPE_CLASS_INT_ARRAY);',
                'WRAPPER_SKIP_ELEMENT(wrapper, "CvTeam", m_ppiBuildingCommerceModifier[iRowIndex], SAVE_VALUE_TYPE_INT_ARRAY);'])),
]
OPS += player_set('m_ppiBuildingCommerceModifier', B, 'GC.getNumBuildingInfos()', OLD_B, None,
                  'a commerce row for every building of every player')
OPS += player_set('m_ppiBuildingCommerceChange', B, 'GC.getNumBuildingInfos()', OLD_B, None,
                  'a commerce row for every building of every player')
OPS += player_set('m_ppiBonusCommerceModifier', N, 'GC.getNumBonusInfos()', OLD_N, None,
                  'a commerce row for every bonus of every player')
OPS += [
    ('write', 'CvCity.cpp',
     'WRAPPER_WRITE_CLASS_ARRAY(wrapper, "CvCity", REMAPPED_CLASS_TYPE_PROPERTIES, GC.getNumPropertyInfos(), m_ppaaiExtraBonusAidModifier[iI]);',
     'for (int iI = 0; iI < GC.getNumBonusInfos(); iI++)',
     rows_write('CvCity', 'GC.getNumBonusInfos()', N, 'iNumExtraBonusAidModifierRows', 'ExtraBonusAidModifierRow',
                [('m_ppaaiExtraBonusAidModifier', 'GC.getNumPropertyInfos()')],
                ['WRAPPER_WRITE_CLASS_ARRAY(wrapper, "CvCity", REMAPPED_CLASS_TYPE_PROPERTIES, GC.getNumPropertyInfos(), m_ppaaiExtraBonusAidModifier[iI]);'],
                'a property row for every bonus of every city')),
    ('read', 'CvCity.cpp',
     'WRAPPER_READ_CLASS_ARRAY(wrapper, "CvCity", REMAPPED_CLASS_TYPE_PROPERTIES, GC.getNumPropertyInfos(), m_ppaaiExtraBonusAidModifier[iI]);',
     OLD_N, 'iNumExtraBonusAidModifierRows',
     rows_read('CvCity', N, 'iNumExtraBonusAidModifierRows', 'ExtraBonusAidModifierRow', 'iNumExtraBonusAidModifierRows',
               ['WRAPPER_READ_CLASS_ARRAY(wrapper, "CvCity", REMAPPED_CLASS_TYPE_PROPERTIES, GC.getNumPropertyInfos(), m_ppaaiExtraBonusAidModifier[iRowIndex]);'],
               ['WRAPPER_SKIP_ELEMENT(wrapper, "CvCity", m_ppaaiExtraBonusAidModifier[iRowIndex], SAVE_VALUE_TYPE_CLASS_INT_ARRAY);'])),
]


def tabs(line):
    n = 0
    while line.startswith('    ', n * 4):
        n += 1
    return '\t' * n + line[n * 4:]


def indent_of(line):
    return line[:len(line) - len(line.lstrip('\t '))]


def apply_op(op, lines):
    """Returns (status, new lines).  status: 'applied', 'already', or an error text."""
    kind, path, anchor, head = op[0], op[1], op[2], op[3]
    block = op[5] if kind == 'read' else op[4]
    # idempotence: the count element's name is unique to each op
    key = [l for l in block if '"iNum' in l][0].strip()
    if any(key in l for l in lines):
        return 'already', lines
    hits = [k for k, l in enumerate(lines) if l.strip() == anchor]
    if len(hits) != 1:
        return 'anchor line found %d times' % len(hits), lines
    at = hits[0]
    start = None
    for k in range(at, max(at - 12, -1), -1):
        if lines[k].strip().startswith(head):
            start = k
            break
    if start is None:
        return 'loop head not found above the anchor', lines
    ind = indent_of(lines[start])
    new = [ind + tabs(l) for l in block]
    if kind == 'read':
        var = op[4]
        old = lines[start]
        if old.strip() != head:
            return 'loop head has trailing text: %r' % old.strip(), lines
        # "for (int X = A; COND; STEP)" -> "for (int X = A; var < 0 && COND; STEP)"
        a, cond, step = old.split(';')
        guarded = '%s; %s < 0 &&%s;%s' % (a, var, cond, step)
        return 'applied', lines[:start] + new + [guarded] + lines[start + 1:]
    # write: replace the loop, from its "for" line to the closing brace at the same indentation
    if lines[start + 1].strip() != '{':
        return 'loop body does not open on the next line', lines
    end = None
    for k in range(start + 2, min(start + 40, len(lines))):
        if lines[k] == ind + '}':
            end = k
            break
    if end is None or end < at:
        return 'loop end not found', lines
    return 'applied', lines[:start] + new + lines[end + 1:]


def main():
    src = os.path.normpath(os.path.join(HERE, 'c2c', 'Sources'))
    for a in sys.argv[1:]:
        if a.startswith('--src='):
            src = a[6:]
    texts = {}
    bad = 0
    for op in OPS:
        path = op[1]
        if path not in texts:
            raw = io.open(os.path.join(src, path), encoding='latin-1', newline='').read()
            nl = '\r\n' if '\r\n' in raw else '\n'
            texts[path] = [raw.split(nl), nl, False]
        status, lines = apply_op(op, texts[path][0])
        name = '%s %s: %s' % (op[0], path, op[2][:86])
        if status == 'applied':
            texts[path][0] = lines
            texts[path][2] = True
            print(('applicable      : ' if CHECK else 'applied         : ') + name)
        elif status == 'already':
            print('applied already : ' + name)
        else:
            print('!!! NOT APPLICABLE (%s): %s' % (status, name))
            bad += 1
    if bad:
        raise SystemExit('%d patch(es) not applicable - nothing written' % bad)
    if not CHECK:
        for path, (lines, nl, changed) in texts.items():
            if changed:
                io.open(os.path.join(src, path), 'w', encoding='latin-1', newline='').write(nl.join(lines))
                print('written         : ' + path)


if __name__ == '__main__':
    main()
