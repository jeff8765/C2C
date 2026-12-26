"""Round 14's hooks in tools/assemble.py (r14-tools, Stage B proper, 2026-12-06). Refuses when the marker is present.
Backup: tools/assemble.py.bak_r14."""
import os

HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
P = os.path.join(HZ, 'tools', 'assemble.py')
MARK = 'WEAVE_R14 = '

EDITS = [
    ("""                             [--no-r13 | --r13-acts=I,II,III]     (round 13: which acts; DT goes with any of them;
                                                                   with DM the map is v4 and must not be named otherwise)
""",
     """                             [--no-r13 | --r13-acts=I,II,III]     (round 13: which acts; DT goes with any of them;
                                                                   with DM the map is v4 and must not be named otherwise)
                             [--no-r14]                           (round 14: the whole round or nothing)

Round 14 "Cavalcade" (r14-tools, Stage B proper, 2026-12-06; content/r14/INSTALL_R14.md): when the round-14 unit is
staged (the mirror HZ/staging/<B> of content/r14/staging, tools/hz_r14.py) and not --no-r14: the weave is round 14's
(content/r14/weave/techweave.py emit + verify; the FIFTH generation of the tech unit, round 12's emit is not run), the
41 batches are validated TOGETHER by content/r14/tools/validate_r14.py on the authors' tree (the mirror is byte-checked
by gather), the art pack takes the round-14 pictures (art/build_art.py, --no-r14 otherwise).
"""),
    ("""WEAVE_R12 = os.path.join(S, 'content', 'r12', 'weave')         # round 12 (2026-12-01, r12-tools): the fourth (Act I)
""",
     """WEAVE_R12 = os.path.join(S, 'content', 'r12', 'weave')         # round 12 (2026-12-01, r12-tools): the fourth (Act I)
WEAVE_R14 = os.path.join(S, 'content', 'r14', 'weave')         # round 14 (2026-12-06, r14-tools): the fifth
VALIDATE_R14 = os.path.join(S, 'content', 'r14', 'tools', 'validate_r14.py')
"""),
    ("""    if r12:
        print('\\n=== round 12: acts %s - staged and wanted: %s' % (','.join(integrate.r12_acts()), ' '.join(r12)))
""",
     """    if r12:
        print('\\n=== round 12: acts %s - staged and wanted: %s' % (','.join(integrate.r12_acts()), ' '.join(r12)))
    # round 14 (r14-tools): the whole unit (gather refuses a part) when staged and wanted
    r14 = [b for b in integrate.R14_BATCHES if integrate.staged(b) and integrate.r14_wanted(b)]
    if r14:
        print('\\n=== round 14: the unit is staged and wanted - %d batches' % len(r14))
        mp = integrate.R14M.mirror_problems(r14)
        if mp:
            fail('round 14 mirror', 'HZ/staging is not the mirror of content/r14/staging (%s) - python content/r14/tools/'
                                    'sync_staging_r14.py sync' % '; '.join(mp[:3]))
    elif integrate.no_r14() and [b for b in integrate.R14_BATCHES if integrate.staged(b)]:
        print('\\n=== round 14: --no-r14 - the round-14 batches are left out of final/ and of the art pack')
"""),
    ("""        tw12 = os.path.join(WEAVE_R12, 'techweave.py')
        if r12a1:""",
     """        tw12 = os.path.join(WEAVE_R12, 'techweave.py')
        tw14 = os.path.join(WEAVE_R14, 'techweave.py')
        if r14:
            # round 14 (r14-tools): the tech unit is round 14's (round 12's technologies unchanged + round 14's 112),
            # emitted by content/r14/weave (generation r14; its own constants - no HZ_WEAVE_PROFILE passed on)
            print('\\n=== round 8 / 11 / 12 weave: not run - round 14 is staged, the tech unit is round 14\\'s')
            env14 = dict(os.environ)
            env14.pop('HZ_WEAVE_PROFILE', None)
            if not os.path.exists(tw14):
                fail('round 14 weave', 'content/r14/weave/techweave.py is missing: the round-14 technologies cannot be assembled')
            else:
                if '--no-weave' in sys.argv:
                    print('\\n=== round 14 weave: --no-weave - content\\\\r14\\\\weave\\\\out is used as it is (emit not run)')
                else:
                    run('round 14 weave: techweave.py emit', [tw14, 'emit'], env=env14, batch='TX', cwd=WEAVE_R14)
                run('round 14 weave: techweave.py verify', [tw14, 'verify'], env=env14, batch='TX', cwd=WEAVE_R14)
        elif r12a1:"""),
    ("""    elif integrate.no_r13() and [b for b in integrate.R13_BATCHES if integrate.staged(b)]:
        print('\\n=== round 13: --no-r13 - the round-13 batches are left out of final/')
""",
     """    elif integrate.no_r13() and [b for b in integrate.R13_BATCHES if integrate.staged(b)]:
        print('\\n=== round 13: --no-r13 - the round-13 batches are left out of final/')
    # ---- round 14 (r14-tools): every batch of the unit together (content/r14/tools/validate_r14.py on the authors'
    #      tree content/r14/staging - the mirror is byte-identical, gather checks it)
    if r14:
        if not os.path.exists(VALIDATE_R14):
            fail('validate round 14', 'content/r14/tools/validate_r14.py does not exist')
        else:
            run('validate the round-14 unit (content/r14/tools/validate_r14.py, %d batches)' % len(r14),
                [VALIDATE_R14] + [os.path.join(integrate.R14M.AUTHORS, b) for b in r14])
"""),
    ("""                 a.startswith('--r13-acts=') or a == '--no-r13']        # (round 13's flags go the same way)""",
     """                 a.startswith('--r13-acts=') or a == '--no-r13' or a == '--no-r14']   # (rounds 13 / 14 the same way)"""),
    ("""        ([] if r12 else ['--no-r12']) + (['--skyline=' + ','.join(r12models)] if r12models else []))""",
     """        ([] if r12 else ['--no-r12']) + ([] if r14 else ['--no-r14']) +
        (['--skyline=' + ','.join(r12models)] if r12models else []))"""),
]


def main():
    s = open(P, encoding='utf-8', newline='').read()
    if MARK in s:
        raise SystemExit('already patched')
    crlf = '\r\n' in s
    if crlf:
        s = s.replace('\r\n', '\n')
    for a, b in EDITS:
        n = s.count(a)
        if n != 1:
            raise SystemExit('edit not found exactly once (%d): %r' % (n, a[:90]))
        s = s.replace(a, b)
    if crlf:
        s = s.replace('\n', '\r\n')
    open(P, 'w', encoding='utf-8', newline='').write(s)
    print('patched %s (%d edits)' % (P, len(EDITS)))


if __name__ == '__main__':
    main()
