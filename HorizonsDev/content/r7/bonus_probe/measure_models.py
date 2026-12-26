# -*- coding: utf-8 -*-
"""Round 7 engine research: measure the 3D model of every live MAP bonus (and optionally improvements).

    python measure_models.py            -> models_survey.tsv  (one row per map bonus)
    python measure_models.py imp        -> imp_models_survey.tsv (improvement art defines that the bonus-working
                                           improvements use)

For each art define: resolve the NIF like the game does (extract_models.resolve), read it with the art3d kit
(PyFFI), and report world size after fScale (x, y, z range), triangles, shapes, NIF version, whether the file holds
skinning (NiSkinInstance), controllers (animation), particle systems, and which KFM / KF files sit beside it.
Read-only for the game; extracted copies go to bonus_probe\\models\\.
"""
import os, sys, csv, traceback, io, collections

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(MOD, "HorizonsDev", "art3d"))
sys.path.insert(0, HERE)
import numpy as np          # noqa: E402
import nifkit               # noqa: E402
import extract_models as ex  # noqa: E402

OUT = os.path.join(HERE, "models")


def measure(nif_path_art, fscale):
    """-> dict"""
    res = dict(src="", version="", tris="", shapes="", size="", z="", skinned="", ctl="", particles="", note="", texfiles="")
    hit = ex.resolve(nif_path_art)
    if hit is None:
        res["note"] = "NIF NOT FOUND"
        return res
    label, data = hit
    res["src"] = label
    folder = "/".join(nif_path_art.replace("\\", "/").split("/")[:-1])
    d, rows = ex.extract_folder(OUT, folder)
    p = os.path.join(d, nif_path_art.replace("\\", "/").split("/")[-1].lower())
    names = [r[0].split("/")[-1] for r in rows]
    res["kf"] = ",".join(n for n in names if n.endswith(".kf") or n.endswith(".kfm"))
    try:
        m = nifkit.load(p)
    except Exception as e:
        res["note"] = "PyFFI cannot read: %s" % (str(e)[:80])
        # still report version from the header text
        head = data[:64].split(b"\n")[0].decode("latin1", "replace")
        res["version"] = head
        return res
    blocks = collections.Counter(m["blocks"])
    res["version"] = "%d.%d.%d.%d" % ((m["version"] >> 24) & 255, (m["version"] >> 16) & 255, (m["version"] >> 8) & 255, m["version"] & 255)
    res["skinned"] = str(blocks.get("NiSkinInstance", 0))
    ctl = sorted(k for k in blocks if "Controller" in k or "Interpolator" in k)
    res["ctl"] = ",".join("%s x%d" % (k, blocks[k]) for k in ctl)
    res["particles"] = str(sum(v for k, v in blocks.items() if "Particle" in k or "PSys" in k))
    shapes = [s for s in m["shapes"]]
    res["shapes"] = str(len(shapes))
    if shapes:
        allv = np.vstack([s["v"] for s in shapes]) * fscale
        res["tris"] = str(sum(len(s["f"]) for s in shapes))
        res["size"] = "%.0f x %.0f" % (allv[:, 0].max() - allv[:, 0].min(), allv[:, 1].max() - allv[:, 1].min())
        res["xy"] = "x %.0f..%.0f y %.0f..%.0f" % (allv[:, 0].min(), allv[:, 0].max(), allv[:, 1].min(), allv[:, 1].max())
        res["z"] = "%.0f..%.0f" % (allv[:, 2].min(), allv[:, 2].max())
        tex = set()
        for s in shapes:
            for slot, t in s["props"]["textures"].items():
                if t[0]:
                    tex.add(t[0].replace("\\", "/").split("/")[-1])
        res["texfiles"] = ",".join(sorted(tex))
        hidden = sum(1 for s in shapes if s.get("hidden"))
        if hidden:
            res["note"] = "%d of %d shapes flagged hidden" % (hidden, len(shapes))
    return res


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "bonus"
    rows = list(csv.DictReader(open(os.path.join(HERE, "bonuses.tsv"), encoding="utf-8"), delimiter="\t"))
    todo = []
    if mode == "bonus":
        for r in rows:
            if int(r["order"]) > -1:
                todo.append((r["Type"], r["cls"].replace("BONUSCLASS_", ""), r["NIF"], r["KFM"], float(r["fScale"])))
        outname = "models_survey.tsv"
    else:
        raise SystemExit("unknown mode")
    cols = ["Type", "cls", "fScale", "NIF", "KFM_in_artdefine", "src", "version", "shapes", "tris", "size", "xy", "z", "skinned",
            "ctl", "particles", "kf", "texfiles", "note"]
    cache = {}
    with open(os.path.join(HERE, outname), "w", encoding="utf-8", newline="\n") as f:
        f.write("\t".join(cols) + "\n")
        for t, cls, nif, kfm, fs in todo:
            key = (nif.lower(), fs)
            if key not in cache:
                try:
                    cache[key] = measure(nif, fs)
                except Exception as e:
                    cache[key] = dict(note="ERROR %s" % e)
                    traceback.print_exc()
            m = dict(cache[key])
            m.update(Type=t, cls=cls, fScale=str(fs), NIF=nif, KFM_in_artdefine=kfm)
            f.write("\t".join(str(m.get(c, "")) for c in cols) + "\n")
            f.flush()
            print("%-30s %-10s fS %-5s %-9s tris %-6s size %-10s z %-10s skin %s ctl %s %s" % (
                t[6:], cls, fs, m.get("version", ""), m.get("tris", ""), m.get("size", ""), m.get("z", ""), m.get("skinned", ""),
                (m.get("ctl", "") or "-")[:60], m.get("note", "")))


if __name__ == "__main__":
    main()
