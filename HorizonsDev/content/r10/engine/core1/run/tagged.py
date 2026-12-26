# tagged.py: lists every improvement Type the round-10 batches tag bSecondaryLayer, with its marks / refusals, from the
# staging folders (read only).  (r10-bench, 2026-11-17)
import glob, os, re, sys
HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', '..'))
want = sys.argv[1:]
for f in sorted(glob.glob(os.path.join(HZ, 'staging', 'G*', 'Modules', 'Horizons', '*ImprovementInfos.xml'))):
    t = open(f, encoding='utf-8', errors='replace').read()
    for block in re.findall(r'<ImprovementInfo>(.*?)</ImprovementInfo>', t, re.S):
        ty = re.search(r'<Type>([^<]+)</Type>', block)
        if not ty:
            continue
        sec = re.search(r'<bSecondaryLayer>(\d)</bSecondaryLayer>', block)
        marks = re.findall(r'<LandUseMark>([^<]+)</LandUseMark>', block)
        if (sec and sec.group(1) == '1') or (want and ty.group(1) in want):
            print('%-40s %-60s sec=%s marks=%s' % (ty.group(1), os.path.relpath(f, HZ), sec and sec.group(1), ','.join(marks)))
