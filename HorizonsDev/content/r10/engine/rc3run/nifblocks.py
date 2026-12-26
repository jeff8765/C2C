import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'art3d'))
import nifkit
for p in sys.argv[1:]:
    d = nifkit._read_data(p)
    print(os.path.basename(p), [type(b).__name__ for b in nifkit._block_list(d)])
