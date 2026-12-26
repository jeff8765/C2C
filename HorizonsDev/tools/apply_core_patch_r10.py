# -*- coding: ascii -*-
"""Round 10 "Strata" (r10-tools): the core changes of the round that no staged batch script makes - run by the tools
exactly like a staged _work/apply_core_patch_*.py of batch GX (integrate.TOOL_PATCHES['GX']; GX's own schema script
runs first, BATCHES order).

    python apply_core_patch_r10.py check  [--root <mod root>]   state of the three parts (exit 0 = each can apply or
                                                                is applied; 1 = a problem, nothing would change)
    python apply_core_patch_r10.py apply  [--root <mod root>]   apply all three (only when check passes; idempotent)
    python apply_core_patch_r10.py revert [--root <mod root>]   take all three out again (byte-identical originals)

The three parts:
  1. option  Assets/XML/GameInfo/CIV4GameOptionInfos.xml: GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS appended as the LAST
             GameOptionInfo (the DLL's enum index 95 = the 96th entry; ENGINE_CORE1_BUILD section 5), bDefault 1
             (decision 8), fenced by "horizons-strata" XML comments; the 95 entries before it are counted (refused
             otherwise). The texts are batch GE's.
  2. lsystem Assets/XML/Buildings/CIV4PlotLSystem.xml replaced by the file GENERATED at assembly
             (tools/strata_unit.generate_lsystem -> <data>/Assets/XML/Buildings/CIV4PlotLSystem.xml and strata.json with
             the hash of the original it was made from). apply only onto exactly that original; revert puts the kept
             original back. Data folder: HZ_STRATA_DIR, else HorizonsDev/final/strata (integrate.py); test_stage.py
             generates its own.
  3. python  content/r10/engine/python/strata_py_patch.py (the Assets Python lines: doPillageGold, the event lines that
             clear a tile, HzAtlas.py's natural-wonder line), run with the same --root.
The original of every file is kept as <file>.pre-horizons.bak unless such a backup exists (integrate.py uninstall
restores it). Line endings are kept. Refuses on the game while Civ4BeyondSword.exe runs.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import strata_unit as SU    # noqa: E402

BAK = '.pre-horizons.bak'
OPT_REL = SU.OPTION_REL
LSYS_REL = SU.LSYS_REL
BEGIN = '<!-- horizons-strata begin (round 10: the game option of DLL rebuilt8 - must stay the LAST GameOptionInfo) -->'
END = '<!-- horizons-strata end -->'
OPTION = 'GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS'
ENTRY = ('\t\t' + BEGIN + '\n'
         '\t\t<GameOptionInfo>\n'
         '\t\t\t<Type>GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Type>\n'
         '\t\t\t<Description>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS</Description>\n'
         '\t\t\t<Help>TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS_HELP</Help>\n'
         '\t\t\t<bDefault>1</bDefault>\n'
         '\t\t\t<bVisible>1</bVisible>\n'
         '\t\t</GameOptionInfo>\n'
         '\t\t' + END + '\n')
ANCHOR = '\t</GameOptionInfos>'
ENTRIES_BEFORE = 95     # GC.getNumGameOptionInfos() of the live XML; the DLL's GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS = 95


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def guard(root):
    if SU.is_real(root) and game_running() is not False:
        print('REFUSED: Civ4BeyondSword.exe is running (or cannot tell) - close the game first')
        return False
    return True


def read(path):
    raw = open(path, 'rb').read().decode('latin-1')
    crlf = '\r\n' in raw
    return raw.replace('\r\n', '\n'), crlf


def encode(text, crlf):
    return (text.replace('\n', '\r\n') if crlf else text).encode('latin-1')


def write_exact(path, data):
    with open(path + SU.TMP, 'wb') as f:
        f.write(data)
    os.replace(path + SU.TMP, path)


def strip_block(text):
    """(text without this script's fenced option block, number of blocks)."""
    n = 0
    while True:
        i = text.find(BEGIN)
        if i < 0:
            return text, n
        ls = text.rfind('\n', 0, i) + 1
        j = text.find(END, i)
        if j < 0:
            raise ValueError('unterminated horizons-strata block')
        le = text.find('\n', j) + 1
        text = text[:ls] + text[le:]
        n += 1


def _uncommented(text):
    import re
    return re.sub(r'<!--.*?-->', '', text, flags=re.S)


# ---------------------------------------------------------------------------------------------- 1. the option
def option_state(root):
    """(path, text, crlf, (orig, new, n) or None, [problems])"""
    p = os.path.join(root, *OPT_REL.split('/'))
    if not os.path.isfile(p):
        return p, None, None, None, ['%s missing' % OPT_REL]
    text, crlf = read(p)
    try:
        orig, n = strip_block(text)
    except ValueError as e:
        return p, text, crlf, None, [str(e)]
    probs = []
    bare = _uncommented(orig)
    if OPTION in bare:
        probs.append('%s is in the file OUTSIDE the horizons-strata fence (a test copy of core1\'s file?) - put the '
                     'live file back first' % OPTION)
    k = bare.count('<GameOptionInfo>')
    if k != ENTRIES_BEFORE:
        probs.append('%d GameOptionInfo entries before the new one, %d expected (the DLL reads the option at index %d)'
                     % (k, ENTRIES_BEFORE, ENTRIES_BEFORE))
    if orig.count(ANCHOR) != 1:
        probs.append('anchor "</GameOptionInfos>" found %d times, 1 required' % orig.count(ANCHOR))
    if probs:
        return p, text, crlf, None, probs
    i = orig.index(ANCHOR)
    new = orig[:i] + ENTRY + orig[i:]
    return p, text, crlf, (orig, new, n), []


# ---------------------------------------------------------------------------------------------- 2. the plot-art file
def lsystem_state(root, data):
    """(path, 'applied' | 'can apply' | None, [problems])"""
    p = os.path.join(root, *LSYS_REL.split('/'))
    if not os.path.isfile(p):
        return p, None, ['%s missing' % LSYS_REL]
    if data is None or not os.path.isfile(data['file']):
        return p, None, ['no generated plot-art file in %s (assemble.py / integrate.py gather writes final/strata; '
                         'test_stage.py its own)' % SU.strata_dir()]
    cur = SU.sha256(p)
    if SU.sha256(data['file']) != data['generated_sha256']:
        return p, None, ['the generated file in %s does not match its strata.json' % data['dir']]
    if cur == data['generated_sha256']:
        return p, 'applied', []
    if cur == data['source_sha256']:
        b = p + BAK
        if os.path.isfile(b) and SU.sha256(b) != cur:
            return p, None, ['%s exists and is not the live original - look at it first' % os.path.basename(b)]
        return p, 'can apply', []
    if SU.LSYS_MARK in open(p, 'rb').read():
        return p, None, ['the game has ANOTHER generated round-10 plot-art file (an older assembly or a test stage): '
                         'run revert first, then apply']
    return p, None, ['the live plot-art file (sha256 %s) is not the original the generated file was made from (%s): '
                     'assemble again against this game' % (cur[:12], data['source_sha256'][:12])]


# ---------------------------------------------------------------------------------------------- 3. the Python lines
def py_run(mode, root):
    if not os.path.isfile(SU.PY_PATCH):
        return 1, '%s does not exist' % SU.PY_PATCH
    r = subprocess.run([sys.executable, SU.PY_PATCH, mode, '--root', root], capture_output=True, text=True,
                       encoding='latin-1', errors='replace')
    return r.returncode, (r.stdout or '') + (r.stderr or '')


# ---------------------------------------------------------------------------------------------- commands
def cmd_check(root):
    ok = True
    p, text, crlf, res, probs = option_state(root)
    if probs:
        ok = False
        for x in probs:
            print('    option  PROBLEM %s' % x)
    else:
        print('    option  %s: %s %s' % (OPT_REL, OPTION, 'applied (last entry)' if text == res[1] else
                                         'pending (appended as entry 96)'))
    data = SU.strata_data()
    p, st, probs = lsystem_state(root, data)
    if probs:
        ok = False
        for x in probs:
            print('    lsystem PROBLEM %s' % x)
    else:
        print('    lsystem %s: %s (generated %s bytes, %s Types drawn, from original %s)' % (
            LSYS_REL, 'applied' if st == 'applied' else 'pending', data['generated_bytes'], data['drawn'],
            data['source_sha256'][:12]))
    if data and data.get('py_patch_sha256') and os.path.isfile(SU.PY_PATCH) and SU.sha256(SU.PY_PATCH) != data['py_patch_sha256']:
        print('    python  note: strata_py_patch.py changed since the assembly (final/\'s HzAtlas.py was edited by the '
              'older version) - assemble again')
    rc, out = py_run('check', root)
    rows = [l for l in out.splitlines() if l.startswith(('applied', 'to apply', 'REFUSED', 'MISSING'))]
    n_app = sum(1 for l in rows if l.startswith('applied'))
    n_pen = sum(1 for l in rows if l.startswith('to apply'))
    if rc != 0:
        ok = False
        for l in rows:
            if not l.startswith(('applied', 'to apply')):
                print('    python  PROBLEM %s' % l)
    print('    python  strata_py_patch.py: %d of %d edits applied%s%s' % (n_app, n_app + n_pen,
                                                                 (' (%d pending)' % n_pen) if n_pen else '',
                                                                 '' if rc == 0 else ' - PROBLEM'))
    print('check: %s' % ('ok - each part is applied or can be applied' if ok else
                         'NOT every part can be applied - nothing would change'))
    return 0 if ok else 1


def cmd_apply(root):
    if not guard(root):
        return 1
    if cmd_check(root) != 0:
        print('NOT APPLIED (see the problems above)')
        return 1
    # 1. option
    p, text, crlf, (orig, new, n), probs = option_state(root)
    if text == new:
        print('%s: already applied' % OPT_REL)
    else:
        if not os.path.exists(p + BAK):
            shutil.copy2(p, p + BAK)
            print('    backup written: %s' % (OPT_REL + BAK))
        write_exact(p, encode(new, crlf))
        print('%s: %s appended as the last GameOptionInfo' % (OPT_REL, OPTION))
    # 2. plot-art file
    data = SU.strata_data()
    p, st, probs = lsystem_state(root, data)
    if st == 'applied':
        print('%s: already applied' % LSYS_REL)
    else:
        if not os.path.exists(p + BAK):
            shutil.copy2(p, p + BAK)
            print('    backup written: %s' % (LSYS_REL + BAK))
        shutil.copyfile(data['file'], p + SU.TMP)
        if SU.sha256(p + SU.TMP) != data['generated_sha256']:
            os.remove(p + SU.TMP)
            print('%s: COPY FAILED (hash differs) - left as it was' % LSYS_REL)
            return 1
        os.replace(p + SU.TMP, p)
        print('%s: the generated plot-art file installed (%d bytes)' % (LSYS_REL, data['generated_bytes']))
    # 3. Python
    rc, out = py_run('apply', root)
    for l in out.splitlines():
        if l.startswith(('written', 'backup', 'unchanged')):
            print('    python  ' + l)
    if rc != 0:
        print(out.rstrip())
        print('strata_py_patch.py apply FAILED (exit %d)' % rc)
        return 1
    return 0


def cmd_revert(root):
    if not guard(root):
        return 1
    bad = 0
    # 3. Python first (the reverse order of apply)
    rc, out = py_run('revert', root)
    for l in out.splitlines():
        if l.startswith('reverted'):
            print('    python  ' + l)
    if rc != 0:
        bad += 1
        print(out.rstrip())
    else:
        # strata_py_patch.py keeps the backup it wrote; the pack's convention (GX, GU): a backup identical to the
        # reverted file goes (CvRandomEventInterface.py's is the pre-pack original and stays)
        for rel in sorted(set(e[0] for e in SU.py_patch_module().EDITS)):
            p = os.path.join(root, *rel.split('/'))
            if os.path.isfile(p + BAK) and os.path.isfile(p) and open(p + BAK, 'rb').read() == open(p, 'rb').read():
                shutil.copystat(p + BAK, p)
                os.remove(p + BAK)
                print('    python  %s: backup identical to the reverted file: removed' % rel)
    # 2. plot-art file
    p = os.path.join(root, *LSYS_REL.split('/'))
    b = p + BAK
    if os.path.isfile(p) and SU.LSYS_MARK in open(p, 'rb').read():
        if os.path.isfile(b) and SU.LSYS_MARK not in open(b, 'rb').read():
            shutil.copyfile(b, p + SU.TMP)
            os.replace(p + SU.TMP, p)
            shutil.copystat(b, p)
            os.remove(b)
            print('%s: the original is back (from %s)' % (LSYS_REL, os.path.basename(b)))
        else:
            bad += 1
            print('%s: a generated file is installed but no original is kept (%s) - NOT reverted' % (LSYS_REL, os.path.basename(b)))
    elif os.path.isfile(b):
        if os.path.isfile(p) and open(b, 'rb').read() == open(p, 'rb').read():
            os.remove(b)
            print('%s: nothing to revert; backup identical: removed' % LSYS_REL)
        else:
            print('%s: nothing of round 10 installed; backup kept (it differs from the live file)' % LSYS_REL)
    else:
        print('%s: nothing to revert' % LSYS_REL)
    # 1. option
    p = os.path.join(root, *OPT_REL.split('/'))
    if os.path.isfile(p):
        text, crlf = read(p)
        orig, n = strip_block(text)
        if n:
            write_exact(p, encode(orig, crlf))
            print('%s: the option block removed' % OPT_REL)
        else:
            print('%s: nothing to revert' % OPT_REL)
        if os.path.exists(p + BAK):
            if open(p + BAK, 'rb').read() == open(p, 'rb').read():
                shutil.copystat(p + BAK, p)
                os.remove(p + BAK)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file: other changes since it was taken)')
    return 1 if bad else 0


def main(argv):
    root = os.path.dirname(SU.S)        # the mod root above this HorizonsDev (a clone's parent for a clone)
    args = list(argv)
    if '--root' in args:
        i = args.index('--root')
        root = args[i + 1]
        del args[i:i + 2]
    mode = args[0] if args else 'check'
    print('mod root: %s' % root)
    if mode == 'check':
        return cmd_check(root)
    if mode == 'apply':
        return cmd_apply(root)
    if mode == 'revert':
        return cmd_revert(root)
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
