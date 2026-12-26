"""Private dev helper: merge the functions found in a patch file into icons_h1.py.
Each top-level `def name(` block in the patch replaces the function of the same name, or is appended
before the registry marker when it is new.      python h1_swap.py h1_new.py
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, 'icons_h1.py')
src = open(P, encoding='utf-8').read()
new = open(os.path.join(HERE, sys.argv[1]), encoding='utf-8').read()
MARK = '# ---- registry ----'
for b in re.split(r'(?m)^(?=def \w+\()', new):
    m = re.match(r'def (\w+)\(', b)
    if not m:
        continue
    name = m.group(1)
    b = b.rstrip() + '\n\n\n'
    pat = re.compile(r'(?ms)^def %s\(.*?(?=^def \w+\(|^# =====|^# ---- registry|^_[A-Z]+ = )' % re.escape(name))
    if pat.search(src):
        src = pat.sub(lambda _: b, src, count=1)
        print('replaced', name)
    else:
        src = src.replace(MARK, b + MARK)
        print('appended', name)
compile(src, P, 'exec')
open(P, 'w', encoding='utf-8').write(src)
