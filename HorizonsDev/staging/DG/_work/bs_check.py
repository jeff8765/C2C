# -*- coding: ascii -*-
"""Read-only: count backslash forms in the generated GameText (a doubled backslash would show as text in the game)."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(os.path.dirname(HERE), 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_DG_CIV4GameText.xml')
t = open(p, encoding='ascii').read()
BS = chr(92)
print('doubled backslashes:', t.count(BS + BS))
print('[\\LINK] closers:', t.count('[' + BS + 'LINK]'), ' [\\BOLD] closers:', t.count('[' + BS + 'BOLD]'))
for m in re.finditer(re.escape(BS + BS), t):
    print('  ...' + t[max(0, m.start() - 40):m.start() + 20] + '...')
