# -*- coding: utf-8 -*-
"""Dry run of the Watch House fold (DECISIONS_R14 24, FIXLIST_R14) with HZ\\tools\\replace_apply.py imported READ-ONLY.

    python -B run_guarded.py "<R14>" xr_watch_house_dryrun.py

Sandbox content\\r14\\tools\\_stageb\\xr\\: a copy of content\\balance\\replace\\{mapping,candidates}.tsv with one row
added (BUILDING_HZ_WATCH_HOUSE REPLACE BUILDING_SHERIFFS_OFFICE TECH_DEPUTIZATION), and ZJ's building file presented to
the tool as if installed (a copy under _stageb\\xr\\Assets\\Modules\\Horizons, added to wonder_rebalance.building_files).
replace_apply.RD and XR_FILE point into the sandbox. Then plan() runs; the new XR file is compared with the installed
one block by block, and the plan entry of the Watch House is printed (its edits must be empty: ZJ's generator already
writes ObsoleteTech, ObsoletesToBuilding and ReplacementBuildings). Nothing outside content\\r14 is written.
"""
import io
import json
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True
T = os.path.dirname(os.path.abspath(__file__))
R14 = os.path.dirname(T)
HZ = os.path.dirname(os.path.dirname(R14))
MOD = os.path.dirname(HZ)
SB = os.path.join(T, '_stageb', 'xr')
ROW = 'BUILDING_HZ_WATCH_HOUSE\tREPLACE\tBUILDING_SHERIFFS_OFFICE\tTECH_DEPUTIZATION\ttheme\tpolicing / crime (round 14 ZJ, DECISIONS_R14 24)'
ZJ = os.path.join(R14, 'staging', 'ZJ', 'Modules', 'Horizons', 'Horizons_ZJ_CIV4BuildingInfos.xml')
LIVE_XR = os.path.join(MOD, 'Assets', 'Modules', 'Horizons', 'zDepend_Horizons_XR_CIV4BuildingInfos.xml')

sys.path.insert(0, os.path.join(HZ, 'tools'))
import wonder_rebalance as W  # noqa: E402
import replace_apply as RA    # noqa: E402

if os.path.isdir(SB):
    shutil.rmtree(SB)
os.makedirs(os.path.join(SB, 'Assets', 'Modules', 'Horizons'))
src = os.path.join(HZ, 'content', 'balance', 'replace')
for f in ('candidates.tsv',):
    shutil.copyfile(os.path.join(src, f), os.path.join(SB, f))
m = io.open(os.path.join(src, 'mapping.tsv'), encoding='utf-8').read().rstrip('\n') + '\n' + ROW + '\n'
io.open(os.path.join(SB, 'mapping.tsv'), 'w', encoding='utf-8').write(m)
zj = os.path.join(SB, 'Assets', 'Modules', 'Horizons', os.path.basename(ZJ))
shutil.copyfile(ZJ, zj)
_bf = W.building_files


def building_files(root):
    out = _bf(root)
    if os.path.normcase(os.path.abspath(root)) == os.path.normcase(os.path.join(MOD, 'Assets')):
        out = sorted(out + [zj])
    return out


W.building_files = building_files
RA.RD = SB
RA.XR_FILE = os.path.join(SB, 'zDepend_Horizons_XR_CIV4BuildingInfos.xml')
RA.plan()


def blocks(p):
    s = io.open(p, encoding='utf-8').read()
    return {re.search(r'<Type>(.*?)</Type>', b).group(1): re.sub(r'\s+', ' ', b)
            for b in re.findall(r'<BuildingInfo>.*?</BuildingInfo>', s, re.S)}


a, b = blocks(LIVE_XR), blocks(RA.XR_FILE)
print('installed XR: %d definitions; dry run: %d' % (len(a), len(b)))
for t in sorted(set(a) | set(b)):
    if a.get(t) != b.get(t):
        print('  %s: %s' % (t, 'NEW in the dry run' if t not in a else ('GONE' if t not in b else 'changed')))
pl = [x for x in json.load(io.open(os.path.join(SB, 'plan.json'), encoding='utf-8')) if x['type'] == 'BUILDING_HZ_WATCH_HOUSE']
print('plan entry of the Watch House: %s' % json.dumps(pl))
for l in io.open(os.path.join(SB, 'targets_report.tsv'), encoding='utf-8'):
    if 'WATCH_HOUSE' in l or l.startswith('target'):
        print('  report: ' + l.rstrip())
