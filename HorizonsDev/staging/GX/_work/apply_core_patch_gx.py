# -*- coding: ascii -*-
"""Installer helper for batch GX (round 10 "Strata"): the three improvement layer tags in the core schema.

    python apply_core_patch_gx.py check  [--root <mod root>]   state + unified diff of what apply would do (exit 0 = can
                                                               apply or is applied; 1 = a problem, nothing would change)
    python apply_core_patch_gx.py apply  [--root <mod root>]   apply (backup <file>.pre-horizons.bak first; idempotent)
    python apply_core_patch_gx.py revert [--root <mod root>]   take the blocks out again (byte-identical to the original)
    python apply_core_patch_gx.py write <file>                 write the patched schema built from the live one to <file>
                                                               (for a manual test install; touches nothing else)

What it patches: Assets/XML/Schema/C2C_CIV4TerrainSchema.xml (the schema every improvement file names,
xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml"):
  1. before the line `<ElementType name="ImprovementInfo" content="eltOnly">`: the element types bSecondaryLayer,
     LandUseMark, LandUseMarks, RefusedLandUseMarks;
  2. inside ImprovementInfo, after its last element (bGlobal): the three elements, so that a module merge entry can
     append them at the end (core1 paper, ENGINE_MAP_CORE C.8).
The same lines as R10\\engine\\core1\\xml\\C2C_CIV4TerrainSchema.xml.diff, fenced by "horizons-strata begin / end"
XML comments. Pure insertions after unique anchors. The original is kept as <file>.pre-horizons.bak unless such a
backup exists (integrate.py uninstall restores it). Refuses to apply when the schema already declares bSecondaryLayer
OUTSIDE this script's fence (e.g. the bench's test copy of core1's file is in place): put the live file back first.
Line endings are kept. Refuses on the mod itself while Civ4BeyondSword.exe runs (a running game has read the schemas).
"""
import difflib, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
GX = os.path.dirname(HERE)
MOD = os.path.dirname(os.path.dirname(os.path.dirname(GX)))     # HorizonsDev/staging/GX -> mod root
BAK = '.pre-horizons.bak'
REL = 'Assets/XML/Schema/C2C_CIV4TerrainSchema.xml'
BEGIN = '<!-- horizons-strata begin (batch GX, round 10: improvement layers, DLL rebuilt8) -->'
END = '<!-- horizons-strata end -->'

A1 = '\t<ElementType name="ImprovementInfo" content="eltOnly">\n'
B1 = ('\t' + BEGIN + '\n'
      '\t<ElementType name="bSecondaryLayer" content="textOnly" dt:type="boolean"/>\n'
      '\t<ElementType name="LandUseMark" content="textOnly"/>\n'
      '\t<ElementType name="LandUseMarks" content="eltOnly">\n'
      '\t\t<element type="LandUseMark" minOccurs="0" maxOccurs="*"/>\n'
      '\t</ElementType>\n'
      '\t<ElementType name="RefusedLandUseMarks" content="eltOnly">\n'
      '\t\t<element type="LandUseMark" minOccurs="0" maxOccurs="*"/>\n'
      '\t</ElementType>\n'
      '\t' + END + '\n')
A2 = ('\t\t<element type="bNational" minOccurs="0"/>\n'
      '\t\t<element type="bGlobal" minOccurs="0"/>\n')
A2_AFTER = '\t</ElementType>\n\t<ElementType name="ImprovementInfos" content="eltOnly">\n'
B2 = ('\t\t' + BEGIN + '\n'
      '\t\t<element type="bSecondaryLayer" minOccurs="0"/>\n'
      '\t\t<element type="LandUseMarks" minOccurs="0"/>\n'
      '\t\t<element type="RefusedLandUseMarks" minOccurs="0"/>\n'
      '\t\t' + END + '\n')


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def read(path):
    raw = open(path, 'rb').read().decode('latin-1')
    crlf = '\r\n' in raw
    return raw.replace('\r\n', '\n'), crlf


def encode(text, crlf):
    return (text.replace('\n', '\r\n') if crlf else text).encode('latin-1')


def strip_blocks(text):
    """The text without this script's blocks; (text, number of blocks)."""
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


def patched(orig):
    """orig (no blocks) -> (patched text, problems)."""
    probs = []
    if 'ElementType name="bSecondaryLayer"' in orig or 'ElementType name="LandUseMarks"' in orig:
        probs.append('the schema declares bSecondaryLayer / LandUseMarks outside the horizons-strata fence (a test copy '
                     'of core1\'s schema?) - put the live file back first')
    if orig.count(A1) != 1:
        probs.append('anchor 1 (ImprovementInfo element type) found %d times, 1 required' % orig.count(A1))
    if orig.count(A2 + A2_AFTER) != 1:
        probs.append('anchor 2 (end of ImprovementInfo: bNational, bGlobal) found %d times, 1 required' % orig.count(A2 + A2_AFTER))
    if probs:
        return None, probs
    t = orig.replace(A1, B1 + A1, 1)
    t = t.replace(A2 + A2_AFTER, A2 + B2 + A2_AFTER, 1)
    return t, []


def state(root):
    path = os.path.join(root, *REL.split('/'))
    if not os.path.isfile(path):
        return path, None, None, None, ['%s missing' % REL]
    text, crlf = read(path)
    try:
        orig, n = strip_blocks(text)
    except ValueError as e:
        return path, text, crlf, None, [str(e)]
    new, probs = patched(orig)
    if probs:
        return path, text, crlf, None, probs
    return path, text, crlf, (orig, new, n), []


def cmd_check(root):
    path, text, crlf, res, probs = state(root)
    if probs:
        for p in probs:
            print('%s: PROBLEM %s' % (REL, p))
        return 1
    orig, new, n = res
    if text == new:
        print('%s: applied (current blocks)' % REL)
    else:
        print('%s: %s' % (REL, 'can apply' if n == 0 else 'older blocks present - apply replaces them'))
        sys.stdout.writelines(difflib.unified_diff(text.splitlines(True), new.splitlines(True), REL, REL + ' (patched)'))
    print('    backup %s: %s' % (REL + BAK, 'present' if os.path.exists(path + BAK) else 'none yet'))
    return 0


def guard(root):
    if os.path.normcase(os.path.abspath(root)) == os.path.normcase(os.path.abspath(MOD)) and game_running() is not False:
        print('REFUSED: Civ4BeyondSword.exe is running (or cannot tell) - close the game first')
        return False
    return True


def cmd_apply(root):
    if not guard(root):
        return 1
    path, text, crlf, res, probs = state(root)
    if probs:
        for p in probs:
            print('%s: NOT APPLIED - %s' % (REL, p))
        return 1
    orig, new, n = res
    if text == new:
        print('%s: already applied' % REL)
        return 0
    if not os.path.exists(path + BAK):
        shutil.copyfile(path, path + BAK)
        print('    backup written: %s' % (REL + BAK))
    open(path, 'wb').write(encode(new, crlf))
    print('%s: blocks inserted%s' % (REL, n and ' (older version replaced)' or ''))
    return 0


def cmd_revert(root):
    if not guard(root):
        return 1
    path = os.path.join(root, *REL.split('/'))
    if not os.path.isfile(path):
        print('%s: missing - nothing to revert' % REL)
        return 0
    text, crlf = read(path)
    orig, n = strip_blocks(text)
    if n == 0:
        print('%s: nothing to revert' % REL)
    else:
        open(path, 'wb').write(encode(orig, crlf))
        print('%s: %d blocks removed' % (REL, n))
    bak = path + BAK
    if os.path.exists(bak):
        if open(bak, 'rb').read() == open(path, 'rb').read():
            os.remove(bak)
            print('    backup identical to the reverted file: removed')
        else:
            print('    backup kept (it differs from the reverted file: other changes since it was taken)')
    return 0


def cmd_write(out):
    path, text, crlf, res, probs = state(MOD)
    if probs:
        for p in probs:
            print('PROBLEM %s' % p)
        return 1
    open(out, 'wb').write(encode(res[1], crlf))
    print('wrote %s (live schema + the GX blocks)' % out)
    return 0


def main(argv):
    root = MOD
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
    if mode == 'write' and len(args) > 1:
        return cmd_write(args[1])
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
