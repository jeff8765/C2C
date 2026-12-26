import re, ast
for p in ('kit_test.py', 'extra_test.py'):
    s = open(p, encoding='utf-8').read()
    # drop the local fin() so the mode-aware one from paint is used
    s2 = re.sub(r"\ndef fin\(cv, frame='bronze', badge=None, vig=0\.3\):\n(?:    .*\n)+", "\n", s, count=1)
    assert s2 != s, p
    ast.parse(s2)
    open(p, 'w', encoding='utf-8').write(s2)
print('tests patched')
