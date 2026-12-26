"""Round 16 live install (r16-census, 2026-12-08): the new reference fingerprint and what changed. Read only for the game.

1. fp\\after_r16.json = size:mtime of every file under <mod>\\Assets and <mod>\\PrivateMaps (keys "LIVE:Assets/..." /
   "LIVE:PrivateMaps/...", the LIVE part of after_p152.json's method: fp_r14.py / fp16_live.py).
2. Against after_p152.json (size:mtime) AND against the sha1 snapshot taken just before the install
   (install\\assets_sha_before.json, maps_sha_before.json): added / removed / changed in BYTES / time-only.
3. The unit's own file list (the Assets files Stage B's assembly added to final\\, s6_final_diff.txt, + the three files
   the install changes by design: the shared building art define, CvRandomEventInterface.py, Config\\init.xml) must
   equal the byte changes exactly.
Writes fp\\after_r16.json and install\\fp_after_r16.txt.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SB = os.path.dirname(HERE)
HZ = os.path.normpath(os.path.join(SB, '..', '..', '..', '..'))
MOD = os.path.dirname(HZ)
sys.path.insert(0, SB)
import tree_sha  # noqa: E402

out_lines = []


def say(s):
    print(s)
    out_lines.append(s)


fp = {}
for top in ('Assets', 'PrivateMaps'):
    for dp, dns, fns in os.walk(os.path.join(MOD, top)):
        dns[:] = [d for d in dns if d not in ('__pycache__', '.packcache')]
        for f in fns:
            p = os.path.join(dp, f)
            fp['LIVE:' + os.path.relpath(p, MOD).replace('\\', '/')] = '%d:%d' % (os.path.getsize(p), int(os.path.getmtime(p)))
os.makedirs(os.path.join(SB, 'fp'), exist_ok=True)
json.dump(fp, open(os.path.join(SB, 'fp', 'after_r16.json'), 'w', encoding='utf-8'), indent=0, sort_keys=True)
REF = os.path.join(HZ, 'content', 'r15', 'tools', '_stageb', 'fp', 'after_p152.json')
A = dict((k, v) for k, v in json.load(open(REF, encoding='utf-8')).items() if k.startswith('LIVE:'))
ad = sorted(k for k in fp if k not in A)
rm = sorted(k for k in A if k not in fp)
ch = sorted(k for k in A if k in fp and A[k] != fp[k])
say('after_r16.json: %d entries (LIVE: Assets + PrivateMaps); against after_p152.json (size:mtime): added %d, removed %d, '
    'changed %d' % (len(fp), len(ad), len(rm), len(ch)))
# bytes
sa = tree_sha.take(os.path.join(MOD, 'Assets'))
sm = tree_sha.take(os.path.join(MOD, 'PrivateMaps'))
ba = json.load(open(os.path.join(HERE, 'assets_sha_before.json')))
bm = json.load(open(os.path.join(HERE, 'maps_sha_before.json')))
b_add = sorted(k for k in sa if k not in ba)
b_rm = sorted(k for k in ba if k not in sa)
b_ch = sorted(k for k in ba if k in sa and ba[k] != sa[k])
m_diff = [k for k in set(sm) | set(bm) if sm.get(k) != bm.get(k)]
say('bytes against the snapshot before the install: Assets added %d, removed %d, changed %d; PrivateMaps differ %d'
    % (len(b_add), len(b_rm), len(b_ch), len(m_diff)))
low = lambda k: k.split(':', 1)[1].lower()
time_only = sorted(k for k in ch if low(k)[len('assets/'):] not in b_ch)
say('time-only (same bytes, other time stamp): %s' % (', '.join(k.split('/')[-1] for k in time_only) or 'none'))
# the unit's list
fin = [l.split(' ', 1)[1].strip() for l in open(os.path.join(SB, 'live', 's6_final_diff.txt')) if l.startswith('ADDED assets/')]
unit_add = sorted(x[len('assets/'):] for x in fin)
by_design = sorted(['modules/horizons/horizons_civ4artdefines_building.xml', 'python/entrypoints/cvrandomeventinterface.py',
                    'config/init.xml'])
say('the unit: %d files added to final\\Assets at Stage B, %d changed by design' % (len(unit_add), len(by_design)))
ok = b_add == unit_add and b_ch == by_design and not b_rm and not m_diff and not rm
for k in sorted(set(b_add) ^ set(unit_add)):
    say('  ADDED MISMATCH %s' % k)
for k in sorted(set(b_ch) ^ set(by_design)):
    say('  CHANGED MISMATCH %s' % k)
say('\nADDED (%d):' % len(b_add))
for k in b_add:
    say('  + ' + k)
say('CHANGED in bytes (%d):' % len(b_ch))
for k in b_ch:
    say('  * ' + k)
pyc = [k for k in sa if k.endswith('.pyc') and k.startswith('python/')]
say('pyc under Assets/Python: %d' % len(pyc))
say('VERDICT: %s' % ('the change equals the unit\'s file list and nothing else' if ok and not pyc else 'MISMATCH'))
open(os.path.join(HERE, 'fp_after_r16.txt'), 'w', encoding='utf-8').write('\n'.join(out_lines) + '\n')
sys.exit(0 if ok and not pyc else 1)
