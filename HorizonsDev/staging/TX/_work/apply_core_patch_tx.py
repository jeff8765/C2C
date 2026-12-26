# -*- coding: utf-8 -*-
"""Installer helper for batch TX (round 7 "Tapestry"): the changes to the mod's own Python.

    python apply_core_patch_tx.py check  [--root <mod root>]   state of every block + unified diff of what apply would do
    python apply_core_patch_tx.py apply  [--root <mod root>]   apply (backup <file>.pre-horizons.bak first; idempotent)
    python apply_core_patch_tx.py revert [--root <mod root>]   take the blocks out again (byte-identical to before)

What it does (all inserted text is fenced by "# horizons-tapestry begin" / "# horizons-tapestry end" lines):
  1. Assets/Python/EntryPoints/CvRandomEventInterface.py
       the wrappers hzTapestryCanOldBooks / hzTapestryCanDefer / hzTapestryDoOldBooks / hzTapestryOldBooksHelp
       (EVENTTRIGGER_HZ_OLD_BOOKS and its two events), hzTapestryStoryTurn (the pacer of the round-7 story triggers
       of batches ZA, ZB, ZC) and hzTapestryCanProspect / hzTapestryCanSend / hzTapestryDoProspect /
       hzTapestryProspectHelp (EVENTTRIGGER_HZ_PROSPECTORS and its two events), appended at the end of the file
  2. Assets/Python/Screens/Advisors/CvCivicsScreen.py
       after "import CivicData": CivicData = HzTapestry.CivicDisplay(CivicData) - the screen lists each civic category
       in the order of the tech tree; the lists of CivicData itself (also read by Revolution/RevUtils.py) are untouched
  3. Assets/Python/Screens/Advisors/CvForeignAdvisor.py
       drawInfo(), after "w = 20*dx + 32": a column title for every civic category beyond the fifteen the header names,
       and the row that much wider (HzTapestry.civicColumns)
  4. Assets/Python/Contrib/DynamicCivNames.py
       onBeginPlayerTurn(): the loop over the stored civic list stops at the end of that list (a civic category added
       to a running game) - the same as looping over min(len(prevCivics), number of categories)
  5. Assets/Python/Contrib/HzTapestry.py              copied from HorizonsDev/staging/TX/Python/Contrib (new file)

Every change is a pure insertion after a unique anchor (1: at the end of the file); nothing of the mod's own text is
changed, so revert = removing exactly the inserted text. An anchor that is not found exactly once, a missing file or
a fenced block that differs from this script makes check exit 1 and apply change NOTHING (all files or none).
The original of each patched file is kept as <file>.pre-horizons.bak unless such a backup already exists (it is then
left as it is and never overwritten), so `integrate.py uninstall` restores it. revert deletes the backup when the
reverted file is identical to it, and HzTapestry.py when it is identical to the staged copy. Line endings (LF or
CRLF) and tab indentation are kept; the files are handled as latin-1 bytes.

Living with the other patch scripts of the pack:
  * staging/AY/_work/apply_core_patch_ay.py also appends a block at the end of CvRandomEventInterface.py and takes
    its block out and appends it again on every apply. This script therefore puts its own block BEFORE any trailing
    run of other "# horizons-<name> begin ... end" blocks: whichever script runs first, the file ends "... original,
    TX block, AY block", and a second run of either script changes nothing. Both remove exactly their own text, so
    apply and revert work in any order.
  * tools/core_patch.py keeps "# Horizons (batch XX) begin / end" blocks in DynamicCivNames.py (other lines, other
    markers); neither script touches the other's block.
Every version of TX's blocks this script ever wrote is known to it (OLD_PATCHES: versions 1 and 2 of the wrappers
block, from before the story pacer and before the Prospectors): apply takes an old version out and puts the current
one in its place; revert takes out any version. Both are byte-exact.

apply / revert on the mod itself refuse to run while Civ4BeyondSword.exe is running (the game would keep the old
modules in memory, and the mod's own rule is never to edit Assets/Python under a running game); with --root pointing
at a copy OUTSIDE the mod folder (the tests, the validator's scratch copy) no game can be affected and the check is
skipped.
"""
import difflib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TX = os.path.dirname(HERE)
MOD = os.path.dirname(os.path.dirname(os.path.dirname(TX)))     # HorizonsDev/staging/TX -> mod root
BAK = '.pre-horizons.bak'
BEGIN = '# horizons-tapestry begin'
END = '# horizons-tapestry end'
TAP_SRC = os.path.join(TX, 'Python', 'Contrib', 'HzTapestry.py')
TAP_DST = 'Assets/Python/Contrib/HzTapestry.py'

REI = 'Assets/Python/EntryPoints/CvRandomEventInterface.py'
CIVICS = 'Assets/Python/Screens/Advisors/CvCivicsScreen.py'
FOREIGN = 'Assets/Python/Screens/Advisors/CvForeignAdvisor.py'
NAMES = 'Assets/Python/Contrib/DynamicCivNames.py'

A_CIVICS = 'import HandleInputUtil\nimport CivicData\n'
A_FOREIGN = ('\t\t\t[dx*2,\tTRNSLTR.getText("TXT_KEY_PEDIA_FAV_CIVIC", ())\t\t\t\t]\n'
             '\t\t)\n'
             '\t\tw = 20*dx + 32\n')
A_NAMES = ('\t\t\tprevCivics = SDTK.sdObjectGetVal("Revolution", pPlayer, \'CivicList\')\n'
           '\t\t\tif not prevCivics == None:\n'
           '\t\t\t\tfor i in xrange(GC.getNumCivicOptionInfos()):\n')

# The wrappers block of CvRandomEventInterface.py, written out literally. Version 3 (2026-11-14: the Prospectors
# joined the Old Books and the story pacer).
REI_BLOCK = (
    '\n'
    + BEGIN + ' - the Old Books, the story pacer, the Prospectors (Contrib\\HzTapestry.py)\n'
    '######## HORIZONS TAPESTRY: THE OLD BOOKS, THE STORY PACER, THE PROSPECTORS ########\n'
    '# The DLL looks these functions up by name in this module. Each imports HzTapestry lazily; HzTapestry catches\n'
    '# its own errors, and nothing can leave these functions. If the module cannot be imported or fails:\n'
    '#   the Old Books (EVENTTRIGGER_HZ_OLD_BOOKS, EVENT_HZ_OLD_BOOKS_1 / _2): the event and its second choice are\n'
    '#   not possible, nothing is granted, the help text is empty;\n'
    '#   the story pacer (PythonCanDo of the round-7 story triggers EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME>): True -\n'
    '#   an unpaced story is better than one that never comes;\n'
    '#   the Prospectors (EVENTTRIGGER_HZ_PROSPECTORS, EVENT_HZ_PROSPECTORS_1 / _2): the event and its first choice\n'
    '#   are not possible, nothing is placed, the help text is empty.\n'
    'def hzTapestryCanOldBooks(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.canOldBooks(argsList)\n'
    '\texcept:\n'
    '\t\treturn False\n'
    '\n'
    'def hzTapestryCanDefer(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.canDefer(argsList)\n'
    '\texcept:\n'
    '\t\treturn False\n'
    '\n'
    'def hzTapestryDoOldBooks(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\tHzTapestry.doOldBooks(argsList)\n'
    '\texcept:\n'
    '\t\tpass\n'
    '\n'
    'def hzTapestryOldBooksHelp(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.getOldBooksHelp(argsList)\n'
    '\texcept:\n'
    '\t\treturn u""\n'
    '\n'
    'def hzTapestryStoryTurn(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.storyTurn(argsList)\n'
    '\texcept:\n'
    '\t\treturn True\n'
    '\n'
    'def hzTapestryCanProspect(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.canProspect(argsList)\n'
    '\texcept:\n'
    '\t\treturn False\n'
    '\n'
    'def hzTapestryCanSend(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.canSend(argsList)\n'
    '\texcept:\n'
    '\t\treturn False\n'
    '\n'
    'def hzTapestryDoProspect(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\tHzTapestry.doProspect(argsList)\n'
    '\texcept:\n'
    '\t\tpass\n'
    '\n'
    'def hzTapestryProspectHelp(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.getProspectHelp(argsList)\n'
    '\texcept:\n'
    '\t\treturn u""\n'
    + END + '\n')

# Version 2 of the wrappers block (2026-11-14: the Old Books and the story pacer), exactly as it was written.
REI_BLOCK_V2 = (
    '\n'
    + BEGIN + ' - the Old Books, the story pacer (Contrib\\HzTapestry.py)\n'
    '######## HORIZONS TAPESTRY: THE OLD BOOKS, THE STORY PACER ########\n'
    '# The DLL looks these functions up by name in this module. Each imports HzTapestry lazily; HzTapestry catches\n'
    '# its own errors, and nothing can leave these functions. If the module cannot be imported or fails:\n'
    '#   the Old Books (EVENTTRIGGER_HZ_OLD_BOOKS, EVENT_HZ_OLD_BOOKS_1 / _2): the event and its second choice are\n'
    '#   not possible, nothing is granted, the help text is empty;\n'
    '#   the story pacer (PythonCanDo of the round-7 story triggers EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME>): True -\n'
    '#   an unpaced story is better than one that never comes.\n'
    'def hzTapestryCanOldBooks(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.canOldBooks(argsList)\n'
    '\texcept:\n'
    '\t\treturn False\n'
    '\n'
    'def hzTapestryCanDefer(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.canDefer(argsList)\n'
    '\texcept:\n'
    '\t\treturn False\n'
    '\n'
    'def hzTapestryDoOldBooks(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\tHzTapestry.doOldBooks(argsList)\n'
    '\texcept:\n'
    '\t\tpass\n'
    '\n'
    'def hzTapestryOldBooksHelp(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.getOldBooksHelp(argsList)\n'
    '\texcept:\n'
    '\t\treturn u""\n'
    '\n'
    'def hzTapestryStoryTurn(argsList):\n'
    '\ttry:\n'
    '\t\timport HzTapestry\n'
    '\t\treturn HzTapestry.storyTurn(argsList)\n'
    '\texcept:\n'
    '\t\treturn True\n'
    + END + '\n')

# Version 1 of the wrappers block (2026-11-14, before the story pacer), exactly as it was written.
REI_BLOCK_V1 = (
     '\n'
     + BEGIN + ' - the Old Books (Contrib\\HzTapestry.py)\n'
     '######## HORIZONS TAPESTRY: THE OLD BOOKS ########\n'
     '# The DLL looks these functions up by name in this module (EVENTTRIGGER_HZ_OLD_BOOKS, EVENT_HZ_OLD_BOOKS_1 / _2).\n'
     '# Each imports HzTapestry lazily; HzTapestry catches its own errors, and nothing can leave these functions: if\n'
     '# the module cannot be imported or fails, the event and its second choice are not possible, nothing is granted,\n'
     '# the help text is empty.\n'
     'def hzTapestryCanOldBooks(argsList):\n'
     '\ttry:\n'
     '\t\timport HzTapestry\n'
     '\t\treturn HzTapestry.canOldBooks(argsList)\n'
     '\texcept:\n'
     '\t\treturn False\n'
     '\n'
     'def hzTapestryCanDefer(argsList):\n'
     '\ttry:\n'
     '\t\timport HzTapestry\n'
     '\t\treturn HzTapestry.canDefer(argsList)\n'
     '\texcept:\n'
     '\t\treturn False\n'
     '\n'
     'def hzTapestryDoOldBooks(argsList):\n'
     '\ttry:\n'
     '\t\timport HzTapestry\n'
     '\t\tHzTapestry.doOldBooks(argsList)\n'
     '\texcept:\n'
     '\t\tpass\n'
     '\n'
     'def hzTapestryOldBooksHelp(argsList):\n'
     '\ttry:\n'
     '\t\timport HzTapestry\n'
     '\t\treturn HzTapestry.getOldBooksHelp(argsList)\n'
     '\texcept:\n'
     '\t\treturn u""\n'
     + END + '\n')

# (file, label, anchor, 'after' | 'end', text). 'after': the anchor must occur exactly once in the file and the text
# goes right behind it. 'end': the text goes to the end of the file (which must end with a newline), before any
# trailing blocks of other Horizons patch scripts. Texts are written with \n and tabs.
PATCHES = [
    (REI, 'wrappers: Old Books, story pacer, Prospectors (9 functions)', None, 'end', REI_BLOCK),
    (CIVICS, 'civics screen: categories in tech-tree order (display copy)', A_CIVICS, 'after',
     BEGIN + ' - this screen lists each civic category in the order of the tech tree (Contrib\\HzTapestry.py):\n'
     '# civics without a technology first, then by the grid column of their technology, ties in index order. Only the\n'
     '# name CivicData of THIS module is rebound, to a stand-in that hands out a sorted COPY of CivicData.civicLists;\n'
     '# the lists themselves (also read by Revolution\\RevUtils.py) stay in index order. Every entry keeps its civic id.\n'
     '# Without HzTapestry the screen works as before.\n'
     'try:\n'
     '\timport HzTapestry\n'
     '\tCivicData = HzTapestry.CivicDisplay(CivicData)\n'
     'except:\n'
     '\tpass\n'
     + END + '\n'),
    (FOREIGN, 'foreign advisor, Info tab: a title for every civic category', A_FOREIGN, 'after',
     '\t\t' + BEGIN + ' - a column title for every civic category beyond the fifteen named above, and the\n'
     '\t\t# row that much wider (Contrib\\HzTapestry.py, civicColumns: TXT_KEY_CIVICOPTION_ABBR_<type>, else the first\n'
     '\t\t# four letters of the name). Without HzTapestry, or with fifteen categories, nothing changes.\n'
     '\t\ttry:\n'
     '\t\t\timport HzTapestry\n'
     '\t\t\taColTuple, w = HzTapestry.civicColumns(aColTuple, w, dx, iCivicOptions)\n'
     '\t\texcept:\n'
     '\t\t\tpass\n'
     '\t\t' + END + '\n'),
    (NAMES, 'dynamic civ names: a stored civic list that is shorter', A_NAMES, 'after',
     '\t\t\t\t\t' + BEGIN + ' - a civic category added to a running game: the stored list is shorter than the\n'
     '\t\t\t\t\t# number of categories. Compare what was stored = loop over min(len(prevCivics), number of categories).\n'
     '\t\t\t\t\tif i >= len(prevCivics):\n'
     '\t\t\t\t\t\tbreak\n'
     '\t\t\t\t\t' + END + '\n'),
]

# Every earlier version of a block, exactly as it was written into the files (taken out by apply and revert).
OLD_PATCHES = [
    (REI, 'v1 wrappers (the Old Books only)', None, 'end', REI_BLOCK_V1),
    (REI, 'v2 wrappers (the Old Books and the story pacer)', None, 'end', REI_BLOCK_V2),
]
FILES = [REI, CIVICS, FOREIGN, NAMES]

# a top-level block another Horizons patch script appended: "\n# horizons-<name> begin ...\n ... # horizons-<name> end\n"
TAIL_BLOCK = re.compile(r'\n# horizons-([a-z0-9-]+) begin[^\n]*\n(?:(?!# horizons-)[^\n]*\n)*# horizons-\1 end\n\Z')
OK_STATES = ('applied', 'pending')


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


def write(path, data):
    """Complete or not at all: the new bytes go to a temporary file beside the target, which is then replaced."""
    tmp = path + '.hz-tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    if open(tmp, 'rb').read() != data:
        os.remove(tmp)
        raise IOError('could not write %s completely' % path)
    os.replace(tmp, path)


def tail_start(src):
    """Where the trailing run of other scripts' appended blocks begins (len(src) if the file does not end with one)."""
    pos = len(src)
    while True:
        m = TAIL_BLOCK.search(src[:pos])
        if not m or m.group(1) == 'tapestry':
            return pos
        pos = m.start()


def insert_one(src, anchor, where, text):
    """Returns (new text, state) for one patch on src (LF text)."""
    if text in src:
        return src, 'applied'
    if where == 'end':
        if not src.endswith('\n'):
            return src, 'FILE DOES NOT END WITH A NEWLINE'
        j = tail_start(src)
        return src[:j] + text + src[j:], 'pending'
    n = src.count(anchor)
    if n != 1:
        return src, 'ANCHOR FOUND %d TIMES' % n
    j = src.index(anchor) + len(anchor)
    return src[:j] + text + src[j:], 'pending'


def strip_ours(src, rel, current=True):
    """src without TX's blocks (current=False: without the older versions only); (text, [older-version labels found])."""
    old = []
    if current:
        for prel, label, anchor, where, text in PATCHES:
            if prel == rel and text in src:
                src = src.replace(text, '', 1)
    for prel, label, anchor, where, text in OLD_PATCHES:
        if prel == rel and text in src:
            src = src.replace(text, '', 1)
            old.append(label)
    return src, old


def plan(root):
    """Per file: (rel, path, raw bytes, crlf, current LF text, patched LF text, [(label, state)]).
    A block that is already in the file stays where it is; only missing blocks are inserted."""
    out = []
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(path):
            out.append((rel, path, None, False, None, None, [('the file', 'FILE NOT FOUND')]))
            continue
        raw, src, crlf = read(path)
        states = []
        new, old = strip_ours(src, rel, current=False)
        for prel, label, anchor, where, text in PATCHES:
            if prel != rel:
                continue
            new, st = insert_one(new, anchor, where, text)
            states.append((label, st))
        rest, _ = strip_ours(new, rel)
        if BEGIN in rest or END in rest:
            states.append(('fence markers', 'MARKERS PRESENT BUT A BLOCK DIFFERS FROM THIS SCRIPT (edited by hand?)'))
        if old:
            states.append(('older version of TX present', 'upgrade (%s)' % ', '.join(old)))
        out.append((rel, path, raw, crlf, src, new, states))
    return out


def tapestry_state(root):
    dst = os.path.join(root, TAP_DST.replace('/', os.sep))
    if not os.path.isfile(TAP_SRC):
        return dst, 'STAGED COPY MISSING'
    if not os.path.exists(dst):
        return dst, 'NEW'
    return dst, ('same' if open(dst, 'rb').read() == open(TAP_SRC, 'rb').read() else 'CHANGE')


def bad_states(p):
    return [(rel, l, s) for rel, path, raw, crlf, src, new, states in p for l, s in states
            if s not in OK_STATES and not s.startswith('upgrade')]


def is_live(root):
    """True if root is the game's mod folder (or inside it): only there can a running game be affected."""
    r = os.path.normcase(os.path.abspath(root))
    m = os.path.normcase(os.path.abspath(MOD))
    return r == m or r.startswith(m + os.sep)


def refuse_if_running(root):
    if not is_live(root):
        return False        # copies outside the mod (tests, the validator's scratch copy): no game reads them
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def cmd_check(root):
    p = plan(root)
    bad = bad_states(p)
    for rel, path, raw, crlf, src, new, states in p:
        if src is None:
            print('%s' % rel)
        else:
            print('%s  (%s line endings)' % (rel, 'CRLF' if crlf else 'LF'))
        for label, st in states:
            print('    %-62s %s' % (label, st))
        if src is None:
            continue
        if new != src and not [b for b in bad if b[0] == rel]:
            sys.stdout.writelines(difflib.unified_diff(src.splitlines(True), new.splitlines(True),
                                                       'a/' + rel, 'b/' + rel, n=3))
        bak = path + BAK
        print('    backup: %s' % ('exists (kept as it is)' if os.path.exists(bak) else 'none yet (apply creates it)'))
    dst, st = tapestry_state(root)
    print('%s  %s' % (TAP_DST, st))
    if st == 'STAGED COPY MISSING':
        bad.append((TAP_DST, 'the module', st))
    run = game_running()
    print('Civ4BeyondSword.exe running: %s' % {True: 'YES (apply / revert on the mod would refuse)', False: 'no',
                                              None: 'unknown'}[run])
    if bad:
        print('CHECK FAILED: %d problem(s) - apply would change nothing' % len(bad))
    return 1 if bad else 0


def cmd_apply(root):
    if refuse_if_running(root):
        return 2
    p = plan(root)
    bad = bad_states(p)
    dst, st = tapestry_state(root)
    if st == 'STAGED COPY MISSING':
        bad.append((TAP_DST, 'the module', '%s is missing' % TAP_SRC))
    if bad:
        for rel, l, s in bad:
            print('NOT APPLIED  %s  %s: %s' % (rel, l, s))
        print('nothing was changed')
        return 1
    # the module first: the blocks below must never call a module that is not there (they would step aside, but
    # the event would then silently not exist)
    if st != 'same':
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        write(dst, open(TAP_SRC, 'rb').read())
    print('%s: %s' % (TAP_DST, {'NEW': 'installed', 'CHANGE': 'updated', 'same': 'already installed'}[st]))
    for rel, path, raw, crlf, src, new, states in p:
        if new == src:
            print('%s: already applied' % rel)
            continue
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
            note = 'backup %s created' % os.path.basename(path + BAK)
        else:
            note = 'existing backup kept'
        write(path, encode(new, crlf))
        up = [s for l, s in states if s.startswith('upgrade')]
        print('%s: patched (%s%s)' % (rel, note, up and '; older version replaced' or ''))
    return 0


def cmd_revert(root):
    if refuse_if_running(root):
        return 2
    rc = 0
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(path):
            print('%s: not there - nothing to revert' % rel)
            continue
        raw, src, crlf = read(path)
        new, old = strip_ours(src, rel)
        if BEGIN in new or END in new:
            print('%s: NOT REVERTED - a fenced block differs from this script; restore %s by hand' % (rel, path + BAK))
            rc = 1
            continue
        if new == src:
            print('%s: nothing to revert' % rel)
        else:
            write(path, encode(new, crlf))
            print('%s: blocks removed%s' % (rel, old and ' (older version)' or ''))
        bak = path + BAK
        if os.path.exists(bak):
            if open(bak, 'rb').read() == open(path, 'rb').read():
                os.remove(bak)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file: other changes since it was taken)')
    dst, st = tapestry_state(root)
    if st == 'same':
        os.remove(dst)
        print('%s: removed' % TAP_DST)
    elif st == 'CHANGE':
        print('%s: left in place (differs from the staged copy)' % TAP_DST)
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
