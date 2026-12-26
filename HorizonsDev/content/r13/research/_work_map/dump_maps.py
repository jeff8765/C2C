# r13-map: generate C2C_Sol maps with the offline emulator (mapfix/v3/proofs) and dump every plot to JSON.
# Usage: python dump_maps.py <size> <seed> [<seed> ...]   (size: 3 = Standard, 6 = Giant)
# Optional env: SOL_SEA (default 2 = medium), SOL_CLIMATE (default 0 = temperate), SOL_PLAYERS (default 14)
# Reads the INSTALLED map script (PrivateMaps/C2C_Sol.py, identical to mapfix/v3/C2C_Sol.py). Writes only here.
import json
import os
import sys

sys.dont_write_bytecode = True   # never leave a __pycache__ in the shared proofs folder

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
PROOFS = os.path.join(MOD, "HorizonsDev", "mapfix", "v3", "proofs")
SCRIPT = os.path.join(MOD, "PrivateMaps", "C2C_Sol.py")
sys.path.insert(0, PROOFS)
import host3  # noqa: E402


class Sink(object):
    def write(self, s):
        pass

    def flush(self):
        pass


def run(ns, script_path, size, seed, climate, sea, players, starts_for):
    G = ns["G"]
    script = ns["load_script"](host3.load, script_path)
    stage = {}

    def hook(s):
        if s == "plots":
            stage["plots"] = G.plotType[:]
        elif s == "terrain":
            stage["terrain"] = G.terrain[:]
        elif s == "features":
            stage["featuresAtAddFeatures"] = G.feature[:]

    ns["generate_map"](script, size, 0, seed, climate, sea, players, hook)
    geo = script.getGeometry()
    n = G.numPlots
    d = {
        "size": size, "seed": seed, "climate": climate, "sea": sea, "W": G.W, "H": G.H,
        "top": G.top, "bottom": G.bottom, "cx": geo.cx, "cy": geo.cy, "rEarth": geo.rEarth, "rLand": geo.rLand,
        "rx": geo.rx, "ry": geo.ry,
        "kind": list(geo.kind), "plotType": G.plotType[:], "plotType0": stage["plots"],
        "terrain": G.terrain[:], "terrainGen": stage["terrain"], "feature": G.feature[:],
        "nOf": [int(b) for b in G.nOf], "wOf": [int(b) for b in G.wOf],
        "lake": [int(G.plotType[i] == ns["PLOT_OCEAN"] and ns["is_lake"](i)) for i in range(n)],
        "fresh": [int(G.plotType[i] != ns["PLOT_OCEAN"] and ns["is_fresh_water"](i)) for i in range(n)],
        "lat": [ns["latitude"](i) for i in range(n)],
        "earthPlots": list(geo.earthPlots), "rimPlots": list(geo.rimPlots), "startZone": list(geo.startPlots),
        "TERRAINS": [t[0] for t in ns["TERRAINS"]], "FEATURES": [f[0] for f in ns["FEATURES"]],
    }
    # starting plots for several civ counts on the one map generated above (generated with SOL_PLAYERS players)
    d["starts"] = {}
    for p in starts_for:
        G.starting = [False] * n
        G.startPlots = {}
        G.foundDirty = {}
        G.numPlayers = p
        try:
            d["starts"][str(p)] = ns["assign_starts"](script, p, "model")
        except Exception as e:
            d["starts"][str(p)] = "EXC %r" % (e,)
    return d


def main():
    size = int(sys.argv[1])
    seeds = [int(a) for a in sys.argv[2:]]
    sea = int(os.environ.get("SOL_SEA", "2"))
    climate = int(os.environ.get("SOL_CLIMATE", "0"))
    players = int(os.environ.get("SOL_PLAYERS", "14"))
    ns = host3.namespace("stubdata.py")
    out = sys.stdout
    sys.stdout = Sink()
    try:
        ns["install_modules"](host3.load, host3.MGU_COPY)
        for seed in seeds:
            d = run(ns, SCRIPT, size, seed, climate, sea, players, (8, 12, 16, 20))
            name = os.path.join(HERE, "map_s%d_seed%d_c%d_sea%d.json" % (size, seed, climate, sea))
            with open(name, "w") as f:
                json.dump(d, f)
            out.write("wrote %s\n" % os.path.basename(name))
            out.flush()
    finally:
        sys.stdout = out


if __name__ == "__main__":
    main()
