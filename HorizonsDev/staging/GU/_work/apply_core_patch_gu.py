# -*- coding: ascii -*-
"""Installer helper for batch GU (round 10 "Strata"): English lines of live core texts that the round changes.

    python apply_core_patch_gu.py check  [--root <mod root>]   state + what apply would do (exit 0 = can apply or is
                                                               applied; 1 = a problem, nothing would change)
    python apply_core_patch_gu.py apply  [--root <mod root>]   apply (backup <file>.pre-horizons.bak first; idempotent)
    python apply_core_patch_gu.py revert [--root <mod root>]   put the original lines back (byte-identical)

What it patches (r10_texts.CORE_EDITS; the other languages are left alone):
  Assets/XML/GameText/Global_CIV4GameText.xml        TXT_KEY_PLAYER_OPTION_WORKERS_LEAVE_OLD_IMPS_HELP (decision 11 Q3)
  Assets/XML/GameText/Improvements_CIV4GameText.xml  TXT_KEY_IMPROVEMENT_MODERNWINDMILL  "Modern Windmill" -> "Wind Turbine"
  Assets/XML/GameText/Build_CIV4GameText.xml         TXT_KEY_BUILD_MODERN_WINDMILL       the build's name, the same
Why a patch and not a second definition in a module text file: the mod defines no text key twice anywhere (0
duplicate tags over every GameText file, 2026-11-16) and which definition the exe keeps is unchecked. Each English
line is replaced by a block fenced with "horizons-strata" XML comments (the text loader reads Tag and English and
skips comments: the live file already has a comment inside TXT_KEY_ACTION_DESTROY_IMP). Bytes outside the line are
never touched (no line-ending or encoding conversion). check refuses (and apply changes nothing anywhere) unless
every line is either the expected live line or this script's current block. Refuses on the mod itself while
Civ4BeyondSword.exe runs. Form of staging/GX/_work/apply_core_patch_gx.py.
"""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r10_texts as T          # noqa: E402

GU = os.path.dirname(HERE)
MOD = os.path.dirname(os.path.dirname(os.path.dirname(GU)))     # HorizonsDev/staging/GU -> mod root
BAK = '.pre-horizons.bak'
DIR = 'Assets/XML/GameText/'
END = b'<!-- horizons-strata end -->'


def begin(key):
    return ('<!-- horizons-strata begin (batch GU, round 10: %s) -->' % key).encode('ascii')


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def locate(raw, key, orig, new):
    """-> (start, end, indent, eol, state) of the English line ('orig') or of this script's block ('patched')"""
    tag = ('<Tag>%s</Tag>' % key).encode('ascii')
    if raw.count(tag) != 1:
        raise ValueError('the tag %s occurs %d times, 1 required' % (key, raw.count(tag)))
    t = raw.index(tag)
    stop = raw.index(b'</TEXT>', t)
    b = raw.find(begin(key), t, stop)
    if b >= 0:
        ls = raw.rfind(b'\n', 0, b) + 1
        e = raw.find(END, b, stop)
        if e < 0:
            raise ValueError('unterminated horizons-strata block in %s' % key)
        le = raw.index(b'\n', e) + 1
        eol = b'\r\n' if raw[le - 2:le] == b'\r\n' else b'\n'
        return ls, le, raw[ls:b], eol, 'patched'
    i = raw.find(b'<English>', t, stop)
    if i < 0:
        raise ValueError('no <English> line in the TEXT of %s' % key)
    ls = raw.rfind(b'\n', 0, i) + 1
    le = raw.index(b'\n', i) + 1
    eol = b'\r\n' if raw[le - 2:le] == b'\r\n' else b'\n'
    indent = raw[ls:i]
    if indent.strip() or raw[i:le - len(eol)] != orig:
        raise ValueError('%s: the live English line is not the expected one: %r' % (key, raw[i:le - len(eol)][:160]))
    return ls, le, indent, eol, 'orig'


def block(key, new, indent, eol):
    return indent + begin(key) + eol + indent + new + eol + indent + END + eol


def edits():
    out = []
    for f, key, live, new in T.CORE_EDITS:
        out.append((f, key, ('<English>%s</English>' % live).encode('ascii'), ('<English>%s</English>' % new).encode('ascii')))
    return out


def plan(root):
    """-> {file: (path, raw, new raw for apply, new raw for revert, [lines of state])}, problems"""
    files, probs = {}, []
    for f, key, orig, new in edits():
        path = os.path.join(root, *(DIR + f).split('/'))
        if f not in files:
            if not os.path.isfile(path):
                probs.append('%s missing' % (DIR + f))
                continue
            raw = open(path, 'rb').read()
            files[f] = [path, raw, raw, raw, []]
        ent = files[f]
        try:
            # positions in the CURRENT working copies (apply and revert are built edit by edit)
            ls, le, ind, eol, st = locate(ent[2], key, orig, new)
            ent[2] = ent[2][:ls] + block(key, new, ind, eol) + ent[2][le:]
            ls, le, ind, eol, st2 = locate(ent[3], key, orig, new)
            if st2 == 'patched':
                ent[3] = ent[3][:ls] + ind + orig + eol + ent[3][le:]
            ent[4].append('%s: %s' % (key, 'applied' if st == 'patched' else 'can apply'))
        except ValueError as e:
            probs.append('%s%s: %s' % (DIR, f, e))
    return files, probs


def guard(root):
    if os.path.normcase(os.path.abspath(root)) == os.path.normcase(os.path.abspath(MOD)) and game_running() is not False:
        print('REFUSED: Civ4BeyondSword.exe is running (or cannot tell) - close the game first')
        return False
    return True


def cmd_check(root):
    files, probs = plan(root)
    for p in probs:
        print('PROBLEM %s' % p)
    if probs:
        return 1
    for f, (path, raw, new, old, states) in files.items():
        print('%s%s: %s' % (DIR, f, 'applied (current blocks)' if raw == new else 'apply would change it'))
        for s in states:
            print('    ' + s)
        print('    backup %s: %s' % (f + BAK, 'present' if os.path.exists(path + BAK) else 'none yet'))
    for f, key, orig, new in edits():
        print('    %s: %s -> %s' % (key, orig.decode()[:90], new.decode()[:90]))
    return 0


def cmd_apply(root):
    if not guard(root):
        return 1
    files, probs = plan(root)
    if probs:
        for p in probs:
            print('NOT APPLIED - %s' % p)
        return 1
    for f, (path, raw, new, old, states) in files.items():
        if raw == new:
            print('%s%s: already applied' % (DIR, f))
            continue
        if not os.path.exists(path + BAK):
            shutil.copyfile(path, path + BAK)
            print('    backup written: %s' % (DIR + f + BAK))
        open(path, 'wb').write(new)
        print('%s%s: %d line(s) replaced' % (DIR, f, len(states)))
    return 0


def cmd_revert(root):
    if not guard(root):
        return 1
    files, probs = plan(root)
    if probs:
        for p in probs:
            print('NOT REVERTED - %s' % p)
        return 1
    for f, (path, raw, new, old, states) in files.items():
        if raw == old:
            print('%s%s: nothing to revert' % (DIR, f))
        else:
            open(path, 'wb').write(old)
            print('%s%s: original line(s) back' % (DIR, f))
        bak = path + BAK
        if os.path.exists(bak):
            if open(bak, 'rb').read() == open(path, 'rb').read():
                os.remove(bak)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file: other changes since it was taken)')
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
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
