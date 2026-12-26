# Section C: the script's own start finder (C2C_Sol.findStartingPlot, via the emulator) on the glacial map.
# For each Giant seed: generate the map, lay the glacial state of a parameter set over it (hook H2: after
# afterGeneration, before the start plots), run assign_starts for 8 / 12 / 16 / 20 civs, and judge the starts with
# the same yardsticks as analyze_c.py. The emulator's found value ignores terrain (stand-in), so the start finder
# picks by spacing + land around + fresh water; only goodStartPlot() reads terrain.
import os
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dump_maps as DM  # noqa: E402
import host3  # noqa: E402
from common import M, OCEAN  # noqa: E402
import glacial as GL  # noqa: E402
import analyze_c as AC  # noqa: E402  (imports run the analysis once; harmless)

PNAME = sys.argv[1] if len(sys.argv) > 1 else "G2 glacial"
SEEDS = [int(a) for a in sys.argv[2:]] or list(range(1, 9))


def main():
    ns = host3.namespace("stubdata.py")
    G = ns["G"]
    out = sys.stdout
    sys.stdout = DM.Sink()
    rows = []
    try:
        ns["install_modules"](host3.load, host3.MGU_COPY)
        TI = ns["TERRAIN_INDEX"]
        FI = dict((f[0], k) for k, f in enumerate(ns["FEATURES"]))
        for seed in SEEDS:
            with open(os.path.join(HERE, "map_s6_seed%d_c0_sea2.json" % seed)) as f:
                m = M(json.load(f))
            for frac in (0.0, 1.0):
                script = ns["load_script"](host3.load, DM.SCRIPT)
                ns["generate_map"](script, 6, 0, seed, 0, 2, 14, lambda s: None)
                assert G.plotType == m.d["plotType"], "map differs from the dump"
                st = GL.Glacier(m, PNAME).state(frac)
                for i, (p, t, ft, c) in st.items():
                    if G.plotType[i] != p:
                        ns["set_plot_type"](i, p, False, False)
                    ns["set_terrain_type"](i, TI[t], False, False)
                    ns["set_feature_type"](i, FI[ft] if ft else -1, 0)
                G.areasDirty = True
                pt, ter, ft = AC.view(m, st)
                for n in (8, 12, 16, 20):
                    G.starting = [False] * G.numPlots
                    G.startPlots = {}
                    G.foundDirty = {}
                    starts = ns["assign_starts"](script, n, "model")
                    ok = [i for i in starts if i >= 0]
                    good = sum(1 for i in ok if AC.good(m, pt, ter, i))
                    polar = sum(1 for i in ok if ter[i] in AC.POLAR)
                    decent = sum(1 for i in ok if AC.good(m, pt, ter, i) and
                                 sum(1 for k in AC.fat_cross(m, i) if k != i and AC.food(m, pt, ter, ft, k) >= 2) >= 8)
                    dmin = min(max(abs(a % m.W - b % m.W), abs(a // m.W - b // m.W)) for a in ok for b in ok if a < b)
                    rows.append((seed, frac, n, len(ok), good, decent, polar, dmin))
                    out.write("%s\n" % (rows[-1],))
                    out.flush()
    finally:
        sys.stdout = out
    with open(os.path.join(HERE, "out_emu_starts_%s.json" % PNAME.split()[0]), "w") as f:
        json.dump(rows, f)


if __name__ == "__main__":
    main()
