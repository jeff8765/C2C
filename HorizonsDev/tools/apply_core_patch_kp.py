# -*- coding: utf-8 -*-
"""Installer helper for batch KP (round 12 Act I, HzWorldwright.py): its two marked blocks in the mod's own files.

    python tools/apply_core_patch_kp.py check  [--root <mod root>] [--payload <dir>]   state + diff (read only)
    python tools/apply_core_patch_kp.py apply  [--root <mod root>] [--payload <dir>]   apply (idempotent)
    python tools/apply_core_patch_kp.py revert [--root <mod root>] [--payload <dir>]   take every KP block out

A tools-side core-patch script (r12-tools 2026-12-01; tools/hz_r12.TOOL_PATCHES['KP']), written to
staging/KP/_work/INSTALL_KP.md section 2. The payload (staging/KP/Python, or final/patches/KP as gathered):
  wrappers_KP.py      the story-pacer wrapper hzWorldwrightStoryTurn (KE's triggers name it): ONE block fenced
                      "# horizons-worldwright begin / end", appended to Assets/Python/EntryPoints/CvRandomEventInterface.py
                      as round 11's LG block is (apply_core_patch_lg.py): before the trailing run of other scripts'
                      "# horizons-<name> begin ... end" blocks, but after the blocks of rounds 8, 9 and 11 (crescendo,
                      firmament, grandeur) that stand in that run - the file then ends "... original, DA, BA, LG, KP,
                      TX, AY" whichever script ran first;
  patch_init_KP.md    the one fenced block (an untyped ``` code block) for Assets/Config/init.xml: inserted after the core
                      line `\t<events module="WoodlandCycle"/>` AND after any run of other "<!-- horizons-<name> begin
                      ... end -->" blocks there (JK's History line uses the same anchor: JK, KP in install order, each
                      removal byte exact whatever the order).
Rules as apply_core_patch_jk.py: pure insertions, revert = exactly the inserted text; line ends never normalised (the
anchor matched in LF, else CRLF form, the block takes the matched line end; the REI wrapper takes the file's line
end); an older KP block is upgraded; a hand-edited fence = check exit 1, nothing changed; all files or none; backups
<file>.pre-horizons.bak once, deleted by revert when equal to the reverted file; refuses on the mod while the game runs.
"""
import difflib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
BAK = '.pre-horizons.bak'
TAG = 'worldwright'
PAYLOAD_FILES = ('wrappers_KP.py', 'patch_init_KP.md')
PAYLOAD_DIRS = (os.path.join(HZ, 'final', 'patches', 'KP'), os.path.join(HZ, 'staging', 'KP', 'Python'))
REI = 'Assets/Python/EntryPoints/CvRandomEventInterface.py'
INIT = 'Assets/Config/init.xml'
FILES = [REI, INIT]
INIT_ANCHOR = '\t<events module="WoodlandCycle"/>\n'
STAY_AFTER = ('crescendo', 'firmament', 'grandeur')
LATER_TAGS = ('deeptime',)          # round 13: init.xml blocks that go after KP's (tools/apply_core_patch_dt.py)
MARK = r'(?:#|<!--) horizons-%s ' % TAG


def fence(eol, tag=TAG):
    e = re.escape(eol)
    mk = r'(?:#|<!--) horizons-%s ' % tag
    return (r'[ \t]*' + mk + r'begin[^\r\n]*' + e + r'(?:(?![ \t]*' + mk + r'(?:begin|end))[^\r\n]*' + e + r')*'
            r'[ \t]*' + mk + r'end[^\r\n]*' + e)


def other_block(eol):
    """one fenced block of ANOTHER horizons script (any name but ours), line-end eol"""
    e = re.escape(eol)
    # round 13 (tools, 2026-12-05): the blocks of LATER rounds (LATER_TAGS: DT's "deeptime") stand after KP's line, so
    # they are not part of the run KP's line goes behind - KP stays "applied" with DT in, in either install order
    return (r'[ \t]*(?:#|<!--) horizons-(?!(?:%s) )([a-z0-9-]+) begin[^\r\n]*' % '|'.join((TAG,) + LATER_TAGS) + e +
            r'(?:(?![ \t]*(?:#|<!--) horizons-)[^\r\n]*' + e + r')*[ \t]*(?:#|<!--) horizons-[a-z0-9-]+ end[^\r\n]*' + e)


def payload_dir(arg=None):
    if arg:
        return arg
    for d in PAYLOAD_DIRS:
        if all(os.path.isfile(os.path.join(d, f)) for f in PAYLOAD_FILES):
            return d
    return PAYLOAD_DIRS[-1]


def _lf(p):
    return open(p, 'rb').read().decode('latin-1').replace('\r\n', '\n')


def patches(payload=None):
    """{file: text (LF)} - ValueError when the payload is incomplete or malformed."""
    d = payload_dir(payload)
    for f in PAYLOAD_FILES:
        if not os.path.isfile(os.path.join(d, f)):
            raise ValueError('payload file %s missing in %s' % (f, d))
    rei = _lf(os.path.join(d, 'wrappers_KP.py'))
    if not rei.endswith('\n'):
        rei += '\n'
    if not re.match(r'\A' + fence('\n') + r'\Z', rei):
        raise ValueError('wrappers_KP.py is not one fenced "# horizons-%s begin ... end" block' % TAG)
    blocks = re.findall(r'^```[ \t]*\n(.*?)^```[ \t]*$', _lf(os.path.join(d, 'patch_init_KP.md')), re.M | re.S)
    if len(blocks) != 1 or not re.match(r'\A' + fence('\n') + r'\Z', blocks[0]):
        raise ValueError('patch_init_KP.md must hold exactly one code block that is one fenced horizons-%s block' % TAG)
    return {REI: rei, INIT: blocks[0]}


FALLBACK = {REI: '# horizons-%s begin\n# horizons-%s end\n' % (TAG, TAG),
            INIT: '\t<!-- horizons-%s begin -->\n\t<!-- horizons-%s end -->\n' % (TAG, TAG)}


def _eols(src):
    return ('\n', '\r\n') if '\r\n' in src else ('\n',)


def _eol_of(src):
    return '\r\n' if src.count('\r\n') * 2 > src.count('\n') else '\n'


def strip_ours(rel, src):
    """src without any KP block (current or older payload: any lines inside our fences)."""
    for eol in _eols(src):
        e = re.escape(eol)
        if rel == REI:
            # "\n" + our block, wherever it stands in the appended run
            src = re.sub(r'(?<![^\n])' + e + fence(eol), '', src)
            src = re.sub(r'(?<![^\n])' + fence(eol), '', src)
        else:
            a = re.escape(INIT_ANCHOR.replace('\n', eol))
            src = re.sub(r'(?<![^\n])(' + a + r'(?:' + other_block(eol) + r')*)' + fence(eol), lambda m: m.group(1), src)
    return src


TAIL_BLOCK = re.compile(r'\r?\n# horizons-([a-z0-9-]+) begin[^\n]*\n(?:(?!# horizons-)[^\n]*\n)*# horizons-\1 end\r?\n\Z')


def tail_start(src):
    pos = len(src)
    while True:
        m = TAIL_BLOCK.search(src[:pos])
        if not m or m.group(1) == TAG or m.group(1) in STAY_AFTER:
            return pos
        pos = m.start()


def has_marks(src):
    return re.search(r'(?m)^[ \t]*' + MARK + r'(?:begin|end)', src) is not None


def patch_src(rel, src, text):
    base = strip_ours(rel, src)
    if has_marks(base):
        return src, [('fence markers', 'MARKERS PRESENT BUT A BLOCK DIFFERS FROM THE PAYLOAD (edited by hand?)')]
    if rel == REI:
        eol = _eol_of(base)
        if not base.endswith(eol):
            return src, [('wrappers', 'FILE DOES NOT END WITH A NEWLINE')]
        j = tail_start(base)
        new = base[:j] + (eol + text).replace('\n', eol) + base[j:]
        st = [('wrappers (%d functions, after %s)' % (len(re.findall(r'(?m)^def ', text)), '/'.join(STAY_AFTER)), 'pending')]
    else:
        new, st = base, [('init.xml line (after WoodlandCycle and any other horizons block)', 'ANCHOR NOT FOUND')]
        for eol in _eols(base):
            a = INIT_ANCHOR.replace('\n', eol)
            hits = [m for m in re.finditer(r'(?<![^\n])' + re.escape(a) + r'(?:' + other_block(eol) + r')*', base)]
            if len(hits) == 1:
                j = hits[0].end()
                new = base[:j] + text.replace('\n', eol) + base[j:]
                st = [(st[0][0], 'pending')]
                break
            if len(hits) > 1:
                st = [(st[0][0], 'ANCHOR FOUND %d TIMES' % len(hits))]
                break
    if all(s == 'pending' for l, s in st):
        if new == src:
            st = [(l, 'applied') for l, s in st]
        elif base != src:
            st.append(('older KP block present', 'upgrade (taken out, the current one put in)'))
    return new, st


def write(path, data):
    tmp = path + '.hz-tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    if open(tmp, 'rb').read() != data:
        os.remove(tmp)
        raise IOError('could not write %s completely' % path)
    os.replace(tmp, path)


def plan(root, payload=None):
    try:
        allp = patches(payload)
    except ValueError as e:
        return [(FILES[0], None, None, None, [('payload', 'PAYLOAD PROBLEM: %s' % e)])]
    out = []
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(path):
            out.append((rel, path, None, None, [('the file', 'FILE NOT FOUND')]))
            continue
        src = open(path, 'rb').read().decode('latin-1')
        new, st = patch_src(rel, src, allp[rel])
        out.append((rel, path, src, new, st))
    return out


def bad_states(p):
    return [(rel, l, s) for rel, path, src, new, st in p for l, s in st
            if s not in ('applied', 'pending') and not s.startswith('upgrade')]


def game_running():
    try:
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return None
    return 'civ4beyondsword.exe' in out.lower()


def refuse_if_running(root):
    r = os.path.normcase(os.path.abspath(root))
    m = os.path.normcase(os.path.abspath(MOD))
    if not (r == m or r.startswith(m + os.sep)):
        return False
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def main(argv):
    root, payload = MOD, None
    args = list(argv)
    for flag in ('--root', '--payload'):
        if flag in args:
            i = args.index(flag)
            if flag == '--root':
                root = args[i + 1]
            else:
                payload = args[i + 1]
            del args[i:i + 2]
    mode = args[0] if args else 'check'
    print('mod root: %s' % root)
    if mode == 'check':
        p = plan(root, payload)
        bad = bad_states(p)
        print('payload: %s' % payload_dir(payload))
        for rel, path, src, new, st in p:
            print(rel)
            for l, s in st:
                print('    %-66s %s' % (l[:66], s))
            if src is not None and new != src and not [b for b in bad if b[0] == rel]:
                sys.stdout.writelines(l.replace('\r', '') for l in difflib.unified_diff(
                    src.splitlines(True), new.splitlines(True), 'a/' + rel, 'b/' + rel, n=2))
            if src is not None:
                print('    backup: %s' % ('exists (kept as it is)' if os.path.exists(path + BAK) else 'none yet (apply creates it)'))
        if bad:
            print('CHECK FAILED: %d problem(s) - apply would change nothing' % len(bad))
        return 1 if bad else 0
    if mode == 'apply':
        if refuse_if_running(root):
            return 2
        p = plan(root, payload)
        bad = bad_states(p)
        if bad:
            for rel, l, s in bad:
                print('NOT APPLIED  %s  %s: %s' % (rel, l, s))
            print('nothing was changed')
            return 1
        for rel, path, src, new, st in p:
            if new == src:
                print('%s: already applied' % rel)
                continue
            note = 'existing backup kept'
            if not os.path.exists(path + BAK):
                shutil.copy2(path, path + BAK)
                note = 'backup %s created' % os.path.basename(path + BAK)
            write(path, new.encode('latin-1'))
            print('%s: patched (%s)' % (rel, note))
        return 0
    if mode == 'revert':
        if refuse_if_running(root):
            return 2
        rc = 0
        for rel in FILES:
            path = os.path.join(root, rel.replace('/', os.sep))
            if not os.path.isfile(path):
                print('%s: not there - nothing to revert' % rel)
                continue
            src = open(path, 'rb').read().decode('latin-1')
            new = strip_ours(rel, src)
            if has_marks(new):
                print('%s: NOT REVERTED - a fenced block differs from the payload; restore it by hand' % rel)
                rc = 1
                continue
            if new == src:
                print('%s: nothing to revert' % rel)
            else:
                write(path, new.encode('latin-1'))
                print('%s: KP blocks removed' % rel)
            bak = path + BAK
            if os.path.exists(bak):
                if open(bak, 'rb').read() == open(path, 'rb').read():
                    os.remove(bak)
                    print('    backup identical to the reverted file: removed')
                else:
                    print('    backup kept (it differs from the reverted file: other patches of the pack)')
        return rc
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
