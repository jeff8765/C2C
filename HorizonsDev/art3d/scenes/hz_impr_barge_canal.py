# -*- coding: ascii -*-
"""Barge Canal tile (batch KA, IMPROVEMENT_HZ_BARGE_CANAL; art define ART_DEF_IMPROVEMENT_HZ_BARGE_CANAL, static,
no KFM, drawn at the plot centre). Flat land only (bRequiresFlatlands).

A cross of still water (arms 24 wide reaching every plot edge, a 52-unit turning basin) at z 2.5 between low earth
banks with a grass verge and a gravel towpath (crest z 5, outer slope fading into the terrain by alpha); a lock of
two timber mitre-gate pairs with balance beams in the east and west arms; four bollards at the basin corners. The
arm ends dive under the ground just past the plot line, so neighbouring canal tiles join and dead ends stop in the
terrain's own shoreline. Design notes and the honest join assessment: _r12_canal_common.py docstring and
staging/KA/_work/models_KA.md.

    python scenes\\hz_impr_barge_canal.py [quick|full|stage]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _r12_canal_common as K  # noqa: E402

if __name__ == '__main__':
    K.run('barge', sys.argv[1] if len(sys.argv) > 1 else 'quick')
