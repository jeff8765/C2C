"""Round 17 Stage B (r17-tools, 2026-12-19), DECISIONS_R17 6: the engine records name the DLL in use.

rebuilt21 went into the game on 2026-12-14 (the engine performance round) by a plain switch, so backups/r10_engine.json
and backups/r12_engine.json still say rebuilt20, and "python tools/integrate.py check --dll rebuilt21" exits 1 with
"round 10: the DLL in use is rebuilt21, the round-10 record says rebuilt20". This writes into both records what
"integrate.py engine use rebuilt21" writes there (est['dll'] = the variant; Act I's record follows, round 13's rule)
WITHOUT switching any DLL (the game's files are not touched): only the 'dll' field changes, 'before' / 'before_sha1'
stay (removing round 10 / Act I still puts the DLL before them back), and round 10's dll_history gets one line.

    python -B settle_engine_r17.py check            what would change (exit 1 when a record is behind)
    python -B settle_engine_r17.py apply --stage-b  backups <record>.bak_r17 first, then writes
    python -B settle_engine_r17.py revert           puts the .bak_r17 copies back
Refuses unless the DLL in use identifies as WANT (tools/strata_unit.dll_in_use).
"""
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
MOD = os.path.dirname(HZ)
WANT = 'rebuilt21'
WHY = ('the engine performance round of 2026-12-14 (13 items, off-switch HZ_PERF21_OFF); put in by a plain switch, '
       'the record settled by round 17 Stage B (DECISIONS_R17 6)')
RECS = [os.path.join(HZ, 'backups', 'r10_engine.json'), os.path.join(HZ, 'backups', 'r12_engine.json')]


def in_use():
    sys.path.insert(0, os.path.join(HZ, 'tools'))
    import strata_unit as SU
    return SU.dll_in_use(MOD)


def main(argv):
    cmd = argv[0] if argv else ''
    if cmd == 'revert':
        n = 0
        for p in RECS:
            if os.path.isfile(p + '.bak_r17'):
                shutil.copy2(p + '.bak_r17', p)
                os.remove(p + '.bak_r17')
                print('put back ' + p)
                n += 1
        print('%d record(s) put back' % n)
        return 0
    if cmd not in ('check', 'apply'):
        print(__doc__)
        return 2
    cur, h = in_use()
    print('DLL in use: %s (sha1 %s)' % (cur, h))
    if cur != WANT:
        print('REFUSED: the DLL in use is %s, not %s - nothing changed' % (cur, WANT))
        return 1
    behind = []
    for p in RECS:
        st = json.load(open(p, encoding='utf-8'))
        print('%s: dll %s (before %s)' % (os.path.basename(p), st.get('dll'), st.get('before')))
        if st.get('dll') != WANT:
            behind.append((p, st))
    if cmd == 'check':
        print('%d record(s) behind' % len(behind))
        return 1 if behind else 0
    if '--stage-b' not in argv:
        print('apply needs --stage-b')
        return 2
    for p, st in behind:
        if os.path.exists(p + '.bak_r17'):
            print('REFUSED: %s exists - revert first' % (p + '.bak_r17'))
            return 1
    for p, st in behind:
        shutil.copy2(p, p + '.bak_r17')
        old = st.get('dll')
        st['dll'] = WANT
        if 'dll_history' in st:
            st['dll_history'].append({'dll': WANT, 'since': '2026-12-14', 'why': WHY + ' (record said %s)' % old})
        with open(p + '.tmp', 'w', encoding='utf-8') as f:
            json.dump(st, f, indent=1)
        os.replace(p + '.tmp', p)
        print('%s: dll %s -> %s (backup %s)' % (os.path.basename(p), old, WANT, os.path.basename(p) + '.bak_r17'))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
