# Guard for the mod's UserSettings folder during the round-7 bench stage (the civics screen writes
# UserSettings\CivicScreen.txt when it closes; bench.py itself protects only Revolution.ini).
#   python usguard.py snapshot     copy every file of UserSettings to <scratch>\usguard\ with its hash (once, before the runs)
#   python usguard.py check        compare; print what differs (content, added, removed)
#   python usguard.py restore      put back every file whose content differs, delete files that were not there
import hashlib, json, os, shutil, sys
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
US = os.path.join(MOD, 'UserSettings')
KEEP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'usguard')
MAN = os.path.join(KEEP, 'manifest.json')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def listing():
    out = {}
    for base, dirs, files in os.walk(US):
        for f in files:
            p = os.path.join(base, f)
            out[os.path.relpath(p, US)] = sha(p)
    return out


cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
if cmd == 'snapshot':
    if os.path.isfile(MAN) and '--force' not in sys.argv:
        raise SystemExit('a snapshot exists already (%s); --force replaces it' % KEEP)
    if os.path.isdir(KEEP):
        shutil.rmtree(KEEP)
    shutil.copytree(US, os.path.join(KEEP, 'files'))
    m = listing()
    bad = [k for k, v in m.items() if sha(os.path.join(KEEP, 'files', k)) != v]
    if bad:
        raise SystemExit('copy differs: %s' % bad)
    json.dump(m, open(MAN, 'w'), indent=1)
    print('snapshot of UserSettings: %d files' % len(m))
else:
    m = json.load(open(MAN))
    now = listing()
    changed = sorted(k for k in m if k in now and now[k] != m[k])
    gone = sorted(k for k in m if k not in now)
    added = sorted(k for k in now if k not in m)
    print('UserSettings against the snapshot: %d files, %d changed %s, %d missing %s, %d added %s' % (len(now), len(changed), changed, len(gone), gone, len(added), added))
    if cmd == 'restore':
        for k in changed + gone:
            dst = os.path.join(US, k)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(KEEP, 'files', k), dst)
        for k in added:
            os.remove(os.path.join(US, k))
        now = listing()
        print('restored: %s' % ('identical to the snapshot' if now == m else 'STILL DIFFERENT'))
