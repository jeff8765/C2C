# -*- coding: ascii -*-
"""Installer helper for batch KA (round 12 "Worldwright", Act I): the two build tags of engine rebuilt15 in the core schema.

    python tools/apply_core_patch_r12.py check  [--root <mod root>]   state + diff (exit 0 = can apply or is applied)
    python tools/apply_core_patch_r12.py apply  [--root <mod root>]   apply (backup <file>.pre-horizons.bak first; idempotent)
    python tools/apply_core_patch_r12.py revert [--root <mod root>]   take the blocks out again (byte-identical)

A tools-side core-patch script (r12-tools 2026-12-01; tools/hz_r12.TOOL_PATCHES['KA'], round 10's GX script as model).
What it patches: Assets/XML/Schema/C2C_CIV4UnitSchema.xml (the schema of every build file; the XML loader validates -
a module file with an undeclared tag fails to load), exactly the lines of content/r12/engine/ENGINE_BUILD_R15.md
section 3:
  1. after `<ElementType name="FeatureChange" content="textOnly"/>`: the element types PlotTypeChange (text:
     PLOT_LAND | PLOT_HILLS | PLOT_OCEAN) and iRiverChannel (int, 1 = dig);
  2. inside BuildInfo, right after `<element type="FeatureChange" minOccurs="0"/>` (the order of the elements in a
     build entry): the two elements, minOccurs 0.
Fenced by "horizons-worldwright begin / end" XML comments; pure insertions at unique anchors; revert takes out exactly
the inserted text. Refuses to apply when the schema already declares PlotTypeChange or iRiverChannel OUTSIDE the fence
(a copy of the engine engineer's test schema in place: put the live file back first). Line ends are kept (LF or CRLF
per anchor). The original is kept as <file>.pre-horizons.bak unless a backup exists; revert deletes a backup equal to
the reverted file. Refuses on the mod itself while Civ4BeyondSword.exe runs.
"""
import difflib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
BAK = '.pre-horizons.bak'
REL = 'Assets/XML/Schema/C2C_CIV4UnitSchema.xml'
BEGIN = '<!-- horizons-worldwright begin (batch KA, round 12: build tags of engine rebuilt15) -->'
END = '<!-- horizons-worldwright end -->'
MARK = 'horizons-worldwright'
TAGS = ('PlotTypeChange', 'iRiverChannel')
PATCHES = [
    ('element types', '\t<ElementType name="FeatureChange" content="textOnly"/>\n',
     '\t' + BEGIN + '\n'
     '\t<ElementType name="PlotTypeChange" content="textOnly"/>\n'
     '\t<ElementType name="iRiverChannel" content="textOnly" dt:type="int"/>\n'
     '\t' + END + '\n'),
    ('BuildInfo elements', '\t\t<element type="FeatureChange" minOccurs="0"/>\n',
     '\t\t' + BEGIN + '\n'
     '\t\t<element type="PlotTypeChange" minOccurs="0"/>\n'
     '\t\t<element type="iRiverChannel" minOccurs="0"/>\n'
     '\t\t' + END + '\n'),
]


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def is_live(root):
    r = os.path.normcase(os.path.abspath(root))
    m = os.path.normcase(os.path.abspath(MOD))
    return r == m or r.startswith(m + os.sep)


def _eols(src):
    return ('\n', '\r\n') if '\r\n' in src else ('\n',)


def strip(src):
    """src without any of this script's blocks (any line end)."""
    for label, anchor, block in PATCHES:
        for eol in _eols(src):
            a, b = anchor.replace('\n', eol), block.replace('\n', eol)
            src = src.replace(a + b, a)
    return src


def outside_fence(src):
    """The build tags declared outside this script's fences."""
    rest = re.sub(r'[ \t]*<!-- %s begin.*?<!-- %s end -->' % (MARK, MARK), '', src, flags=re.S)
    return [t for t in TAGS if re.search(r'name="%s"' % t, rest) or re.search(r'type="%s"' % t, rest)]


def plan(root):
    """(path, current text or None, patched text, [(label, state)])."""
    path = os.path.join(root, *REL.split('/'))
    if not os.path.isfile(path):
        return path, None, None, [('the file', 'FILE NOT FOUND')]
    src = open(path, 'rb').read().decode('latin-1')
    base = strip(src)
    if MARK in base:
        return path, src, src, [('fence', 'MARKERS PRESENT BUT A BLOCK DIFFERS FROM THIS SCRIPT (edited by hand?)')]
    out = outside_fence(base)
    if out:
        return path, src, src, [('tags', 'PROBLEM: %s declared outside the fence (a test schema in place?)' % ', '.join(out))]
    new, states = base, []
    for label, anchor, block in PATCHES:
        done = False
        for eol in _eols(new):
            a = anchor.replace('\n', eol)
            if new.count(a) == 1:
                new = new.replace(a, a + block.replace('\n', eol), 1)
                states.append((label, 'pending'))
                done = True
                break
            if new.count(a) > 1:
                break
        if not done:
            states.append((label, 'ANCHOR FOUND %d TIMES' % new.count(anchor)))
    if all(s == 'pending' for l, s in states) and new == src:
        states = [(l, 'applied') for l, s in states]
    return path, src, new, states


def bad(states):
    return [(l, s) for l, s in states if s not in ('applied', 'pending')]


def write(path, data):
    tmp = path + '.hz-tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    if open(tmp, 'rb').read() != data:
        os.remove(tmp)
        raise IOError('could not write %s completely' % path)
    os.replace(tmp, path)


def refuse(root):
    if not is_live(root):
        return False
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def main(argv):
    args = list(argv)
    root = MOD
    if '--root' in args:
        i = args.index('--root')
        root = args[i + 1]
        del args[i:i + 2]
    mode = args[0] if args else 'check'
    print('mod root: %s' % root)
    path, src, new, states = plan(root)
    if mode == 'check':
        print(REL)
        for l, s in states:
            print('    %-40s %s' % (l, s))
        if src is not None and new != src and not bad(states):
            sys.stdout.writelines(difflib.unified_diff(src.splitlines(True), new.splitlines(True), 'a/' + REL, 'b/' + REL, n=1))
        if src is not None:
            print('    backup: %s' % ('exists (kept as it is)' if os.path.exists(path + BAK) else 'none yet (apply creates it)'))
        return 1 if bad(states) else 0
    if mode == 'apply':
        if refuse(root):
            return 2
        if bad(states):
            for l, s in bad(states):
                print('NOT APPLIED  %s: %s' % (l, s))
            print('nothing was changed')
            return 1
        if new == src:
            print('%s: already applied' % REL)
            return 0
        note = 'existing backup kept'
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
            note = 'backup %s created' % os.path.basename(path + BAK)
        write(path, new.encode('latin-1'))
        print('%s: patched (%s)' % (REL, note))
        return 0
    if mode == 'revert':
        if refuse(root):
            return 2
        if src is None:
            print('%s: not there - nothing to revert' % REL)
            return 0
        back = strip(src)
        if MARK in back:
            print('%s: NOT REVERTED - a fenced block differs from this script; restore it by hand' % REL)
            return 1
        if back == src:
            print('%s: nothing to revert' % REL)
        else:
            write(path, back.encode('latin-1'))
            print('%s: KA blocks removed' % REL)
        if os.path.exists(path + BAK):
            if open(path + BAK, 'rb').read() == open(path, 'rb').read():
                os.remove(path + BAK)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file)')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
