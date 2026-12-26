# nifcheck2.py: art3d's nifkit.verify on every .nif of the round-10 batches' staging folders (staging\G*\Assets\art),
# read only; size and modification time of each.  (r10-bench, 2026-11-17, F8)
import glob, os, sys, time
HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'art3d'))
import nifkit
bad = 0
for p in sorted(glob.glob(os.path.join(HZ, 'staging', 'G*', 'Assets', 'art', '**', '*.nif'), recursive=True)):
    st = os.stat(p)
    try:
        r = nifkit.verify(p)
        msg = 'OK '
        extra = ''
        if isinstance(r, dict):
            extra = ' '.join('%s=%s' % (k, v) for k, v in r.items() if k != 'path')[:160]
    except Exception as e:
        bad += 1
        msg = 'BAD'
        extra = str(e)[:200]
    print('%s %-60s %8d %s %s' % (msg, os.path.relpath(p, HZ), st.st_size, time.strftime('%m-%d %H:%M', time.localtime(st.st_mtime)), extra))
print('bad: %d' % bad)
