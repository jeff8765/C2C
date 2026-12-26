# -*- coding: utf-8 -*-
"""Runs every offline test of batch TX's Python and writes py_check/test_output_tx.txt.

    python run_tests_tx.py [--no24] [--novalidate]

 A. apply_core_patch_tx.py on COPIES of the mod files it touches (a scratch folder outside the mod): apply, apply
    again, check, revert; together with AY's apply_core_patch_ay.py and tools/core_patch.py in every order; CRLF copies;
    a pre-existing backup; a hand-edited block; a missing anchor / file (nothing may change); the validator's way of
    asking for the hooks
 B. static checks: Python 2.4 screen of HzTapestry.py and of every inserted block, hooks named in the XML = functions the
    patch adds = functions of HzTapestry, text keys and placeholders, the event XML, the API calls in the DLL's
    binding tables
 C. stub_test_tx.py under Python 3 and inside the game's python24.dll (32-bit PowerShell host through QP's
    run_py24.ps1; the game is not started), results compared
 D. tools/hz_validate.py on staging/TX (informative for files of other authors in this batch)
Nothing under Assets is written: the live files are only read. The scratch folder is TX_SCRATCH or <temp>/hz_tx_tests.
"""
import ast, csv, io, os, re, shutil, subprocess, sys, tempfile

sys.dont_write_bytecode = True      # this run imports the patch script and tools/integrate.py: leave no .pyc behind
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
TX = os.path.dirname(WORK)
HZ = os.path.dirname(os.path.dirname(TX))
MOD = os.path.dirname(HZ)
SRC = os.path.join(HZ, 'engine', 'c2c', 'Sources')
SCRATCH = os.environ.get('TX_SCRATCH') or os.path.join(tempfile.gettempdir(), 'hz_tx_tests')
PATCH = os.path.join(WORK, 'apply_core_patch_tx.py')
AY_PATCH = os.path.join(HZ, 'staging', 'AY', '_work', 'apply_core_patch_ay.py')
CORE_PATCH = os.path.join(HZ, 'tools', 'core_patch.py')
# TX_SRC = a WORKING COPY of the batch folder (same layout: Python/Contrib, Modules/Horizons, XML/GameText/...,
# _work/bench): the module, the event files, the text file and the bench scenario are then read from there, so that
# a change can be tested before it is swapped into staging/TX. The patch script, integrate.py and the validator
# always work on the staged folder; a run with TX_SRC says so in its first line and in its result.
SRC_TX = os.environ.get('TX_SRC') or TX
TAP = os.path.join(SRC_TX, 'Python', 'Contrib', 'HzTapestry.py')
TRIGGERS = os.path.join(SRC_TX, 'Modules', 'Horizons', 'Horizons_TX_CIV4EventTriggerInfos.xml')
EVENTS = os.path.join(SRC_TX, 'Modules', 'Horizons', 'Horizons_TX_CIV4EventInfos.xml')
TEXTS = os.path.join(SRC_TX, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TX_CIV4GameText.xml')
PROBE = os.path.join(SRC_TX, '_work', 'bench', 'tapestry_probe.py')
REI = 'Assets/Python/EntryPoints/CvRandomEventInterface.py'
CIVICS = 'Assets/Python/Screens/Advisors/CvCivicsScreen.py'
FOREIGN = 'Assets/Python/Screens/Advisors/CvForeignAdvisor.py'
NAMES = 'Assets/Python/Contrib/DynamicCivNames.py'
NW = 'Assets/Python/Platyping/NaturalWonders.py'                 # AY's script also patches this one
CULTURE = 'Assets/Python/EntryPoints/CvCultureLinkInterface.py'  # core_patch.py also patches this one
MINE = (REI, CIVICS, FOREIGN, NAMES)
ALL = MINE + (NW, CULTURE)
DST_TAP = 'Assets/Python/Contrib/HzTapestry.py'
BAK = '.pre-horizons.bak'
OUT = os.path.join(HERE, 'test_output_tx.txt')
BEGIN = b'# horizons-tapestry begin'
END = b'# horizons-tapestry end'
# wrapper in CvRandomEventInterface.py -> the HzTapestry function it calls
HOOKS = {'hzTapestryCanOldBooks': 'canOldBooks', 'hzTapestryCanDefer': 'canDefer', 'hzTapestryDoOldBooks': 'doOldBooks',
         'hzTapestryOldBooksHelp': 'getOldBooksHelp', 'hzTapestryStoryTurn': 'storyTurn',
         'hzTapestryCanProspect': 'canProspect', 'hzTapestryCanSend': 'canSend', 'hzTapestryDoProspect': 'doProspect',
         'hzTapestryProspectHelp': 'getProspectHelp'}
# hooks that TX's own XML does not name (the story triggers of batches ZA, ZB, ZC do)
HOOKS_FOR_OTHERS = ['hzTapestryStoryTurn']
LOG = []
BAD = []


def say(s=''):
    LOG.append(s)
    print(s)


def check(cond, what):
    say(('  ok    ' if cond else '  FAIL  ') + what)
    if not cond:
        BAD.append(what)


def p(root, rel):
    return os.path.join(root, rel.replace('/', os.sep))


def rb(path):
    return open(path, 'rb').read()


def wb(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(data)


def run(script, mode, root, extra=()):
    r = subprocess.run([sys.executable, script, mode] + list(extra) + ['--root', root], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def original(rel):
    """The mod's own, unpatched file: the live backup where a Horizons patch is installed, else the live file."""
    live = p(MOD, rel)
    if os.path.exists(live + BAK):
        return rb(live + BAK)
    return rb(live)


def fresh(name, state='orig', crlf=False):
    """A sandbox. 'orig': the mod's own files, no backups. 'live': the files as they are installed today (AY's and
    core_patch's blocks in them) with their backups."""
    root = os.path.join(SCRATCH, name)
    if os.path.isdir(root):
        shutil.rmtree(root)
    for rel in ALL:
        if state == 'orig':
            data = original(rel)
        else:
            data = rb(p(MOD, rel))
            if os.path.exists(p(MOD, rel) + BAK):
                wb(p(root, rel) + BAK, rb(p(MOD, rel) + BAK))
        if crlf:
            data = data.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
        wb(p(root, rel), data)
    return root


def snap(root):
    out = {}
    for base, dirs, files in os.walk(root):
        for f in files:
            q = os.path.join(base, f)
            out[os.path.relpath(q, root).replace(os.sep, '/')] = rb(q)
    return out


def diff(a, b):
    """what differs between two snapshots, as a short text ('' = identical)"""
    d = []
    for k in sorted(set(a) | set(b)):
        if k not in a:
            d.append('+' + k)
        elif k not in b:
            d.append('-' + k)
        elif a[k] != b[k]:
            d.append('~' + k)
    return ' '.join(d)


def load_patch():
    import importlib.util
    spec = importlib.util.spec_from_file_location('acp_tx', PATCH)
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    return P


# ------------------------------------------------------------------------------------------------------------- A
def section_a(P):
    if SRC_TX != TX:
        say('** TX_SRC is set: HzTapestry.py, the event files, the text file and the bench scenario are read from the '
            'WORKING COPY %s - not from staging/TX **' % SRC_TX)
    say('== A. apply_core_patch_tx.py on copies of the files it touches (%s)' % SCRATCH)
    check(P.is_live(MOD) and P.is_live(os.path.join(MOD, 'Assets')) and not P.is_live(SCRATCH),
          'the running-game refusal covers the mod folder and nothing outside it (the copies are outside; game: %s)'
          % {True: 'RUNNING', False: 'not running', None: 'unknown'}[P.game_running()])
    live_state = dict((rel, 'has a .pre-horizons.bak' if os.path.exists(p(MOD, rel) + BAK) else 'no backup') for rel in MINE)
    say('        live files today: ' + '; '.join('%s %s' % (os.path.basename(k), v) for k, v in sorted(live_state.items())))
    ok = all(BEGIN not in rb(p(MOD, rel)) for rel in MINE) and not os.path.exists(p(MOD, DST_TAP))
    say('        TX in the live mod: %s' % ('not installed' if ok else 'INSTALLED (blocks or HzTapestry.py present)'))

    # ---- A1 the mod's own files
    say('')
    say('-- A1. the mod\'s own files (no other Horizons patch in them)')
    root = fresh('a1_orig')
    s0 = snap(root)
    rc, out = run(PATCH, 'check', root)
    check(rc == 0 and out.count('pending') == 4 and 'HzTapestry.py  NEW' in out and snap(root) == s0,
          'check: exit 0, four blocks pending, HzTapestry.py NEW; nothing written')
    rc, out = run(PATCH, 'apply', root)
    check(rc == 0, 'apply: exit 0')
    for line in out.strip().split('\n'):
        say('        | ' + line)
    s1 = snap(root)
    for rel in MINE:
        new = s1[rel]
        orig = s0[rel]
        added = [l for l in new.split(b'\n') if l not in orig.split(b'\n')]
        ol, nl, j = orig.split(b'\n'), new.split(b'\n'), 0
        for l in nl:
            if j < len(ol) and l == ol[j]:
                j += 1
        check(s1.get(rel + BAK) == orig and b'\r' not in new and new.count(BEGIN) == new.count(END) == 1
              and all(l == l.lstrip(b' ') for l in added) and j == len(ol),
              '%s: backup = the original byte for byte; LF kept; one fenced block; %d lines added, none indented with '
              'spaces; every original line still there in order (pure insertion)' % (os.path.basename(rel), len(added)))
    check(s1.get(DST_TAP) == rb(os.path.join(TX, 'Python', 'Contrib', 'HzTapestry.py')),
          'HzTapestry.py installed into Assets/Python/Contrib (= the staged copy)')
    check(sorted(set(s1) - set(s0)) == sorted([rel + BAK for rel in MINE] + [DST_TAP]),
          'new files: the four backups and HzTapestry.py, nothing else (no temporary file left)')
    rc, out = run(PATCH, 'apply', root)
    check(rc == 0 and out.count('already applied') == 4 and 'already installed' in out and snap(root) == s1,
          'apply a second time: "already applied" x 4, every byte as after the first time')
    rc, out = run(PATCH, 'check', root)
    check(rc == 0 and 'pending' not in out and out.count(' applied') == 4 and 'HzTapestry.py  same' in out,
          'check on the patched copy: every block "applied", HzTapestry.py same')
    rc, out = run(PATCH, 'revert', root)
    for line in out.strip().split('\n'):
        say('        | ' + line)
    check(rc == 0 and snap(root) == s0, 'revert: the whole tree is byte-identical to before (originals back, backups '
          'and HzTapestry.py gone)%s' % ('' if snap(root) == s0 else ' DIFF: ' + diff(s0, snap(root))))
    rc, out = run(PATCH, 'revert', root)
    check(rc == 0 and out.count('nothing to revert') == 4 and snap(root) == s0, 'revert a second time: nothing to revert')

    # ---- A1b an older version of TX's own wrappers block (version 1: without the story pacer)
    say('')
    say('-- A1b. a copy that carries version 1 of the wrappers block')
    root = fresh('a1b_v1')
    s0 = snap(root)
    run(PATCH, 'apply', root)
    s2 = snap(root)
    t = rb(p(root, REI)).decode('latin-1')
    old = [x for x in P.OLD_PATCHES if x[0] == REI]
    check(len(old) >= 1 and t.count(P.REI_BLOCK) == 1 and all(x[4] != P.REI_BLOCK and x[4].count(P.BEGIN) == 1 for x in old),
          'the script knows %d older version(s) of its wrappers block' % len(old))
    for prel, label, anchor, where, text in old:
        wb(p(root, REI), t.replace(P.REI_BLOCK, text).encode('latin-1'))
        rc, out = run(PATCH, 'check', root)
        ok1 = rc == 0 and 'upgrade (' in out
        rc, out = run(PATCH, 'apply', root)
        ok2 = rc == 0 and 'older version replaced' in out and snap(root) == s2
        wb(p(root, REI), t.replace(P.REI_BLOCK, text).encode('latin-1'))
        rc, out = run(PATCH, 'revert', root)
        ok3 = rc == 0 and snap(root) == s0
        check(ok1 and ok2 and ok3, '"%s" installed: check announces the upgrade; apply gives exactly the bytes of a '
              'fresh apply; revert of the old version gives the original tree' % label)
        run(PATCH, 'apply', root)

    # ---- A2 with AY's script, every order
    say('')
    say('-- A2. together with AY\'s apply_core_patch_ay.py (round 6), every order')
    canon = None
    for order in (('AY', 'TX', '-AY', '-TX'), ('AY', 'TX', '-TX', '-AY'), ('TX', 'AY', '-AY', '-TX'), ('TX', 'AY', '-TX', '-AY')):
        root = fresh('a2_' + '_'.join(o.replace('-', 'r') for o in order))
        s0 = snap(root)
        rcs = []
        both = None
        for step in order:
            script = AY_PATCH if step.endswith('AY') else PATCH
            rc, out = run(script, 'revert' if step.startswith('-') else 'apply', root)
            rcs.append(rc)
            if step == order[1]:
                both = snap(root)
                # with both in: a further apply of either script must change nothing
                rc1, o1 = run(AY_PATCH, 'apply', root)
                rc2, o2 = run(PATCH, 'apply', root)
                stable = rc1 == 0 and rc2 == 0 and snap(root) == both
                rc3, o3 = run(AY_PATCH, 'check', root)
                rc4, o4 = run(PATCH, 'check', root)
                seen = rc3 == 0 and rc4 == 0 and 'pending' not in o3 and 'pending' not in o4
        end = snap(root)
        check(rcs == [0, 0, 0, 0] and end == s0, '%s: every step exit 0, the tree is byte-identical to the start%s'
              % (', '.join(o.replace('-', 'revert ') if o.startswith('-') else 'apply ' + o for o in order),
                 '' if end == s0 else ' DIFF: ' + diff(s0, end)))
        check(stable and seen, '   with both applied: a further apply of AY or of TX changes nothing, and each '
              'script\'s check shows all its blocks applied')
        if canon is None:
            canon = both
        else:
            check(both[REI] == canon[REI], '   CvRandomEventInterface.py with both applied is the same bytes as in '
                  'the first order (original, TX block, AY block)')
    t = canon[REI]
    check(t.index(BEGIN) < t.index(b'\n# horizons-atlas begin') and t.rstrip().endswith(b'# horizons-atlas end'),
          'layout: the TX wrappers stand before AY\'s appended block, which stays last')

    # ---- A3 the files as installed today
    say('')
    say('-- A3. the files as they are installed today (AY\'s blocks, core_patch\'s blocks, their backups)')
    root = fresh('a3_live', 'live')
    s0 = snap(root)
    rc, out = run(PATCH, 'apply', root)
    s1 = snap(root)
    check(rc == 0 and all(s1[rel] != s0[rel] for rel in MINE), 'apply: exit 0, four files patched')
    kept = [rel for rel in MINE if rel + BAK in s0]
    check(all(s1[rel + BAK] == s0[rel + BAK] for rel in kept) and len(kept) >= 1,
          'existing backups (%s) are kept as they are; new backups for the others = the files as they were'
          % ', '.join(os.path.basename(k) for k in kept))
    check(all(s1[rel + BAK] == s0[rel] for rel in MINE if rel + BAK not in s0), '   (checked byte for byte)')
    rc, out = run(AY_PATCH, 'check', root)
    check(rc == 0 and 'pending' not in out and 'ANCHOR' not in out and 'MARKERS' not in out,
          'AY\'s check on the TX-patched copy: exit 0, nothing pending - its blocks are untouched')
    rc, out = run(AY_PATCH, 'apply', root)
    check(rc == 0 and dict((k, v) for k, v in snap(root).items() if 'HzAtlas' not in k) == s1,
          'AY\'s apply on the TX-patched copy changes no file (it only brings its HzAtlas.py into the copy)')
    if os.path.exists(p(root, 'Assets/Python/Contrib/HzAtlas.py')):
        os.remove(p(root, 'Assets/Python/Contrib/HzAtlas.py'))
    rc, out = run(CORE_PATCH, 'check', root, ['AP', 'AQ'])
    check(rc == 0 and out.count('unchanged') == 2, 'core_patch.py check (AP AQ) on the TX-patched copy: both files '
          'unchanged - its blocks are seen as they are')
    rc1, o1 = run(CORE_PATCH, 'revert', root, ['AP', 'AQ'])
    mid = snap(root)
    rc2, o2 = run(CORE_PATCH, 'apply', root, ['AP', 'AQ'])
    check(rc1 == 0 and rc2 == 0 and mid[NAMES] != s1[NAMES] and BEGIN in mid[NAMES] and snap(root) == s1,
          'core_patch.py revert AP AQ, then apply AP AQ on the TX-patched copy: its blocks go and come back, the TX '
          'block stays; the tree is byte-identical again')
    rc, out = run(PATCH, 'revert', root)
    check(rc == 0 and snap(root) == s0, 'TX revert: byte-identical to the installed state (the older backups stay, '
          'the new ones are gone)%s' % ('' if snap(root) == s0 else ' DIFF: ' + diff(s0, snap(root))))

    # ---- A4 line endings, backups, refusals
    say('')
    say('-- A4. CRLF copies, a foreign backup, a hand-edited block, missing anchors / files')
    root = fresh('a4_crlf', crlf=True)
    s0 = snap(root)
    rc, out = run(PATCH, 'apply', root)
    s1 = snap(root)
    check(rc == 0 and all(s1[rel].count(b'\n') == s1[rel].count(b'\r\n') and s1[rel] != s0[rel] for rel in MINE),
          'CRLF copies: patched with CRLF throughout')
    rc, out = run(PATCH, 'revert', root)
    check(rc == 0 and snap(root) == s0, 'CRLF copies: revert byte-identical')

    root = fresh('a4_bak')
    for rel in MINE:
        wb(p(root, rel) + BAK, b'an older backup\n')
    s0 = snap(root)
    run(PATCH, 'apply', root)
    check(all(rb(p(root, rel) + BAK) == b'an older backup\n' for rel in MINE), 'an existing backup is never overwritten')
    rc, out = run(PATCH, 'revert', root)
    check(rc == 0 and out.count('backup kept') == 4 and snap(root) == s0,
          'revert keeps a backup that differs from the reverted file; files byte-identical')

    root = fresh('a4_edit')
    run(PATCH, 'apply', root)
    t = rb(p(root, REI)).replace(b'\t\treturn HzTapestry.canDefer(argsList)\n', b'\t\treturn HzTapestry.canDefer(argsList) # edited\n')
    wb(p(root, REI), t)
    s1 = snap(root)
    rc, out = run(PATCH, 'check', root)
    check(rc == 1 and 'MARKERS PRESENT' in out and 'CHECK FAILED' in out, 'a hand-edited block: check reports it (exit 1)')
    rc, out = run(PATCH, 'apply', root)
    check(rc == 1 and 'NOT APPLIED' in out and snap(root) == s1, 'a hand-edited block: apply refuses and changes nothing')
    rc, out = run(PATCH, 'revert', root)
    s2 = snap(root)
    check(rc == 1 and 'NOT REVERTED' in out and s2[REI] == t and all(BEGIN not in s2[rel] for rel in MINE if rel != REI),
          'a hand-edited block: revert refuses that file (exit 1) and reverts the other three')

    for name, rel, old, new, want in (
            ('anchor0', FOREIGN, b'\t\tw = 20*dx + 32\n', b'\t\tw = 21*dx + 32\n', 'ANCHOR FOUND 0 TIMES'),
            ('anchor2', NAMES, None, None, 'ANCHOR FOUND 2 TIMES'),
            ('nofile', CIVICS, None, None, 'FILE NOT FOUND'),
            ('nonewline', REI, None, None, 'FILE DOES NOT END WITH A NEWLINE')):
        root = fresh('a4_' + name)
        if name == 'anchor0':
            t = rb(p(root, rel))
            wb(p(root, rel), t.replace(old, new))
            what = 'the anchor line of CvForeignAdvisor.py changed by the mod'
        elif name == 'anchor2':
            wb(p(root, rel), rb(p(root, rel)) + b'\ndef x():\n' + P.A_NAMES.encode('latin-1') + b'\t\t\t\t\tpass\n')
            what = 'the anchor of DynamicCivNames.py found twice'
        elif name == 'nofile':
            os.remove(p(root, rel))
            what = 'CvCivicsScreen.py missing'
        else:
            wb(p(root, rel), rb(p(root, rel)).rstrip(b'\n'))
            what = 'CvRandomEventInterface.py without a final newline'
        s0 = snap(root)
        rc1, o1 = run(PATCH, 'check', root)
        rc2, o2 = run(PATCH, 'apply', root)
        check(rc1 == 1 and want in o1 and rc2 == 1 and 'NOT APPLIED' in o2 and want in o2 and 'nothing was changed' in o2
              and snap(root) == s0, '%s: check exit 1 ("%s"), apply exit 1 and NOTHING changed in any file' % (what, want))

    # ---- A5 the validator's way
    say('')
    say('-- A5. as tools/integrate.py and tools/hz_validate.py ask for the hooks')
    check("'--root'" in io.open(PATCH, encoding='utf-8').read() and os.path.basename(PATCH).startswith('apply_core_patch_')
          and os.path.basename(os.path.dirname(PATCH)) == '_work',
          'the script is found by integrate.patch_scripts (staging/TX/_work/apply_core_patch_*.py) and takes --root')
    try:
        sys.path.insert(0, os.path.join(HZ, 'tools'))
        import integrate
        hooks = sorted(integrate.batch_hooks('TX'))
        check(hooks == sorted(HOOKS), 'integrate.batch_hooks("TX") (a scratch copy of the mod\'s Python, the script '
              'applied to it): %s' % ', '.join(hooks))
    except Exception as ex:
        say('        integrate.batch_hooks could not be asked (%s: %s) - not counted' % (type(ex).__name__, ex))

    # ---- the files for the interpreter tests
    d = os.path.join(SCRATCH, 'py')
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(d)
    shutil.copy2(TAP, os.path.join(d, 'HzTapestry.py'))
    root = fresh('py_orig')
    run(PATCH, 'apply', root)
    for rel in MINE:
        shutil.copy2(p(root, rel), os.path.join(d, os.path.basename(rel)))
        wb(os.path.join(d, os.path.basename(rel)[:-3] + '.orig.py'), original(rel))
    root = fresh('py_ay')
    run(AY_PATCH, 'apply', root)
    run(PATCH, 'apply', root)
    shutil.copy2(p(root, REI), os.path.join(d, 'CvRandomEventInterface.ay_tx.py'))
    root = fresh('py_live', 'live')
    run(PATCH, 'apply', root)
    shutil.copy2(p(root, NAMES), os.path.join(d, 'DynamicCivNames.live_tx.py'))
    for prel, label, anchor, where, text in P.PATCHES:
        key = {REI: 'rei', CIVICS: 'civics', FOREIGN: 'foreign', NAMES: 'names'}[prel]
        wb(os.path.join(d, 'block_%s.txt' % key), text.encode('latin-1'))
    probe = PROBE                                                     # the bench scenario (played in stub section 16)
    if os.path.isfile(probe):
        shutil.copy2(probe, os.path.join(d, 'tapestry_probe.py'))
    # the story triggers staged so far, in the order the game will index them (module files by name, entries in file
    # order) - for stub section 14
    types = []
    for b in ('ZA', 'ZB', 'ZC'):
        f = os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', 'Horizons_%s_CIV4EventTriggerInfos.xml' % b)
        if os.path.isfile(f):
            try:
                from lxml import etree
                for e in etree.parse(f, etree.XMLParser(remove_comments=True)).getroot().iter('{*}EventTriggerInfo'):
                    ty = e.find('{*}Type')
                    if ty is not None and ty.text:
                        types.append(ty.text.strip())
            except Exception as ex:
                say('        (staged %s trigger file not readable: %s)' % (b, ex))
    if types:
        wb(os.path.join(d, 'story_types.txt'), ('\n'.join(types) + '\n').encode('ascii'))
    return d


# ------------------------------------------------------------------------------------------------------------- B
BANNED_NODES = ('IfExp', 'With', 'AsyncWith', 'JoinedStr', 'FormattedValue', 'SetComp', 'DictComp', 'Set', 'Nonlocal',
                'Starred', 'YieldFrom', 'Await', 'AsyncFunctionDef', 'AsyncFor', 'NamedExpr', 'Match', 'MatMult',
                'GeneratorExp', 'Yield')
BANNED_CALLS = ('print', 'any', 'all', 'next', 'bytes', 'bytearray', 'format', 'exec', 'eval', 'open', 'input', 'min', 'max')
BANNED_ATTRS = ('format', 'partition', 'rpartition', 'items_view', 'isdisjoint')


def py24_problems(code, name):
    """What Python 2.4 would not take, or would do differently (the real proof is the python24.dll run of part C)."""
    probs = []
    try:
        code.encode('ascii')
    except UnicodeError:
        probs.append('non-ASCII character')
    for i, line in enumerate(code.split('\n')):
        if line[:len(line) - len(line.lstrip())].replace('\t', ''):
            probs.append('line %d is not indented with tabs only' % (i + 1))
        if line != line.rstrip():
            probs.append('trailing whitespace on line %d' % (i + 1))
    try:
        tree = ast.parse(code, name)
    except SyntaxError as ex:
        return probs + ['does not parse: %s' % ex]
    for node in ast.walk(tree):
        k = type(node).__name__
        if k in BANNED_NODES:
            probs.append('%s at line %d' % (k, getattr(node, 'lineno', 0)))
        if isinstance(node, ast.ExceptHandler) and node.name:
            probs.append('except ... as ... at line %d' % node.lineno)
        if isinstance(node, ast.Try) and node.finalbody:
            probs.append('try ... finally at line %d (with except: not before Python 2.5)' % node.lineno)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in BANNED_CALLS:
            probs.append('call of %s() at line %d' % (node.func.id, node.lineno))
        if isinstance(node, ast.Attribute) and node.attr in BANNED_ATTRS:
            probs.append('.%s at line %d' % (node.attr, node.lineno))
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            probs.append('"/" at line %d (Python 2.4 and 3 differ; use //)' % node.lineno)
        if isinstance(node, ast.ImportFrom) and node.level:
            probs.append('relative import at line %d' % node.lineno)
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.decorator_list:
            probs.append('decorator at line %d' % node.lineno)
        if isinstance(node, ast.FunctionDef):
            a = node.args
            if a.kwonlyargs or node.returns or any(x.annotation for x in a.args):
                probs.append('function %s: keyword-only arguments or annotations' % node.name)
        if isinstance(node, ast.Constant) and isinstance(node.value, bytes):
            probs.append('bytes constant at line %d' % node.lineno)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'startswith' \
                and node.args and isinstance(node.args[0], ast.Tuple):
            probs.append('str.startswith(tuple) at line %d (Python 2.5)' % node.lineno)
    return probs


def texts_of(path):
    from lxml import etree
    out = {}
    for t in etree.parse(path).getroot().iter('{*}TEXT'):
        out[t.find('{*}Tag').text] = t.find('{*}English').text
    return out


def section_b(P, d):
    from lxml import etree
    say('')
    say('== B. static checks')
    code = io.open(TAP, encoding='ascii').read()
    probs = py24_problems(code, 'HzTapestry.py')
    check(not probs, 'HzTapestry.py: ASCII, tabs only, nothing newer than Python 2.4' + (': ' + '; '.join(probs) if probs else ''))
    blocks = dict((prel, text) for prel, label, anchor, where, text in P.PATCHES)
    wrap = {
        REI: blocks[REI],
        CIVICS: 'import CivicData\n' + blocks[CIVICS],
        FOREIGN: 'def run(aColTuple, dx, iCivicOptions):\n\tif 1:\n\t\tw = 20*dx + 32\n' + blocks[FOREIGN] + '\t\treturn aColTuple, w\n',
        NAMES: ('def run(prevCivics, n, cur):\n\tif 1:\n\t\tif 1:\n\t\t\tif not prevCivics == None:\n\t\t\t\tfor i in xrange(n):\n'
                + blocks[NAMES] + '\t\t\t\t\tif not prevCivics[i] == cur[i]:\n\t\t\t\t\t\treturn 1\n'),
    }
    for rel in MINE:
        probs = py24_problems(wrap[rel], os.path.basename(rel))
        check(not probs, 'block for %s: ASCII, tabs only, nothing newer than Python 2.4' % os.path.basename(rel)
              + (': ' + '; '.join(probs) if probs else ''))
        t = blocks[rel]
        ind = t[:len(t) - len(t.lstrip('\n\t'))].lstrip('\n')
        check(t.count(P.BEGIN) == 1 and t.count(P.END) == 1 and t.endswith(ind + P.END + '\n')
              and t.lstrip('\n').startswith(ind + P.BEGIN + ' - '),
              '   one fence: starts with "%s - ...", ends with "%s"' % (P.BEGIN, P.END))

    # hooks: XML = wrappers = HzTapestry functions
    tree = ast.parse(code)
    funcs = set(n.name for n in tree.body if isinstance(n, ast.FunctionDef))
    wtree = ast.parse(blocks[REI])
    wrappers = dict((n.name, n) for n in wtree.body if isinstance(n, ast.FunctionDef))
    xml_hooks = {}
    for f in (TRIGGERS, EVENTS):
        for e in etree.parse(f).getroot().iter():
            tag = e.tag.split('}')[-1] if isinstance(e.tag, str) else ''
            if tag.startswith('Python'):
                xml_hooks.setdefault(e.text, []).append(tag)
    check(sorted(xml_hooks) == sorted(h for h in HOOKS if h not in HOOKS_FOR_OTHERS) and sorted(wrappers) == sorted(HOOKS),
          'the patch adds %d functions; TX\'s XML names all of them but %s (for the story batches): %s'
          % (len(wrappers), ', '.join(HOOKS_FOR_OTHERS), ', '.join('%s (%s)' % (k, '/'.join(v)) for k, v in sorted(xml_hooks.items()))))
    called = {}
    guarded = True
    for name, node in wrappers.items():
        for x in ast.walk(node):
            if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id == 'HzTapestry':
                called[name] = x.attr
        body = node.body
        if not (len(body) == 1 and isinstance(body[0], ast.Try) and len(body[0].handlers) == 1 and body[0].handlers[0].type is None
                and [a.arg for a in node.args.args] == ['argsList']):
            guarded = False
    want = dict(HOOKS)
    check(called == want and set(want.values()) <= funcs, 'each wrapper calls its HzTapestry function, and HzTapestry has it')
    check(guarded, 'each wrapper is one try / bare except around the import and the call, with the single argument argsList')
    entry = {}
    points = sorted(set(want.values())) + ['civicColumns']
    for n in tree.body:
        if isinstance(n, ast.FunctionDef) and n.name in points:
            entry[n.name] = (len(n.body) == 2 and isinstance(n.body[0], ast.Expr) and isinstance(n.body[1], ast.Try)
                             and n.body[1].handlers[0].type is None)
    check(len(entry) == len(points) and all(entry.values()), 'the entry points of HzTapestry (%s) are a docstring and one '
          'try / bare except' % ', '.join(points))
    check(set(('CivicDisplay',)) <= set(n.name for n in tree.body if isinstance(n, ast.ClassDef)) and 'sortCivicLists' in funcs
          and 'HzTapestry.CivicDisplay(CivicData)' in blocks[CIVICS] and 'HzTapestry.civicColumns(aColTuple, w, dx, iCivicOptions)' in blocks[FOREIGN],
          'the screen blocks call HzTapestry.CivicDisplay / HzTapestry.civicColumns, which exist')

    # texts
    tx = texts_of(TEXTS)
    used_py = set(re.findall(r'"(TXT_KEY_[A-Z0-9_]+)"', code)) - set(['TXT_KEY_CIVICOPTION_ABBR_', 'TXT_KEY_'])
    used_xml = set()
    for f in (TRIGGERS, EVENTS):
        used_xml.update(re.findall(r'>(TXT_KEY_[A-Z0-9_]+)<', io.open(f, encoding='utf-8').read()))
    check(used_py <= set(tx) and used_xml <= set(tx) and set(tx) == used_py | used_xml,
          'text keys: the %d of the XML and the %d of HzTapestry.py are all defined in the batch text file, and it '
          'defines nothing else' % (len(used_xml), len(used_py)))
    bad = [k for k, v in tx.items() if any(ord(ch) > 126 or ord(ch) < 32 for ch in v) or '[' in v or '<' in v or '&' in v]
    check(not bad, 'texts: plain ASCII, no brackets or markup' + (': ' + ', '.join(bad) if bad else ''))
    popup = ['TXT_KEY_EVENT_TRIGGER_HZ_OLD_BOOKS_1', 'TXT_KEY_EVENT_HZ_OLD_BOOKS_1', 'TXT_KEY_EVENT_HZ_OLD_BOOKS_2',
             'TXT_KEY_EVENT_TRIGGER_HZ_PROSPECTORS_1', 'TXT_KEY_EVENT_HZ_PROSPECTORS_1', 'TXT_KEY_EVENT_HZ_PROSPECTORS_2']
    noperc = [k for k in popup if '%' in tx.get(k, '%')]
    check(not noperc, 'the two popup texts and their four choices: no percent sign (the DLL formats the popup text)')
    body = tx.get('TXT_KEY_EVENT_TRIGGER_HZ_OLD_BOOKS_1', '')
    nSent = len(re.findall(r'[.!?](?:\s|$)', body))
    check(4 <= nSent <= 5 and 'may take a moment' in body and 'once' in body,
          'Old Books popup: %d sentences, %d words; says that entering may take a moment and that the offer is made once' % (nSent, len(body.split())))
    body = tx.get('TXT_KEY_EVENT_TRIGGER_HZ_PROSPECTORS_1', '')
    nSent = len(re.findall(r'[.!?](?:\s|$)', body))
    check(3 <= nSent <= 5 and 'whole world' in body, 'Prospectors popup: %d sentences, %d words; says that the answer '
          'holds for the whole world' % (nSent, len(body.split())))
    ph = dict((k, re.findall(r'%[ds]\d', v)) for k, v in tx.items())
    args = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == 'getText' \
                and node.args and isinstance(node.args[0], ast.Constant) and isinstance(node.args[1], ast.Tuple):
            args.setdefault(node.args[0].value, set()).add(len(node.args[1].elts))
    t1 = tx.get('TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP_TIME', '')
    t2 = tx.get('TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP', '')
    check(len(re.findall(r'[.!?](?:\s|$)', t1)) == 1 and 'up to a minute' in t1 and 'very large empire' in t1,
          'help of choice 1, the sentence on time (bench finding F2): one sentence, "%s"' % t1)
    check(len(re.findall(r'[.!?](?:\s|$)', t2)) == 1 and 'shared' in t2 and 'announcement' in t2 and 'Nothing is entered' in t2,
          'help of choice 2 (bench finding F1): one sentence on what a player who declines gets later, "%s"' % t2)
    want_ph = {'TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP': ['%d1'], 'TXT_KEY_HZ_TAPESTRY_AND_MORE': ['%d1'],
               'TXT_KEY_EVENT_HZ_OLD_BOOKS_1_HELP_TIME': [], 'TXT_KEY_EVENT_HZ_OLD_BOOKS_2_HELP': [],
               'TXT_KEY_HZ_TAPESTRY_OLD_BOOKS_DONE': ['%d1'], 'TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP': ['%d1'],
               'TXT_KEY_EVENT_HZ_PROSPECTORS_1_HELP_NONE': [], 'TXT_KEY_HZ_TAPESTRY_PROSPECT_DONE': ['%d1', '%d2'],
               'TXT_KEY_HZ_TAPESTRY_PROSPECT_NONE': [], 'TXT_KEY_HZ_TAPESTRY_PROSPECT_FOUND': ['%s1', '%d2']}
    badph = [k for k, v in want_ph.items() if ph.get(k) != v or args.get(k) != set([len(v)])]
    check(not badph and sorted(want_ph) == sorted(used_py) and all(not ph[k] for k in popup),
          'placeholders: each of the %d texts HzTapestry formats takes exactly the arguments it is given; the popup '
          'texts take none%s' % (len(want_ph), (' WRONG: ' + ', '.join(badph)) if badph else ''))

    # the event XML
    def entries(path, tag):
        out = []
        for e in etree.parse(path).getroot().iter('{*}' + tag):
            out.append([(c.tag.split('}')[-1], c) for c in e if isinstance(c.tag, str)])
        return out
    trg = dict((dict(e)['Type'].text, e) for e in entries(TRIGGERS, 'EventTriggerInfo'))
    check(sorted(trg) == ['EVENTTRIGGER_HZ_OLD_BOOKS', 'EVENTTRIGGER_HZ_PROSPECTORS'], 'two triggers: %s' % ', '.join(sorted(trg)))
    tags = dict(trg.get('EVENTTRIGGER_HZ_OLD_BOOKS', []))
    evs = [c.text for c in tags['Events']] if 'Events' in tags else []
    check(tags['iWeight'].text == '-1' and tags['bRecurring'].text == '0'
          and tags['iPercentGamesActive'].text == '100' and tags['bShowPlot'].text == '0' and evs == ['EVENT_HZ_OLD_BOOKS_1', 'EVENT_HZ_OLD_BOOKS_2']
          and tags['PythonCanDo'].text == 'hzTapestryCanOldBooks',
          'trigger EVENTTRIGGER_HZ_OLD_BOOKS: weight -1, not recurring, active in every game, choices 1 then 2, PythonCanDo')
    check(sorted(tags) == sorted(['Type', 'TriggerTexts', 'iPercentGamesActive', 'iWeight', 'Events', 'bRecurring', 'bShowPlot', 'PythonCanDo']),
          '   no technology, building, civic or any other condition in the XML, no bGlobal / bTeam, no picture (tags: %s)'
          % ', '.join(t for t, c in trg['EVENTTRIGGER_HZ_OLD_BOOKS']))
    ev = dict((dict(e)['Type'].text, dict(e)) for e in entries(EVENTS, 'EventInfo'))
    e1, e2 = ev.get('EVENT_HZ_OLD_BOOKS_1', {}), ev.get('EVENT_HZ_OLD_BOOKS_2', {})
    check(sorted(e1) == sorted(['Type', 'Description', 'PythonCallback', 'PythonHelp', 'Button', 'iAIValue'])
          and e1['PythonCallback'].text == 'hzTapestryDoOldBooks' and e1['PythonHelp'].text == 'hzTapestryOldBooksHelp',
          '   choice 1: callback and help, no PythonCanDo, no cost, no prerequisite - always possible (the leak rule)')
    check(sorted(e2) == sorted(['Type', 'Description', 'PythonCanDo', 'PythonHelp', 'Button', 'iAIValue'])
          and e2['PythonCanDo'].text == 'hzTapestryCanDefer' and e2['PythonHelp'].text == 'hzTapestryOldBooksHelp',
          '   choice 2: a PythonCanDo (human players) and a help text (the same hook as choice 1, which tells the two '
          'apart by the event), no effect at all')
    tags = dict(trg.get('EVENTTRIGGER_HZ_PROSPECTORS', []))
    evs = [c.text for c in tags['Events']] if 'Events' in tags else []
    check(tags['iWeight'].text == '-1' and tags['bRecurring'].text == '0' and tags['bGlobal'].text == '1'
          and tags['iPercentGamesActive'].text == '100' and tags['bShowPlot'].text == '0'
          and evs == ['EVENT_HZ_PROSPECTORS_1', 'EVENT_HZ_PROSPECTORS_2'] and tags['PythonCanDo'].text == 'hzTapestryCanProspect'
          and sorted(tags) == sorted(['Type', 'TriggerTexts', 'iPercentGamesActive', 'iWeight', 'Events', 'bRecurring', 'bGlobal', 'bShowPlot', 'PythonCanDo']),
          'trigger EVENTTRIGGER_HZ_PROSPECTORS: weight -1, not recurring, global (one answer for the world), choices 1 '
          'then 2, PythonCanDo, no other condition, no picture')
    p1, p2 = ev.get('EVENT_HZ_PROSPECTORS_1', {}), ev.get('EVENT_HZ_PROSPECTORS_2', {})
    check(sorted(p1) == sorted(['Type', 'Description', 'bGlobal', 'PythonCallback', 'PythonCanDo', 'PythonHelp', 'Button', 'iAIValue'])
          and p1['PythonCallback'].text == 'hzTapestryDoProspect' and p1['PythonCanDo'].text == 'hzTapestryCanSend'
          and p1['PythonHelp'].text == 'hzTapestryProspectHelp' and p1['bGlobal'].text == '1',
          '   choice 1: callback, help and a PythonCanDo (greyed when the map has no ground for the resources), global')
    check(sorted(p2) == sorted(['Type', 'Description', 'bGlobal', 'Button', 'iAIValue']) and p2['bGlobal'].text == '1',
          '   choice 2: no condition, no cost, no effect - always possible (the leak rule), global')
    check(sorted(ev) == ['EVENT_HZ_OLD_BOOKS_1', 'EVENT_HZ_OLD_BOOKS_2', 'EVENT_HZ_PROSPECTORS_1', 'EVENT_HZ_PROSPECTORS_2'],
          'four events, each offered by its trigger')

    # API calls
    api = [('CvPythonGlobalContextLoader.cpp', ['getNumTechInfos', 'getTechInfo', 'getPlayer', 'getTeam', 'getGame', 'getMAX_PC_PLAYERS',
                                                'getInfoTypeForString', 'getCivicOptionInfo', 'getNumEventTriggerInfos',
                                                'getEventTriggerInfo', 'getMap', 'getNumMapBonuses', 'getMapBonus', 'getBonusInfo',
                                                'getBonusClassInfo', 'getDefineINT', 'getNumTerrainInfos']),
           ('CyInfoInterface1.cpp', ['getType', 'getDescription', 'getButton', 'getGridX', 'getGridY', 'getPrereqOrTechs',
                                     'getPrereqAndTechs', 'getTechPrereq']),
           ('CyInfoInterface2.cpp', ['getPlacementOrder', 'getRandAppearance', 'getPercentPerPlayer', 'getTilesPer', 'getMinLandPercent',
                                     'getUniqueRange', 'getGroupRange', 'getGroupRand', 'getBonusClassType', 'getTechReveal',
                                     'isTerrain', 'isFeatureTerrain']),
           ('CyTeamInterface.cpp', ['isHasTech', 'setHasTech', 'isHuman']),
           ('CvPythonPlayerLoader.cpp', ['isAlive', 'isNPC', 'isHuman', 'getTeam', 'getTechScore', 'canResearch', 'getEventOccured']),
           ('CyGameInterface.cpp', ['getGameTurn', 'isNetworkMultiPlayer', 'getActivePlayer', 'GetWorldBuilderMode', 'countCivPlayersAlive',
                                    'getSorenRandNum', 'isOption']),
           ('CyMapInterface.cpp', ['plots', 'plot', 'numPlots', 'getGridWidth', 'getGridHeight', 'isWrapX', 'isWrapY', 'getWorldSize',
                                   'getNumBonuses', 'getNumBonusesOnLand']),
           ('CvPythonPlotLoader.cpp', ['getBonusType', 'setBonusType', 'getTerrainType', 'canHaveBonus', 'isCity', 'getImprovementType',
                                       'isWater', 'getArea', 'isRevealed'])]
    missing = []
    known = set()
    for f, names in api:
        s = io.open(os.path.join(SRC, f), encoding='latin-1').read()
        for n in names:
            known.add(n)
            if not re.search(r'\.def\(\s*"%s"' % re.escape(n), s):
                missing.append('%s in %s' % (n, f))
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            used.add(node.func.attr)
    local = set(['append', 'keys', 'items', 'sort', 'pop', 'extend', 'clear', 'get', 'write', 'startswith', 'join', 'print_exc',
                 'sendMessage', 'getText', 'isdigit'])
    unknown = sorted(used - known - local)
    check(not missing and not unknown, 'every engine call of HzTapestry.py is bound to Python in this DLL (%d names in %d binding files)%s%s'
          % (len(known), len(api), (' MISSING: ' + ', '.join(missing)) if missing else '', (' NOT IN THE TABLE: ' + ', '.join(unknown)) if unknown else ''))
    # the bench scenario: Python 2.4 syntax, and every method it calls exists - in the DLL's Python API (any .def of the
    # Cy* / CvPython* sources, as bench/api_names.py reads them), in Python's own types, in HzTapestry or among the wrappers
    probe = PROBE
    if os.path.isfile(probe):
        psrc = io.open(probe, encoding='ascii').read()
        probs = [x for x in py24_problems(psrc, 'tapestry_probe.py') if 'call of max()' not in x]
        allapi = set()
        for f in os.listdir(SRC):
            if (f.startswith('Cy') or f.startswith('CvPython')) and f.endswith('.cpp'):
                allapi.update(re.findall(r'\.def\(\s*"(\w+)"', io.open(os.path.join(SRC, f), encoding='latin-1').read()))
        pynames = set(dir(str) + dir(list) + dir(dict) + dir(tuple)) | set(['clock'])
        ptree = ast.parse(psrc)
        called = set(n.func.attr for n in ast.walk(ptree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute))
        strange = sorted(called - allapi - pynames - funcs - set(HOOKS))
        check(not probs and not strange, 'the bench scenario tapestry_probe.py: ASCII, tabs only, Python 2.4 syntax; each of '
              'the %d methods it calls is in the DLL\'s Python API, a Python method, a function of HzTapestry or a wrapper%s%s'
              % (len(called), (' PROBLEMS: ' + '; '.join(probs[:6])) if probs else '',
                 (' UNKNOWN: ' + ', '.join(strange)) if strange else ''))
        ptops = set(n.name for n in ptree.body if isinstance(n, ast.FunctionDef))
        check(set(['onStart', 'onTurn', 'onPlayerBegin', 'onPlayerEnd']) <= ptops,
              '   it defines the four callbacks the bench hook calls (onStart, onTurn, onPlayerBegin, onPlayerEnd)')
    enums = io.open(os.path.join(SRC, 'CvPythonEnumLoader.cpp'), encoding='latin-1').read()
    cyplot = io.open(os.path.join(SRC, 'CyPlot.cpp'), encoding='latin-1').read()
    cyglob = io.open(os.path.join(SRC, 'CyGlobalContext.cpp'), encoding='latin-1').read()
    cvbonus = io.open(os.path.join(SRC, 'CvBonusInfo.cpp'), encoding='latin-1').read()
    cvplot = io.open(os.path.join(SRC, 'CvPlot.cpp'), encoding='latin-1').read()
    mapgen = io.open(os.path.join(SRC, 'CvMapGenerator.cpp'), encoding='latin-1').read()
    check('.value("GAMEOPTION_MAP_MORE_RESOURCES", GAMEOPTION_MAP_MORE_RESOURCES)' in enums
          and 'bool CyPlot::canHaveBonus(int /*BonusTypes*/ eBonus, bool bIgnoreLatitude) const' in cyplot
          and 'pPlot.canHaveBonus(iBonus, bIgnoreLatitude)' in code and '.setBonusType(iBonus)' in code,
          'GameOptionTypes.GAMEOPTION_MAP_MORE_RESOURCES exists in Python; CyPlot::canHaveBonus(eBonus, bIgnoreLatitude) is '
          'called with two arguments, setBonusType with one')
    check('if (!isMapCategory(*this, bonus))' in cvplot and 'GC.getGame().getMapRandNum(m_iRandAppearance1, "random1")' in cvbonus
          and 'return (i > 0 && i < GC.getNumBonusClassInfos()' in cyglob
          and 'iBaseCount += iNumPossible * 1000 / (pBonusInfo.getTilesPer() * (GC.getMap().getWorldSize() + 7));' in mapgen
          and 'iRange0 += (GC.getMap().getWorldSize() + 1) / 2;' in mapgen and 'iRange1 += GC.getMap().getWorldSize();' in mapgen,
          'engine lines the Prospectors rest on are as read: the map-category test inside CvPlot::canHaveBonus; '
          'getRandAppearance rolls the map random generator; getBonusClassInfo(0) is not readable from Python; the '
          'count and range formulas of CvMapGenerator')
    # the order of the offers: how HzTapestry knows that a human player has made its choice
    cvplayer = io.open(os.path.join(SRC, 'CvPlayer.cpp'), encoding='latin-1').read()
    cypl = io.open(os.path.join(SRC, 'CyPlayer.cpp'), encoding='latin-1').read()
    cvteam = io.open(os.path.join(SRC, 'CvTeam.cpp'), encoding='latin-1').read()
    iApply = cvplayer.find('void CvPlayer::applyEvent(EventTypes eEvent, int iEventTriggeredId, bool bUpdateTrigger)')
    iFired = cvplayer.find('setTriggerFired(*pTriggeredData, true);', iApply)
    iOcc = cvplayer.find('setEventOccured(eEvent, *pTriggeredData);', iApply)
    iCall = cvplayer.find('Cy::call(PYRandomEventModule, kEvent.getPythonCallback(), Cy::Args() << eEvent << pTriggeredData);', iApply)
    check(0 < iApply < iFired < iOcc < iCall
          and 'if (it == m_mapEventsOccured.end() || ((it->second).m_bExpired && !bIncludeExpiredEvents) )' in cvplayer
          and 'return m_pPlayer->getEventOccured((EventTypes)eEvent);' in cypl
          and 'if (GC.getGame().getGameTurn() - kTriggeredData.m_iTurn > 2)' in cvplayer
          and 'setHasTech(eTech, true, NO_PLAYER, true, true);' in cvteam,
          'engine lines the order of the offers rests on are as read: applyEvent marks the trigger fired, then records '
          'the chosen event (either choice), then calls the callback; CyPlayer.getEventOccured shows the record until it '
          'expires, more than two game turns after the popup; tech sharing announces what it hands over')
    structs = io.open(os.path.join(SRC, 'CyStructsInterface1.cpp'), encoding='latin-1').read()
    check('def_readwrite("ePlayer", &EventTriggeredData::m_ePlayer)' in structs and 'def_readwrite("eTrigger", &EventTriggeredData::m_eTrigger)' in structs
          and 'registerAllowPyIntAsType<EventTriggerTypes>' in io.open(os.path.join(SRC, 'CvDLLPython.cpp'), encoding='latin-1').read(),
          'EventTriggeredData.ePlayer and .eTrigger are readable from Python (the only fields the hooks read)')
    cyteam = io.open(os.path.join(SRC, 'CyTeam.cpp'), encoding='latin-1').read()
    cyplayer = io.open(os.path.join(SRC, 'CyPlayer.cpp'), encoding='latin-1').read()
    m1 = re.search(r'void CyTeam::setHasTech\(([^)]*)\)', cyteam)
    m2 = re.search(r'bool CyPlayer::canResearch\(([^)]*)\)', cyplayer)
    sig1 = [x.split()[-1] for x in m1.group(1).split(',')] if m1 else []
    sig2 = [x.split()[-1] for x in m2.group(1).split(',')] if m2 else []
    check(sig1 == ['eIndex', 'bNewValue', 'ePlayer', 'bFirst', 'bAnnounce'] and sig2 == ['iTech', 'bRightNow', 'bSpecialRequirements']
          and 'pTeam.setHasTech(iTech, True, iPlayer, False, False)' in code and 'pPlayer.canResearch(j, False, False)' in code,
          'CyTeam::setHasTech(%s) is called (tech, True, player, False, False); CyPlayer::canResearch(%s) is called '
          '(tech, False, False)' % (', '.join(sig1), ', '.join(sig2)))
    cvteam = io.open(os.path.join(SRC, 'CvTeam.cpp'), encoding='latin-1').read()
    check('if (bFirst && GC.getGame().countKnownTechNumTeams(eTech) == 1)' in cvteam and 'if (bAnnounce)' in cvteam
          and 'techAcquired(eTech, getID(), ePlayer, bAnnounce)' in cvteam,
          'CvTeam::setHasTech: the first-discoverer branches hang on bFirst, the announcements on bAnnounce, and the '
          'Python event gets bAnnounce (no splash without it)')


# ------------------------------------------------------------------------------------------------------------- C
ERAS = ['PREHISTORIC', 'ANCIENT', 'CLASSICAL', 'MEDIEVAL', 'RENAISSANCE', 'INDUSTRIAL', 'ATOMIC', 'INFORMATION', 'NANOTECH',
        'TRANSHUMAN', 'GALACTIC', 'COSMIC', 'TRANSCENDENT', 'FUTURE']


def plan_graph(d):
    """The woven tree from content/r7/tech_graph.tsv (the live tree) and TECH_PLAN_R7.tsv, for stub section 12:
    type, x, y, disabled, era, OR (woven), AND (woven), OR (before), AND (before). Returns a note for the log."""
    r7 = os.path.join(HZ, 'content', 'r7')
    gp, pp = os.path.join(r7, 'tech_graph.tsv'), os.path.join(r7, 'TECH_PLAN_R7.tsv')
    if not (os.path.isfile(gp) and os.path.isfile(pp)):
        return 'tech_graph.tsv / TECH_PLAN_R7.tsv not found'
    try:
        old = []
        for r in csv.DictReader(io.open(gp, encoding='utf-8'), delimiter='\t'):
            old.append({'type': r['type'], 'x': int(r['x']), 'y': int(r['y']), 'dis': r['disabled'].strip() != '0',
                        'era': ERAS.index(r['era'].strip().replace('C2C_ERA_', '')), 'or': r['or'].split(), 'and': r['and'].split()})
        plan = list(csv.DictReader(io.open(pp, encoding='utf-8'), delimiter='\t'))
        after = dict((t['type'], {'or': list(t['or']), 'and': list(t['and'])}) for t in old)
        new = []
        probs = []
        newtypes = set(r['type'].strip() for r in plan)
        for r in plan:
            era = r['era'].strip()
            era = {'STELLAR': 'GALACTIC'}.get(era, era)
            new.append({'type': r['type'].strip(), 'x': int(r['x_new']), 'y': int(r['y']), 'dis': False, 'era': ERAS.index(era),
                        'or': r['or'].split(), 'and': r['and'].split()})
        for r in plan:
            n = r['type'].strip()
            for tok in r['required_by'].split():
                s, form = tok.split(':', 1)
                prev = None
                if '=' in form:
                    form, prev = form.split('=', 1)
                if form == 'n':
                    if s not in newtypes:
                        probs.append('%s: %s:n is not a new tech' % (n, s))
                    continue
                if s not in after:
                    probs.append('%s: required_by names unknown tech %s' % (n, s))
                    continue
                if form == 'c':
                    after[s]['and'].append(n)
                elif form in ('a', 'b'):
                    lst = after[s]['or' if form == 'a' else 'and']
                    if prev not in lst:
                        probs.append('%s: %s:%s=%s but %s is not in that list' % (n, s, form, prev, prev))
                        continue
                    lst[lst.index(prev)] = n
                else:
                    probs.append('%s: unknown form %s' % (n, tok))
        names = set(t['type'] for t in old) | newtypes
        for t in new:
            for q in t['or'] + t['and']:
                if q not in names:
                    probs.append('%s lists unknown tech %s' % (t['type'], q))
        if probs:
            return 'the plan does not apply cleanly to tech_graph.tsv (%d problems, first: %s) - section 12 skipped' % (len(probs), probs[0])
        lines = []
        for t in old:
            lines.append('\t'.join([t['type'], str(t['x']), str(t['y']), '1' if t['dis'] else '0', str(t['era']),
                                    ' '.join(after[t['type']]['or']), ' '.join(after[t['type']]['and']),
                                    ' '.join(t['or']), ' '.join(t['and'])]))
        for t in new:
            lines.append('\t'.join([t['type'], str(t['x']), str(t['y']), '0', str(t['era']), ' '.join(t['or']), ' '.join(t['and']), '', '']))
        wb(os.path.join(d, 'plan_graph.txt'), ('\n'.join(lines) + '\n').encode('ascii'))
        import time
        return 'the plan of %s: %d live techs + %d new' % (time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(pp))), len(old), len(new))
    except Exception as ex:
        return 'the plan could not be read (%s: %s) - section 12 skipped' % (type(ex).__name__, ex)


def section_c(d):
    say('')
    say('== C. stub_test_tx.py (fake engine objects)')
    say('  (%s)' % plan_graph(d))
    stub = os.path.join(HERE, 'stub_test_tx.py')
    out3 = os.path.join(SCRATCH, 'stub_out_py3.txt')
    out24 = os.path.join(SCRATCH, 'stub_out_py24.txt')
    for f in (out3, out24):
        if os.path.exists(f):
            os.remove(f)
    r = subprocess.run([sys.executable, stub, d, out3], capture_output=True, text=True)
    t3 = io.open(out3, encoding='ascii').read() if os.path.exists(out3) else ''
    check(r.returncode == 0 and 'RESULT: all' in t3,
          'Python 3 run: ' + (t3.strip().split('\n')[-1] if t3 else 'no output ' + r.stderr[-2500:]))
    t24 = ''
    if '--no24' not in sys.argv:
        ps32 = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'SysWOW64', 'WindowsPowerShell', 'v1.0', 'powershell.exe')
        r = subprocess.run([ps32, '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                            os.path.join(HZ, 'staging', 'QP', 'py_check', 'run_py24.ps1'),
                            '-Script', stub, '-Dir', d, '-Out', out24], capture_output=True, text=True)
        for line in (r.stdout or '').strip().split('\n'):
            say('  host: ' + line.strip())
        if r.stderr.strip():
            say('  host stderr: ' + r.stderr.strip()[-3000:])
        t24 = io.open(out24, encoding='ascii').read() if os.path.exists(out24) else ''
        check('RESULT: all' in t24, 'python24.dll run: ' + (t24.strip().split('\n')[-1] if t24 else 'no output'))
        check(t24.startswith('interpreter: Python 2.4'), 'that run really was Python 2.4: ' + (t24.split('\n')[0] if t24 else '-'))
    say('')
    say('---- python24 result ----' if t24 else '---- Python 3 result ----')
    for line in (t24 or t3).rstrip().split('\n'):
        say(line)
    if t24 and t3:
        lines24 = set(t24.split('\n'))
        a = [l for l in t3.split('\n')[1:] if 'use Python 2 syntax' not in l and '[time]' not in l]
        missing = [l for l in a if l not in lines24]
        say('')
        check(not missing, 'every result line of the Python 3 run (%d) is identical in the python24 run' % len(a))
        for l in missing:
            say('        differs: ' + l)


# ------------------------------------------------------------------------------------------------------------- D
def section_d():
    say('')
    say('== D. tools/hz_validate.py staging/TX')
    if '--novalidate' in sys.argv:
        say('  skipped (--novalidate)')
        return
    r = subprocess.run([sys.executable, os.path.join(HZ, 'tools', 'hz_validate.py'), TX], capture_output=True, text=True)
    out = (r.stdout + r.stderr).strip().split('\n')
    mine = [l for l in out if ('ERROR' in l or 'WARN' in l) and ('OLD_BOOKS' in l or 'PROSPECT' in l or 'Horizons_TX_CIV4Event' in l
                                                                 or 'hzTapestry' in l or 'Horizons_TX_CIV4GameText' in l)]
    for l in out[-6:]:
        say('  | ' + l)
    check(not mine, 'no ERROR or WARN line names the event files, hooks or texts of this author (exit code %d for the whole '
          'batch folder, which also holds the weave\'s technology files)' % r.returncode + ''.join('\n        ' + l for l in mine))


def main():
    os.makedirs(SCRATCH, exist_ok=True)
    P = load_patch()
    d = section_a(P)
    section_b(P, d)
    section_c(d)
    section_d()
    say('')
    say('RUN RESULT: %s%s' % ('all passed' if not BAD else '%d FAILED: %s' % (len(BAD), BAD),
                              '' if SRC_TX == TX else '  (a WORKING COPY was tested, not the staged files)'))
    if SRC_TX != TX:
        return 1 if BAD else 0          # the record of the staged state (test_output_tx.txt) is left as it is
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write('\n'.join(LOG) + '\n')
    return 1 if BAD else 0


if __name__ == '__main__':
    sys.exit(main())
