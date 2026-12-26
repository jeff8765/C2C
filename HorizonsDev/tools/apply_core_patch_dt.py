# -*- coding: utf-8 -*-
"""Installer helper for batch DT (round 13 "Deep Time", HzDeepTime.py): its marked blocks in the mod's own files.

    python tools/apply_core_patch_dt.py check  [--root <mod root>] [--payload <dir>]   state + diff (read only)
    python tools/apply_core_patch_dt.py apply  [--root <mod root>] [--payload <dir>]   apply (idempotent)
    python tools/apply_core_patch_dt.py revert [--root <mod root>] [--payload <dir>]   take every DT block out

A tools-side core-patch script (tools agent of round 13, 2026-12-05; tools/hz_r13.TOOL_PATCHES['DT']), made from round
12's tools/apply_core_patch_kp.py (same rules, fence name "deeptime"). The payload (final/patches/DT as gathered, else
staging/DT/Python, else staging/DT/_work/blocks; --payload <dir> overrides):
  wrappers_DT.py        REQUIRED. The functions DT's triggers / events name (PythonCanDo, PythonCallback, the story
                        pacer): ONE block fenced "# horizons-deeptime begin / end", appended to
                        Assets/Python/EntryPoints/CvRandomEventInterface.py after the run of rounds 8, 9, 11, 12 blocks
                        (crescendo, firmament, grandeur, worldwright) and before TX's / AY's - the file then ends
                        "... original, DA, BA, LG, KP, DT, TX, AY" whichever script ran first.
  patch_init_DT.md      REQUIRED. Exactly one untyped ``` code block = one fenced block for Assets/Config/init.xml
                        (`<!-- horizons-deeptime begin -->` / `<!-- horizons-deeptime end -->` around the line
                        `\t<events module="HzDeepTime"/>`), inserted after the core line `\t<events module="WoodlandCycle"/>`
                        AND after the run of other horizons blocks there (JK's, KP's).
  patch_history_DT.md   OPTIONAL. The World tab of the History screen: insertions into JK's pack file
                        Assets/Python/Contrib/HzHistory.py in round 11's LG format (```file / ```anchor /
                        ```insert-after | ```insert-before blocks; the file block must name
                        Assets/Python/Contrib/HzHistory.py). Each inserted text is EXACTLY one fenced block
                        "# horizons-deeptime begin ... # horizons-deeptime end" (no blank lines outside the fences: revert
                        then needs no payload). Every anchor occurs exactly once, at a line start, and holds no fence.
                        final/ carries HzHistory.py with these insertions (gather_final, LG's contract), so the install
                        check compares it byte for byte.
Rules (KP's / JK's): pure insertions, revert = exactly the inserted text out; line ends never normalised (an anchor
matched in LF, else CRLF form, the block takes the matched line end; the REI wrapper takes the file's line end); an
older DT block is upgraded; a hand-edited fence = check exit 1, nothing changed; all files or none; backups
<file>.pre-horizons.bak once (never for the pack file HzHistory.py), deleted by revert when equal to the reverted
file; refuses on the mod while the game runs.
"""
import difflib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
BAK = '.pre-horizons.bak'
TAG = 'deeptime'
PAYLOAD_FILES = ('wrappers_DT.py', 'patch_init_DT.md')
OPTIONAL_FILES = ('patch_history_DT.md',)
PAYLOAD_DIRS = (os.path.join(HZ, 'final', 'patches', 'DT'), os.path.join(HZ, 'staging', 'DT', 'Python'),
                os.path.join(HZ, 'staging', 'DT', '_work', 'blocks'))
REI = 'Assets/Python/EntryPoints/CvRandomEventInterface.py'
INIT = 'Assets/Config/init.xml'
HIST = 'Assets/Python/Contrib/HzHistory.py'          # JK's pack file (no backup: the pack owns it)
INIT_ANCHOR = '\t<events module="WoodlandCycle"/>\n'
STAY_AFTER = ('crescendo', 'firmament', 'grandeur', 'worldwright')
MARK = r'(?:#|<!--) horizons-%s ' % TAG


def fence(eol, tag=TAG):
    e = re.escape(eol)
    mk = r'(?:#|<!--) horizons-%s ' % tag
    return (r'[ \t]*' + mk + r'begin[^\r\n]*' + e + r'(?:(?![ \t]*' + mk + r'(?:begin|end))[^\r\n]*' + e + r')*'
            r'[ \t]*' + mk + r'end[^\r\n]*' + e)


def other_block(eol):
    """one fenced block of ANOTHER horizons script (any name but ours), line-end eol"""
    e = re.escape(eol)
    return (r'[ \t]*(?:#|<!--) horizons-(?!%s )([a-z0-9-]+) begin[^\r\n]*' % TAG + e +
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


def parse_history(path):
    """[(anchor, 'before' | 'after', text)] (LF) of patch_history_DT.md (LG format)."""
    out, anchor, target = [], None, None
    for kind, body in re.findall(r'^```([a-z-]+)[ \t]*\n(.*?)^```[ \t]*$', _lf(path), re.M | re.S):
        if kind == 'file':
            target = body.strip()
            if target != HIST:
                raise ValueError('patch_history_DT.md: file block names %s - only %s is patched' % (target, HIST))
        elif kind == 'anchor':
            anchor = body
        elif kind in ('insert-before', 'insert-after'):
            if anchor is None or target is None:
                raise ValueError('patch_history_DT.md: an %s block without a file and an anchor before it' % kind)
            if not re.match(r'\A' + fence('\n') + r'\Z', body):
                raise ValueError('patch_history_DT.md: an inserted text is not exactly one fenced horizons-%s block' % TAG)
            if re.search(MARK, anchor) or 'CITYGOVERNOR' in anchor + body:
                raise ValueError('patch_history_DT.md: an anchor holds a fence (or a city governor marker is touched)')
            out.append((anchor, kind.split('-')[1], body))
            anchor = None
    if not out:
        raise ValueError('patch_history_DT.md: no insert block')
    return out


def patches(payload=None):
    """{file: payload} (LF) - REI: text, INIT: text, HIST (only with the optional file): [(anchor, where, text)].
    ValueError when the payload is incomplete or malformed."""
    d = payload_dir(payload)
    for f in PAYLOAD_FILES:
        if not os.path.isfile(os.path.join(d, f)):
            raise ValueError('payload file %s missing in %s' % (f, d))
    rei = _lf(os.path.join(d, 'wrappers_DT.py'))
    if not rei.endswith('\n'):
        rei += '\n'
    if not re.match(r'\A' + fence('\n') + r'\Z', rei):
        raise ValueError('wrappers_DT.py is not one fenced "# horizons-%s begin ... end" block' % TAG)
    blocks = re.findall(r'^```[ \t]*\n(.*?)^```[ \t]*$', _lf(os.path.join(d, 'patch_init_DT.md')), re.M | re.S)
    if len(blocks) != 1 or not re.match(r'\A' + fence('\n') + r'\Z', blocks[0]):
        raise ValueError('patch_init_DT.md must hold exactly one code block that is one fenced horizons-%s block' % TAG)
    out = {REI: rei, INIT: blocks[0]}
    h = os.path.join(d, OPTIONAL_FILES[0])
    if os.path.isfile(h):
        out[HIST] = parse_history(h)
    return out


def _eols(src):
    return ('\n', '\r\n') if '\r\n' in src else ('\n',)


def _eol_of(src):
    return '\r\n' if src.count('\r\n') * 2 > src.count('\n') else '\n'


def strip_ours(rel, src):
    """src without any DT block (current or older payload: any lines inside our fences)."""
    for eol in _eols(src):
        e = re.escape(eol)
        if rel == REI:
            src = re.sub(r'(?<![^\n])' + e + fence(eol), '', src)
            src = re.sub(r'(?<![^\n])' + fence(eol), '', src)
        elif rel == INIT:
            a = re.escape(INIT_ANCHOR.replace('\n', eol))
            src = re.sub(r'(?<![^\n])(' + a + r'(?:' + other_block(eol) + r')*)' + fence(eol), lambda m: m.group(1), src)
        else:                   # HIST: every inserted text is exactly one fenced block
            src = re.sub(r'(?<![^\n])' + fence(eol), '', src)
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


def _insert_one(src, anchor, where, text):
    for eol in _eols(src):
        a = anchor.replace('\n', eol)
        hits = [m.start() for m in re.finditer(r'(?<![^\n])' + re.escape(a), src)]
        if len(hits) == 1:
            j = hits[0] + (len(a) if where == 'after' else 0)
            return src[:j] + text.replace('\n', eol) + src[j:], 'pending'
        if len(hits) > 1:
            return src, 'ANCHOR FOUND %d TIMES' % len(hits)
    return src, 'ANCHOR NOT FOUND'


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
    elif rel == INIT:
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
    else:
        new, st = base, []
        for i, (anchor, where, block) in enumerate(text):
            new, s = _insert_one(new, anchor, where, block)
            st.append(('World tab, insertion %d (%s "%s")' % (i + 1, where, anchor.strip().splitlines()[0][:36]), s))
    if all(s == 'pending' for l, s in st):
        if new == src:
            st = [(l, 'applied') for l, s in st]
        elif base != src:
            st.append(('older DT block present', 'upgrade (taken out, the current one put in)'))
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
        return [(REI, None, None, None, [('payload', 'PAYLOAD PROBLEM: %s' % e)])]
    out = []
    for rel in [REI, INIT, HIST]:
        if rel not in allp:
            continue
        path = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(path):
            out.append((rel, path, None, None, [('the file', 'FILE NOT FOUND' + (' (batch JK not installed?)' if rel == HIST else ''))]))
            continue
        src = open(path, 'rb').read().decode('latin-1')
        new, st = patch_src(rel, src, allp[rel])
        out.append((rel, path, src, new, st))
    return out


def bad_states(p):
    return [(rel, l, s) for rel, path, src, new, st in p for l, s in st
            if s not in ('applied', 'pending') and not s.startswith('upgrade')]


def gather_final(final_assets_dir, payload_dir_=None):
    """tools/integrate.py gather (LG's contract): final/'s copy of JK's pack file HzHistory.py gets the World-tab
    insertions exactly as this script leaves it in the game. Idempotent. [lines]; ValueError when they do not apply."""
    d = payload_dir_ if payload_dir_ and all(os.path.isfile(os.path.join(payload_dir_, f)) for f in PAYLOAD_FILES) \
        else payload_dir()
    allp = patches(d)
    if HIST not in allp:
        return ['no patch_history_DT.md in the payload - HzHistory.py is not patched']
    path = os.path.join(final_assets_dir, *HIST.split('/')[1:])
    if not os.path.isfile(path):
        raise ValueError('final/Assets/Python/Contrib/HzHistory.py is absent - the World tab needs batch JK in final/')
    src = open(path, 'rb').read().decode('latin-1')
    new, st = patch_src(HIST, src, allp[HIST])
    bad = [(l, s) for l, s in st if s not in ('applied', 'pending') and not s.startswith('upgrade')]
    if bad:
        raise ValueError('HzHistory.py: %s' % '; '.join('%s: %s' % b for b in bad))
    if new == src:
        return ['final/Assets/Python/Contrib/HzHistory.py: the World-tab insertions are there already']
    write(path, new.encode('latin-1'))
    return ['final/Assets/Python/Contrib/HzHistory.py: %d World-tab insertions applied (as the install leaves it)' % len(st)]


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
            if src is not None and rel != HIST:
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
            note = 'pack file, no backup'
            if rel != HIST:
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
        for rel in (REI, INIT, HIST):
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
                print('%s: DT blocks removed' % rel)
            bak = path + BAK
            if rel != HIST and os.path.exists(bak):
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
