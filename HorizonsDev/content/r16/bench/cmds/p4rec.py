# P4: the three records with every plot key as (x, y) - set RECTAG first. Writes grow\dumps161\rec_<RECTAG>.txt
import SdToolKit
W = CyMap().getGridWidth()


def xy(i):
    return "(%d,%d)" % (i % W, i // W)


out = ["width %d turn %d" % (W, GC.getGame().getGameTurn())]
dt = SdToolKit.sdGetGlobal("Horizons", "deeptime")
if isinstance(dt, dict):
    for k in ("base", "known", "fp", "fx"):
        d = dt.get(k) or {}
        ks = d.keys()
        ks.sort()
        for i in ks:
            out.append("DT %s %s %s" % (k, xy(i), str(d[i])))
    road = dt.get("road") or {}
    for i in road.keys():
        out.append("DT road %s %s" % (xy(i), [xy(j) for j in road[i]]))
    pu = dt.get("pulse") or {}
    out.append("DT pulse id %s pos %s n %s" % (pu.get("id"), pu.get("pos"), pu.get("n")))
    wk = pu.get("walk") or []
    for j in range(len(wk)):
        e = wk[j]
        out.append("DT walk %d %s %s" % (j, xy(e[2]), str(e[:2] + e[3:])[:120]))
    out.append("DT bl length %d" % len(dt.get("bl") or ""))
ww = SdToolKit.sdGetGlobal("Horizons", "worldwright")
if isinstance(ww, dict):
    w = ww.get("w") or {}
    for kind in w.keys():
        e = w[kind]
        if isinstance(e, dict):
            items = e.items()
        else:
            items = [(None, v) for v in e]
        for (k, v) in items:
            if k is None and isinstance(v, (int, long)):
                k = v // 1000
                v = 'owner %d' % (v % 1000)
            elif k is None and isinstance(v, (list, tuple)) and len(v) > 0 and isinstance(v[0], int):
                k = v[0]
            if k is None:
                out.append("WW %s raw %s" % (kind, str(v)[:120]))
            elif kind == "CH":
                out.append("WW %s %s side %d | %s" % (kind, xy(k // 4), k % 4, str(v)[:100]))
            else:
                out.append("WW %s %s | %s" % (kind, xy(k), str(v)[:100]))
    out.append("WW sol %s" % str(ww.get("sol"))[:200])
sw = SdToolKit.sdGetGlobal("Horizons", "sunward")
if isinstance(sw, dict) and sw.get("v"):
    for k in ("f", "q"):
        d = sw.get(k) or {}
        ks = d.keys()
        ks.sort()
        for i in ks:
            out.append("SW %s %s %s" % (k, xy(i), str(d[i])))
    for k in ("sun", "ring", "old", "qp"):
        lst = sw.get(k) or []
        out.append("SW %s %d %s" % (k, len(lst), " ".join([xy(i) for i in sorted(lst)])[:20000]))
    out.append("SW c %s scan %s st %s n %s" % (sw.get("c"), sw.get("scan"), sw.get("st"), sw.get("n")))
_f = os.path.join(os.path.dirname(os.path.dirname(cfg["scenario"])), "grow", "dumps161", "rec_%s.txt" % RECTAG)
fo = open(_f, "w")
for l in out:
    fo.write(l + "\n")
fo.close()
say("REC %s: %d lines, width %d -> %s" % (RECTAG, len(out), W, _f))
