"""One-off helper for icons_h4.py: replace a top-level function (by name) with new source text.

usage: python _h4_patch.py <function name> <file with new source>
"""
import re, sys, io

name, newfile = sys.argv[1], sys.argv[2]
path = 'icons_h4.py'
src = io.open(path, encoding='utf-8').read()
new = io.open(newfile, encoding='utf-8').read().strip('\n')
m = re.search(r'^def %s\(.*?(?=^\S)' % re.escape(name), src, re.S | re.M)
if not m:
    sys.exit('function %s not found' % name)
out = src[:m.start()] + new + '\n\n\n' + src[m.end():]
compile(out, path, 'exec')
io.open(path, 'w', encoding='utf-8', newline='\n').write(out)
print('replaced', name, len(m.group(0)), '->', len(new))
