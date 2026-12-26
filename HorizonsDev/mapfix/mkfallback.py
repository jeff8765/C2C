import io
s = open('C2C_Sol_patched.py', 'rb').read().decode('utf-8')
nl = '\r\n' if '\r\n' in s else '\n'
old = "\tfractal_world = SolFractalWorld()" + nl + "\treturn fractal_world.generatePlotTypes()"
assert s.count(old) == 1, s.count(old)
new = ("\tfractal_world = SolFractalWorld()" + nl +
       "\t# FractalWorld.generatePlotTypes() reads self.continentsFrac, which only" + nl +
       "\t# initFractal() creates. Without this call CyFractal.getHeight() runs on an" + nl +
       "\t# empty fractal and the DLL dereferences a NULL array. Rifts are switched" + nl +
       "\t# off because the rift code assumes an X-wrapping map." + nl +
       "\tfractal_world.initFractal(rift_grain = -1, has_center_rift = False)" + nl +
       "\treturn fractal_world.generatePlotTypes()")
s2 = s.replace(old, new)
open('fallback/C2C_Sol.py', 'wb').write(s2.encode('utf-8'))
import ast, tokenize
compile(s2, 'C2C_Sol.py', 'exec')
print('fallback written', len(s2), 'bytes; python3 compile ok')
