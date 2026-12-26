"""Read-only staging view for the round-14 weave dry run (r14-tools, 2026-12-06).

    python -B make_view_r14.py

Copies, for every two-letter folder of HZ\\staging (rounds 7-13) and of content\\r14\\staging (round 14), the author
table techs_<B>.tsv and the XML\\GameText tree of a text batch into weave\\..\\_staging_view\\<B>\\ (cleared first).
techweave.py emit / verify then read --staging=<that folder>. Nothing outside this copy is written.
"""
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'weave'))
import weave_conf as conf  # noqa: E402

VIEW = conf.STAGING_VIEW
SOURCES = [os.path.join(conf.MOD, 'HorizonsDev', 'staging'), os.path.join(conf.R14, 'staging')]

if os.path.isdir(VIEW):
    shutil.rmtree(VIEW)
os.makedirs(VIEW)
n_tab = n_txt = 0
seen = {}
for src in SOURCES:
    for b in sorted(os.listdir(src)):
        if not re.match(r'^[A-Z]{2}$', b) or not os.path.isdir(os.path.join(src, b)):
            continue
        if b in seen:
            raise SystemExit('batch %s in both %s and %s' % (b, seen[b], src))
        seen[b] = src
        tab = os.path.join(src, b, 'techs_%s.tsv' % b)
        if os.path.isfile(tab):
            os.makedirs(os.path.join(VIEW, b), exist_ok=True)
            shutil.copyfile(tab, os.path.join(VIEW, b, 'techs_%s.tsv' % b))
            n_tab += 1
        gt = os.path.join(src, b, 'XML', 'GameText')
        if conf.is_text_batch(b) and os.path.isdir(gt):
            shutil.copytree(gt, os.path.join(VIEW, b, 'XML', 'GameText'))
            n_txt += 1
print('view %s: %d author tables, %d GameText trees from %d batches (%s)' % (
    VIEW, n_tab, n_txt, len(seen), ' + '.join(SOURCES)))
