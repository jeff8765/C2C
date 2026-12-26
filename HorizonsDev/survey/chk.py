import sys
names = [l.strip() for l in open('all_building_names.txt', encoding='utf-8', errors='replace')]
low = [n.lower() for n in names]
for c in sys.argv[1:]:
    hits = [names[i] for i, n in enumerate(low) if c in n]
    print('%-16s: %s' % (c, '; '.join(hits[:10])))
