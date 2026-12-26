"""Round 14's rows in art/build_art.py (r14-tools, Stage B proper, 2026-12-06). Refuses when the marker is present.
Backup: art/build_art.py.bak_r14."""
import os

HZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
P = os.path.join(HZ, 'art', 'build_art.py')
MARK = 'R14_BATCHES = _r14_batches()'

EDITS = [
    ("""Round 13 "Deep Time" (tools 2026-12-05; tools/R13_TOOLS.md): status / render / promote --r13 (painters art/icons_r13_*.py,
masters art/out/r13_*/<mode>/), the codes of content/r13/BATCHES_R13.tsv; --no-r13 / HZ_NO_R13=1 leaves the round out.
""",
     """Round 13 "Deep Time" (tools 2026-12-05; tools/R13_TOOLS.md): status / render / promote --r13 (painters art/icons_r13_*.py,
masters art/out/r13_*/<mode>/), the codes of content/r13/BATCHES_R13.tsv; --no-r13 / HZ_NO_R13=1 leaves the round out.
Round 14 "Cavalcade" (r14-tools 2026-12-06; content/r14/INSTALL_R14.md): status / promote --r14 (painters
art/icons_r14_*.py, masters art/out/r14_<b>/<mode>/), the content codes of content/r14/BATCHES_R14.tsv (tools/hz_r14.UNIT:
reserved codes left out); the request table is staging/<B>/art_<B>.tsv or, where the author kept it there,
staging/<B>/_work/art_<B>.tsv; the technologies of content/r14/TECH_PLAN_R14.tsv are technologies (hz_tech_ ids);
--no-r14 / HZ_NO_R14=1 leaves the round out.
"""),
    ("""def r13_carried(out_assets, batch):""",
     """# round 14 "Cavalcade" (r14-tools, 2026-12-06): the content codes of content/r14/BATCHES_R14.tsv (tools/hz_r14.UNIT)
def _r14_batches():
    sys.path.insert(0, os.path.join(S, 'tools'))
    try:
        import hz_r14
    except SystemExit:
        return ()
    return tuple(hz_r14.UNIT)


R14_BATCHES = _r14_batches()


def r14_wanted():
    return r13_wanted() and '--no-r14' not in sys.argv and os.environ.get('HZ_NO_R14') != '1'


def r13_carried(out_assets, batch):"""),
    ("""    # ---- round 13 "Deep Time" (2026-12-05): the same (unless --no-r13 / HZ_NO_R13=1)
    if r13_wanted():
        for batch in R13_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
""",
     """    # ---- round 13 "Deep Time" (2026-12-05): the same (unless --no-r13 / HZ_NO_R13=1)
    if r13_wanted():
        for batch in R13_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
    # ---- round 14 "Cavalcade" (2026-12-06): the same (unless --no-r14 / HZ_NO_R14=1); tables also in _work
    if r14_wanted():
        for batch in R14_BATCHES:
            items.extend(load_r6_batch(batch, r7=True, r8=True, r9=True))
"""),
    ("""                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r12', 'plan', 'techs.tsv')))
                            if r12_wanted() else set()))""",
     """                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r12', 'plan', 'techs.tsv')))
                            if r12_wanted() else set()) |
                           # round 14: the generation-r14 plan (it repeats every earlier round's rows)
                           (set(r.get('type', '').strip() for r in _tsv(os.path.join(S, 'content', 'r14', 'TECH_PLAN_R14.tsv')))
                            if r14_wanted() else set()))"""),
    ("""    fn = 'art_%s.tsv' % batch
    rows = _tsv(os.path.join(S, 'staging', batch, fn), ['id', 'kind', 'subject', 'brief'])
""",
     """    fn = 'art_%s.tsv' % batch
    p = os.path.join(S, 'staging', batch, fn)
    if batch in R14_BATCHES and not os.path.isfile(p):         # round 14: the authors' tables may sit in _work
        p = os.path.join(S, 'staging', batch, '_work', fn)
    rows = _tsv(p, ['id', 'kind', 'subject', 'brief'])
"""),
    ("""    if '--r13' in argv:             # round 13 (tools): the request tables of content/r13/BATCHES_R13.tsv
        return cmd_status_r6(argv, R13_BATCHES, R8_MODES, 'round 13')""",
     """    if '--r13' in argv:             # round 13 (tools): the request tables of content/r13/BATCHES_R13.tsv
        return cmd_status_r6(argv, R13_BATCHES, R8_MODES, 'round 13')
    if '--r14' in argv:             # round 14 (r14-tools): the request tables of the round-14 unit
        return cmd_status_r6(argv, R14_BATCHES, R8_MODES, 'round 14')"""),
    ("""                                                     (set(R13_BATCHES) if '--r13' in argv else None))))     # round 12, 13""",
     """                                                     (set(R13_BATCHES) if '--r13' in argv else
                                                      (set(R14_BATCHES) if '--r14' in argv else None)))))  # round 12, 13, 14"""),
    ("""STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES   # round 11 (2026-11-28); 12; 13""",
     """STANDIN_BATCHES = R8_BATCHES + R9_BATCHES + R11_BATCHES + R12_BATCHES + R13_BATCHES + R14_BATCHES   # rounds 11-14"""),
    ("""    c13 = dict((b, r13_carried(out_assets, b)) for b in set(it.get('batch') for it in items) if b in R13_BATCHES)
    items = [it for it in items if it.get('batch') not in R13_BATCHES or c13.get(it['batch'])]
""",
     """    c13 = dict((b, r13_carried(out_assets, b)) for b in set(it.get('batch') for it in items) if b in R13_BATCHES)
    items = [it for it in items if it.get('batch') not in R13_BATCHES or c13.get(it['batch'])]
    # round 14: the same for round 14's batches (module / text files only - round 14 has no pack files)
    def _c14(b):
        for sub in (('Modules', 'Horizons'), ('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(out_assets, *sub)
            if os.path.isdir(d) and any(re.match(r'^(?:zDepend_)?Horizons_%s_' % b, f, re.I) for f in os.listdir(d)):
                return True
        return False
    c14 = dict((b, _c14(b)) for b in set(it.get('batch') for it in items) if b in R14_BATCHES)
    items = [it for it in items if it.get('batch') not in R14_BATCHES or c14.get(it['batch'])]
"""),
    ("""    rnd = 'r13' if '--r13' in argv else ('r12' if '--r12' in argv else 'r11')
    items = [it for it in load_manifest() if it.get('batch') in {'r13': R13_BATCHES, 'r12': R12_BATCHES}.get(rnd, R11_BATCHES)]""",
     """    rnd = 'r14' if '--r14' in argv else ('r13' if '--r13' in argv else ('r12' if '--r12' in argv else 'r11'))
    items = [it for it in load_manifest() if it.get('batch') in {'r14': R14_BATCHES, 'r13': R13_BATCHES,
                                                                 'r12': R12_BATCHES}.get(rnd, R11_BATCHES)]"""),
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
