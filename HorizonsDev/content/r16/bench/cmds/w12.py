# W1 + W2 with the stage: logs, modules, pulse trigger, tabs; census of every round-16 Type of the installed files
import re
MOD = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(cfg["scenario"]))))   # ...\Caveman2Cosmos
if os.path.basename(MOD) == "HorizonsDev":
    MOD = os.path.dirname(MOD)
A = os.path.join(MOD, "Assets")
say("ASSETS %s exists %s" % (A, os.path.isdir(A)))
say("\n".join(logState()))
# xml.log error lines
try:
    xl = open(os.path.join(logsDir(), "xml.log")).read().replace("\r", "").split("\n")
    bad = [l for l in xl if re.search(r"(?i)error|fail|missing|not found", l)]
    say("xml.log %d lines, %d error / fail / missing / not-found lines %s" % (len(xl), len(bad), bad[:6]))
except:
    say("xml.log unreadable")
try:
    dbg = open(os.path.join(logsDir(), "PythonDbg.log")).read().replace("\r", "").split("\n")
    say("PythonDbg HzSunward lines: %s" % [l[:120] for l in dbg if l.find("HzSunward") >= 0][:8])
except:
    say("PythonDbg.log unreadable")
for m in ("HzSunward", "HzSunwardData", "HzSunwardScreen", "HzHistory", "HzCrescendo", "HzVoyages", "HzWorldwright"):
    say("MODULE %s imported %s" % (m, sys.modules.has_key(m)))
ip = T("EVENTTRIGGER_HZ_SW_PULSE")
say("PULSE trigger %d %s" % (ip, ip >= 0 and GC.getEventTriggerInfo(ip).getType() or "ABSENT"))
import HzHistory
tabs = [(t[0], t[1], asc(t[2]), getattr(t[3], "__module__", "?")) for t in HzHistory.EXTRA_TABS]
say("EXTRA_TABS %d %s; code-4 entries %d" % (len(tabs), tabs, len([t for t in tabs if t[0] == 4])))
say("SW report %s" % SW().report())
say("SW HOOKS %s ids resolved %s" % (SW().HOOKS, bool(SW()._resolve())))
# ---- census: every <Type> of the installed round-16 files
H = os.path.join(A, "Modules", "Horizons")
files = [f for f in os.listdir(H) if re.match(r"(zDepend_)?Horizons_(SW|SU|ST|MF|DY|SF)_", f)]
files.sort()
say("FILES %d %s" % (len(files), files))
types = []
for f in files:
    s = open(os.path.join(H, f)).read()
    for t in re.findall(r"<Type>\s*([A-Z0-9_]+)\s*</Type>", s):
        if t not in types:
            types.append(t)
GT = os.path.join(A, "XML", "GameText", "Modules", "Horizons")
say("TYPES %d" % len(types))


def fileThere(rel):
    if not rel:
        return False
    rel = rel.split(",")[0].replace("\\", "/")
    return os.path.isfile(os.path.join(A, rel))


rows = ["type\tkind\tindex\tbutton\tloose_file\ttech\tcolumn\tcost"]
absent = []
early = []
nobtn = []
for t in types:
    i = T(t)
    kind = t.split("_")[0]
    if i < 0:
        if kind not in ("TXT",):
            absent.append(t)
        rows.append("%s\t%s\t-1" % (t, kind))
        continue
    btn = "-"
    tech = -1
    cost = ""
    try:
        if kind == "BUILDING":
            info = GC.getBuildingInfo(i)
            btn = info.getButton()
            tech = info.getPrereqAndTech()
            cost = info.getProductionCost()
        elif kind == "UNIT":
            info = GC.getUnitInfo(i)
            btn = info.getButton()
            tech = info.getPrereqAndTech()
            cost = info.getProductionCost()
        elif kind == "BUILD":
            info = GC.getBuildInfo(i)
            btn = info.getButton()
            tech = info.getTechPrereq()
            cost = info.getCost()
        elif kind == "FEATURE":
            btn = GC.getFeatureInfo(i).getButton()
        elif kind == "IMPROVEMENT":
            info = GC.getImprovementInfo(i)
            btn = info.getButton()
            tech = info.getPrereqTech()
        elif kind == "TECH":
            info = GC.getTechInfo(i)
            btn = info.getButton()
            tech = i
            cost = info.getResearchCost()
        elif kind == "EVENT":
            btn = GC.getEventInfo(i).getButton()
        elif kind == "CONCEPT":
            btn = "-"
    except:
        btn = "EXC"
    col = -1
    if tech >= 0:
        col = GC.getTechInfo(tech).getGridX()
        if col < 171 and kind in ("BUILDING", "UNIT", "BUILD", "IMPROVEMENT"):
            early.append("%s:%s(%d)" % (t, tn(tech, "Tech"), col))
    lf = "-"
    if btn and btn not in ("-", "EXC"):
        lf = str(fileThere(btn))
    if kind in ("BUILDING", "UNIT", "BUILD", "FEATURE", "IMPROVEMENT") and (not btn or btn == "-"):
        nobtn.append(t)
    rows.append("%s\t%s\t%d\t%s\t%s\t%s\t%d\t%s" % (t, kind, i, btn, lf, tn(tech, "Tech"), col, cost))
wfile("census.tsv", rows)
kinds = {}
for r in rows[1:]:
    k = r.split("\t")[1]
    kinds[k] = kinds.get(k, 0) + 1
say("CENSUS kinds %s; absent %d %s; no button %d %s; before column 171 %d %s" % (kinds, len(absent), absent[:12],
    len(nobtn), nobtn[:12], len(early), early[:12]))
