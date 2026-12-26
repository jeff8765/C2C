# -*- coding: utf-8 -*-
"""One-off repair of four mangled lines in Assets\\Python\\Contrib\\HorizonsBench.py (a shell here-document ate the
backslashes of a patch).  Run only while the game is not running."""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'Assets', 'Python', 'Contrib', 'HorizonsBench.py')
raw = io.open(P, encoding='utf-8', newline='').read()
lines = raw.replace('\r\n', '\n').replace('\r', '\n').split('\n')
i = [k for k, l in enumerate(lines) if l.strip() == 'txt = helpFn(i)']
assert len(i) == 1, i
i = i[0]
j = [k for k in range(i, i + 12) if lines[k].strip() == 'n += 1'][0]
good = [
    '\t\t\t\tline = u"%s\\t%s\\t%s\\t%s" % (kind, ty, info.getDescription(), txt.replace(u"\\r", u"").replace(u"\\n", u"\\\\n"))',
    '\t\t\t\tf.write(line.encode("utf-8") + "\\n")',
]
lines[i + 1:j] = good
io.open(P, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
print('repaired lines %d..%d' % (i + 2, j))
for l in lines[i:i + 4]:
    print(repr(l))
