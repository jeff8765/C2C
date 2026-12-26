"""Apply round 14's hooks to tools/integrate.py (r14-tools, Stage B proper, 2026-12-06). Idempotent: refuses when the
marker is present. Backup: tools/integrate.py.bak_r14 (made before). Every replacement must match exactly once."""
import os, sys

HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
P = os.path.join(HZ, 'tools', 'integrate.py')
MARK = '# Round 14 "Cavalcade" (r14-tools'

EDITS = [
    # 1. the registry block after round 13's
    ("""SAVE_NOTE_R13 = ('NOTE: saves made while round 13 was installed hold round-13 Types (the shelf terrain, markers, '
                 'buildings, events) and CANNOT be loaded after this removal. A game started on a glacial map needs '
                 'DT. Saves from before the round-13 install and new games are fine.')
""",
     """SAVE_NOTE_R13 = ('NOTE: saves made while round 13 was installed hold round-13 Types (the shelf terrain, markers, '
                 'buildings, events) and CANNOT be loaded after this removal. A game started on a glacial map needs '
                 'DT. Saves from before the round-13 install and new games are fine.')
# Round 14 "Cavalcade" (r14-tools, Stage B proper, 2026-12-06): the codes of content/r14/BATCHES_R14.tsv
# (tools/hz_r14.py), every row (reserved codes too: never staged), after round 13's. ONE install unit (DECISIONS_R14
# 15): the 41 content batches + the round-14 tech unit (content/r14/weave/out, the FIFTH generation) go in and out
# together. HZ/staging/<B> is a mirror of content/r14/staging/<B> (content/r14/tools/sync_staging_r14.py).
# --no-r14 / HZ_NO_R14=1 leaves round 14 out (the round-13 assembly). HZ_R14_DIR=<folder> reads another content/r14.
import hz_r14 as R14M       # noqa: E402
_r14_codes = list(R14M.CODES)
_r14_clash = [c for c in _r14_codes if c in BATCHES]
if _r14_clash:
    raise SystemExit('tools/integrate.py: BATCHES_R14.tsv names codes of earlier rounds (%s) - the registry must use new '
                     'codes' % ' '.join(_r14_clash))
BATCHES += _r14_codes
R14_BATCHES = list(_r14_codes)
R14_DROPPED = set(R14M.DROPPED)
R14_UNIT = list(R14M.UNIT)
SAVE_NOTE_R14 = ('NOTE: saves made while round 14 was installed hold round-14 technology, building and civic Types and '
                 'CANNOT be loaded after this removal. Saves from before the round-14 install and new games are fine.')
"""),
    # 2. R11_BATCHES must still end where round 12 starts (unchanged formula) - nothing to do. staged():
    ("""    if b in R13_BATCHES:
        return R13M.staged(b)   # round 13: also Python only; DM only with mapfix/v4/C2C_Sol.py
    return os.path.isdir""",
     """    if b in R13_BATCHES:
        return R13M.staged(b)   # round 13: also Python only; DM only with mapfix/v4/C2C_Sol.py
    if b in R14_BATCHES:
        return R14M.staged(b)   # round 14: reserved codes never; the mirror HZ/staging/<B>
    return os.path.isdir"""),
    # 3. no_r14 / r14_wanted / r14_installed
    ("""def r13_installed():
    return sorted(installed_batches() & set(R13_BATCHES), key=R13_BATCHES.index)
""",
     """def r13_installed():
    return sorted(installed_batches() & set(R13_BATCHES), key=R13_BATCHES.index)


def no_r14():
    \"\"\"Round 14: assemble.py --no-r14 / HZ_NO_R14=1 leaves every round-14 batch out of final/ (the round-13 assembly).\"\"\"
    return '--no-r14' in sys.argv or os.environ.get('HZ_NO_R14') == '1'


def r14_wanted(b):
    \"\"\"Round 14: True when batch b may be gathered (round 14 and the rounds it is built on are not left out).\"\"\"
    return b in R14_BATCHES and not no_r14() and not no_r13() and not no_r12() and not no_r11() and not no_r10()


def r14_installed():
    return sorted(installed_batches() & set(R14_BATCHES), key=R14_BATCHES.index)
"""),
    # 4. the unit generation
    ("""    if any(b in R12_ACT1 for b in batches):
        return 12
    if any(b in R11_BATCHES""",
     """    # round 14 (r14-tools): 14 for any round-14 batch (content/r14/weave/out = round 12's technologies unchanged, only
    # x_new may move, + round 14's 112; the installed round-12 unit is archived in tools/tech_units/r12)
    if any(b in R14_BATCHES for b in batches):
        return 14
    if any(b in R12_ACT1 for b in batches):
        return 12
    if any(b in R11_BATCHES"""),
    # 5. gather: take / the round-14 unit rules
    ("""            and not (b in R12_BATCHES and not r12_wanted(b)) and not (b in R13_BATCHES and not r13_wanted(b))]
    gathered = [b for b in take if staged(b)]
""",
     """            and not (b in R12_BATCHES and not r12_wanted(b)) and not (b in R13_BATCHES and not r13_wanted(b))
            and not (b in R14_BATCHES and not r14_wanted(b))]
    gathered = [b for b in take if staged(b)]
    # round 14 (r14-tools): the WHOLE unit or nothing, on top of the whole staged round 13 (and so 12); the mirror must
    # be current (content/r14/tools/sync_staging_r14.py sync)
    r14g = [b for b in R14_BATCHES if b in gathered]
    if r14g:
        lack14 = R14M.lacking(r14g)
        if lack14:
            raise SystemExit('gather: %s. Stage the whole round, or leave it out (--no-r14). Nothing was gathered.'
                             % '; '.join(lack14))
        lack13_ = [b for b in R13_BATCHES if staged(b) and b not in gathered]
        if lack13_:
            raise SystemExit('gather: round 14 is built on the whole round-13 game - staged round-13 batches not gathered: '
                             '%s (no --r13-acts / --no-r13 with round 14)' % ' '.join(lack13_))
        mp = R14M.mirror_problems(r14g)
        if mp:
            raise SystemExit('gather: the round-14 mirror HZ/staging is stale (%s) - run python content/r14/tools/'
                             'sync_staging_r14.py sync. Nothing was gathered.' % '; '.join(mp[:4]))
        print('  round 14: the whole unit gathered (%d batches: %s); mirror current' % (len(r14g), ' '.join(r14g)))
"""),
    # 6. the message for an unknown tech
    ("""                            else ' of content/r12/weave: the round-12 unit must hold every round-12 technology' if rnd == 12
                            else ''))""",
     """                            else ' of content/r12/weave: the round-12 unit must hold every round-12 technology' if rnd == 12
                            else ' of content/r14/weave: the round-14 unit must hold every round-14 technology' if rnd == 14
                            else ''))"""),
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
            raise SystemExit('edit not found exactly once (%d): %r' % (n, a[:80]))
        s = s.replace(a, b)
    if crlf:
        s = s.replace('\n', '\r\n')
    open(P, 'w', encoding='utf-8', newline='').write(s)
    print('patched %s (%d edits)' % (P, len(EDITS)))


if __name__ == '__main__':
    main()
