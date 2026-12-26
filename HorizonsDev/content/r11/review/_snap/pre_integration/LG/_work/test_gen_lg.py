# -*- coding: utf-8 -*-
"""Test of gen_lg.py's readers with zero, one, two and three story files and with a prospect table (fixtures in a
scratch folder; the real staging is never touched).   python staging/LG/_work/test_gen_lg.py <scratch dir>
-> _work/test_gen_lg.txt"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import gen_lg as GL

OUT = []
FAIL = []


def check(name, ok, detail=''):
    OUT.append('%s  %s%s' % ('PASS' if ok else 'FAIL', name, '' if ok else '   [%s]' % detail))
    if not ok:
        FAIL.append(name)


def stories_tsv(path, batch, ranks):
    rows = ['trigger\tera\trank\tthread\ttech']
    for era in range(1, 11):
        for r in ranks:
            rows.append('EVENTTRIGGER_HZ_%s_E%02d_T%d\t%02d\t%d\tRW\tTECH_X' % (batch, era, r, era, r))
    open(path, 'w', encoding='utf-8').write('\n'.join(rows) + '\n')


def trig_xml(path, batch, bad=None):
    L = ['<Civ4EventTriggerInfos xmlns="x-schema:C2C_CIV4EventSchema.xml"><EventTriggerInfos>']
    for era in range(1, 11):
        for r in (0, 1):
            t = 'EVENTTRIGGER_HZ_%s_E%02d_T%d' % (batch, era, r)
            hook = 'hzGrandeurStoryTurn'
            if t == bad:
                hook = 'hzSomethingElse'
            L.append('<EventTriggerInfo><Type>%s</Type><iWeight>-1</iWeight><PythonCanDo>%s</PythonCanDo>'
                     '</EventTriggerInfo>' % (t, hook))
    L.append('<!-- <EventTriggerInfo><Type>EVENTTRIGGER_HZ_%s_E01_COMMENTED</Type></EventTriggerInfo> -->' % batch)
    L.append('</EventTriggerInfos></Civ4EventTriggerInfos>')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write('\n'.join(L))


def run(stg):
    GL.STAGING = stg
    del GL.REPORT[:]
    del GL.PROBLEMS[:]
    s = GL.stories()
    p = GL.prospect()
    return s, p, list(GL.REPORT), list(GL.PROBLEMS)


def main(scratch):
    stg = os.path.join(scratch, 'genlg_staging')
    if os.path.isdir(stg):
        shutil.rmtree(stg)
    os.makedirs(stg)
    s, p, rep, prob = run(stg)
    check('none of the files: 0 stories, empty prospect table, no problem, the report says so',
          s == {} and p == [] and not prob and 'stories: 0 of the three files present (none), 0 stories in the table' in rep,
          rep)
    os.makedirs(os.path.join(stg, 'EA'))
    stories_tsv(os.path.join(stg, 'EA', 'stories_EA.tsv'), 'EA', (0, 1))
    s, p, rep, prob = run(stg)
    check('EA only: 20 stories, ranks 0 / 1, "1 of the three files present (EA)"', len(s) == 20 and not prob and
          set(r for e, r in s.values()) == set([0, 1]) and any('1 of the three files present (EA)' in l for l in rep), rep)
    os.makedirs(os.path.join(stg, 'EB'))
    stories_tsv(os.path.join(stg, 'EB', 'stories_EB.tsv'), 'EB', (0, 1))       # written as 0 / 1: moved to 2 / 3
    s, p, rep, prob = run(stg)
    check('EA + EB (EB wrote ranks 0 / 1): 40 stories, EB moved to its ranks 2 / 3', len(s) == 40 and not prob and
          s['EVENTTRIGGER_HZ_EB_E05_T1'] == (5, 3), str(prob))
    os.makedirs(os.path.join(stg, 'EC'))
    stories_tsv(os.path.join(stg, 'EC', 'stories_EC.tsv'), 'EC', (4, 5))
    s, p, rep, prob = run(stg)
    eras = {}
    for e, r in s.values():
        eras.setdefault(e, set()).add(r)
    check('all three: 60 stories, every era 1-10 holds ranks 0-5 exactly once', len(s) == 60 and not prob and
          all(eras[e] == set(range(6)) for e in range(1, 11)), str(prob))
    # a staged trigger file: the rows are checked against it (comments ignored)
    trig_xml(os.path.join(stg, 'EA', 'Modules', 'Horizons', 'Horizons_EA_CIV4EventTriggerInfos.xml'), 'EA',
             bad='EVENTTRIGGER_HZ_EA_E03_T1')
    s, p, rep, prob = run(stg)
    check('a staged trigger with another PythonCanDo is a PROBLEM', len(prob) == 1 and 'E03_T1' in prob[0], str(prob))
    # a wrong rank and a duplicate slot
    stories_tsv(os.path.join(stg, 'EC', 'stories_EC.tsv'), 'EC', (2, 5))
    s, p, rep, prob = run(stg)
    check('EC with rank 2 (EB\'s): PROBLEM per row, the rows are left out', len([x for x in prob if 'owns ranks 4 and 5'
                                                                                 in x]) == 10, str(prob[:2]))
    # the prospect table
    os.makedirs(os.path.join(stg, 'WM', 'Modules', 'Horizons'))
    open(os.path.join(stg, 'WM', 'prospect_WM.tsv'), 'w').write(
        'type\tfirst\tnote\nBONUS_HZ_A\thuman\t\nBONUS_HZ_B\t\t\nBONUS_HZ_C\tnone\t\nBONUS_HZ_D\tsomewhere\t\n'
        'BONUS_HZ_E\thuman\t\n')
    s, p, rep, prob = run(stg)
    check('prospect_WM.tsv (column "first") without staged bonus XML: rows taken (empty = none), a bad rule is a '
          'PROBLEM', p == [('BONUS_HZ_A', 'human'), ('BONUS_HZ_B', 'none'), ('BONUS_HZ_C', 'none'),
                           ('BONUS_HZ_E', 'human')] and [x for x in prob if 'somewhere' in x], str(p))
    open(os.path.join(stg, 'WM', 'prospect_WM.tsv'), 'w').write(
        'type\tname\tspread\tfirst_copy_guarantee\tguarantee_ground\n'
        'BONUS_HZ_A\tA\tone copy first on each land area\tyes, where honest: only if such ground exists\tx\n'
        'BONUS_HZ_B\tB\tone copy first on each water body\tno\tx\nBONUS_HZ_C\tC\t-\tyes\tx\n')
    s, p, rep, prob = run(stg)
    check('WM\'s own format (column first_copy_guarantee): "yes ..." = human, anything else = none',
          p == [('BONUS_HZ_A', 'human'), ('BONUS_HZ_B', 'none'), ('BONUS_HZ_C', 'human')] and
          not [x for x in prob if x.startswith('prospect')], str(p))
    open(os.path.join(stg, 'WM', 'Modules', 'Horizons', 'Horizons_WM_CIV4BonusInfos.xml'), 'w').write(
        '<Civ4BonusInfos><BonusInfos><BonusInfo><Type>BONUS_HZ_A</Type><iPlacementOrder>9</iPlacementOrder></BonusInfo>'
        '<BonusInfo><Type>BONUS_HZ_B</Type><iPlacementOrder>-1</iPlacementOrder></BonusInfo></BonusInfos></Civ4BonusInfos>')
    s, p, rep, prob = run(stg)
    check('with WM\'s bonus XML: a Type it lacks is left out, a non-map resource is a PROBLEM',
          ('BONUS_HZ_A', 'human') in p and not [x for x in p if x[0] == 'BONUS_HZ_C'] and
          [x for x in prob if 'BONUS_HZ_B' in x and 'iPlacementOrder' in x], str(prob))
    # the data module written from such tables loads and holds them
    txt = GL.data_py([('BUILDING_X', 'the Kiln', 11, 'RK')], s, p)
    ns = {}
    exec(compile(txt, 'HzGrandeurData', 'exec'), ns)
    check('the data module written from them loads: CAPSTONES, STORIES, PROSPECT', ns['CAPSTONES'] ==
          (('BUILDING_X', 'TXT_KEY_HZ_LG_THREAD_KILN', 11),) and ns['STORIES'] == s and ns['PROSPECT'] == tuple(p))
    shutil.rmtree(stg)
    OUT.append('RESULT: %d checks, %d failed' % (len(OUT), len(FAIL)))
    text = '\n'.join(OUT) + '\n'
    open(os.path.join(HERE, 'test_gen_lg.txt'), 'w', encoding='utf-8').write(text)
    sys.stdout.write(text)
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
