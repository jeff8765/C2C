import io, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
rows = [l.rstrip('\n').split('\t') for l in io.open(os.path.join(HERE, 'migration_inventory.tsv'), encoding='utf-8-sig')]
BS = chr(92)
for r in rows:
    p = r[0]
    if p.startswith(BS + 'Saves' + BS) or p.startswith(BS + 'CustomAssets' + BS):
        continue
    print('%-64s %s %10s created=%s written=%s' % (p[:64], r[1], r[2], r[3][:19], r[4][:19]))
c = collections.Counter()
sz = collections.Counter()
for r in rows:
    if r[1] == 'F' and r[0].startswith(BS + 'Saves' + BS):
        d = r[0].rsplit(BS, 1)[0]
        c[d] += 1
        sz[d] += int(r[2])
for d in sorted(c):
    print(d, c[d], round(sz[d] / 1e9, 2), 'GB')
