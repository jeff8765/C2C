"""Map building XML tags -> CvBuildingInfo member -> getter(s) -> lines that read the getter in the live AI files.

Reads the copies in _work/src (live = c2cbuild19b = rebuilt19b sources). Output: _work/tag_getters.tsv
columns: tag, member, getters, cityai_lines (live CvCityAI.cpp), city_lines (live CvCity.cpp, selected AI-called
helpers only), playerai_lines.
"""
import re, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")

def rd(name):
    with open(os.path.join(SRC, name), encoding="latin-1") as f:
        return f.read().split("\n")

info_cpp = rd("live_CvBuildingInfo.cpp")
info_h = rd("live_CvBuildingInfo.h")
cityai = rd("live_CvCityAI.cpp")
city = rd("live_CvCity.cpp")
playerai = rd("live_CvPlayerAI.cpp")

# 1. tag -> member, from read() (lines 2120-3340, 1-based)
tag2mem = collections.OrderedDict()
for ln in range(2119, 3345):
    s = info_cpp[ln]
    for m in re.finditer(r'L"([A-Za-z0-9_]+)"', s):
        tag = m.group(1)
        mm = re.search(r'&?(m_[A-Za-z0-9_]+)', s)
        if mm and tag not in tag2mem:
            tag2mem[tag] = (mm.group(1), ln + 1)
        elif tag not in tag2mem:
            tag2mem[tag] = ("?", ln + 1)

# 2. member -> getters: scan .h and .cpp function bodies for "return m_x" / use of m_x inside a get/is function
getters = collections.defaultdict(set)
def scan_funcs(lines, cpp):
    cur = None
    for s in lines:
        if cpp:
            f = re.search(r'CvBuildingInfo::(~?[A-Za-z0-9_]+)\s*\(', s)
            if f:
                cur = f.group(1)
        else:
            f = re.search(r'\b([A-Za-z][A-Za-z0-9_]*)\s*\([^;]*\)\s*const\s*\{', s)
            cur = f.group(1) if f else None
        if cur:
            for m in re.finditer(r'\b(m_[A-Za-z0-9_]+)', s):
                getters[m.group(1)].add(cur)
scan_funcs(info_h, False)
scan_funcs(info_cpp[:2100], True)

SKIP_GETTERS = {"getType", "getDataMembers", "getCheckSum", "isGraphicalOnly", "CvBuildingInfo", "~CvBuildingInfo", "read", "copyNonDefaults", "readPass2", "readPass3", "doPostLoadCaching"}

def lines_using(lines, names, lo=1, hi=None):
    hi = hi or len(lines)
    out = []
    pats = [re.compile(r'[.>]\s*' + re.escape(n) + r'\s*\(') for n in names]
    for i in range(lo - 1, hi):
        s = lines[i]
        if any(p.search(s) for p in pats):
            out.append(i + 1)
    return out

def fmt(ls, cap=14):
    if not ls:
        return ""
    t = ",".join(str(x) for x in ls[:cap])
    return t + (",+%d" % (len(ls) - cap) if len(ls) > cap else "")

with open(os.path.join(HERE, "tag_getters.tsv"), "w", encoding="utf-8", newline="\n") as f:
    f.write("tag\tmember\tread_line\tgetters\tcityai_lines\tcity_lines\tplayerai_lines\n")
    for tag, (mem, ln) in tag2mem.items():
        g = sorted(x for x in getters.get(mem, ()) if x not in SKIP_GETTERS)
        f.write("\t".join([tag, mem, str(ln), ",".join(g),
                           fmt(lines_using(cityai, g)), fmt(lines_using(city, g)),
                           fmt(lines_using(playerai, g))]) + "\n")
print("tags", len(tag2mem))
