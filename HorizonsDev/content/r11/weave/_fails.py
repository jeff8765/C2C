# compact failure list of _place_last.txt: type era rank kind (one line each)
import os, re
from r11_base import draft_rows
HERE = os.path.dirname(os.path.abspath(__file__))
d = dict((r['type'], r) for r in draft_rows())
seen = set()
for ln in open(os.path.join(HERE, '_place_last.txt'), encoding='utf-8'):
    if not ln.startswith('FAIL '):
        if ln.startswith('r11 columns') or ln.startswith('placed'):
            print(ln.strip()[:300])
        continue
    t = ln.split()[1].rstrip(':')
    if t in seen or 'pinned cell' in ln:
        continue
    seen.add(t)
    kind = 'implied' if 'implied' in ln else ('noprereq' if 'no usable' in ln else 'nocell')
    m = re.search(r"e\.g\. on (\S+): \[\('(\S+)', '(\S+)', '(\S+)'\)", ln)
    extra = ('%s<-%s via %s' % (m.group(2)[5:], m.group(3)[5:], m.group(4)[5:])) if m else ''
    r = d.get(t, {})
    print('%-34s %-11s %s %-8s %s' % (t[8:], r.get('era', '?'), r.get('scout_rank', '?'), kind, extra[:90]))
