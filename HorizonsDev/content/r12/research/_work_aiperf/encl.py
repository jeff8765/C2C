"""encl.py FILE LINE [LINE ...] - print the enclosing function of each line in a C++ source file.
Read-only helper of r12-aiperf."""
import re, sys
SRC = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev\engine\c2c\Sources"
fn = sys.argv[1]
path = fn if (':' in fn) else SRC + '\\' + fn
lines = open(path, encoding='latin-1').read().split('\n')
pat = re.compile(r'^[A-Za-z_][\w<>:,\*&\s]*\b(\w+::~?\w+)\s*\(')
for a in sys.argv[2:]:
    n = int(a)
    name = '?'
    for i in range(n - 1, -1, -1):
        m = pat.match(lines[i])
        if m and not lines[i].rstrip().endswith(';'):
            name = '%s (line %d)' % (m.group(1), i + 1)
            break
    print(n, '->', name)
