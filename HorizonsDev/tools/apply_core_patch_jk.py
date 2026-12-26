# -*- coding: utf-8 -*-
"""Installer helper for batch JK (round 12 Act III, the History screen): its marked blocks in the mod's own files.

    python tools/apply_core_patch_jk.py check  [--root <mod root>] [--payload <dir>]   state + diff (read only)
    python tools/apply_core_patch_jk.py apply  [--root <mod root>] [--payload <dir>]   apply (idempotent)
    python tools/apply_core_patch_jk.py revert [--root <mod root>] [--payload <dir>]   take every JK block out

A tools-side core-patch script (r12-tools 2026-12-01; round 8's TOOL_PATCHES precedent - DA - for a batch that
delivers its changes as descriptions), written to staging/JK/_work/INSTALL_JK.md section 2 from round 11's
staging/LG/_work/apply_core_patch_lg.py. The payload (two files of the LG format: ```file / ```anchor /
```insert-after | ```insert-before blocks):
    patch_mainui_JK.md   four insertions in Assets/Python/Screens/CvMainInterface.py (fences "# horizons-history begin"
                         / "# horizons-history end")
    patch_init_JK.md     one insertion in Assets/Config/init.xml (fences "<!-- horizons-history begin ... -->" /
                         "<!-- horizons-history end -->": XML comments)
Payload folder: --payload <dir>, else final/patches/JK (what the assembly gathered) when it holds both files, else
staging/JK/Python, else staging/JK/_work/blocks (where batch JK stages them today).

Rules (LG's, with the line-end rule of INSTALL_JK.md):
  * every change is a pure insertion at an anchor that occurs exactly once at the start of a line; revert removes
    exactly the inserted text, so it gives the file back byte for byte;
  * LINE ENDS ARE NEVER NORMALISED: an anchor is matched with LF line ends, else with CRLF ones (init.xml is LF except
    round 2's two lines and the anchor line before them, which end CRLF), and its block is inserted with the line end
    of the matched anchor;
  * apply first takes out any JK block (an older payload: same frame, other lines inside the fences = "upgrade") and
    inserts the current one; a fence left after that (edited by hand) makes check exit 1 and apply / revert change
    NOTHING in that file; apply is all files or none;
  * backups as LG's: <file>.pre-horizons.bak written once when absent, never overwritten; revert deletes a backup that
    equals the reverted file (the files' other backups - .pre-governor.bak, .pre-nwcap.bak, init.xml.pre-horizons2.bak -
    belong to other owners and are never touched);
  * coexists with the city governor's "# CITYGOVERNOR-..." blocks (HorizonsDev/governor/install_governor.py) in either
    order: no JK anchor is next to a governor block, each side strips only its own fences (proofs:
    staging/JK/_work/proof_blocks_jk.py; tools/r12proof/prove_jk.py on a sandbox with the real installer);
  * apply / revert on the mod itself refuse while Civ4BeyondSword.exe runs; with --root outside the mod folder
    (sandboxes) no game can be affected and the check is skipped.
"""
import difflib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
BAK = '.pre-horizons.bak'
TAG = 'history'
PAYLOAD_FILES = ('patch_mainui_JK.md', 'patch_init_JK.md')
PAYLOAD_DIRS = (os.path.join(HZ, 'final', 'patches', 'JK'), os.path.join(HZ, 'staging', 'JK', 'Python'),
                os.path.join(HZ, 'staging', 'JK', '_work', 'blocks'))
MAINUI = 'Assets/Python/Screens/CvMainInterface.py'
INIT = 'Assets/Config/init.xml'
FILES = [MAINUI, INIT]
MARK = r'(?:#|<!--) horizons-%s ' % TAG             # a fence line: "# horizons-history begin" or "<!-- horizons-history begin"
OK_STATES = ('applied', 'pending')


def fence(eol):
    e = re.escape(eol)
    return (r'[ \t]*' + MARK + r'begin[^\r\n]*' + e + r'(?:(?![ \t]*' + MARK + r'(?:begin|end))[^\r\n]*' + e + r')*'
            r'[ \t]*' + MARK + r'end[^\r\n]*' + e)


def payload_dir(arg=None):
    if arg:
        return arg
    for d in PAYLOAD_DIRS:
        if all(os.path.isfile(os.path.join(d, f)) for f in PAYLOAD_FILES):
            return d
    return PAYLOAD_DIRS[-1]


def parse_md(path):
    """[(file, anchor, 'before' | 'after', text)] (LF) from the code blocks of a payload file."""
    out, anchor, target = [], None, None
    src = open(path, 'rb').read().decode('latin-1').replace('\r\n', '\n')
    for kind, body in re.findall(r'^```([a-z-]+)[ \t]*\n(.*?)^```[ \t]*$', src, re.M | re.S):
        if kind == 'file':
            target = body.strip()
            if target not in FILES:
                raise ValueError('%s: file block names %s, which this script does not patch' % (os.path.basename(path), target))
        elif kind == 'anchor':
            anchor = body
        elif kind in ('insert-before', 'insert-after'):
            if anchor is None or target is None:
                raise ValueError('%s: an %s block without a file and an anchor before it' % (os.path.basename(path), kind))
            out.append((target, anchor, kind.split('-')[1], body))
            anchor = None
    if not out:
        raise ValueError('%s: no insert block' % os.path.basename(path))
    return out


def split_block(text, eol='\n'):
    """(pre, fenced, post): blank lines before and after ONE fenced region that makes up the rest of the text."""
    e = re.escape(eol)
    m = re.match(r'((?:[ \t]*' + e + r')*)(' + fence(eol) + r')((?:[ \t]*' + e + r')*)\Z', text)
    if not m:
        raise ValueError('an inserted text is not one fenced "horizons-%s begin ... end" block (blank lines around it only)' % TAG)
    return m.group(1), m.group(2), m.group(3)


def patches(payload=None):
    """{file: [(label, anchor, where, text)]} (LF texts). ValueError when the payload is incomplete or malformed."""
    d = payload_dir(payload)
    for f in PAYLOAD_FILES:
        if not os.path.isfile(os.path.join(d, f)):
            raise ValueError('payload file %s missing in %s' % (f, d))
    out = dict((rel, []) for rel in FILES)
    for md in PAYLOAD_FILES:
        for i, (target, anchor, where, text) in enumerate(parse_md(os.path.join(d, md))):
            out[target].append(('%s, insertion %d (%s "%s")' % (md, i + 1, where, anchor.strip().splitlines()[0][:40]),
                                anchor, where, text))
    for rel, ps in out.items():
        if not ps:
            raise ValueError('the payload has no insertion for %s' % rel)
        for label, anchor, where, text in ps:
            split_block(text)
            if re.search(MARK, anchor):
                raise ValueError('%s: an anchor holds a fence' % label)
            if 'CITYGOVERNOR' in text or 'CITYGOVERNOR' in anchor:
                raise ValueError('%s: touches a city governor marker' % label)
    return out


# revert without a payload (staging/JK and final/ both gone): the anchors and blank-line frames of the payload of
# 2026-12-01, written out literally; strip_ours needs only these - the lines inside the fences may be anything
_PY = '# horizons-history begin\n# horizons-history end\n'
FALLBACK = {
    MAINUI: [('button', '\t\tscreen.hide(btn)\n', 'after', '\t\t' + _PY),          # (anchor tail: frame-only revert)
             ('evalIFT', '\tdef showParallelMapsScreenButton(self):\n', 'before', '\t\t' + _PY + '\n'),
             ('hover', '\t\t\t\tself.updateTooltip(screen, "Debug screen")\n', 'after', '\t\t\t' + _PY),
             ('click', '\t\t\t\tUP.showDebugScreen()\n', 'after', '\t\t\t' + _PY)],
    INIT: [('init', '\t<events module="WoodlandCycle"/>\n', 'after',
            '\t<!-- horizons-history begin -->\n\t<!-- horizons-history end -->\n')],
}


def _at_line_start(anchor):
    return r'(?<![^\n])' + re.escape(anchor)


def _eols(src):
    return ('\n', '\r\n') if '\r\n' in src else ('\n',)


def strip_ours(src, ps):
    """src without any JK block of these patches (current or older payload: same frame, any lines in the fences), in
    either line-end form."""
    for label, anchor, where, text in ps:
        for eol in _eols(src):
            a, t = anchor.replace('\n', eol), text.replace('\n', eol)
            pre, fenced, post = split_block(t, eol)
            body = re.escape(pre) + fence(eol) + re.escape(post)
            if where == 'after':
                src = re.sub('(' + _at_line_start(a) + ')' + body, lambda m: m.group(1), src)
            else:
                src = re.sub(r'(?<![^\n])' + body + '(?=' + _at_line_start(a) + ')', '', src)
    return src


def insert_one(src, anchor, where, text):
    """Insert text at the anchor (LF form first, then CRLF); the block takes the matched anchor's line end."""
    for eol in _eols(src):
        a = anchor.replace('\n', eol)
        hits = [m.start() for m in re.finditer(_at_line_start(a), src)]
        if len(hits) == 1:
            j = hits[0] + (len(a) if where == 'after' else 0)
            return src[:j] + text.replace('\n', eol) + src[j:], 'pending'
        if len(hits) > 1:
            return src, 'ANCHOR FOUND %d TIMES' % len(hits)
    return src, 'ANCHOR NOT FOUND'


def has_marks(src):
    return re.search(r'(?m)^[ \t]*' + MARK + r'(?:begin|end)', src) is not None


def patch_src(rel, src, ps):
    """(new text, [(label, state)]) for one file's text (its own line ends)."""
    states = []
    base = strip_ours(src, ps)
    if has_marks(base):
        return src, [('fence markers', 'MARKERS PRESENT BUT A BLOCK DIFFERS FROM THE PAYLOAD (edited by hand?)')]
    new = base
    for label, anchor, where, text in ps:
        new, st = insert_one(new, anchor, where, text)
        states.append((label, st))
    if all(st == 'pending' for l, st in states):
        if new == src:
            states = [(l, 'applied') for l, st in states]
        elif base != src:
            states.append(('older JK block present', 'upgrade (taken out, the current one put in)'))
    return new, states


def patch_bytes(rel, raw, payload=None):
    """The patched bytes of one file (gather of final/ copies, tests). ValueError on a problem."""
    new, states = patch_src(rel, raw.decode('latin-1'), patches(payload)[rel])
    bad = [(l, s) for l, s in states if s not in OK_STATES and not s.startswith('upgrade')]
    if bad:
        raise ValueError('%s: %s' % (rel, '; '.join('%s: %s' % b for b in bad)))
    return new.encode('latin-1')


def write(path, data):
    """Complete or not at all: the new bytes go to a temporary file beside the target, which is then replaced."""
    tmp = path + '.hz-tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    if open(tmp, 'rb').read() != data:
        os.remove(tmp)
        raise IOError('could not write %s completely' % path)
    os.replace(tmp, path)


def plan(root, payload=None):
    """Per file: (rel, path, current text or None, patched text, [(label, state)])."""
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
        new, states = patch_src(rel, src, allp[rel])
        out.append((rel, path, src, new, states))
    return out


def bad_states(p):
    return [(rel, l, s) for rel, path, src, new, states in p for l, s in states
            if s not in OK_STATES and not s.startswith('upgrade')]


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


def refuse_if_running(root):
    if not is_live(root):
        return False
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def cmd_check(root, payload):
    p = plan(root, payload)
    bad = bad_states(p)
    print('payload: %s' % payload_dir(payload))
    for rel, path, src, new, states in p:
        print(rel)
        for label, st in states:
            print('    %-66s %s' % (label[:66], st))
        if src is None:
            continue
        if new != src and not [b for b in bad if b[0] == rel]:
            sys.stdout.writelines(l.replace('\r', '') for l in difflib.unified_diff(
                src.splitlines(True), new.splitlines(True), 'a/' + rel, 'b/' + rel, n=2))
        print('    backup: %s' % ('exists (kept as it is)' if os.path.exists(path + BAK) else 'none yet (apply creates it)'))
    if bad:
        print('CHECK FAILED: %d problem(s) - apply would change nothing' % len(bad))
    return 1 if bad else 0


def cmd_apply(root, payload):
    if refuse_if_running(root):
        return 2
    p = plan(root, payload)
    bad = bad_states(p)
    if bad:
        for rel, l, s in bad:
            print('NOT APPLIED  %s  %s: %s' % (rel, l, s))
        print('nothing was changed')
        return 1
    for rel, path, src, new, states in p:
        if new == src:
            print('%s: already applied' % rel)
            continue
        if not os.path.exists(path + BAK):
            shutil.copy2(path, path + BAK)
            note = 'backup %s created' % os.path.basename(path + BAK)
        else:
            note = 'existing backup kept'
        write(path, new.encode('latin-1'))
        up = [s for l, s in states if s.startswith('upgrade')]
        print('%s: patched (%s%s)' % (rel, note, '; older JK block replaced' if up else ''))
    return 0


def cmd_revert(root, payload):
    if refuse_if_running(root):
        return 2
    try:
        allp = patches(payload)
    except ValueError as e:
        print('payload not usable (%s) - reverting with the built-in frames of the JK blocks' % e)
        allp = FALLBACK
    rc = 0
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(path):
            print('%s: not there - nothing to revert' % rel)
            continue
        src = open(path, 'rb').read().decode('latin-1')
        new = strip_ours(src, allp[rel])
        if has_marks(new):
            print('%s: NOT REVERTED - a fenced block differs from the payload; restore it by hand' % rel)
            rc = 1
            continue
        if new == src:
            print('%s: nothing to revert' % rel)
        else:
            write(path, new.encode('latin-1'))
            print('%s: JK blocks removed' % rel)
        bak = path + BAK
        if os.path.exists(bak):
            if open(bak, 'rb').read() == open(path, 'rb').read():
                os.remove(bak)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file: other patches of the pack or the governor)')
    return rc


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
        return cmd_check(root, payload)
    if mode == 'apply':
        return cmd_apply(root, payload)
    if mode == 'revert':
        return cmd_revert(root, payload)
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
