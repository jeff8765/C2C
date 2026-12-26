# -*- coding: ascii -*-
"""Round 10 "Strata": the Assets Python lines that must know about complementary improvements (DLL rebuilt8).
STAGED, NOT INSTALLED.  Each edit replaces ONE line in place with a one-line equivalent that works under BOTH DLLs:
under rebuilt7g (no layer API) it does exactly what the line did before, under rebuilt8 it uses the layer API.

    python strata_py_patch.py check  [--root <mod root>]   state of every edit; exit 1 if one cannot apply
    python strata_py_patch.py apply  [--root <mod root>]   apply (backup <file>.pre-horizons.bak once; idempotent)
    python strata_py_patch.py revert [--root <mod root>]   put the original lines back

An edited line ends with the marker  "# Horizons r10 Strata (was: <original line>)"; revert rebuilds the original
line (with its indentation) from that marker, so no other copy is needed. apply refuses unless every original line is
found exactly the expected number of times (or the edit is already there); a second apply changes nothing. Files
are read and written as latin-1 bytes with their own line endings. The original is kept as <file>.pre-horizons.bak
unless that backup already exists (the pack's convention, HorizonsDev\\tools\\core_patch.py: the existing backup is
the pre-pack original, so integrate.py uninstall restores files without any Horizons line). apply and revert refuse
while Civ4BeyondSword.exe runs, unless --root points outside the mod folder (tests on copies).
"""
import io, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
BAK = '.pre-horizons.bak'
MARK = '  # Horizons r10 Strata (was: %s)'
MARK_KEY = '# Horizons r10 Strata (was: '

CLEAR = 'getattr(%s, "clearImprovements", lambda: %s.setImprovementType(-1))()'

# (file under the mod root, original line without its indentation, replacement, expected count, why)
EDITS = [
    ('Assets/Python/CvGameUtils.py',
     'iTemp = GC.getImprovementInfo(CyPlot.getImprovementType()).getPillageGold()',
     'iTemp = GC.getImprovementInfo(getattr(CyPlot, "getPillageImprovementType", CyPlot.getImprovementType)()).getPillageGold()',
     1, 'doPillageGold: the gold of the layer the pillage hits (rebuilt8 calls it before the downgrade); a tile with only '
        'complementary layers no longer reads getImprovementInfo(-1)'),
    ('Assets/Python/EntryPoints/CvRandomEventInterface.py',
     'pPlot.setImprovementType(-1)',
     CLEAR % ('pPlot', 'pPlot'),
     1, 'doVolcanoPlot: the tile becomes the volcano (terrain, bonus and improvement wiped): every layer'),
    ('Assets/Python/EntryPoints/CvRandomEventInterface.py',
     'plotX.setImprovementType(-1)',
     CLEAR % ('plotX', 'plotX'),
     3, 'volcano eruption (1, the improvement is destroyed) and global-warming flooding (2, land becomes ocean): every layer'),
    ('Assets/Python/EntryPoints/CvRandomEventInterface.py',
     'plot.setImprovementType(-1)',
     CLEAR % ('plot', 'plot'),
     5, 'earthquake (1, the improvement is destroyed) and global-warming flooding to salt flats / muddy ground (4): every layer'),
    ('Assets/Python/Contrib/HzAtlas.py',
     'pPlot.setImprovementType(-1)',
     CLEAR % ('pPlot', 'pPlot'),
     1, 'a natural wonder is placed on the tile: every layer goes (Horizons round 6 file: also change its source in the pack)'),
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


def split(line):
    body = line.rstrip('\r\n')
    nl = line[len(body):]
    stripped = body.lstrip(' \t')
    return body[:len(body) - len(stripped)], stripped, nl


def plan(root):
    """per file: (lines, changed lines, report rows, ok)"""
    files = {}
    for rel, old, new, count, why in EDITS:
        files.setdefault(rel, []).append((old, new, count, why))
    out = {}
    allok = True
    for rel, edits in files.items():
        p = os.path.join(root, *rel.split('/'))
        if not os.path.isfile(p):
            out[rel] = (None, None, ['MISSING  %s' % rel], False)
            allok = False
            continue
        lines = io.open(p, encoding='latin-1', newline='').read().splitlines(True)
        new_lines = list(lines)
        rows = []
        ok = True
        for old, new, count, why in edits:
            marked = MARK % old
            n_old = 0
            n_done = 0
            for i, line in enumerate(new_lines):
                ind, body, nl = split(line)
                if body == old:
                    n_old += 1
                elif body == new + marked:
                    n_done += 1
            if n_done == count and n_old == 0:
                rows.append('applied  %s: %s x%d' % (rel, old, count))
                continue
            if n_old != count or n_done:
                rows.append('REFUSED  %s: %r found %d times (expected %d), already edited %d' % (rel, old, n_old, count, n_done))
                ok = False
                continue
            for i, line in enumerate(new_lines):
                ind, body, nl = split(line)
                if body == old:
                    new_lines[i] = ind + new + marked + nl
            rows.append('to apply %s: %s x%d - %s' % (rel, old, count, why))
        out[rel] = (lines, new_lines, rows, ok)
        allok = allok and ok
    return out, allok


def cmd_check(root):
    out, ok = plan(root)
    for rel, (lines, new_lines, rows, fok) in sorted(out.items()):
        for r in rows:
            print(r)
    print('check: %s' % ('every edit can apply or is applied' if ok else 'NOT all edits can apply'))
    return 0 if ok else 1


def guard(root):
    if is_live(root) and game_running() is not False:
        raise SystemExit('the game is running (or its state is unknown) - close it first')


def cmd_apply(root):
    guard(root)
    out, ok = plan(root)
    if not ok:
        cmd_check(root)
        raise SystemExit('nothing written')
    for rel, (lines, new_lines, rows, fok) in sorted(out.items()):
        if new_lines == lines:
            print('unchanged %s' % rel)
            continue
        p = os.path.join(root, *rel.split('/'))
        if not os.path.isfile(p + BAK):
            shutil.copy2(p, p + BAK)
            print('backup    %s%s' % (rel, BAK))
        io.open(p, 'w', encoding='latin-1', newline='').write(''.join(new_lines))
        print('written   %s' % rel)
    return 0


def cmd_revert(root):
    guard(root)
    for rel in sorted(set(e[0] for e in EDITS)):
        p = os.path.join(root, *rel.split('/'))
        if not os.path.isfile(p):
            continue
        lines = io.open(p, encoding='latin-1', newline='').read().splitlines(True)
        n = 0
        for i, line in enumerate(lines):
            ind, body, nl = split(line)
            k = body.find(MARK_KEY)
            if k >= 0 and body.endswith(')'):
                lines[i] = ind + body[k + len(MARK_KEY):-1] + nl
                n += 1
        if n:
            io.open(p, 'w', encoding='latin-1', newline='').write(''.join(lines))
        print('reverted  %s: %d lines' % (rel, n))
    return 0


def main():
    args = sys.argv[1:]
    root = MOD
    if '--root' in args:
        root = args[args.index('--root') + 1]
    cmd = args[0] if args else 'check'
    sys.exit({'check': cmd_check, 'apply': cmd_apply, 'revert': cmd_revert}[cmd](root))


if __name__ == '__main__':
    main()
