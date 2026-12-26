"""One-off: the round-8 guide's batch table names one brief file per family; there is ONE brief."""
import os
import re

p = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'ROUND8_GUIDE.md'))
s = open(p, encoding='utf-8').read()
n = len(re.findall(r'`r8\\[A-Z]+_AUTHOR_BRIEF_R8\.md`', s))
s = re.sub(r'`r8\\[A-Z]+_AUTHOR_BRIEF_R8\.md`', lambda m: '`r8\\AUTHOR_BRIEF_R8.md`', s)
s = s.replace('| DF | the Great Filters (crises) | same |', '| DF | the Great Filters (crises) | `r8\\AUTHOR_BRIEF_R8.md` |')
s = s.replace('| XA | "Almanac": buildings and wonders for themes no thread owns | same |',
              '| XA | "Almanac": buildings and wonders for themes no thread owns | `r8\\AUTHOR_BRIEF_R8.md` |')
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('replaced %d brief names' % n)
