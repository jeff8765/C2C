# -*- coding: utf-8 -*-
"""Checks every file recorded in migration_inventory.tsv is back in the player's folders with the same size and time."""
import io, os, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'root')
U = os.path.expanduser(r'~\OneDrive\Documents\My Games\Beyond the Sword')
L = os.path.expanduser(r'~\AppData\Local\My Games\beyond the sword')
BS = chr(92)
rows = [l.rstrip('\n').split('\t') for l in io.open(os.path.join(HERE, 'migration_inventory.tsv'), encoding='utf-8-sig')]

ok = bad = skipped = 0
total = 0
problems = []
for rel, kind, size, created, written, attrs in rows:
    top = rel.split(BS)[1]
    if top in ('cache', 'Profiles'):
        base = L
    elif top in ('CustomAssets', 'MODS', 'Patch', 'PublicMaps', 'Replays', 'ScreenShots', 'TransferredMaps', 'Saves'):
        base = U
    elif top == 'Logs' and rel.split(BS)[-1] in ('init.log', 'resmgr.log', 'xml.log'):
        base = U
    else:
        skipped += 1          # files the test runs created themselves (ini, new logs, empty folders)
        continue
    if rel in (BS + 'Saves', BS + 'Saves' + BS + 'single', BS + 'Saves' + BS + 'single' + BS + 'quick'):
        skipped += 1          # created by the game in the benchmark folder, not taken from the player
        continue
    p = base + rel
    if kind == 'D':
        if os.path.isdir(p):
            ok += 1
        else:
            bad += 1
            problems.append('folder missing: ' + p)
        continue
    if not os.path.isfile(p):
        bad += 1
        problems.append('file missing: ' + p)
        continue
    st = os.stat(p)
    w = datetime.datetime.strptime(written[:19], '%Y-%m-%dT%H:%M:%S')
    if st.st_size != int(size) or abs((datetime.datetime.fromtimestamp(st.st_mtime) - w).total_seconds()) > 2:
        bad += 1
        problems.append('differs: %s (size %d vs %s)' % (p, st.st_size, size))
    else:
        ok += 1
        total += st.st_size
print('inventory rows %d: ok %d, bad %d, not the player\'s %d; %.2f GB verified' % (len(rows), ok, bad, skipped, total / 1e9))
for p in problems[:20]:
    print('  ', p)


def count(d):
    n = s = 0
    for dp, dn, fn in os.walk(d):
        for f in fn:
            n += 1
            try:
                s += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return n, s


for name, d in (('Documents game folder', U), ('  Saves', os.path.join(U, 'Saves')), ('  Saves\\single\\auto', os.path.join(U, 'Saves', 'single', 'auto')),
                ('AppData game folder', L), ('benchmark root (what is left)', R)):
    n, s = count(d)
    print('%-34s %6d files %8.2f GB' % (name, n, s / 1e9))
print('left in benchmark root:', sorted(os.listdir(R)))
