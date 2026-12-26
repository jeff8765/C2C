# -*- coding: utf-8 -*-
"""Installer helper for batch AY (round 6 "Atlas", the Great Survey): the mod-Python changes.

    python apply_core_patch_ay.py check  [--root <mod root>]   state of each patch + unified diff of what apply would do
    python apply_core_patch_ay.py apply  [--root <mod root>]   apply (backup <file>.pre-horizons.bak first; idempotent;
                                                               replaces an older version of AY's blocks in place)
    python apply_core_patch_ay.py revert [--root <mod root>]   take the blocks out again (byte-identical to the original)

What it does (all inserted text is fenced by "# horizons-atlas begin" / "# horizons-atlas end" lines):
  1. Assets/Python/Platyping/NaturalWonders.py        placeNaturalWonders(): HzAtlas.earthPlan() - the Horizons Earth
       wonders are visited in a random order and skipped only once the quota of PLACED ones is reached (4 blocks)
  2. Assets/Python/EntryPoints/CvRandomEventInterface.py
       a. canDoNewVolcano(): refuse a plot whose feature is any natural wonder (one guarded test before the list)
       b. appended wrappers hzAtlasCanDoSurvey / hzAtlasCanCommission / hzAtlasDoSurvey / hzAtlasSurveyHelp /
          hzAtlasStoryTurn
  3. Assets/Python/Contrib/HzAtlas.py                   copied from HorizonsDev/staging/AY/Python/Contrib (new file)

Pure insertions after / before unique anchor lines; nothing of the original text is changed. The original of each
patched file is kept as <file>.pre-horizons.bak unless such a backup already exists, so `integrate.py uninstall`
restores it. Every version of AY's blocks this script ever wrote is known to it (OLD_PATCHES): `apply` first takes out
whatever version is there, then inserts the current one; `revert` takes out any version. Both are byte-exact. `revert`
also deletes the backup when the file is then identical to it, and HzAtlas.py when it is identical to the staged copy.
Line endings (LF or CRLF) and tab indentation are kept.
apply / revert on the mod itself refuse to run while Civ4BeyondSword.exe is running (the game would keep the old
modules in memory, and the mod's own rule is never to edit Assets/Python under a running game); with --root pointing
at a copy OUTSIDE the mod folder (the tests) no game can be affected and the check is skipped.
"""
import difflib, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
AY = os.path.dirname(HERE)
MOD = os.path.dirname(os.path.dirname(os.path.dirname(AY)))     # HorizonsDev/staging/AY -> mod root
BAK = '.pre-horizons.bak'
BEGIN = '# horizons-atlas begin'
END = '# horizons-atlas end'
ATLAS_SRC = os.path.join(AY, 'Python', 'Contrib', 'HzAtlas.py')
ATLAS_DST = 'Assets/Python/Contrib/HzAtlas.py'

NW = 'Assets/Python/Platyping/NaturalWonders.py'
REI = 'Assets/Python/EntryPoints/CvRandomEventInterface.py'

A_NW_HEAD = '\tdef placeNaturalWonders(self):\n\t\tMAP = GC.getMap()\n\t\tGAME = GC.getGame()\n'
A_NW_FOR = '\t\tfor iFeature in xrange(GC.getNumFeatureInfos()):\n'
A_NW_PLATY = '\t\t\tsType = GC.getFeatureInfo(iFeature).getType()\n\t\t\tif sType.find("FEATURE_PLATY_") == -1:\n\t\t\t\tcontinue\n'
A_NW_PLACED = '\t\t\t\t## Standard Wonders ##\n\t\t\t\tpPlot.setFeatureType(iFeature, 0)\n'
A_REI_VOLCANO = '\tif not pPlot: return False\n\n\t# List of features that block new volcanoes\n'

VOLCANO = ('\t' + BEGIN + ' - no new volcano on any natural wonder (Contrib\\HzAtlas.py)\n'
           '\ttry:\n'
           '\t\timport HzAtlas\n'
           '\t\tif HzAtlas.isNaturalWonderPlot(pPlot): return False\n'
           '\texcept:\n'
           '\t\tpass\n'
           '\t' + END + '\n'
           '\n')


def _wrapper(name, func, default, ret=True):
    return ('def %s(argsList):\n'
            '\ttry:\n'
            '\t\timport HzAtlas\n'
            '\texcept:\n'
            '\t\treturn%s\n'
            '\t%sHzAtlas.%s(argsList)\n' % (name, default and ' ' + default or '', ret and 'return ' or '', func))


# (file, label, anchor, 'after' | 'before-last-line' | 'end', text). The anchor must occur exactly once in the file
# (for 'end' the text is appended; the file must end with a newline). Texts are written with \n and tabs.
PATCHES = [
    (NW, 'quota 1/4: the plan (earthPlan)', A_NW_HEAD, 'after',
     '\t\t' + BEGIN + ' - Earth quota of the Horizons natural wonders (Contrib\\HzAtlas.py): the Earth wonders are\n'
     '\t\t# visited in a random order and skipped once the quota of PLACED ones is reached; all others as before\n'
     '\t\ttry:\n'
     '\t\t\timport HzAtlas\n'
     '\t\t\thzOrder, hzEarth, hzQuota = HzAtlas.earthPlan()\n'
     '\t\t\tif len(hzOrder) != GC.getNumFeatureInfos():\n'
     '\t\t\t\traise ValueError\n'
     '\t\texcept:\n'
     '\t\t\thzOrder, hzEarth, hzQuota = range(GC.getNumFeatureInfos()), {}, 0\n'
     '\t\thzPlaced = 0\n'
     '\t\t' + END + '\n'),
    (NW, 'quota 2/4: visiting order', A_NW_FOR, 'after',
     '\t\t\t' + BEGIN + '\n'
     '\t\t\tiFeature = hzOrder[iFeature]\n'
     '\t\t\t' + END + '\n'),
    (NW, 'quota 3/4: skip once the quota is placed', A_NW_PLATY, 'after',
     '\t\t\t' + BEGIN + '\n'
     '\t\t\tif iFeature in hzEarth and hzPlaced >= hzQuota:\n'
     '\t\t\t\tcontinue\n'
     '\t\t\t' + END + '\n'),
    (NW, 'quota 4/4: count a placed Earth wonder', A_NW_PLACED, 'after',
     '\t\t\t\t' + BEGIN + '\n'
     '\t\t\t\tif iFeature in hzEarth:\n'
     '\t\t\t\t\thzPlaced += 1\n'
     '\t\t\t\t' + END + '\n'),
    (REI, 'volcano guard: no new volcano on any natural wonder', A_REI_VOLCANO, 'before-last-line', VOLCANO),
    (REI, 'wrappers: the Great Survey and the story pacer', None, 'end',
     '\n'
     + BEGIN + ' - the Great Survey and the story pacer (Contrib\\HzAtlas.py)\n'
     '######## HORIZONS ATLAS: THE GREAT SURVEY, THE STORY PACER ########\n'
     '# The DLL looks these functions up by name in this module; each imports HzAtlas lazily. HzAtlas catches its own\n'
     '# errors; if it cannot even be imported the survey and its commission choice are not possible, and paced stories\n'
     '# are simply not paced (EVENTTRIGGER_HZ_GREAT_SURVEY; EVENTTRIGGER_HZ_AV_* / _AO_* / _AX_*).\n'
     # written out literally (hz_validate looks for "def <hook>(" in staged patch scripts)
     'def hzAtlasCanDoSurvey(argsList):\n'
     '\ttry:\n'
     '\t\timport HzAtlas\n'
     '\texcept:\n'
     '\t\treturn False\n'
     '\treturn HzAtlas.canDoSurvey(argsList)\n'
     '\n'
     'def hzAtlasCanCommission(argsList):\n'
     '\ttry:\n'
     '\t\timport HzAtlas\n'
     '\texcept:\n'
     '\t\treturn False\n'
     '\treturn HzAtlas.canCommission(argsList)\n'
     '\n'
     'def hzAtlasDoSurvey(argsList):\n'
     '\ttry:\n'
     '\t\timport HzAtlas\n'
     '\texcept:\n'
     '\t\treturn\n'
     '\tHzAtlas.doSurvey(argsList)\n'
     '\n'
     'def hzAtlasSurveyHelp(argsList):\n'
     '\ttry:\n'
     '\t\timport HzAtlas\n'
     '\texcept:\n'
     '\t\treturn u""\n'
     '\treturn HzAtlas.getSurveyHelp(argsList)\n'
     '\n'
     'def hzAtlasStoryTurn(argsList):\n'
     '\ttry:\n'
     '\t\timport HzAtlas\n'
     '\texcept:\n'
     '\t\treturn True\n'
     '\treturn HzAtlas.storyTurn(argsList)\n'
     + END + '\n'),
]

# Every earlier version, exactly as it was written into the files (taken out by apply and revert).
OLD_PATCHES = [
    # version 1 (2026-11-13 morning): skip set drawn before placement; four wrappers
    (NW, 'v1 quota block 1', A_NW_HEAD, 'after',
     '\t\t' + BEGIN + ' - Earth quota of the Horizons natural wonders (Contrib\\HzAtlas.py)\n'
     '\t\ttry:\n'
     '\t\t\timport HzAtlas\n'
     '\t\t\thzSkip = tuple(HzAtlas.earthQuotaSkips())\n'
     '\t\texcept:\n'
     '\t\t\thzSkip = ()\n'
     '\t\t' + END + '\n'),
    (NW, 'v1 quota block 2', A_NW_PLATY, 'after',
     '\t\t\t' + BEGIN + '\n'
     '\t\t\tif iFeature in hzSkip:\n'
     '\t\t\t\tcontinue\n'
     '\t\t\t' + END + '\n'),
    (REI, 'v1 volcano guard', A_REI_VOLCANO, 'before-last-line', VOLCANO),
    (REI, 'v1 wrappers', None, 'end',
     '\n'
     + BEGIN + ' - the Great Survey (EVENTTRIGGER_HZ_GREAT_SURVEY, Contrib\\HzAtlas.py)\n'
     '######## HORIZONS ATLAS: THE GREAT SURVEY ########\n'
     '# The DLL looks these functions up by name in this module; each imports HzAtlas lazily. HzAtlas catches its own\n'
     '# errors; if it cannot even be imported the trigger and the commission choice are simply not possible.\n'
     + _wrapper('hzAtlasCanDoSurvey', 'canDoSurvey', 'False') + '\n'
     + _wrapper('hzAtlasCanCommission', 'canCommission', 'False') + '\n'
     + _wrapper('hzAtlasDoSurvey', 'doSurvey', '', ret=False) + '\n'
     + _wrapper('hzAtlasSurveyHelp', 'getSurveyHelp', 'u""')
     + END + '\n'),
]
FILES = [NW, REI]


def game_running():
    """True / False, or None if it cannot be determined."""
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def read(path):
    raw = open(path, 'rb').read()
    text = raw.decode('latin-1')
    crlf = '\r\n' in text
    return raw, text.replace('\r\n', '\n'), crlf


def encode(text, crlf):
    if crlf:
        text = text.replace('\n', '\r\n')
    return text.encode('latin-1')


def insert_one(src, anchor, where, text):
    """Returns (new text, state) for one patch on src (LF text)."""
    if text in src:
        return src, 'applied'
    if where == 'end':
        if not src.endswith('\n'):
            return src, 'FILE DOES NOT END WITH A NEWLINE'
        return src + text, 'pending'
    n = src.count(anchor)
    if n != 1:
        return src, 'ANCHOR FOUND %d TIMES' % n
    i = src.index(anchor)
    if where == 'after':
        j = i + len(anchor)
    else:   # before the last line of the anchor
        j = i + len(anchor.rstrip('\n').rsplit('\n', 1)[0]) + 1
    return src[:j] + text + src[j:], 'pending'


def strip_ours(src, rel):
    """src without any version of AY's blocks; (text, list of the older-version labels found)."""
    old = []
    for prel, label, anchor, where, text in PATCHES:
        if prel == rel and text in src:
            src = src.replace(text, '', 1)
    for prel, label, anchor, where, text in OLD_PATCHES:
        if prel == rel and text in src:
            src = src.replace(text, '', 1)
            old.append(label)
    return src, old


def plan(root):
    """Per file: (rel, path, raw bytes, crlf, current LF text, patched LF text, [(label, state)])."""
    out = []
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        raw, src, crlf = read(path)
        base, old = strip_ours(src, rel)
        states = []
        new = base
        if BEGIN in base or END in base:
            states.append(('fence markers', 'MARKERS PRESENT BUT A BLOCK DIFFERS FROM THIS SCRIPT (edited by hand?)'))
        else:
            for prel, label, anchor, where, text in PATCHES:
                if prel != rel:
                    continue
                new, st = insert_one(new, anchor, where, text)
                if st == 'pending' and text in src:
                    st = 'applied'
                states.append((label, st))
            if old:
                states.append(('older version of AY present', 'upgrade (%s)' % ', '.join(old)))
        out.append((rel, path, raw, crlf, src, new, states))
    return out


def atlas_state(root):
    dst = os.path.join(root, ATLAS_DST.replace('/', os.sep))
    if not os.path.exists(dst):
        return dst, 'NEW'
    return dst, ('same' if open(dst, 'rb').read() == open(ATLAS_SRC, 'rb').read() else 'CHANGE')


def bad_states(p):
    return [(rel, l, s) for rel, path, raw, crlf, src, new, states in p for l, s in states
            if s not in ('applied', 'pending') and not s.startswith('upgrade')]


def cmd_check(root):
    p = plan(root)
    for rel, path, raw, crlf, src, new, states in p:
        print('%s  (%s line endings)' % (rel, 'CRLF' if crlf else 'LF'))
        for label, st in states:
            print('    %-52s %s' % (label, st))
        if new != src and not bad_states([(rel, path, raw, crlf, src, new, states)]):
            sys.stdout.writelines(difflib.unified_diff(src.splitlines(True), new.splitlines(True),
                                                       'a/' + rel, 'b/' + rel, n=3))
        bak = path + BAK
        print('    backup: %s' % ('exists (kept as it is)' if os.path.exists(bak) else 'none yet (apply creates it)'))
    dst, st = atlas_state(root)
    print('%s  %s' % (ATLAS_DST, st))
    run = game_running()
    print('Civ4BeyondSword.exe running: %s' % {True: 'YES (apply / revert on the mod would refuse)', False: 'no',
                                              None: 'unknown'}[run])
    return 1 if bad_states(p) else 0


def is_live(root):
    """True if root is the game's mod folder (or inside it): only there can a running game be affected."""
    r = os.path.normcase(os.path.abspath(root))
    m = os.path.normcase(os.path.abspath(MOD))
    return r == m or r.startswith(m + os.sep)


def refuse_if_running(root):
    if not is_live(root):
        return False        # copies outside the mod (tests): no game reads them
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def cmd_apply(root):
    if refuse_if_running(root):
        return 2
    p = plan(root)
    bad = bad_states(p)
    if bad:
        for rel, l, s in bad:
            print('NOT APPLIED  %s  %s: %s' % (rel, l, s))
        return 1
    for rel, path, raw, crlf, src, new, states in p:
        if new == src:
            print('%s: already applied' % rel)
            continue
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
            note = 'backup %s created' % os.path.basename(path + BAK)
        else:
            note = 'existing backup kept'
        open(path, 'wb').write(encode(new, crlf))
        up = [s for l, s in states if s.startswith('upgrade')]
        print('%s: patched (%s%s)' % (rel, note, up and '; older version replaced' or ''))
    dst, st = atlas_state(root)
    if st != 'same':
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(ATLAS_SRC, dst)
    print('%s: %s' % (ATLAS_DST, {'NEW': 'installed', 'CHANGE': 'updated', 'same': 'already installed'}[st]))
    return 0


def cmd_revert(root):
    if refuse_if_running(root):
        return 2
    rc = 0
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        raw, src, crlf = read(path)
        new, old = strip_ours(src, rel)
        if BEGIN in new or END in new:
            print('%s: NOT REVERTED - a fenced block differs from this script; restore %s by hand' % (rel, path + BAK))
            rc = 1
            continue
        if new == src:
            print('%s: nothing to revert' % rel)
        else:
            open(path, 'wb').write(encode(new, crlf))
            print('%s: blocks removed%s' % (rel, old and ' (older version)' or ''))
        bak = path + BAK
        if os.path.exists(bak):
            if open(bak, 'rb').read() == open(path, 'rb').read():
                os.remove(bak)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file: other changes since it was taken)')
    dst, st = atlas_state(root)
    if st == 'same':
        os.remove(dst)
        print('%s: removed' % ATLAS_DST)
    elif st == 'CHANGE':
        print('%s: left in place (differs from the staged copy)' % ATLAS_DST)
    return rc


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
