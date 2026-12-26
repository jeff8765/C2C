import re, sys
for l in open(sys.argv[1], encoding='utf-8', errors='replace'):
    m = re.match(r'(\S+ \S+)\s+(\S+)\s+x(\S+)\s+->\s+(\S+)\s+x(\S+)', l)
    if m:
        try:
            a, b = int(m.group(3)), int(m.group(5))
            if b <= a:
                print('NOT LATER:', l.rstrip())
        except ValueError:
            print('?', l.rstrip())
    elif l.startswith('--') or l.startswith('  ') or 'edges' in l:
        print(l.rstrip())
