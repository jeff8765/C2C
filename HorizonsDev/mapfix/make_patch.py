# Builds mapfix/C2C_Sol_patched.py and mapfix/C2C_Sol_fix.diff from the ORIGINAL script by exact, byte-preserving
# string replacement (LF line endings and tab indentation are kept).  The mod directory is only read.
import os
import io
import difflib
import hashlib
from common import SOL, HERE

src = io.open(SOL, "r", encoding="ascii", newline="").read()
assert "\r" not in src

edits = []

# 1) minimum disc radius (plots) for the two ice giants - inert on the shipped grid sizes
edits.append((
    "OCEAN_RIM = 0.92\t# innermost fraction of the Earth disc that stays land-capable\n",
    "OCEAN_RIM = 0.92\t# innermost fraction of the Earth disc that stays land-capable\n"
    "ICE_MIN_PLOTS = 1.25\t# Uranus/Neptune disc radius never drops below this many plots\n",
))

# 2) put Uranus and Neptune inside the grid
edits.append((
    "\t\tself.rCis = self.rEarth + R_CIS_W\n"
    "\t\t# bodies: (name, angle_deg, dist, radius)\n",
    "\t\tself.rCis = self.rEarth + R_CIS_W\n"
    "\t\t# The grid is square and norm() is ~1.0 at the middle of each edge, so\n"
    "\t\t# anything placed farther out than that only exists in the four corners\n"
    "\t\t# (norm reaches ~1.40 on the diagonals). A body at dist > 1 is inside the\n"
    "\t\t# grid only if |cos(angle)| * dist and |sin(angle)| * dist both stay below\n"
    "\t\t# 1 - radius, i.e. only close to a diagonal. Uranus (was 250 deg) and\n"
    "\t\t# Neptune (was 65 deg) fell below / above the grid and never got a plot;\n"
    "\t\t# they now sit on the two free diagonals (SW and NE corners), Jupiter and\n"
    "\t\t# Saturn keep the NW and SE corners.\n"
    "\t\trIce = max(0.034, ICE_MIN_PLOTS / self.rx)\n"
    "\t\t# bodies: (name, angle_deg, dist, radius)\n",
))
edits.append((
    "\t\t\t(\"URANUS\", 250.0, 1.24, 0.034),\n"
    "\t\t\t(\"NEPTUNE\", 65.0, 1.26, 0.034),\n",
    "\t\t\t(\"URANUS\", 225.0, 1.24, rIce),\n"
    "\t\t\t(\"NEPTUNE\", 45.0, 1.26, rIce),\n",
))

# 3) remember which plots belong to the ice giants ...
edits.append((
    "\t\t\t\"NEPTUNE\": (T(\"TERRAIN_NEPTUNE\"), [T(\"TERRAIN_TRITON\")]),\n"
    "\t\t}\n",
    "\t\t\t\"NEPTUNE\": (T(\"TERRAIN_NEPTUNE\"), [T(\"TERRAIN_TRITON\")]),\n"
    "\t\t}\n"
    "\t\t# plots handed to the ice giants: name -> [(fRel, plot index)], see seatIceGiants\n"
    "\t\tself.icePlots = {\"URANUS\": [], \"NEPTUNE\": []}\n",
))
edits.append((
    "\t\t\t\t(tGas, moons) = self.jovian[name]\n"
    "\t\t\t\t# sprinkle this gas giant's moons around its rim\n",
    "\t\t\t\t(tGas, moons) = self.jovian[name]\n"
    "\t\t\t\tif name in self.icePlots:\n"
    "\t\t\t\t\tself.icePlots[name].append((fRel, iY * self.iWidth + iX))\n"
    "\t\t\t\t# sprinkle this gas giant's moons around its rim\n",
))

# 4) ... and guarantee one planet plot and one moon plot for each of them
edits.append((
    "\t\t\t\tterrainData[iI] = self.generateTerrainAtPlot(x, y)\n"
    "\t\treturn terrainData\n",
    "\t\t\t\tterrainData[iI] = self.generateTerrainAtPlot(x, y)\n"
    "\t\tself.seatIceGiants(terrainData)\n"
    "\t\treturn terrainData\n"
    "\n"
    "\tdef seatIceGiants(self, terrainData):\n"
    "\t\t# Uranus and Neptune are small and a moon is only a 30% roll per rim plot,\n"
    "\t\t# so do not leave them to the dice: the plot nearest the disc centre is\n"
    "\t\t# always the planet, the plot farthest out is always its moon (Umbriel /\n"
    "\t\t# Triton). Nothing else is touched.\n"
    "\t\tfor name in self.icePlots.keys():\n"
    "\t\t\tplots = self.icePlots[name]\n"
    "\t\t\tif len(plots) == 0:\n"
    "\t\t\t\tcontinue\n"
    "\t\t\tplots.sort()\n"
    "\t\t\t(tGas, moons) = self.jovian[name]\n"
    "\t\t\tterrainData[plots[0][1]] = tGas\n"
    "\t\t\tif len(plots) > 1:\n"
    "\t\t\t\tterrainData[plots[-1][1]] = moons[0]\n",
))

out = src
for (old, new) in edits:
    n = out.count(old)
    assert n == 1, "anchor found %d times: %r" % (n, old[:60])
    out = out.replace(old, new)

patched = os.path.join(HERE, "C2C_Sol_patched.py")
with io.open(patched, "w", encoding="ascii", newline="") as f:
    f.write(out)

a = src.splitlines(True)
b = out.splitlines(True)
diff = list(difflib.unified_diff(a, b, fromfile="a/PrivateMaps/C2C_Sol.py", tofile="b/PrivateMaps/C2C_Sol.py", n=3))
diff_path = os.path.join(HERE, "C2C_Sol_fix.diff")
with io.open(diff_path, "w", encoding="ascii", newline="") as f:
    f.write("".join(diff))

added = sum(1 for l in diff if l.startswith("+") and not l.startswith("+++"))
removed = sum(1 for l in diff if l.startswith("-") and not l.startswith("---"))
print("original : %s  (%d lines, sha256 %s)" % (SOL, len(a), hashlib.sha256(src.encode("ascii")).hexdigest()[:16]))
print("patched  : %s  (%d lines, sha256 %s)" % (patched, len(b), hashlib.sha256(out.encode("ascii")).hexdigest()[:16]))
print("diff     : %s  (+%d / -%d lines, %d hunks)" % (diff_path, added, removed, sum(1 for l in diff if l.startswith("@@"))))
