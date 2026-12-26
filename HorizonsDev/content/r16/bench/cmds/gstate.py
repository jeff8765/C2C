# patch 16.1 bench: the grow state of the loaded game (HzGrow's record, the remap record, extra sight, Python log)
import SdToolKit
M = GC.getMap()
try:
    sr = SdToolKit.sdGetGlobal("Horizons", "sunroom")
except:
    sr = "ERR %s" % traceback.format_exc().split("\n")[-2]
try:
    gr = SdToolKit.sdGetGlobal("Horizons", "growremap")
except:
    gr = "ERR %s" % traceback.format_exc().split("\n")[-2]
lines = []
if isinstance(sr, dict):
    for k in sr.keys():
        v = sr[k]
        if k == "log":
            continue
        if isinstance(v, (list, dict)) and len(v) > 6:
            lines.append("%s: <%s of %d>" % (k, type(v).__name__, len(v)))
        else:
            lines.append("%s: %s" % (k, str(v)[:200]))
    for l in (sr.get("log") or []):
        lines.append("LOG " + asc(str(l))[:300])
else:
    lines.append("sunroom record: %s" % str(sr)[:200])
if isinstance(gr, dict):
    for k in gr.keys():
        lines.append("GR %s: %s" % (k, str(gr[k])[:400]))
else:
    lines.append("growremap record: %s" % str(gr)[:200])
try:
    nx = M.hzNumExtraSight()
except:
    nx = "n/a"
_f = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161", "state_%s.txt" % STATETAG)
fo = open(_f, "w")
fo.write("grid %d x %d, turn %d, extra sight %s\n" % (M.getGridWidth(), M.getGridHeight(), GC.getGame().getGameTurn(), nx))
for l in lines:
    fo.write(l + "\n")
fo.close()
say("STATE %s: grid %d x %d, turn %d, extra sight %s, %d lines -> %s" % (STATETAG, M.getGridWidth(), M.getGridHeight(), GC.getGame().getGameTurn(), nx, len(lines), _f))
for l in lines[:14]:
    say("  " + l[:240])
