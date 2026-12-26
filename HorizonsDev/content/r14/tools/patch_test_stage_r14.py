"""Round 14's hooks in tools/test_stage.py (r14-tools, Stage B proper, 2026-12-06). Refuses when the marker is present.
Backup: tools/test_stage.py.bak_r14."""
import os

HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
P = os.path.join(HZ, 'tools', 'test_stage.py')
MARK = 'need_r14 = '

EDITS = [
    ("""Stage CF (round 13 tools, 2026-12-05, decision 35)""",
     """Round 14 "Cavalcade" (r14-tools, 2026-12-06) - content/r14/INSTALL_R14.md:
    python tools/test_stage.py install <the 41 codes of tools/hz_r14.UNIT>     (or: install --r14-unit)
  * ONE unit (DECISIONS_R14 15): a stage with any round-14 batch must name all 41 (--r14-unit names them); refused while
    the mirror HZ/staging/<B> differs from content/r14/staging/<B> (content/r14/tools/sync_staging_r14.py sync) and
    without the WHOLE round 13 installed;
  * the round-14 tech unit (content/r14/weave/out: round 12's 540 technologies unchanged + round 14's 112) is SWAPPED in
    for the installed round-12 unit as round 12's stage swapped round 11's - "remove" puts the installed module file and
    core file back and compares them with the archive tools/tech_units/r12 (tools/archive_r12_unit_r14.py);
  * the painted pictures of the 41 batches are packed as the art build packs them (art/build_art.py pack_subset);
    no Python, no core patch, no DLL, no map.

Stage CF (round 13 tools, 2026-12-05, decision 35)"""),
    ("""    if not batches and not do_tech and not cf_plan:
        raise SystemExit(__doc__)""",
     """    # round 14 (r14-tools): the whole unit, round 13 underneath, the mirror current; the round-14 tech unit swapped
    # in for the installed round-12 one (archive tools/tech_units/r12)
    r14 = [b for b in batches if b in integ.R14_BATCHES]
    need_r14 = bool(r14)
    if need_r14:
        need_r8 = need_r11 = need_r12 = False
        lack14 = integ.R14M.lacking(batches)
        if lack14:
            raise SystemExit('REFUSED: %s (--r14-unit names them all). Nothing was changed.' % '; '.join(lack14))
        res14 = [b for b in r14 if b in integ.R14_DROPPED]
        if res14:
            raise SystemExit('REFUSED: %s reserved / dropped in content/r14/BATCHES_R14.tsv. Nothing was changed.'
                             % ' '.join(res14))
        mp14 = integ.R14M.mirror_problems(r14)
        if mp14:
            raise SystemExit('REFUSED: the round-14 mirror HZ/staging is stale (%s) - python content/r14/tools/'
                             'sync_staging_r14.py sync. Nothing was changed.' % '; '.join(mp14[:3]))
        lack13i = [b for b in integ.R13_BATCHES if R13.staged(b) and b not in integ.installed_batches()]
        if lack13i:
            raise SystemExit('REFUSED: round 14 needs round 13 in the game - not installed: %s. Nothing was changed.'
                             % ' '.join(lack13i))
        if CU.archive_problems(CU.R12_UNIT):
            raise SystemExit('REFUSED: round 14 needs the archived round-12 unit (tools/tech_units/r12: %s) - python '
                             'tools/archive_r12_unit_r14.py. Nothing was changed.' % '; '.join(CU.archive_problems(CU.R12_UNIT)))
        if gen != 'r14':
            do_tech = True
    if not batches and not do_tech and not cf_plan:
        raise SystemExit(__doc__)"""),
    ("""            (need_r12 and st['kind'] == 'installed' and gen == 'r11')""",
     """            (need_r12 and st['kind'] == 'installed' and gen == 'r11') or \\
            (need_r14 and st['kind'] == 'installed' and gen == 'r12')"""),
    ("""        src = CU.tech_sources(CU.weave_out(weave, 12 if need_r12 else (11 if need_r11 else (8 if need_r8 else 7))))
        print('  tech unit: weave output %s%s' % (src['dir'], (' - SWAPPED for the installed round-%s unit'
                                                              % ('11' if need_r12 else '8' if need_r11 else '7')) if swap else ''))""",
     """        src = CU.tech_sources(CU.weave_out(weave, 14 if need_r14 else (12 if need_r12 else (11 if need_r11 else
                                                                                         (8 if need_r8 else 7)))))
        print('  tech unit: weave output %s%s' % (src['dir'], (' - SWAPPED for the installed round-%s unit'
                                                              % ('12' if need_r14 else '11' if need_r12 else '8' if need_r11
                                                                 else '7')) if swap else ''))"""),
    ("""                 b in integ.R12_BATCHES or b in integ.R13_BATCHES]  # r9, r11, r12, r13 too (r13: tools 2026-12-05)""",
     """                 b in integ.R12_BATCHES or b in integ.R13_BATCHES or b in integ.R14_BATCHES]  # r9, r11-r14 too"""),
    ("""'r11': bool(need_r11), 'r12': bool(need_r12),""", """'r11': bool(need_r11), 'r12': bool(need_r12), 'r14': bool(need_r14),"""),
    ("""            if m.get('r11') or m.get('r12'):
                udir_, nm_ = (CU.R11_UNIT, '11') if m.get('r12') else (CU.R8_UNIT, '8')""",
     """            # round 14: the round-12 unit that comes back is the ARCHIVED one (tools/tech_units/r12)
            if m.get('r11') or m.get('r12') or m.get('r14'):
                udir_, nm_ = (CU.R12_UNIT, '12') if m.get('r14') else ((CU.R11_UNIT, '11') if m.get('r12') else
                                                                       (CU.R8_UNIT, '8'))"""),
    ("""    if args and args[0] == 'install' and (len(args) > 1 or '--tech-unit' in flags):
        install([b.upper() for b in args[1:]], flags, weave)""",
     """    if '--r14-unit' in flags:           # round 14: the whole unit by one flag
        args = args + [b for b in integrate_mod().R14_UNIT if b not in [a.upper() for a in args]]
    if args and args[0] == 'install' and (len(args) > 1 or '--tech-unit' in flags):
        install([b.upper() for b in args[1:]], flags, weave)"""),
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
