# -*- coding: ascii -*-
"""Batch KA (round 12 Act I), the FALLBACK for its two global defines: the same defines in the core file
Assets/XML/GlobalDefinesAlt.xml, switchable (r12-tools 2026-12-01; DECISIONS_R12 18.3, review_KA.md DECIDE 3).

    python tools/apply_core_patch_r12defs.py check  [--root <mod root>]
    python tools/apply_core_patch_r12defs.py apply  [--root <mod root>]
    python tools/apply_core_patch_r12defs.py revert [--root <mod root>]

Why: KA ships HZ_CHANNEL_EDGES_PER_CITY / HZ_RESERVOIR_MAX_LAKE in the module file Horizons_KA_GlobalDefines.xml (the
loader reads module "...globaldefines.xml" files in MLF mode - CvXMLLoadUtilitySetMod.cpp 296-303 - after the core
ones, CvXMLLoadUtilitySet.cpp 148-237). The mechanics review doubts it is read early enough for the engine; the bench
tests both with rebuilt15-rc1. This script puts the same two defines (values read from the module file: the installed
one under <root>, else staging/KA, else tools/hz_r12.GLOBAL_DEFINES) at the end of GlobalDefinesAlt.xml, fenced
"<!-- horizons-worldwright-defines begin / end -->". Duplicates are harmless (the later file sets the same value).

THE SWITCH: ON when the file content/r12/engine/DEFINES_IN_CORE exists or HZ_R12_DEFINES=core; OFF otherwise. When OFF,
apply takes the block out (so an install / a stage made after switching it off leaves no block) and check says so.
A tools-side core patch of KA (tools/hz_r12.TOOL_PATCHES['KA'], after the schema script): test_stage and integrate run
it like the others (check before, apply after the files, revert at removal). Pure insertion before </Civ4Defines>;
revert takes out exactly the block; line ends kept; backup <file>.pre-horizons.bak once, deleted by revert when equal;
refuses on the mod while the game runs.
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
sys.path.insert(0, HERE)
import hz_r12   # noqa: E402

BAK = '.pre-horizons.bak'
REL = 'Assets/XML/GlobalDefinesAlt.xml'
MODULE_REL = 'Assets/Modules/Horizons/Horizons_KA_GlobalDefines.xml'
SWITCH = os.path.join(hz_r12.R12_DIR, 'engine', 'DEFINES_IN_CORE')
BEGIN = '<!-- horizons-worldwright-defines begin (batch KA, round 12: the map-work caps, DECISIONS_R12 11.2 / 18.3) -->'
END = '<!-- horizons-worldwright-defines end -->'
FENCE = re.compile(r'[ \t]*<!-- horizons-worldwright-defines begin.*?<!-- horizons-worldwright-defines end -->[ \t]*\r?\n', re.S)
ANCHOR = '</Civ4Defines>'


def switched_on():
    return os.path.isfile(SWITCH) or os.environ.get('HZ_R12_DEFINES', '').lower() == 'core'


def values(root):
    """[(name, int)] in hz_r12.GLOBAL_DEFINES order, from the module file (installed, else staged), else the defaults."""
    for p in (os.path.join(root, *MODULE_REL.split('/')),
              os.path.join(HZ, 'staging', 'KA', 'Modules', 'Horizons', 'Horizons_KA_GlobalDefines.xml')):
        if os.path.isfile(p):
            t = re.sub(r'<!--.*?-->', '', open(p, encoding='latin-1').read(), flags=re.S)
            got = dict((n, int(v)) for n, v in re.findall(
                r'<DefineName>\s*(\w+)\s*</DefineName>\s*<iDefineIntVal>\s*(-?\d+)\s*</iDefineIntVal>', t))
            if all(n in got for n in hz_r12.GLOBAL_DEFINES):
                return [(n, got[n]) for n in hz_r12.GLOBAL_DEFINES], os.path.relpath(p, HZ if p.startswith(HZ) else root)
    return list(hz_r12.GLOBAL_DEFINES.items()), 'tools/hz_r12.GLOBAL_DEFINES'


def block(root, eol):
    vals, src = values(root)
    lines = ['\t' + BEGIN]
    for n, v in vals:
        lines += ['\t<Define>', '\t\t<DefineName>%s</DefineName>' % n, '\t\t<iDefineIntVal>%d</iDefineIntVal>' % v, '\t</Define>']
    lines.append('\t' + END)
    return eol.join(lines) + eol, src


def plan(root):
    path = os.path.join(root, *REL.split('/'))
    if not os.path.isfile(path):
        return path, None, None, 'FILE NOT FOUND', ''
    src = open(path, 'rb').read().decode('latin-1')
    base = FENCE.sub('', src)
    if 'horizons-worldwright-defines' in base:
        return path, src, src, 'MARKERS PRESENT BUT THE BLOCK DIFFERS (edited by hand?)', ''
    if not switched_on():
        return path, src, base, ('switched OFF (module file only)' + ('; a block is present: apply / revert takes it out'
                                                                         if base != src else '')), ''
    eol = '\r\n' if '\r\n' in base else '\n'
    i = base.rfind(ANCHOR)
    if i < 0 or base.count(ANCHOR) != 1:
        return path, src, src, 'ANCHOR </Civ4Defines> FOUND %d TIMES' % base.count(ANCHOR), ''
    b, vsrc = block(root, eol)
    new = base[:i] + b + base[i:]
    return path, src, new, ('applied' if new == src else 'pending'), vsrc


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def refuse(root):
    r, m = os.path.normcase(os.path.abspath(root)), os.path.normcase(os.path.abspath(MOD))
    if not (r == m or r.startswith(m + os.sep)):
        return False
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def write(path, data):
    tmp = path + '.hz-tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    os.replace(tmp, path)


def main(argv):
    args = list(argv)
    root = MOD
    if '--root' in args:
        i = args.index('--root')
        root = args[i + 1]
        del args[i:i + 2]
    mode = args[0] if args else 'check'
    print('mod root: %s' % root)
    path, src, new, st, vsrc = plan(root)
    bad = src is None or (switched_on() and st not in ('applied', 'pending')) or st.startswith('MARKERS')
    if mode == 'check':
        print(REL)
        print('    %-40s %s%s' % ('the two map-work caps in the core file', st, (' (values from %s)' % vsrc) if vsrc else ''))
        print('    switch: %s (%s)' % ('ON' if switched_on() else 'OFF', SWITCH))
        return 1 if bad else 0
    if mode in ('apply', 'revert'):
        if refuse(root):
            return 2
        if src is None:
            print('%s: not there - nothing to do' % REL)
            return 0 if mode == 'revert' else 1
        if mode == 'revert' or not switched_on():
            back = FENCE.sub('', src)
            if 'horizons-worldwright-defines' in back:
                print('%s: NOT REVERTED - the block differs; restore it by hand' % REL)
                return 1
            if back != src:
                write(path, back.encode('latin-1'))
                print('%s: the KA defines block removed%s' % (REL, '' if mode == 'revert' else ' (switch OFF)'))
            else:
                print('%s: %s' % (REL, 'nothing to revert' if mode == 'revert' else 'switch OFF - nothing to apply'))
            if os.path.exists(path + BAK) and open(path + BAK, 'rb').read() == open(path, 'rb').read():
                os.remove(path + BAK)
                print('    backup identical to the reverted file: removed')
            return 0
        if bad:
            print('NOT APPLIED  %s: %s' % (REL, st))
            return 1
        if new == src:
            print('%s: already applied' % REL)
            return 0
        note = 'existing backup kept'
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
            note = 'backup %s created' % os.path.basename(path + BAK)
        write(path, new.encode('latin-1'))
        print('%s: patched (%s; values from %s)' % (REL, note, vsrc))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
