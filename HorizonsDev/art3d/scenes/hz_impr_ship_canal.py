# -*- coding: ascii -*-
"""Ship Canal tile (batch KA, IMPROVEMENT_HZ_SHIP_CANAL; art define ART_DEF_IMPROVEMENT_HZ_SHIP_CANAL, static, no
KFM, drawn at the plot centre). Flat land or hills (bHillsMakesValid).

The Barge Canal's cross, wider (arms 36, basin 68) and cut: vertical cut-stone walls from the water (z 2.5) to a
paved quay at z 7.8, whose outer slope fades into the terrain by alpha; a lock of two steel gate pairs with white
control kiosks in the east and west arms, mooring bollards along the basin quays, red (west) and green (east)
navigation lights on poles at the basin corners. Same join method as the Barge Canal (_r12_canal_common.py).
On a hill plot the hill's relief buries part of the arms (the model cannot cut the terrain) - a game picture
decides whether that reads as a cutting.

    python scenes\\hz_impr_ship_canal.py [quick|full|stage]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r12_canal_common as K  # noqa: E402

if __name__ == '__main__':
    K.run('ship', sys.argv[1] if len(sys.argv) > 1 else 'quick')
