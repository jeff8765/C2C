# -*- coding: utf-8 -*-
"""Moves the player's files back from HorizonsDev\\bench\\root to where the game took them from.

On 2026-11-11 the game was started once with /ALTROOT=<bench root>. Civilization IV reacts to an alternate root by
MOVING the contents of "Documents\\My Games\\Beyond the Sword" and "AppData\\Local\\My Games\\beyond the sword" into it.
This script is the exact inverse.  Same-volume renames only; it never overwrites (os.rename fails if the target exists).

    python restore_user_files.py          dry run: print the plan and any problem
    python restore_user_files.py go       do it
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'root')
U = os.path.expanduser(r'~\OneDrive\Documents\My Games\Beyond the Sword')
L = os.path.expanduser(r'~\AppData\Local\My Games\beyond the sword')
GO = len(sys.argv) > 1 and sys.argv[1] == 'go'

plan = []      # (src, dst)
problems = []


def whole(src_rel, dst_base, dst_rel=None):
    src = os.path.join(R, src_rel)
    dst = os.path.join(dst_base, dst_rel or src_rel)
    if not os.path.exists(src):
        problems.append('missing source: %s' % src)
    elif os.path.exists(dst):
        problems.append('target already exists: %s' % dst)
    else:
        plan.append((src, dst))


# --- Documents side -------------------------------------------------------------------------------------------------
for d in ('CustomAssets', 'MODS', 'Patch', 'PublicMaps', 'Replays', 'ScreenShots', 'TransferredMaps'):
    whole(d, U)
# Saves: the folder itself and Saves\single stayed behind (they hold 35 cloud-only files the game could not move)
for d in ('hotseat', 'multi', 'pbem', 'pitboss', 'WorldBuilder'):
    whole(os.path.join('Saves', d), U)
whole(os.path.join('Saves', 'single', 'auto'), U)
single_r = os.path.join(R, 'Saves', 'single')
single_u = os.path.join(U, 'Saves', 'single')
if not os.path.isdir(single_u):
    problems.append('expected folder missing: %s' % single_u)
for f in sorted(os.listdir(single_r)):
    p = os.path.join(single_r, f)
    if os.path.isfile(p):
        whole(os.path.join('Saves', 'single', f), U)
# Logs: only the three files that came from the player's folder (their content was overwritten by the test runs)
logs_u = os.path.join(U, 'Logs')
for f in ('init.log', 'resmgr.log', 'xml.log'):
    whole(os.path.join('Logs', f), U)

# --- AppData\Local side ---------------------------------------------------------------------------------------------
whole('cache', L)
whole('Profiles', L)

print('root      :', R)
print('documents :', U)
print('appdata   :', L)
print('planned moves: %d' % len(plan))
for s, d in plan[:14]:
    print('   %s\n      -> %s' % (s[len(R):], d))
print('   ... (%d more)' % max(0, len(plan) - 14))
if problems:
    print('PROBLEMS:')
    for p in problems:
        print('  ', p)
    raise SystemExit(1)
if not GO:
    print('dry run only; pass "go" to move')
    raise SystemExit(0)

if not os.path.isdir(logs_u):
    os.mkdir(logs_u)
done = 0
for s, d in plan:
    os.rename(s, d)
    done += 1
print('moved %d items' % done)
