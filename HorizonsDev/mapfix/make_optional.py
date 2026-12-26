# OPTIONAL, separate from the requested fix: one-line remedy for the missing initFractal() call (see report).
# Produces mapfix/C2C_Sol_optional_initfractal.diff against the ORIGINAL script; it touches a different region
# than C2C_Sol_fix.diff, so the two diffs apply independently and in either order.
import io, os, difflib
from common import SOL, HERE

src = io.open(SOL, "r", encoding="ascii", newline="").read()
old = ("\tfractal_world = SolFractalWorld()\n"
       "\treturn fractal_world.generatePlotTypes()\n")
new = ("\tfractal_world = SolFractalWorld()\n"
       "\t# FractalWorld.generatePlotTypes() reads self.continentsFrac, which only\n"
       "\t# initFractal() creates. Without this call CyFractal.getHeight() runs on an\n"
       "\t# empty fractal and the DLL dereferences a NULL array. Rifts are switched\n"
       "\t# off because the rift code assumes an X-wrapping map.\n"
       "\tfractal_world.initFractal(rift_grain = -1, has_center_rift = False)\n"
       "\treturn fractal_world.generatePlotTypes()\n")
assert src.count(old) == 1
out = src.replace(old, new)
diff = list(difflib.unified_diff(src.splitlines(True), out.splitlines(True), fromfile="a/PrivateMaps/C2C_Sol.py", tofile="b/PrivateMaps/C2C_Sol.py", n=3))
with io.open(os.path.join(HERE, "C2C_Sol_optional_initfractal.diff"), "w", encoding="ascii", newline="") as f:
    f.write("".join(diff))
print("".join(diff))
