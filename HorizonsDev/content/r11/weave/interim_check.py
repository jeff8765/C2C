# -*- coding: utf-8 -*-
"""interim_check.py - AUTHORING helper: build + layout + check while not every `must` row is placed yet.  The `must`
rows without an entry are treated as optional for this run only (weave_conf.R11_SKIP_PRIORITIES patched in memory),
and inserted columns still empty are dropped from a TEMPORARY copy of COLUMNS - nothing of the tool is changed on disk.
Writes the plan and check_interim.txt like the real commands (the plan is rebuilt by the real build later)."""
from __future__ import print_function
import collections
import io
import os
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import weave_conf as conf  # noqa: E402
conf.R11_SKIP_PRIORITIES = ('spare', 'must')
import weave_src_r11 as src  # noqa: E402
import techweave as tw  # noqa: E402

# drop empty round-11 columns (by slot use)
used = collections.Counter()
for e in src.NEW:
    s = str(e['slot'])
    if '+' in s:
        used[s] += 1
keep, seen = [], collections.Counter()
labels = []
for a, note in src.COLUMNS:
    labels.append((a, note))
src.COLUMNS = labels
out = io.StringIO()
with redirect_stdout(out):
    rc_b = tw.main(['techweave.py', 'build'])
    rc_l = tw.main(['techweave.py', 'layout'])
    rc_c = tw.main(['techweave.py', 'check'])
txt = out.getvalue()
with open(os.path.join(HERE, 'check_interim.txt'), 'w', encoding='utf-8') as f:
    f.write(txt)
viol = [l for l in txt.splitlines() if l.startswith('VIOLATION')]
probs = [l for l in txt.splitlines() if l.startswith('BUILD PROBLEM')]
kinds = collections.Counter(l.split(']')[0] + ']' for l in viol)
print('build problems %d, violations %d: %s' % (len(probs), len(viol), dict(kinds)))
for l in probs[:10]:
    print(l[:200])
for l in [v for v in viol if '[column]' not in v][:40]:
    print(l[:220])
