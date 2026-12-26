# Decision 21 floor: the land area (8-connected Earth land, as CvArea) of every revision-3 capital for 8/12/16/20
# civs on the proof maps. python -B v3_start_areas.py <size> <seed>  -> results\v3areas_s<size>_seed<seed>.json
import json, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import prove_v4 as P

def areas(pt, earth, nb):
	land = set(i for i in earth if pt[i] != 3)
	size = {}
	seen = set()
	for i in sorted(land):
		if i in seen:
			continue
		comp = [i]
		seen.add(i)
		k = 0
		while k < len(comp):
			for j in nb[comp[k]]:
				if j in land and j not in seen:
					seen.add(j)
					comp.append(j)
			k += 1
		for j in comp:
			size[j] = len(comp)
	return size

if __name__ == "__main__":
	size, seed = int(sys.argv[1]), int(sys.argv[2])
	players = {6: 14, 3: 8}[size]
	ns, script, R, snap, shelf, summ = P.generate("stubdata.py", P.SCRIPT_V3, size, seed, 0, players)
	geo = script.getGeometry()
	a = areas(snap["plotType"], geo.earthPlots, ns["G"].nb)
	out = dict((p, sorted(a.get(i, 0) for i in l if i >= 0)) for p, l in snap["starts"].items())
	json.dump(out, open(os.path.join(HERE, "results", "v3areas_s%d_seed%d.json" % (size, seed)), "w"))
	print(size, seed, dict((p, v[:3]) for p, v in out.items()))
