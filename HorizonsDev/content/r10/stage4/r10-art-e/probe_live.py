"""List the textures and bounds of the live stand-in models (read only)."""
import os, sys
ART3D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'art3d'))
sys.path.insert(0, ART3D)
import numpy as np
import nifkit

M = os.path.join(ART3D, '..', 'content', 'r10', 'research', 'eng_gfx', 'models')
for k in sys.argv[1:]:
    d = os.path.join(M, k)
    for f in os.listdir(d):
        if f.endswith('.nif'):
            sh = nifkit.load(os.path.join(d, f))['shapes']
            print(k, f)
            for s in sh:
                v = np.asarray(s['v'])
                print('   ', s['name'], 'tex', s['props']['textures'].get('base'), 'tris', len(s['f']), 'lo', v.min(0).round(1), 'hi', v.max(0).round(1), 'hidden', s['hidden'])
