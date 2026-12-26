# -*- coding: utf-8 -*-
"""Installer helper for batch LG (round 11 "Grandeur"): the changes to the mod's own Python.

    python staging/LG/_work/apply_core_patch_lg.py check  [--root <mod root>] [--payload <dir>]   state + diff
    python staging/LG/_work/apply_core_patch_lg.py apply  [--root <mod root>] [--payload <dir>]   apply (idempotent)
    python staging/LG/_work/apply_core_patch_lg.py revert [--root <mod root>]                     take every LG block out

A staged core-patch script (tools/integrate.py finds every staging/<B>/_work/apply_core_patch_*.py that takes --root
and runs it in BATCHES order - LG is the round's last code before KZ: check before an install, apply after the files,
revert when the batch is removed). It is round 9's staging/BA/_work/apply_core_patch_ba.py with batch LG's payload and
fence; what it does (every inserted text is fenced by "# horizons-grandeur begin" / "# horizons-grandeur end" lines):
  1. Assets/Python/EntryPoints/CvRandomEventInterface.py   the 2 wrappers of wrappers_LG.py (hzGrandeurPulse,
       hzGrandeurStoryTurn), appended at the end of the file BEFORE the trailing run of other "# horizons-<name> begin
       ... end" blocks, but AFTER round 8's (crescendo) and round 9's (firmament) blocks when they stand in that run:
       the file then ends "... original, DA, BA, LG, TX, AY" whichever script ran first. DA's and BA's scripts (they
       insert before the trailing run but stop at their own block) find their blocks where they would put them, TX's
       and AY's find theirs after LG's - every one stays "applied" on every later install (proof: _work/proof_patch_lg).
  2. Assets/Python/Screens/Advisors/CvForeignAdvisor.py    one insertion (patch_screens_LG.md 1): the civic columns of
       the Info tab shrink so that 21 categories fit (DECISIONS_R11 6.6).
  3. Assets/Python/Screens/Advisors/CvCivicsScreen.py      one insertion (patch_screens_LG.md 2): the icon display's
       rows shrink when the longest category would run off the panel.
  4. Assets/Python/Contrib/HzTapestry.py                   two insertions (patch_hztapestry_LG.md): round 7's
       Prospectors leave the map resources of HzGrandeurData.PROSPECT (batch WM) out of their set. HzTapestry.py is a
       PACK file of batch TX (no backup): TX's script rewrites it at every install, DA's and BA's scripts patch it, and
       this one (after them in BATCHES) patches it again; gather_final() gives final/'s copy the same insertions.
Every change is a pure insertion at a unique anchor (an anchor must occur exactly once, at the start of a line), so
revert = removing exactly the inserted text, byte for byte. apply first takes out any LG block (an older payload: same
frame, other lines inside the fences - "upgrade") and then inserts the current one; a fence left over after that
(edited by hand) makes check exit 1 and apply / revert change NOTHING in that file. apply is all files or none. The
original of a mod file is kept as <file>.pre-horizons.bak unless a backup exists (never overwritten); revert deletes
a backup that equals the reverted file. Line endings (LF or CRLF) and tabs are kept; the files are handled as latin-1.
Payload: --payload <dir>, else final/patches/LG when it holds both files (what the assembly gathered), else
staging/LG/Python. apply / revert on the mod itself refuse while Civ4BeyondSword.exe runs; with --root outside the mod
folder (sandboxes, scratch copies) no game can be affected and the check is skipped.
HzGrandeur.py and HzGrandeurData.py are pack files (integrate.PACK_FILES), copied by the install like HzCrescendo*.py.
"""
import difflib, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))      # staging/LG/_work -> HorizonsDev
MOD = os.path.dirname(HZ)
BAK = '.pre-horizons.bak'
TAG = 'grandeur'
BEGIN = '# horizons-%s begin' % TAG
END = '# horizons-%s end' % TAG
PAYLOAD_FILES = ('wrappers_LG.py', 'patch_screens_LG.md', 'patch_hztapestry_LG.md')
FINAL_PAYLOAD = os.path.join(HZ, 'final', 'patches', 'LG')
STAGED_PAYLOAD = os.path.join(HZ, 'staging', 'LG', 'Python')
# blocks of the trailing run after which LG's wrappers go (earlier rounds' scripts that insert before the whole run)
STAY_AFTER = ('crescendo', 'firmament')

REI = 'Assets/Python/EntryPoints/CvRandomEventInterface.py'
FOREIGN = 'Assets/Python/Screens/Advisors/CvForeignAdvisor.py'
CIVICS = 'Assets/Python/Screens/Advisors/CvCivicsScreen.py'
TAPESTRY = 'Assets/Python/Contrib/HzTapestry.py'
FILES = [REI, FOREIGN, CIVICS, TAPESTRY]
PACK_OWNED = (TAPESTRY,)            # pack files: never a backup
OPTIONAL = (TAPESTRY,)              # absent = nothing to patch

FENCE = (r'[ \t]*# horizons-grandeur begin[^\n]*\n(?:(?![ \t]*# horizons-grandeur (?:begin|end))[^\n]*\n)*'
         r'[ \t]*# horizons-grandeur end[^\n]*\n')
# a top-level block another Horizons patch script appended (as in staging/TX/_work/apply_core_patch_tx.py)
TAIL_BLOCK = re.compile(r'\n# horizons-([a-z0-9-]+) begin[^\n]*\n(?:(?!# horizons-)[^\n]*\n)*# horizons-\1 end\n\Z')
OK_STATES = ('applied', 'pending', 'absent (nothing to patch)')


def payload_dir(arg=None):
    if arg:
        return arg
    if all(os.path.isfile(os.path.join(FINAL_PAYLOAD, f)) for f in PAYLOAD_FILES):
        return FINAL_PAYLOAD
    return STAGED_PAYLOAD


def _lf(path):
    return open(path, 'rb').read().decode('latin-1').replace('\r\n', '\n')


def parse_md(path):
    """[(file, anchor, 'before' | 'after', text)] from the ```file / ```anchor / ```insert-before / ```insert-after code
    blocks (a file block names the target of the anchors after it)."""
    out, anchor, target = [], None, None
    blocks = re.findall(r'^```([a-z-]+)[ \t]*\n(.*?)^```[ \t]*$', _lf(path), re.M | re.S)
    for kind, body in blocks:
        if kind == 'file':
            target = body.strip()
            if target not in FILES:
                raise ValueError('%s: file block names %s, which this script does not patch' % (
                    os.path.basename(path), target))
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


def split_block(text):
    """(pre, fenced, post): blank lines before and after ONE fenced region that makes up the rest of the text."""
    m = re.match(r'((?:[ \t]*\n)*)(' + FENCE + r')((?:[ \t]*\n)*)\Z', text)
    if not m:
        raise ValueError('an inserted text is not one fenced "%s ... %s" block (with blank lines around it only)'
                         % (BEGIN, END))
    return m.group(1), m.group(2), m.group(3)


def patches(payload=None):
    """{file: [(label, anchor, where, text)]} from the payload. ValueError when the payload is incomplete or malformed."""
    d = payload_dir(payload)
    for f in PAYLOAD_FILES:
        if not os.path.isfile(os.path.join(d, f)):
            raise ValueError('payload file %s missing in %s' % (f, d))
    rei = _lf(os.path.join(d, 'wrappers_LG.py'))
    if not rei.endswith('\n'):
        rei += '\n'
    out = {REI: [('wrappers (%d functions)' % len(re.findall(r'(?m)^def ', rei)), None, 'end', '\n' + rei)],
           FOREIGN: [], CIVICS: [], TAPESTRY: []}
    for md in ('patch_screens_LG.md', 'patch_hztapestry_LG.md'):
        for i, (target, anchor, where, text) in enumerate(parse_md(os.path.join(d, md))):
            out[target].append(('%s, insertion %d (%s "%s")' % (md, i + 1, where, anchor.strip().splitlines()[0][:40]),
                                anchor, where, text))
    for rel, ps in out.items():
        if not ps:
            raise ValueError('the payload has no insertion for %s' % rel)
        for label, anchor, where, text in ps:
            split_block(text)
            if anchor is not None and ('horizons-' + TAG) in anchor:
                raise ValueError('%s: an anchor holds a fence' % label)
    return out


# revert without a payload (staging/LG and final/ both gone): the anchors and the blank-line frames of the payload of
# 2026-11-28, written out literally. strip_ours needs only these - the lines inside the fences may be anything.
_DUMMY = BEGIN + '\n' + END + '\n'
FALLBACK = {
    REI: [('wrappers', None, 'end', '\n' + _DUMMY)],
    FOREIGN: [('foreign advisor', '\t\tdx = iSize0 + 8\n', 'after', '\t\t' + _DUMMY)],
    CIVICS: [('civics screen', '\t\tdx = iSize + 12\n', 'after', '\t\t' + _DUMMY)],
    TAPESTRY: [('tapestry 1', 'def _newMapBonuses():\n', 'before', _DUMMY + '\n\n'),
               ('tapestry 2', '\t\t_newBonusCache = out\n', 'before', '\t\t' + _DUMMY)],
}


def _at_line_start(anchor):
    return r'(?<![^\n])' + re.escape(anchor)


def strip_ours(src, ps):
    """src without any LG block of these patches (current or older payload: same frame, any lines in the fences)."""
    for label, anchor, where, text in ps:
        pre, fenced, post = split_block(text)
        body = re.escape(pre) + FENCE + re.escape(post)
        if where == 'after':
            src = re.sub('(' + _at_line_start(anchor) + ')' + body, lambda m: m.group(1), src)
        elif where == 'before':
            src = re.sub(r'(?<![^\n])' + body + '(?=' + _at_line_start(anchor) + ')', '', src)
        else:
            src = re.sub(r'(?<![^\n])' + re.escape(pre) + r'# horizons-grandeur begin[^\n]*\n'
                         r'(?:(?!# horizons-)[^\n]*\n)*# horizons-grandeur end[^\n]*\n' + re.escape(post), '', src)
    return src


def tail_start(src):
    """Where LG's block goes: the start of the trailing run of other scripts' appended blocks, but after a block of
    STAY_AFTER that stands in that run (len(src) if the file does not end with such a block)."""
    pos = len(src)
    while True:
        m = TAIL_BLOCK.search(src[:pos])
        if not m or m.group(1) == TAG or m.group(1) in STAY_AFTER:
            return pos
        pos = m.start()


def insert_one(src, anchor, where, text):
    if where == 'end':
        if not src.endswith('\n'):
            return src, 'FILE DOES NOT END WITH A NEWLINE'
        j = tail_start(src)
        return src[:j] + text + src[j:], 'pending'
    hits = [m.start() for m in re.finditer(_at_line_start(anchor), src)]
    if len(hits) != 1:
        return src, 'ANCHOR FOUND %d TIMES' % len(hits)
    j = hits[0] + (len(anchor) if where == 'after' else 0)
    return src[:j] + text + src[j:], 'pending'


def patch_lf(rel, src, ps):
    """(new LF text, [(label, state)]) for one file's LF text."""
    states = []
    base = strip_ours(src, ps)
    if BEGIN in base or END in base:
        return src, [('fence markers', 'MARKERS PRESENT BUT A BLOCK DIFFERS FROM THE PAYLOAD (edited by hand?)')]
    new = base
    for label, anchor, where, text in ps:
        new, st = insert_one(new, anchor, where, text)
        states.append((label, st))
    if all(st == 'pending' for l, st in states):
        if new == src:
            states = [(l, 'applied') for l, st in states]
        elif base != src:
            states.append(('older LG block present', 'upgrade (taken out, the current one put in)'))
    return new, states


def patch_text(rel, raw, payload=None):
    """The patched bytes of one file's bytes (tests; a gather of final/ copies, should one ever be needed). ValueError
    on a problem."""
    ps = patches(payload)[rel]
    text = raw.decode('latin-1')
    crlf = '\r\n' in text
    new, states = patch_lf(rel, text.replace('\r\n', '\n'), ps)
    bad = [(l, s) for l, s in states if s not in OK_STATES and not s.startswith('upgrade')]
    if bad:
        raise ValueError('%s: %s' % (rel, '; '.join('%s: %s' % b for b in bad)))
    return encode(new, crlf)


def gather_final(final_assets_dir, payload_dir=None):
    """tools/integrate.py gather (round 9's BA rule, its LG contract): final/'s copy of the PACK file HzTapestry.py gets
    LG's insertions exactly as this script will leave it in the game (gather has already applied DA's and BA's).
    Idempotent. The payload: payload_dir when it holds all of PAYLOAD_FILES, else staging/LG/Python. [lines]; a
    ValueError when the insertions do not apply (gather then stops)."""
    d = payload_dir
    if not d or not all(os.path.isfile(os.path.join(d, f)) for f in PAYLOAD_FILES):
        d = STAGED_PAYLOAD
    path = os.path.join(final_assets_dir, *TAPESTRY.split('/')[1:])
    if not os.path.isfile(path):
        return ['final/Assets/Python/Contrib/HzTapestry.py absent - nothing to patch']
    raw = open(path, 'rb').read()
    new = patch_text(TAPESTRY, raw, d)
    if new == raw:
        return ['final/Assets/Python/Contrib/HzTapestry.py: LG\'s two insertions already there']
    write(path, new)
    return ['final/Assets/Python/Contrib/HzTapestry.py: LG\'s two insertions applied (after DA\'s and BA\'s)']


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


def plan(root, payload=None):
    """Per file: (rel, path, crlf, current LF text or None, patched LF text, [(label, state)])."""
    try:
        allp = patches(payload)
    except ValueError as e:
        return [(rel, None, False, None, None, [('payload', 'PAYLOAD PROBLEM: %s' % e)]) for rel in FILES[:1]]
    out = []
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(path):
            st = 'absent (nothing to patch)' if rel in OPTIONAL else 'FILE NOT FOUND'
            out.append((rel, path, False, None, None, [('the file', st)]))
            continue
        raw = open(path, 'rb').read().decode('latin-1')
        crlf = '\r\n' in raw
        src = raw.replace('\r\n', '\n')
        new, states = patch_lf(rel, src, allp[rel])
        out.append((rel, path, crlf, src, new, states))
    return out


def bad_states(p):
    return [(rel, l, s) for rel, path, crlf, src, new, states in p for l, s in states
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
    for rel, path, crlf, src, new, states in p:
        print('%s%s' % (rel, '' if src is None else '  (%s line endings)' % ('CRLF' if crlf else 'LF')))
        for label, st in states:
            print('    %-62s %s' % (label[:62], st))
        if src is None:
            continue
        if new != src and not [b for b in bad if b[0] == rel]:
            sys.stdout.writelines(difflib.unified_diff(src.splitlines(True), new.splitlines(True),
                                                       'a/' + rel, 'b/' + rel, n=2))
        if rel not in PACK_OWNED:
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
    for rel, path, crlf, src, new, states in p:
        if src is None:
            print('%s: absent - nothing to patch' % rel)
            continue
        if new == src:
            print('%s: already applied' % rel)
            continue
        note = 'pack file, no backup'
        if rel not in PACK_OWNED:
            if not os.path.exists(path + BAK):
                shutil.copy2(path, path + BAK)
                note = 'backup %s created' % os.path.basename(path + BAK)
            else:
                note = 'existing backup kept'
        write(path, encode(new, crlf))
        up = [s for l, s in states if s.startswith('upgrade')]
        print('%s: patched (%s%s)' % (rel, note, '; older LG block replaced' if up else ''))
    return 0


def cmd_revert(root, payload):
    if refuse_if_running(root):
        return 2
    try:
        allp = patches(payload)
    except ValueError as e:
        print('payload not usable (%s) - reverting with the built-in frames of the LG blocks' % e)
        allp = FALLBACK
    rc = 0
    for rel in FILES:
        path = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(path):
            print('%s: not there - nothing to revert' % rel)
            continue
        raw = open(path, 'rb').read().decode('latin-1')
        crlf = '\r\n' in raw
        src = raw.replace('\r\n', '\n')
        new = strip_ours(src, allp[rel])
        if BEGIN in new or END in new:
            print('%s: NOT REVERTED - a fenced block differs from the payload; restore it by hand' % rel)
            rc = 1
            continue
        if new == src:
            print('%s: nothing to revert' % rel)
        else:
            write(path, encode(new, crlf))
            print('%s: LG blocks removed' % rel)
        bak = path + BAK
        if rel not in PACK_OWNED and os.path.exists(bak):
            if open(bak, 'rb').read() == open(path, 'rb').read():
                os.remove(bak)
                print('    backup identical to the reverted file: removed')
            else:
                print('    backup kept (it differs from the reverted file: other patches of the pack)')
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
