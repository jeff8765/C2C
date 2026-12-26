# -*- coding: utf-8 -*-
"""Round 7 engine research: what CvPlot::getLatitude() returns on C2C_Sol maps (installed 'rescaled' bonus XML).
Generates maps with the emulator (see sim_bonus.py) and prints, per integer latitude, how many Earth land plots there
are and which terrains / features they carry.   python sol_latitudes.py [size] [seeds]"""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim_bonus as sb

def main():
    size = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    seeds = sb.parse_seeds(sys.argv[2]) if len(sys.argv) > 2 else [1, 2, 3, 4]
    land = collections.Counter(); terr = collections.defaultdict(collections.Counter); feat = collections.defaultdict(collections.Counter)
    water = collections.Counter()
    for s in seeds:
        ns = sb.host3.namespace("stubdata.py")
        ns["install_modules"](ns["LOAD"], sb.host3.MGU_COPY)
        script = ns["load_script"](ns["LOAD"], sb.SCRIPT)
        class Sink(object):
            def write(self, x): pass
            def flush(self): pass
        old = sys.stdout; sys.stdout = Sink()
        try:
            ns["generate_map"](script, size, 0, s, 0, 2, {0: 2, 3: 8, 5: 12}.get(size, 8), lambda st: None)
        finally:
            sys.stdout = old
        G = ns["G"]; geo = script.getGeometry()
        T = ns["TERRAINS"]; F = ns["FEATURES"]
        for i in list(geo.earthPlots) + list(geo.rimPlots):
            la = ns["latitude"](i)
            if G.plotType[i] == ns["PLOT_OCEAN"]:
                water[la] += 1
                continue
            land[la] += 1
            terr[la][T[G.terrain[i]][0][8:]] += 1
            if G.feature[i] >= 0:
                feat[la][F[G.feature[i]][0][8:]] += 1
        info = (G.W, G.H, G.top, G.bottom)
    n = float(len(seeds))
    print("grid %dx%d, map edge latitude %d / %d, %d maps; real latitude = value * 90 / 14" % (info + (len(seeds),)))
    print("lat  ~degrees  land  water  terrains (plots per map)                                         features")
    for la in sorted(set(land) | set(water)):
        tl = ", ".join("%s %.0f" % (k, v / n) for k, v in terr[la].most_common(6))
        fl = ", ".join("%s %.0f" % (k, v / n) for k, v in feat[la].most_common(5))
        print("%3d  %3.0f-%-3.0f  %5.0f %6.0f  %-84s %s" % (la, la * 90 / 14.0, (la + 1) * 90 / 14.0, land[la] / n, water[la] / n, tl, fl))

if __name__ == "__main__":
    main()
