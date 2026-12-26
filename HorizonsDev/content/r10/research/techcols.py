"""Tech columns of the live tree: python techcols.py <mod root> <regex>  (core + module tech files, comments blanked)"""
import sys, re, glob, os, io
root, pat = sys.argv[1], re.compile(sys.argv[2])
files = [os.path.join(root, 'Assets/XML/Technologies/CIV4TechInfos.xml')] + glob.glob(os.path.join(root, 'Assets/Modules/**/*CIV4TechInfos.xml'), recursive=True)
seen = {}
for f in files:
    if not os.path.isfile(f) or '/zWIP/' in f.replace('\\', '/'):
        continue
    t = io.open(f, encoding='latin-1').read()
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)
    for blk in re.findall(r'<TechInfo>.*?</TechInfo>', t, flags=re.S):
        ty = re.search(r'<Type>(TECH_[A-Z0-9_]+)</Type>', blk)
        gx = re.search(r'<iGridX>(-?\d+)</iGridX>', blk)
        era = re.search(r'<Era>(?:C2C_)?ERA_([A-Z_]+)</Era>', blk)
        cost = re.search(r'<iCost>(-?\d+)</iCost>', blk)
        if ty and gx:
            seen[ty.group(1)] = (int(gx.group(1)), era.group(1) if era else '?', cost.group(1) if cost else '?', os.path.basename(f)[:24])
for k, v in sorted(seen.items(), key=lambda kv: kv[1][0]):
    if pat.search(k):
        print('%4d %-12s %-34s %s' % (v[0], v[1], k.replace('TECH_', ''), v[3]))
print('techs', len(seen))
