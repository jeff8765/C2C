"""Build the info-class map: every LoadGlobalClassInfo call in the DLL loader, live entry counts
in core XML, in other modules, in the Horizons module, and in HZ staging batches.
Read-only. Output: classmap.tsv next to this script."""
import os, re, sys, glob, collections

MOD = "C:/Program Files (x86)/Steam/steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/Caveman2Cosmos"
SRC = MOD + "/HorizonsDev/engine/c2c/Sources/CvXMLLoadUtilitySet.cpp"
OUT = os.path.dirname(os.path.abspath(__file__))

call = re.compile(r'^\s*(//)?\s*LoadGlobalClassInfo\(\s*([^,]+),\s*"([^"]+)",\s*"([^"]+)",\s*L"([^"]+)"')
calls = []
for line in open(SRC, encoding="latin-1"):
    m = call.match(line)
    if m and not m.group(1):
        calls.append((m.group(3), m.group(4), m.group(5)))
# other loaders (diplomacy, etc.) handled separately

COMMENT = re.compile(r'<!--.*?-->', re.S)
def strip(path):
    try:
        t = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return ""
    return COMMENT.sub("", t)

def entries(text, tag):
    # split on entry tag, return list of Type values (or None)
    out = []
    for m in re.finditer(r'<%s(\s[^>]*)?>(.*?)</%s>' % (tag, tag), text, re.S):
        body = m.group(2)
        t = re.search(r'<Type>\s*([^<\s]+)\s*</Type>', body)
        out.append(t.group(1) if t else None)
    return out

allxml_core = []
for root, d, files in os.walk(MOD + "/Assets/XML"):
    for f in files:
        if f.lower().endswith(".xml"):
            allxml_core.append(os.path.join(root, f).replace("\\", "/"))
allxml_mod = []
# only modules switched on by the MLF files (checked 2026-11-14)
OFF = ["/zwip/", "/p2k_multimaps_test/", "/bad_karma/"] + ["/alt_timelines/%s/" % x for x in
       ("clockpunk", "steampunk", "dieselpunk", "biopunk", "cyberpunk", "apocalypse", "atompunk",
        "nanopunk", "crystalpunk", "spacepunk", "starpunk")]
for root, d, files in os.walk(MOD + "/Assets/Modules"):
    for f in files:
        p = os.path.join(root, f).replace("\\", "/")
        if f.lower().endswith(".xml") and not any(o in p.lower() for o in OFF):
            allxml_mod.append(p)
allxml_stage = []
for root, d, files in os.walk(MOD + "/HorizonsDev/staging"):
    if "_work" in root.replace("\\", "/").split("/"):
        pass
    for f in files:
        if f.lower().endswith(".xml"):
            allxml_stage.append(os.path.join(root, f).replace("\\", "/"))

rows = []
for root, d, xp in calls:
    tag = xp.rstrip("/").split("/")[-1]
    rl = root.lower() + ".xml"
    core = [p for p in allxml_core if p.lower().endswith(rl) and ("/xml/" + d.lower() + "/") in p.lower()]
    mods = [p for p in allxml_mod if p.lower().endswith("_" + rl)]
    hz = [p for p in mods if "/modules/horizons/" in p.lower()]
    other = [p for p in mods if p not in hz]
    fb = [p for p in other if "/modules/futurebuildings/" in p.lower()]
    st = [p for p in allxml_stage if p.lower().endswith(rl)]
    coreT = []
    for p in core:
        coreT += entries(strip(p), tag)
    otherT = []
    for p in other:
        otherT += entries(strip(p), tag)
    hzT = []
    for p in hz:
        hzT += entries(strip(p), tag)
    fbT = []
    for p in fb:
        fbT += entries(strip(p), tag)
    stT = []
    stB = set()
    for p in st:
        e = entries(strip(p), tag)
        if e:
            stT += e
            rel = p.split("/staging/")[1]
            stB.add(rel.split("/")[0])
    coreset = set(coreT)
    other_new = len(set(t for t in otherT if t not in coreset))
    hz_new = len(set(t for t in hzT if t not in coreset and t not in set(otherT)))
    hz_merge = len(set(t for t in hzT if t in coreset or t in set(otherT)))
    rows.append((root, d, tag, len(coreT), len(core), len(otherT), other_new, len(other),
                 len(fbT), len(hzT), hz_new, hz_merge, len(stT), ",".join(sorted(stB))))

with open(os.path.join(OUT, "classmap.tsv"), "w", encoding="utf-8") as f:
    f.write("root\tdir\ttag\tcore_entries\tcore_files\tothermod_entries\tothermod_newtypes\tothermod_files\tfuturebuildings_entries\thz_entries\thz_new\thz_merge\tstaging_entries\tstaging_batches\n")
    for r in rows:
        f.write("\t".join(str(x) for x in r) + "\n")
for r in rows:
    print("%-28s %-14s core=%5d/%2df other=%4d(new %4d)/%2df FB=%3d HZ=%4d(new %4d,merge %3d) st=%4d %s" % r[:2] + r[3:] if False else "%-28s %-14s core=%5d/%2df other=%4d(new %4d)/%2df FB=%3d HZ=%4d(new %4d,merge %3d) st=%4d %s" % (r[0], r[1], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12], r[13][:60]))
