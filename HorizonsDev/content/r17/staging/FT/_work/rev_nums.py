# reviewer r17-rev3: every number in a pedia that is NOT in its source page(s) (read only)
#   python -B rev_nums.py gen_xx.py-folder KEY=File1.txt,File2.txt ...   (or no mapping: all src files)
import io, os, re, sys, importlib.util
work = os.path.abspath(sys.argv[1])
gen = [f for f in os.listdir(work) if f.startswith('gen_') and f.endswith('.py')][0]
sys.path.insert(0, work)
spec = importlib.util.spec_from_file_location('g', os.path.join(work, gen))
g = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]
spec.loader.exec_module(g)
items = getattr(g, 'ITEMS', None) or getattr(g, 'SPEC')
src = os.path.join(work, 'src')
alltext = {}
for root, _, fs in os.walk(src):
    for f in fs:
        if f.endswith('.txt'):
            alltext[f] = io.open(os.path.join(root, f), encoding='utf-8', errors='replace').read().replace(' ', ' ')
big = ' '.join(alltext.values())
words = {'one': 1, 'two': 2, 'three': 3}
for b in items:
    p = b.get('pedia') or ''
    nums = set(re.findall(r'\d[\d,.]*\d|\d', p))
    miss = [n for n in sorted(nums) if n.rstrip('.,') not in big]
    if miss:
        print('%-40s missing: %s' % (b['key'], ' '.join(miss)))
