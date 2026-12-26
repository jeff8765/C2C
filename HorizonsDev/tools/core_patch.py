# -*- coding: utf-8 -*-
"""Core Python patches that the leader / civilization batches ask for in staging/<B>/core_patch_<B>.tsv (round 6: AP, AQ).

    python tools/core_patch.py check  [--root <mod root>] [batches]   state of every entry; exit 1 if it cannot apply
    python tools/core_patch.py apply  [--root <mod root>] [batches]   apply (backup <file>.pre-horizons.bak once; idempotent)
    python tools/core_patch.py revert [--root <mod root>] <batches>   take those batches' blocks out again

Rows of core_patch_<B>.tsv (tab- or blank-separated; '#' starts a comment line):
    coord   <CIVILIZATION Type> <latitude> <longitude>   -> Assets/Python/EntryPoints/CvCultureLinkInterface.py
    female  <LEADER Type>                                -> Assets/Python/Contrib/DynamicCivNames.py

Why (staging/LD/core_patch_LD.md): with "Culturally Linked Starts" a civilization missing from
InitCoordinatesDictionary raises KeyError and start-position assignment aborts; a leader missing from femaleLeaders only
gets the "Kingdom" wording under Dynamic Civ Names. Both are pure insertions in the style of round 2 (batch LD):

  * coordinates: one block per batch, inserted after the last coordinate line of InitCoordinatesDictionary (after LD's
    lines, which stay as they are); every entry guarded by getInfoTypeForString(..., True) > -1 like the live table, so
    the lines are harmless if the civilization is ever removed;
  * female leaders: one block per batch at the top of the femaleLeaders tuple (each element with its comma).

Each block is fenced by "# Horizons (batch <B>) begin ..." / "# Horizons (batch <B>) end" comment lines. apply first
takes out the blocks of every batch it manages, then inserts all of them again in batch order, so a second run changes
nothing and a changed table replaces its block. An entry already present elsewhere in the file (LD's, or a live line)
is not repeated. Line endings (LF / CRLF) and the file's own indentation are kept; the files are read and written as
latin-1 bytes. The original is kept as <file>.pre-horizons.bak unless that backup already exists (LD's backup of both
files is the pre-pack original, so integrate.py uninstall restores the files without any Horizons line). apply and
revert refuse while Civ4BeyondSword.exe is running (the game would keep the old modules; the mod's rule is never to
edit Assets/Python under a running game) - unless --root points outside the mod folder (tests on copies).
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(HERE)
MOD = os.path.dirname(S)
BAK = '.pre-horizons.bak'
CULTURE = 'Assets/Python/EntryPoints/CvCultureLinkInterface.py'
NAMES = 'Assets/Python/Contrib/DynamicCivNames.py'
BEGIN = '# Horizons (batch %s) begin - added by HorizonsDev/tools/core_patch.py from core_patch_%s.tsv'
END = '# Horizons (batch %s) end'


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


def default_batches():
    sys.path.insert(0, HERE)
    import integrate
    return [b for b in integrate.BATCHES if os.path.exists(os.path.join(S, 'staging', b, 'core_patch_%s.tsv' % b))]


def read_table(b):
    """-> (coords [(civ, lat, lon)], females [leader]); raises SystemExit on a malformed row."""
    p = os.path.join(S, 'staging', b, 'core_patch_%s.tsv' % b)
    coords, fem = [], []
    if not os.path.exists(p):
        return coords, fem
    for i, line in enumerate(open(p, encoding='utf-8-sig'), 1):
        s = line.strip()
        if not s or s.startswith('#'):
            continue
        parts = s.split()
        k = parts[0].lower()
        if k == 'coord' and len(parts) == 4 and re.match(r'^CIVILIZATION_[A-Z0-9_]+$', parts[1]):
            try:
                lat, lon = float(parts[2]), float(parts[3])
            except ValueError:
                raise SystemExit('%s line %d: latitude / longitude are not numbers' % (p, i))
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise SystemExit('%s line %d: coordinates out of range' % (p, i))
            coords.append((parts[1], parts[2], parts[3]))      # the numbers are written exactly as the table has them
        elif k == 'female' and len(parts) == 2 and re.match(r'^LEADER_[A-Z0-9_]+$', parts[1]):
            fem.append(parts[1])
        else:
            raise SystemExit('%s line %d: not "coord <CIVILIZATION> <lat> <lon>" nor "female <LEADER>": %s' % (p, i, s))
    return coords, fem


def read(path):
    raw = open(path, 'rb').read()
    text = raw.decode('latin-1')
    crlf = '\r\n' in text
    return raw, text.replace('\r\n', '\n'), crlf


def encode(text, crlf):
    return (text.replace('\n', '\r\n') if crlf else text).encode('latin-1')


def strip_blocks(text, batches):
    """Remove the fenced blocks of these batches (whole lines)."""
    for b in batches:
        pat = re.compile(r'^[ \t]*%s\n.*?^[ \t]*%s\n' % (re.escape(BEGIN % (b, b)), re.escape(END % b)), re.M | re.S)
        text = pat.sub('', text)
    return text


def foreign_markers(text, batches):
    """Horizons fence lines of OTHER batches or broken fences (left alone, but reported)."""
    out = []
    for m in re.finditer(r'^[ \t]*# Horizons \(batch ([A-Z]{2})\) (begin|end)', text, re.M):
        if m.group(1) not in batches:
            out.append(m.group(1))
    return sorted(set(out))


def patch_culture(text, tables):
    """tables: [(batch, coords)] -> (new text, [(batch, civ, state)])"""
    d = re.search(r'^def InitCoordinatesDictionary\(\):\n', text, re.M)
    if not d or len(re.findall(r'^def InitCoordinatesDictionary\(', text, re.M)) != 1:
        raise SystemExit('%s: "def InitCoordinatesDictionary():" not found exactly once' % CULTURE)
    nxt = re.compile(r'^\S', re.M).search(text, d.end())          # the end of the function: next top-level line
    stop = nxt.start() if nxt else len(text)
    pat = re.compile(r'\n(?:[ \t]*\n)*([ \t]*)global CoordinatesDictionary\n')
    hits = [x for x in pat.finditer(text, d.end(), stop)]
    if len(hits) != 1:
        raise SystemExit('%s: "global CoordinatesDictionary" found %d times in InitCoordinatesDictionary (need 1)' % (CULTURE, len(hits)))
    m = hits[0]
    outer = m.group(1)
    body = text[:m.start() + 1]
    last = list(re.finditer(r'^([ \t]*)coords\.append\(GeographicalCoordinate\(', body, re.M))
    if not last:
        raise SystemExit('%s: no coords.append line before the anchor' % CULTURE)
    inner = last[-1].group(1)
    states, blocks = [], []
    for b, coords in tables:
        lines = []
        for civ, lat, lon in coords:
            if '"%s"' % civ in text:
                states.append((b, civ, 'present elsewhere (kept, not repeated)'))
                continue
            lines.append('%sif (GC.getInfoTypeForString("%s", True) > -1):\n%scoords.append(GeographicalCoordinate("%s", %s, %s))\n'
                         % (outer, civ, inner, civ, lat, lon))
            states.append((b, civ, 'in block'))
        if lines:
            blocks.append('%s%s\n%s%s%s\n' % (outer, BEGIN % (b, b), ''.join(lines), outer, END % b))
    pos = m.start() + 1
    return text[:pos] + ''.join(blocks) + text[pos:], states


def patch_names(text, tables):
    m = re.search(r'^[ \t]*femaleLeaders = \(\n([ \t]*)\S', text, re.M)
    if not m or len(re.findall(r'^[ \t]*femaleLeaders = \(', text, re.M)) != 1:
        raise SystemExit('%s: anchor "femaleLeaders = (" not found exactly once' % NAMES)
    ind = m.group(1)
    pos = m.start(1)
    states, blocks = [], []
    for b, fem in tables:
        lines = []
        for ldr in fem:
            if '"%s"' % ldr in text:
                states.append((b, ldr, 'present elsewhere (kept, not repeated)'))
                continue
            lines.append('%sGC.getInfoTypeForString("%s"),\n' % (ind, ldr))
            states.append((b, ldr, 'in block'))
        if lines:
            blocks.append('%s%s\n%s%s%s\n' % (ind, BEGIN % (b, b), ''.join(lines), ind, END % b))
    return text[:pos] + ''.join(blocks) + text[pos:], states


def plan(root, batches, revert=False):
    """-> [(rel, path, crlf, original LF text, new LF text, states, foreign)]"""
    tables = [(b,) + read_table(b) for b in batches]
    out = []
    for rel, fn, idx in ((CULTURE, patch_culture, 1), (NAMES, patch_names, 2)):
        path = os.path.join(root, rel.replace('/', os.sep))
        raw, src, crlf = read(path)
        base = strip_blocks(src, batches)
        if revert:
            new, states = base, [(b, '-', 'block removed' if (BEGIN % (b, b)) in src else 'no block') for b in batches]
        else:
            new, states = fn(base, [(t[0], t[idx]) for t in tables])
        out.append((rel, path, crlf, src, new, states, foreign_markers(src, batches)))
    return out


def refuse(root):
    if not is_live(root):
        return False
    run = game_running()
    if run is not False:
        print('REFUSED: Civ4BeyondSword.exe is running' if run else 'REFUSED: cannot tell whether the game is running')
        return True
    return False


def main(argv):
    args = list(argv)
    root = MOD
    if '--root' in args:
        i = args.index('--root')
        root = args[i + 1]
        del args[i:i + 2]
    mode = args[0] if args else 'check'
    batches = [a.upper() for a in args[1:]]
    if mode not in ('check', 'apply', 'revert'):
        print(__doc__)
        return 2
    if mode == 'revert' and not batches:
        print('revert needs the batches whose blocks should go, e.g. core_patch.py revert AP AQ')
        return 2
    if not batches:
        batches = default_batches()
    if mode != 'check' and refuse(root):
        return 2
    print('mod root: %s; batches: %s' % (root, ' '.join(batches) or '(none with a core_patch table)'))
    p = plan(root, batches, revert=(mode == 'revert'))
    for rel, path, crlf, src, new, states, foreign in p:
        print('%s  (%s)  %s' % (rel, 'CRLF' if crlf else 'LF', 'unchanged' if new == src else ('would change' if mode == 'check' else 'changed')))
        for b, what, st in states:
            print('    %s %-34s %s' % (b, what, st))
        if foreign:
            print('    blocks of other batches left as they are: %s' % ', '.join(foreign))
        if mode == 'check' or new == src:
            continue
        bak = path + BAK
        if mode == 'apply' and not os.path.exists(bak):
            shutil.copy2(path, bak)
            print('    backup %s created' % os.path.basename(bak))
        open(path, 'wb').write(encode(new, crlf))
        if mode == 'revert' and os.path.exists(bak) and open(bak, 'rb').read() == open(path, 'rb').read():
            os.remove(bak)
            print('    backup identical to the reverted file: removed')
    if mode == 'check':
        print('Civ4BeyondSword.exe running: %s' % {True: 'YES (apply / revert would refuse)', False: 'no', None: 'unknown'}[game_running()])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
