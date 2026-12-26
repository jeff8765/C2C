"""Round 14's hooks in tools/integrate.py, part 2 (r14-tools, Stage B proper, 2026-12-06): check / install / remove of
the round-14 unit and the tech-unit swap r12 <-> r14. Refuses when the marker is present. Every replacement must match
exactly once. Backup: tools/integrate.py.bak_r14."""
import os, sys

HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
P = os.path.join(HZ, 'tools', 'integrate.py')
MARK = '# ---- round 14 (r14-tools): the whole unit onto the WHOLE installed round 13'

EDITS = [
    # check: generation of final/
    ("""    fin_gen = 'r12' if any(in_final(b) for b in R12_ACT1) else""",
     """    fin_gen = 'r14' if any(in_final(b) for b in R14_BATCHES) else 'r12' if any(in_final(b) for b in R12_ACT1) else"""),
    ("""        if r11i and CU.unit_round(MOD) != 'r11' and not (CU.unit_round(MOD) == 'r12' and set(r12_installed()) & set(R12_ACT1)):""",
     """        if r11i and CU.unit_round(MOD) != 'r11' and not (CU.unit_round(MOD) == 'r12' and set(r12_installed()) & set(R12_ACT1)) \\
                and not (CU.unit_round(MOD) == 'r14' and r14_installed()):"""),
    ("""    if a1 and gen != 'r12':
        out.append('Act I batches are installed (%s) but the tech unit is %s, not round 12\\'s' % (' '.join(a1), gen))""",
     """    if a1 and gen not in ('r12', 'r14'):     # round 14: its unit carries round 12's technologies unchanged
        out.append('Act I batches are installed (%s) but the tech unit is %s, not round 12\\'s' % (' '.join(a1), gen))"""),
    # install: refusals before anything changes
    ("""    # an earlier install that was interrupted can only have left temporary files (safe_copy renames complete files)
    roots = [os.path.join(ASSETS""",
     """    # ---- round 14 (r14-tools): the whole unit onto the WHOLE installed round 13 (and so 12); an installed round-14
    # batch must be in final/; the archived round-12 tech unit (tools/tech_units/r12) must be whole - it is what
    # remove puts back
    r14_final = [b for b in R14_BATCHES if in_final(b)]
    r14_here = r14_installed()
    if r14_final or r14_here:
        gone14 = [b for b in r14_here if b not in r14_final]
        if gone14:
            raise SystemExit('install REFUSED: round-14 batches %s are installed but final/ does not carry them - remove '
                             'round 14 first (python tools/integrate.py remove %s). Nothing was changed.'
                             % (' '.join(gone14), ' '.join(r14_here)))
        if r14_final:
            lack14 = R14M.lacking(r14_final)
            if lack14:
                raise SystemExit('install REFUSED: final/ carries part of round 14 - %s. Nothing was changed.'
                                 % '; '.join(lack14))
            lack13i = [b for b in R13_BATCHES if R13M.staged(b) and b not in installed_batches()]
            if lack13i:
                raise SystemExit('install REFUSED: round 14 installs onto the installed round-13 game - round-13 batches '
                                 'not installed: %s. Nothing was changed.' % ' '.join(lack13i))
            if CU.archive_problems(CU.R12_UNIT):
                raise SystemExit('install REFUSED: the archived round-12 tech unit (tools/tech_units/r12) is missing or '
                                 'damaged (%s) - python tools/archive_r12_unit_r14.py. Nothing was changed.'
                                 % '; '.join(CU.archive_problems(CU.R12_UNIT)))
        print('round 14: final/ carries %d batches; installed now: %d; tech unit in the game: %s'
              % (len(r14_final), len(r14_here), CU.unit_round(MOD)))
    # an earlier install that was interrupted can only have left temporary files (safe_copy renames complete files)
    roots = [os.path.join(ASSETS"""),
    # remove: order of rounds, the whole unit
    ("""    r13_here = r13_installed()
    if r13_here and any(b not in R13_BATCHES and b in BATCHES for b in batches):""",
     """    # round 14 (r14-tools): nothing of round 13 or earlier goes while round 14 is installed; round 14 goes as ONE unit
    # (DECISIONS_R14 15) and takes its tech unit with it (the archived round-12 unit comes back)
    r14_here = r14_installed()
    if r14_here and any(b not in R14_BATCHES and b in BATCHES for b in batches):
        raise SystemExit('remove REFUSED: round 14 is installed (%d batches) - remove round 14 first:\\n  python '
                         'tools/integrate.py remove %s\\nthen the earlier round. Nothing was changed.'
                         % (len(r14_here), ' '.join(r14_here)))
    if r14_here and [b for b in r14_here if b not in batches] and [b for b in batches if b in R14_BATCHES]:
        raise SystemExit('remove REFUSED: round 14 goes as ONE unit (DECISIONS_R14 15) - name every installed round-14 '
                         'batch:\\n  python tools/integrate.py remove %s\\nNothing was changed.' % ' '.join(r14_here))
    r13_here = r13_installed()
    if r13_here and any(b not in R13_BATCHES and b not in R14_BATCHES and b in BATCHES for b in batches):"""),
    # swap target
    ("""    gen = CU.unit_round(MOD)
    # round 12 (r12-tools): no round-12 Act I batch stays while the round-12 unit is installed -> the archived round-11""",
     """    gen = CU.unit_round(MOD)
    # round 14 (r14-tools): no round-14 batch stays while the round-14 unit is installed -> the archived round-12 unit
    # (tools/tech_units/r12) comes back; 'r12' in a half state: a swap back interrupted after the module file
    if not (stay & set(R14_BATCHES)) and (gen == 'r14' or (gen == 'r12' and any(b in R14_BATCHES for b in batches) and
                                                           CU.tech_state(MOD)['kind'] == 'half')):
        return 'r12'
    if stay & set(R14_BATCHES):
        return None
    # round 12 (r12-tools): no round-12 Act I batch stays while the round-12 unit is installed -> the archived round-11"""),
    ("""    return CU.R11_UNIT if target == 'r11' else (CU.R8_UNIT""",
     """    return CU.R12_UNIT if target == 'r12' else CU.R11_UNIT if target == 'r11' else (CU.R8_UNIT"""),
    ("""            gone_r = '12' if target == 'r11' else""", """            gone_r = '14' if target == 'r12' else '12' if target == 'r11' else"""),
    ("""                                                                     else 'the round-12 Act I files go and round 11\\'s unit '
                                                                     'comes back' if target == 'r11' else""",
     """                                                                     else 'the round-14 files go and round 12\\'s unit '
                                                                     'comes back' if target == 'r12' else
                                                                     'the round-12 Act I files go and round 11\\'s unit '
                                                                     'comes back' if target == 'r11' else"""),
    ("""    if any(b in R13_BATCHES and b != R13M.MAP_BATCH for b in batches):
        print(SAVE_NOTE_R13)""",
     """    if any(b in R13_BATCHES and b != R13M.MAP_BATCH for b in batches):
        print(SAVE_NOTE_R13)
    if any(b in R14_BATCHES for b in batches):
        print(SAVE_NOTE_R14)"""),
    ("""    if r12a1_all_gone or r12_all_gone:
        # round 12: the archived round-11 unit whole again""",
     """    if any(b in R14_BATCHES for b in batches) and not r14_installed():
        # round 14: the archived round-12 unit whole in the game again
        if CU.unit_round(MOD) != 'r12' or CU.tech_state(MOD)['kind'] != 'installed':
            print('  !!! the tech unit is %s / %s, not the archived round-12 unit, whole' % (CU.unit_round(MOD),
                                                                                         CU.tech_state(MOD)['kind']))
            raise SystemExit(1)
    if r12a1_all_gone or r12_all_gone:
        # round 12: the archived round-11 unit whole again"""),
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
