# -*- coding: utf-8 -*-
"""Installer helper for batch SL (patch 16.1 "Sun Room", HzGrow.py): its one marked block in Assets/Config/init.xml.

    python tools/apply_core_patch_sl.py check  [--root <mod root>] [--payload <dir>]   state + diff (read only)
    python tools/apply_core_patch_sl.py apply  [--root <mod root>] [--payload <dir>]   apply (idempotent)
    python tools/apply_core_patch_sl.py revert [--root <mod root>] [--payload <dir>]   take the SL block out

r16-census, 2026-12-08, made from round 16's tools/apply_core_patch_sw.py (the same rules). STAGED in
content/r16/grow/layout/stageb/; Stage B copies it to HZ/tools and registers it as tools/hz_r16.TOOL_PATCHES['SL'].
The payload (final/patches/SL as gathered, else staging/SL/_work; --payload <dir> overrides) is ONE file:
  blocks_SL.md   exactly one ```xml code block = one block fenced `<!-- horizons-sunroom begin ... -->` /
                 `<!-- horizons-sunroom end -->` around `\t<events module="HzGrow"/>`, inserted DIRECTLY BEFORE the core
                 line `\t<events module="WoodlandCycle"/>`, i.e. before every horizons block (those follow that line;
                 BUG calls handlers in registration order: HzGrow must run first - INTERFACE_GROW.md section 3).
                 Not after it: JK's tool strips its block only when it stands directly after that line
                 (apply_core_patch_jk.py strip_ours / FALLBACK); before it, no other tool's anchor is touched.
Rules (SW's): pure insertion, revert = exactly the inserted text out; line ends never normalised; an older SL block is
upgraded; a hand-edited fence = check exit 1, nothing changed; backup <file>.pre-horizons.bak once, deleted by revert
when equal to the reverted file; refuses on the mod while the game runs."""
import difflib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
BAK = '.pre-horizons.bak'
TAG = 'sunroom'
PAYLOAD_FILES = ('blocks_SL.md',)
PAYLOAD_DIRS = (os.path.join(HZ, 'final', 'patches', 'SL'), os.path.join(HZ, 'staging', 'SL', '_work'))
INIT = 'Assets/Config/init.xml'
INIT_ANCHOR = '\t<events module="WoodlandCycle"/>\n'
MARK = r'(?:#|<!--) horizons-%s ' % TAG


def fence(eol, tag=TAG):
    e = re.escape(eol)
    mk = r'(?:#|<!--) horizons-%s ' % tag
    return (r'[ \t]*' + mk + r'begin[^\r\n]*' + e + r'(?:(?![ \t]*' + mk + r'(?:begin|end))[^\r\n]*' + e + r')*'
            r'[ \t]*' + mk + r'end[^\r\n]*' + e)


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
    """{INIT: text} (LF). ValueError when the payload is incomplete or malformed."""
    d = payload_dir(payload)
    for f in PAYLOAD_FILES:
        if not os.path.isfile(os.path.join(d, f)):
            raise ValueError('payload file %s missing in %s' % (f, d))
    md = _lf(os.path.join(d, 'blocks_SL.md'))
    xml = re.findall(r'^```xml[ \t]*\n(.*?)^```[ \t]*$', md, re.M | re.S)
    if len(xml) != 1 or not re.match(r'\A' + fence('\n') + r'\Z', xml[0]):
        raise ValueError('blocks_SL.md must hold exactly one ```xml block that is one fenced horizons-%s block' % TAG)
    if 'events module="HzGrow"' not in xml[0]:
        raise ValueError('blocks_SL.md: the xml block does not load HzGrow')
    return {INIT: xml[0]}


def _eols(src):
    return ('\n', '\r\n') if '\r\n' in src else ('\n',)


def strip_ours(src):
    """src without the SL block (current or older payload): the fence directly before the anchor line."""
    for eol in _eols(src):
        a = re.escape(INIT_ANCHOR.replace('\n', eol))
        src = re.sub(r'(?<![^\n])' + fence(eol) + r'(?=' + a + r')', '', src)
    return src


def has_marks(src):
    return re.search(r'(?m)^[ \t]*' + MARK + r'(?:begin|end)', src) is not None


def patch_src(src, text):
    base = strip_ours(src)
    if has_marks(base):
        return src, [('fence markers', 'MARKERS PRESENT BUT THE BLOCK IS NOT DIRECTLY BEFORE WoodlandCycle OR DIFFERS '
                      '(edited by hand?)')]
    new, st = base, [('init.xml line (directly before WoodlandCycle, before every horizons block)', 'ANCHOR NOT FOUND')]
    for eol in _eols(base):
        a = INIT_ANCHOR.replace('\n', eol)
        hits = [m for m in re.finditer(r'(?<![^\n])' + re.escape(a), base)]
        if len(hits) == 1:
            j = hits[0].start()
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
            st.append(('older SL block present', 'upgrade (taken out, the current one put in)'))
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
        return [(INIT, None, None, None, [('payload', 'PAYLOAD PROBLEM: %s' % e)])]
    path = os.path.join(root, INIT.replace('/', os.sep))
    if not os.path.isfile(path):
        return [(INIT, path, None, None, [('the file', 'FILE NOT FOUND')])]
    src = open(path, 'rb').read().decode('latin-1')
    new, st = patch_src(src, allp[INIT])
    return [(INIT, path, src, new, st)]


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
            if src is not None and new is not None and new != src and not bad:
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
        path = os.path.join(root, INIT.replace('/', os.sep))
        if not os.path.isfile(path):
            print('%s: not there - nothing to revert' % INIT)
            return 0
        src = open(path, 'rb').read().decode('latin-1')
        new = strip_ours(src)
        if has_marks(new):
            print('%s: NOT REVERTED - the fenced block is not where SL puts it; restore it by hand' % INIT)
            return 1
        if new == src:
            print('%s: nothing to revert' % INIT)
        else:
            write(path, new.encode('latin-1'))
            print('%s: SL block removed' % INIT)
        bak = path + BAK
        if os.path.exists(bak):
            if open(bak, 'rb').read() == open(path, 'rb').read():
                os.remove(bak)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file: other patches of the pack)')
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
