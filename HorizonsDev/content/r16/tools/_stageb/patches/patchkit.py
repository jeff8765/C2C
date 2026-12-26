"""The frame of round 16's patch scripts for the shared tools (r16-census, Stage B preparation, 2026-12-07; copy of round 15's).

    python -B patch_<tool>_r16.py check  [--root <HZ>]    every edit found exactly once, nothing written (exit 1 if not)
    python -B patch_<tool>_r16.py apply  [--root <HZ>]    <file>.bak_r16 first (refused when it exists), then the edits
    python -B patch_<tool>_r16.py revert [--root <HZ>]    put <file>.bak_r16 back (only when the file is the patched one)

--root defaults to the live HorizonsDev; there, apply / revert also need --stage-b (Stage B proper, after "CONTENT
FROZEN" and the coordinator's word that the tools and the game are round 16's). The preparation runs them on its
sandbox only (--root content\\r16\\tools\\_stageb\\sbx\\HZ). Each EDIT is (old, new): old must occur exactly once in the
unpatched file; MARK (a text only the patched file holds) makes apply refuse a second run. Line ends are kept.
New files (NEW_FILES: name -> source path in content\\r16\\tools\\_stageb\\new_tools) are copied by apply (refused when
present) and deleted by revert.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE_HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..'))
NEW_TOOLS = os.path.join(os.path.dirname(HERE), 'new_tools')


def _sha(b):
    return hashlib.sha256(b).hexdigest()[:12]


def run(rel, mark, edits, argv, new_files=None, bak_suffix='.bak_r16', gate='--stage-b'):
    # patch 13.1 (2026-12-06): its own backup suffix and live gate (bak_suffix='.bak_p131', gate='--go-p131')
    args = list(argv)
    root = LIVE_HZ
    if '--root' in args:
        i = args.index('--root')
        root = os.path.abspath(args[i + 1])
        del args[i:i + 2]
    mode = args[0] if args and not args[0].startswith('--') else 'check'
    live = os.path.normcase(root) == os.path.normcase(LIVE_HZ)
    if live and mode in ('apply', 'revert') and gate not in args:
        print('REFUSED: %s on the live HorizonsDev needs %s (the coordinator\'s word). Nothing was changed.' % (mode, gate))
        return 2
    path = os.path.join(root, *rel.split('/'))
    bak = path + bak_suffix
    raw = open(path, 'rb').read()
    s = raw.decode('utf-8')
    crlf = '\r\n' in s
    t = s.replace('\r\n', '\n') if crlf else s
    new_files = new_files or {}
    if mode == 'revert':
        if not os.path.isfile(bak):
            print('%s: no %s - nothing to revert' % (rel, os.path.basename(bak)))
            return 1
        if mark not in t:
            print('%s: not the patched file (no marker) - not reverted' % rel)
            return 1
        shutil.copy2(bak, path)
        os.remove(bak)
        for name in new_files:
            p = os.path.join(os.path.dirname(path), name)
            if os.path.isfile(p):
                os.remove(p)
        print('%s: reverted to %s (sha %s); new files removed: %s' % (rel, os.path.basename(bak), _sha(open(path, 'rb').read()),
                                                                     ', '.join(new_files) or 'none'))
        return 0
    if mark in t:
        print('%s: already patched (marker %r present)' % (rel, mark))
        return 0 if mode == 'check' else 1
    bad = []
    out = t
    for i, (a, b) in enumerate(edits, 1):
        n = t.count(a)
        if n != 1:
            bad.append('edit %d: found %d times: %r' % (i, n, a[:100]))
            continue
        out = out.replace(a, b, 1)
    for name, src in new_files.items():
        if not os.path.isfile(src):
            bad.append('new file %s: source missing (%s)' % (name, src))
        if os.path.exists(os.path.join(os.path.dirname(path), name)):
            bad.append('new file %s exists already in %s' % (name, os.path.dirname(path)))
    if mark not in out:
        bad.append('the marker %r is not in the patched text' % mark)
    if bad:
        print('%s: %d problem(s) - nothing written' % (rel, len(bad)))
        for b in bad:
            print('  ' + b)
        return 1
    if mode == 'check':
        print('%s: %d edits apply (each exactly once), %d new file(s); %d -> %d lines; nothing written'
              % (rel, len(edits), len(new_files), t.count('\n'), out.count('\n')))
        return 0
    if mode != 'apply':
        print(__doc__)
        return 2
    if os.path.exists(bak):
        print('%s: %s exists - refused (an earlier apply?). Nothing was changed.' % (rel, os.path.basename(bak)))
        return 1
    shutil.copy2(path, bak)
    data = (out.replace('\n', '\r\n') if crlf else out).encode('utf-8')
    with open(path, 'wb') as f:
        f.write(data)
    for name, src in new_files.items():
        shutil.copy2(src, os.path.join(os.path.dirname(path), name))
    print('%s: patched (%d edits; backup %s, sha %s -> %s); new files: %s'
          % (rel, len(edits), os.path.basename(bak), _sha(raw), _sha(data), ', '.join(new_files) or 'none'))
    return 0
