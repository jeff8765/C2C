# Scratch wrapper (r8-rev-world): runs validate_r8.py with its Report8 recursion patched (only if needed).
import os
import sys

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
TW = os.path.join(HZ, 'content', 'r8', 'tools_wip')
sys.path.insert(0, TW)
os.chdir(HZ)
import validate_r8 as V  # noqa: E402

_base = V.Report8.__bases__[0]
if _base is V.Report8 or getattr(V.HV, 'Report', None) is V.Report8:
    def _init(self):
        _base.__init__(self)
        V.RUN['rep'] = self
    # the base of Report8 is the live Report class (bound at class creation)
    V.Report8.__init__ = _init

sys.exit(V.main(sys.argv[1:]))
