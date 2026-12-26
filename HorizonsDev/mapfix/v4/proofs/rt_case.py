# Writes rt_case_data.py (a Python literal) for rt_check.py: the run time's inputs for Standard seed 1 taken from
# a revision 4 Ice Age map, plus the Python 3 answers. rt_check.py recomputes them inside python24.dll.
import os, sys, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "staging", "DM", "Python", "Contrib"))
sys.path.insert(0, HERE)
import host3
import HzDeepTimeRules as R
ns = host3.namespace("stubdata_dt.py")
ns["install_modules"](host3.load, host3.MGU_COPY)
script = ns["load_script"](host3.load, os.path.join(os.path.dirname(HERE), "C2C_Sol.py"))
sys.stdout = open(os.devnull, "w")
ns["generate_map"](script, 3, (0, 0), 1, 0, 2, 8, lambda s: None)
sys.stdout = sys.__stdout__
G = ns["G"]
n = G.numPlots
tn = [t[0] for t in ns["TERRAINS"]]
fn = [f[0] for f in ns["FEATURES"]]
featOk = dict((f, dict((t, 1) for t in ns["FEATURE_TERRAINS"][f].keys())) for f in range(len(fn)))
river = [int(G.plotType[i] != 3 and ns["CyPlot"](i).isRiverSide()) for i in range(n)]
case = {"W": G.W, "H": G.H, "pt": list(G.plotType), "ter": list(G.terrain), "feat": list(G.feature), "river": river,
	"strings": dict(G.scriptData), "tn": tn, "fn": fn, "featOk": featOk, "oceanMin": ns["WORLDS"][3][3]}
exec(open(os.path.join(HERE, "rt_check.py")).read(), {"CASE": case, "R": R, "OUTFILE": os.path.join(HERE, "rt_answers_py3.txt")})
open(os.path.join(HERE, "rt_case_data.py"), "w").write("CASE = " + repr(case) + "\n")
print("case written,", len(case["strings"]), "strings")
